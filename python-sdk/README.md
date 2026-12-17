# apify-b2b-leads

Official Python SDK, CLI & AI Agent Tool Kit (**OpenAI Function Calling**, **Anthropic Claude**, **LangChain**, **CrewAI**, and **FastMCP**) for [`murmuring_booth`](https://apify.com/murmuring_booth)'s **25 commercial Pay-Per-Event B2B Lead Generation & Intelligence Apify Actors**.

- **Zero bloat:** Only `httpx>=0.27.0` and `pydantic>=2.0.0`.
- **Sync & Async clients:** Built-in exponential backoff retries on `429` / `5xx` / transient network errors.
- **25 typed convenience methods:** Full autocomplete for every Actor.
- **CRM & Excel-ready exports:** Flattens nested dicts & lists cleanly to UTF-8 BOM CSV or JSONL.
- **Drop-in AI Agent Tools:** Generate tool schemas for OpenAI, Anthropic, LangChain, CrewAI, or register all 25 Actors on a FastMCP server in one line.
- **CLI included:** `b2b-leads list`, `info`, `cost`, `run`, and `export-csv`.

Browse all 25 Actors on Apify Store: **https://apify.com/murmuring_booth**

---

## Installation

```bash
pip install apify-b2b-leads
```

Set your Apify API token (get one free at [console.apify.com/account/integrations](https://console.apify.com/account/integrations)):

```bash
export APIFY_TOKEN="apify_api_xxxxxxxxxxxxxxxxxxxx"
```

---

## Quickstart

### 1. Synchronous Python SDK

```python
from apify_b2b_leads import B2BLeadsClient, export_csv

with B2BLeadsClient() as client:
    # Find recently funded US startups from official SEC EDGAR Form D filings
    startups = client.find_sec_form_d_startups(
        days_back=30,
        min_amount_raised=1_000_000,
        states=["CA", "NY"],
        max_items=50,
    )

    # Enrich domains with verified emails, phones & 35+ tech stack signals
    enriched = client.enrich_domain_contacts(domains=["stripe.com", "linear.app"])

    # Export flattened results directly to Excel / HubSpot / Clay CSV
    export_csv(startups, "funded_startups.csv")
```

### 2. Asynchronous Python SDK (`asyncio`)

```python
import asyncio
from apify_b2b_leads import AsyncB2BLeadsClient

async def main():
    async with AsyncB2BLeadsClient() as client:
        dmarc_audit, podcasts = await asyncio.gather(
            client.audit_domain_dmarc_security(["example.com", "acme.io"]),
            client.find_podcast_host_emails(["b2b saas"], require_email=True, max_items=25),
        )
        print(f"Audited {len(dmarc_audit)} domains, found {len(podcasts)} podcast hosts")

asyncio.run(main())
```

### 3. Clean CSV & JSONL Export

Nested dictionaries become dot-notation columns (`company.hq.city`), primitive lists join cleanly (`ceo@acme.io; sales@acme.io`), and lists of objects preserve full fidelity as compact JSON.

```python
from apify_b2b_leads import export_csv, export_jsonl

export_csv(items, "leads.csv")     # UTF-8 with BOM for instant Excel compatibility
export_jsonl(items, "leads.jsonl") # One JSON object per line for data pipelines
```

### 4. AI Agent Integration (OpenAI, LangChain, CrewAI & FastMCP)

#### OpenAI Function Calling / Agents SDK

```python
from apify_b2b_leads import B2BLeadsClient, get_openai_tools, dispatch_tool_call

# Pass all 25 (or a subset of) B2B lead-gen tools directly to OpenAI
tools = get_openai_tools([
    "sec-form-d-startup-leads",
    "domain-contact-tech-leads",
    "domain-whois-dns-security",
])

# When the LLM returns a tool_call:
with B2BLeadsClient() as client:
    result = dispatch_tool_call(client, tool_call.function.name, tool_call.function.arguments)
```

#### LangChain / CrewAI

```python
from apify_b2b_leads import B2BLeadsClient, build_langchain_tools, build_crewai_tools

client = B2BLeadsClient()
lc_tools = build_langchain_tools(client)      # StructuredTool if langchain-core is installed
crew_tools = build_crewai_tools(client)       # Ready-to-use AgentTool wrappers
```

#### FastMCP Server (All 25 Actors in One Line)

```python
from apify_b2b_leads import B2BLeadsClient, register_fastmcp_tools

# Works with any FastMCP server instance exposing @mcp.tool(name=..., description=...)
register_fastmcp_tools(mcp, client=B2BLeadsClient())
```

---

## CLI Usage (`b2b-leads`)

```bash
# List all 25 Actors with Pay-Per-Event pricing
b2b-leads list

# Filter by category or keyword
b2b-leads list --search dmarc
b2b-leads list --category "Startups"

# Inspect Actor metadata, Apify Store URL & default input
b2b-leads info sec-form-d-startup-leads

# Estimate Pay-Per-Event USD cost before running
b2b-leads cost sec-form-d-startup-leads --items 1000

# Run an Actor and save directly to CSV or JSONL
b2b-leads run yc-startup-founder-leads --input '{"batches": ["W25"], "isHiring": true}' -o yc_w25.csv

# Flatten an existing JSON or JSONL dataset into an Excel/CRM CSV
b2b-leads export-csv raw_leads.jsonl -o crm_leads.csv
```

---

## All 25 Apify Pay-Per-Event Actors (`murmuring_booth`)

All Actors run on Apify's Pay-Per-Event pricing — no monthly subscription required. Explore the full store at [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth).

| # | Actor | Price / Item | SDK Method | Description |
|---:|---|---:|---|---|
| 1 | [`unified-ats-jobs-scraper`](https://apify.com/murmuring_booth/unified-ats-jobs-scraper) | `$0.0015` | `scrape_unified_ats_jobs` | Greenhouse, Lever & Ashby career boards jobs, salaries & remote flags |
| 2 | [`shopify-leads-catalog`](https://apify.com/murmuring_booth/shopify-leads-catalog) | `$0.0018` | `scrape_shopify_leads_catalog` | Shopify SKU catalog + verified store emails, socials & marketing stack |
| 3 | [`appstore-aso-reviews`](https://apify.com/murmuring_booth/appstore-aso-reviews) | `$0.0010` | `scrape_appstore_aso_reviews` | Apple App Store ASO metadata & multi-country customer reviews + churn flags |
| 4 | [`google-play-reviews-intel`](https://apify.com/murmuring_booth/google-play-reviews-intel) | `$0.0010` | `scrape_google_play_reviews` | Google Play app metrics, developer contacts & paginated reviews |
| 5 | [`substack-creator-leads`](https://apify.com/murmuring_booth/substack-creator-leads) | `$0.0020` | `find_substack_creator_leads` | Substack newsletter discovery, creator socials, emails & recent posts |
| 6 | [`sec-form-d-startup-leads`](https://apify.com/murmuring_booth/sec-form-d-startup-leads) | `$0.0025` | `find_sec_form_d_startups` | Official SEC EDGAR Form D funded US startups, capital raised, phone & execs |
| 7 | [`yc-startup-founder-leads`](https://apify.com/murmuring_booth/yc-startup-founder-leads) | `$0.0020` | `find_yc_startup_founders` | Y Combinator startups by batch with founder LinkedIn/X & hiring signals |
| 8 | [`domain-contact-tech-leads`](https://apify.com/murmuring_booth/domain-contact-tech-leads) | `$0.0015` | `enrich_domain_contacts` | B2B domain email, phone, social links & 35+ SaaS/CMS/payment tech stack |
| 9 | [`chrome-webstore-intel`](https://apify.com/murmuring_booth/chrome-webstore-intel) | `$0.0015` | `scrape_chrome_webstore_intel` | Chrome Web Store extension stats, publisher emails & staleness deal-sourcing flags |
| 10 | [`clinical-trials-sponsor-leads`](https://apify.com/murmuring_booth/clinical-trials-sponsor-leads) | `$0.0025` | `find_clinical_trials_sponsors` | ClinicalTrials.gov v2 recruiting pharma/biotech sponsors & PI contacts |
| 11 | [`podcast-host-email-leads`](https://apify.com/murmuring_booth/podcast-host-email-leads) | `$0.0020` | `find_podcast_host_emails` | Apple Podcasts + RSS XML direct host `<itunes:email>` & active show filter |
| 12 | [`woocommerce-leads-catalog`](https://apify.com/murmuring_booth/woocommerce-leads-catalog) | `$0.0018` | `scrape_woocommerce_leads_catalog` | WooCommerce Store API catalog + emails, socials & WP plugin stack |
| 13 | [`google-news-pr-monitor`](https://apify.com/murmuring_booth/google-news-pr-monitor) | `$0.0010` | `monitor_google_news_pr` | Multi-country Google News RSS PR, brand & competitor monitoring |
| 14 | [`remote-jobs-mega-feed`](https://apify.com/murmuring_booth/remote-jobs-mega-feed) | `$0.0012` | `fetch_remote_jobs_mega_feed` | Unified remote jobs aggregator (Remotive, Arbeitnow, Jobicy, Himalayas) |
| 15 | [`domain-whois-dns-security`](https://apify.com/murmuring_booth/domain-whois-dns-security) | `$0.0015` | `audit_domain_dmarc_security` | ICANN RDAP + Google DoH MX/SPF/DMARC email security risk audit (MSP leads) |
| 16 | [`hn-hiring-launch-leads`](https://apify.com/murmuring_booth/hn-hiring-launch-leads) | `$0.0018` | `find_hn_hiring_launches` | Hacker News Who-Is-Hiring founder emails & Show HN startup launches |
| 17 | [`us-federal-contract-leads`](https://apify.com/murmuring_booth/us-federal-contract-leads) | `$0.0025` | `find_us_federal_contracts` | Official USAspending.gov US Federal Government contract winners & awards |
| 18 | [`youtube-video-intel-api`](https://apify.com/murmuring_booth/youtube-video-intel-api) | `$0.0012` | `analyze_youtube_videos` | YouTube video metadata, caption languages, sponsor links & creator emails |
| 19 | [`openfda-recalls-intel`](https://apify.com/murmuring_booth/openfda-recalls-intel) | `$0.0022` | `monitor_openfda_recalls` | Official OpenFDA drug, medical device & food recalls compliance feed |
| 20 | [`devtools-maintainer-leads`](https://apify.com/murmuring_booth/devtools-maintainer-leads) | `$0.0020` | `find_devtools_maintainers` | npm, PyPI & Docker Hub open-source package maintainer emails & repos |
| 21 | [`arxiv-openalex-researchers`](https://apify.com/murmuring_booth/arxiv-openalex-researchers) | `$0.0020` | `find_arxiv_openalex_researchers` | OpenAlex & ArXiv AI/Biotech papers, authors, ORCID & R&D institutions |
| 22 | [`dexscreener-token-intel`](https://apify.com/murmuring_booth/dexscreener-token-intel) | `$0.0015` | `fetch_dexscreener_tokens` | DexScreener new crypto tokens, liquidity, volume & Website/X/Telegram/Discord links |
| 23 | [`mastodon-fediverse-leads`](https://apify.com/murmuring_booth/mastodon-fediverse-leads) | `$0.0012` | `find_mastodon_fediverse_leads` | Mastodon hashtag monitor & creator verified `rel=me` websites |
| 24 | [`sitemap-jsonld-extractor`](https://apify.com/murmuring_booth/sitemap-jsonld-extractor) | `$0.0014` | `extract_sitemap_jsonld` | Universal `robots.txt`/`sitemap.xml` & Schema.org JSON-LD product/article extractor |
| 25 | [`devto-author-sponsor-leads`](https://apify.com/murmuring_booth/devto-author-sponsor-leads) | `$0.0015` | `find_devto_author_leads` | Dev.to top technical writers with GitHub, Twitter/X & website links |

---

## License

MIT License — built for the Python & AI Agent developer community by [`murmuring_booth`](https://apify.com/murmuring_booth).
