"""Synchronous and asynchronous Python clients for ``murmuring_booth``'s 216 Apify Actors."""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any, Literal, Mapping, Sequence

import httpx

from .catalog import (
    APIFY_API_BASE_URL,
    APIFY_STORE_PROFILE_URL,
    CostEstimate,
    estimate_actor_cost,
    get_actor,
)

RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({429, 500, 502, 503, 504})


class ApifyB2BLeadsError(Exception):
    """Base exception for all ``apify-b2b-leads`` SDK errors."""


class ApifyAuthError(ApifyB2BLeadsError):
    """Raised when the Apify API token is missing, invalid, or lacks permissions."""


class ApifyRateLimitError(ApifyB2BLeadsError):
    """Raised when Apify returns HTTP 429 and retries are exhausted."""


class ApifyAPIError(ApifyB2BLeadsError):
    """Raised when an Apify Actor run fails with a non-2xx HTTP response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        actor_slug: str | None = None,
        response_text: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.actor_slug = actor_slug
        self.response_text = response_text


def _build_payload(
    slug: str,
    actor_input: Mapping[str, Any] | None,
    *,
    merge_defaults: bool,
) -> dict[str, Any]:
    spec = get_actor(slug)
    payload: dict[str, Any] = dict(spec.default_input) if merge_defaults else {}
    if actor_input:
        for key, value in actor_input.items():
            if value is not None:
                payload[key] = value
    return payload


def _build_query_params(
    *,
    token: str,
    auth_mode: Literal["bearer", "query"],
    timeout_secs: int | None,
    memory_mbytes: int | None,
    limit: int | None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}
    if auth_mode == "query":
        params["token"] = token
    if timeout_secs is not None:
        params["timeout"] = timeout_secs
    if memory_mbytes is not None:
        params["memory"] = memory_mbytes
    if limit is not None:
        params["limit"] = limit
    return params


def _parse_dataset_response(response: httpx.Response, actor_slug: str) -> list[dict[str, Any]]:
    try:
        data = response.json()
    except ValueError as exc:
        raise ApifyAPIError(
            f"Actor '{actor_slug}' returned non-JSON response (HTTP {response.status_code}).",
            status_code=response.status_code,
            actor_slug=actor_slug,
            response_text=response.text[:500],
        ) from exc

    if isinstance(data, list):
        return [item if isinstance(item, dict) else {"value": item} for item in data]
    if isinstance(data, dict):
        if isinstance(data.get("items"), list):
            return [item if isinstance(item, dict) else {"value": item} for item in data["items"]]
        return [data]
    return [{"value": data}]


def _raise_for_status(response: httpx.Response, actor_slug: str) -> None:
    status = response.status_code
    if 200 <= status < 300:
        return
    snippet = response.text[:500]
    if status in (401, 403):
        raise ApifyAuthError(
            f"Authentication failed for Actor '{actor_slug}' (HTTP {status}). "
            f"Check your APIFY_TOKEN at https://console.apify.com/account/integrations. Response: {snippet}"
        )
    if status == 429:
        raise ApifyRateLimitError(
            f"Rate limit exceeded for Actor '{actor_slug}' (HTTP 429). Response: {snippet}"
        )
    raise ApifyAPIError(
        f"Apify API error for Actor '{actor_slug}' (HTTP {status}): {snippet}",
        status_code=status,
        actor_slug=actor_slug,
        response_text=snippet,
    )


def _clean_kwargs(values: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
    merged = {k: v for k, v in values.items() if v is not None}
    for k, v in extra.items():
        if v is not None:
            merged[k] = v
    return merged


def _snake_to_camel(name: str) -> str:
    parts = name.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:] if part)


def _clean_camel_kwargs(extra: dict[str, Any], **values: Any) -> dict[str, Any]:
    """Convert non-None snake_case kwargs to camelCase Actor input keys."""
    mapped: dict[str, Any] = {}
    for key, value in values.items():
        if value is None:
            continue
        camel_key = _snake_to_camel(key)
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
            mapped[camel_key] = list(value)
        else:
            mapped[camel_key] = value
    for key, value in extra.items():
        if value is not None:
            mapped[key] = value
    return mapped


class _BaseClient:
    """Shared configuration and helpers for sync and async SDK clients."""

    def __init__(
        self,
        token: str | None = None,
        *,
        base_url: str = APIFY_API_BASE_URL,
        timeout: float = 120.0,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        auth_mode: Literal["bearer", "query"] = "bearer",
    ) -> None:
        resolved_token = token or os.environ.get("APIFY_TOKEN")
        if not resolved_token or not resolved_token.strip():
            raise ApifyAuthError(
                "Missing Apify API token. Pass token='apify_api_...' or set the APIFY_TOKEN environment variable. "
                f"Browse all 216 Actors at {APIFY_STORE_PROFILE_URL}."
            )
        self.token = resolved_token.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max(0, max_retries)
        self.backoff_factor = max(0.0, backoff_factor)
        self.auth_mode = auth_mode

    def _default_headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "apify-b2b-leads-python/1.0.0",
        }
        if self.auth_mode == "bearer":
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _actor_url(self, slug: str) -> str:
        spec = get_actor(slug)
        return f"{self.base_url}/acts/{spec.actor_id}/run-sync-get-dataset-items"

    def estimate_cost(self, actor_slug: str, items: int) -> CostEstimate:
        """Estimate Pay-Per-Event USD cost for running ``actor_slug`` for ``items`` results."""
        return estimate_actor_cost(actor_slug, items)


class B2BLeadsClient(_BaseClient):
    """Synchronous Python SDK client for all 216 ``murmuring_booth`` Apify Actors."""

    def __init__(
        self,
        token: str | None = None,
        *,
        base_url: str = APIFY_API_BASE_URL,
        timeout: float = 120.0,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        auth_mode: Literal["bearer", "query"] = "bearer",
        transport: httpx.BaseTransport | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            token=token,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            backoff_factor=backoff_factor,
            auth_mode=auth_mode,
        )
        self._owns_client = client is None
        self._client = client or httpx.Client(
            headers=self._default_headers(),
            timeout=self.timeout,
            transport=transport,
        )

    def __enter__(self) -> B2BLeadsClient:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying ``httpx.Client`` if owned by this instance."""
        if self._owns_client:
            self._client.close()

    def run_actor(
        self,
        actor_slug: str,
        actor_input: Mapping[str, Any] | None = None,
        *,
        merge_defaults: bool = True,
        timeout_secs: int | None = None,
        memory_mbytes: int | None = None,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Execute an Apify Actor synchronously and return its dataset items."""
        spec = get_actor(actor_slug)
        url = self._actor_url(spec.slug)
        payload = _build_payload(spec.slug, actor_input, merge_defaults=merge_defaults)
        params = _build_query_params(
            token=self.token,
            auth_mode=self.auth_mode,
            timeout_secs=timeout_secs,
            memory_mbytes=memory_mbytes,
            limit=limit,
        )

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.post(
                    url,
                    json=payload,
                    params=params or None,
                    headers=self._default_headers(),
                )
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    time.sleep(self.backoff_factor * (2**attempt))
                    continue
                raise ApifyAPIError(
                    f"Network error calling Actor '{spec.slug}' after {self.max_retries + 1} attempts: {exc}",
                    actor_slug=spec.slug,
                ) from exc

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                time.sleep(self.backoff_factor * (2**attempt))
                continue

            _raise_for_status(response, spec.slug)
            return _parse_dataset_response(response, spec.slug)

        raise ApifyAPIError(
            f"Actor '{spec.slug}' failed after {self.max_retries + 1} attempts.",
            actor_slug=spec.slug,
        ) from last_exc

    # --- 216 Typed Convenience Methods ---

    def scrape_unified_ats_jobs(
        self,
        companies: Sequence[str],
        *,
        keywords: Sequence[str] | None = None,
        remote_only: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``unified-ats-jobs-scraper`` for Greenhouse, Lever & Ashby career boards."""
        return self.run_actor(
            "unified-ats-jobs-scraper",
            _clean_kwargs(
                {
                    "companies": list(companies),
                    "keywords": list(keywords) if keywords is not None else None,
                    "remoteOnly": remote_only,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def scrape_shopify_leads_catalog(
        self,
        store_urls: Sequence[str],
        *,
        max_products_per_store: int | None = None,
        include_marketing_stack: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``shopify-leads-catalog`` for Shopify SKUs, verified emails & marketing stack."""
        return self.run_actor(
            "shopify-leads-catalog",
            _clean_kwargs(
                {
                    "storeUrls": list(store_urls),
                    "maxProductsPerStore": max_products_per_store,
                    "includeMarketingStack": include_marketing_stack,
                },
                extra_input,
            ),
        )

    def scrape_appstore_aso_reviews(
        self,
        app_ids: Sequence[str],
        *,
        countries: Sequence[str] | None = None,
        max_reviews: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``appstore-aso-reviews`` for Apple App Store ASO metadata & customer reviews."""
        return self.run_actor(
            "appstore-aso-reviews",
            _clean_kwargs(
                {
                    "appIds": list(app_ids),
                    "countries": list(countries) if countries is not None else None,
                    "maxReviews": max_reviews,
                },
                extra_input,
            ),
        )

    def scrape_google_play_reviews(
        self,
        app_ids: Sequence[str],
        *,
        country: str | None = None,
        max_reviews: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``google-play-reviews-intel`` for Google Play app metrics & reviews."""
        return self.run_actor(
            "google-play-reviews-intel",
            _clean_kwargs(
                {
                    "appIds": list(app_ids),
                    "country": country,
                    "maxReviews": max_reviews,
                },
                extra_input,
            ),
        )

    def find_substack_creator_leads(
        self,
        queries: Sequence[str],
        *,
        categories: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``substack-creator-leads`` for Substack newsletter creators & emails."""
        return self.run_actor(
            "substack-creator-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "categories": list(categories) if categories is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_sec_form_d_startups(
        self,
        *,
        days_back: int | None = None,
        min_amount_raised: float | None = None,
        states: Sequence[str] | None = None,
        industry_groups: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form-d-startup-leads`` for SEC EDGAR Form D funded US startups."""
        return self.run_actor(
            "sec-form-d-startup-leads",
            _clean_kwargs(
                {
                    "daysBack": days_back,
                    "minAmountRaised": min_amount_raised,
                    "states": list(states) if states is not None else None,
                    "industryGroups": list(industry_groups) if industry_groups is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_yc_startup_founders(
        self,
        *,
        batches: Sequence[str] | None = None,
        industries: Sequence[str] | None = None,
        is_hiring: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``yc-startup-founder-leads`` for Y Combinator startups & founder socials."""
        return self.run_actor(
            "yc-startup-founder-leads",
            _clean_kwargs(
                {
                    "batches": list(batches) if batches is not None else None,
                    "industries": list(industries) if industries is not None else None,
                    "isHiring": is_hiring,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def enrich_domain_contacts(
        self,
        domains: Sequence[str],
        *,
        max_pages_per_domain: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``domain-contact-tech-leads`` for B2B emails, phones, socials & 35+ tech stack."""
        return self.run_actor(
            "domain-contact-tech-leads",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "maxPagesPerDomain": max_pages_per_domain,
                },
                extra_input,
            ),
        )

    def scrape_chrome_webstore_intel(
        self,
        queries: Sequence[str],
        *,
        min_users: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``chrome-webstore-intel`` for Chrome extension stats, emails & staleness flags."""
        return self.run_actor(
            "chrome-webstore-intel",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "minUsers": min_users,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_clinical_trials_sponsors(
        self,
        conditions: Sequence[str],
        *,
        status: str | None = None,
        phases: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``clinical-trials-sponsor-leads`` for ClinicalTrials.gov v2 sponsors & PIs."""
        return self.run_actor(
            "clinical-trials-sponsor-leads",
            _clean_kwargs(
                {
                    "conditions": list(conditions),
                    "status": status,
                    "phases": list(phases) if phases is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_podcast_host_emails(
        self,
        queries: Sequence[str],
        *,
        country: str | None = None,
        active_within_days: int | None = None,
        require_email: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``podcast-host-email-leads`` for Apple Podcasts + RSS direct host emails."""
        return self.run_actor(
            "podcast-host-email-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "country": country,
                    "activeWithinDays": active_within_days,
                    "requireEmail": require_email,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def scrape_woocommerce_leads_catalog(
        self,
        store_urls: Sequence[str],
        *,
        max_products_per_store: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``woocommerce-leads-catalog`` for WooCommerce catalogs, emails & WP stack."""
        return self.run_actor(
            "woocommerce-leads-catalog",
            _clean_kwargs(
                {
                    "storeUrls": list(store_urls),
                    "maxProductsPerStore": max_products_per_store,
                },
                extra_input,
            ),
        )

    def monitor_google_news_pr(
        self,
        queries: Sequence[str],
        *,
        countries: Sequence[str] | None = None,
        language: str | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``google-news-pr-monitor`` for multi-country Google News PR monitoring."""
        return self.run_actor(
            "google-news-pr-monitor",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "countries": list(countries) if countries is not None else None,
                    "language": language,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def fetch_remote_jobs_mega_feed(
        self,
        *,
        keywords: Sequence[str] | None = None,
        sources: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``remote-jobs-mega-feed`` for Remotive, Arbeitnow, Jobicy & Himalayas jobs."""
        return self.run_actor(
            "remote-jobs-mega-feed",
            _clean_kwargs(
                {
                    "keywords": list(keywords) if keywords is not None else None,
                    "sources": list(sources) if sources is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def audit_domain_dmarc_security(
        self,
        domains: Sequence[str],
        *,
        include_whois: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``domain-whois-dns-security`` for ICANN RDAP & MX/SPF/DMARC risk audits."""
        return self.run_actor(
            "domain-whois-dns-security",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "includeWhois": include_whois,
                },
                extra_input,
            ),
        )

    def find_hn_hiring_launches(
        self,
        *,
        mode: str | None = None,
        keywords: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``hn-hiring-launch-leads`` for Hacker News Who-Is-Hiring & Show HN leads."""
        return self.run_actor(
            "hn-hiring-launch-leads",
            _clean_kwargs(
                {
                    "mode": mode,
                    "keywords": list(keywords) if keywords is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_us_federal_contracts(
        self,
        *,
        keywords: Sequence[str] | None = None,
        naics_codes: Sequence[str] | None = None,
        min_award_amount: float | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``us-federal-contract-leads`` for USAspending.gov federal contract winners."""
        return self.run_actor(
            "us-federal-contract-leads",
            _clean_kwargs(
                {
                    "keywords": list(keywords) if keywords is not None else None,
                    "naicsCodes": list(naics_codes) if naics_codes is not None else None,
                    "minAwardAmount": min_award_amount,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def analyze_youtube_videos(
        self,
        *,
        video_urls: Sequence[str] | None = None,
        search_queries: Sequence[str] | None = None,
        extract_sponsors: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``youtube-video-intel-api`` for video metadata, captions, sponsors & emails."""
        return self.run_actor(
            "youtube-video-intel-api",
            _clean_kwargs(
                {
                    "videoUrls": list(video_urls) if video_urls is not None else None,
                    "searchQueries": list(search_queries) if search_queries is not None else None,
                    "extractSponsors": extract_sponsors,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def monitor_openfda_recalls(
        self,
        *,
        product_types: Sequence[str] | None = None,
        search: str | None = None,
        days_back: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-recalls-intel`` for OpenFDA drug, device & food recall feeds."""
        return self.run_actor(
            "openfda-recalls-intel",
            _clean_kwargs(
                {
                    "productTypes": list(product_types) if product_types is not None else None,
                    "search": search,
                    "daysBack": days_back,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_devtools_maintainers(
        self,
        queries: Sequence[str],
        *,
        registries: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``devtools-maintainer-leads`` for npm, PyPI & Docker Hub maintainer emails."""
        return self.run_actor(
            "devtools-maintainer-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "registries": list(registries) if registries is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_arxiv_openalex_researchers(
        self,
        queries: Sequence[str],
        *,
        from_year: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``arxiv-openalex-researchers`` for ArXiv/OpenAlex papers, ORCID & R&D labs."""
        return self.run_actor(
            "arxiv-openalex-researchers",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "fromYear": from_year,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def fetch_dexscreener_tokens(
        self,
        *,
        chains: Sequence[str] | None = None,
        queries: Sequence[str] | None = None,
        min_liquidity_usd: float | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``dexscreener-token-intel`` for new crypto tokens, liquidity & socials."""
        return self.run_actor(
            "dexscreener-token-intel",
            _clean_kwargs(
                {
                    "chains": list(chains) if chains is not None else None,
                    "queries": list(queries) if queries is not None else None,
                    "minLiquidityUsd": min_liquidity_usd,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def find_mastodon_fediverse_leads(
        self,
        hashtags: Sequence[str],
        *,
        instances: Sequence[str] | None = None,
        verified_only: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``mastodon-fediverse-leads`` for Mastodon hashtags & verified rel=me sites."""
        return self.run_actor(
            "mastodon-fediverse-leads",
            _clean_kwargs(
                {
                    "hashtags": list(hashtags),
                    "instances": list(instances) if instances is not None else None,
                    "verifiedOnly": verified_only,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def extract_sitemap_jsonld(
        self,
        domains: Sequence[str],
        *,
        schema_types: Sequence[str] | None = None,
        max_urls_per_domain: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sitemap-jsonld-extractor`` for robots.txt/sitemap.xml & JSON-LD schemas."""
        return self.run_actor(
            "sitemap-jsonld-extractor",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "schemaTypes": list(schema_types) if schema_types is not None else None,
                    "maxUrlsPerDomain": max_urls_per_domain,
                },
                extra_input,
            ),
        )

    def find_devto_author_leads(
        self,
        tags: Sequence[str],
        *,
        top_days: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``devto-author-sponsor-leads`` for Dev.to top technical writers & socials."""
        return self.run_actor(
            "devto-author-sponsor-leads",
            _clean_kwargs(
                {
                    "tags": list(tags),
                    "topDays": top_days,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    def fetch_sec_form4_insider_trades(
        self,
        *,
        tickers: Sequence[str] | None = None,
        search_query: str | None = None,
        transaction_codes: Sequence[str] | None = None,
        days_back: int | None = None,
        max_transactions: int | None = None,
        min_transaction_value_usd: float | None = None,
        include_derivatives: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form4-insider-trading`` for SEC EDGAR Form 4 executive insider transactions."""
        return self.run_actor(
            "sec-form4-insider-trading",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                search_query=search_query,
                transaction_codes=transaction_codes,
                days_back=days_back,
                max_transactions=max_transactions,
                min_transaction_value_usd=min_transaction_value_usd,
                include_derivatives=include_derivatives,
            ),
        )

    def fetch_sec_13f_holdings(
        self,
        *,
        manager_ciks: Sequence[str] | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        max_holdings_per_filing: int | None = None,
        max_filings: int | None = None,
        min_position_value_usd: int | None = None,
        include_amendments: bool | None = None,
        max_concurrency: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-13f-hedge-fund-holdings`` for Form 13F-HR institutional portfolio holdings.

        Pass ``manager_ciks=[]`` alongside ``search_query`` to discover filings purely via EFTS search.
        """
        return self.run_actor(
            "sec-13f-hedge-fund-holdings",
            _clean_camel_kwargs(
                extra_input,
                manager_ciks=manager_ciks,
                search_query=search_query,
                issuer_filter=issuer_filter,
                max_holdings_per_filing=max_holdings_per_filing,
                max_filings=max_filings,
                min_position_value_usd=min_position_value_usd,
                include_amendments=include_amendments,
                max_concurrency=max_concurrency,
            ),
        )

    def fetch_sec_8k_material_events(
        self,
        *,
        tickers: Sequence[str] | None = None,
        search_query: str | None = None,
        item_filter: Sequence[str] | None = None,
        days_back: int | None = None,
        max_filings: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-8k-material-events`` for Form 8-K M&A, cyber & executive events.

        Pass ``tickers=[]`` alongside ``search_query`` to run a market-wide EFTS search.
        """
        return self.run_actor(
            "sec-8k-material-events",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                search_query=search_query,
                item_filter=item_filter,
                days_back=days_back,
                max_filings=max_filings,
            ),
        )

    def find_worldbank_tenders(
        self,
        *,
        search_query: str | None = None,
        notice_types: Sequence[str] | None = None,
        country_filter: str | None = None,
        procurement_groups: Sequence[str] | None = None,
        max_notices: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``worldbank-procurement-tenders`` for World Bank tenders, RFPs & contract awards."""
        return self.run_actor(
            "worldbank-procurement-tenders",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                notice_types=notice_types,
                country_filter=country_filter,
                procurement_groups=procurement_groups,
                max_notices=max_notices,
            ),
        )

    def find_eu_ted_tenders(
        self,
        *,
        search_query: str | None = None,
        country_code: str | None = None,
        cpv_codes: Sequence[str] | None = None,
        active_only: bool | None = None,
        days_back: int | None = None,
        max_notices: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``eu-ted-public-tenders`` for EU TED v3 public procurement tenders & awards."""
        return self.run_actor(
            "eu-ted-public-tenders",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                country_code=country_code,
                cpv_codes=cpv_codes,
                active_only=active_only,
                days_back=days_back,
                max_notices=max_notices,
            ),
        )

    def fetch_nvd_cisa_kev_vulns(
        self,
        *,
        only_cisa_kev: bool | None = None,
        min_cvss_score: float | None = None,
        max_results: int | None = None,
        keyword_search: str | None = None,
        include_epss: bool | None = None,
        cvss_v3_severity: str | None = None,
        cve_id: str | None = None,
        nvd_api_key: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nvd-cisa-kev-vuln-intel`` for NIST NVD CVE 2.0, CISA KEV & EPSS compliance data."""
        return self.run_actor(
            "nvd-cisa-kev-vuln-intel",
            _clean_camel_kwargs(
                extra_input,
                only_cisa_kev=only_cisa_kev,
                min_cvss_score=min_cvss_score,
                max_results=max_results,
                keyword_search=keyword_search,
                include_epss=include_epss,
                cvss_v3_severity=cvss_v3_severity,
                cve_id=cve_id,
                nvd_api_key=nvd_api_key,
            ),
        )

    def find_crossref_grant_labs(
        self,
        *,
        search_query: str | None = None,
        funder_doi: str | None = None,
        from_pub_date: str | None = None,
        require_affiliation: bool | None = None,
        max_works: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``crossref-grant-funded-labs`` for grant-funded R&D labs, PIs, ORCIDs & funder DOIs."""
        return self.run_actor(
            "crossref-grant-funded-labs",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                funder_doi=funder_doi,
                from_pub_date=from_pub_date,
                require_affiliation=require_affiliation,
                max_works=max_works,
            ),
        )

    def resolve_wikidata_entities(
        self,
        *,
        tickers: Sequence[str] | None = None,
        company_names: Sequence[str] | None = None,
        discover_mode: bool | None = None,
        max_companies: int | None = None,
        require_lei_and_cik: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``wikidata-company-entity-graph`` for LEI, SEC CIK, ISIN & corporate parent trees."""
        return self.run_actor(
            "wikidata-company-entity-graph",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                company_names=company_names,
                discover_mode=discover_mode,
                max_companies=max_companies,
                require_lei_and_cik=require_lei_and_cik,
            ),
        )

    def extract_podcast_episode_sponsors(
        self,
        *,
        search_terms: Sequence[str] | None = None,
        rss_feed_urls: Sequence[str] | None = None,
        country: str | None = None,
        max_podcasts_per_term: int | None = None,
        max_episodes_per_podcast: int | None = None,
        only_sponsored_episodes: bool | None = None,
        resolve_sponsor_redirects: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``apple-podcasts-episode-sponsors`` for podcast sponsors, promo codes & host emails.

        Pass ``search_terms=[]`` when querying solely via ``rss_feed_urls``.
        """
        return self.run_actor(
            "apple-podcasts-episode-sponsors",
            _clean_camel_kwargs(
                extra_input,
                search_terms=search_terms,
                rss_feed_urls=rss_feed_urls,
                country=country,
                max_podcasts_per_term=max_podcasts_per_term,
                max_episodes_per_podcast=max_episodes_per_podcast,
                only_sponsored_episodes=only_sponsored_episodes,
                resolve_sponsor_redirects=resolve_sponsor_redirects,
            ),
        )

    def scrape_firefox_cross_market_addons(
        self,
        *,
        search_queries: Sequence[str] | None = None,
        category: str | None = None,
        sort_by: str | None = None,
        min_daily_users: int | None = None,
        max_addons_per_query: int | None = None,
        check_chrome_store: bool | None = None,
        stale_only: bool | None = None,
        stale_min_users: int | None = None,
        stale_days_threshold: int | None = None,
        locale: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``chrome-firefox-addon-cross-market`` for Firefox Add-ons & Chrome cross-market deal intel."""
        return self.run_actor(
            "chrome-firefox-addon-cross-market",
            _clean_camel_kwargs(
                extra_input,
                search_queries=search_queries,
                category=category,
                sort_by=sort_by,
                min_daily_users=min_daily_users,
                max_addons_per_query=max_addons_per_query,
                check_chrome_store=check_chrome_store,
                stale_only=stale_only,
                stale_min_users=stale_min_users,
                stale_days_threshold=stale_days_threshold,
                locale=locale,
            ),
        )

    def find_nih_biotech_grants(
        self,
        *,
        search_query: str | None = None,
        fiscal_years: Sequence[int] | None = None,
        min_award_amount_usd: int | None = None,
        small_business_only: bool | None = None,
        max_projects: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nih-reporter-biotech-grants`` for NIH RePORTER funded biotech labs, PIs & SBIR/STTR awards."""
        return self.run_actor(
            "nih-reporter-biotech-grants",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                fiscal_years=fiscal_years,
                min_award_amount_usd=min_award_amount_usd,
                small_business_only=small_business_only,
                max_projects=max_projects,
            ),
        )

    def monitor_federal_register(
        self,
        *,
        search_query: str | None = None,
        document_types: Sequence[str] | None = None,
        days_back: int | None = None,
        max_documents: int | None = None,
        agencies: Sequence[str] | None = None,
        cfr_title: str | None = None,
        significant_only: bool | None = None,
        open_comments_only: bool | None = None,
        sort_order: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``federal-register-reg-intel`` for US Federal Register rules, EOs, CFR citations & dockets."""
        return self.run_actor(
            "federal-register-reg-intel",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                document_types=document_types,
                days_back=days_back,
                max_documents=max_documents,
                agencies=agencies,
                cfr_title=cfr_title,
                significant_only=significant_only,
                open_comments_only=open_comments_only,
                sort_order=sort_order,
            ),
        )

    def fetch_epa_echo_compliance(
        self,
        *,
        states: Sequence[str] | None = None,
        only_with_violations: bool | None = None,
        facility_name_filter: str | None = None,
        max_facilities: int | None = None,
        sort_by: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``epa-echo-compliance-intel`` for US EPA ECHO facility violations, penalties & enforcement."""
        return self.run_actor(
            "epa-echo-compliance-intel",
            _clean_camel_kwargs(
                extra_input,
                states=states,
                only_with_violations=only_with_violations,
                facility_name_filter=facility_name_filter,
                max_facilities=max_facilities,
                sort_by=sort_by,
            ),
        )

    def monitor_openfda_maude_events(
        self,
        *,
        search_query: str | None = None,
        event_type: str | None = None,
        max_events: int | None = None,
        manufacturer_name: str | None = None,
        product_code: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        openfda_api_key: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-maude-device-events`` for FDA MAUDE medical device malfunctions, injuries & deaths."""
        return self.run_actor(
            "openfda-maude-device-events",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                event_type=event_type,
                max_events=max_events,
                manufacturer_name=manufacturer_name,
                product_code=product_code,
                date_from=date_from,
                date_to=date_to,
                openfda_api_key=openfda_api_key,
            ),
        )

    def scrape_clinicaltrials_biotech(
        self,
        *,
        search_term: str | None = None,
        condition: str | None = None,
        sponsor: str | None = None,
        overall_status: str | None = None,
        phases: Sequence[str] | None = None,
        max_studies: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``clinicaltrials-gov-biotech`` for ClinicalTrials.gov biotech pipeline, sponsors & site countries.

        Pass ``search_term=""`` to query purely by ``condition`` or ``sponsor``.
        """
        return self.run_actor(
            "clinicaltrials-gov-biotech",
            _clean_camel_kwargs(
                extra_input,
                search_term=search_term,
                condition=condition,
                sponsor=sponsor,
                overall_status=overall_status,
                phases=phases,
                max_studies=max_studies,
            ),
        )

    def fetch_sec_xbrl_facts(
        self,
        *,
        tickers: Sequence[str] | None = None,
        concepts: Sequence[str] | None = None,
        forms: Sequence[str] | None = None,
        min_fiscal_year: int | None = None,
        max_facts: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-xbrl-financial-facts`` for SEC EDGAR XBRL company financial facts from 10-K/10-Q filings.

        Pass ``concepts=[]`` to extract top core financial concepts or ``forms=[]`` for all filing forms.
        """
        return self.run_actor(
            "sec-xbrl-financial-facts",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                concepts=concepts,
                forms=forms,
                min_fiscal_year=min_fiscal_year,
                max_facts=max_facts,
            ),
        )

    def search_usaspending_contracts(
        self,
        *,
        days_back: int | None = None,
        search_query: str | None = None,
        min_award_amount_usd: float | None = None,
        award_type_codes: Sequence[str] | None = None,
        naics_codes: Sequence[str] | None = None,
        max_awards: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``usaspending-gov-contracts`` for USAspending.gov federal contracts, recipients, NAICS & awards."""
        return self.run_actor(
            "usaspending-gov-contracts",
            _clean_camel_kwargs(
                extra_input,
                days_back=days_back,
                search_query=search_query,
                min_award_amount_usd=min_award_amount_usd,
                award_type_codes=award_type_codes,
                naics_codes=naics_codes,
                max_awards=max_awards,
            ),
        )

    def scrape_cms_open_payments(
        self,
        *,
        program_year: int | None = None,
        payer_name: str | None = None,
        recipient_state: str | None = None,
        specialty: str | None = None,
        drug_or_device_name: str | None = None,
        min_amount_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``cms-open-payments-pharma`` for CMS Open Payments (Sunshine Act) pharma & MedTech payments.

        Pass ``payer_name=""`` to query across all reporting payers.
        """
        return self.run_actor(
            "cms-open-payments-pharma",
            _clean_camel_kwargs(
                extra_input,
                program_year=program_year,
                payer_name=payer_name,
                recipient_state=recipient_state,
                specialty=specialty,
                drug_or_device_name=drug_or_device_name,
                min_amount_usd=min_amount_usd,
                max_records=max_records,
            ),
        )

    def fetch_fdic_bank_financials(
        self,
        *,
        dataset: str | None = None,
        state_code: str | None = None,
        cert_number: str | None = None,
        bank_name: str | None = None,
        active_only: bool | None = None,
        min_asset_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-financials`` for FDIC BankFind institutions, quarterly Call Reports & bank failures."""
        return self.run_actor(
            "fdic-bank-financials",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                state_code=state_code,
                cert_number=cert_number,
                bank_name=bank_name,
                active_only=active_only,
                min_asset_usd=min_asset_usd,
                max_records=max_records,
            ),
        )

    def fetch_treasury_fiscal_data(
        self,
        *,
        dataset: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        security_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-fiscal-debt`` for U.S. Treasury Debt to the Penny, interest rates, auctions & MTS data."""
        return self.run_actor(
            "treasury-fiscal-debt",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                start_date=start_date,
                end_date=end_date,
                security_filter=security_filter,
                max_records=max_records,
            ),
        )

    def scrape_openfda_recalls_events(
        self,
        *,
        dataset: str | None = None,
        search_query: str | None = None,
        classification: str | None = None,
        status: str | None = None,
        state_code: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-fda-recalls-events`` for OpenFDA drug, device & food recalls plus MAUDE device events."""
        return self.run_actor(
            "openfda-fda-recalls-events",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                search_query=search_query,
                classification=classification,
                status=status,
                state_code=state_code,
                max_records=max_records,
            ),
        )

    def search_nih_biomed_grants(
        self,
        *,
        search_text: str | None = None,
        fiscal_year: int | None = None,
        org_state: str | None = None,
        min_award_amount: int | None = None,
        active_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nih-reporter-biomed-grants`` for NIH RePORTER v2 biomedical grants, PI contacts & budgets."""
        return self.run_actor(
            "nih-reporter-biomed-grants",
            _clean_camel_kwargs(
                extra_input,
                search_text=search_text,
                fiscal_year=fiscal_year,
                org_state=org_state,
                min_award_amount=min_award_amount,
                active_only=active_only,
                max_records=max_records,
            ),
        )

    def fetch_federal_register_rules(
        self,
        *,
        document_type: str | None = None,
        search_term: str | None = None,
        agency_slug: str | None = None,
        published_since: str | None = None,
        significant_only: bool | None = None,
        sort_order: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``federal-register-regulations`` for US Federal Register rules, notices, CFR citations & dockets."""
        return self.run_actor(
            "federal-register-regulations",
            _clean_camel_kwargs(
                extra_input,
                document_type=document_type,
                search_term=search_term,
                agency_slug=agency_slug,
                published_since=published_since,
                significant_only=significant_only,
                sort_order=sort_order,
                max_records=max_records,
            ),
        )

    def fetch_gleif_lei_records(
        self,
        *,
        entity_name: str | None = None,
        fulltext_query: str | None = None,
        country: str | None = None,
        registration_status: str | None = None,
        entity_status: str | None = None,
        resolve_parents: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``gleif-corporate-lei-graph`` for GLEIF LEI records, BIC/MIC codes & parent ownership graphs."""
        return self.run_actor(
            "gleif-corporate-lei-graph",
            _clean_camel_kwargs(
                extra_input,
                entity_name=entity_name,
                fulltext_query=fulltext_query,
                country=country,
                registration_status=registration_status,
                entity_status=entity_status,
                resolve_parents=resolve_parents,
                max_records=max_records,
            ),
        )

    def search_propublica_990_orgs(
        self,
        *,
        query: str | None = None,
        state_code: str | None = None,
        ntee_group: int | None = None,
        subsection_code: int | None = None,
        fetch_latest_filing: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``propublica-nonprofit-990`` for ProPublica IRS Form 990/990-EZ/990-PF nonprofit financials."""
        return self.run_actor(
            "propublica-nonprofit-990",
            _clean_camel_kwargs(
                extra_input,
                query=query,
                state_code=state_code,
                ntee_group=ntee_group,
                subsection_code=subsection_code,
                fetch_latest_filing=fetch_latest_filing,
                max_records=max_records,
            ),
        )

    def search_europepmc_publications(
        self,
        *,
        search_query: str | None = None,
        pub_year: int | None = None,
        open_access_only: bool | None = None,
        has_grant_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``europepmc-biomed-publications`` for Europe PMC biomedical papers, affiliations & grants."""
        return self.run_actor(
            "europepmc-biomed-publications",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                pub_year=pub_year,
                open_access_only=open_access_only,
                has_grant_only=has_grant_only,
                max_records=max_records,
            ),
        )

    def fetch_sec_form_d_offerings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        include_amendments: bool | None = None,
        min_offering_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form-d-reg-d-offerings`` for SEC EDGAR Form D & D/A Reg D private placement XML filings."""
        return self.run_actor(
            "sec-form-d-reg-d-offerings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                include_amendments=include_amendments,
                min_offering_usd=min_offering_usd,
                max_records=max_records,
            ),
        )

    def fetch_defillama_tvl_yields(
        self,
        *,
        dataset: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_or_project: str | None = None,
        stablecoin_only: bool | None = None,
        min_tvl_usd: float | None = None,
        min_apy_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-yields-tvl-intel`` for DefiLlama DeFi protocol TVL & cross-chain yield pool APYs."""
        return self.run_actor(
            "defillama-yields-tvl-intel",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                search_query=search_query,
                chain_filter=chain_filter,
                category_or_project=category_or_project,
                stablecoin_only=stablecoin_only,
                min_tvl_usd=min_tvl_usd,
                min_apy_pct=min_apy_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_cpsc_recalls(
        self,
        *,
        recall_date_start: str | None = None,
        recall_date_end: str | None = None,
        search_query: str | None = None,
        product_name: str | None = None,
        manufacturer: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``cpsc-product-recalls`` for US CPSC SaferProducts.gov consumer product recalls & hazards."""
        return self.run_actor(
            "cpsc-product-recalls",
            _clean_camel_kwargs(
                extra_input,
                recall_date_start=recall_date_start,
                recall_date_end=recall_date_end,
                search_query=search_query,
                product_name=product_name,
                manufacturer=manufacturer,
                max_records=max_records,
            ),
        )

    def search_arxiv_preprints(
        self,
        *,
        category: str | None = None,
        search_query: str | None = None,
        sort_by: str | None = None,
        sort_order: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``arxiv-ai-research-preprints`` for arXiv AI, ML, NLP, CV & quant research preprints.

        Pass ``category=""`` alongside ``search_query`` to search across all arXiv categories.
        """
        return self.run_actor(
            "arxiv-ai-research-preprints",
            _clean_camel_kwargs(
                extra_input,
                category=category,
                search_query=search_query,
                sort_by=sort_by,
                sort_order=sort_order,
                max_records=max_records,
            ),
        )

    def search_openfda_drug_approvals(
        self,
        *,
        application_type: str | None = None,
        search_query: str | None = None,
        sponsor_name: str | None = None,
        brand_name: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-drugs-approvals-nda`` for FDA Drugs@FDA NDA, ANDA & BLA drug approvals."""
        return self.run_actor(
            "openfda-drugs-approvals-nda",
            _clean_camel_kwargs(
                extra_input,
                application_type=application_type,
                search_query=search_query,
                sponsor_name=sponsor_name,
                brand_name=brand_name,
                max_records=max_records,
            ),
        )

    def fetch_sec_s1_ipo_filings(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s1-ipo-filings`` for SEC EDGAR S-1, S-1/A, F-1 & 424B4 IPO registration filings."""
        return self.run_actor(
            "sec-s1-ipo-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    def fetch_usgs_seismic_events(
        self,
        *,
        lookback_days: int | None = None,
        min_magnitude: float | None = None,
        max_magnitude: float | None = None,
        alert_level: str | None = None,
        tsunami_only: bool | None = None,
        order_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``usgs-earthquakes-catastrophe`` for USGS global earthquakes, tsunamis & PAGER catastrophe alerts."""
        return self.run_actor(
            "usgs-earthquakes-catastrophe",
            _clean_camel_kwargs(
                extra_input,
                lookback_days=lookback_days,
                min_magnitude=min_magnitude,
                max_magnitude=max_magnitude,
                alert_level=alert_level,
                tsunami_only=tsunami_only,
                order_by=order_by,
                max_records=max_records,
            ),
        )

    def search_huggingface_hub(
        self,
        *,
        resource_type: str | None = None,
        search_query: str | None = None,
        author_filter: str | None = None,
        pipeline_tag: str | None = None,
        sort_by: str | None = None,
        min_likes: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``huggingface-models-spaces-intel`` for HuggingFace Hub trending AI models & Spaces analytics."""
        return self.run_actor(
            "huggingface-models-spaces-intel",
            _clean_camel_kwargs(
                extra_input,
                resource_type=resource_type,
                search_query=search_query,
                author_filter=author_filter,
                pipeline_tag=pipeline_tag,
                sort_by=sort_by,
                min_likes=min_likes,
                max_records=max_records,
            ),
        )

    def audit_osv_package_vulns(
        self,
        *,
        packages: Sequence[str] | None = None,
        ecosystem: str | None = None,
        severity_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``osv-supply-chain-vuln-intel`` for OSV.dev open-source supply chain CVE & SBOM compliance audits."""
        return self.run_actor(
            "osv-supply-chain-vuln-intel",
            _clean_camel_kwargs(
                extra_input,
                packages=packages,
                ecosystem=ecosystem,
                severity_filter=severity_filter,
                max_records=max_records,
            ),
        )

    def scrape_openfda_faers_events(
        self,
        *,
        search_query: str | None = None,
        drug_name: str | None = None,
        reaction_term: str | None = None,
        country_code: str | None = None,
        serious_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-faers-drug-events`` for OpenFDA FAERS drug adverse event safety reports & reactions."""
        return self.run_actor(
            "openfda-faers-drug-events",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                drug_name=drug_name,
                reaction_term=reaction_term,
                country_code=country_code,
                serious_only=serious_only,
                max_records=max_records,
            ),
        )

    def scrape_npm_maintainer_leads(
        self,
        *,
        search_query: str | None = None,
        keyword_filter: str | None = None,
        author_filter: str | None = None,
        maintainer_filter: str | None = None,
        min_monthly_downloads: int | None = None,
        require_email: bool | None = None,
        require_repository: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``npm-registry-maintainer-leads`` for npm package download metrics & maintainer email leads."""
        return self.run_actor(
            "npm-registry-maintainer-leads",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                keyword_filter=keyword_filter,
                author_filter=author_filter,
                maintainer_filter=maintainer_filter,
                min_monthly_downloads=min_monthly_downloads,
                require_email=require_email,
                require_repository=require_repository,
                max_records=max_records,
            ),
        )

    def search_sec_10k_10q_filings(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-10k-10q-filings`` for SEC EDGAR 10-K, 10-Q & 20-F public earnings filings."""
        return self.run_actor(
            "sec-10k-10q-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    def fetch_pubchem_compounds(
        self,
        *,
        compound_names: Sequence[str] | None = None,
        formula_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``pubchem-pharma-compounds`` for NIH PubChem pharmaceutical compounds & molecular properties.

        Pass ``compound_names=[]`` alongside ``formula_query`` to query purely by molecular formula.
        """
        return self.run_actor(
            "pubchem-pharma-compounds",
            _clean_camel_kwargs(
                extra_input,
                compound_names=compound_names,
                formula_query=formula_query,
                max_records=max_records,
            ),
        )

    def scrape_sec_13d_activist_holdings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        state_filter: str | None = None,
        min_percent_ownership: float | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-13d-activist-holdings`` for SEC EDGAR Schedule 13D & 13G activist ownership XML filings."""
        return self.run_actor(
            "sec-13d-activist-holdings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                state_filter=state_filter,
                min_percent_ownership=min_percent_ownership,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    def scrape_crates_io_rust(
        self,
        *,
        search_query: str | None = None,
        sort_by: str | None = None,
        min_downloads: int | None = None,
        exclude_yanked: bool | None = None,
        include_owners: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``crates-io-rust-ecosystem`` for Crates.io Rust packages, download metrics & GitHub maintainer leads."""
        return self.run_actor(
            "crates-io-rust-ecosystem",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                sort_by=sort_by,
                min_downloads=min_downloads,
                exclude_yanked=exclude_yanked,
                include_owners=include_owners,
                max_records=max_records,
            ),
        )

    def search_ror_organizations(
        self,
        *,
        org_type: str | None = None,
        country_code: str | None = None,
        search_query: str | None = None,
        status_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``ror-research-org-graph`` for ROR v2 research organizations, parent graphs & FundRef/ISNI/Wikidata IDs."""
        return self.run_actor(
            "ror-research-org-graph",
            _clean_camel_kwargs(
                extra_input,
                org_type=org_type,
                country_code=country_code,
                search_query=search_query,
                status_filter=status_filter,
                max_records=max_records,
            ),
        )

    def search_sec_def14a_proxies(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-def14a-proxy-comp`` for SEC EDGAR DEF 14A, DEFM14A merger & DFAN14A activist proxy filings."""
        return self.run_actor(
            "sec-def14a-proxy-comp",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    def search_dockerhub_containers(
        self,
        *,
        search_query: str | None = None,
        min_pull_count: int | None = None,
        official_only: bool | None = None,
        automated_only: bool | None = None,
        enrich_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``dockerhub-container-intel`` for Docker Hub container pull counts, stars & DevTool adoption metrics."""
        return self.run_actor(
            "dockerhub-container-intel",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                min_pull_count=min_pull_count,
                official_only=official_only,
                automated_only=automated_only,
                enrich_details=enrich_details,
                max_records=max_records,
            ),
        )

    def search_nuget_packages(
        self,
        *,
        search_query: str | None = None,
        package_type: str | None = None,
        include_prerelease: bool | None = None,
        min_downloads: int | None = None,
        verified_only: bool | None = None,
        vulnerable_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nuget-dotnet-packages`` for NuGet .NET package downloads, verified owners & CVE vulnerability audits."""
        return self.run_actor(
            "nuget-dotnet-packages",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                package_type=package_type,
                include_prerelease=include_prerelease,
                min_downloads=min_downloads,
                verified_only=verified_only,
                vulnerable_only=vulnerable_only,
                max_records=max_records,
            ),
        )

    def fetch_nhtsa_vehicle_recalls(
        self,
        *,
        data_type: str | None = None,
        makes: Sequence[str] | None = None,
        models: Sequence[str] | None = None,
        model_years: Sequence[int] | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nhtsa-vehicle-recalls`` for US DOT NHTSA vehicle safety recalls & owner complaints."""
        return self.run_actor(
            "nhtsa-vehicle-recalls",
            _clean_camel_kwargs(
                extra_input,
                data_type=data_type,
                makes=makes,
                models=models,
                model_years=model_years,
                max_records=max_records,
            ),
        )

    def fetch_wikimedia_brand_attention(
        self,
        *,
        mode: str | None = None,
        articles: Sequence[str] | None = None,
        project: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``wikimedia-brand-attention`` for Wikipedia brand pageview momentum, Wikidata QIDs & top trending pages."""
        return self.run_actor(
            "wikimedia-brand-attention",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                articles=articles,
                project=project,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    def scrape_rubygems_maintainers(
        self,
        *,
        search_query: str | None = None,
        min_downloads: int | None = None,
        include_owners: bool | None = None,
        require_source_repo: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``rubygems-maintainer-leads`` for RubyGems package metadata, MFA posture & maintainer handles."""
        return self.run_actor(
            "rubygems-maintainer-leads",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                min_downloads=min_downloads,
                include_owners=include_owners,
                require_source_repo=require_source_repo,
                max_records=max_records,
            ),
        )

    def scrape_pypi_package_stats(
        self,
        *,
        packages: Sequence[str] | None = None,
        min_monthly_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``pypistats-python-downloads`` for PyPI Python package download velocity, licenses & author emails."""
        return self.run_actor(
            "pypistats-python-downloads",
            _clean_camel_kwargs(
                extra_input,
                packages=packages,
                min_monthly_downloads=min_monthly_downloads,
                max_records=max_records,
            ),
        )

    def fetch_defillama_protocols(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        category: str | None = None,
        chain: str | None = None,
        min_tvl_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-protocols-tvl`` for DefiLlama DeFi protocol TVL, chains, changes & audit counts."""
        return self.run_actor(
            "defillama-protocols-tvl",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                category=category,
                chain=chain,
                min_tvl_usd=min_tvl_usd,
                max_records=max_records,
            ),
        )

    def fetch_nasa_eonet_hazards(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        days: int | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nasa-eonet-natural-hazards`` for NASA EONET live wildfires, cyclones, volcanoes & hazard feeds."""
        return self.run_actor(
            "nasa-eonet-natural-hazards",
            _clean_camel_kwargs(
                extra_input,
                status=status,
                category=category,
                days=days,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    def search_dexscreener_pools(
        self,
        *,
        mode: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_liquidity_usd: float | None = None,
        min_volume_24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``dexscreener-token-pools`` for live DexScreener DEX pools, liquidity, 24h volume & boosted tokens."""
        return self.run_actor(
            "dexscreener-token-pools",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                search_query=search_query,
                chain_filter=chain_filter,
                min_liquidity_usd=min_liquidity_usd,
                min_volume_24h_usd=min_volume_24h_usd,
                max_records=max_records,
            ),
        )

    def fetch_imf_weo_forecasts(
        self,
        *,
        indicator_code: str | None = None,
        country_codes: Sequence[str] | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        include_aggregates: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``imf-weo-macro-forecasts`` for IMF World Economic Outlook sovereign & regional macroeconomic forecasts."""
        return self.run_actor(
            "imf-weo-macro-forecasts",
            _clean_camel_kwargs(
                extra_input,
                indicator_code=indicator_code,
                country_codes=country_codes,
                start_year=start_year,
                end_year=end_year,
                include_aggregates=include_aggregates,
                max_records=max_records,
            ),
        )

    def scrape_hackernews_hiring_launches(
        self,
        *,
        mode: str | None = None,
        search_query: str | None = None,
        remote_only: bool | None = None,
        min_points: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``hackernews-yc-hiring-launches`` for Hacker News Who's Hiring startup jobs & Show HN product launches."""
        return self.run_actor(
            "hackernews-yc-hiring-launches",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                search_query=search_query,
                remote_only=remote_only,
                min_points=min_points,
                max_records=max_records,
            ),
        )

    def scrape_sec_form_c_crowdfunding(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form-c-crowdfunding`` for SEC EDGAR Form C startup crowdfunding & financials XML filings."""
        return self.run_actor(
            "sec-form-c-crowdfunding",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    def search_openfda_device_510k(
        self,
        *,
        search_query: str | None = None,
        advisory_committee: str | None = None,
        country_code: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-device-510k`` for OpenFDA 510(k) medical device clearances & applicant contacts."""
        return self.run_actor(
            "openfda-device-510k",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                advisory_committee=advisory_committee,
                country_code=country_code,
                max_records=max_records,
            ),
        )

    def fetch_geckoterminal_dex_pools(
        self,
        *,
        mode: str | None = None,
        network: str | None = None,
        min_liquidity_usd: float | None = None,
        min_volume_24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``geckoterminal-dex-pools`` for GeckoTerminal trending, top & new multi-chain DEX liquidity pools."""
        return self.run_actor(
            "geckoterminal-dex-pools",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                network=network,
                min_liquidity_usd=min_liquidity_usd,
                min_volume_24h_usd=min_volume_24h_usd,
                max_records=max_records,
            ),
        )

    def fetch_kraken_spot_markets(
        self,
        *,
        quote_currency: str | None = None,
        search_query: str | None = None,
        online_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``kraken-spot-markets`` for Kraken Pro spot orderbook spreads, VWAP & 24h volume."""
        return self.run_actor(
            "kraken-spot-markets",
            _clean_camel_kwargs(
                extra_input,
                quote_currency=quote_currency,
                search_query=search_query,
                online_only=online_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_orcid_scholars(
        self,
        *,
        search_query: str | None = None,
        affiliation_filter: str | None = None,
        require_affiliation: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``orcid-research-scholars`` for ORCID biotech & academic principal investigator profiles."""
        return self.run_actor(
            "orcid-research-scholars",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                affiliation_filter=affiliation_filter,
                require_affiliation=require_affiliation,
                max_records=max_records,
            ),
        )

    def search_zenodo_research(
        self,
        *,
        search_query: str | None = None,
        resource_type: str | None = None,
        access_right: str | None = None,
        sort_by: str | None = None,
        min_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``zenodo-open-research`` for CERN Zenodo open AI datasets, software & DOIs."""
        return self.run_actor(
            "zenodo-open-research",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                resource_type=resource_type,
                access_right=access_right,
                sort_by=sort_by,
                min_downloads=min_downloads,
                max_records=max_records,
            ),
        )

    def inspect_deps_dev_openssf(
        self,
        *,
        ecosystem: str | None = None,
        packages: Sequence[str] | None = None,
        include_dependencies: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``deps-dev-openssf-intel`` for Google deps.dev OpenSSF Scorecard & supply-chain risk intel."""
        return self.run_actor(
            "deps-dev-openssf-intel",
            _clean_camel_kwargs(
                extra_input,
                ecosystem=ecosystem,
                packages=packages,
                include_dependencies=include_dependencies,
                max_records=max_records,
            ),
        )

    def search_openfda_food_recalls(
        self,
        *,
        classification: str | None = None,
        status: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-food-enforcement`` for US FDA food recalls & enforcement actions."""
        return self.run_actor(
            "openfda-food-enforcement",
            _clean_camel_kwargs(
                extra_input,
                classification=classification,
                status=status,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    def fetch_nws_weather_alerts(
        self,
        *,
        severity: str | None = None,
        certainty: str | None = None,
        state_code: str | None = None,
        event_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nws-active-weather-alerts`` for live NOAA NWS active weather alerts & warnings."""
        return self.run_actor(
            "nws-active-weather-alerts",
            _clean_camel_kwargs(
                extra_input,
                severity=severity,
                certainty=certainty,
                state_code=state_code,
                event_filter=event_filter,
                max_records=max_records,
            ),
        )

    def fetch_coinbase_spot_markets(
        self,
        *,
        quote_currency: str | None = None,
        search_query: str | None = None,
        active_only: bool | None = None,
        min_volume_30d_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``coinbase-spot-market`` for Coinbase Exchange live spot markets, OHLC & 24h/30d volumes."""
        return self.run_actor(
            "coinbase-spot-market",
            _clean_camel_kwargs(
                extra_input,
                quote_currency=quote_currency,
                search_query=search_query,
                active_only=active_only,
                min_volume_30d_usd=min_volume_30d_usd,
                max_records=max_records,
            ),
        )

    def fetch_aviation_metar_weather(
        self,
        *,
        airport_codes: Sequence[str] | None = None,
        bbox: str | None = None,
        flight_category_filter: str | None = None,
        hours_back: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``aviationweather-metar-ops`` for NOAA/NWS airport METAR weather & VFR/IFR flight categories."""
        return self.run_actor(
            "aviationweather-metar-ops",
            _clean_camel_kwargs(
                extra_input,
                airport_codes=airport_codes,
                bbox=bbox,
                flight_category_filter=flight_category_filter,
                hours_back=hours_back,
                max_records=max_records,
            ),
        )

    def scrape_sec_form_144_sales(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        state_filter: str | None = None,
        min_market_value_usd: float | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form-144-insider-sales`` for SEC EDGAR Form 144 planned insider stock sales XML filings."""
        return self.run_actor(
            "sec-form-144-insider-sales",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                state_filter=state_filter,
                min_market_value_usd=min_market_value_usd,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    def fetch_frankfurter_ecb_fx(
        self,
        *,
        base_currency: str | None = None,
        target_currencies: Sequence[str] | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``frankfurter-ecb-fx-rates`` for ECB foreign exchange rates, daily series & volatility analytics."""
        return self.run_actor(
            "frankfurter-ecb-fx-rates",
            _clean_camel_kwargs(
                extra_input,
                base_currency=base_currency,
                target_currencies=target_currencies,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_apple_podcasts_charts(
        self,
        *,
        country: str | None = None,
        genre_filter: str | None = None,
        enrich_feeds: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``apple-podcasts-top-charts`` for Apple Podcasts top charts & batch-enriched RSS feed URLs."""
        return self.run_actor(
            "apple-podcasts-top-charts",
            _clean_camel_kwargs(
                extra_input,
                country=country,
                genre_filter=genre_filter,
                enrich_feeds=enrich_feeds,
                max_records=max_records,
            ),
        )

    def scrape_sec_reg_a_offerings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        tier_filter: str | None = None,
        min_aggregate_offering_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-reg-a-offerings`` for SEC EDGAR Regulation A+ (Form 1-A) mini-IPO offerings & financials."""
        return self.run_actor(
            "sec-reg-a-offerings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                tier_filter=tier_filter,
                min_aggregate_offering_usd=min_aggregate_offering_usd,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_reference_rates(
        self,
        *,
        rate_type: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-reference-rates`` for NY Fed SOFR, EFFR, OBFR, TGCR, BGCR & SOFRAI benchmark rates."""
        return self.run_actor(
            "nyfed-reference-rates",
            _clean_camel_kwargs(
                extra_input,
                rate_type=rate_type,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    def fetch_kraken_futures_funding(
        self,
        *,
        contract_tag: str | None = None,
        quote_filter: str | None = None,
        exclude_suspended: bool | None = None,
        min_volume_quote_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``kraken-futures-funding`` for Kraken Futures perpetual funding rates, basis & open interest."""
        return self.run_actor(
            "kraken-futures-funding",
            _clean_camel_kwargs(
                extra_input,
                contract_tag=contract_tag,
                quote_filter=quote_filter,
                exclude_suspended=exclude_suspended,
                min_volume_quote_usd=min_volume_quote_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_nport_holdings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        max_holdings_per_fund: int | None = None,
        min_holding_value_usd: float | None = None,
        asset_category_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-nport-fund-holdings`` for SEC EDGAR Form NPORT-P mutual fund & ETF portfolio holdings."""
        return self.run_actor(
            "sec-nport-fund-holdings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                max_holdings_per_fund=max_holdings_per_fund,
                min_holding_value_usd=min_holding_value_usd,
                asset_category_filter=asset_category_filter,
                max_records=max_records,
            ),
        )

    def fetch_deribit_options_iv(
        self,
        *,
        currency: str | None = None,
        option_type: str | None = None,
        min_open_interest: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``deribit-crypto-options-iv`` for Deribit crypto options chains, implied volatility & open interest."""
        return self.run_actor(
            "deribit-crypto-options-iv",
            _clean_camel_kwargs(
                extra_input,
                currency=currency,
                option_type=option_type,
                min_open_interest=min_open_interest,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_packagist_packages(
        self,
        *,
        search_query: str | None = None,
        package_type: str | None = None,
        min_downloads: int | None = None,
        include_details: bool | None = None,
        exclude_abandoned: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``packagist-php-packages`` for Packagist PHP Composer packages, download velocity & maintainers."""
        return self.run_actor(
            "packagist-php-packages",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                package_type=package_type,
                min_downloads=min_downloads,
                include_details=include_details,
                exclude_abandoned=exclude_abandoned,
                max_records=max_records,
            ),
        )

    def search_openfda_ndc_directory(
        self,
        *,
        product_type: str | None = None,
        search_query: str | None = None,
        labeler_name: str | None = None,
        finished_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-ndc-directory`` for US FDA Drug NDC Directory products, labelers & active ingredients."""
        return self.run_actor(
            "openfda-ndc-directory",
            _clean_camel_kwargs(
                extra_input,
                product_type=product_type,
                search_query=search_query,
                labeler_name=labeler_name,
                finished_only=finished_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_openfda_animal_vet_events(
        self,
        *,
        species: str | None = None,
        search_query: str | None = None,
        serious_only: bool | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-animal-vet-events`` for US FDA Animal & Veterinary adverse event safety reports."""
        return self.run_actor(
            "openfda-animal-vet-events",
            _clean_camel_kwargs(
                extra_input,
                species=species,
                search_query=search_query,
                serious_only=serious_only,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def fetch_homebrew_cli_analytics(
        self,
        *,
        package_kind: str | None = None,
        window: str | None = None,
        search_query: str | None = None,
        min_installs: int | None = None,
        include_metadata: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``homebrew-cli-analytics`` for Homebrew CLI formula & cask install analytics and metadata."""
        return self.run_actor(
            "homebrew-cli-analytics",
            _clean_camel_kwargs(
                extra_input,
                package_kind=package_kind,
                window=window,
                search_query=search_query,
                min_installs=min_installs,
                include_metadata=include_metadata,
                max_records=max_records,
            ),
        )

    def scrape_sec_ncen_fund_census(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        max_series_per_filing: int | None = None,
        min_total_series: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n-cen-fund-census`` for SEC EDGAR Form N-CEN mutual fund & ETF census filings."""
        return self.run_actor(
            "sec-n-cen-fund-census",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                max_series_per_filing=max_series_per_filing,
                min_total_series=min_total_series,
                max_records=max_records,
            ),
        )

    def fetch_treasury_debt_auctions(
        self,
        *,
        security_type: str | None = None,
        cusip: str | None = None,
        lookback_days: int | None = None,
        min_bid_to_cover: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-debt-auctions`` for US Treasury debt auctions, yields, CUSIPs & bid-to-cover ratios."""
        return self.run_actor(
            "treasury-debt-auctions",
            _clean_camel_kwargs(
                extra_input,
                security_type=security_type,
                cusip=cusip,
                lookback_days=lookback_days,
                min_bid_to_cover=min_bid_to_cover,
                max_records=max_records,
            ),
        )

    def search_epa_tri_facilities(
        self,
        *,
        state_abbr: str | None = None,
        search_query: str | None = None,
        exclude_closed: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``epa-tri-facilities`` for US EPA Toxics Release Inventory (TRI) facilities & contacts."""
        return self.run_actor(
            "epa-tri-facilities",
            _clean_camel_kwargs(
                extra_input,
                state_abbr=state_abbr,
                search_query=search_query,
                exclude_closed=exclude_closed,
                max_records=max_records,
            ),
        )

    def search_fdic_bank_failures(
        self,
        *,
        min_fail_year: int | None = None,
        state: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-failures`` for US FDIC BankFind failed bank records, acquirers & resolution costs."""
        return self.run_actor(
            "fdic-bank-failures",
            _clean_camel_kwargs(
                extra_input,
                min_fail_year=min_fail_year,
                state=state,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    def scrape_sec_nt_late_filings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_narrative: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-nt-late-filings`` for SEC Form NT 10-K & NT 10-Q late filing notifications & narratives."""
        return self.run_actor(
            "sec-nt-late-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_narrative=include_narrative,
                max_records=max_records,
            ),
        )

    def search_hex_elixir_packages(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_total_downloads: int | None = None,
        exclude_retired: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``hex-elixir-packages`` for Hex.pm Elixir & Erlang package metadata, downloads & licenses."""
        return self.run_actor(
            "hex-elixir-packages",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_total_downloads=min_total_downloads,
                exclude_retired=exclude_retired,
                max_records=max_records,
            ),
        )

    def fetch_polymarket_prediction_markets(
        self,
        *,
        market_status: str | None = None,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_volume_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``polymarket-prediction-markets`` for Polymarket Gamma prediction market odds, volume & liquidity."""
        return self.run_actor(
            "polymarket-prediction-markets",
            _clean_camel_kwargs(
                extra_input,
                market_status=market_status,
                sort_by=sort_by,
                search_query=search_query,
                min_volume_usd=min_volume_usd,
                max_records=max_records,
            ),
        )

    def fetch_kalshi_prediction_markets(
        self,
        *,
        status: str | None = None,
        search_query: str | None = None,
        event_ticker: str | None = None,
        exclude_parlays: bool | None = None,
        min_volume_contracts: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``kalshi-prediction-markets`` for Kalshi CFTC prediction market contracts, probabilities & volumes."""
        return self.run_actor(
            "kalshi-prediction-markets",
            _clean_camel_kwargs(
                extra_input,
                status=status,
                search_query=search_query,
                event_ticker=event_ticker,
                exclude_parlays=exclude_parlays,
                min_volume_contracts=min_volume_contracts,
                max_records=max_records,
            ),
        )

    def scrape_sec_25_nse_delistings(
        self,
        *,
        form_filter: str | None = None,
        exchange_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-25-nse-delistings`` for SEC EDGAR Form 25 & 25-NSE exchange stock delisting XML filings."""
        return self.run_actor(
            "sec-25-nse-delistings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                exchange_filter=exchange_filter,
                search_query=search_query,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def search_openfda_drug_enforcement(
        self,
        *,
        classification: str | None = None,
        status: str | None = None,
        search_query: str | None = None,
        state: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-drug-enforcement`` for FDA drug enforcement & pharma recall records."""
        return self.run_actor(
            "openfda-drug-enforcement",
            _clean_camel_kwargs(
                extra_input,
                classification=classification,
                status=status,
                search_query=search_query,
                state=state,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_tga_liquidity(
        self,
        *,
        account_filter: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-tga-liquidity`` for US Treasury TGA daily operating cash balances, deposits & withdrawals."""
        return self.run_actor(
            "treasury-tga-liquidity",
            _clean_camel_kwargs(
                extra_input,
                account_filter=account_filter,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    def scrape_sec_s3_shelf_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sic_code: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s3-shelf-registrations`` for SEC EDGAR Form S-3/S-3ASR shelf registrations & ATM dilution."""
        return self.run_actor(
            "sec-s3-shelf-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sic_code=sic_code,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_device_recalls(
        self,
        *,
        recall_status: str | None = None,
        search_query: str | None = None,
        product_code: str | None = None,
        state: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-device-recalls`` for US FDA medical device recalls, product codes & enforcement details."""
        return self.run_actor(
            "openfda-device-recalls",
            _clean_camel_kwargs(
                extra_input,
                recall_status=recall_status,
                search_query=search_query,
                product_code=product_code,
                state=state,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_openfda_food_adverse_events(
        self,
        *,
        outcome_filter: str | None = None,
        search_query: str | None = None,
        industry_name: str | None = None,
        date_range: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-food-adverse-events`` for US FDA CAERS food, dietary supplement & cosmetic adverse events."""
        return self.run_actor(
            "openfda-food-adverse-events",
            _clean_camel_kwargs(
                extra_input,
                outcome_filter=outcome_filter,
                search_query=search_query,
                industry_name=industry_name,
                date_range=date_range,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_form_15_deregistrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        exclude_abs_trusts: bool | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form-15-deregistrations`` for SEC EDGAR Form 15 deregistrations & going-dark filings."""
        return self.run_actor(
            "sec-form-15-deregistrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                exclude_abs_trusts=exclude_abs_trusts,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_nhtsa_safety_complaints(
        self,
        *,
        make: str | None = None,
        model: str | None = None,
        model_year: int | None = None,
        component_filter: str | None = None,
        crash_only: bool | None = None,
        fire_only: bool | None = None,
        min_injuries: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nhtsa-safety-complaints`` for US DOT NHTSA automotive safety complaints, crashes, fires & injuries."""
        return self.run_actor(
            "nhtsa-safety-complaints",
            _clean_camel_kwargs(
                extra_input,
                make=make,
                model=model,
                model_year=model_year,
                component_filter=component_filter,
                crash_only=crash_only,
                fire_only=fire_only,
                min_injuries=min_injuries,
                max_records=max_records,
            ),
        )

    def search_uniprot_biotech_proteins(
        self,
        *,
        organism_id: int | None = None,
        search_query: str | None = None,
        reviewed_only: bool | None = None,
        min_annotation_score: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``uniprot-biotech-proteins`` for EMBL-EBI UniProtKB proteins, diseases, DrugBank & ChEMBL targets."""
        return self.run_actor(
            "uniprot-biotech-proteins",
            _clean_camel_kwargs(
                extra_input,
                organism_id=organism_id,
                search_query=search_query,
                reviewed_only=reviewed_only,
                min_annotation_score=min_annotation_score,
                max_records=max_records,
            ),
        )

    def scrape_sec_rw_withdrawn_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-rw-withdrawn-offerings`` for SEC EDGAR Form RW & AW withdrawn IPOs & offering filings."""
        return self.run_actor(
            "sec-rw-withdrawn-offerings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_tender_offers_mna(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-tender-offers-mna`` for SEC EDGAR Schedule TO-T, TO-I & 13E-3 M&A tender offers and going-private filings."""
        return self.run_actor(
            "sec-tender-offers-mna",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_drug_labels(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        boxed_warning_only: bool | None = None,
        route: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-drug-labels`` for US FDA openFDA SPL drug labels, Black Box Warnings & indications."""
        return self.run_actor(
            "openfda-drug-labels",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                boxed_warning_only=boxed_warning_only,
                route=route,
                max_records=max_records,
            ),
        )

    def fetch_treasury_rates_of_exchange(
        self,
        *,
        lookback_days: int | None = None,
        country: str | None = None,
        currency: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-rates-of-exchange`` for US Treasury Reporting Rates of Exchange (FX) conversion records."""
        return self.run_actor(
            "treasury-rates-of-exchange",
            _clean_camel_kwargs(
                extra_input,
                lookback_days=lookback_days,
                country=country,
                currency=currency,
                max_records=max_records,
            ),
        )

    def fetch_noaa_coops_marine_tides(
        self,
        *,
        include_latest_water_level: bool | None = None,
        state: str | None = None,
        search_query: str | None = None,
        great_lakes_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``noaa-coops-marine-tides`` for US NOAA CO-OPS tide stations and real-time MLLW water level observations."""
        return self.run_actor(
            "noaa-coops-marine-tides",
            _clean_camel_kwargs(
                extra_input,
                include_latest_water_level=include_latest_water_level,
                state=state,
                search_query=search_query,
                great_lakes_only=great_lakes_only,
                max_records=max_records,
            ),
        )

    def scrape_sec_ncsr_fund_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-ncsr-fund-reports`` for SEC EDGAR Form N-CSR & N-CSRS mutual fund and ETF shareholder reports."""
        return self.run_actor(
            "sec-ncsr-fund-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openlibrary_books_catalog(
        self,
        *,
        search_query: str | None = None,
        sort_by: str | None = None,
        language: str | None = None,
        min_editions: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openlibrary-books-catalog`` for Internet Archive Open Library book works, authors, editions & fulltext metadata."""
        return self.run_actor(
            "openlibrary-books-catalog",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                sort_by=sort_by,
                language=language,
                min_editions=min_editions,
                max_records=max_records,
            ),
        )

    def scrape_sec_f1_foreign_ipo(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-f1-foreign-ipo`` for SEC EDGAR Form F-1 foreign IPOs, Form F-3 shelves & ADR/ADS detection."""
        return self.run_actor(
            "sec-f1-foreign-ipo",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b5_equity_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sic_code: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b5-equity-offerings`` for SEC EDGAR Form 424B5/424B3/424B4 equity offerings & prospectus supplements."""
        return self.run_actor(
            "sec-424b5-equity-offerings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sic_code=sic_code,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_datacite_research_dois(
        self,
        *,
        resource_type: str | None = None,
        search_query: str | None = None,
        sort_by: str | None = None,
        has_funders_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``datacite-research-dois`` for DataCite REST API v2 research DOIs, citations, ROR funders & grant awards."""
        return self.run_actor(
            "datacite-research-dois",
            _clean_camel_kwargs(
                extra_input,
                resource_type=resource_type,
                search_query=search_query,
                sort_by=sort_by,
                has_funders_only=has_funders_only,
                max_records=max_records,
            ),
        )

    def fetch_mempool_bitcoin_network(
        self,
        *,
        dataset_mode: str | None = None,
        pool_window: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``mempool-bitcoin-network`` for Mempool.space Bitcoin Lightning nodes, mining pools & recent blocks."""
        return self.run_actor(
            "mempool-bitcoin-network",
            _clean_camel_kwargs(
                extra_input,
                dataset_mode=dataset_mode,
                pool_window=pool_window,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b2_structured_notes(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b2-structured-notes`` for SEC EDGAR Form 424B2 structured notes, CUSIPs & bank pricing supplements."""
        return self.run_actor(
            "sec-424b2-structured-notes",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                issuer_filter=issuer_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_ietf_rfc_standards(
        self,
        *,
        max_records: int | None = None,
        search_query: str | None = None,
        min_pages: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``ietf-rfc-standards`` for IETF Datatracker v1 RFC standards metadata, abstracts & standard levels."""
        return self.run_actor(
            "ietf-rfc-standards",
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                search_query=search_query,
                min_pages=min_pages,
            ),
        )

    def scrape_sec_s4_merger_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s4-merger-registrations`` for SEC EDGAR Form S-4 & F-4 M&A merger and exchange offer registrations."""
        return self.run_actor(
            "sec-s4-merger-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_defillama_stablecoins_liquidity(
        self,
        *,
        peg_type: str | None = None,
        peg_mechanism: str | None = None,
        search_query: str | None = None,
        min_circulating_supply: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-stablecoins-liquidity`` for DefiLlama global stablecoin supply, peg deviation & chain liquidity."""
        return self.run_actor(
            "defillama-stablecoins-liquidity",
            _clean_camel_kwargs(
                extra_input,
                peg_type=peg_type,
                peg_mechanism=peg_mechanism,
                search_query=search_query,
                min_circulating_supply=min_circulating_supply,
                max_records=max_records,
            ),
        )

    def fetch_treasury_avg_interest_rates(
        self,
        *,
        security_type_filter: str | None = None,
        security_desc_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-avg-interest-rates`` for US Treasury Fiscal Data monthly average interest rates on securities."""
        return self.run_actor(
            "treasury-avg-interest-rates",
            _clean_camel_kwargs(
                extra_input,
                security_type_filter=security_type_filter,
                security_desc_filter=security_desc_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_10_12b_corporate_spinoffs(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-10-12b-corporate-spinoffs`` for SEC EDGAR Form 10-12B & 10-12G corporate spin-offs and registrations."""
        return self.run_actor(
            "sec-10-12b-corporate-spinoffs",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_drug_shortages(
        self,
        *,
        status_filter: str | None = None,
        update_type_filter: str | None = None,
        search_query: str | None = None,
        therapeutic_category: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-drug-shortages`` for official US FDA openFDA drug shortage statuses, NDCs & supply chain updates."""
        return self.run_actor(
            "openfda-drug-shortages",
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                update_type_filter=update_type_filter,
                search_query=search_query,
                therapeutic_category=therapeutic_category,
                max_records=max_records,
            ),
        )

    def search_github_security_advisories(
        self,
        *,
        advisory_type: str | None = None,
        severity: str | None = None,
        ecosystem: str | None = None,
        search_query: str | None = None,
        min_epss_score: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``github-security-advisories`` for GitHub Global Security Advisories with CVSS, EPSS & package ecosystems."""
        return self.run_actor(
            "github-security-advisories",
            _clean_camel_kwargs(
                extra_input,
                advisory_type=advisory_type,
                severity=severity,
                ecosystem=ecosystem,
                search_query=search_query,
                min_epss_score=min_epss_score,
                max_records=max_records,
            ),
        )

    def scrape_sec_npx_proxy_votes(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        manager_filter: str | None = None,
        date_range: str | None = None,
        include_document_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n-px-proxy-votes`` for SEC EDGAR Form N-PX & N-PX/A institutional manager and fund proxy voting records."""
        return self.run_actor(
            "sec-n-px-proxy-votes",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                manager_filter=manager_filter,
                date_range=date_range,
                include_document_summary=include_document_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_cosmetic_events(
        self,
        *,
        outcome_filter: str | None = None,
        search_query: str | None = None,
        product_role_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-cosmetic-events`` for US FDA openFDA MoCRA & CFSAN cosmetic adverse event reports."""
        return self.run_actor(
            "openfda-cosmetic-events",
            _clean_camel_kwargs(
                extra_input,
                outcome_filter=outcome_filter,
                search_query=search_query,
                product_role_filter=product_role_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def fetch_worldbank_macro_indicators(
        self,
        *,
        indicator_preset: str | None = None,
        custom_indicator_code: str | None = None,
        country_codes: str | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        drop_null_values: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``worldbank-macro-indicators`` for World Bank WDI REST API v2 macroeconomic & sovereign country time-series."""
        return self.run_actor(
            "worldbank-macro-indicators",
            _clean_camel_kwargs(
                extra_input,
                indicator_preset=indicator_preset,
                custom_indicator_code=custom_indicator_code,
                country_codes=country_codes,
                start_year=start_year,
                end_year=end_year,
                drop_null_values=drop_null_values,
                max_records=max_records,
            ),
        )

    def scrape_sec_nmfp_money_market(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        series_filter: str | None = None,
        date_range: str | None = None,
        parse_xml_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n-mfp-money-market`` for SEC EDGAR Form N-MFP3 & N-MFP2 monthly money market fund filings & metrics."""
        return self.run_actor(
            "sec-n-mfp-money-market",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                series_filter=series_filter,
                date_range=date_range,
                parse_xml_summary=parse_xml_summary,
                max_records=max_records,
            ),
        )

    def fetch_defillama_protocol_incidents(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        classification_filter: str | None = None,
        chain_filter: str | None = None,
        bridge_only: bool | None = None,
        min_loss_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-protocol-incidents`` for DefiLlama Hacks Registry DeFi protocol exploits, USD losses & post-mortems."""
        return self.run_actor(
            "defillama-protocol-incidents",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                classification_filter=classification_filter,
                chain_filter=chain_filter,
                bridge_only=bridge_only,
                min_loss_usd=min_loss_usd,
                max_records=max_records,
            ),
        )

    def search_openfda_tobacco_problems(
        self,
        *,
        nonuser_affected_filter: str | None = None,
        search_query: str | None = None,
        product_keyword: str | None = None,
        min_health_problems: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-tobacco-problems`` for US FDA openFDA Tobacco Problem Reports & e-cigarette adverse events."""
        return self.run_actor(
            "openfda-tobacco-problems",
            _clean_camel_kwargs(
                extra_input,
                nonuser_affected_filter=nonuser_affected_filter,
                search_query=search_query,
                product_keyword=product_keyword,
                min_health_problems=min_health_problems,
                max_records=max_records,
            ),
        )

    def fetch_treasury_daily_yield_curve(
        self,
        *,
        year: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-daily-yield-curve`` for US Department of the Treasury Daily Par Yield Curve rates & 10Y-2Y / 10Y-3M spreads."""
        return self.run_actor(
            "treasury-daily-yield-curve",
            _clean_camel_kwargs(
                extra_input,
                year=year,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_defillama_dex_volumes(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_filter: str | None = None,
        min_volume_24h: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-dex-volumes`` for DefiLlama DEXs Overview 24h/7d/30d trading volumes & protocol metrics."""
        return self.run_actor(
            "defillama-dex-volumes",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                category_filter=category_filter,
                min_volume_24h=min_volume_24h,
                max_records=max_records,
            ),
        )

    def scrape_sec_absee_securitizations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-abs-ee-securitizations`` for SEC EDGAR Form ABS-EE & ABS-EE/A asset-backed securitization filings."""
        return self.run_actor(
            "sec-abs-ee-securitizations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_n2_closed_end_funds(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n-2-closed-end-funds`` for SEC EDGAR Form N-2, N-2/A & N-2ASR closed-end fund, interval fund and BDC filings."""
        return self.run_actor(
            "sec-n-2-closed-end-funds",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_noaa_space_weather_alerts(
        self,
        *,
        alert_kind_filter: str | None = None,
        scale_category: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``noaa-space-weather-alerts`` for NOAA SWPC space weather alerts, solar storms & G/S/R severity scales."""
        return self.run_actor(
            "noaa-space-weather-alerts",
            _clean_camel_kwargs(
                extra_input,
                alert_kind_filter=alert_kind_filter,
                scale_category=scale_category,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    def search_cran_r_packages_analytics(
        self,
        *,
        period: str | None = None,
        search_query: str | None = None,
        min_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``cran-r-packages-analytics`` for R-Hub cranlogs & crandb CRAN R package downloads, maintainers & ORCIDs."""
        return self.run_actor(
            "cran-r-packages-analytics",
            _clean_camel_kwargs(
                extra_input,
                period=period,
                search_query=search_query,
                min_downloads=min_downloads,
                max_records=max_records,
            ),
        )

    def fetch_fed_h15_interest_rates(
        self,
        *,
        sort_by: str | None = None,
        skip_holiday_rows: bool | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fed-h15-interest-rates`` for Federal Reserve H.15 daily US Treasury Constant Maturity yield curve rates & 10Y-2Y spreads."""
        return self.run_actor(
            "fed-h15-interest-rates",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                skip_holiday_rows=skip_holiday_rows,
                start_date=start_date,
                end_date=end_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_f6_adr_depositary_receipts(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        bank_or_issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-f6-adr-depositary-receipts`` for SEC EDGAR Form F-6, F-6/A, F-6EF & F-6 POS ADR depositary receipt filings."""
        return self.run_actor(
            "sec-f6-adr-depositary-receipts",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                bank_or_issuer_filter=bank_or_issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_reactome_biotech_diseases(
        self,
        *,
        dataset_mode: str | None = None,
        search_query: str | None = None,
        require_definition: bool | None = None,
        species_id: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``reactome-biotech-diseases`` for EMBL-EBI / OICR Reactome curated DOID/SYMP diseases & top-level human/species pathways."""
        return self.run_actor(
            "reactome-biotech-diseases",
            _clean_camel_kwargs(
                extra_input,
                dataset_mode=dataset_mode,
                search_query=search_query,
                require_definition=require_definition,
                species_id=species_id,
                max_records=max_records,
            ),
        )

    def fetch_defillama_fees_revenue(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_filter: str | None = None,
        min_fees_24h: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-fees-revenue`` for DefiLlama DeFi protocol 24h/7d/30d/all-time fees, revenue & multi-chain breakdowns."""
        return self.run_actor(
            "defillama-fees-revenue",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                category_filter=category_filter,
                min_fees_24h=min_fees_24h,
                max_records=max_records,
            ),
        )

    def scrape_sec_497k_fund_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-497k-fund-prospectuses`` for SEC EDGAR Form 497K mutual fund & ETF summary prospectuses and expense hints."""
        return self.run_actor(
            "sec-497k-fund-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_noaa_ndbc_marine_buoys(
        self,
        *,
        sort_by: str | None = None,
        station_filter: str | None = None,
        min_wave_height_meters: float | None = None,
        min_wind_speed_mps: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``noaa-ndbc-marine-buoys`` for NOAA NDBC live global marine buoy wave heights, winds & ocean observations."""
        return self.run_actor(
            "noaa-ndbc-marine-buoys",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                station_filter=station_filter,
                min_wave_height_meters=min_wave_height_meters,
                min_wind_speed_mps=min_wind_speed_mps,
                max_records=max_records,
            ),
        )

    def fetch_usgs_water_streamflow(
        self,
        *,
        state_code: str | None = None,
        parameter_type: str | None = None,
        search_query: str | None = None,
        min_value: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``usgs-water-streamflow`` for USGS Water Services live river streamflow (discharge ft3/s) & gage height telemetry."""
        return self.run_actor(
            "usgs-water-streamflow",
            _clean_camel_kwargs(
                extra_input,
                state_code=state_code,
                parameter_type=parameter_type,
                search_query=search_query,
                min_value=min_value,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_outlays(
        self,
        *,
        data_type_filter: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-outlays`` for US Treasury Fiscal Data MTS Table 5 monthly federal outlays, receipts & net outlays."""
        return self.run_actor(
            "treasury-mts-outlays",
            _clean_camel_kwargs(
                extra_input,
                data_type_filter=data_type_filter,
                classification_filter=classification_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_defillama_options_volumes(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume_30d: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-options-volumes`` for DefiLlama on-chain options 24h/7d/30d/all-time trading volumes & protocol metrics."""
        return self.run_actor(
            "defillama-options-volumes",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume_30d=min_volume_30d,
                max_records=max_records,
            ),
        )

    def fetch_treasury_buybacks_operations(
        self,
        *,
        operation_type_filter: str | None = None,
        security_type_filter: str | None = None,
        maturity_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-buybacks-operations`` for US Treasury buyback operations across Liquidity Support & Cash Management programs."""
        return self.run_actor(
            "treasury-buybacks-operations",
            _clean_camel_kwargs(
                extra_input,
                operation_type_filter=operation_type_filter,
                security_type_filter=security_type_filter,
                maturity_filter=maturity_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_n8f_fund_liquidations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n8f-fund-liquidations`` for SEC EDGAR Form N-8F, N-8F/A, N-8F NTC & N-8F ORDR fund liquidation & deregistration filings."""
        return self.run_actor(
            "sec-n8f-fund-liquidations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_40f_canadian_filings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-40f-canadian-filings`` for SEC EDGAR Form 40-F & 40-F/A Canadian MJDS annual reports and registration filings."""
        return self.run_actor(
            "sec-40f-canadian-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_8a12b_exchange_listings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-8a12b-exchange-listings`` for SEC EDGAR Form 8-A12B & 8-A12B/A national exchange listing & ETF registration filings."""
        return self.run_actor(
            "sec-8a12b-exchange-listings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_n14_fund_mergers(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n14-fund-mergers`` for SEC EDGAR Form N-14 & N-14/A mutual fund & ETF merger and reorganization filings."""
        return self.run_actor(
            "sec-n14-fund-mergers",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_historical_debt(
        self,
        *,
        start_year: int | None = None,
        end_year: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-historical-debt`` for US Treasury Fiscal Data annual national debt outstanding (1790-present) & YoY growth."""
        return self.run_actor(
            "treasury-historical-debt",
            _clean_camel_kwargs(
                extra_input,
                start_year=start_year,
                end_year=end_year,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_s8_employee_equity_plans(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s8-employee-equity-plans`` for SEC EDGAR Form S-8 & S-8 POS employee equity incentive and ESPP registration filings."""
        return self.run_actor(
            "sec-s8-employee-equity-plans",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_aviationweather_sigmet_hazards(
        self,
        *,
        feed_mode: str | None = None,
        hazard_filter: str | None = None,
        icao_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``aviationweather-sigmet-hazards`` for NOAA/FAA Aviation Weather Center live international SIGMET and US AIRMET/SIGMET flight hazards."""
        return self.run_actor(
            "aviationweather-sigmet-hazards",
            _clean_camel_kwargs(
                extra_input,
                feed_mode=feed_mode,
                hazard_filter=hazard_filter,
                icao_filter=icao_filter,
                max_records=max_records,
            ),
        )

    def scrape_sec_11k_benefit_plan_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-11k-benefit-plan-reports`` for SEC EDGAR Form 11-K & 11-K/A annual employee benefit, 401(k) & stock savings plan filings."""
        return self.run_actor(
            "sec-11k-benefit-plan-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_device_classification(
        self,
        *,
        device_class_filter: str | None = None,
        search_query: str | None = None,
        implant_only: bool | None = None,
        medical_specialty: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-device-classification`` for US FDA medical device product codes, classes (I/II/III), implant flags, specialty panels & 21 CFR regulations."""
        return self.run_actor(
            "openfda-device-classification",
            _clean_camel_kwargs(
                extra_input,
                device_class_filter=device_class_filter,
                search_query=search_query,
                implant_only=implant_only,
                medical_specialty=medical_specialty,
                max_records=max_records,
            ),
        )

    def scrape_sec_pre14a_proxy_contests(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-pre14a-proxy-contests`` for SEC EDGAR Form PRE 14A, PREC14A, PREN14A & PREM14A preliminary proxy statements, activist contests & M&A proxies."""
        return self.run_actor(
            "sec-pre14a-proxy-contests",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_form3_initial_insiders(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        role_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form3-initial-insiders`` for SEC EDGAR Form 3 & 3/A initial beneficial ownership filings for corporate officers, directors & 10% owners."""
        return self.run_actor(
            "sec-form3-initial-insiders",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                role_filter=role_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mspd_debt_summary(
        self,
        *,
        security_type_filter: str | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mspd-debt-summary`` for US Treasury Monthly Statement of the Public Debt (MSPD Table 1) summary records across Marketable & Nonmarketable securities."""
        return self.run_actor(
            "treasury-mspd-debt-summary",
            _clean_camel_kwargs(
                extra_input,
                security_type_filter=security_type_filter,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_sc14d9_takeover_defense(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-sc14d9-takeover-defense`` for SEC EDGAR Schedule 14D-9 & 14D-9/A takeover defense and board recommendation filings."""
        return self.run_actor(
            "sec-sc14d9-takeover-defense",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_debt_to_penny(
        self,
        *,
        sort_by: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        min_total_trillions: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-debt-to-penny`` for official daily US national debt outstanding to the penny from US Treasury Fiscal Data API v2."""
        return self.run_actor(
            "treasury-debt-to-penny",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                start_date=start_date,
                end_date=end_date,
                min_total_trillions=min_total_trillions,
                max_records=max_records,
            ),
        )

    def fetch_defillama_chains_tvl(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_tvl_usd: float | None = None,
        evm_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-chains-tvl`` for live Total Value Locked (TVL), chain rankings & EVM chain IDs across 400+ blockchains."""
        return self.run_actor(
            "defillama-chains-tvl",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_tvl_usd=min_tvl_usd,
                evm_only=evm_only,
                max_records=max_records,
            ),
        )

    def search_openfda_device_pma(
        self,
        *,
        decision_code_filter: str | None = None,
        search_query: str | None = None,
        expedited_only: bool | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-device-pma`` for US FDA Class III Premarket Approval (PMA) medical device decisions and supplements."""
        return self.run_actor(
            "openfda-device-pma",
            _clean_camel_kwargs(
                extra_input,
                decision_code_filter=decision_code_filter,
                search_query=search_query,
                expedited_only=expedited_only,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def scrape_sec_sd_conflict_minerals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-sd-conflict-minerals`` for SEC EDGAR Form SD & SD/A conflict minerals (Rule 13p-1) specialized disclosure filings."""
        return self.run_actor(
            "sec-sd-conflict-minerals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_10ka_restatements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-10ka-restatements`` for SEC EDGAR Form 10-K/A annual report amendments, financial restatements & material weaknesses."""
        return self.run_actor(
            "sec-10ka-restatements",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def search_openfda_device_udi(
        self,
        *,
        mri_safety_filter: str | None = None,
        search_query: str | None = None,
        commercial_status_filter: str | None = None,
        rx_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-device-udi`` for US FDA Device UDI (GUDID) records across 5M+ medical devices, MRI safety & GMDN terms."""
        return self.run_actor(
            "openfda-device-udi",
            _clean_camel_kwargs(
                extra_input,
                mri_safety_filter=mri_safety_filter,
                search_query=search_query,
                commercial_status_filter=commercial_status_filter,
                rx_only=rx_only,
                max_records=max_records,
            ),
        )

    def fetch_treasury_interest_expense(
        self,
        *,
        expense_group_filter: str | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-interest-expense`` for US Treasury monthly & FYTD interest expense on public debt from Fiscal Data API v2."""
        return self.run_actor(
            "treasury-interest-expense",
            _clean_camel_kwargs(
                extra_input,
                expense_group_filter=expense_group_filter,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b3_merger_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b3-merger-prospectuses`` for SEC EDGAR Form 424B3 merger proxy prospectuses, resale registrations & note supplements."""
        return self.run_actor(
            "sec-424b3-merger-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_6k_foreign_current_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-6k-foreign-current-reports`` for SEC EDGAR Form 6-K & 6-K/A foreign private issuer current reports."""
        return self.run_actor(
            "sec-6k-foreign-current-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_20f_foreign_annual_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-20f-foreign-annual-reports`` for SEC EDGAR Form 20-F & 20-F/A foreign private issuer annual reports."""
        return self.run_actor(
            "sec-20f-foreign-annual-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_posam_effective_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-posam-effective-amendments`` for SEC EDGAR Form POS AM post-effective registration amendments."""
        return self.run_actor(
            "sec-posam-effective-amendments",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b4_final_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b4-final-prospectuses`` for SEC EDGAR Form 424B4 final IPO and priced offering prospectuses."""
        return self.run_actor(
            "sec-424b4-final-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_fwp_deal_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-fwp-deal-prospectuses`` for SEC EDGAR Form FWP free writing prospectuses, term sheets & structured notes."""
        return self.run_actor(
            "sec-fwp-deal-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_defillama_stablecoin_chains(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_circulating_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-stablecoin-chains`` for DefiLlama blockchain stablecoin supply & dominance rankings."""
        return self.run_actor(
            "defillama-stablecoin-chains",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_circulating_usd=min_circulating_usd,
                max_records=max_records,
            ),
        )

    def scrape_sec_defm14a_merger_proxies(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-defm14a-merger-proxies`` for SEC EDGAR Form DEFM14A definitive M&A merger proxy filings."""
        return self.run_actor(
            "sec-defm14a-merger-proxies",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_485bpos_etf_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-485bpos-etf-prospectuses`` for SEC EDGAR Form 485BPOS post-effective ETF & mutual fund prospectuses."""
        return self.run_actor(
            "sec-485bpos-etf-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_receipts(
        self,
        *,
        detail_only: bool | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-receipts`` for US Treasury Monthly Treasury Statement (MTS Table 4) federal receipts."""
        return self.run_actor(
            "treasury-mts-receipts",
            _clean_camel_kwargs(
                extra_input,
                detail_only=detail_only,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_s11_reit_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s11-reit-registrations`` for SEC EDGAR Form S-11 & S-11/A REIT and real estate registrations."""
        return self.run_actor(
            "sec-s11-reit-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_def14c_info_statements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-def14c-info-statements`` for SEC EDGAR Form DEF 14C definitive information statements."""
        return self.run_actor(
            "sec-def14c-info-statements",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_f10_canadian_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-f10-canadian-registrations`` for SEC EDGAR Form F-10 & F-10/A Canadian MJDS registrations."""
        return self.run_actor(
            "sec-f10-canadian-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_24f2nt_fund_sales(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        min_net_sales_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-24f2nt-fund-sales`` for SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund and ETF annual sales."""
        return self.run_actor(
            "sec-24f2nt-fund-sales",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                min_net_sales_usd=min_net_sales_usd,
                max_records=max_records,
            ),
        )

    def scrape_sec_x17a5_broker_dealers(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        broker_filter: str | None = None,
        date_range: str | None = None,
        only_material_weakness: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-x17a5-broker-dealers`` for SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer audit reports."""
        return self.run_actor(
            "sec-x17a5-broker-dealers",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                broker_filter=broker_filter,
                date_range=date_range,
                only_material_weakness=only_material_weakness,
                max_records=max_records,
            ),
        )

    def scrape_sec_1k_rega_annuals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-1k-rega-annuals`` for SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports."""
        return self.run_actor(
            "sec-1k-rega-annuals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def scrape_sec_10d_abs_distributions(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-10d-abs-distributions`` for SEC EDGAR Form 10-D & 10-D/A ABS distribution reports."""
        return self.run_actor(
            "sec-10d-abs-distributions",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_tips_cpi(
        self,
        *,
        security_term: str | None = None,
        cusip_filter: str | None = None,
        min_interest_rate_pct: float | None = None,
        include_matured: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-tips-cpi`` for US Treasury TIPS & CPI Data Summary records."""
        return self.run_actor(
            "treasury-tips-cpi",
            _clean_camel_kwargs(
                extra_input,
                security_term=security_term,
                cusip_filter=cusip_filter,
                min_interest_rate_pct=min_interest_rate_pct,
                include_matured=include_matured,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def search_openfda_substance_unii(
        self,
        *,
        substance_class: str | None = None,
        search_query: str | None = None,
        require_formula: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-substance-unii`` for US FDA GSRS UNII chemical substance registry records."""
        return self.run_actor(
            "openfda-substance-unii",
            _clean_camel_kwargs(
                extra_input,
                substance_class=substance_class,
                search_query=search_query,
                require_formula=require_formula,
                max_records=max_records,
            ),
        )

    def scrape_sec_1u_rega_events(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-1u-rega-events`` for SEC EDGAR Form 1-U & 1-U/A Regulation A current events."""
        return self.run_actor(
            "sec-1u-rega-events",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_schedules_fed_debt(
        self,
        *,
        debt_holder_type: str | None = None,
        search_query: str | None = None,
        lookback_months: int | None = None,
        min_principal_mil: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-schedules-fed-debt`` for US Treasury Schedules of Federal Debt accounting records."""
        return self.run_actor(
            "treasury-schedules-fed-debt",
            _clean_camel_kwargs(
                extra_input,
                debt_holder_type=debt_holder_type,
                search_query=search_query,
                lookback_months=lookback_months,
                min_principal_mil=min_principal_mil,
                max_records=max_records,
            ),
        )

    def fetch_defillama_stablecoin_prices(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        usd_peg_range_only: bool | None = None,
        min_deviation_bps: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-stablecoin-prices`` for DefiLlama stablecoin USD peg prices & depeg risk metrics."""
        return self.run_actor(
            "defillama-stablecoin-prices",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                usd_peg_range_only=usd_peg_range_only,
                min_deviation_bps=min_deviation_bps,
                max_records=max_records,
            ),
        )

    def scrape_sec_ma_municipal_advisors(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-ma-municipal-advisors`` for SEC EDGAR Form MA, MA/A & MA-A municipal advisor registrations."""
        return self.run_actor(
            "sec-ma-municipal-advisors",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                state_filter=state_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def scrape_sec_1z_rega_exits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        min_net_proceeds_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-1z-rega-exits`` for SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports."""
        return self.run_actor(
            "sec-1z-rega-exits",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                min_net_proceeds_usd=min_net_proceeds_usd,
                max_records=max_records,
            ),
        )

    def scrape_sec_ta2_transfer_agents(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        min_accounts: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-ta2-transfer-agents`` for SEC EDGAR Form TA-2 & TA-2/A registered transfer agent filings."""
        return self.run_actor(
            "sec-ta2-transfer-agents",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                min_accounts=min_accounts,
                max_records=max_records,
            ),
        )

    def fetch_treasury_net_cost(
        self,
        *,
        sort_by: str | None = None,
        fiscal_year: str | None = None,
        agency_filter: str | None = None,
        min_net_cost_bil_usd: float | None = None,
        exclude_restated: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-net-cost`` for US Treasury Statement of Net Cost federal agency financials."""
        return self.run_actor(
            "treasury-net-cost",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                fiscal_year=fiscal_year,
                agency_filter=agency_filter,
                min_net_cost_bil_usd=min_net_cost_bil_usd,
                exclude_restated=exclude_restated,
                max_records=max_records,
            ),
        )

    def scrape_sec_497_fund_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-497-fund-prospectuses`` for SEC EDGAR Form 497, 497J & 497E mutual fund and ETF prospectuses."""
        return self.run_actor(
            "sec-497-fund-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_cb_crossborder_deals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-cb-crossborder-deals`` for SEC EDGAR Form CB & CB/A cross-border tender offers and deals."""
        return self.run_actor(
            "sec-cb-crossborder-deals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_soma_holdings(
        self,
        *,
        security_type: str | None = None,
        cusip_filter: str | None = None,
        min_par_value_bil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-soma-holdings`` for NY Fed SOMA US Treasury holdings by CUSIP (Bills, Notes, TIPS, FRNs)."""
        return self.run_actor(
            "nyfed-soma-holdings",
            _clean_camel_kwargs(
                extra_input,
                security_type=security_type,
                cusip_filter=cusip_filter,
                min_par_value_bil=min_par_value_bil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_repo_operations(
        self,
        *,
        operation_type: str | None = None,
        min_accepted_bil_usd: float | None = None,
        only_positive_volume: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-repo-operations`` for NY Fed Repo and Reverse Repo (ON RRP) desk operations."""
        return self.run_actor(
            "nyfed-repo-operations",
            _clean_camel_kwargs(
                extra_input,
                operation_type=operation_type,
                min_accepted_bil_usd=min_accepted_bil_usd,
                only_positive_volume=only_positive_volume,
                max_records=max_records,
            ),
        )

    def scrape_sec_485apos_etf_launches(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-485apos-etf-launches`` for SEC EDGAR Form 485APOS pre-effective ETF launches and fund amendments."""
        return self.run_actor(
            "sec-485apos-etf-launches",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_primary_dealers(
        self,
        *,
        category: str | None = None,
        search_query: str | None = None,
        min_abs_value_mil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-primary-dealers`` for NY Fed Primary Dealer positioning, repo financing, fails & volume statistics."""
        return self.run_actor(
            "nyfed-primary-dealers",
            _clean_camel_kwargs(
                extra_input,
                category=category,
                search_query=search_query,
                min_abs_value_mil=min_abs_value_mil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_defillama_stablecoin_flows(
        self,
        *,
        chain: str | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-stablecoin-flows`` for DefiLlama daily stablecoin supply & 1D/7D/30D net capital flows."""
        return self.run_actor(
            "defillama-stablecoin-flows",
            _clean_camel_kwargs(
                extra_input,
                chain=chain,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_f3_foreign_shelves(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-f3-foreign-shelves`` for SEC EDGAR Form F-3, F-3ASR (WKSI) & F-3/A foreign shelf registrations."""
        return self.run_actor(
            "sec-f3-foreign-shelves",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_defillama_tvl_history(
        self,
        *,
        chain: str | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-tvl-history`` for DefiLlama daily historical chain TVL, returns & ATH drawdown."""
        return self.run_actor(
            "defillama-tvl-history",
            _clean_camel_kwargs(
                extra_input,
                chain=chain,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_s6_uit_trusts(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s6-uit-trusts`` for SEC EDGAR Form S-6 & S-6/A Unit Investment Trust (UIT) registrations."""
        return self.run_actor(
            "sec-s6-uit-trusts",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_n54a_bdc_elections(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n54a-bdc-elections`` (SEC Form N-54A & N-54C BDC Elections API)."""
        return self.run_actor(
            'sec-n54a-bdc-elections',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_hyperliquid_perps_funding(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_open_interest_usd: float | None = None,
        min_leverage: int | None = None,
        exclude_delisted: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``hyperliquid-perps-funding`` (Hyperliquid Perpetuals Funding Rates, OI & Volume API)."""
        return self.run_actor(
            'hyperliquid-perps-funding',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_open_interest_usd=min_open_interest_usd,
                min_leverage=min_leverage,
                exclude_delisted=exclude_delisted,
                max_records=max_records,
            ),
        )

    def fetch_defillama_dex_aggregators(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-dex-aggregators`` (DefiLlama DEX Aggregators Volume & Routing Metrics API)."""
        return self.run_actor(
            'defillama-dex-aggregators',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume24h_usd=min_volume24h_usd,
                max_records=max_records,
            ),
        )

    def fetch_treasury_gold_reserves(
        self,
        *,
        facility_filter: str | None = None,
        location_filter: str | None = None,
        min_troy_ounces: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-gold-reserves`` (US Treasury Gold Reserves API (Fort Knox, Mint & Fed))."""
        return self.run_actor(
            'treasury-gold-reserves',
            _clean_camel_kwargs(
                extra_input,
                facility_filter=facility_filter,
                location_filter=location_filter,
                min_troy_ounces=min_troy_ounces,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_balance_sheets(
        self,
        *,
        account_type: str | None = None,
        fiscal_year: str | None = None,
        search_query: str | None = None,
        exclude_restated: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-balance-sheets`` (US Treasury Balance Sheets & Fiscal Position API)."""
        return self.run_actor(
            'treasury-balance-sheets',
            _clean_camel_kwargs(
                extra_input,
                account_type=account_type,
                fiscal_year=fiscal_year,
                search_query=search_query,
                exclude_restated=exclude_restated,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_defillama_bridge_aggregators(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-bridge-aggregators`` (DefiLlama Bridge Aggregators Volume & Chain API)."""
        return self.run_actor(
            'defillama-bridge-aggregators',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume24h_usd=min_volume24h_usd,
                max_records=max_records,
            ),
        )

    def scrape_sec_n1a_fund_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n1a-fund-registrations`` (SEC Form N-1A Mutual Fund & ETF Registrations API)."""
        return self.run_actor(
            'sec-n1a-fund-registrations',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_atsn_dark_pools(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        venue_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-atsn-dark-pools`` (SEC Form ATS-N Dark Pool & ATS Filings API)."""
        return self.run_actor(
            'sec-atsn-dark-pools',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                venue_filter=venue_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def fetch_okx_perps_open_interest(
        self,
        *,
        quote_filter: str | None = None,
        search_query: str | None = None,
        min_open_interest_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``okx-perps-open-interest`` (OKX Perpetual Swaps Open Interest & Market Telemetry API)."""
        return self.run_actor(
            'okx-perps-open-interest',
            _clean_camel_kwargs(
                extra_input,
                quote_filter=quote_filter,
                search_query=search_query,
                min_open_interest_usd=min_open_interest_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_n8a_investment_companies(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n8a-investment-companies`` (SEC Form N-8A Investment Companies API)."""
        return self.run_actor(
            'sec-n8a-investment-companies',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_dydx_perps_markets(
        self,
        *,
        status_filter: str | None = None,
        search_query: str | None = None,
        min_volume24h_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``dydx-perps-markets`` (dYdX v4 Perpetual Markets, Funding & Open Interest API)."""
        return self.run_actor(
            'dydx-perps-markets',
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                search_query=search_query,
                min_volume24h_usd=min_volume24h_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_hyperliquid_spot_markets(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_volume24h_usd: float | None = None,
        canonical_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``hyperliquid-spot-markets`` (Hyperliquid Spot Markets & Token Liquidity API)."""
        return self.run_actor(
            'hyperliquid-spot-markets',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_volume24h_usd=min_volume24h_usd,
                canonical_only=canonical_only,
                max_records=max_records,
            ),
        )

    def fetch_openfda_historical_notices(
        self,
        *,
        max_records: int | None = None,
        search_query: str | None = None,
        year: str | None = None,
        doc_type: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``openfda-historical-notices`` (OpenFDA Historical FDA Notices & Press Releases API)."""
        return self.run_actor(
            'openfda-historical-notices',
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                search_query=search_query,
                year=year,
                doc_type=doc_type,
            ),
        )

    def scrape_gitlab_oss_projects(
        self,
        *,
        order_by: str | None = None,
        search_query: str | None = None,
        topic_filter: str | None = None,
        min_stars: int | None = None,
        exclude_archived: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``gitlab-oss-projects`` (GitLab Open-Source Projects & Repository Intelligence API)."""
        return self.run_actor(
            'gitlab-oss-projects',
            _clean_camel_kwargs(
                extra_input,
                order_by=order_by,
                search_query=search_query,
                topic_filter=topic_filter,
                min_stars=min_stars,
                exclude_archived=exclude_archived,
                max_records=max_records,
            ),
        )

    def fetch_okx_spot_markets(
        self,
        *,
        quote_filter: str | None = None,
        search_query: str | None = None,
        min_vol_quote24h: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``okx-spot-markets`` (OKX Spot Markets, Orderbook Spread & Volume API)."""
        return self.run_actor(
            'okx-spot-markets',
            _clean_camel_kwargs(
                extra_input,
                quote_filter=quote_filter,
                search_query=search_query,
                min_vol_quote24h=min_vol_quote24h,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_sb_value(
        self,
        *,
        series_filter: str | None = None,
        issue_year: str | None = None,
        redemption_period: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-sb-value`` (US Treasury Savings Bonds Value API)."""
        return self.run_actor(
            'treasury-sb-value',
            _clean_camel_kwargs(
                extra_input,
                series_filter=series_filter,
                issue_year=issue_year,
                redemption_period=redemption_period,
                max_records=max_records,
            ),
        )

    def scrape_sec_n4_variable_annuities(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n4-variable-annuities`` (SEC Form N-4 Variable Annuities & RILA Filings API)."""
        return self.run_actor(
            'sec-n4-variable-annuities',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_fdic_branch_deposits(
        self,
        *,
        year: str | None = None,
        state_filter: str | None = None,
        bank_filter: str | None = None,
        min_branch_deposits_mil_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-branch-deposits`` (FDIC Bank Branch Deposits & Market Share API)."""
        return self.run_actor(
            'fdic-branch-deposits',
            _clean_camel_kwargs(
                extra_input,
                year=year,
                state_filter=state_filter,
                bank_filter=bank_filter,
                min_branch_deposits_mil_usd=min_branch_deposits_mil_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_fdic_bank_branches(
        self,
        *,
        max_records: int | None = None,
        state_filter: str | None = None,
        bank_filter: str | None = None,
        city_filter: str | None = None,
        main_office_only: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-branches`` (FDIC Bank Branches & Locations Directory API)."""
        return self.run_actor(
            'fdic-bank-branches',
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                state_filter=state_filter,
                bank_filter=bank_filter,
                city_filter=city_filter,
                main_office_only=main_office_only,
            ),
        )

    def fetch_fdic_bank_mergers(
        self,
        *,
        min_year: int | None = None,
        state_filter: str | None = None,
        institution_filter: str | None = None,
        change_keyword: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-mergers`` (FDIC Bank Mergers, Charters & Branches API)."""
        return self.run_actor(
            'fdic-bank-mergers',
            _clean_camel_kwargs(
                extra_input,
                min_year=min_year,
                state_filter=state_filter,
                institution_filter=institution_filter,
                change_keyword=change_keyword,
                max_records=max_records,
            ),
        )

    def fetch_worldbank_development_projects(
        self,
        *,
        status_filter: str | None = None,
        search_query: str | None = None,
        country_code: str | None = None,
        min_commitment_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``worldbank-development-projects`` (World Bank Global Development Projects & Financing API)."""
        return self.run_actor(
            'worldbank-development-projects',
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                search_query=search_query,
                country_code=country_code,
                min_commitment_usd=min_commitment_usd,
                max_records=max_records,
            ),
        )

    def scrape_sec_10qa_restatements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-10qa-restatements`` (SEC Form 10-Q/A Restatements & Amendments API)."""
        return self.run_actor(
            'sec-10qa-restatements',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_n6_variable_life(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n6-variable-life`` (SEC Form N-6 Variable Life Insurance Filings API)."""
        return self.run_actor(
            'sec-n6-variable-life',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_securities_lending(
        self,
        *,
        num_operations: int | None = None,
        cusip_filter: str | None = None,
        accepted_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-securities-lending`` (NY Fed Securities Lending Operations & CUSIP API)."""
        return self.run_actor(
            'nyfed-securities-lending',
            _clean_camel_kwargs(
                extra_input,
                num_operations=num_operations,
                cusip_filter=cusip_filter,
                accepted_only=accepted_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_15f12b_foreign_exits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-15f12b-foreign-exits`` (SEC Form 15F Foreign Issuer Delistings & Exits API)."""
        return self.run_actor(
            'sec-15f12b-foreign-exits',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mspd_cusips(
        self,
        *,
        security_class: str | None = None,
        cusip_filter: str | None = None,
        min_outstanding_mil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mspd-cusips`` (US Treasury MSPD CUSIPs & Outstanding Securities API)."""
        return self.run_actor(
            'treasury-mspd-cusips',
            _clean_camel_kwargs(
                extra_input,
                security_class=security_class,
                cusip_filter=cusip_filter,
                min_outstanding_mil=min_outstanding_mil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_fdic_bank_demographics(
        self,
        *,
        report_date: str | None = None,
        territory_filter: str | None = None,
        cbsa_search: str | None = None,
        min_offices: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-demographics`` (FDIC Bank Demographics & Office Network API)."""
        return self.run_actor(
            'fdic-bank-demographics',
            _clean_camel_kwargs(
                extra_input,
                report_date=report_date,
                territory_filter=territory_filter,
                cbsa_search=cbsa_search,
                min_offices=min_offices,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_posasr_shelf_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-posasr-shelf-amendments`` (SEC Form POSASR Shelf Amendments API)."""
        return self.run_actor(
            'sec-posasr-shelf-amendments',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_defillama_lsd_staking(
        self,
        *,
        mechanism_type: str | None = None,
        search_query: str | None = None,
        max_abs_peg_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``defillama-lsd-staking`` (DefiLlama LSD Staking Rates & ETH Peg API)."""
        return self.run_actor(
            'defillama-lsd-staking',
            _clean_camel_kwargs(
                extra_input,
                mechanism_type=mechanism_type,
                search_query=search_query,
                max_abs_peg_pct=max_abs_peg_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_abs15g_securitizations(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-abs15g-securitizations`` (SEC Form ABS-15G Securitizations & ABS API)."""
        return self.run_actor(
            'sec-abs15g-securitizations',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                issuer_filter=issuer_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mspd_debt_limit(
        self,
        *,
        sort_by: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mspd-debt-limit`` (US Treasury MSPD Statutory Debt Limit API)."""
        return self.run_actor(
            'treasury-mspd-debt-limit',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                category_filter=category_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b1_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b1-prospectuses`` (SEC Form 424B1 Prospectuses & Offerings API)."""
        return self.run_actor(
            'sec-424b1-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_f8_f80_canadian_ma(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-f8-f80-canadian-ma`` (SEC Form F-8/F-9/F-80 Canadian M&A API)."""
        return self.run_actor(
            'sec-f8-f80-canadian-ma',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_13fnt_institutional_notices(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        manager_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-13fnt-institutional-notices`` (SEC Form 13F-NT Institutional Notices API)."""
        return self.run_actor(
            'sec-13fnt-institutional-notices',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                manager_filter=manager_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_sf1_sf3_securitizations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-sf1-sf3-securitizations`` (SEC Form SF-1 & SF-3 Securitizations API)."""
        return self.run_actor(
            'sec-sf1-sf3-securitizations',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b8_abs_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b8-abs-prospectuses`` (SEC Form 424B8 & 424H ABS Prospectuses API)."""
        return self.run_actor(
            'sec-424b8-abs-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_485bxt_etf_delays(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-485bxt-etf-delays`` (SEC Form 485BXT ETF Delay Filings API)."""
        return self.run_actor(
            'sec-485bxt-etf-delays',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_summary(
        self,
        *,
        exclude_header_rows: bool | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-summary`` (US Treasury MTS Table 9 Summary Receipts & Outlays API)."""
        return self.run_actor(
            'treasury-mts-summary',
            _clean_camel_kwargs(
                extra_input,
                exclude_header_rows=exclude_header_rows,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_epa_ghg_emissions_facilities(
        self,
        *,
        year: int | None = None,
        state: str | None = None,
        search_query: str | None = None,
        naics_prefix: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``epa-ghg-emissions-facilities`` (US EPA GHG Emissions Facilities (GHGRP) API)."""
        return self.run_actor(
            'epa-ghg-emissions-facilities',
            _clean_camel_kwargs(
                extra_input,
                year=year,
                state=state,
                search_query=search_query,
                naics_prefix=naics_prefix,
                max_records=max_records,
            ),
        )

    def fetch_usgs_monitoring_locations(
        self,
        *,
        site_type_code: str | None = None,
        state_name: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``usgs-monitoring-locations`` (USGS Water Monitoring Locations & Gauge Directory API)."""
        return self.run_actor(
            'usgs-monitoring-locations',
            _clean_camel_kwargs(
                extra_input,
                site_type_code=site_type_code,
                state_name=state_name,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    def scrape_sec_497vpi_annuity_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-497vpi-annuity-prospectuses`` (SEC Form 497VPI/VPU Annuity & Life Prospectuses API)."""
        return self.run_actor(
            'sec-497vpi-annuity-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_cash_flows(
        self,
        *,
        transaction_type: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-cash-flows`` (US Treasury DTS Daily Cash Flows API)."""
        return self.run_actor(
            'treasury-dts-cash-flows',
            _clean_camel_kwargs(
                extra_input,
                transaction_type=transaction_type,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mspd_strips(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        cusip_filter: str | None = None,
        min_stripped_amt: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mspd-strips`` (US Treasury MSPD STRIPS Holdings API)."""
        return self.run_actor(
            'treasury-mspd-strips',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                cusip_filter=cusip_filter,
                min_stripped_amt=min_stripped_amt,
                max_records=max_records,
            ),
        )

    def fetch_fdic_bank_industry_summary(
        self,
        *,
        year_filter: int | None = None,
        charter_type: str | None = None,
        state_code: str | None = None,
        state_name_query: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``fdic-bank-industry-summary`` (FDIC Bank Industry Historical Summary API)."""
        return self.run_actor(
            'fdic-bank-industry-summary',
            _clean_camel_kwargs(
                extra_input,
                year_filter=year_filter,
                charter_type=charter_type,
                state_code=state_code,
                state_name_query=state_name_query,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_n23c_interval_funds(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n23c-interval-funds`` (SEC Form N-23C Interval Funds & Repurchase API)."""
        return self.run_actor(
            'sec-n23c-interval-funds',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_40app_exemptive_relief(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        applicant_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-40app-exemptive-relief`` (SEC Form 40-APP Exemptive Relief API)."""
        return self.run_actor(
            'sec-40app-exemptive-relief',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                applicant_filter=applicant_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_public_debt_ops(
        self,
        *,
        transaction_type: str | None = None,
        security_market: str | None = None,
        security_type_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-public-debt-ops`` (US Treasury DTS Public Debt Operations API)."""
        return self.run_actor(
            'treasury-dts-public-debt-ops',
            _clean_camel_kwargs(
                extra_input,
                transaction_type=transaction_type,
                security_market=security_market,
                security_type_filter=security_type_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_bis_central_bank_fx(
        self,
        *,
        frequency: str | None = None,
        currency_filter: str | None = None,
        country_code: str | None = None,
        last_n_observations: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``bis-central-bank-fx`` (BIS Central Bank Foreign Exchange Rates API)."""
        return self.run_actor(
            'bis-central-bank-fx',
            _clean_camel_kwargs(
                extra_input,
                frequency=frequency,
                currency_filter=currency_filter,
                country_code=country_code,
                last_n_observations=last_n_observations,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_pos462b_upsize_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-pos462b-upsize-offerings`` (SEC Rule 462(b) Upsize Offerings API)."""
        return self.run_actor(
            'sec-pos462b-upsize-offerings',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_40_17f2_custody_audits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-40-17f2-custody-audits`` (SEC 40-17F2 Custody Audits & 40-17G Bonds API)."""
        return self.run_actor(
            'sec-40-17f2-custody-audits',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_nyfed_treasury_operations(
        self,
        *,
        num_auctions: int | None = None,
        cusip_filter: str | None = None,
        accepted_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``nyfed-treasury-operations`` (NY Fed Treasury Securities Operations & Auctions API)."""
        return self.run_actor(
            'nyfed-treasury-operations',
            _clean_camel_kwargs(
                extra_input,
                num_auctions=num_auctions,
                cusip_filter=cusip_filter,
                accepted_only=accepted_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_ecb_euro_yield_curve(
        self,
        *,
        maturity: str | None = None,
        last_n_observations: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``ecb-euro-yield-curve`` (ECB Euro Area Yield Curve Spot Rates API)."""
        return self.run_actor(
            'ecb-euro-yield-curve',
            _clean_camel_kwargs(
                extra_input,
                maturity=maturity,
                last_n_observations=last_n_observations,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_ecb_estr_benchmark(
        self,
        *,
        last_n_observations: int | None = None,
        min_rate_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``ecb-estr-benchmark`` (ECB ESTR Daily Benchmark, Volume & Percentile API)."""
        return self.run_actor(
            'ecb-estr-benchmark',
            _clean_camel_kwargs(
                extra_input,
                last_n_observations=last_n_observations,
                min_rate_pct=min_rate_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_tax_refunds(
        self,
        *,
        sort_by: str | None = None,
        refund_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-tax-refunds`` (US Treasury DTS Income Tax Refunds Issued API)."""
        return self.run_actor(
            'treasury-dts-tax-refunds',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                refund_type_filter=refund_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_mai_muni_reps(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        firm_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-mai-muni-reps`` (SEC Form MA-I Municipal Advisor Reps API)."""
        return self.run_actor(
            'sec-mai-muni-reps',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                firm_filter=firm_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_n8b2_uit_registrations(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        sponsor_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-n8b2-uit-registrations`` (SEC Form N-8B-2 UIT Registrations API)."""
        return self.run_actor(
            'sec-n8b2-uit-registrations',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                sponsor_filter=sponsor_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_t3_trust_indentures(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-t3-trust-indentures`` (SEC Form T-3 Trust Indentures & Restructuring API)."""
        return self.run_actor(
            'sec-t3-trust-indentures',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_253g_rega_supplements(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-253g-rega-supplements`` (SEC Form 253G Reg A Supplements API)."""
        return self.run_actor(
            'sec-253g-rega-supplements',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_financing(
        self,
        *,
        exclude_header_rows: bool | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-financing`` (US Treasury MTS Table 6 Means of Financing API)."""
        return self.run_actor(
            'treasury-mts-financing',
            _clean_camel_kwargs(
                extra_input,
                exclude_header_rows=exclude_header_rows,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    def scrape_sec_s3d_drip_plans(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-s3d-drip-plans`` (SEC Form S-3D & S-3DPOS DRIP Plans API)."""
        return self.run_actor(
            'sec-s3d-drip-plans',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_tax_deposits(
        self,
        *,
        sort_by: str | None = None,
        deposit_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-tax-deposits`` (US Treasury DTS Federal Tax Deposits API)."""
        return self.run_actor(
            'treasury-dts-tax-deposits',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                deposit_type_filter=deposit_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mspd_debt_held_public(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mspd-debt-held-public`` (US Treasury MSPD Debt Held by Public API)."""
        return self.run_actor(
            'treasury-mspd-debt-held-public',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_form5_annual_insiders(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        ticker_or_company: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-form5-annual-insiders`` (SEC Form 5 Annual Insider Filings API)."""
        return self.run_actor(
            'sec-form5-annual-insiders',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                ticker_or_company=ticker_or_company,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    def scrape_sec_424b7_resale_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-424b7-resale-prospectuses`` (SEC Form 424B7 Resale Prospectuses API)."""
        return self.run_actor(
            'sec-424b7-resale-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_debt_limit(
        self,
        *,
        sort_by: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-debt-limit`` (US Treasury DTS Debt Subject to Limit API)."""
        return self.run_actor(
            'treasury-dts-debt-limit',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                category_filter=category_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_cash_investments(
        self,
        *,
        sort_by: str | None = None,
        transaction_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-cash-investments`` (US Treasury DTS Cash Investments API)."""
        return self.run_actor(
            'treasury-dts-cash-investments',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                transaction_filter=transaction_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_budget_results(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-budget-results`` (US Treasury MTS Budget Results API)."""
        return self.run_actor(
            'treasury-mts-budget-results',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_delam_ipo_delays(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-delam-ipo-delays`` (SEC Form DEL AM IPO Delays API)."""
        return self.run_actor(
            'sec-delam-ipo-delays',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_18k_sovereign_debt(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sovereign_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-18k-sovereign-debt`` (SEC Form 18-K Sovereign Debt Filings API)."""
        return self.run_actor(
            'sec-18k-sovereign-debt',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sovereign_filter=sovereign_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_497ad_fund_ads(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-497ad-fund-ads`` (SEC Form 497AD Fund Advertisements API)."""
        return self.run_actor(
            'sec-497ad-fund-ads',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_receipts_outlays(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-receipts-outlays`` (US Treasury MTS Receipts & Outlays API)."""
        return self.run_actor(
            'treasury-mts-receipts-outlays',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_425_merger_communications(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-425-merger-communications`` (SEC Form 425 M&A Merger Communications API)."""
        return self.run_actor(
            'sec-425-merger-communications',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_monthly_flow(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-monthly-flow`` (US Treasury MTS Monthly Flow API)."""
        return self.run_actor(
            'treasury-mts-monthly-flow',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_savings_bonds_pcs(
        self,
        *,
        sort_by: str | None = None,
        series_filter: str | None = None,
        type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-savings-bonds-pcs`` (US Treasury Savings Bonds PCS API)."""
        return self.run_actor(
            'treasury-savings-bonds-pcs',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                series_filter=series_filter,
                type_filter=type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_posex_exhibit_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-posex-exhibit-amendments`` (SEC Form POS EX Exhibit Amendments API)."""
        return self.run_actor(
            'sec-posex-exhibit-amendments',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_aw_amendment_withdrawals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-aw-amendment-withdrawals`` (SEC Form AW Amendment Withdrawals API)."""
        return self.run_actor(
            'sec-aw-amendment-withdrawals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_title_xii_advances(
        self,
        *,
        sort_by: str | None = None,
        state_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-title-xii-advances`` (US Treasury Title XII Advances API)."""
        return self.run_actor(
            'treasury-title-xii-advances',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                state_filter=state_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_497j_fund_certifications(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-497j-fund-certifications`` (SEC Form 497J Fund Certifications API)."""
        return self.run_actor(
            'sec-497j-fund-certifications',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_40_24b2_fund_literature(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-40-24b2-fund-literature`` (SEC Form 40-24B2 Fund Literature API)."""
        return self.run_actor(
            'sec-40-24b2-fund-literature',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_slgs_muni_securities(
        self,
        *,
        sort_by: str | None = None,
        security_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-slgs-muni-securities`` (US Treasury SLGS Municipal Securities API)."""
        return self.run_actor(
            'treasury-slgs-muni-securities',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_type_filter=security_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_ncsrs_semiannual_reports(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-ncsrs-semiannual-reports`` (SEC Form N-CSRS Semi-Annual Reports API)."""
        return self.run_actor(
            'sec-ncsrs-semiannual-reports',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_1sa_rega_semiannuals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-1sa-rega-semiannuals`` (SEC Form 1-SA Reg A Semiannual Reports API)."""
        return self.run_actor(
            'sec-1sa-rega-semiannuals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_securities_redemptions(
        self,
        *,
        sort_by: str | None = None,
        security_type_filter: str | None = None,
        security_class_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-securities-redemptions`` (US Treasury Securities Redemptions API)."""
        return self.run_actor(
            'treasury-securities-redemptions',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_type_filter=security_type_filter,
                security_class_filter=security_class_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def scrape_sec_car_regcf_annuals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-car-regcf-annuals`` (SEC Form C-AR Reg CF Annual Reports API)."""
        return self.run_actor(
            'sec-car-regcf-annuals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def scrape_sec_ta1_transfer_agents(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``sec-ta1-transfer-agents`` (SEC Form TA-1 Transfer Agent Registrations API)."""
        return self.run_actor(
            'sec-ta1-transfer-agents',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    def fetch_treasury_securities_sales_term(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        term_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-securities-sales-term`` (US Treasury Securities Sales by Term API)."""
        return self.run_actor(
            'treasury-securities-sales-term',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                term_filter=term_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_dts_tax_transfers(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-dts-tax-transfers`` (US Treasury DTS Tax Transfers API)."""
        return self.run_actor(
            'treasury-dts-tax-transfers',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_savings_bonds_mud(
        self,
        *,
        sort_by: str | None = None,
        series_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-savings-bonds-mud`` (US Treasury Savings Bonds MUD API)."""
        return self.run_actor(
            'treasury-savings-bonds-mud',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                series_filter=series_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_agency_borrowing(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-agency-borrowing`` (US Treasury MTS Agency Borrowing API)."""
        return self.run_actor(
            'treasury-mts-agency-borrowing',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_trust_investments(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-trust-investments`` (US Treasury MTS Trust Investments API)."""
        return self.run_actor(
            'treasury-mts-trust-investments',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_loan_financing(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-loan-financing`` (US Treasury MTS Loan Financing API)."""
        return self.run_actor(
            'treasury-mts-loan-financing',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    def fetch_treasury_mts_trust_fund_impact(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Run ``treasury-mts-trust-fund-impact`` (US Treasury MTS Trust Fund Impact API)."""
        return self.run_actor(
            'treasury-mts-trust-fund-impact',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )


class AsyncB2BLeadsClient(_BaseClient):
    """Asynchronous Python SDK client for all 216 ``murmuring_booth`` Apify Actors."""

    def __init__(
        self,
        token: str | None = None,
        *,
        base_url: str = APIFY_API_BASE_URL,
        timeout: float = 120.0,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        auth_mode: Literal["bearer", "query"] = "bearer",
        transport: httpx.AsyncBaseTransport | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            token=token,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            backoff_factor=backoff_factor,
            auth_mode=auth_mode,
        )
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            headers=self._default_headers(),
            timeout=self.timeout,
            transport=transport,
        )

    async def __aenter__(self) -> AsyncB2BLeadsClient:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying ``httpx.AsyncClient`` if owned by this instance."""
        if self._owns_client:
            await self._client.aclose()

    async def run_actor(
        self,
        actor_slug: str,
        actor_input: Mapping[str, Any] | None = None,
        *,
        merge_defaults: bool = True,
        timeout_secs: int | None = None,
        memory_mbytes: int | None = None,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Execute an Apify Actor asynchronously and return its dataset items."""
        spec = get_actor(actor_slug)
        url = self._actor_url(spec.slug)
        payload = _build_payload(spec.slug, actor_input, merge_defaults=merge_defaults)
        params = _build_query_params(
            token=self.token,
            auth_mode=self.auth_mode,
            timeout_secs=timeout_secs,
            memory_mbytes=memory_mbytes,
            limit=limit,
        )

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.post(
                    url,
                    json=payload,
                    params=params or None,
                    headers=self._default_headers(),
                )
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(self.backoff_factor * (2**attempt))
                    continue
                raise ApifyAPIError(
                    f"Network error calling Actor '{spec.slug}' after {self.max_retries + 1} attempts: {exc}",
                    actor_slug=spec.slug,
                ) from exc

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                await asyncio.sleep(self.backoff_factor * (2**attempt))
                continue

            _raise_for_status(response, spec.slug)
            return _parse_dataset_response(response, spec.slug)

        raise ApifyAPIError(
            f"Actor '{spec.slug}' failed after {self.max_retries + 1} attempts.",
            actor_slug=spec.slug,
        ) from last_exc

    # --- 216 Async Typed Convenience Methods ---

    async def scrape_unified_ats_jobs(
        self,
        companies: Sequence[str],
        *,
        keywords: Sequence[str] | None = None,
        remote_only: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "unified-ats-jobs-scraper",
            _clean_kwargs(
                {
                    "companies": list(companies),
                    "keywords": list(keywords) if keywords is not None else None,
                    "remoteOnly": remote_only,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def scrape_shopify_leads_catalog(
        self,
        store_urls: Sequence[str],
        *,
        max_products_per_store: int | None = None,
        include_marketing_stack: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "shopify-leads-catalog",
            _clean_kwargs(
                {
                    "storeUrls": list(store_urls),
                    "maxProductsPerStore": max_products_per_store,
                    "includeMarketingStack": include_marketing_stack,
                },
                extra_input,
            ),
        )

    async def scrape_appstore_aso_reviews(
        self,
        app_ids: Sequence[str],
        *,
        countries: Sequence[str] | None = None,
        max_reviews: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "appstore-aso-reviews",
            _clean_kwargs(
                {
                    "appIds": list(app_ids),
                    "countries": list(countries) if countries is not None else None,
                    "maxReviews": max_reviews,
                },
                extra_input,
            ),
        )

    async def scrape_google_play_reviews(
        self,
        app_ids: Sequence[str],
        *,
        country: str | None = None,
        max_reviews: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "google-play-reviews-intel",
            _clean_kwargs(
                {
                    "appIds": list(app_ids),
                    "country": country,
                    "maxReviews": max_reviews,
                },
                extra_input,
            ),
        )

    async def find_substack_creator_leads(
        self,
        queries: Sequence[str],
        *,
        categories: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "substack-creator-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "categories": list(categories) if categories is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_sec_form_d_startups(
        self,
        *,
        days_back: int | None = None,
        min_amount_raised: float | None = None,
        states: Sequence[str] | None = None,
        industry_groups: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "sec-form-d-startup-leads",
            _clean_kwargs(
                {
                    "daysBack": days_back,
                    "minAmountRaised": min_amount_raised,
                    "states": list(states) if states is not None else None,
                    "industryGroups": list(industry_groups) if industry_groups is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_yc_startup_founders(
        self,
        *,
        batches: Sequence[str] | None = None,
        industries: Sequence[str] | None = None,
        is_hiring: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "yc-startup-founder-leads",
            _clean_kwargs(
                {
                    "batches": list(batches) if batches is not None else None,
                    "industries": list(industries) if industries is not None else None,
                    "isHiring": is_hiring,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def enrich_domain_contacts(
        self,
        domains: Sequence[str],
        *,
        max_pages_per_domain: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "domain-contact-tech-leads",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "maxPagesPerDomain": max_pages_per_domain,
                },
                extra_input,
            ),
        )

    async def scrape_chrome_webstore_intel(
        self,
        queries: Sequence[str],
        *,
        min_users: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "chrome-webstore-intel",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "minUsers": min_users,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_clinical_trials_sponsors(
        self,
        conditions: Sequence[str],
        *,
        status: str | None = None,
        phases: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "clinical-trials-sponsor-leads",
            _clean_kwargs(
                {
                    "conditions": list(conditions),
                    "status": status,
                    "phases": list(phases) if phases is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_podcast_host_emails(
        self,
        queries: Sequence[str],
        *,
        country: str | None = None,
        active_within_days: int | None = None,
        require_email: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "podcast-host-email-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "country": country,
                    "activeWithinDays": active_within_days,
                    "requireEmail": require_email,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def scrape_woocommerce_leads_catalog(
        self,
        store_urls: Sequence[str],
        *,
        max_products_per_store: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "woocommerce-leads-catalog",
            _clean_kwargs(
                {
                    "storeUrls": list(store_urls),
                    "maxProductsPerStore": max_products_per_store,
                },
                extra_input,
            ),
        )

    async def monitor_google_news_pr(
        self,
        queries: Sequence[str],
        *,
        countries: Sequence[str] | None = None,
        language: str | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "google-news-pr-monitor",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "countries": list(countries) if countries is not None else None,
                    "language": language,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def fetch_remote_jobs_mega_feed(
        self,
        *,
        keywords: Sequence[str] | None = None,
        sources: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "remote-jobs-mega-feed",
            _clean_kwargs(
                {
                    "keywords": list(keywords) if keywords is not None else None,
                    "sources": list(sources) if sources is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def audit_domain_dmarc_security(
        self,
        domains: Sequence[str],
        *,
        include_whois: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "domain-whois-dns-security",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "includeWhois": include_whois,
                },
                extra_input,
            ),
        )

    async def find_hn_hiring_launches(
        self,
        *,
        mode: str | None = None,
        keywords: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "hn-hiring-launch-leads",
            _clean_kwargs(
                {
                    "mode": mode,
                    "keywords": list(keywords) if keywords is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_us_federal_contracts(
        self,
        *,
        keywords: Sequence[str] | None = None,
        naics_codes: Sequence[str] | None = None,
        min_award_amount: float | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "us-federal-contract-leads",
            _clean_kwargs(
                {
                    "keywords": list(keywords) if keywords is not None else None,
                    "naicsCodes": list(naics_codes) if naics_codes is not None else None,
                    "minAwardAmount": min_award_amount,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def analyze_youtube_videos(
        self,
        *,
        video_urls: Sequence[str] | None = None,
        search_queries: Sequence[str] | None = None,
        extract_sponsors: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "youtube-video-intel-api",
            _clean_kwargs(
                {
                    "videoUrls": list(video_urls) if video_urls is not None else None,
                    "searchQueries": list(search_queries) if search_queries is not None else None,
                    "extractSponsors": extract_sponsors,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def monitor_openfda_recalls(
        self,
        *,
        product_types: Sequence[str] | None = None,
        search: str | None = None,
        days_back: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "openfda-recalls-intel",
            _clean_kwargs(
                {
                    "productTypes": list(product_types) if product_types is not None else None,
                    "search": search,
                    "daysBack": days_back,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_devtools_maintainers(
        self,
        queries: Sequence[str],
        *,
        registries: Sequence[str] | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "devtools-maintainer-leads",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "registries": list(registries) if registries is not None else None,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_arxiv_openalex_researchers(
        self,
        queries: Sequence[str],
        *,
        from_year: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "arxiv-openalex-researchers",
            _clean_kwargs(
                {
                    "queries": list(queries),
                    "fromYear": from_year,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def fetch_dexscreener_tokens(
        self,
        *,
        chains: Sequence[str] | None = None,
        queries: Sequence[str] | None = None,
        min_liquidity_usd: float | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "dexscreener-token-intel",
            _clean_kwargs(
                {
                    "chains": list(chains) if chains is not None else None,
                    "queries": list(queries) if queries is not None else None,
                    "minLiquidityUsd": min_liquidity_usd,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def find_mastodon_fediverse_leads(
        self,
        hashtags: Sequence[str],
        *,
        instances: Sequence[str] | None = None,
        verified_only: bool | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "mastodon-fediverse-leads",
            _clean_kwargs(
                {
                    "hashtags": list(hashtags),
                    "instances": list(instances) if instances is not None else None,
                    "verifiedOnly": verified_only,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def extract_sitemap_jsonld(
        self,
        domains: Sequence[str],
        *,
        schema_types: Sequence[str] | None = None,
        max_urls_per_domain: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "sitemap-jsonld-extractor",
            _clean_kwargs(
                {
                    "domains": list(domains),
                    "schemaTypes": list(schema_types) if schema_types is not None else None,
                    "maxUrlsPerDomain": max_urls_per_domain,
                },
                extra_input,
            ),
        )

    async def find_devto_author_leads(
        self,
        tags: Sequence[str],
        *,
        top_days: int | None = None,
        max_items: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        return await self.run_actor(
            "devto-author-sponsor-leads",
            _clean_kwargs(
                {
                    "tags": list(tags),
                    "topDays": top_days,
                    "maxItems": max_items,
                },
                extra_input,
            ),
        )

    async def fetch_sec_form4_insider_trades(
        self,
        *,
        tickers: Sequence[str] | None = None,
        search_query: str | None = None,
        transaction_codes: Sequence[str] | None = None,
        days_back: int | None = None,
        max_transactions: int | None = None,
        min_transaction_value_usd: float | None = None,
        include_derivatives: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form4-insider-trading`` for SEC EDGAR Form 4 executive insider transactions."""
        return await self.run_actor(
            "sec-form4-insider-trading",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                search_query=search_query,
                transaction_codes=transaction_codes,
                days_back=days_back,
                max_transactions=max_transactions,
                min_transaction_value_usd=min_transaction_value_usd,
                include_derivatives=include_derivatives,
            ),
        )

    async def fetch_sec_13f_holdings(
        self,
        *,
        manager_ciks: Sequence[str] | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        max_holdings_per_filing: int | None = None,
        max_filings: int | None = None,
        min_position_value_usd: int | None = None,
        include_amendments: bool | None = None,
        max_concurrency: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-13f-hedge-fund-holdings`` for Form 13F-HR institutional portfolio holdings.

        Pass ``manager_ciks=[]`` alongside ``search_query`` to discover filings purely via EFTS search.
        """
        return await self.run_actor(
            "sec-13f-hedge-fund-holdings",
            _clean_camel_kwargs(
                extra_input,
                manager_ciks=manager_ciks,
                search_query=search_query,
                issuer_filter=issuer_filter,
                max_holdings_per_filing=max_holdings_per_filing,
                max_filings=max_filings,
                min_position_value_usd=min_position_value_usd,
                include_amendments=include_amendments,
                max_concurrency=max_concurrency,
            ),
        )

    async def fetch_sec_8k_material_events(
        self,
        *,
        tickers: Sequence[str] | None = None,
        search_query: str | None = None,
        item_filter: Sequence[str] | None = None,
        days_back: int | None = None,
        max_filings: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-8k-material-events`` for Form 8-K M&A, cyber & executive events.

        Pass ``tickers=[]`` alongside ``search_query`` to run a market-wide EFTS search.
        """
        return await self.run_actor(
            "sec-8k-material-events",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                search_query=search_query,
                item_filter=item_filter,
                days_back=days_back,
                max_filings=max_filings,
            ),
        )

    async def find_worldbank_tenders(
        self,
        *,
        search_query: str | None = None,
        notice_types: Sequence[str] | None = None,
        country_filter: str | None = None,
        procurement_groups: Sequence[str] | None = None,
        max_notices: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``worldbank-procurement-tenders`` for World Bank tenders, RFPs & contract awards."""
        return await self.run_actor(
            "worldbank-procurement-tenders",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                notice_types=notice_types,
                country_filter=country_filter,
                procurement_groups=procurement_groups,
                max_notices=max_notices,
            ),
        )

    async def find_eu_ted_tenders(
        self,
        *,
        search_query: str | None = None,
        country_code: str | None = None,
        cpv_codes: Sequence[str] | None = None,
        active_only: bool | None = None,
        days_back: int | None = None,
        max_notices: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``eu-ted-public-tenders`` for EU TED v3 public procurement tenders & awards."""
        return await self.run_actor(
            "eu-ted-public-tenders",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                country_code=country_code,
                cpv_codes=cpv_codes,
                active_only=active_only,
                days_back=days_back,
                max_notices=max_notices,
            ),
        )

    async def fetch_nvd_cisa_kev_vulns(
        self,
        *,
        only_cisa_kev: bool | None = None,
        min_cvss_score: float | None = None,
        max_results: int | None = None,
        keyword_search: str | None = None,
        include_epss: bool | None = None,
        cvss_v3_severity: str | None = None,
        cve_id: str | None = None,
        nvd_api_key: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nvd-cisa-kev-vuln-intel`` for NIST NVD CVE 2.0, CISA KEV & EPSS compliance data."""
        return await self.run_actor(
            "nvd-cisa-kev-vuln-intel",
            _clean_camel_kwargs(
                extra_input,
                only_cisa_kev=only_cisa_kev,
                min_cvss_score=min_cvss_score,
                max_results=max_results,
                keyword_search=keyword_search,
                include_epss=include_epss,
                cvss_v3_severity=cvss_v3_severity,
                cve_id=cve_id,
                nvd_api_key=nvd_api_key,
            ),
        )

    async def find_crossref_grant_labs(
        self,
        *,
        search_query: str | None = None,
        funder_doi: str | None = None,
        from_pub_date: str | None = None,
        require_affiliation: bool | None = None,
        max_works: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``crossref-grant-funded-labs`` for grant-funded R&D labs, PIs, ORCIDs & funder DOIs."""
        return await self.run_actor(
            "crossref-grant-funded-labs",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                funder_doi=funder_doi,
                from_pub_date=from_pub_date,
                require_affiliation=require_affiliation,
                max_works=max_works,
            ),
        )

    async def resolve_wikidata_entities(
        self,
        *,
        tickers: Sequence[str] | None = None,
        company_names: Sequence[str] | None = None,
        discover_mode: bool | None = None,
        max_companies: int | None = None,
        require_lei_and_cik: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``wikidata-company-entity-graph`` for LEI, SEC CIK, ISIN & corporate parent trees."""
        return await self.run_actor(
            "wikidata-company-entity-graph",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                company_names=company_names,
                discover_mode=discover_mode,
                max_companies=max_companies,
                require_lei_and_cik=require_lei_and_cik,
            ),
        )

    async def extract_podcast_episode_sponsors(
        self,
        *,
        search_terms: Sequence[str] | None = None,
        rss_feed_urls: Sequence[str] | None = None,
        country: str | None = None,
        max_podcasts_per_term: int | None = None,
        max_episodes_per_podcast: int | None = None,
        only_sponsored_episodes: bool | None = None,
        resolve_sponsor_redirects: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``apple-podcasts-episode-sponsors`` for podcast sponsors, promo codes & host emails.

        Pass ``search_terms=[]`` when querying solely via ``rss_feed_urls``.
        """
        return await self.run_actor(
            "apple-podcasts-episode-sponsors",
            _clean_camel_kwargs(
                extra_input,
                search_terms=search_terms,
                rss_feed_urls=rss_feed_urls,
                country=country,
                max_podcasts_per_term=max_podcasts_per_term,
                max_episodes_per_podcast=max_episodes_per_podcast,
                only_sponsored_episodes=only_sponsored_episodes,
                resolve_sponsor_redirects=resolve_sponsor_redirects,
            ),
        )

    async def scrape_firefox_cross_market_addons(
        self,
        *,
        search_queries: Sequence[str] | None = None,
        category: str | None = None,
        sort_by: str | None = None,
        min_daily_users: int | None = None,
        max_addons_per_query: int | None = None,
        check_chrome_store: bool | None = None,
        stale_only: bool | None = None,
        stale_min_users: int | None = None,
        stale_days_threshold: int | None = None,
        locale: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``chrome-firefox-addon-cross-market`` for Firefox Add-ons & Chrome cross-market deal intel."""
        return await self.run_actor(
            "chrome-firefox-addon-cross-market",
            _clean_camel_kwargs(
                extra_input,
                search_queries=search_queries,
                category=category,
                sort_by=sort_by,
                min_daily_users=min_daily_users,
                max_addons_per_query=max_addons_per_query,
                check_chrome_store=check_chrome_store,
                stale_only=stale_only,
                stale_min_users=stale_min_users,
                stale_days_threshold=stale_days_threshold,
                locale=locale,
            ),
        )

    async def find_nih_biotech_grants(
        self,
        *,
        search_query: str | None = None,
        fiscal_years: Sequence[int] | None = None,
        min_award_amount_usd: int | None = None,
        small_business_only: bool | None = None,
        max_projects: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nih-reporter-biotech-grants`` for NIH RePORTER funded biotech labs, PIs & SBIR/STTR awards."""
        return await self.run_actor(
            "nih-reporter-biotech-grants",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                fiscal_years=fiscal_years,
                min_award_amount_usd=min_award_amount_usd,
                small_business_only=small_business_only,
                max_projects=max_projects,
            ),
        )

    async def monitor_federal_register(
        self,
        *,
        search_query: str | None = None,
        document_types: Sequence[str] | None = None,
        days_back: int | None = None,
        max_documents: int | None = None,
        agencies: Sequence[str] | None = None,
        cfr_title: str | None = None,
        significant_only: bool | None = None,
        open_comments_only: bool | None = None,
        sort_order: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``federal-register-reg-intel`` for US Federal Register rules, EOs, CFR citations & dockets."""
        return await self.run_actor(
            "federal-register-reg-intel",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                document_types=document_types,
                days_back=days_back,
                max_documents=max_documents,
                agencies=agencies,
                cfr_title=cfr_title,
                significant_only=significant_only,
                open_comments_only=open_comments_only,
                sort_order=sort_order,
            ),
        )

    async def fetch_epa_echo_compliance(
        self,
        *,
        states: Sequence[str] | None = None,
        only_with_violations: bool | None = None,
        facility_name_filter: str | None = None,
        max_facilities: int | None = None,
        sort_by: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``epa-echo-compliance-intel`` for US EPA ECHO facility violations, penalties & enforcement."""
        return await self.run_actor(
            "epa-echo-compliance-intel",
            _clean_camel_kwargs(
                extra_input,
                states=states,
                only_with_violations=only_with_violations,
                facility_name_filter=facility_name_filter,
                max_facilities=max_facilities,
                sort_by=sort_by,
            ),
        )

    async def monitor_openfda_maude_events(
        self,
        *,
        search_query: str | None = None,
        event_type: str | None = None,
        max_events: int | None = None,
        manufacturer_name: str | None = None,
        product_code: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        openfda_api_key: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-maude-device-events`` for FDA MAUDE medical device malfunctions, injuries & deaths."""
        return await self.run_actor(
            "openfda-maude-device-events",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                event_type=event_type,
                max_events=max_events,
                manufacturer_name=manufacturer_name,
                product_code=product_code,
                date_from=date_from,
                date_to=date_to,
                openfda_api_key=openfda_api_key,
            ),
        )

    async def scrape_clinicaltrials_biotech(
        self,
        *,
        search_term: str | None = None,
        condition: str | None = None,
        sponsor: str | None = None,
        overall_status: str | None = None,
        phases: Sequence[str] | None = None,
        max_studies: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``clinicaltrials-gov-biotech`` for ClinicalTrials.gov biotech pipeline, sponsors & site countries.

        Pass ``search_term=""`` to query purely by ``condition`` or ``sponsor``.
        """
        return await self.run_actor(
            "clinicaltrials-gov-biotech",
            _clean_camel_kwargs(
                extra_input,
                search_term=search_term,
                condition=condition,
                sponsor=sponsor,
                overall_status=overall_status,
                phases=phases,
                max_studies=max_studies,
            ),
        )

    async def fetch_sec_xbrl_facts(
        self,
        *,
        tickers: Sequence[str] | None = None,
        concepts: Sequence[str] | None = None,
        forms: Sequence[str] | None = None,
        min_fiscal_year: int | None = None,
        max_facts: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-xbrl-financial-facts`` for SEC EDGAR XBRL company financial facts from 10-K/10-Q filings.

        Pass ``concepts=[]`` to extract top core financial concepts or ``forms=[]`` for all filing forms.
        """
        return await self.run_actor(
            "sec-xbrl-financial-facts",
            _clean_camel_kwargs(
                extra_input,
                tickers=tickers,
                concepts=concepts,
                forms=forms,
                min_fiscal_year=min_fiscal_year,
                max_facts=max_facts,
            ),
        )

    async def search_usaspending_contracts(
        self,
        *,
        days_back: int | None = None,
        search_query: str | None = None,
        min_award_amount_usd: float | None = None,
        award_type_codes: Sequence[str] | None = None,
        naics_codes: Sequence[str] | None = None,
        max_awards: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``usaspending-gov-contracts`` for USAspending.gov federal contracts, recipients, NAICS & awards."""
        return await self.run_actor(
            "usaspending-gov-contracts",
            _clean_camel_kwargs(
                extra_input,
                days_back=days_back,
                search_query=search_query,
                min_award_amount_usd=min_award_amount_usd,
                award_type_codes=award_type_codes,
                naics_codes=naics_codes,
                max_awards=max_awards,
            ),
        )

    async def scrape_cms_open_payments(
        self,
        *,
        program_year: int | None = None,
        payer_name: str | None = None,
        recipient_state: str | None = None,
        specialty: str | None = None,
        drug_or_device_name: str | None = None,
        min_amount_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``cms-open-payments-pharma`` for CMS Open Payments (Sunshine Act) pharma & MedTech payments.

        Pass ``payer_name=""`` to query across all reporting payers.
        """
        return await self.run_actor(
            "cms-open-payments-pharma",
            _clean_camel_kwargs(
                extra_input,
                program_year=program_year,
                payer_name=payer_name,
                recipient_state=recipient_state,
                specialty=specialty,
                drug_or_device_name=drug_or_device_name,
                min_amount_usd=min_amount_usd,
                max_records=max_records,
            ),
        )

    async def fetch_fdic_bank_financials(
        self,
        *,
        dataset: str | None = None,
        state_code: str | None = None,
        cert_number: str | None = None,
        bank_name: str | None = None,
        active_only: bool | None = None,
        min_asset_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-financials`` for FDIC BankFind institutions, quarterly Call Reports & bank failures."""
        return await self.run_actor(
            "fdic-bank-financials",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                state_code=state_code,
                cert_number=cert_number,
                bank_name=bank_name,
                active_only=active_only,
                min_asset_usd=min_asset_usd,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_fiscal_data(
        self,
        *,
        dataset: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        security_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-fiscal-debt`` for U.S. Treasury Debt to the Penny, interest rates, auctions & MTS data."""
        return await self.run_actor(
            "treasury-fiscal-debt",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                start_date=start_date,
                end_date=end_date,
                security_filter=security_filter,
                max_records=max_records,
            ),
        )

    async def scrape_openfda_recalls_events(
        self,
        *,
        dataset: str | None = None,
        search_query: str | None = None,
        classification: str | None = None,
        status: str | None = None,
        state_code: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-fda-recalls-events`` for OpenFDA drug, device & food recalls plus MAUDE device events."""
        return await self.run_actor(
            "openfda-fda-recalls-events",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                search_query=search_query,
                classification=classification,
                status=status,
                state_code=state_code,
                max_records=max_records,
            ),
        )

    async def search_nih_biomed_grants(
        self,
        *,
        search_text: str | None = None,
        fiscal_year: int | None = None,
        org_state: str | None = None,
        min_award_amount: int | None = None,
        active_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nih-reporter-biomed-grants`` for NIH RePORTER v2 biomedical grants, PI contacts & budgets."""
        return await self.run_actor(
            "nih-reporter-biomed-grants",
            _clean_camel_kwargs(
                extra_input,
                search_text=search_text,
                fiscal_year=fiscal_year,
                org_state=org_state,
                min_award_amount=min_award_amount,
                active_only=active_only,
                max_records=max_records,
            ),
        )

    async def fetch_federal_register_rules(
        self,
        *,
        document_type: str | None = None,
        search_term: str | None = None,
        agency_slug: str | None = None,
        published_since: str | None = None,
        significant_only: bool | None = None,
        sort_order: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``federal-register-regulations`` for US Federal Register rules, notices, CFR citations & dockets."""
        return await self.run_actor(
            "federal-register-regulations",
            _clean_camel_kwargs(
                extra_input,
                document_type=document_type,
                search_term=search_term,
                agency_slug=agency_slug,
                published_since=published_since,
                significant_only=significant_only,
                sort_order=sort_order,
                max_records=max_records,
            ),
        )

    async def fetch_gleif_lei_records(
        self,
        *,
        entity_name: str | None = None,
        fulltext_query: str | None = None,
        country: str | None = None,
        registration_status: str | None = None,
        entity_status: str | None = None,
        resolve_parents: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``gleif-corporate-lei-graph`` for GLEIF LEI records, BIC/MIC codes & parent ownership graphs."""
        return await self.run_actor(
            "gleif-corporate-lei-graph",
            _clean_camel_kwargs(
                extra_input,
                entity_name=entity_name,
                fulltext_query=fulltext_query,
                country=country,
                registration_status=registration_status,
                entity_status=entity_status,
                resolve_parents=resolve_parents,
                max_records=max_records,
            ),
        )

    async def search_propublica_990_orgs(
        self,
        *,
        query: str | None = None,
        state_code: str | None = None,
        ntee_group: int | None = None,
        subsection_code: int | None = None,
        fetch_latest_filing: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``propublica-nonprofit-990`` for ProPublica IRS Form 990/990-EZ/990-PF nonprofit financials."""
        return await self.run_actor(
            "propublica-nonprofit-990",
            _clean_camel_kwargs(
                extra_input,
                query=query,
                state_code=state_code,
                ntee_group=ntee_group,
                subsection_code=subsection_code,
                fetch_latest_filing=fetch_latest_filing,
                max_records=max_records,
            ),
        )

    async def search_europepmc_publications(
        self,
        *,
        search_query: str | None = None,
        pub_year: int | None = None,
        open_access_only: bool | None = None,
        has_grant_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``europepmc-biomed-publications`` for Europe PMC biomedical papers, affiliations & grants."""
        return await self.run_actor(
            "europepmc-biomed-publications",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                pub_year=pub_year,
                open_access_only=open_access_only,
                has_grant_only=has_grant_only,
                max_records=max_records,
            ),
        )

    async def fetch_sec_form_d_offerings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        include_amendments: bool | None = None,
        min_offering_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form-d-reg-d-offerings`` for SEC EDGAR Form D & D/A Reg D private placement XML filings."""
        return await self.run_actor(
            "sec-form-d-reg-d-offerings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                include_amendments=include_amendments,
                min_offering_usd=min_offering_usd,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_tvl_yields(
        self,
        *,
        dataset: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_or_project: str | None = None,
        stablecoin_only: bool | None = None,
        min_tvl_usd: float | None = None,
        min_apy_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-yields-tvl-intel`` for DefiLlama DeFi protocol TVL & cross-chain yield pool APYs."""
        return await self.run_actor(
            "defillama-yields-tvl-intel",
            _clean_camel_kwargs(
                extra_input,
                dataset=dataset,
                search_query=search_query,
                chain_filter=chain_filter,
                category_or_project=category_or_project,
                stablecoin_only=stablecoin_only,
                min_tvl_usd=min_tvl_usd,
                min_apy_pct=min_apy_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_cpsc_recalls(
        self,
        *,
        recall_date_start: str | None = None,
        recall_date_end: str | None = None,
        search_query: str | None = None,
        product_name: str | None = None,
        manufacturer: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``cpsc-product-recalls`` for US CPSC SaferProducts.gov consumer product recalls & hazards."""
        return await self.run_actor(
            "cpsc-product-recalls",
            _clean_camel_kwargs(
                extra_input,
                recall_date_start=recall_date_start,
                recall_date_end=recall_date_end,
                search_query=search_query,
                product_name=product_name,
                manufacturer=manufacturer,
                max_records=max_records,
            ),
        )

    async def search_arxiv_preprints(
        self,
        *,
        category: str | None = None,
        search_query: str | None = None,
        sort_by: str | None = None,
        sort_order: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``arxiv-ai-research-preprints`` for arXiv AI, ML, NLP, CV & quant research preprints.

        Pass ``category=""`` alongside ``search_query`` to search across all arXiv categories.
        """
        return await self.run_actor(
            "arxiv-ai-research-preprints",
            _clean_camel_kwargs(
                extra_input,
                category=category,
                search_query=search_query,
                sort_by=sort_by,
                sort_order=sort_order,
                max_records=max_records,
            ),
        )

    async def search_openfda_drug_approvals(
        self,
        *,
        application_type: str | None = None,
        search_query: str | None = None,
        sponsor_name: str | None = None,
        brand_name: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-drugs-approvals-nda`` for FDA Drugs@FDA NDA, ANDA & BLA drug approvals."""
        return await self.run_actor(
            "openfda-drugs-approvals-nda",
            _clean_camel_kwargs(
                extra_input,
                application_type=application_type,
                search_query=search_query,
                sponsor_name=sponsor_name,
                brand_name=brand_name,
                max_records=max_records,
            ),
        )

    async def fetch_sec_s1_ipo_filings(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s1-ipo-filings`` for SEC EDGAR S-1, S-1/A, F-1 & 424B4 IPO registration filings."""
        return await self.run_actor(
            "sec-s1-ipo-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    async def fetch_usgs_seismic_events(
        self,
        *,
        lookback_days: int | None = None,
        min_magnitude: float | None = None,
        max_magnitude: float | None = None,
        alert_level: str | None = None,
        tsunami_only: bool | None = None,
        order_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``usgs-earthquakes-catastrophe`` for USGS global earthquakes, tsunamis & PAGER catastrophe alerts."""
        return await self.run_actor(
            "usgs-earthquakes-catastrophe",
            _clean_camel_kwargs(
                extra_input,
                lookback_days=lookback_days,
                min_magnitude=min_magnitude,
                max_magnitude=max_magnitude,
                alert_level=alert_level,
                tsunami_only=tsunami_only,
                order_by=order_by,
                max_records=max_records,
            ),
        )

    async def search_huggingface_hub(
        self,
        *,
        resource_type: str | None = None,
        search_query: str | None = None,
        author_filter: str | None = None,
        pipeline_tag: str | None = None,
        sort_by: str | None = None,
        min_likes: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``huggingface-models-spaces-intel`` for HuggingFace Hub trending AI models & Spaces analytics."""
        return await self.run_actor(
            "huggingface-models-spaces-intel",
            _clean_camel_kwargs(
                extra_input,
                resource_type=resource_type,
                search_query=search_query,
                author_filter=author_filter,
                pipeline_tag=pipeline_tag,
                sort_by=sort_by,
                min_likes=min_likes,
                max_records=max_records,
            ),
        )

    async def audit_osv_package_vulns(
        self,
        *,
        packages: Sequence[str] | None = None,
        ecosystem: str | None = None,
        severity_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``osv-supply-chain-vuln-intel`` for OSV.dev open-source supply chain CVE & SBOM compliance audits."""
        return await self.run_actor(
            "osv-supply-chain-vuln-intel",
            _clean_camel_kwargs(
                extra_input,
                packages=packages,
                ecosystem=ecosystem,
                severity_filter=severity_filter,
                max_records=max_records,
            ),
        )

    async def scrape_openfda_faers_events(
        self,
        *,
        search_query: str | None = None,
        drug_name: str | None = None,
        reaction_term: str | None = None,
        country_code: str | None = None,
        serious_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-faers-drug-events`` for OpenFDA FAERS drug adverse event safety reports & reactions."""
        return await self.run_actor(
            "openfda-faers-drug-events",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                drug_name=drug_name,
                reaction_term=reaction_term,
                country_code=country_code,
                serious_only=serious_only,
                max_records=max_records,
            ),
        )

    async def scrape_npm_maintainer_leads(
        self,
        *,
        search_query: str | None = None,
        keyword_filter: str | None = None,
        author_filter: str | None = None,
        maintainer_filter: str | None = None,
        min_monthly_downloads: int | None = None,
        require_email: bool | None = None,
        require_repository: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``npm-registry-maintainer-leads`` for npm package download metrics & maintainer email leads."""
        return await self.run_actor(
            "npm-registry-maintainer-leads",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                keyword_filter=keyword_filter,
                author_filter=author_filter,
                maintainer_filter=maintainer_filter,
                min_monthly_downloads=min_monthly_downloads,
                require_email=require_email,
                require_repository=require_repository,
                max_records=max_records,
            ),
        )

    async def search_sec_10k_10q_filings(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-10k-10q-filings`` for SEC EDGAR 10-K, 10-Q & 20-F public earnings filings."""
        return await self.run_actor(
            "sec-10k-10q-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    async def fetch_pubchem_compounds(
        self,
        *,
        compound_names: Sequence[str] | None = None,
        formula_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``pubchem-pharma-compounds`` for NIH PubChem pharmaceutical compounds & molecular properties.

        Pass ``compound_names=[]`` alongside ``formula_query`` to query purely by molecular formula.
        """
        return await self.run_actor(
            "pubchem-pharma-compounds",
            _clean_camel_kwargs(
                extra_input,
                compound_names=compound_names,
                formula_query=formula_query,
                max_records=max_records,
            ),
        )

    async def scrape_sec_13d_activist_holdings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        state_filter: str | None = None,
        min_percent_ownership: float | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-13d-activist-holdings`` for SEC EDGAR Schedule 13D & 13G activist ownership XML filings."""
        return await self.run_actor(
            "sec-13d-activist-holdings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                state_filter=state_filter,
                min_percent_ownership=min_percent_ownership,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    async def scrape_crates_io_rust(
        self,
        *,
        search_query: str | None = None,
        sort_by: str | None = None,
        min_downloads: int | None = None,
        exclude_yanked: bool | None = None,
        include_owners: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``crates-io-rust-ecosystem`` for Crates.io Rust packages, download metrics & GitHub maintainer leads."""
        return await self.run_actor(
            "crates-io-rust-ecosystem",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                sort_by=sort_by,
                min_downloads=min_downloads,
                exclude_yanked=exclude_yanked,
                include_owners=include_owners,
                max_records=max_records,
            ),
        )

    async def search_ror_organizations(
        self,
        *,
        org_type: str | None = None,
        country_code: str | None = None,
        search_query: str | None = None,
        status_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``ror-research-org-graph`` for ROR v2 research organizations, parent graphs & FundRef/ISNI/Wikidata IDs."""
        return await self.run_actor(
            "ror-research-org-graph",
            _clean_camel_kwargs(
                extra_input,
                org_type=org_type,
                country_code=country_code,
                search_query=search_query,
                status_filter=status_filter,
                max_records=max_records,
            ),
        )

    async def search_sec_def14a_proxies(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-def14a-proxy-comp`` for SEC EDGAR DEF 14A, DEFM14A merger & DFAN14A activist proxy filings."""
        return await self.run_actor(
            "sec-def14a-proxy-comp",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    async def search_dockerhub_containers(
        self,
        *,
        search_query: str | None = None,
        min_pull_count: int | None = None,
        official_only: bool | None = None,
        automated_only: bool | None = None,
        enrich_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``dockerhub-container-intel`` for Docker Hub container pull counts, stars & DevTool adoption metrics."""
        return await self.run_actor(
            "dockerhub-container-intel",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                min_pull_count=min_pull_count,
                official_only=official_only,
                automated_only=automated_only,
                enrich_details=enrich_details,
                max_records=max_records,
            ),
        )

    async def search_nuget_packages(
        self,
        *,
        search_query: str | None = None,
        package_type: str | None = None,
        include_prerelease: bool | None = None,
        min_downloads: int | None = None,
        verified_only: bool | None = None,
        vulnerable_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nuget-dotnet-packages`` for NuGet .NET package downloads, verified owners & CVE vulnerability audits."""
        return await self.run_actor(
            "nuget-dotnet-packages",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                package_type=package_type,
                include_prerelease=include_prerelease,
                min_downloads=min_downloads,
                verified_only=verified_only,
                vulnerable_only=vulnerable_only,
                max_records=max_records,
            ),
        )

    async def fetch_nhtsa_vehicle_recalls(
        self,
        *,
        data_type: str | None = None,
        makes: Sequence[str] | None = None,
        models: Sequence[str] | None = None,
        model_years: Sequence[int] | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nhtsa-vehicle-recalls`` for US DOT NHTSA vehicle safety recalls & owner complaints."""
        return await self.run_actor(
            "nhtsa-vehicle-recalls",
            _clean_camel_kwargs(
                extra_input,
                data_type=data_type,
                makes=makes,
                models=models,
                model_years=model_years,
                max_records=max_records,
            ),
        )

    async def fetch_wikimedia_brand_attention(
        self,
        *,
        mode: str | None = None,
        articles: Sequence[str] | None = None,
        project: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``wikimedia-brand-attention`` for Wikipedia brand pageview momentum, Wikidata QIDs & top trending pages."""
        return await self.run_actor(
            "wikimedia-brand-attention",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                articles=articles,
                project=project,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    async def scrape_rubygems_maintainers(
        self,
        *,
        search_query: str | None = None,
        min_downloads: int | None = None,
        include_owners: bool | None = None,
        require_source_repo: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``rubygems-maintainer-leads`` for RubyGems package metadata, MFA posture & maintainer handles."""
        return await self.run_actor(
            "rubygems-maintainer-leads",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                min_downloads=min_downloads,
                include_owners=include_owners,
                require_source_repo=require_source_repo,
                max_records=max_records,
            ),
        )

    async def scrape_pypi_package_stats(
        self,
        *,
        packages: Sequence[str] | None = None,
        min_monthly_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``pypistats-python-downloads`` for PyPI Python package download velocity, licenses & author emails."""
        return await self.run_actor(
            "pypistats-python-downloads",
            _clean_camel_kwargs(
                extra_input,
                packages=packages,
                min_monthly_downloads=min_monthly_downloads,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_protocols(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        category: str | None = None,
        chain: str | None = None,
        min_tvl_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-protocols-tvl`` for DefiLlama DeFi protocol TVL, chains, changes & audit counts."""
        return await self.run_actor(
            "defillama-protocols-tvl",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                category=category,
                chain=chain,
                min_tvl_usd=min_tvl_usd,
                max_records=max_records,
            ),
        )

    async def fetch_nasa_eonet_hazards(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        days: int | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nasa-eonet-natural-hazards`` for NASA EONET live wildfires, cyclones, volcanoes & hazard feeds."""
        return await self.run_actor(
            "nasa-eonet-natural-hazards",
            _clean_camel_kwargs(
                extra_input,
                status=status,
                category=category,
                days=days,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    async def search_dexscreener_pools(
        self,
        *,
        mode: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_liquidity_usd: float | None = None,
        min_volume_24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``dexscreener-token-pools`` for live DexScreener DEX pools, liquidity, 24h volume & boosted tokens."""
        return await self.run_actor(
            "dexscreener-token-pools",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                search_query=search_query,
                chain_filter=chain_filter,
                min_liquidity_usd=min_liquidity_usd,
                min_volume_24h_usd=min_volume_24h_usd,
                max_records=max_records,
            ),
        )

    async def fetch_imf_weo_forecasts(
        self,
        *,
        indicator_code: str | None = None,
        country_codes: Sequence[str] | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        include_aggregates: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``imf-weo-macro-forecasts`` for IMF World Economic Outlook sovereign & regional macroeconomic forecasts."""
        return await self.run_actor(
            "imf-weo-macro-forecasts",
            _clean_camel_kwargs(
                extra_input,
                indicator_code=indicator_code,
                country_codes=country_codes,
                start_year=start_year,
                end_year=end_year,
                include_aggregates=include_aggregates,
                max_records=max_records,
            ),
        )

    async def scrape_hackernews_hiring_launches(
        self,
        *,
        mode: str | None = None,
        search_query: str | None = None,
        remote_only: bool | None = None,
        min_points: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``hackernews-yc-hiring-launches`` for Hacker News Who's Hiring startup jobs & Show HN product launches."""
        return await self.run_actor(
            "hackernews-yc-hiring-launches",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                search_query=search_query,
                remote_only=remote_only,
                min_points=min_points,
                max_records=max_records,
            ),
        )

    async def scrape_sec_form_c_crowdfunding(
        self,
        *,
        form_filter: str | None = None,
        date_range: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form-c-crowdfunding`` for SEC EDGAR Form C startup crowdfunding & financials XML filings."""
        return await self.run_actor(
            "sec-form-c-crowdfunding",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                date_range=date_range,
                search_query=search_query,
                state_filter=state_filter,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    async def search_openfda_device_510k(
        self,
        *,
        search_query: str | None = None,
        advisory_committee: str | None = None,
        country_code: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-device-510k`` for OpenFDA 510(k) medical device clearances & applicant contacts."""
        return await self.run_actor(
            "openfda-device-510k",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                advisory_committee=advisory_committee,
                country_code=country_code,
                max_records=max_records,
            ),
        )

    async def fetch_geckoterminal_dex_pools(
        self,
        *,
        mode: str | None = None,
        network: str | None = None,
        min_liquidity_usd: float | None = None,
        min_volume_24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``geckoterminal-dex-pools`` for GeckoTerminal trending, top & new multi-chain DEX liquidity pools."""
        return await self.run_actor(
            "geckoterminal-dex-pools",
            _clean_camel_kwargs(
                extra_input,
                mode=mode,
                network=network,
                min_liquidity_usd=min_liquidity_usd,
                min_volume_24h_usd=min_volume_24h_usd,
                max_records=max_records,
            ),
        )

    async def fetch_kraken_spot_markets(
        self,
        *,
        quote_currency: str | None = None,
        search_query: str | None = None,
        online_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``kraken-spot-markets`` for Kraken Pro spot orderbook spreads, VWAP & 24h volume."""
        return await self.run_actor(
            "kraken-spot-markets",
            _clean_camel_kwargs(
                extra_input,
                quote_currency=quote_currency,
                search_query=search_query,
                online_only=online_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_orcid_scholars(
        self,
        *,
        search_query: str | None = None,
        affiliation_filter: str | None = None,
        require_affiliation: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``orcid-research-scholars`` for ORCID biotech & academic principal investigator profiles."""
        return await self.run_actor(
            "orcid-research-scholars",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                affiliation_filter=affiliation_filter,
                require_affiliation=require_affiliation,
                max_records=max_records,
            ),
        )

    async def search_zenodo_research(
        self,
        *,
        search_query: str | None = None,
        resource_type: str | None = None,
        access_right: str | None = None,
        sort_by: str | None = None,
        min_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``zenodo-open-research`` for CERN Zenodo open AI datasets, software & DOIs."""
        return await self.run_actor(
            "zenodo-open-research",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                resource_type=resource_type,
                access_right=access_right,
                sort_by=sort_by,
                min_downloads=min_downloads,
                max_records=max_records,
            ),
        )

    async def inspect_deps_dev_openssf(
        self,
        *,
        ecosystem: str | None = None,
        packages: Sequence[str] | None = None,
        include_dependencies: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``deps-dev-openssf-intel`` for Google deps.dev OpenSSF Scorecard & supply-chain risk intel."""
        return await self.run_actor(
            "deps-dev-openssf-intel",
            _clean_camel_kwargs(
                extra_input,
                ecosystem=ecosystem,
                packages=packages,
                include_dependencies=include_dependencies,
                max_records=max_records,
            ),
        )

    async def search_openfda_food_recalls(
        self,
        *,
        classification: str | None = None,
        status: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-food-enforcement`` for US FDA food recalls & enforcement actions."""
        return await self.run_actor(
            "openfda-food-enforcement",
            _clean_camel_kwargs(
                extra_input,
                classification=classification,
                status=status,
                search_query=search_query,
                state_filter=state_filter,
                max_records=max_records,
            ),
        )

    async def fetch_nws_weather_alerts(
        self,
        *,
        severity: str | None = None,
        certainty: str | None = None,
        state_code: str | None = None,
        event_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nws-active-weather-alerts`` for live NOAA NWS active weather alerts & warnings."""
        return await self.run_actor(
            "nws-active-weather-alerts",
            _clean_camel_kwargs(
                extra_input,
                severity=severity,
                certainty=certainty,
                state_code=state_code,
                event_filter=event_filter,
                max_records=max_records,
            ),
        )

    async def fetch_coinbase_spot_markets(
        self,
        *,
        quote_currency: str | None = None,
        search_query: str | None = None,
        active_only: bool | None = None,
        min_volume_30d_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``coinbase-spot-market`` for Coinbase Exchange live spot markets, OHLC & 24h/30d volumes."""
        return await self.run_actor(
            "coinbase-spot-market",
            _clean_camel_kwargs(
                extra_input,
                quote_currency=quote_currency,
                search_query=search_query,
                active_only=active_only,
                min_volume_30d_usd=min_volume_30d_usd,
                max_records=max_records,
            ),
        )

    async def fetch_aviation_metar_weather(
        self,
        *,
        airport_codes: Sequence[str] | None = None,
        bbox: str | None = None,
        flight_category_filter: str | None = None,
        hours_back: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``aviationweather-metar-ops`` for NOAA/NWS airport METAR weather & VFR/IFR flight categories."""
        return await self.run_actor(
            "aviationweather-metar-ops",
            _clean_camel_kwargs(
                extra_input,
                airport_codes=airport_codes,
                bbox=bbox,
                flight_category_filter=flight_category_filter,
                hours_back=hours_back,
                max_records=max_records,
            ),
        )

    async def scrape_sec_form_144_sales(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        state_filter: str | None = None,
        min_market_value_usd: float | None = None,
        parse_xml_details: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form-144-insider-sales`` for SEC EDGAR Form 144 planned insider stock sales XML filings."""
        return await self.run_actor(
            "sec-form-144-insider-sales",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                state_filter=state_filter,
                min_market_value_usd=min_market_value_usd,
                parse_xml_details=parse_xml_details,
                max_records=max_records,
            ),
        )

    async def fetch_frankfurter_ecb_fx(
        self,
        *,
        base_currency: str | None = None,
        target_currencies: Sequence[str] | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``frankfurter-ecb-fx-rates`` for ECB foreign exchange rates, daily series & volatility analytics."""
        return await self.run_actor(
            "frankfurter-ecb-fx-rates",
            _clean_camel_kwargs(
                extra_input,
                base_currency=base_currency,
                target_currencies=target_currencies,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_apple_podcasts_charts(
        self,
        *,
        country: str | None = None,
        genre_filter: str | None = None,
        enrich_feeds: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``apple-podcasts-top-charts`` for Apple Podcasts top charts & batch-enriched RSS feed URLs."""
        return await self.run_actor(
            "apple-podcasts-top-charts",
            _clean_camel_kwargs(
                extra_input,
                country=country,
                genre_filter=genre_filter,
                enrich_feeds=enrich_feeds,
                max_records=max_records,
            ),
        )

    async def scrape_sec_reg_a_offerings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        tier_filter: str | None = None,
        min_aggregate_offering_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-reg-a-offerings`` for SEC EDGAR Regulation A+ (Form 1-A) mini-IPO offerings & financials."""
        return await self.run_actor(
            "sec-reg-a-offerings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                tier_filter=tier_filter,
                min_aggregate_offering_usd=min_aggregate_offering_usd,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_reference_rates(
        self,
        *,
        rate_type: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-reference-rates`` for NY Fed SOFR, EFFR, OBFR, TGCR, BGCR & SOFRAI benchmark rates."""
        return await self.run_actor(
            "nyfed-reference-rates",
            _clean_camel_kwargs(
                extra_input,
                rate_type=rate_type,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    async def fetch_kraken_futures_funding(
        self,
        *,
        contract_tag: str | None = None,
        quote_filter: str | None = None,
        exclude_suspended: bool | None = None,
        min_volume_quote_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``kraken-futures-funding`` for Kraken Futures perpetual funding rates, basis & open interest."""
        return await self.run_actor(
            "kraken-futures-funding",
            _clean_camel_kwargs(
                extra_input,
                contract_tag=contract_tag,
                quote_filter=quote_filter,
                exclude_suspended=exclude_suspended,
                min_volume_quote_usd=min_volume_quote_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_nport_holdings(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        max_holdings_per_fund: int | None = None,
        min_holding_value_usd: float | None = None,
        asset_category_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-nport-fund-holdings`` for SEC EDGAR Form NPORT-P mutual fund & ETF portfolio holdings."""
        return await self.run_actor(
            "sec-nport-fund-holdings",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                max_holdings_per_fund=max_holdings_per_fund,
                min_holding_value_usd=min_holding_value_usd,
                asset_category_filter=asset_category_filter,
                max_records=max_records,
            ),
        )

    async def fetch_deribit_options_iv(
        self,
        *,
        currency: str | None = None,
        option_type: str | None = None,
        min_open_interest: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``deribit-crypto-options-iv`` for Deribit crypto options chains, implied volatility & open interest."""
        return await self.run_actor(
            "deribit-crypto-options-iv",
            _clean_camel_kwargs(
                extra_input,
                currency=currency,
                option_type=option_type,
                min_open_interest=min_open_interest,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_packagist_packages(
        self,
        *,
        search_query: str | None = None,
        package_type: str | None = None,
        min_downloads: int | None = None,
        include_details: bool | None = None,
        exclude_abandoned: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``packagist-php-packages`` for Packagist PHP Composer packages, download velocity & maintainers."""
        return await self.run_actor(
            "packagist-php-packages",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                package_type=package_type,
                min_downloads=min_downloads,
                include_details=include_details,
                exclude_abandoned=exclude_abandoned,
                max_records=max_records,
            ),
        )

    async def search_openfda_ndc_directory(
        self,
        *,
        product_type: str | None = None,
        search_query: str | None = None,
        labeler_name: str | None = None,
        finished_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-ndc-directory`` for US FDA Drug NDC Directory products, labelers & active ingredients."""
        return await self.run_actor(
            "openfda-ndc-directory",
            _clean_camel_kwargs(
                extra_input,
                product_type=product_type,
                search_query=search_query,
                labeler_name=labeler_name,
                finished_only=finished_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_openfda_animal_vet_events(
        self,
        *,
        species: str | None = None,
        search_query: str | None = None,
        serious_only: bool | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-animal-vet-events`` for US FDA Animal & Veterinary adverse event safety reports."""
        return await self.run_actor(
            "openfda-animal-vet-events",
            _clean_camel_kwargs(
                extra_input,
                species=species,
                search_query=search_query,
                serious_only=serious_only,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def fetch_homebrew_cli_analytics(
        self,
        *,
        package_kind: str | None = None,
        window: str | None = None,
        search_query: str | None = None,
        min_installs: int | None = None,
        include_metadata: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``homebrew-cli-analytics`` for Homebrew CLI formula & cask install analytics and metadata."""
        return await self.run_actor(
            "homebrew-cli-analytics",
            _clean_camel_kwargs(
                extra_input,
                package_kind=package_kind,
                window=window,
                search_query=search_query,
                min_installs=min_installs,
                include_metadata=include_metadata,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ncen_fund_census(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        include_amendments: bool | None = None,
        max_series_per_filing: int | None = None,
        min_total_series: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n-cen-fund-census`` for SEC EDGAR Form N-CEN mutual fund & ETF census filings."""
        return await self.run_actor(
            "sec-n-cen-fund-census",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                include_amendments=include_amendments,
                max_series_per_filing=max_series_per_filing,
                min_total_series=min_total_series,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_debt_auctions(
        self,
        *,
        security_type: str | None = None,
        cusip: str | None = None,
        lookback_days: int | None = None,
        min_bid_to_cover: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-debt-auctions`` for US Treasury debt auctions, yields, CUSIPs & bid-to-cover ratios."""
        return await self.run_actor(
            "treasury-debt-auctions",
            _clean_camel_kwargs(
                extra_input,
                security_type=security_type,
                cusip=cusip,
                lookback_days=lookback_days,
                min_bid_to_cover=min_bid_to_cover,
                max_records=max_records,
            ),
        )

    async def search_epa_tri_facilities(
        self,
        *,
        state_abbr: str | None = None,
        search_query: str | None = None,
        exclude_closed: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``epa-tri-facilities`` for US EPA Toxics Release Inventory (TRI) facilities & contacts."""
        return await self.run_actor(
            "epa-tri-facilities",
            _clean_camel_kwargs(
                extra_input,
                state_abbr=state_abbr,
                search_query=search_query,
                exclude_closed=exclude_closed,
                max_records=max_records,
            ),
        )

    async def search_fdic_bank_failures(
        self,
        *,
        min_fail_year: int | None = None,
        state: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-failures`` for US FDIC BankFind failed bank records, acquirers & resolution costs."""
        return await self.run_actor(
            "fdic-bank-failures",
            _clean_camel_kwargs(
                extra_input,
                min_fail_year=min_fail_year,
                state=state,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    async def scrape_sec_nt_late_filings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_narrative: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-nt-late-filings`` for SEC Form NT 10-K & NT 10-Q late filing notifications & narratives."""
        return await self.run_actor(
            "sec-nt-late-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_narrative=include_narrative,
                max_records=max_records,
            ),
        )

    async def search_hex_elixir_packages(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_total_downloads: int | None = None,
        exclude_retired: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``hex-elixir-packages`` for Hex.pm Elixir & Erlang package metadata, downloads & licenses."""
        return await self.run_actor(
            "hex-elixir-packages",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_total_downloads=min_total_downloads,
                exclude_retired=exclude_retired,
                max_records=max_records,
            ),
        )

    async def fetch_polymarket_prediction_markets(
        self,
        *,
        market_status: str | None = None,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_volume_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``polymarket-prediction-markets`` for Polymarket Gamma prediction market odds, volume & liquidity."""
        return await self.run_actor(
            "polymarket-prediction-markets",
            _clean_camel_kwargs(
                extra_input,
                market_status=market_status,
                sort_by=sort_by,
                search_query=search_query,
                min_volume_usd=min_volume_usd,
                max_records=max_records,
            ),
        )

    async def fetch_kalshi_prediction_markets(
        self,
        *,
        status: str | None = None,
        search_query: str | None = None,
        event_ticker: str | None = None,
        exclude_parlays: bool | None = None,
        min_volume_contracts: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``kalshi-prediction-markets`` for Kalshi CFTC prediction market contracts, probabilities & volumes."""
        return await self.run_actor(
            "kalshi-prediction-markets",
            _clean_camel_kwargs(
                extra_input,
                status=status,
                search_query=search_query,
                event_ticker=event_ticker,
                exclude_parlays=exclude_parlays,
                min_volume_contracts=min_volume_contracts,
                max_records=max_records,
            ),
        )

    async def scrape_sec_25_nse_delistings(
        self,
        *,
        form_filter: str | None = None,
        exchange_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-25-nse-delistings`` for SEC EDGAR Form 25 & 25-NSE exchange stock delisting XML filings."""
        return await self.run_actor(
            "sec-25-nse-delistings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                exchange_filter=exchange_filter,
                search_query=search_query,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def search_openfda_drug_enforcement(
        self,
        *,
        classification: str | None = None,
        status: str | None = None,
        search_query: str | None = None,
        state: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-drug-enforcement`` for FDA drug enforcement & pharma recall records."""
        return await self.run_actor(
            "openfda-drug-enforcement",
            _clean_camel_kwargs(
                extra_input,
                classification=classification,
                status=status,
                search_query=search_query,
                state=state,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_tga_liquidity(
        self,
        *,
        account_filter: str | None = None,
        lookback_days: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-tga-liquidity`` for US Treasury TGA daily operating cash balances, deposits & withdrawals."""
        return await self.run_actor(
            "treasury-tga-liquidity",
            _clean_camel_kwargs(
                extra_input,
                account_filter=account_filter,
                lookback_days=lookback_days,
                max_records=max_records,
            ),
        )

    async def scrape_sec_s3_shelf_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sic_code: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s3-shelf-registrations`` for SEC EDGAR Form S-3/S-3ASR shelf registrations & ATM dilution."""
        return await self.run_actor(
            "sec-s3-shelf-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sic_code=sic_code,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_device_recalls(
        self,
        *,
        recall_status: str | None = None,
        search_query: str | None = None,
        product_code: str | None = None,
        state: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-device-recalls`` for US FDA medical device recalls, product codes & enforcement details."""
        return await self.run_actor(
            "openfda-device-recalls",
            _clean_camel_kwargs(
                extra_input,
                recall_status=recall_status,
                search_query=search_query,
                product_code=product_code,
                state=state,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_openfda_food_adverse_events(
        self,
        *,
        outcome_filter: str | None = None,
        search_query: str | None = None,
        industry_name: str | None = None,
        date_range: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-food-adverse-events`` for US FDA CAERS food, dietary supplement & cosmetic adverse events."""
        return await self.run_actor(
            "openfda-food-adverse-events",
            _clean_camel_kwargs(
                extra_input,
                outcome_filter=outcome_filter,
                search_query=search_query,
                industry_name=industry_name,
                date_range=date_range,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_form_15_deregistrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        exclude_abs_trusts: bool | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form-15-deregistrations`` for SEC EDGAR Form 15 deregistrations & going-dark filings."""
        return await self.run_actor(
            "sec-form-15-deregistrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                exclude_abs_trusts=exclude_abs_trusts,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_nhtsa_safety_complaints(
        self,
        *,
        make: str | None = None,
        model: str | None = None,
        model_year: int | None = None,
        component_filter: str | None = None,
        crash_only: bool | None = None,
        fire_only: bool | None = None,
        min_injuries: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nhtsa-safety-complaints`` for US DOT NHTSA automotive safety complaints, crashes, fires & injuries."""
        return await self.run_actor(
            "nhtsa-safety-complaints",
            _clean_camel_kwargs(
                extra_input,
                make=make,
                model=model,
                model_year=model_year,
                component_filter=component_filter,
                crash_only=crash_only,
                fire_only=fire_only,
                min_injuries=min_injuries,
                max_records=max_records,
            ),
        )

    async def search_uniprot_biotech_proteins(
        self,
        *,
        organism_id: int | None = None,
        search_query: str | None = None,
        reviewed_only: bool | None = None,
        min_annotation_score: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``uniprot-biotech-proteins`` for EMBL-EBI UniProtKB proteins, diseases, DrugBank & ChEMBL targets."""
        return await self.run_actor(
            "uniprot-biotech-proteins",
            _clean_camel_kwargs(
                extra_input,
                organism_id=organism_id,
                search_query=search_query,
                reviewed_only=reviewed_only,
                min_annotation_score=min_annotation_score,
                max_records=max_records,
            ),
        )

    async def scrape_sec_rw_withdrawn_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-rw-withdrawn-offerings`` for SEC EDGAR Form RW & AW withdrawn IPOs & offering filings."""
        return await self.run_actor(
            "sec-rw-withdrawn-offerings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_tender_offers_mna(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-tender-offers-mna`` for SEC EDGAR Schedule TO-T, TO-I & 13E-3 M&A tender offers and going-private filings."""
        return await self.run_actor(
            "sec-tender-offers-mna",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_drug_labels(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        boxed_warning_only: bool | None = None,
        route: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-drug-labels`` for US FDA openFDA SPL drug labels, Black Box Warnings & indications."""
        return await self.run_actor(
            "openfda-drug-labels",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                boxed_warning_only=boxed_warning_only,
                route=route,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_rates_of_exchange(
        self,
        *,
        lookback_days: int | None = None,
        country: str | None = None,
        currency: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-rates-of-exchange`` for US Treasury Reporting Rates of Exchange (FX) conversion records."""
        return await self.run_actor(
            "treasury-rates-of-exchange",
            _clean_camel_kwargs(
                extra_input,
                lookback_days=lookback_days,
                country=country,
                currency=currency,
                max_records=max_records,
            ),
        )

    async def fetch_noaa_coops_marine_tides(
        self,
        *,
        include_latest_water_level: bool | None = None,
        state: str | None = None,
        search_query: str | None = None,
        great_lakes_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``noaa-coops-marine-tides`` for US NOAA CO-OPS tide stations and real-time MLLW water level observations."""
        return await self.run_actor(
            "noaa-coops-marine-tides",
            _clean_camel_kwargs(
                extra_input,
                include_latest_water_level=include_latest_water_level,
                state=state,
                search_query=search_query,
                great_lakes_only=great_lakes_only,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ncsr_fund_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-ncsr-fund-reports`` for SEC EDGAR Form N-CSR & N-CSRS mutual fund and ETF shareholder reports."""
        return await self.run_actor(
            "sec-ncsr-fund-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openlibrary_books_catalog(
        self,
        *,
        search_query: str | None = None,
        sort_by: str | None = None,
        language: str | None = None,
        min_editions: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openlibrary-books-catalog`` for Internet Archive Open Library book works, authors, editions & fulltext metadata."""
        return await self.run_actor(
            "openlibrary-books-catalog",
            _clean_camel_kwargs(
                extra_input,
                search_query=search_query,
                sort_by=sort_by,
                language=language,
                min_editions=min_editions,
                max_records=max_records,
            ),
        )

    async def scrape_sec_f1_foreign_ipo(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-f1-foreign-ipo`` for SEC EDGAR Form F-1 foreign IPOs, Form F-3 shelves & ADR/ADS detection."""
        return await self.run_actor(
            "sec-f1-foreign-ipo",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b5_equity_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sic_code: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b5-equity-offerings`` for SEC EDGAR Form 424B5/424B3/424B4 equity offerings & prospectus supplements."""
        return await self.run_actor(
            "sec-424b5-equity-offerings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sic_code=sic_code,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_datacite_research_dois(
        self,
        *,
        resource_type: str | None = None,
        search_query: str | None = None,
        sort_by: str | None = None,
        has_funders_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``datacite-research-dois`` for DataCite REST API v2 research DOIs, citations, ROR funders & grant awards."""
        return await self.run_actor(
            "datacite-research-dois",
            _clean_camel_kwargs(
                extra_input,
                resource_type=resource_type,
                search_query=search_query,
                sort_by=sort_by,
                has_funders_only=has_funders_only,
                max_records=max_records,
            ),
        )

    async def fetch_mempool_bitcoin_network(
        self,
        *,
        dataset_mode: str | None = None,
        pool_window: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``mempool-bitcoin-network`` for Mempool.space Bitcoin Lightning nodes, mining pools & recent blocks."""
        return await self.run_actor(
            "mempool-bitcoin-network",
            _clean_camel_kwargs(
                extra_input,
                dataset_mode=dataset_mode,
                pool_window=pool_window,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b2_structured_notes(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b2-structured-notes`` for SEC EDGAR Form 424B2 structured notes, CUSIPs & bank pricing supplements."""
        return await self.run_actor(
            "sec-424b2-structured-notes",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                issuer_filter=issuer_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_ietf_rfc_standards(
        self,
        *,
        max_records: int | None = None,
        search_query: str | None = None,
        min_pages: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``ietf-rfc-standards`` for IETF Datatracker v1 RFC standards metadata, abstracts & standard levels."""
        return await self.run_actor(
            "ietf-rfc-standards",
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                search_query=search_query,
                min_pages=min_pages,
            ),
        )

    async def scrape_sec_s4_merger_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s4-merger-registrations`` for SEC EDGAR Form S-4 & F-4 M&A merger and exchange offer registrations."""
        return await self.run_actor(
            "sec-s4-merger-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_stablecoins_liquidity(
        self,
        *,
        peg_type: str | None = None,
        peg_mechanism: str | None = None,
        search_query: str | None = None,
        min_circulating_supply: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-stablecoins-liquidity`` for DefiLlama global stablecoin supply, peg deviation & chain liquidity."""
        return await self.run_actor(
            "defillama-stablecoins-liquidity",
            _clean_camel_kwargs(
                extra_input,
                peg_type=peg_type,
                peg_mechanism=peg_mechanism,
                search_query=search_query,
                min_circulating_supply=min_circulating_supply,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_avg_interest_rates(
        self,
        *,
        security_type_filter: str | None = None,
        security_desc_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-avg-interest-rates`` for US Treasury Fiscal Data monthly average interest rates on securities."""
        return await self.run_actor(
            "treasury-avg-interest-rates",
            _clean_camel_kwargs(
                extra_input,
                security_type_filter=security_type_filter,
                security_desc_filter=security_desc_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_10_12b_corporate_spinoffs(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-10-12b-corporate-spinoffs`` for SEC EDGAR Form 10-12B & 10-12G corporate spin-offs and registrations."""
        return await self.run_actor(
            "sec-10-12b-corporate-spinoffs",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_drug_shortages(
        self,
        *,
        status_filter: str | None = None,
        update_type_filter: str | None = None,
        search_query: str | None = None,
        therapeutic_category: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-drug-shortages`` for official US FDA openFDA drug shortage statuses, NDCs & supply chain updates."""
        return await self.run_actor(
            "openfda-drug-shortages",
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                update_type_filter=update_type_filter,
                search_query=search_query,
                therapeutic_category=therapeutic_category,
                max_records=max_records,
            ),
        )

    async def search_github_security_advisories(
        self,
        *,
        advisory_type: str | None = None,
        severity: str | None = None,
        ecosystem: str | None = None,
        search_query: str | None = None,
        min_epss_score: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``github-security-advisories`` for GitHub Global Security Advisories with CVSS, EPSS & package ecosystems."""
        return await self.run_actor(
            "github-security-advisories",
            _clean_camel_kwargs(
                extra_input,
                advisory_type=advisory_type,
                severity=severity,
                ecosystem=ecosystem,
                search_query=search_query,
                min_epss_score=min_epss_score,
                max_records=max_records,
            ),
        )

    async def scrape_sec_npx_proxy_votes(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        manager_filter: str | None = None,
        date_range: str | None = None,
        include_document_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n-px-proxy-votes`` for SEC EDGAR Form N-PX & N-PX/A institutional manager and fund proxy voting records."""
        return await self.run_actor(
            "sec-n-px-proxy-votes",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                manager_filter=manager_filter,
                date_range=date_range,
                include_document_summary=include_document_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_cosmetic_events(
        self,
        *,
        outcome_filter: str | None = None,
        search_query: str | None = None,
        product_role_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-cosmetic-events`` for US FDA openFDA MoCRA & CFSAN cosmetic adverse event reports."""
        return await self.run_actor(
            "openfda-cosmetic-events",
            _clean_camel_kwargs(
                extra_input,
                outcome_filter=outcome_filter,
                search_query=search_query,
                product_role_filter=product_role_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def fetch_worldbank_macro_indicators(
        self,
        *,
        indicator_preset: str | None = None,
        custom_indicator_code: str | None = None,
        country_codes: str | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        drop_null_values: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``worldbank-macro-indicators`` for World Bank WDI REST API v2 macroeconomic & sovereign country time-series."""
        return await self.run_actor(
            "worldbank-macro-indicators",
            _clean_camel_kwargs(
                extra_input,
                indicator_preset=indicator_preset,
                custom_indicator_code=custom_indicator_code,
                country_codes=country_codes,
                start_year=start_year,
                end_year=end_year,
                drop_null_values=drop_null_values,
                max_records=max_records,
            ),
        )

    async def scrape_sec_nmfp_money_market(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        series_filter: str | None = None,
        date_range: str | None = None,
        parse_xml_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n-mfp-money-market`` for SEC EDGAR Form N-MFP3 & N-MFP2 monthly money market fund filings & metrics."""
        return await self.run_actor(
            "sec-n-mfp-money-market",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                series_filter=series_filter,
                date_range=date_range,
                parse_xml_summary=parse_xml_summary,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_protocol_incidents(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        classification_filter: str | None = None,
        chain_filter: str | None = None,
        bridge_only: bool | None = None,
        min_loss_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-protocol-incidents`` for DefiLlama Hacks Registry DeFi protocol exploits, USD losses & post-mortems."""
        return await self.run_actor(
            "defillama-protocol-incidents",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                classification_filter=classification_filter,
                chain_filter=chain_filter,
                bridge_only=bridge_only,
                min_loss_usd=min_loss_usd,
                max_records=max_records,
            ),
        )

    async def search_openfda_tobacco_problems(
        self,
        *,
        nonuser_affected_filter: str | None = None,
        search_query: str | None = None,
        product_keyword: str | None = None,
        min_health_problems: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-tobacco-problems`` for US FDA openFDA Tobacco Problem Reports & e-cigarette adverse events."""
        return await self.run_actor(
            "openfda-tobacco-problems",
            _clean_camel_kwargs(
                extra_input,
                nonuser_affected_filter=nonuser_affected_filter,
                search_query=search_query,
                product_keyword=product_keyword,
                min_health_problems=min_health_problems,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_daily_yield_curve(
        self,
        *,
        year: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-daily-yield-curve`` for US Department of the Treasury Daily Par Yield Curve rates & 10Y-2Y / 10Y-3M spreads."""
        return await self.run_actor(
            "treasury-daily-yield-curve",
            _clean_camel_kwargs(
                extra_input,
                year=year,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_dex_volumes(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_filter: str | None = None,
        min_volume_24h: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-dex-volumes`` for DefiLlama DEXs Overview 24h/7d/30d trading volumes & protocol metrics."""
        return await self.run_actor(
            "defillama-dex-volumes",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                category_filter=category_filter,
                min_volume_24h=min_volume_24h,
                max_records=max_records,
            ),
        )

    async def scrape_sec_absee_securitizations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-abs-ee-securitizations`` for SEC EDGAR Form ABS-EE & ABS-EE/A asset-backed securitization filings."""
        return await self.run_actor(
            "sec-abs-ee-securitizations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n2_closed_end_funds(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n-2-closed-end-funds`` for SEC EDGAR Form N-2, N-2/A & N-2ASR closed-end fund, interval fund and BDC filings."""
        return await self.run_actor(
            "sec-n-2-closed-end-funds",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_noaa_space_weather_alerts(
        self,
        *,
        alert_kind_filter: str | None = None,
        scale_category: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``noaa-space-weather-alerts`` for NOAA SWPC space weather alerts, solar storms & G/S/R severity scales."""
        return await self.run_actor(
            "noaa-space-weather-alerts",
            _clean_camel_kwargs(
                extra_input,
                alert_kind_filter=alert_kind_filter,
                scale_category=scale_category,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    async def search_cran_r_packages_analytics(
        self,
        *,
        period: str | None = None,
        search_query: str | None = None,
        min_downloads: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``cran-r-packages-analytics`` for R-Hub cranlogs & crandb CRAN R package downloads, maintainers & ORCIDs."""
        return await self.run_actor(
            "cran-r-packages-analytics",
            _clean_camel_kwargs(
                extra_input,
                period=period,
                search_query=search_query,
                min_downloads=min_downloads,
                max_records=max_records,
            ),
        )

    async def fetch_fed_h15_interest_rates(
        self,
        *,
        sort_by: str | None = None,
        skip_holiday_rows: bool | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fed-h15-interest-rates`` for Federal Reserve H.15 daily US Treasury Constant Maturity yield curve rates & 10Y-2Y spreads."""
        return await self.run_actor(
            "fed-h15-interest-rates",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                skip_holiday_rows=skip_holiday_rows,
                start_date=start_date,
                end_date=end_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_f6_adr_depositary_receipts(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        bank_or_issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-f6-adr-depositary-receipts`` for SEC EDGAR Form F-6, F-6/A, F-6EF & F-6 POS ADR depositary receipt filings."""
        return await self.run_actor(
            "sec-f6-adr-depositary-receipts",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                bank_or_issuer_filter=bank_or_issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_reactome_biotech_diseases(
        self,
        *,
        dataset_mode: str | None = None,
        search_query: str | None = None,
        require_definition: bool | None = None,
        species_id: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``reactome-biotech-diseases`` for EMBL-EBI / OICR Reactome curated DOID/SYMP diseases & top-level human/species pathways."""
        return await self.run_actor(
            "reactome-biotech-diseases",
            _clean_camel_kwargs(
                extra_input,
                dataset_mode=dataset_mode,
                search_query=search_query,
                require_definition=require_definition,
                species_id=species_id,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_fees_revenue(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        category_filter: str | None = None,
        min_fees_24h: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-fees-revenue`` for DefiLlama DeFi protocol 24h/7d/30d/all-time fees, revenue & multi-chain breakdowns."""
        return await self.run_actor(
            "defillama-fees-revenue",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                category_filter=category_filter,
                min_fees_24h=min_fees_24h,
                max_records=max_records,
            ),
        )

    async def scrape_sec_497k_fund_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-497k-fund-prospectuses`` for SEC EDGAR Form 497K mutual fund & ETF summary prospectuses and expense hints."""
        return await self.run_actor(
            "sec-497k-fund-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_noaa_ndbc_marine_buoys(
        self,
        *,
        sort_by: str | None = None,
        station_filter: str | None = None,
        min_wave_height_meters: float | None = None,
        min_wind_speed_mps: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``noaa-ndbc-marine-buoys`` for NOAA NDBC live global marine buoy wave heights, winds & ocean observations."""
        return await self.run_actor(
            "noaa-ndbc-marine-buoys",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                station_filter=station_filter,
                min_wave_height_meters=min_wave_height_meters,
                min_wind_speed_mps=min_wind_speed_mps,
                max_records=max_records,
            ),
        )

    async def fetch_usgs_water_streamflow(
        self,
        *,
        state_code: str | None = None,
        parameter_type: str | None = None,
        search_query: str | None = None,
        min_value: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``usgs-water-streamflow`` for USGS Water Services live river streamflow (discharge ft3/s) & gage height telemetry."""
        return await self.run_actor(
            "usgs-water-streamflow",
            _clean_camel_kwargs(
                extra_input,
                state_code=state_code,
                parameter_type=parameter_type,
                search_query=search_query,
                min_value=min_value,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_outlays(
        self,
        *,
        data_type_filter: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-outlays`` for US Treasury Fiscal Data MTS Table 5 monthly federal outlays, receipts & net outlays."""
        return await self.run_actor(
            "treasury-mts-outlays",
            _clean_camel_kwargs(
                extra_input,
                data_type_filter=data_type_filter,
                classification_filter=classification_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_options_volumes(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume_30d: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-options-volumes`` for DefiLlama on-chain options 24h/7d/30d/all-time trading volumes & protocol metrics."""
        return await self.run_actor(
            "defillama-options-volumes",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume_30d=min_volume_30d,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_buybacks_operations(
        self,
        *,
        operation_type_filter: str | None = None,
        security_type_filter: str | None = None,
        maturity_filter: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-buybacks-operations`` for US Treasury buyback operations across Liquidity Support & Cash Management programs."""
        return await self.run_actor(
            "treasury-buybacks-operations",
            _clean_camel_kwargs(
                extra_input,
                operation_type_filter=operation_type_filter,
                security_type_filter=security_type_filter,
                maturity_filter=maturity_filter,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n8f_fund_liquidations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n8f-fund-liquidations`` for SEC EDGAR Form N-8F, N-8F/A, N-8F NTC & N-8F ORDR fund liquidation & deregistration filings."""
        return await self.run_actor(
            "sec-n8f-fund-liquidations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_40f_canadian_filings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-40f-canadian-filings`` for SEC EDGAR Form 40-F & 40-F/A Canadian MJDS annual reports and registration filings."""
        return await self.run_actor(
            "sec-40f-canadian-filings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_8a12b_exchange_listings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-8a12b-exchange-listings`` for SEC EDGAR Form 8-A12B & 8-A12B/A national exchange listing & ETF registration filings."""
        return await self.run_actor(
            "sec-8a12b-exchange-listings",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n14_fund_mergers(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n14-fund-mergers`` for SEC EDGAR Form N-14 & N-14/A mutual fund & ETF merger and reorganization filings."""
        return await self.run_actor(
            "sec-n14-fund-mergers",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_historical_debt(
        self,
        *,
        start_year: int | None = None,
        end_year: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-historical-debt`` for US Treasury Fiscal Data annual national debt outstanding (1790-present) & YoY growth."""
        return await self.run_actor(
            "treasury-historical-debt",
            _clean_camel_kwargs(
                extra_input,
                start_year=start_year,
                end_year=end_year,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_s8_employee_equity_plans(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s8-employee-equity-plans`` for SEC EDGAR Form S-8 & S-8 POS employee equity incentive and ESPP registration filings."""
        return await self.run_actor(
            "sec-s8-employee-equity-plans",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_aviationweather_sigmet_hazards(
        self,
        *,
        feed_mode: str | None = None,
        hazard_filter: str | None = None,
        icao_filter: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``aviationweather-sigmet-hazards`` for NOAA/FAA Aviation Weather Center live international SIGMET and US AIRMET/SIGMET flight hazards."""
        return await self.run_actor(
            "aviationweather-sigmet-hazards",
            _clean_camel_kwargs(
                extra_input,
                feed_mode=feed_mode,
                hazard_filter=hazard_filter,
                icao_filter=icao_filter,
                max_records=max_records,
            ),
        )

    async def scrape_sec_11k_benefit_plan_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-11k-benefit-plan-reports`` for SEC EDGAR Form 11-K & 11-K/A annual employee benefit, 401(k) & stock savings plan filings."""
        return await self.run_actor(
            "sec-11k-benefit-plan-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_device_classification(
        self,
        *,
        device_class_filter: str | None = None,
        search_query: str | None = None,
        implant_only: bool | None = None,
        medical_specialty: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-device-classification`` for US FDA medical device product codes, classes (I/II/III), implant flags, specialty panels & 21 CFR regulations."""
        return await self.run_actor(
            "openfda-device-classification",
            _clean_camel_kwargs(
                extra_input,
                device_class_filter=device_class_filter,
                search_query=search_query,
                implant_only=implant_only,
                medical_specialty=medical_specialty,
                max_records=max_records,
            ),
        )

    async def scrape_sec_pre14a_proxy_contests(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-pre14a-proxy-contests`` for SEC EDGAR Form PRE 14A, PREC14A, PREN14A & PREM14A preliminary proxy statements, activist contests & M&A proxies."""
        return await self.run_actor(
            "sec-pre14a-proxy-contests",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_form3_initial_insiders(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        role_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form3-initial-insiders`` for SEC EDGAR Form 3 & 3/A initial beneficial ownership filings for corporate officers, directors & 10% owners."""
        return await self.run_actor(
            "sec-form3-initial-insiders",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                role_filter=role_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mspd_debt_summary(
        self,
        *,
        security_type_filter: str | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mspd-debt-summary`` for US Treasury Monthly Statement of the Public Debt (MSPD Table 1) summary records across Marketable & Nonmarketable securities."""
        return await self.run_actor(
            "treasury-mspd-debt-summary",
            _clean_camel_kwargs(
                extra_input,
                security_type_filter=security_type_filter,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_sc14d9_takeover_defense(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-sc14d9-takeover-defense`` for SEC EDGAR Schedule 14D-9 & 14D-9/A takeover defense and board recommendation filings."""
        return await self.run_actor(
            "sec-sc14d9-takeover-defense",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_debt_to_penny(
        self,
        *,
        sort_by: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        min_total_trillions: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-debt-to-penny`` for official daily US national debt outstanding to the penny from US Treasury Fiscal Data API v2."""
        return await self.run_actor(
            "treasury-debt-to-penny",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                start_date=start_date,
                end_date=end_date,
                min_total_trillions=min_total_trillions,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_chains_tvl(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_tvl_usd: float | None = None,
        evm_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-chains-tvl`` for live Total Value Locked (TVL), chain rankings & EVM chain IDs across 400+ blockchains."""
        return await self.run_actor(
            "defillama-chains-tvl",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_tvl_usd=min_tvl_usd,
                evm_only=evm_only,
                max_records=max_records,
            ),
        )

    async def search_openfda_device_pma(
        self,
        *,
        decision_code_filter: str | None = None,
        search_query: str | None = None,
        expedited_only: bool | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-device-pma`` for US FDA Class III Premarket Approval (PMA) medical device decisions and supplements."""
        return await self.run_actor(
            "openfda-device-pma",
            _clean_camel_kwargs(
                extra_input,
                decision_code_filter=decision_code_filter,
                search_query=search_query,
                expedited_only=expedited_only,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def scrape_sec_sd_conflict_minerals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-sd-conflict-minerals`` for SEC EDGAR Form SD & SD/A conflict minerals (Rule 13p-1) specialized disclosure filings."""
        return await self.run_actor(
            "sec-sd-conflict-minerals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_10ka_restatements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-10ka-restatements`` for SEC EDGAR Form 10-K/A annual report amendments, financial restatements & material weaknesses."""
        return await self.run_actor(
            "sec-10ka-restatements",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def search_openfda_device_udi(
        self,
        *,
        mri_safety_filter: str | None = None,
        search_query: str | None = None,
        commercial_status_filter: str | None = None,
        rx_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-device-udi`` for US FDA Device UDI (GUDID) records across 5M+ medical devices, MRI safety & GMDN terms."""
        return await self.run_actor(
            "openfda-device-udi",
            _clean_camel_kwargs(
                extra_input,
                mri_safety_filter=mri_safety_filter,
                search_query=search_query,
                commercial_status_filter=commercial_status_filter,
                rx_only=rx_only,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_interest_expense(
        self,
        *,
        expense_group_filter: str | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-interest-expense`` for US Treasury monthly & FYTD interest expense on public debt from Fiscal Data API v2."""
        return await self.run_actor(
            "treasury-interest-expense",
            _clean_camel_kwargs(
                extra_input,
                expense_group_filter=expense_group_filter,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b3_merger_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b3-merger-prospectuses`` for SEC EDGAR Form 424B3 merger proxy prospectuses, resale registrations & note supplements."""
        return await self.run_actor(
            "sec-424b3-merger-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_6k_foreign_current_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-6k-foreign-current-reports`` for SEC EDGAR Form 6-K & 6-K/A foreign private issuer current reports."""
        return await self.run_actor(
            "sec-6k-foreign-current-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_20f_foreign_annual_reports(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-20f-foreign-annual-reports`` for SEC EDGAR Form 20-F & 20-F/A foreign private issuer annual reports."""
        return await self.run_actor(
            "sec-20f-foreign-annual-reports",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_posam_effective_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-posam-effective-amendments`` for SEC EDGAR Form POS AM post-effective registration amendments."""
        return await self.run_actor(
            "sec-posam-effective-amendments",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b4_final_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b4-final-prospectuses`` for SEC EDGAR Form 424B4 final IPO and priced offering prospectuses."""
        return await self.run_actor(
            "sec-424b4-final-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_fwp_deal_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-fwp-deal-prospectuses`` for SEC EDGAR Form FWP free writing prospectuses, term sheets & structured notes."""
        return await self.run_actor(
            "sec-fwp-deal-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_stablecoin_chains(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_circulating_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-stablecoin-chains`` for DefiLlama blockchain stablecoin supply & dominance rankings."""
        return await self.run_actor(
            "defillama-stablecoin-chains",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_circulating_usd=min_circulating_usd,
                max_records=max_records,
            ),
        )

    async def scrape_sec_defm14a_merger_proxies(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-defm14a-merger-proxies`` for SEC EDGAR Form DEFM14A definitive M&A merger proxy filings."""
        return await self.run_actor(
            "sec-defm14a-merger-proxies",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_485bpos_etf_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-485bpos-etf-prospectuses`` for SEC EDGAR Form 485BPOS post-effective ETF & mutual fund prospectuses."""
        return await self.run_actor(
            "sec-485bpos-etf-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_receipts(
        self,
        *,
        detail_only: bool | None = None,
        search_query: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-receipts`` for US Treasury Monthly Treasury Statement (MTS Table 4) federal receipts."""
        return await self.run_actor(
            "treasury-mts-receipts",
            _clean_camel_kwargs(
                extra_input,
                detail_only=detail_only,
                search_query=search_query,
                start_date=start_date,
                end_date=end_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_s11_reit_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s11-reit-registrations`` for SEC EDGAR Form S-11 & S-11/A REIT and real estate registrations."""
        return await self.run_actor(
            "sec-s11-reit-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_def14c_info_statements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-def14c-info-statements`` for SEC EDGAR Form DEF 14C definitive information statements."""
        return await self.run_actor(
            "sec-def14c-info-statements",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_f10_canadian_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-f10-canadian-registrations`` for SEC EDGAR Form F-10 & F-10/A Canadian MJDS registrations."""
        return await self.run_actor(
            "sec-f10-canadian-registrations",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_24f2nt_fund_sales(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        min_net_sales_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-24f2nt-fund-sales`` for SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund and ETF annual sales."""
        return await self.run_actor(
            "sec-24f2nt-fund-sales",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                min_net_sales_usd=min_net_sales_usd,
                max_records=max_records,
            ),
        )

    async def scrape_sec_x17a5_broker_dealers(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        broker_filter: str | None = None,
        date_range: str | None = None,
        only_material_weakness: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-x17a5-broker-dealers`` for SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer audit reports."""
        return await self.run_actor(
            "sec-x17a5-broker-dealers",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                broker_filter=broker_filter,
                date_range=date_range,
                only_material_weakness=only_material_weakness,
                max_records=max_records,
            ),
        )

    async def scrape_sec_1k_rega_annuals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-1k-rega-annuals`` for SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports."""
        return await self.run_actor(
            "sec-1k-rega-annuals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def scrape_sec_10d_abs_distributions(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-10d-abs-distributions`` for SEC EDGAR Form 10-D & 10-D/A ABS distribution reports."""
        return await self.run_actor(
            "sec-10d-abs-distributions",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_tips_cpi(
        self,
        *,
        security_term: str | None = None,
        cusip_filter: str | None = None,
        min_interest_rate_pct: float | None = None,
        include_matured: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-tips-cpi`` for US Treasury TIPS & CPI Data Summary records."""
        return await self.run_actor(
            "treasury-tips-cpi",
            _clean_camel_kwargs(
                extra_input,
                security_term=security_term,
                cusip_filter=cusip_filter,
                min_interest_rate_pct=min_interest_rate_pct,
                include_matured=include_matured,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def search_openfda_substance_unii(
        self,
        *,
        substance_class: str | None = None,
        search_query: str | None = None,
        require_formula: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-substance-unii`` for US FDA GSRS UNII chemical substance registry records."""
        return await self.run_actor(
            "openfda-substance-unii",
            _clean_camel_kwargs(
                extra_input,
                substance_class=substance_class,
                search_query=search_query,
                require_formula=require_formula,
                max_records=max_records,
            ),
        )

    async def scrape_sec_1u_rega_events(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-1u-rega-events`` for SEC EDGAR Form 1-U & 1-U/A Regulation A current events."""
        return await self.run_actor(
            "sec-1u-rega-events",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_schedules_fed_debt(
        self,
        *,
        debt_holder_type: str | None = None,
        search_query: str | None = None,
        lookback_months: int | None = None,
        min_principal_mil: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-schedules-fed-debt`` for US Treasury Schedules of Federal Debt accounting records."""
        return await self.run_actor(
            "treasury-schedules-fed-debt",
            _clean_camel_kwargs(
                extra_input,
                debt_holder_type=debt_holder_type,
                search_query=search_query,
                lookback_months=lookback_months,
                min_principal_mil=min_principal_mil,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_stablecoin_prices(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        usd_peg_range_only: bool | None = None,
        min_deviation_bps: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-stablecoin-prices`` for DefiLlama stablecoin USD peg prices & depeg risk metrics."""
        return await self.run_actor(
            "defillama-stablecoin-prices",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                usd_peg_range_only=usd_peg_range_only,
                min_deviation_bps=min_deviation_bps,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ma_municipal_advisors(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        state_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-ma-municipal-advisors`` for SEC EDGAR Form MA, MA/A & MA-A municipal advisor registrations."""
        return await self.run_actor(
            "sec-ma-municipal-advisors",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                state_filter=state_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def scrape_sec_1z_rega_exits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        min_net_proceeds_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-1z-rega-exits`` for SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports."""
        return await self.run_actor(
            "sec-1z-rega-exits",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                min_net_proceeds_usd=min_net_proceeds_usd,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ta2_transfer_agents(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        date_range: str | None = None,
        min_accounts: int | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-ta2-transfer-agents`` for SEC EDGAR Form TA-2 & TA-2/A registered transfer agent filings."""
        return await self.run_actor(
            "sec-ta2-transfer-agents",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                date_range=date_range,
                min_accounts=min_accounts,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_net_cost(
        self,
        *,
        sort_by: str | None = None,
        fiscal_year: str | None = None,
        agency_filter: str | None = None,
        min_net_cost_bil_usd: float | None = None,
        exclude_restated: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-net-cost`` for US Treasury Statement of Net Cost federal agency financials."""
        return await self.run_actor(
            "treasury-net-cost",
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                fiscal_year=fiscal_year,
                agency_filter=agency_filter,
                min_net_cost_bil_usd=min_net_cost_bil_usd,
                exclude_restated=exclude_restated,
                max_records=max_records,
            ),
        )

    async def scrape_sec_497_fund_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-497-fund-prospectuses`` for SEC EDGAR Form 497, 497J & 497E mutual fund and ETF prospectuses."""
        return await self.run_actor(
            "sec-497-fund-prospectuses",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_cb_crossborder_deals(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-cb-crossborder-deals`` for SEC EDGAR Form CB & CB/A cross-border tender offers and deals."""
        return await self.run_actor(
            "sec-cb-crossborder-deals",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_soma_holdings(
        self,
        *,
        security_type: str | None = None,
        cusip_filter: str | None = None,
        min_par_value_bil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-soma-holdings`` for NY Fed SOMA US Treasury holdings by CUSIP (Bills, Notes, TIPS, FRNs)."""
        return await self.run_actor(
            "nyfed-soma-holdings",
            _clean_camel_kwargs(
                extra_input,
                security_type=security_type,
                cusip_filter=cusip_filter,
                min_par_value_bil=min_par_value_bil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_repo_operations(
        self,
        *,
        operation_type: str | None = None,
        min_accepted_bil_usd: float | None = None,
        only_positive_volume: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-repo-operations`` for NY Fed Repo and Reverse Repo (ON RRP) desk operations."""
        return await self.run_actor(
            "nyfed-repo-operations",
            _clean_camel_kwargs(
                extra_input,
                operation_type=operation_type,
                min_accepted_bil_usd=min_accepted_bil_usd,
                only_positive_volume=only_positive_volume,
                max_records=max_records,
            ),
        )

    async def scrape_sec_485apos_etf_launches(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-485apos-etf-launches`` for SEC EDGAR Form 485APOS pre-effective ETF launches and fund amendments."""
        return await self.run_actor(
            "sec-485apos-etf-launches",
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_primary_dealers(
        self,
        *,
        category: str | None = None,
        search_query: str | None = None,
        min_abs_value_mil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-primary-dealers`` for NY Fed Primary Dealer positioning, repo financing, fails & volume statistics."""
        return await self.run_actor(
            "nyfed-primary-dealers",
            _clean_camel_kwargs(
                extra_input,
                category=category,
                search_query=search_query,
                min_abs_value_mil=min_abs_value_mil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_stablecoin_flows(
        self,
        *,
        chain: str | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-stablecoin-flows`` for DefiLlama daily stablecoin supply & 1D/7D/30D net capital flows."""
        return await self.run_actor(
            "defillama-stablecoin-flows",
            _clean_camel_kwargs(
                extra_input,
                chain=chain,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_f3_foreign_shelves(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-f3-foreign-shelves`` for SEC EDGAR Form F-3, F-3ASR (WKSI) & F-3/A foreign shelf registrations."""
        return await self.run_actor(
            "sec-f3-foreign-shelves",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_tvl_history(
        self,
        *,
        chain: str | None = None,
        lookback_days: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-tvl-history`` for DefiLlama daily historical chain TVL, returns & ATH drawdown."""
        return await self.run_actor(
            "defillama-tvl-history",
            _clean_camel_kwargs(
                extra_input,
                chain=chain,
                lookback_days=lookback_days,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_s6_uit_trusts(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s6-uit-trusts`` for SEC EDGAR Form S-6 & S-6/A Unit Investment Trust (UIT) registrations."""
        return await self.run_actor(
            "sec-s6-uit-trusts",
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n54a_bdc_elections(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n54a-bdc-elections`` (SEC Form N-54A & N-54C BDC Elections API)."""
        return await self.run_actor(
            'sec-n54a-bdc-elections',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_hyperliquid_perps_funding(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_open_interest_usd: float | None = None,
        min_leverage: int | None = None,
        exclude_delisted: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``hyperliquid-perps-funding`` (Hyperliquid Perpetuals Funding Rates, OI & Volume API)."""
        return await self.run_actor(
            'hyperliquid-perps-funding',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_open_interest_usd=min_open_interest_usd,
                min_leverage=min_leverage,
                exclude_delisted=exclude_delisted,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_dex_aggregators(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-dex-aggregators`` (DefiLlama DEX Aggregators Volume & Routing Metrics API)."""
        return await self.run_actor(
            'defillama-dex-aggregators',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume24h_usd=min_volume24h_usd,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_gold_reserves(
        self,
        *,
        facility_filter: str | None = None,
        location_filter: str | None = None,
        min_troy_ounces: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-gold-reserves`` (US Treasury Gold Reserves API (Fort Knox, Mint & Fed))."""
        return await self.run_actor(
            'treasury-gold-reserves',
            _clean_camel_kwargs(
                extra_input,
                facility_filter=facility_filter,
                location_filter=location_filter,
                min_troy_ounces=min_troy_ounces,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_balance_sheets(
        self,
        *,
        account_type: str | None = None,
        fiscal_year: str | None = None,
        search_query: str | None = None,
        exclude_restated: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-balance-sheets`` (US Treasury Balance Sheets & Fiscal Position API)."""
        return await self.run_actor(
            'treasury-balance-sheets',
            _clean_camel_kwargs(
                extra_input,
                account_type=account_type,
                fiscal_year=fiscal_year,
                search_query=search_query,
                exclude_restated=exclude_restated,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_bridge_aggregators(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        chain_filter: str | None = None,
        min_volume24h_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-bridge-aggregators`` (DefiLlama Bridge Aggregators Volume & Chain API)."""
        return await self.run_actor(
            'defillama-bridge-aggregators',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                chain_filter=chain_filter,
                min_volume24h_usd=min_volume24h_usd,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n1a_fund_registrations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n1a-fund-registrations`` (SEC Form N-1A Mutual Fund & ETF Registrations API)."""
        return await self.run_actor(
            'sec-n1a-fund-registrations',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                trust_filter=trust_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_atsn_dark_pools(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        venue_filter: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-atsn-dark-pools`` (SEC Form ATS-N Dark Pool & ATS Filings API)."""
        return await self.run_actor(
            'sec-atsn-dark-pools',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                venue_filter=venue_filter,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def fetch_okx_perps_open_interest(
        self,
        *,
        quote_filter: str | None = None,
        search_query: str | None = None,
        min_open_interest_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``okx-perps-open-interest`` (OKX Perpetual Swaps Open Interest & Market Telemetry API)."""
        return await self.run_actor(
            'okx-perps-open-interest',
            _clean_camel_kwargs(
                extra_input,
                quote_filter=quote_filter,
                search_query=search_query,
                min_open_interest_usd=min_open_interest_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n8a_investment_companies(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n8a-investment-companies`` (SEC Form N-8A Investment Companies API)."""
        return await self.run_actor(
            'sec-n8a-investment-companies',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_dydx_perps_markets(
        self,
        *,
        status_filter: str | None = None,
        search_query: str | None = None,
        min_volume24h_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``dydx-perps-markets`` (dYdX v4 Perpetual Markets, Funding & Open Interest API)."""
        return await self.run_actor(
            'dydx-perps-markets',
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                search_query=search_query,
                min_volume24h_usd=min_volume24h_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_hyperliquid_spot_markets(
        self,
        *,
        sort_by: str | None = None,
        search_query: str | None = None,
        min_volume24h_usd: float | None = None,
        canonical_only: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``hyperliquid-spot-markets`` (Hyperliquid Spot Markets & Token Liquidity API)."""
        return await self.run_actor(
            'hyperliquid-spot-markets',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                search_query=search_query,
                min_volume24h_usd=min_volume24h_usd,
                canonical_only=canonical_only,
                max_records=max_records,
            ),
        )

    async def fetch_openfda_historical_notices(
        self,
        *,
        max_records: int | None = None,
        search_query: str | None = None,
        year: str | None = None,
        doc_type: str | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``openfda-historical-notices`` (OpenFDA Historical FDA Notices & Press Releases API)."""
        return await self.run_actor(
            'openfda-historical-notices',
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                search_query=search_query,
                year=year,
                doc_type=doc_type,
            ),
        )

    async def scrape_gitlab_oss_projects(
        self,
        *,
        order_by: str | None = None,
        search_query: str | None = None,
        topic_filter: str | None = None,
        min_stars: int | None = None,
        exclude_archived: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``gitlab-oss-projects`` (GitLab Open-Source Projects & Repository Intelligence API)."""
        return await self.run_actor(
            'gitlab-oss-projects',
            _clean_camel_kwargs(
                extra_input,
                order_by=order_by,
                search_query=search_query,
                topic_filter=topic_filter,
                min_stars=min_stars,
                exclude_archived=exclude_archived,
                max_records=max_records,
            ),
        )

    async def fetch_okx_spot_markets(
        self,
        *,
        quote_filter: str | None = None,
        search_query: str | None = None,
        min_vol_quote24h: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``okx-spot-markets`` (OKX Spot Markets, Orderbook Spread & Volume API)."""
        return await self.run_actor(
            'okx-spot-markets',
            _clean_camel_kwargs(
                extra_input,
                quote_filter=quote_filter,
                search_query=search_query,
                min_vol_quote24h=min_vol_quote24h,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_sb_value(
        self,
        *,
        series_filter: str | None = None,
        issue_year: str | None = None,
        redemption_period: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-sb-value`` (US Treasury Savings Bonds Value API)."""
        return await self.run_actor(
            'treasury-sb-value',
            _clean_camel_kwargs(
                extra_input,
                series_filter=series_filter,
                issue_year=issue_year,
                redemption_period=redemption_period,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n4_variable_annuities(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n4-variable-annuities`` (SEC Form N-4 Variable Annuities & RILA Filings API)."""
        return await self.run_actor(
            'sec-n4-variable-annuities',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_fdic_branch_deposits(
        self,
        *,
        year: str | None = None,
        state_filter: str | None = None,
        bank_filter: str | None = None,
        min_branch_deposits_mil_usd: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-branch-deposits`` (FDIC Bank Branch Deposits & Market Share API)."""
        return await self.run_actor(
            'fdic-branch-deposits',
            _clean_camel_kwargs(
                extra_input,
                year=year,
                state_filter=state_filter,
                bank_filter=bank_filter,
                min_branch_deposits_mil_usd=min_branch_deposits_mil_usd,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_fdic_bank_branches(
        self,
        *,
        max_records: int | None = None,
        state_filter: str | None = None,
        bank_filter: str | None = None,
        city_filter: str | None = None,
        main_office_only: bool | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-branches`` (FDIC Bank Branches & Locations Directory API)."""
        return await self.run_actor(
            'fdic-bank-branches',
            _clean_camel_kwargs(
                extra_input,
                max_records=max_records,
                state_filter=state_filter,
                bank_filter=bank_filter,
                city_filter=city_filter,
                main_office_only=main_office_only,
            ),
        )

    async def fetch_fdic_bank_mergers(
        self,
        *,
        min_year: int | None = None,
        state_filter: str | None = None,
        institution_filter: str | None = None,
        change_keyword: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-mergers`` (FDIC Bank Mergers, Charters & Branches API)."""
        return await self.run_actor(
            'fdic-bank-mergers',
            _clean_camel_kwargs(
                extra_input,
                min_year=min_year,
                state_filter=state_filter,
                institution_filter=institution_filter,
                change_keyword=change_keyword,
                max_records=max_records,
            ),
        )

    async def fetch_worldbank_development_projects(
        self,
        *,
        status_filter: str | None = None,
        search_query: str | None = None,
        country_code: str | None = None,
        min_commitment_usd: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``worldbank-development-projects`` (World Bank Global Development Projects & Financing API)."""
        return await self.run_actor(
            'worldbank-development-projects',
            _clean_camel_kwargs(
                extra_input,
                status_filter=status_filter,
                search_query=search_query,
                country_code=country_code,
                min_commitment_usd=min_commitment_usd,
                max_records=max_records,
            ),
        )

    async def scrape_sec_10qa_restatements(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-10qa-restatements`` (SEC Form 10-Q/A Restatements & Amendments API)."""
        return await self.run_actor(
            'sec-10qa-restatements',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n6_variable_life(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n6-variable-life`` (SEC Form N-6 Variable Life Insurance Filings API)."""
        return await self.run_actor(
            'sec-n6-variable-life',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_securities_lending(
        self,
        *,
        num_operations: int | None = None,
        cusip_filter: str | None = None,
        accepted_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-securities-lending`` (NY Fed Securities Lending Operations & CUSIP API)."""
        return await self.run_actor(
            'nyfed-securities-lending',
            _clean_camel_kwargs(
                extra_input,
                num_operations=num_operations,
                cusip_filter=cusip_filter,
                accepted_only=accepted_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_15f12b_foreign_exits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-15f12b-foreign-exits`` (SEC Form 15F Foreign Issuer Delistings & Exits API)."""
        return await self.run_actor(
            'sec-15f12b-foreign-exits',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mspd_cusips(
        self,
        *,
        security_class: str | None = None,
        cusip_filter: str | None = None,
        min_outstanding_mil: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mspd-cusips`` (US Treasury MSPD CUSIPs & Outstanding Securities API)."""
        return await self.run_actor(
            'treasury-mspd-cusips',
            _clean_camel_kwargs(
                extra_input,
                security_class=security_class,
                cusip_filter=cusip_filter,
                min_outstanding_mil=min_outstanding_mil,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_fdic_bank_demographics(
        self,
        *,
        report_date: str | None = None,
        territory_filter: str | None = None,
        cbsa_search: str | None = None,
        min_offices: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-demographics`` (FDIC Bank Demographics & Office Network API)."""
        return await self.run_actor(
            'fdic-bank-demographics',
            _clean_camel_kwargs(
                extra_input,
                report_date=report_date,
                territory_filter=territory_filter,
                cbsa_search=cbsa_search,
                min_offices=min_offices,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_posasr_shelf_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-posasr-shelf-amendments`` (SEC Form POSASR Shelf Amendments API)."""
        return await self.run_actor(
            'sec-posasr-shelf-amendments',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_defillama_lsd_staking(
        self,
        *,
        mechanism_type: str | None = None,
        search_query: str | None = None,
        max_abs_peg_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``defillama-lsd-staking`` (DefiLlama LSD Staking Rates & ETH Peg API)."""
        return await self.run_actor(
            'defillama-lsd-staking',
            _clean_camel_kwargs(
                extra_input,
                mechanism_type=mechanism_type,
                search_query=search_query,
                max_abs_peg_pct=max_abs_peg_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_abs15g_securitizations(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-abs15g-securitizations`` (SEC Form ABS-15G Securitizations & ABS API)."""
        return await self.run_actor(
            'sec-abs15g-securitizations',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                issuer_filter=issuer_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mspd_debt_limit(
        self,
        *,
        sort_by: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mspd-debt-limit`` (US Treasury MSPD Statutory Debt Limit API)."""
        return await self.run_actor(
            'treasury-mspd-debt-limit',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                category_filter=category_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b1_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b1-prospectuses`` (SEC Form 424B1 Prospectuses & Offerings API)."""
        return await self.run_actor(
            'sec-424b1-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_f8_f80_canadian_ma(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-f8-f80-canadian-ma`` (SEC Form F-8/F-9/F-80 Canadian M&A API)."""
        return await self.run_actor(
            'sec-f8-f80-canadian-ma',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_13fnt_institutional_notices(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        manager_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-13fnt-institutional-notices`` (SEC Form 13F-NT Institutional Notices API)."""
        return await self.run_actor(
            'sec-13fnt-institutional-notices',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                manager_filter=manager_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_sf1_sf3_securitizations(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-sf1-sf3-securitizations`` (SEC Form SF-1 & SF-3 Securitizations API)."""
        return await self.run_actor(
            'sec-sf1-sf3-securitizations',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b8_abs_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b8-abs-prospectuses`` (SEC Form 424B8 & 424H ABS Prospectuses API)."""
        return await self.run_actor(
            'sec-424b8-abs-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_485bxt_etf_delays(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-485bxt-etf-delays`` (SEC Form 485BXT ETF Delay Filings API)."""
        return await self.run_actor(
            'sec-485bxt-etf-delays',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_summary(
        self,
        *,
        exclude_header_rows: bool | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-summary`` (US Treasury MTS Table 9 Summary Receipts & Outlays API)."""
        return await self.run_actor(
            'treasury-mts-summary',
            _clean_camel_kwargs(
                extra_input,
                exclude_header_rows=exclude_header_rows,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_epa_ghg_emissions_facilities(
        self,
        *,
        year: int | None = None,
        state: str | None = None,
        search_query: str | None = None,
        naics_prefix: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``epa-ghg-emissions-facilities`` (US EPA GHG Emissions Facilities (GHGRP) API)."""
        return await self.run_actor(
            'epa-ghg-emissions-facilities',
            _clean_camel_kwargs(
                extra_input,
                year=year,
                state=state,
                search_query=search_query,
                naics_prefix=naics_prefix,
                max_records=max_records,
            ),
        )

    async def fetch_usgs_monitoring_locations(
        self,
        *,
        site_type_code: str | None = None,
        state_name: str | None = None,
        search_query: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``usgs-monitoring-locations`` (USGS Water Monitoring Locations & Gauge Directory API)."""
        return await self.run_actor(
            'usgs-monitoring-locations',
            _clean_camel_kwargs(
                extra_input,
                site_type_code=site_type_code,
                state_name=state_name,
                search_query=search_query,
                max_records=max_records,
            ),
        )

    async def scrape_sec_497vpi_annuity_prospectuses(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        insurer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-497vpi-annuity-prospectuses`` (SEC Form 497VPI/VPU Annuity & Life Prospectuses API)."""
        return await self.run_actor(
            'sec-497vpi-annuity-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                insurer_filter=insurer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_cash_flows(
        self,
        *,
        transaction_type: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-cash-flows`` (US Treasury DTS Daily Cash Flows API)."""
        return await self.run_actor(
            'treasury-dts-cash-flows',
            _clean_camel_kwargs(
                extra_input,
                transaction_type=transaction_type,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mspd_strips(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        cusip_filter: str | None = None,
        min_stripped_amt: float | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mspd-strips`` (US Treasury MSPD STRIPS Holdings API)."""
        return await self.run_actor(
            'treasury-mspd-strips',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                cusip_filter=cusip_filter,
                min_stripped_amt=min_stripped_amt,
                max_records=max_records,
            ),
        )

    async def fetch_fdic_bank_industry_summary(
        self,
        *,
        year_filter: int | None = None,
        charter_type: str | None = None,
        state_code: str | None = None,
        state_name_query: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``fdic-bank-industry-summary`` (FDIC Bank Industry Historical Summary API)."""
        return await self.run_actor(
            'fdic-bank-industry-summary',
            _clean_camel_kwargs(
                extra_input,
                year_filter=year_filter,
                charter_type=charter_type,
                state_code=state_code,
                state_name_query=state_name_query,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n23c_interval_funds(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n23c-interval-funds`` (SEC Form N-23C Interval Funds & Repurchase API)."""
        return await self.run_actor(
            'sec-n23c-interval-funds',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_40app_exemptive_relief(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        applicant_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-40app-exemptive-relief`` (SEC Form 40-APP Exemptive Relief API)."""
        return await self.run_actor(
            'sec-40app-exemptive-relief',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                applicant_filter=applicant_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_public_debt_ops(
        self,
        *,
        transaction_type: str | None = None,
        security_market: str | None = None,
        security_type_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-public-debt-ops`` (US Treasury DTS Public Debt Operations API)."""
        return await self.run_actor(
            'treasury-dts-public-debt-ops',
            _clean_camel_kwargs(
                extra_input,
                transaction_type=transaction_type,
                security_market=security_market,
                security_type_filter=security_type_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_bis_central_bank_fx(
        self,
        *,
        frequency: str | None = None,
        currency_filter: str | None = None,
        country_code: str | None = None,
        last_n_observations: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``bis-central-bank-fx`` (BIS Central Bank Foreign Exchange Rates API)."""
        return await self.run_actor(
            'bis-central-bank-fx',
            _clean_camel_kwargs(
                extra_input,
                frequency=frequency,
                currency_filter=currency_filter,
                country_code=country_code,
                last_n_observations=last_n_observations,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_pos462b_upsize_offerings(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-pos462b-upsize-offerings`` (SEC Rule 462(b) Upsize Offerings API)."""
        return await self.run_actor(
            'sec-pos462b-upsize-offerings',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_40_17f2_custody_audits(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-40-17f2-custody-audits`` (SEC 40-17F2 Custody Audits & 40-17G Bonds API)."""
        return await self.run_actor(
            'sec-40-17f2-custody-audits',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                fund_filter=fund_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_nyfed_treasury_operations(
        self,
        *,
        num_auctions: int | None = None,
        cusip_filter: str | None = None,
        accepted_only: bool | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``nyfed-treasury-operations`` (NY Fed Treasury Securities Operations & Auctions API)."""
        return await self.run_actor(
            'nyfed-treasury-operations',
            _clean_camel_kwargs(
                extra_input,
                num_auctions=num_auctions,
                cusip_filter=cusip_filter,
                accepted_only=accepted_only,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_ecb_euro_yield_curve(
        self,
        *,
        maturity: str | None = None,
        last_n_observations: int | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``ecb-euro-yield-curve`` (ECB Euro Area Yield Curve Spot Rates API)."""
        return await self.run_actor(
            'ecb-euro-yield-curve',
            _clean_camel_kwargs(
                extra_input,
                maturity=maturity,
                last_n_observations=last_n_observations,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_ecb_estr_benchmark(
        self,
        *,
        last_n_observations: int | None = None,
        min_rate_pct: float | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``ecb-estr-benchmark`` (ECB ESTR Daily Benchmark, Volume & Percentile API)."""
        return await self.run_actor(
            'ecb-estr-benchmark',
            _clean_camel_kwargs(
                extra_input,
                last_n_observations=last_n_observations,
                min_rate_pct=min_rate_pct,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_tax_refunds(
        self,
        *,
        sort_by: str | None = None,
        refund_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-tax-refunds`` (US Treasury DTS Income Tax Refunds Issued API)."""
        return await self.run_actor(
            'treasury-dts-tax-refunds',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                refund_type_filter=refund_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_mai_muni_reps(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        firm_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-mai-muni-reps`` (SEC Form MA-I Municipal Advisor Reps API)."""
        return await self.run_actor(
            'sec-mai-muni-reps',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                firm_filter=firm_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_n8b2_uit_registrations(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        sponsor_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-n8b2-uit-registrations`` (SEC Form N-8B-2 UIT Registrations API)."""
        return await self.run_actor(
            'sec-n8b2-uit-registrations',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                sponsor_filter=sponsor_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_t3_trust_indentures(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-t3-trust-indentures`` (SEC Form T-3 Trust Indentures & Restructuring API)."""
        return await self.run_actor(
            'sec-t3-trust-indentures',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_253g_rega_supplements(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        issuer_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-253g-rega-supplements`` (SEC Form 253G Reg A Supplements API)."""
        return await self.run_actor(
            'sec-253g-rega-supplements',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                issuer_filter=issuer_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_financing(
        self,
        *,
        exclude_header_rows: bool | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        sort_by: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-financing`` (US Treasury MTS Table 6 Means of Financing API)."""
        return await self.run_actor(
            'treasury-mts-financing',
            _clean_camel_kwargs(
                extra_input,
                exclude_header_rows=exclude_header_rows,
                category_filter=category_filter,
                start_date=start_date,
                sort_by=sort_by,
                max_records=max_records,
            ),
        )

    async def scrape_sec_s3d_drip_plans(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-s3d-drip-plans`` (SEC Form S-3D & S-3DPOS DRIP Plans API)."""
        return await self.run_actor(
            'sec-s3d-drip-plans',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                company_filter=company_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_tax_deposits(
        self,
        *,
        sort_by: str | None = None,
        deposit_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-tax-deposits`` (US Treasury DTS Federal Tax Deposits API)."""
        return await self.run_actor(
            'treasury-dts-tax-deposits',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                deposit_type_filter=deposit_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mspd_debt_held_public(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mspd-debt-held-public`` (US Treasury MSPD Debt Held by Public API)."""
        return await self.run_actor(
            'treasury-mspd-debt-held-public',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_form5_annual_insiders(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        ticker_or_company: str | None = None,
        date_range: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-form5-annual-insiders`` (SEC Form 5 Annual Insider Filings API)."""
        return await self.run_actor(
            'sec-form5-annual-insiders',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                ticker_or_company=ticker_or_company,
                date_range=date_range,
                max_records=max_records,
            ),
        )

    async def scrape_sec_424b7_resale_prospectuses(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-424b7-resale-prospectuses`` (SEC Form 424B7 Resale Prospectuses API)."""
        return await self.run_actor(
            'sec-424b7-resale-prospectuses',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_debt_limit(
        self,
        *,
        sort_by: str | None = None,
        category_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-debt-limit`` (US Treasury DTS Debt Subject to Limit API)."""
        return await self.run_actor(
            'treasury-dts-debt-limit',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                category_filter=category_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_cash_investments(
        self,
        *,
        sort_by: str | None = None,
        transaction_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-cash-investments`` (US Treasury DTS Cash Investments API)."""
        return await self.run_actor(
            'treasury-dts-cash-investments',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                transaction_filter=transaction_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_budget_results(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-budget-results`` (US Treasury MTS Budget Results API)."""
        return await self.run_actor(
            'treasury-mts-budget-results',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_delam_ipo_delays(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-delam-ipo-delays`` (SEC Form DEL AM IPO Delays API)."""
        return await self.run_actor(
            'sec-delam-ipo-delays',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_18k_sovereign_debt(
        self,
        *,
        form_filter: str | None = None,
        search_query: str | None = None,
        sovereign_filter: str | None = None,
        date_range: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-18k-sovereign-debt`` (SEC Form 18-K Sovereign Debt Filings API)."""
        return await self.run_actor(
            'sec-18k-sovereign-debt',
            _clean_camel_kwargs(
                extra_input,
                form_filter=form_filter,
                search_query=search_query,
                sovereign_filter=sovereign_filter,
                date_range=date_range,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_497ad_fund_ads(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-497ad-fund-ads`` (SEC Form 497AD Fund Advertisements API)."""
        return await self.run_actor(
            'sec-497ad-fund-ads',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_receipts_outlays(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-receipts-outlays`` (US Treasury MTS Receipts & Outlays API)."""
        return await self.run_actor(
            'treasury-mts-receipts-outlays',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_425_merger_communications(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-425-merger-communications`` (SEC Form 425 M&A Merger Communications API)."""
        return await self.run_actor(
            'sec-425-merger-communications',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_monthly_flow(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-monthly-flow`` (US Treasury MTS Monthly Flow API)."""
        return await self.run_actor(
            'treasury-mts-monthly-flow',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_savings_bonds_pcs(
        self,
        *,
        sort_by: str | None = None,
        series_filter: str | None = None,
        type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-savings-bonds-pcs`` (US Treasury Savings Bonds PCS API)."""
        return await self.run_actor(
            'treasury-savings-bonds-pcs',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                series_filter=series_filter,
                type_filter=type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_posex_exhibit_amendments(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-posex-exhibit-amendments`` (SEC Form POS EX Exhibit Amendments API)."""
        return await self.run_actor(
            'sec-posex-exhibit-amendments',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_aw_amendment_withdrawals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-aw-amendment-withdrawals`` (SEC Form AW Amendment Withdrawals API)."""
        return await self.run_actor(
            'sec-aw-amendment-withdrawals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_title_xii_advances(
        self,
        *,
        sort_by: str | None = None,
        state_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-title-xii-advances`` (US Treasury Title XII Advances API)."""
        return await self.run_actor(
            'treasury-title-xii-advances',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                state_filter=state_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_497j_fund_certifications(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        trust_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-497j-fund-certifications`` (SEC Form 497J Fund Certifications API)."""
        return await self.run_actor(
            'sec-497j-fund-certifications',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                trust_filter=trust_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_40_24b2_fund_literature(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        fund_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-40-24b2-fund-literature`` (SEC Form 40-24B2 Fund Literature API)."""
        return await self.run_actor(
            'sec-40-24b2-fund-literature',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                fund_filter=fund_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_slgs_muni_securities(
        self,
        *,
        sort_by: str | None = None,
        security_type_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-slgs-muni-securities`` (US Treasury SLGS Municipal Securities API)."""
        return await self.run_actor(
            'treasury-slgs-muni-securities',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_type_filter=security_type_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ncsrs_semiannual_reports(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-ncsrs-semiannual-reports`` (SEC Form N-CSRS Semi-Annual Reports API)."""
        return await self.run_actor(
            'sec-ncsrs-semiannual-reports',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_1sa_rega_semiannuals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-1sa-rega-semiannuals`` (SEC Form 1-SA Reg A Semiannual Reports API)."""
        return await self.run_actor(
            'sec-1sa-rega-semiannuals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_securities_redemptions(
        self,
        *,
        sort_by: str | None = None,
        security_type_filter: str | None = None,
        security_class_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-securities-redemptions`` (US Treasury Securities Redemptions API)."""
        return await self.run_actor(
            'treasury-securities-redemptions',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_type_filter=security_type_filter,
                security_class_filter=security_class_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def scrape_sec_car_regcf_annuals(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-car-regcf-annuals`` (SEC Form C-AR Reg CF Annual Reports API)."""
        return await self.run_actor(
            'sec-car-regcf-annuals',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def scrape_sec_ta1_transfer_agents(
        self,
        *,
        date_range: str | None = None,
        search_query: str | None = None,
        company_filter: str | None = None,
        include_html_summary: bool | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``sec-ta1-transfer-agents`` (SEC Form TA-1 Transfer Agent Registrations API)."""
        return await self.run_actor(
            'sec-ta1-transfer-agents',
            _clean_camel_kwargs(
                extra_input,
                date_range=date_range,
                search_query=search_query,
                company_filter=company_filter,
                include_html_summary=include_html_summary,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_securities_sales_term(
        self,
        *,
        sort_by: str | None = None,
        security_class_filter: str | None = None,
        term_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-securities-sales-term`` (US Treasury Securities Sales by Term API)."""
        return await self.run_actor(
            'treasury-securities-sales-term',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                security_class_filter=security_class_filter,
                term_filter=term_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_dts_tax_transfers(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-dts-tax-transfers`` (US Treasury DTS Tax Transfers API)."""
        return await self.run_actor(
            'treasury-dts-tax-transfers',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_savings_bonds_mud(
        self,
        *,
        sort_by: str | None = None,
        series_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-savings-bonds-mud`` (US Treasury Savings Bonds MUD API)."""
        return await self.run_actor(
            'treasury-savings-bonds-mud',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                series_filter=series_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_agency_borrowing(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-agency-borrowing`` (US Treasury MTS Agency Borrowing API)."""
        return await self.run_actor(
            'treasury-mts-agency-borrowing',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_trust_investments(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-trust-investments`` (US Treasury MTS Trust Investments API)."""
        return await self.run_actor(
            'treasury-mts-trust-investments',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_loan_financing(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-loan-financing`` (US Treasury MTS Loan Financing API)."""
        return await self.run_actor(
            'treasury-mts-loan-financing',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )

    async def fetch_treasury_mts_trust_fund_impact(
        self,
        *,
        sort_by: str | None = None,
        classification_filter: str | None = None,
        start_date: str | None = None,
        max_records: int | None = None,
        **extra_input: Any,
    ) -> list[dict[str, Any]]:
        """Asynchronously run ``treasury-mts-trust-fund-impact`` (US Treasury MTS Trust Fund Impact API)."""
        return await self.run_actor(
            'treasury-mts-trust-fund-impact',
            _clean_camel_kwargs(
                extra_input,
                sort_by=sort_by,
                classification_filter=classification_filter,
                start_date=start_date,
                max_records=max_records,
            ),
        )
