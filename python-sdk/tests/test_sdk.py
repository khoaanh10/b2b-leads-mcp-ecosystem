"""Comprehensive test suite for apify-b2b-leads SDK, Exporters, Agent Tools & CLI."""

from __future__ import annotations

import asyncio
import csv
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from apify_b2b_leads import (
    ACTORS,
    ACTORS_BY_SLUG,
    APIFY_STORE_PROFILE_URL,
    APIFY_USERNAME,
    ApifyAPIError,
    ApifyAuthError,
    ApifyRateLimitError,
    AsyncB2BLeadsClient,
    B2BLeadsClient,
    build_agent_tools,
    build_crewai_tools,
    build_langchain_tools,
    dispatch_tool_call,
    estimate_actor_cost,
    export_csv,
    export_jsonl,
    flatten_record,
    get_actor,
    get_anthropic_tools,
    get_openai_tools,
    list_actors,
    register_fastmcp_tools,
)
from apify_b2b_leads.cli import main as cli_main

EXPECTED_SLUGS = {
    "unified-ats-jobs-scraper",
    "shopify-leads-catalog",
    "appstore-aso-reviews",
    "google-play-reviews-intel",
    "substack-creator-leads",
    "sec-form-d-startup-leads",
    "yc-startup-founder-leads",
    "domain-contact-tech-leads",
    "chrome-webstore-intel",
    "clinical-trials-sponsor-leads",
    "podcast-host-email-leads",
    "woocommerce-leads-catalog",
    "google-news-pr-monitor",
    "remote-jobs-mega-feed",
    "domain-whois-dns-security",
    "hn-hiring-launch-leads",
    "us-federal-contract-leads",
    "youtube-video-intel-api",
    "openfda-recalls-intel",
    "devtools-maintainer-leads",
    "arxiv-openalex-researchers",
    "dexscreener-token-intel",
    "mastodon-fediverse-leads",
    "sitemap-jsonld-extractor",
    "devto-author-sponsor-leads",
}


# ---------------------------------------------------------------------------
# 1. Catalog & Client Method Coverage (All 25 Actors)
# ---------------------------------------------------------------------------


def test_catalog_contains_all_25_actors() -> None:
    assert len(ACTORS) == 25
    assert set(ACTORS_BY_SLUG.keys()) == EXPECTED_SLUGS
    assert len({a.method_name for a in ACTORS}) == 25
    for actor in ACTORS:
        assert actor.actor_id == f"{APIFY_USERNAME}~{actor.slug}"
        assert actor.store_url == f"https://apify.com/{APIFY_USERNAME}/{actor.slug}"
        assert actor.run_sync_url == (
            f"https://api.apify.com/v2/acts/{APIFY_USERNAME}~{actor.slug}/run-sync-get-dataset-items"
        )
        assert actor.price_per_item_usd > 0
        assert actor.input_schema.get("type") == "object"


def test_all_25_typed_methods_exist_on_sync_and_async_clients() -> None:
    for actor in ACTORS:
        sync_fn = getattr(B2BLeadsClient, actor.method_name, None)
        async_fn = getattr(AsyncB2BLeadsClient, actor.method_name, None)
        assert callable(sync_fn), f"Missing sync method {actor.method_name}"
        assert callable(async_fn), f"Missing async method {actor.method_name}"
        assert asyncio.iscoroutinefunction(async_fn), f"{actor.method_name} must be async"


def test_catalog_lookup_and_cost_estimation() -> None:
    spec = get_actor("sec-form-d-startup-leads")
    assert get_actor("murmuring_booth~sec-form-d-startup-leads") == spec
    assert get_actor("find_sec_form_d_startups") == spec

    est = estimate_actor_cost("sec-form-d-startup-leads", 1000)
    assert est.estimated_cost_usd == pytest.approx(2.5)
    assert est.store_url == "https://apify.com/murmuring_booth/sec-form-d-startup-leads"

    assert len(list_actors(search="dmarc")) >= 1
    assert len(list_actors(category="Startups")) == 3


# ---------------------------------------------------------------------------
# 2. Sync Client Tests with httpx.MockTransport
# ---------------------------------------------------------------------------


def test_sync_client_request_url_bearer_auth_and_payload() -> None:
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(
            200,
            json=[
                {"companyName": "Acme AI", "amountRaised": 4500000, "state": "CA"},
                {"companyName": "Beta Bio", "amountRaised": 12000000, "state": "NY"},
            ],
        )

    transport = httpx.MockTransport(handler)
    with B2BLeadsClient(token="apify_test_token_123", transport=transport) as client:
        results = client.find_sec_form_d_startups(days_back=14, min_amount_raised=1_000_000, states=["CA"])

    assert len(results) == 2
    assert results[0]["companyName"] == "Acme AI"
    assert len(captured) == 1

    req = captured[0]
    assert req.method == "POST"
    assert str(req.url) == (
        "https://api.apify.com/v2/acts/murmuring_booth~sec-form-d-startup-leads/run-sync-get-dataset-items"
    )
    assert req.headers["Authorization"] == "Bearer apify_test_token_123"
    body = json.loads(req.content.decode("utf-8"))
    assert body["daysBack"] == 14
    assert body["minAmountRaised"] == 1_000_000
    assert body["states"] == ["CA"]
    assert body["maxItems"] == 100  # merged from default_input


def test_sync_client_typed_methods_hit_exact_actor_endpoints() -> None:
    seen_urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_urls.append(str(request.url))
        return httpx.Response(200, json=[{"ok": True}])

    transport = httpx.MockTransport(handler)
    with B2BLeadsClient(token="tok_sync", transport=transport) as client:
        client.scrape_unified_ats_jobs(["stripe"], remote_only=True)
        client.enrich_domain_contacts(["stripe.com"])
        client.find_podcast_host_emails(["b2b saas"], require_email=True)
        client.audit_domain_dmarc_security(["example.com"])

    assert seen_urls == [
        "https://api.apify.com/v2/acts/murmuring_booth~unified-ats-jobs-scraper/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~domain-contact-tech-leads/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~podcast-host-email-leads/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~domain-whois-dns-security/run-sync-get-dataset-items",
    ]


def test_sync_client_error_handling_and_retries(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APIFY_TOKEN", raising=False)
    with pytest.raises(ApifyAuthError):
        B2BLeadsClient(token=None)

    # 401 -> immediate ApifyAuthError (no retries)
    calls_401 = 0

    def handler_401(request: httpx.Request) -> httpx.Response:
        nonlocal calls_401
        calls_401 += 1
        return httpx.Response(401, text="Invalid token")

    with B2BLeadsClient(
        token="bad",
        transport=httpx.MockTransport(handler_401),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyAuthError):
            client.run_actor("yc-startup-founder-leads")
    assert calls_401 == 1

    # 503 then 200 -> succeeds via retry
    calls_503 = 0

    def handler_503_then_ok(request: httpx.Request) -> httpx.Response:
        nonlocal calls_503
        calls_503 += 1
        if calls_503 == 1:
            return httpx.Response(503, text="Service unavailable")
        return httpx.Response(200, json=[{"recovered": True}])

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_503_then_ok),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        items = client.run_actor("yc-startup-founder-leads")
    assert calls_503 == 2
    assert items == [{"recovered": True}]

    # Persistent 429 -> ApifyRateLimitError after retries
    calls_429 = 0

    def handler_429(request: httpx.Request) -> httpx.Response:
        nonlocal calls_429
        calls_429 += 1
        return httpx.Response(429, text="Too many requests")

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_429),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyRateLimitError):
            client.run_actor("yc-startup-founder-leads")
    assert calls_429 == 3

    # 400 -> ApifyAPIError immediately
    def handler_400(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, text="Bad input")

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_400),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyAPIError) as exc_info:
            client.run_actor("yc-startup-founder-leads")
    assert exc_info.value.status_code == 400


# ---------------------------------------------------------------------------
# 3. Async Client Tests with httpx.MockTransport
# ---------------------------------------------------------------------------


def test_async_client_request_bearer_auth_and_retry() -> None:
    captured: list[httpx.Request] = []
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        captured.append(request)
        if attempts == 1:
            return httpx.Response(502, text="Bad gateway")
        return httpx.Response(
            200,
            json=[{"domain": "stripe.com", "dmarcPolicy": "reject", "riskScore": 0}],
        )

    async def _run() -> list[dict[str, Any]]:
        transport = httpx.MockTransport(handler)
        async with AsyncB2BLeadsClient(
            token="apify_async_token",
            transport=transport,
            max_retries=2,
            backoff_factor=0.0,
        ) as client:
            return await client.audit_domain_dmarc_security(["stripe.com"], include_whois=True)

    results = asyncio.run(_run())
    assert attempts == 2
    assert results[0]["domain"] == "stripe.com"
    req = captured[-1]
    assert req.method == "POST"
    assert str(req.url) == (
        "https://api.apify.com/v2/acts/murmuring_booth~domain-whois-dns-security/run-sync-get-dataset-items"
    )
    assert req.headers["Authorization"] == "Bearer apify_async_token"
    body = json.loads(req.content.decode("utf-8"))
    assert body["domains"] == ["stripe.com"]
    assert body["includeWhois"] is True


# ---------------------------------------------------------------------------
# 4. CSV & JSONL Exporters (Nested Dicts & Lists Flattening)
# ---------------------------------------------------------------------------


def test_exporters_flatten_csv_and_jsonl(tmp_path: Path) -> None:
    records = [
        {
            "domain": "acme.io",
            "emails": ["ceo@acme.io", "sales@acme.io"],
            "company": {"name": "Acme Inc", "hq": {"city": "Austin", "state": "TX"}},
            "founders": [{"name": "Jane Doe", "role": "CEO"}],
            "verified": True,
        },
        {
            "domain": "beta.dev",
            "emails": [],
            "company": {"name": "Beta Dev"},
            "extra_field": 42,
        },
    ]

    flat = flatten_record(records[0])
    assert flat["emails"] == "ceo@acme.io; sales@acme.io"
    assert flat["company.hq.city"] == "Austin"
    assert json.loads(flat["founders"]) == [{"name": "Jane Doe", "role": "CEO"}]

    csv_path = export_csv(records, tmp_path / "leads.csv")
    assert csv_path.exists()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["domain"] == "acme.io"
    assert rows[0]["emails"] == "ceo@acme.io; sales@acme.io"
    assert rows[0]["company.hq.city"] == "Austin"
    assert rows[1]["extra_field"] == "42"
    assert rows[1]["company.hq.city"] == ""

    jsonl_path = export_jsonl(records, tmp_path / "leads.jsonl")
    lines = jsonl_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["company"]["name"] == "Acme Inc"
    assert json.loads(lines[1])["extra_field"] == 42


# ---------------------------------------------------------------------------
# 5. AI Agent Tools (OpenAI, Anthropic, LangChain, CrewAI, FastMCP)
# ---------------------------------------------------------------------------


def test_agent_tool_schemas_and_dispatch() -> None:
    openai_tools = get_openai_tools()
    assert len(openai_tools) == 25
    for tool in openai_tools:
        assert tool["type"] == "function"
        fn = tool["function"]
        assert fn["name"]
        assert "apify.com/murmuring_booth/" in fn["description"]
        assert fn["parameters"]["type"] == "object"

    anthropic_tools = get_anthropic_tools()
    assert len(anthropic_tools) == 25
    assert all("input_schema" in t for t in anthropic_tools)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[{"podcast": "SaaS Weekly", "email": "host@saasweekly.fm"}])

    with B2BLeadsClient(token="tok_agent", transport=httpx.MockTransport(handler)) as client:
        agent_tools = build_agent_tools(client)
        assert len(agent_tools) == 25
        assert len(build_langchain_tools(client)) == 25
        assert len(build_crewai_tools(client)) == 25

        # Dispatch from JSON string arguments (like OpenAI tool_calls)
        res = dispatch_tool_call(
            client,
            "find_podcast_host_emails",
            json.dumps({"queries": ["b2b saas"], "requireEmail": True}),
        )
        assert res[0]["email"] == "host@saasweekly.fm"

        # FastMCP mock registration
        registered_map: dict[str, Any] = {}

        class MockFastMCP:
            def tool(self, *, name: str, description: str) -> Any:
                def decorator(fn: Any) -> Any:
                    registered_map[name] = (description, fn)
                    return fn

                return decorator

        names = register_fastmcp_tools(MockFastMCP(), client=client)
        assert len(names) == 25
        assert len(registered_map) == 25
        _, mcp_fn = registered_map["find_podcast_host_emails"]
        assert mcp_fn({"queries": ["founders"]})[0]["podcast"] == "SaaS Weekly"


# ---------------------------------------------------------------------------
# 6. CLI Tests (list, info, cost, export-csv)
# ---------------------------------------------------------------------------


def test_cli_list_info_cost_and_export_csv(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    # list (table)
    rc = cli_main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert APIFY_STORE_PROFILE_URL in out
    assert "sec-form-d-startup-leads" in out
    assert "devto-author-sponsor-leads" in out

    # list (--json)
    rc = cli_main(["list", "--json"])
    assert rc == 0
    catalog_json = json.loads(capsys.readouterr().out)
    assert len(catalog_json) == 25

    # info
    rc = cli_main(["info", "sec-form-d-startup-leads"])
    assert rc == 0
    info_out = capsys.readouterr().out
    assert "murmuring_booth~sec-form-d-startup-leads" in info_out
    assert "find_sec_form_d_startups" in info_out

    # cost
    rc = cli_main(["cost", "sec-form-d-startup-leads", "--items", "2000", "--json"])
    assert rc == 0
    cost_json = json.loads(capsys.readouterr().out)
    assert cost_json["estimated_cost_usd"] == pytest.approx(5.0)

    # export-csv from local JSON file
    src_json = tmp_path / "raw.json"
    src_json.write_text(
        json.dumps([{"name": "Alpha", "tags": ["ai", "saas"], "meta": {"rank": 1}}]),
        encoding="utf-8",
    )
    dest_csv = tmp_path / "flat.csv"
    rc = cli_main(["export-csv", str(src_json), "-o", str(dest_csv)])
    assert rc == 0
    assert dest_csv.exists()
    with dest_csv.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows == [{"name": "Alpha", "tags": "ai; saas", "meta.rank": "1"}]
