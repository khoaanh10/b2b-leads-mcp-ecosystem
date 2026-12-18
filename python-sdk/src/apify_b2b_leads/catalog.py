"""Catalog of all 308 commercial Pay-Per-Event Apify Actors by ``murmuring_booth``."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

APIFY_USERNAME = "murmuring_booth"
APIFY_API_BASE_URL = "https://api.apify.com/v2"
APIFY_STORE_PROFILE_URL = f"https://apify.com/{APIFY_USERNAME}"


class ActorSpec(BaseModel):
    """Metadata, pricing, default input, and JSON Schema for a single Apify Actor."""

    model_config = ConfigDict(frozen=True)

    slug: str = Field(..., description="Actor slug under murmuring_booth.")
    method_name: str = Field(..., description="Typed convenience method name on SDK clients.")
    title: str = Field(..., description="Human-readable Actor title.")
    category: str = Field(..., description="Primary lead-generation or intelligence category.")
    price_per_item_usd: float = Field(..., gt=0, description="Pay-Per-Event USD price per dataset item.")
    description: str = Field(..., description="Concise summary of the data returned by this Actor.")
    default_input: dict[str, Any] = Field(default_factory=dict, description="Sensible default Actor input.")
    input_schema: dict[str, Any] = Field(
        default_factory=dict,
        description="JSON Schema object describing accepted input parameters for AI Agents.",
    )

    @property
    def actor_id(self) -> str:
        """Return Apify Actor identifier in ``username~slug`` format."""
        return f"{APIFY_USERNAME}~{self.slug}"

    @property
    def store_url(self) -> str:
        """Return public Apify Store URL for this Actor."""
        return f"https://apify.com/{APIFY_USERNAME}/{self.slug}"

    @property
    def run_sync_url(self) -> str:
        """Return Apify synchronous dataset-items endpoint URL."""
        return f"{APIFY_API_BASE_URL}/acts/{self.actor_id}/run-sync-get-dataset-items"

    @property
    def tool_name(self) -> str:
        """Return canonical AI Agent tool name."""
        return self.method_name


class CostEstimate(BaseModel):
    """Estimated Pay-Per-Event cost breakdown for running an Actor."""

    model_config = ConfigDict(frozen=True)

    slug: str
    title: str
    items: int = Field(..., ge=0)
    price_per_item_usd: float = Field(..., gt=0)
    estimated_cost_usd: float = Field(..., ge=0)
    store_url: str


def _schema(
    properties: dict[str, dict[str, Any]],
    required: list[str] | None = None,
) -> dict[str, Any]:
    schema: dict[str, Any] = {
        "type": "object",
        "properties": properties,
        "additionalProperties": True,
    }
    if required:
        schema["required"] = required
    return schema


ACTORS: tuple[ActorSpec, ...] = (
    ActorSpec(
        slug="unified-ats-jobs-scraper",
        method_name="scrape_unified_ats_jobs",
        title="Unified ATS Jobs Scraper",
        category="Jobs & Recruiting",
        price_per_item_usd=0.0015,
        description="Greenhouse, Lever & Ashby career boards jobs, salaries & remote flags.",
        default_input={"companies": ["stripe", "openai"], "remoteOnly": False, "maxItems": 100},
        input_schema=_schema(
            {
                "companies": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Company slugs or career board URLs on Greenhouse, Lever, or Ashby.",
                },
                "keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional role title or skill keywords to filter jobs.",
                },
                "remoteOnly": {"type": "boolean", "description": "Return only remote-eligible jobs."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum job listings to return."},
            },
            required=["companies"],
        ),
    ),
    ActorSpec(
        slug="shopify-leads-catalog",
        method_name="scrape_shopify_leads_catalog",
        title="Shopify Leads & SKU Catalog",
        category="E-Commerce",
        price_per_item_usd=0.0018,
        description="Shopify SKU catalog + verified store emails, socials & marketing stack.",
        default_input={"storeUrls": ["https://allbirds.com"], "maxProductsPerStore": 50},
        input_schema=_schema(
            {
                "storeUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Shopify store domains or URLs to extract leads and SKUs from.",
                },
                "maxProductsPerStore": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Maximum products per Shopify store.",
                },
                "includeMarketingStack": {
                    "type": "boolean",
                    "description": "Detect installed marketing pixels, Klaviyo, and apps.",
                },
            },
            required=["storeUrls"],
        ),
    ),
    ActorSpec(
        slug="appstore-aso-reviews",
        method_name="scrape_appstore_aso_reviews",
        title="Apple App Store ASO & Reviews",
        category="App Intelligence",
        price_per_item_usd=0.0010,
        description="Apple App Store ASO metadata & multi-country customer reviews + churn flags.",
        default_input={"appIds": ["389801252"], "countries": ["us"], "maxReviews": 100},
        input_schema=_schema(
            {
                "appIds": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Apple App Store numeric IDs or App Store URLs.",
                },
                "countries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Two-letter ISO country codes (e.g. us, gb, de).",
                },
                "maxReviews": {"type": "integer", "minimum": 1, "description": "Maximum reviews to fetch."},
            },
            required=["appIds"],
        ),
    ),
    ActorSpec(
        slug="google-play-reviews-intel",
        method_name="scrape_google_play_reviews",
        title="Google Play Reviews Intel",
        category="App Intelligence",
        price_per_item_usd=0.0010,
        description="Google Play app metrics, developer contacts & paginated reviews.",
        default_input={"appIds": ["com.whatsapp"], "country": "us", "maxReviews": 100},
        input_schema=_schema(
            {
                "appIds": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Google Play package IDs (e.g. com.whatsapp).",
                },
                "country": {"type": "string", "description": "Two-letter country code."},
                "maxReviews": {"type": "integer", "minimum": 1, "description": "Maximum reviews to fetch."},
            },
            required=["appIds"],
        ),
    ),
    ActorSpec(
        slug="substack-creator-leads",
        method_name="find_substack_creator_leads",
        title="Substack Creator Leads",
        category="Creator & Media",
        price_per_item_usd=0.0020,
        description="Substack newsletter discovery, creator socials, emails & recent posts.",
        default_input={"queries": ["ai", "saas"], "maxItems": 50},
        input_schema=_schema(
            {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Topic or niche search terms for Substack newsletters.",
                },
                "categories": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional Substack categories (e.g. technology, finance).",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum creators to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="sec-form-d-startup-leads",
        method_name="find_sec_form_d_startups",
        title="SEC Form D Funded Startup Leads",
        category="Startups & VC",
        price_per_item_usd=0.0025,
        description="Official SEC EDGAR Form D funded US startups, capital raised, phone & execs.",
        default_input={"daysBack": 30, "minAmountRaised": 500000, "maxItems": 100},
        input_schema=_schema(
            {
                "daysBack": {"type": "integer", "minimum": 1, "description": "Number of days back to search Form D filings."},
                "minAmountRaised": {"type": "number", "minimum": 0, "description": "Minimum USD capital raised."},
                "states": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional US state codes (e.g. CA, NY, TX).",
                },
                "industryGroups": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional SEC industry groups (e.g. Technology, Biotechnology).",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum startup filings to return."},
            }
        ),
    ),
    ActorSpec(
        slug="yc-startup-founder-leads",
        method_name="find_yc_startup_founders",
        title="Y Combinator Startup & Founder Leads",
        category="Startups & VC",
        price_per_item_usd=0.0020,
        description="Y Combinator startups by batch with founder LinkedIn/X & hiring signals.",
        default_input={"batches": ["W24", "S24", "W25"], "isHiring": True, "maxItems": 100},
        input_schema=_schema(
            {
                "batches": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "YC batch codes (e.g. W24, S24, W25).",
                },
                "industries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional industry filters (e.g. B2B, Fintech, Healthcare).",
                },
                "isHiring": {"type": "boolean", "description": "Filter to YC startups actively hiring."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum startups to return."},
            }
        ),
    ),
    ActorSpec(
        slug="domain-contact-tech-leads",
        method_name="enrich_domain_contacts",
        title="Domain Contact & Tech Stack Enrichment",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.0015,
        description="B2B domain email, phone, social links & 35+ SaaS/CMS/payment tech stack.",
        default_input={"domains": ["stripe.com", "linear.app"], "maxPagesPerDomain": 5},
        input_schema=_schema(
            {
                "domains": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of B2B company domains or URLs to enrich.",
                },
                "maxPagesPerDomain": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Maximum pages to crawl per domain for contact discovery.",
                },
            },
            required=["domains"],
        ),
    ),
    ActorSpec(
        slug="chrome-webstore-intel",
        method_name="scrape_chrome_webstore_intel",
        title="Chrome Web Store Extension Intel",
        category="App Intelligence",
        price_per_item_usd=0.0015,
        description="Chrome Web Store extension stats, publisher emails & staleness deal-sourcing flags.",
        default_input={"queries": ["crm", "email finder"], "maxItems": 50},
        input_schema=_schema(
            {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Search keywords or extension URLs on the Chrome Web Store.",
                },
                "minUsers": {"type": "integer", "minimum": 0, "description": "Minimum active user count."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum extensions to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="clinical-trials-sponsor-leads",
        method_name="find_clinical_trials_sponsors",
        title="ClinicalTrials.gov Sponsor & PI Leads",
        category="Healthcare & Compliance",
        price_per_item_usd=0.0025,
        description="ClinicalTrials.gov v2 recruiting pharma/biotech sponsors & PI contacts.",
        default_input={"conditions": ["oncology"], "status": "RECRUITING", "maxItems": 100},
        input_schema=_schema(
            {
                "conditions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Medical conditions or disease areas (e.g. oncology, diabetes).",
                },
                "status": {"type": "string", "description": "Trial recruitment status (e.g. RECRUITING)."},
                "phases": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Clinical phases (e.g. PHASE2, PHASE3).",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum trials to return."},
            },
            required=["conditions"],
        ),
    ),
    ActorSpec(
        slug="podcast-host-email-leads",
        method_name="find_podcast_host_emails",
        title="Podcast Host Direct Email Leads",
        category="Creator & Media",
        price_per_item_usd=0.0020,
        description="Apple Podcasts + RSS XML direct host <itunes:email> & active show filter.",
        default_input={"queries": ["b2b saas", "founders"], "activeWithinDays": 90, "maxItems": 50},
        input_schema=_schema(
            {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Podcast search keywords or niches.",
                },
                "country": {"type": "string", "description": "Apple Podcasts storefront country code (default us)."},
                "activeWithinDays": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Filter for podcasts that published an episode within N days.",
                },
                "requireEmail": {"type": "boolean", "description": "Only return podcasts with a verified RSS host email."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum podcasts to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="woocommerce-leads-catalog",
        method_name="scrape_woocommerce_leads_catalog",
        title="WooCommerce Leads & Catalog",
        category="E-Commerce",
        price_per_item_usd=0.0018,
        description="WooCommerce Store API catalog + emails, socials & WP plugin stack.",
        default_input={"storeUrls": ["https://example-woo-store.com"], "maxProductsPerStore": 50},
        input_schema=_schema(
            {
                "storeUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "WooCommerce store URLs to inspect.",
                },
                "maxProductsPerStore": {"type": "integer", "minimum": 1, "description": "Maximum products per store."},
            },
            required=["storeUrls"],
        ),
    ),
    ActorSpec(
        slug="google-news-pr-monitor",
        method_name="monitor_google_news_pr",
        title="Google News PR & Brand Monitor",
        category="Creator & Media",
        price_per_item_usd=0.0010,
        description="Multi-country Google News RSS PR, brand & competitor monitoring.",
        default_input={"queries": ["OpenAI", "Anthropic"], "countries": ["US"], "maxItems": 100},
        input_schema=_schema(
            {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Brand names, competitors, or PR topics to monitor.",
                },
                "countries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Two-letter country codes (e.g. US, GB, DE).",
                },
                "language": {"type": "string", "description": "Language code (e.g. en)."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum articles to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="remote-jobs-mega-feed",
        method_name="fetch_remote_jobs_mega_feed",
        title="Remote Jobs Mega Feed",
        category="Jobs & Recruiting",
        price_per_item_usd=0.0012,
        description="Unified remote jobs aggregator (Remotive, Arbeitnow, Jobicy, Himalayas).",
        default_input={"keywords": ["python", "ai engineer"], "maxItems": 100},
        input_schema=_schema(
            {
                "keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Job title or skill keywords.",
                },
                "sources": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Sources to include (remotive, arbeitnow, jobicy, himalayas).",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum jobs to return."},
            }
        ),
    ),
    ActorSpec(
        slug="domain-whois-dns-security",
        method_name="audit_domain_dmarc_security",
        title="Domain WHOIS, DNS & DMARC Security Audit",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.0015,
        description="ICANN RDAP + Google DoH MX/SPF/DMARC email security risk audit (MSP leads).",
        default_input={"domains": ["example.com"], "includeWhois": True},
        input_schema=_schema(
            {
                "domains": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Target domains to audit for MX, SPF, DMARC, and RDAP expiry risk.",
                },
                "includeWhois": {"type": "boolean", "description": "Include ICANN RDAP registrar and expiry metadata."},
            },
            required=["domains"],
        ),
    ),
    ActorSpec(
        slug="hn-hiring-launch-leads",
        method_name="find_hn_hiring_launches",
        title="Hacker News Who-Is-Hiring & Show HN Leads",
        category="Startups & VC",
        price_per_item_usd=0.0018,
        description="Hacker News Who-Is-Hiring founder emails & Show HN startup launches.",
        default_input={"mode": "who_is_hiring", "keywords": ["python", "remote"], "maxItems": 100},
        input_schema=_schema(
            {
                "mode": {
                    "type": "string",
                    "enum": ["who_is_hiring", "show_hn", "both"],
                    "description": "Target Hacker News feed mode.",
                },
                "keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional keyword filters.",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum items to return."},
            }
        ),
    ),
    ActorSpec(
        slug="us-federal-contract-leads",
        method_name="find_us_federal_contracts",
        title="US Federal Government Contract Leads",
        category="Government & Research",
        price_per_item_usd=0.0025,
        description="Official USAspending.gov US Federal Government contract winners & awards.",
        default_input={"keywords": ["cybersecurity", "cloud"], "minAwardAmount": 100000, "maxItems": 100},
        input_schema=_schema(
            {
                "keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Contract description or NAICS keywords.",
                },
                "naicsCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional 6-digit NAICS industry codes.",
                },
                "minAwardAmount": {"type": "number", "minimum": 0, "description": "Minimum contract award in USD."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum contract awards to return."},
            }
        ),
    ),
    ActorSpec(
        slug="youtube-video-intel-api",
        method_name="analyze_youtube_videos",
        title="YouTube Video Intel & Sponsor Links API",
        category="Creator & Media",
        price_per_item_usd=0.0012,
        description="YouTube video metadata, caption languages, sponsor links & creator emails.",
        default_input={"videoUrls": ["https://www.youtube.com/watch?v=dQw4w9WgXcQ"], "extractSponsors": True},
        input_schema=_schema(
            {
                "videoUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "YouTube video URLs or IDs to inspect.",
                },
                "searchQueries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional search queries to discover videos.",
                },
                "extractSponsors": {"type": "boolean", "description": "Extract outbound sponsor and affiliate links."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum videos to return."},
            }
        ),
    ),
    ActorSpec(
        slug="openfda-recalls-intel",
        method_name="monitor_openfda_recalls",
        title="OpenFDA Drug, Device & Food Recalls Intel",
        category="Healthcare & Compliance",
        price_per_item_usd=0.0022,
        description="Official OpenFDA drug, medical device & food recalls compliance feed.",
        default_input={"productTypes": ["drug", "device", "food"], "daysBack": 30, "maxItems": 100},
        input_schema=_schema(
            {
                "productTypes": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["drug", "device", "food"]},
                    "description": "FDA product categories to monitor.",
                },
                "search": {"type": "string", "description": "Optional firm name, ingredient, or recall reason filter."},
                "daysBack": {"type": "integer", "minimum": 1, "description": "Lookback window in days."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum recall records to return."},
            }
        ),
    ),
    ActorSpec(
        slug="devtools-maintainer-leads",
        method_name="find_devtools_maintainers",
        title="DevTools Open-Source Maintainer Leads",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.0020,
        description="npm, PyPI & Docker Hub open-source package maintainer emails & repos.",
        default_input={"registries": ["npm", "pypi"], "queries": ["llm", "vector"], "maxItems": 100},
        input_schema=_schema(
            {
                "registries": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["npm", "pypi", "dockerhub"]},
                    "description": "Package registries to search.",
                },
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Package names or topic keywords.",
                },
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum packages/maintainers to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="arxiv-openalex-researchers",
        method_name="find_arxiv_openalex_researchers",
        title="ArXiv & OpenAlex AI/Biotech Researchers",
        category="Government & Research",
        price_per_item_usd=0.0020,
        description="OpenAlex & ArXiv AI/Biotech papers, authors, ORCID & R&D institutions.",
        default_input={"queries": ["large language models"], "fromYear": 2024, "maxItems": 100},
        input_schema=_schema(
            {
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Research topics, paper keywords, or author names.",
                },
                "fromYear": {"type": "integer", "minimum": 1990, "description": "Minimum publication year."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum papers/researchers to return."},
            },
            required=["queries"],
        ),
    ),
    ActorSpec(
        slug="dexscreener-token-intel",
        method_name="fetch_dexscreener_tokens",
        title="DexScreener Crypto Token & Social Intel",
        category="Web & Crypto",
        price_per_item_usd=0.0015,
        description="DexScreener new crypto tokens, liquidity, volume & Website/X/Telegram/Discord links.",
        default_input={"chains": ["solana", "base"], "minLiquidityUsd": 25000, "maxItems": 100},
        input_schema=_schema(
            {
                "chains": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Blockchain networks (e.g. solana, base, ethereum).",
                },
                "queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional token tickers or pair queries.",
                },
                "minLiquidityUsd": {"type": "number", "minimum": 0, "description": "Minimum pool liquidity in USD."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum token pairs to return."},
            }
        ),
    ),
    ActorSpec(
        slug="mastodon-fediverse-leads",
        method_name="find_mastodon_fediverse_leads",
        title="Mastodon & Fediverse Creator Leads",
        category="Creator & Media",
        price_per_item_usd=0.0012,
        description="Mastodon hashtag monitor & creator verified rel=me websites.",
        default_input={"hashtags": ["indiehacker", "opensource"], "instances": ["mastodon.social"], "maxItems": 100},
        input_schema=_schema(
            {
                "hashtags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Hashtags to monitor across Fediverse instances.",
                },
                "instances": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Mastodon instance hostnames.",
                },
                "verifiedOnly": {"type": "boolean", "description": "Only return profiles with rel=me verified websites."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum leads to return."},
            },
            required=["hashtags"],
        ),
    ),
    ActorSpec(
        slug="sitemap-jsonld-extractor",
        method_name="extract_sitemap_jsonld",
        title="Sitemap & Schema.org JSON-LD Extractor",
        category="Web & Crypto",
        price_per_item_usd=0.0014,
        description="Universal robots.txt/sitemap.xml & Schema.org JSON-LD product/article extractor.",
        default_input={"domains": ["https://stripe.com"], "maxUrlsPerDomain": 50},
        input_schema=_schema(
            {
                "domains": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Target domains or sitemap URLs.",
                },
                "schemaTypes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional Schema.org types to keep (e.g. Product, Article, Organization).",
                },
                "maxUrlsPerDomain": {"type": "integer", "minimum": 1, "description": "Maximum sitemap URLs to crawl per domain."},
            },
            required=["domains"],
        ),
    ),
    ActorSpec(
        slug="devto-author-sponsor-leads",
        method_name="find_devto_author_leads",
        title="Dev.to Technical Author & Sponsor Leads",
        category="Creator & Media",
        price_per_item_usd=0.0015,
        description="Dev.to top technical writers with GitHub, Twitter/X & website links.",
        default_input={"tags": ["python", "ai"], "topDays": 30, "maxItems": 100},
        input_schema=_schema(
            {
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Dev.to article tags (e.g. python, ai, devops).",
                },
                "topDays": {"type": "integer", "minimum": 1, "description": "Lookback window in days for top articles."},
                "maxItems": {"type": "integer", "minimum": 1, "description": "Maximum author leads to return."},
            },
            required=["tags"],
        ),
    ),
    ActorSpec(
        slug="sec-form4-insider-trading",
        method_name="fetch_sec_form4_insider_trades",
        title="SEC Form 4 Insider Trading & Executive Transactions API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="SEC EDGAR Form 4 executive buy/sell insider transactions, share prices, USD values & 10b5-1 plan flags.",
        default_input={
            "transactionCodes": ["P", "S"],
            "daysBack": 45,
            "maxTransactions": 20,
            "minTransactionValueUsd": 0,
            "includeDerivatives": True,
        },
        input_schema=_schema(
            {
                "tickers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional US stock ticker symbols (e.g. NVDA, AAPL). When empty, runs SEC EDGAR EFTS full-text Form 4 search across all issuers.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query for SEC EDGAR EFTS search (e.g. company name, insider name, or '10b5-1').",
                },
                "transactionCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "SEC Form 4 transaction codes: P (Purchase), S (Sale), A (Award), M (Exercise), F (Tax), G (Gift).",
                },
                "daysBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Lookback window in calendar days from today (UTC) based on SEC filing date.",
                },
                "maxTransactions": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of insider transaction records to extract.",
                },
                "minTransactionValueUsd": {
                    "type": "number",
                    "minimum": 0,
                    "description": "Exclude transactions whose total USD value (shares * pricePerShare) is below this threshold.",
                },
                "includeDerivatives": {
                    "type": "boolean",
                    "description": "Include Form 4 Table II derivative transactions (options, RSUs, warrants).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-13f-hedge-fund-holdings",
        method_name="fetch_sec_13f_holdings",
        title="SEC 13F Hedge Fund & Institutional Portfolio Holdings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="SEC EDGAR Form 13F-HR institutional holdings with normalized USD values, CUSIPs, Put/Call & voting authority.",
        default_input={
            "managerCiks": ["0001067983", "0001336528"],
            "maxHoldingsPerFiling": 25,
            "maxFilings": 2,
            "minPositionValueUsd": 0,
            "includeAmendments": True,
            "maxConcurrency": 3,
        },
        input_schema=_schema(
            {
                "managerCiks": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "10-digit SEC Central Index Keys (CIKs) for institutional managers (e.g. 0001067983, 0001336528). Pass [] to rely solely on searchQuery.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional EFTS search query across Form 13F-HR and 13F-HR/A filings (e.g. Bridgewater, Citadel, NVIDIA).",
                },
                "issuerFilter": {
                    "type": "string",
                    "description": "Case-insensitive substring filter applied to issuerName or CUSIP.",
                },
                "maxHoldingsPerFiling": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum holding rows per 13F filing sorted by largest USD position first.",
                },
                "maxFilings": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of Form 13F-HR / 13F-HR/A filings to inspect.",
                },
                "minPositionValueUsd": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Minimum normalized market value in exact USD.",
                },
                "includeAmendments": {
                    "type": "boolean",
                    "description": "Include Form 13F-HR/A amendment filings.",
                },
                "maxConcurrency": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5,
                    "description": "Maximum concurrent SEC EDGAR HTTP requests (1-5).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-8k-material-events",
        method_name="fetch_sec_8k_material_events",
        title="SEC Form 8-K Material Events, M&A & Exec Changes API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="SEC EDGAR Form 8-K material events: M&A deals (1.01/2.01), cyber incidents (1.05) & exec changes (5.02).",
        default_input={"tickers": ["NVDA", "MSFT", "AAPL"], "daysBack": 60, "maxFilings": 20},
        input_schema=_schema(
            {
                "tickers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "US stock ticker symbols or 10-digit CIKs. Pass [] for market-wide SEC EDGAR EFTS search.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query for SEC EDGAR EFTS search (e.g. cybersecurity, merger, credit agreement).",
                },
                "itemFilter": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional SEC Form 8-K Item codes to keep (e.g. 1.01, 1.05, 2.01, 2.02, 5.02, 7.01, 8.01).",
                },
                "daysBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Lookback window in calendar days from today (UTC) based on SEC filing date.",
                },
                "maxFilings": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of SEC Form 8-K filing records to extract.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="worldbank-procurement-tenders",
        method_name="find_worldbank_tenders",
        title="World Bank Global Procurement Tenders & Contract Awards API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="World Bank public procurement tenders, RFPs & contract awards with agency contacts, emails, budgets & winners.",
        default_input={"searchQuery": "software", "maxNotices": 20},
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Keyword query across World Bank procurement notices, titles, and tender descriptions (e.g. software, cybersecurity, solar).",
                },
                "noticeTypes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional notice types (e.g. Invitation for Bids, Request for Expression of Interest, Contract Award).",
                },
                "countryFilter": {
                    "type": "string",
                    "description": "Optional World Bank project country or region name filter (e.g. India, Rwanda, Brazil).",
                },
                "procurementGroups": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional procurement group codes: GO (Goods), CW (Works), CS (Consulting Services), NC (Non-consulting).",
                },
                "maxNotices": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of procurement notices to extract.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="eu-ted-public-tenders",
        method_name="find_eu_ted_tenders",
        title="EU TED Public Procurement Tenders & Contracts API (v3)",
        category="Government & Research",
        price_per_item_usd=0.0025,
        description="Official EU TED v3 public procurement tenders & awards with buyer emails, CPV codes, budgets & winners.",
        default_input={"searchQuery": "software", "activeOnly": True, "daysBack": 60, "maxNotices": 20},
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Plain keyword/phrase or raw TED v3 expert search query (e.g. 'software' or 'FT~software AND CY=DEU').",
                },
                "countryCode": {
                    "type": "string",
                    "description": "Optional ISO 3166-1 alpha-3 buyer country code (e.g. DEU, FRA, POL) or comma-separated list.",
                },
                "cpvCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional 8-digit Common Procurement Vocabulary (CPV) classification codes (e.g. 48000000, 72000000).",
                },
                "activeOnly": {
                    "type": "boolean",
                    "description": "Search TED ACTIVE open competition tenders; set false for historical/award notices.",
                },
                "daysBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Lookback window in calendar days for notice publication date.",
                },
                "maxNotices": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of EU TED notices to extract.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nvd-cisa-kev-vuln-intel",
        method_name="fetch_nvd_cisa_kev_vulns",
        title="NVD CVE 2.0, CISA KEV & EPSS Vulnerability Compliance API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.0025,
        description="NIST NVD CVE 2.0 CVSS/CPE/CWE, CISA KEV deadlines & ransomware flags, plus FIRST.org EPSS probabilities.",
        default_input={
            "onlyCisaKev": True,
            "minCvssScore": 7.0,
            "maxResults": 20,
            "includeEpss": True,
            "cvssV3Severity": "ALL",
        },
        input_schema=_schema(
            {
                "onlyCisaKev": {
                    "type": "boolean",
                    "description": "Restrict results to vulnerabilities listed in CISA Known Exploited Vulnerabilities (KEV).",
                },
                "minCvssScore": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Filter vulnerabilities with CVSS base score >= threshold (0.0 to 10.0).",
                },
                "maxResults": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of enriched defensive vulnerability records to return.",
                },
                "keywordSearch": {
                    "type": "string",
                    "description": "Optional NVD keyword query (e.g. openssl, microsoft, fortinet).",
                },
                "includeEpss": {
                    "type": "boolean",
                    "description": "Enrich matched CVEs with live FIRST.org EPSS probabilities and percentiles.",
                },
                "cvssV3Severity": {
                    "type": "string",
                    "enum": ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"],
                    "description": "Optional NIST NVD CVSS v3 severity filter.",
                },
                "cveId": {
                    "type": "string",
                    "description": "Optional exact CVE identifier to inspect (e.g. CVE-2022-32793).",
                },
                "nvdApiKey": {
                    "type": "string",
                    "description": "Optional NIST NVD API key for higher request throughput.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="crossref-grant-funded-labs",
        method_name="find_crossref_grant_labs",
        title="Crossref Grant-Funded R&D Labs & Principal Investigators API",
        category="Government & Research",
        price_per_item_usd=0.0022,
        description="Crossref grant-funded R&D labs, Principal Investigators, ORCID URLs, award numbers & funder DOIs.",
        default_input={
            "searchQuery": "CRISPR",
            "fromPubDate": "2025-01-01",
            "requireAffiliation": False,
            "maxWorks": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Research topic, technology, target, or disease query across Crossref works (e.g. CRISPR, genomics, mRNA).",
                },
                "funderDoi": {
                    "type": "string",
                    "description": "Optional Crossref Funder Registry DOI (e.g. 10.13039/100000002 for NIH, 10.13039/100000001 for NSF).",
                },
                "fromPubDate": {
                    "type": "string",
                    "description": "Earliest publication date filter in YYYY-MM-DD, YYYY-MM, or YYYY format.",
                },
                "requireAffiliation": {
                    "type": "boolean",
                    "description": "Filter to works carrying institutional/lab affiliation metadata.",
                },
                "maxWorks": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of grant-funded publication and lab records to return.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="wikidata-company-entity-graph",
        method_name="resolve_wikidata_entities",
        title="Wikidata Corporate Entity Graph (LEI, ISIN, CIK, Ticker)",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.0025,
        description="Wikidata SPARQL corporate entity graph: LEI, SEC CIK, ISIN, tickers, parent/subsidiary trees & websites.",
        default_input={"discoverMode": True, "maxCompanies": 20, "requireLeiAndCik": False},
        input_schema=_schema(
            {
                "tickers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Stock ticker symbols to resolve via Wikidata (e.g. AAPL, MSFT, NVDA).",
                },
                "companyNames": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Company names to search via Wikidata entity search (e.g. Stripe, SpaceX, TSMC).",
                },
                "discoverMode": {
                    "type": "boolean",
                    "description": "Supplement with top Wikidata corporations carrying both SEC CIK and LEI when below maxCompanies.",
                },
                "maxCompanies": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of enriched corporate entity records to emit.",
                },
                "requireLeiAndCik": {
                    "type": "boolean",
                    "description": "Filter output records to entities with both LEI (P1278) and SEC CIK (P5531).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="apple-podcasts-episode-sponsors",
        method_name="extract_podcast_episode_sponsors",
        title="Apple Podcasts Episode Sponsor, Promo Code & URL Extractor",
        category="Creator & Media",
        price_per_item_usd=0.0025,
        description="Podcast episode sponsors, clean advertiser domains, promo codes, tracking URLs & host emails via RSS.",
        default_input={
            "searchTerms": ["My First Million", "The Tim Ferriss Show"],
            "country": "us",
            "maxPodcastsPerTerm": 2,
            "maxEpisodesPerPodcast": 15,
            "onlySponsoredEpisodes": True,
            "resolveSponsorRedirects": True,
        },
        input_schema=_schema(
            {
                "searchTerms": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Podcast names or topics to search via iTunes Podcast Search API (pass [] when using rssFeedUrls only).",
                },
                "rssFeedUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional direct podcast RSS XML feed URLs to parse.",
                },
                "country": {
                    "type": "string",
                    "description": "Two-letter ISO country code for Apple Podcasts search (e.g. us, gb, ca).",
                },
                "maxPodcastsPerTerm": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 50,
                    "description": "Maximum unique podcasts to resolve per search term.",
                },
                "maxEpisodesPerPodcast": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum most recent RSS episodes to inspect per podcast.",
                },
                "onlySponsoredEpisodes": {
                    "type": "boolean",
                    "description": "Emit only episodes with detected sponsor URLs, sponsor domains, or promo codes.",
                },
                "resolveSponsorRedirects": {
                    "type": "boolean",
                    "description": "Resolve 1-hop HTTP redirect headers for host sponsor shortlinks to uncover advertiser domains.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="chrome-firefox-addon-cross-market",
        method_name="scrape_firefox_cross_market_addons",
        title="Firefox & Cross-Market Browser Extension Deal Sourcing API",
        category="App Intelligence",
        price_per_item_usd=0.002,
        description="Mozilla AMO v5 Firefox Add-ons intel with Chrome Web Store cross-market checks & Micro-PE staleness flags.",
        default_input={
            "searchQueries": ["productivity", "seo"],
            "sortBy": "users",
            "minDailyUsers": 1000,
            "maxAddonsPerQuery": 15,
            "checkChromeStore": False,
            "staleOnly": False,
            "staleMinUsers": 10000,
            "staleDaysThreshold": 180,
            "locale": "en-US",
        },
        input_schema=_schema(
            {
                "searchQueries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords to search on Mozilla Add-ons (e.g. productivity, seo, privacy).",
                },
                "category": {
                    "type": "string",
                    "description": "Optional Mozilla Add-ons category slug (e.g. web-development, privacy-security).",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["users", "rating", "updated", "hotness"],
                    "description": "Mozilla Add-ons API v5 sort order.",
                },
                "minDailyUsers": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Only emit extensions with averageDailyUsers >= minDailyUsers.",
                },
                "maxAddonsPerQuery": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum matching Firefox extensions to collect per search query.",
                },
                "checkChromeStore": {
                    "type": "boolean",
                    "description": "Check Chrome Web Store public search for cross-market extension availability.",
                },
                "staleOnly": {
                    "type": "boolean",
                    "description": "Output only extensions flagged with staleHighTrafficFlag=true.",
                },
                "staleMinUsers": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Minimum averageDailyUsers threshold for staleHighTrafficFlag.",
                },
                "staleDaysThreshold": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Minimum daysSinceLastUpdate threshold for staleHighTrafficFlag.",
                },
                "locale": {
                    "type": "string",
                    "description": "Preferred locale code for localized extension metadata (default en-US).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nih-reporter-biotech-grants",
        method_name="find_nih_biotech_grants",
        title="NIH RePORTER Funded Biotech Labs & PI Grants API",
        category="Government & Research",
        price_per_item_usd=0.003,
        description="NIH RePORTER v2 funded biotech labs, Principal Investigators, SBIR/STTR awards & grant amounts.",
        default_input={
            "searchQuery": "CRISPR",
            "fiscalYears": [2025, 2026],
            "minAwardAmountUsd": 100000,
            "smallBusinessOnly": False,
            "maxProjects": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Research keyword, modality, target, or therapeutic area (e.g. CRISPR, mRNA, CAR-T).",
                },
                "fiscalYears": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "Federal fiscal years to include (e.g. [2025, 2026]). Pass [] for all available years.",
                },
                "minAwardAmountUsd": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 2000000000,
                    "description": "Minimum total annual NIH grant award amount in USD.",
                },
                "smallBusinessOnly": {
                    "type": "boolean",
                    "description": "Restrict exclusively to SBIR/STTR commercial biotech grants (activity codes R41-R44).",
                },
                "maxProjects": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of NIH RePORTER grant records to extract.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="federal-register-reg-intel",
        method_name="monitor_federal_register",
        title="US Federal Register Rules, Executive Orders & Dockets API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="US Federal Register Rules, Proposed Rules, Executive Orders, CFR citations, RINs & comment deadlines.",
        default_input={
            "searchQuery": "artificial intelligence",
            "documentTypes": ["RULE", "PRORULE"],
            "daysBack": 180,
            "maxDocuments": 20,
            "significantOnly": False,
            "openCommentsOnly": False,
            "sortOrder": "newest",
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Full-text query across US Federal Register documents (e.g. artificial intelligence, semiconductor, PFAS).",
                },
                "documentTypes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Document type codes: RULE, PRORULE, PRESDOCU, NOTICE.",
                },
                "daysBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Include Federal Register documents published within the last N days.",
                },
                "maxDocuments": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized regulatory records to return.",
                },
                "agencies": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional Federal Register agency slugs (e.g. securities-and-exchange-commission).",
                },
                "cfrTitle": {
                    "type": "string",
                    "description": "Optional Code of Federal Regulations title number (1-50).",
                },
                "significantOnly": {
                    "type": "boolean",
                    "description": "Restrict to economically significant rules under Executive Order 12866.",
                },
                "openCommentsOnly": {
                    "type": "boolean",
                    "description": "Restrict to documents whose public comment deadline has not yet closed.",
                },
                "sortOrder": {
                    "type": "string",
                    "enum": ["newest", "relevance", "oldest"],
                    "description": "Sort order returned by the Federal Register API.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="epa-echo-compliance-intel",
        method_name="fetch_epa_echo_compliance",
        title="US EPA ECHO Facility Violations & Enforcement Intel API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.0025,
        description="US EPA ECHO Clean Water Act facility violations, enforcement actions, penalties & SIC/NAICS geolocation.",
        default_input={
            "states": ["CA", "TX"],
            "onlyWithViolations": True,
            "maxFacilities": 20,
            "sortBy": "totalPenalties",
        },
        input_schema=_schema(
            {
                "states": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Two-letter USPS state or territory abbreviations (e.g. CA, TX, NY, LA, OH).",
                },
                "onlyWithViolations": {
                    "type": "boolean",
                    "description": "Restrict to facilities with >= 1 quarter in noncompliance over the past 3 years.",
                },
                "facilityNameFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive facility name filter (e.g. REFINERY, CHEVRON, WWTP).",
                },
                "maxFacilities": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of facility compliance records to extract.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": [
                        "totalPenalties",
                        "quartersInNoncompliance",
                        "formalEnforcementActions",
                        "facilityName",
                    ],
                    "description": "EPA ECHO server-side sort criterion.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-maude-device-events",
        method_name="monitor_openfda_maude_events",
        title="OpenFDA MAUDE Medical Device Adverse Events & Manufacturers",
        category="Healthcare & Compliance",
        price_per_item_usd=0.0025,
        description="Official FDA MAUDE medical device malfunction, injury & death reports with manufacturers & clinical narratives.",
        default_input={"searchQuery": "insulin pump", "maxEvents": 20},
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Keyword, device brand/generic name, manufacturer, or OpenFDA Lucene query (e.g. insulin pump, pacemaker).",
                },
                "eventType": {
                    "type": "string",
                    "description": "Optional FDA MAUDE event classification: Malfunction, Injury, Death, or Other.",
                },
                "maxEvents": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum normalized MAUDE device adverse event records to extract.",
                },
                "manufacturerName": {
                    "type": "string",
                    "description": "Optional device manufacturer name filter (e.g. Tandem Diabetes Care, Insulet Corporation).",
                },
                "productCode": {
                    "type": "string",
                    "description": "Optional 3-letter FDA CDRH device product code filter (e.g. QFG, OZO, LWS).",
                },
                "dateFrom": {
                    "type": "string",
                    "description": "Optional inclusive start date for FDA report receipt (YYYY-MM-DD or YYYYMMDD).",
                },
                "dateTo": {
                    "type": "string",
                    "description": "Optional inclusive end date for FDA report receipt (YYYY-MM-DD or YYYYMMDD).",
                },
                "openfdaApiKey": {
                    "type": "string",
                    "description": "Optional open.fda.gov API key for higher request rate limits.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="clinicaltrials-gov-biotech",
        method_name="scrape_clinicaltrials_biotech",
        title="ClinicalTrials.gov Biotech Pipeline & Sites API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.004,
        description="Live ClinicalTrials.gov v2 biotech trials, interventions, lead sponsors, enrollment counts, investigator contacts & site countries.",
        default_input={
            "searchTerm": "GLP-1",
            "overallStatus": "RECRUITING",
            "maxStudies": 20,
        },
        input_schema=_schema(
            {
                "searchTerm": {
                    "type": "string",
                    "description": "Keyword, drug modality, target, or therapeutic mechanism matched across ClinicalTrials.gov study records (e.g. GLP-1, CRISPR, ADC, tirzepatide). Leave empty (\"\") to ignore.",
                },
                "condition": {
                    "type": "string",
                    "description": "Optional disease or indication filter (e.g. Obesity, Non-Small Cell Lung Cancer, Type 2 Diabetes, NASH).",
                },
                "sponsor": {
                    "type": "string",
                    "description": "Optional pharma, biotech, or academic sponsor filter (e.g. Eli Lilly, Novo Nordisk, Pfizer, Moderna).",
                },
                "overallStatus": {
                    "type": "string",
                    "description": "Comma-separated ClinicalTrials.gov recruitment statuses (e.g. RECRUITING, RECRUITING,ACTIVE_NOT_RECRUITING, NOT_YET_RECRUITING).",
                },
                "phases": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of trial phases (e.g. PHASE2, PHASE3). Supported values: EARLY_PHASE1, PHASE1, PHASE2, PHASE3, PHASE4, NA.",
                },
                "maxStudies": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of ClinicalTrials.gov study records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-xbrl-financial-facts",
        method_name="fetch_sec_xbrl_facts",
        title="SEC EDGAR XBRL Company Facts & Financials API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Normalized SEC EDGAR XBRL company financial facts (revenue, net income, operating income, EPS, assets, cash) from 10-K/10-Q filings.",
        default_input={
            "tickers": ["AAPL", "NVDA"],
            "concepts": [
                "Revenues",
                "RevenueFromContractWithCustomerExcludingAssessedTax",
                "NetIncomeLoss",
                "OperatingIncomeLoss",
                "Assets",
                "CashAndCashEquivalentsAtCarryingValue",
                "EarningsPerShareDiluted",
            ],
            "forms": ["10-K", "10-Q"],
            "minFiscalYear": 2024,
            "maxFacts": 20,
        },
        input_schema=_schema(
            {
                "tickers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of US stock ticker symbols (e.g. AAPL, NVDA, MSFT) or 10-digit SEC CIK strings (e.g. 0000320193).",
                },
                "concepts": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "US-GAAP, IFRS, or DEI XBRL concept names to extract (e.g. Revenues, NetIncomeLoss, Assets, EarningsPerShareDiluted). Pass [] for top core financial concepts.",
                },
                "forms": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "SEC filing form types to include (e.g. 10-K, 10-Q, 10-K/A, 20-F). Pass [] for all available forms.",
                },
                "minFiscalYear": {
                    "type": "integer",
                    "minimum": 2009,
                    "maximum": 2030,
                    "description": "Minimum fiscal year (fy) of XBRL financial facts to return (2009 to 2030).",
                },
                "maxFacts": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized XBRL financial fact records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="usaspending-gov-contracts",
        method_name="search_usaspending_contracts",
        title="USAspending.gov Federal Contracts & Awards API",
        category="Government & Research",
        price_per_item_usd=0.003,
        description="US federal government contracts, prime recipients, USD award amounts, NAICS codes, awarding agencies & performance locations.",
        default_input={
            "daysBack": 365,
            "minAwardAmountUsd": 100000,
            "awardTypeCodes": ["A", "B", "C", "D"],
            "maxAwards": 20,
        },
        input_schema=_schema(
            {
                "daysBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of calendar days back from today (UTC) for the contract action time period filter (1 to 3,650 days).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword filter matched across contract descriptions and awards (e.g. cybersecurity, AI, aerospace).",
                },
                "minAwardAmountUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum total contract award amount in USD (e.g. 100000 for $100k+ federal awards; 0 for all amounts).",
                },
                "awardTypeCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "USAspending award type codes (e.g. ['A', 'B', 'C', 'D'] for contracts, IDV_A..IDV_E, or 02..11).",
                },
                "naicsCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional 2-to-6 digit NAICS industry classification codes (e.g. 541512, 336411, 541715).",
                },
                "maxAwards": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of USAspending.gov award records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="cms-open-payments-pharma",
        method_name="scrape_cms_open_payments",
        title="CMS Open Payments Pharma & MedTech Payments API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.003,
        description="US CMS Open Payments (Sunshine Act) pharma & MedTech payments to physicians & hospitals with NPI, drug/device, NDC & USD amounts.",
        default_input={
            "programYear": 2025,
            "payerName": "PFIZER",
            "minAmountUsd": 100,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "programYear": {
                    "type": "integer",
                    "minimum": 2016,
                    "maximum": 2030,
                    "description": "CMS Open Payments program reporting year to query (2016 to 2030).",
                },
                "payerName": {
                    "type": "string",
                    "description": "Optional pharma manufacturer or MedTech GPO name substring (e.g. PFIZER, ELI LILLY, MEDTRONIC). Pass \"\" for all payers.",
                },
                "recipientState": {
                    "type": "string",
                    "description": "Optional 2-letter US state code filter for the covered recipient (e.g. CA, NY, MA).",
                },
                "specialty": {
                    "type": "string",
                    "description": "Optional physician or practitioner taxonomy keyword matched against primary specialty (e.g. Oncology, Cardiology, Surgery).",
                },
                "drugOrDeviceName": {
                    "type": "string",
                    "description": "Optional drug, biological, medical device, or supply name substring (e.g. ELIQUIS, VYNDAMAX, MINIMED).",
                },
                "minAmountUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000,
                    "description": "Minimum payment or transfer-of-value amount in USD (0 to 100,000,000).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized CMS Open Payments records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="fdic-bank-financials",
        method_name="fetch_fdic_bank_financials",
        title="FDIC Bank Financials, Institutions & Failures API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="US FDIC BankFind Suite institutions, quarterly Call Report balance sheets, deposits, ROA/ROE & failed bank resolutions.",
        default_input={
            "dataset": "institutions",
            "activeOnly": True,
            "minAssetUsd": 1000000000,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataset": {
                    "type": "string",
                    "enum": ["institutions", "financials", "failures"],
                    "description": "FDIC BankFind Suite endpoint: institutions, financials (quarterly Call Reports), or failures.",
                },
                "stateCode": {
                    "type": "string",
                    "description": "Optional 2-letter US state or territory code (e.g. CA, NY, TX, OH).",
                },
                "certNumber": {
                    "type": "string",
                    "description": "Optional FDIC Certificate number to target a specific bank (e.g. 628 for JPMorgan Chase Bank, 24735 for Silicon Valley Bank).",
                },
                "bankName": {
                    "type": "string",
                    "description": "Optional institution name filter (e.g. JPMorgan Chase, Wells Fargo, Silicon Valley).",
                },
                "activeOnly": {
                    "type": "boolean",
                    "description": "When enabled on the institutions dataset, returns only currently active FDIC-insured institutions.",
                },
                "minAssetUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000000,
                    "description": "Minimum total assets in USD (e.g. 1000000000 for $1B+ banks; 0 for all sizes).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized FDIC records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-fiscal-debt",
        method_name="fetch_treasury_fiscal_data",
        title="U.S. Treasury Fiscal Data, Debt & Auctions API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="U.S. Treasury Debt to the Penny, average interest rates, Treasury securities auctions (CUSIPs, yields, bid-to-cover) & MTS receipts/outlays.",
        default_input={
            "dataset": "debt_to_penny",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataset": {
                    "type": "string",
                    "enum": ["debt_to_penny", "avg_interest_rates", "auctions_query", "mts_table_1"],
                    "description": "Official U.S. Treasury Fiscal Data dataset: debt_to_penny, avg_interest_rates, auctions_query, or mts_table_1.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g. 2026-01-01).",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g. 2026-12-31).",
                },
                "securityFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter across security type, description, and CUSIP (e.g. Treasury Bills, Note, Bond, TIPS).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized Treasury fiscal records to extract (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-fda-recalls-events",
        method_name="scrape_openfda_recalls_events",
        title="OpenFDA Pharma & Device Recalls + MAUDE API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official OpenFDA drug, medical device & food enforcement recalls plus MAUDE device adverse event reports with ISO dates.",
        default_input={
            "dataset": "drug_enforcement",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataset": {
                    "type": "string",
                    "enum": ["drug_enforcement", "device_enforcement", "food_enforcement", "device_events"],
                    "description": "Official OpenFDA endpoint to query: drug/device/food enforcement recall reports or MAUDE medical device adverse events.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional raw OpenFDA Lucene search clause (e.g., recalling_firm:\"Pfizer\", reason_for_recall:\"contamination\", or device.manufacturer_d_name:\"Medtronic\"). Combined with AND alongside other active filters.",
                },
                "classification": {
                    "type": "string",
                    "enum": ["", "Class I", "Class II", "Class III"],
                    "description": "Optional FDA recall hazard classification filter for enforcement datasets (drug_enforcement, device_enforcement, food_enforcement). Ignored for device_events.",
                },
                "status": {
                    "type": "string",
                    "enum": ["", "Ongoing", "Terminated", "Completed", "Pending"],
                    "description": "Optional FDA enforcement action status filter for enforcement datasets. Ignored for device_events.",
                },
                "stateCode": {
                    "type": "string",
                    "description": "Optional 2-letter US state postal code filter (e.g., 'CA', 'NY', 'TX', 'NJ') applied to enforcement datasets. Ignored for device_events.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized OpenFDA records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nih-reporter-biomed-grants",
        method_name="search_nih_biomed_grants",
        title="NIH RePORTER Biotech R&D Grants & PI Leads API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.0025,
        description="NIH RePORTER v2 funded biomedical research grants, direct/indirect budgets, Principal Investigators, org UEIs & abstracts.",
        default_input={
            "fiscalYear": 0,
            "minAwardAmount": 0,
            "activeOnly": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchText": {
                    "type": "string",
                    "description": "Optional biomedical keyword, modality, target, or disease matched across project titles, abstracts, and scientific terms (e.g., 'CRISPR', 'mRNA', 'Alzheimer'). Leave empty to retrieve top grants matching the remaining filters.",
                },
                "fiscalYear": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 2030,
                    "description": "Federal fiscal year to query (e.g., 2025 or 2026). Set to 0 to query recent fiscal years [2025, 2026].",
                },
                "orgState": {
                    "type": "string",
                    "description": "Optional 2-letter uppercase US state or territory code for the recipient organization (e.g., 'CA', 'MA', 'NY', 'TX').",
                },
                "minAwardAmount": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum total grant award amount in USD (0 to include awards of all sizes).",
                },
                "activeOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only currently active NIH projects (isActive=true). Disable to include inactive/completed projects.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized NIH RePORTER grant records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="federal-register-regulations",
        method_name="fetch_federal_register_rules",
        title="US Federal Register Rules & Compliance API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US Federal Register v1 final rules, proposed rules, notices & presidential documents with CFR citations, dockets & comment deadlines.",
        default_input={
            "documentType": "RULE",
            "significantOnly": False,
            "sortOrder": "newest",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "documentType": {
                    "type": "string",
                    "enum": ["", "RULE", "PRORULE", "NOTICE", "PRESDOCU"],
                    "description": "Federal Register document type code to filter by: 'RULE' (Final Rules), 'PRORULE' (Proposed Rules), 'NOTICE' (Notices), 'PRESDOCU' (Presidential Documents), or '' for all document types.",
                },
                "searchTerm": {
                    "type": "string",
                    "description": "Optional full-text keyword or phrase query across Federal Register documents (e.g., 'artificial intelligence', 'cybersecurity', 'PFAS', 'capital requirements').",
                },
                "agencySlug": {
                    "type": "string",
                    "description": "Optional official Federal Register agency slug filter (e.g., 'securities-and-exchange-commission', 'food-and-drug-administration', 'environmental-protection-agency').",
                },
                "publishedSince": {
                    "type": "string",
                    "description": "Optional earliest publication date inclusive filter in YYYY-MM-DD format (e.g., '2026-01-01'). Leave empty for no start date bound.",
                },
                "significantOnly": {
                    "type": "boolean",
                    "description": "When enabled, restricts results to regulatory actions flagged as significant under Executive Order 12866 (conditions[significant]=1).",
                },
                "sortOrder": {
                    "type": "string",
                    "enum": ["newest", "relevance", "oldest"],
                    "description": "Result ordering returned by the Federal Register API: 'newest', 'relevance', or 'oldest'.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Federal Register records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="gleif-corporate-lei-graph",
        method_name="fetch_gleif_lei_records",
        title="GLEIF Legal Entity Identifier (LEI) & Parent Graph",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official GLEIF JSON:API Legal Entity Identifier (LEI) records, addresses, BIC/MIC codes & direct/ultimate parent ownership hierarchies.",
        default_input={
            "entityStatus": "ACTIVE",
            "resolveParents": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "entityName": {
                    "type": "string",
                    "description": "Optional legal name filter (filter[entity.legalName], e.g., 'Stripe', 'Alphabet', 'JPMorgan').",
                },
                "fulltextQuery": {
                    "type": "string",
                    "description": "Optional fulltext search across LEI entity fields (filter[fulltext]). Leave empty when filtering strictly by legal name.",
                },
                "country": {
                    "type": "string",
                    "description": "Optional 2-letter ISO country code for the entity's legal address (e.g., 'US', 'GB', 'DE', 'IE').",
                },
                "registrationStatus": {
                    "type": "string",
                    "enum": ["", "ISSUED", "LAPSED", "RETIRED"],
                    "description": "Optional LEI registration status filter (filter[registration.status]).",
                },
                "entityStatus": {
                    "type": "string",
                    "enum": ["", "ACTIVE", "INACTIVE"],
                    "description": "Optional legal entity operating status filter (filter[entity.status]).",
                },
                "resolveParents": {
                    "type": "boolean",
                    "description": "When enabled, fetches linked direct-parent and ultimate-parent LEI records concurrently to populate directParentLei, directParentName, ultimateParentLei, and ultimateParentName.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized LEI records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="propublica-nonprofit-990",
        method_name="search_propublica_990_orgs",
        title="IRS 990 Nonprofit Financials & Foundations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="ProPublica Nonprofit Explorer v2 IRS Form 990/990-EZ/990-PF revenues, expenses, assets, liabilities, officer pay ratios & PDF links.",
        default_input={
            "nteeGroup": 0,
            "subsectionCode": 0,
            "fetchLatestFiling": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "query": {
                    "type": "string",
                    "description": "Keyword or organization name query to search ProPublica Nonprofit Explorer (e.g., 'research foundation', 'climate', 'hospital'). Leave empty to browse by state, NTEE group, or subsection filter.",
                },
                "stateCode": {
                    "type": "string",
                    "description": "Optional 2-letter US state or territory postal code filter (e.g., 'NY', 'CA', 'TX', 'DC'). Leave empty for all states.",
                },
                "nteeGroup": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Optional NTEE major category group (1=Arts & Culture, 2=Education, 3=Environment & Animals, 4=Health, 5=Human Services, 6=International, 7=Public & Societal Benefit, 8=Religion, 9=Mutual & Membership, 10=Unknown). Set 0 for all categories.",
                },
                "subsectionCode": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 92,
                    "description": "Optional IRS tax-exempt subsection code (e.g., 3 for 501(c)(3) charities/foundations, 4 for 501(c)(4) social welfare, 6 for 501(c)(6) trade associations). Set 0 for all subsections.",
                },
                "fetchLatestFiling": {
                    "type": "boolean",
                    "description": "When enabled, enriches each organization via /organizations/{ein}.json to extract latest Form 990/990-EZ/990-PF revenue, expenses, assets, liabilities, officer compensation ratio, tax year, and PDF link.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized nonprofit records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="europepmc-biomed-publications",
        method_name="search_europepmc_publications",
        title="Europe PMC Biomedical Research & Grants API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="EMBL-EBI Europe PMC peer-reviewed biomedical publications, preprints, abstracts, author affiliations, grants & citation counts.",
        default_input={
            "searchQuery": "CRISPR",
            "pubYear": 0,
            "openAccessOnly": False,
            "hasGrantOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Europe PMC search query (e.g., 'CRISPR', 'mRNA vaccine', 'TITLE:\"base editing\"', or 'CRISPR OR Cas9'). Supports Europe PMC Lucene query syntax.",
                },
                "pubYear": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 2030,
                    "description": "Optional 4-digit publication year filter (e.g., 2025). Set to 0 to include publications from all years.",
                },
                "openAccessOnly": {
                    "type": "boolean",
                    "description": "When enabled, restricts results to Europe PMC Open Access publications (OPEN_ACCESS:y).",
                },
                "hasGrantOnly": {
                    "type": "boolean",
                    "description": "When enabled, restricts results to publications linked to funding agencies or grant IDs ((GRANT_ID:* OR GRANT_AGENCY:*)).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Europe PMC publication records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-form-d-reg-d-offerings",
        method_name="fetch_sec_form_d_offerings",
        title="SEC Form D Private Placements & VC Fundraising",
        category="Startups & VC",
        price_per_item_usd=0.002,
        description="Live SEC EDGAR Form D & D/A Reg D private placement XML filings: offering sizes, amounts sold, investors, exemptions & execs.",
        default_input={
            "dateRange": "30d",
            "includeAmendments": True,
            "minOfferingUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form D filing dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., company name, fund family, 'artificial intelligence', 'biotech', or 'venture'). Leave blank to stream all recent filings.",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-character SEC issuer state or country code (e.g., 'CA', 'NY', 'TX', 'DE', 'IL').",
                },
                "includeAmendments": {
                    "type": "boolean",
                    "description": "Include Form D/A amendments alongside initial Form D filings. Disable to return only initial Form D offerings.",
                },
                "minOfferingUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum total offering amount in USD (e.g., 1000000 for $1M+ rounds). When > 0, Indefinite offerings are excluded. Set to 0 to include all offerings.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form D offering records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-yields-tvl-intel",
        method_name="fetch_defillama_tvl_yields",
        title="DefiLlama DeFi Protocols TVL & Yield Pools API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="DefiLlama public JSON APIs for DeFi protocol TVL, 1d/7d flows, audits & cross-chain yield pool APY, base/reward yields & IL risk.",
        default_input={
            "dataset": "protocols",
            "stablecoinOnly": False,
            "minTvlUsd": 1000000,
            "minApyPct": 0,
            "sortBy": "tvl",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataset": {
                    "type": "string",
                    "enum": ["protocols", "yield_pools"],
                    "description": "DefiLlama endpoint to query: 'protocols' (protocol TVL, chains, categories, audits) or 'yield_pools' (cross-chain DeFi yield pool APYs, base/reward breakdown, IL risk).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword search across protocol name/symbol/description (protocols mode) or pool project/symbol/meta (yield_pools mode).",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain name filter (e.g., 'Ethereum', 'Arbitrum', 'Solana', 'Base', 'BSC').",
                },
                "categoryOrProject": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter: matches protocol category in 'protocols' mode (e.g., 'Dexs', 'Lending', 'Liquid Staking') or project slug in 'yield_pools' mode (e.g., 'aave-v3', 'lido').",
                },
                "stablecoinOnly": {
                    "type": "boolean",
                    "description": "When enabled in 'yield_pools' mode, returns only stablecoin yield pools (stablecoin == true). Ignored in 'protocols' mode.",
                },
                "minTvlUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum Total Value Locked (TVL) in USD (default: 1000000 for $1M+ protocols/pools). Set to 0 to include all TVL sizes.",
                },
                "minApyPct": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000,
                    "description": "Minimum total APY percentage in 'yield_pools' mode (e.g., 5 for >= 5% APY). Ignored in 'protocols' mode.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["tvl", "apy", "change7d"],
                    "description": "Sort direction descending by TVL (USD), total APY (%) in yield_pools mode, or 7-day percentage change.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized DefiLlama records to extract and push to the dataset (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="cpsc-product-recalls",
        method_name="search_cpsc_recalls",
        title="US CPSC Consumer Product Safety Recalls API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US CPSC SaferProducts.gov consumer product recalls, hazards, injuries, units affected, manufacturers, importers & retailers.",
        default_input={
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "recallDateStart": {
                    "type": "string",
                    "description": "Optional inclusive start date filter (YYYY-MM-DD) for CPSC RecallDate (e.g., '2025-01-01'). Leave empty to query all historical recalls.",
                },
                "recallDateEnd": {
                    "type": "string",
                    "description": "Optional inclusive end date filter (YYYY-MM-DD) for CPSC RecallDate (e.g., '2026-12-31').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive search terms matched across recall number, title, description, products, hazards, injuries, manufacturers, importers, and retailers (e.g., 'lithium-ion', 'Amazon', 'drowning').",
                },
                "productName": {
                    "type": "string",
                    "description": "Optional CPSC ProductName substring filter (e.g., 'battery', 'stroller', 'power bank').",
                },
                "manufacturer": {
                    "type": "string",
                    "description": "Optional CPSC Manufacturer substring filter (e.g., 'Bestway', 'Samsung', 'LG').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized CPSC recall records sorted newest-first to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="arxiv-ai-research-preprints",
        method_name="search_arxiv_preprints",
        title="arXiv AI, Quant & Scientific Preprints XML API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official arXiv Atom API AI, ML, NLP, CV & quant preprints with titles, abstracts, authors, categories, DOIs, dates & PDF links.",
        default_input={
            "category": "cs.AI",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "category": {
                    "type": "string",
                    "description": "arXiv subject taxonomy code to filter preprints (e.g., 'cs.AI', 'cs.LG', 'cs.CL', 'cs.CV', 'stat.ML', 'q-fin.MF'). Leave empty ('') when providing a searchQuery to search across all arXiv categories.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or arXiv query expression (e.g., 'transformer', 'diffusion', 'multi-agent', or 'ti:attention'). Combined with category via AND when both are provided.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["submittedDate", "lastUpdatedDate", "relevance"],
                    "description": "Field used by the arXiv API to sort matching preprints.",
                },
                "sortOrder": {
                    "type": "string",
                    "enum": ["descending", "ascending"],
                    "description": "Sort direction for matching preprints.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized arXiv preprint records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-drugs-approvals-nda",
        method_name="search_openfda_drug_approvals",
        title="FDA Drugs@FDA NDA/ANDA/BLA Approvals API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official OpenFDA Drugs@FDA NDA, ANDA & BLA drug approvals with sponsors, brands, active ingredients, dosage forms & approval dates.",
        default_input={
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "applicationType": {
                    "type": "string",
                    "enum": ["", "NDA", "ANDA", "BLA"],
                    "description": "Optional FDA drug application prefix filter: 'NDA' (New Drug Application), 'ANDA' (Abbreviated New Drug Application / generic), 'BLA' (Biologics License Application), or '' for all application types.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional raw OpenFDA Lucene search clause (e.g., products.active_ingredients.name:\"SEMAGLUTIDE\", submissions.submission_status:\"TA\", or sponsor_name:\"PFIZER\" OR sponsor_name:\"ABBVIE\"). Combined with AND alongside other active filters.",
                },
                "sponsorName": {
                    "type": "string",
                    "description": "Optional pharmaceutical sponsor/applicant company name filter (e.g., 'PFIZER', 'ABBVIE', 'NOVARTIS', 'ELI LILLY AND CO'). Normalized to uppercase for OpenFDA exact-match sponsor indexing.",
                },
                "brandName": {
                    "type": "string",
                    "description": "Optional drug brand/proprietary name filter (e.g., 'LIPITOR', 'OZEMPIC', 'VENCLEXTA', 'TYLENOL').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Drugs@FDA application records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s1-ipo-filings",
        method_name="fetch_sec_s1_ipo_filings",
        title="SEC EDGAR S-1 / F-1 IPO Registration Filings API",
        category="Startups & VC",
        price_per_item_usd=0.002,
        description="Live SEC EDGAR S-1, S-1/A, F-1 & 424B4 IPO registration filings with CIKs, tickers, SIC codes, states & EDGAR URLs.",
        default_input={
            "formFilter": "ALL_IPO",
            "dateRange": "90d",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_IPO", "S-1", "S-1/A", "F-1", "424B4"],
                    "description": "SEC registration or prospectus form type to retrieve: 'ALL_IPO' (S-1, S-1/A, F-1, F-1/A), 'S-1', 'S-1/A', 'F-1', or '424B4'.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC filing dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR filings (company name, ticker, or prospectus keywords such as 'biotech', 'semiconductor', or 'AI').",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-letter US state or SEC EDGAR location code filter (e.g., 'CA', 'NY', 'TX', 'MA', 'DE'). Leave empty for all jurisdictions.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized SEC EDGAR IPO filing records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="usgs-earthquakes-catastrophe",
        method_name="fetch_usgs_seismic_events",
        title="USGS Global Seismic & Catastrophe Underwriting API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official USGS FDSN GeoJSON global earthquake, tsunami advisory, ShakeMap MMI/CDI intensity & PAGER catastrophe alert feed.",
        default_input={
            "lookbackDays": 30,
            "minMagnitude": 4.5,
            "maxMagnitude": 0,
            "tsunamiOnly": False,
            "orderBy": "time",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of UTC days before run start to query (1 to 3,650 days). Used to compute starttime and endtime when explicit timestamps are not supplied.",
                },
                "minMagnitude": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Minimum earthquake magnitude threshold (0.0 to 10.0). Default 4.5 targets globally significant and insurance-relevant seismic events.",
                },
                "maxMagnitude": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Optional upper magnitude bound (0.0 to 10.0). Set to 0 to disable upper magnitude filtering.",
                },
                "alertLevel": {
                    "type": "string",
                    "enum": ["", "green", "yellow", "orange", "red"],
                    "description": "Optional USGS PAGER fatality/economic loss alert level filter ('green', 'yellow', 'orange', 'red'), or leave empty for all events.",
                },
                "tsunamiOnly": {
                    "type": "boolean",
                    "description": "When enabled, retains only seismic events flagged with a tsunami advisory/warning (tsunami=1).",
                },
                "orderBy": {
                    "type": "string",
                    "enum": ["time", "magnitude", "time-asc", "magnitude-asc"],
                    "description": "Sort order supported by the USGS FDSN Event API: newest first ('time'), largest magnitude first ('magnitude'), oldest first ('time-asc'), or smallest first ('magnitude-asc').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5000,
                    "description": "Maximum number of normalized USGS earthquake records to extract and push to the dataset (1 to 5,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="huggingface-models-spaces-intel",
        method_name="search_huggingface_hub",
        title="HuggingFace Models & AI Spaces Analytics API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official HuggingFace Hub REST API for trending AI models & Spaces with downloads, likes, pipeline/SDK tags & gating flags.",
        default_input={
            "resourceType": "models",
            "sortBy": "trendingScore",
            "minLikes": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "resourceType": {
                    "type": "string",
                    "enum": ["models", "spaces"],
                    "description": "HuggingFace Hub endpoint to query: 'models' (Model Hub repositories) or 'spaces' (hosted ML applications).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional search query passed to the HuggingFace Hub API 'search' parameter (e.g., 'deepseek', 'qwen', 'whisper', 'rag').",
                },
                "authorFilter": {
                    "type": "string",
                    "description": "Optional HuggingFace user or organization slug passed to the API 'author' parameter (e.g., 'deepseek-ai', 'meta-llama', 'Qwen', 'google').",
                },
                "pipelineTag": {
                    "type": "string",
                    "description": "Optional HuggingFace 'filter' tag: model pipeline tag (e.g., 'text-generation', 'image-text-to-text', 'feature-extraction') or Space SDK/tag (e.g., 'gradio', 'streamlit', 'docker').",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["trendingScore", "downloads", "likes", "lastModified"],
                    "description": "Metric used by the HuggingFace Hub API to sort results in descending order.",
                },
                "minLikes": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000000,
                    "description": "Minimum HuggingFace likes threshold applied cleanly after fetch (0 to 1,000,000). Set to 0 to include all matching repositories.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized HuggingFace Hub records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="osv-supply-chain-vuln-intel",
        method_name="audit_osv_package_vulns",
        title="OSV.dev Open-Source Supply Chain CVE Compliance API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official OSV.dev REST API open-source supply-chain CVEs, CVSS vectors, CWE IDs & fixed remediation versions across 7 ecosystems.",
        default_input={
            "packages": ["urllib3", "requests", "cryptography"],
            "ecosystem": "PyPI",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Packages to query in OSV.dev (e.g., 'urllib3', 'pypi:urllib3', 'npm:lodash', 'Go:golang.org/x/net', 'Maven:org.apache.logging.log4j:log4j-core'). Bare package names use the selected Default Ecosystem. Defaults to ['urllib3', 'requests', 'cryptography'] when empty.",
                },
                "ecosystem": {
                    "type": "string",
                    "enum": ["PyPI", "npm", "Go", "crates.io", "Maven", "NuGet", "RubyGems"],
                    "description": "Default OSV.dev package ecosystem applied to bare package names without an 'ecosystem:' prefix.",
                },
                "severityFilter": {
                    "type": "string",
                    "enum": ["", "CRITICAL", "HIGH", "MODERATE", "LOW"],
                    "description": "Optional advisory severity filter (CRITICAL, HIGH, MODERATE, or LOW). Leave blank to include all severities.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of deduplicated OSV advisory records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-faers-drug-events",
        method_name="scrape_openfda_faers_events",
        title="FDA FAERS Drug Adverse Events & Safety Signals",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official OpenFDA FAERS drug adverse event safety reports with suspect drugs, MedDRA reactions, seriousness flags & patient demographics.",
        default_input={
            "seriousOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FAERS adverse event reports to extract and push to the dataset (1 to 2,000).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional raw OpenFDA Lucene search clause (e.g., patient.drug.openfda.generic_name:\"SEMAGLUTIDE\" OR patient.drug.medicinalproduct:\"OZEMPIC\", or receivedate:[20250101 TO 20261231]). Combined with AND alongside active filters.",
                },
                "drugName": {
                    "type": "string",
                    "description": "Optional medicinal product name filter (e.g., 'OZEMPIC', 'HUMIRA', 'ELIQUIS', 'ASPIRIN'). Queries patient.drug.medicinalproduct:\"<val>\".",
                },
                "reactionTerm": {
                    "type": "string",
                    "description": "Optional MedDRA Preferred Term adverse reaction filter (e.g., 'Nausea', 'Headache', 'Fatigue', 'Rash'). Queries patient.reaction.reactionmeddrapt:\"<val>\".",
                },
                "countryCode": {
                    "type": "string",
                    "description": "Optional 2-letter ISO country code where the event occurred (e.g., 'US', 'GB', 'CA', 'JP', 'DE'). Normalized to uppercase for occurcountry:<VAL>.",
                },
                "seriousOnly": {
                    "type": "boolean",
                    "description": "When enabled, filters exclusively for serious adverse event reports (serious:1: death, hospitalization, life-threatening, disability, or congenital anomaly).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="npm-registry-maintainer-leads",
        method_name="scrape_npm_maintainer_leads",
        title="npm Registry Package Downloads & Maintainer Leads",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official npm Registry Search API JavaScript/TypeScript packages with maintainer emails, 30d/7d downloads, dependents, quality scores & GitHub links.",
        default_input={
            "searchQuery": "mcp",
            "minMonthlyDownloads": 1000,
            "requireEmail": True,
            "requireRepository": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "npm search query passed to the Registry Search API 'text' parameter (e.g., 'mcp', 'ai agent', 'playwright', 'cli'). Defaults to 'mcp' when all search filters are empty.",
                },
                "keywordFilter": {
                    "type": "string",
                    "description": "Optional npm package keyword filter appended as keywords:{keywordFilter} (comma or space separated for multiple keywords, e.g., 'typescript', 'ai,agent').",
                },
                "authorFilter": {
                    "type": "string",
                    "description": "Optional npm package author username filter appended as author:{authorFilter} (e.g., 'sindresorhus').",
                },
                "maintainerFilter": {
                    "type": "string",
                    "description": "Optional npm maintainer username filter appended as maintainer:{maintainerFilter} (e.g., 'pavelfeldman').",
                },
                "minMonthlyDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum 30-day npm download count required for a package to be included (0 to 1,000,000,000). Set to 0 to include low-traffic or newly published packages.",
                },
                "requireEmail": {
                    "type": "boolean",
                    "description": "When enabled, excludes packages that have zero valid non-noreply maintainer email addresses.",
                },
                "requireRepository": {
                    "type": "boolean",
                    "description": "When enabled, excludes packages that do not declare a valid normalized repository URL.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized npm package records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-10k-10q-filings",
        method_name="search_sec_10k_10q_filings",
        title="SEC EDGAR 10-K / 10-Q Public Earnings Filings",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Live SEC EDGAR 10-K, 10-Q & 20-F periodic earnings filings with CIKs, tickers, SIC codes, period-ending dates, states & EDGAR URLs.",
        default_input={
            "formFilter": "ALL_PERIODIC",
            "dateRange": "30d",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_PERIODIC", "10-K", "10-Q", "20-F"],
                    "description": "SEC periodic filing form type to retrieve: 'ALL_PERIODIC' (10-K, 10-K/A, 10-Q, 10-Q/A, 20-F), '10-K' (excluding amendments), '10-Q' (excluding amendments), or '20-F' (excluding amendments).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC filing dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR filings (company name, ticker, or risk/MD&A keywords such as 'artificial intelligence', 'tariff', 'cybersecurity', or 'going concern').",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-letter US state or SEC EDGAR location code filter (e.g., 'CA', 'NY', 'TX', 'IL', 'DE'). Leave empty for all jurisdictions.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized SEC EDGAR periodic filing records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="pubchem-pharma-compounds",
        method_name="fetch_pubchem_compounds",
        title="NIH PubChem Pharma & Chemical Properties API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official NIH PubChem PUG-REST API pharmaceutical compounds & formulas with CIDs, SMILES, InChIKeys, IUPAC names, XLogP, TPSA & Lipinski counts.",
        default_input={
            "compoundNames": [
                "semaglutide",
                "tirzepatide",
                "atorvastatin",
                "metformin",
                "imatinib",
                "lenalidomide",
                "osimertinib",
                "acetaminophen",
                "ibuprofen",
                "aspirin",
                "caffeine",
                "sildenafil",
                "apixaban",
                "rivaroxaban",
                "warfarin",
                "lisinopril",
                "amlodipine",
                "omeprazole",
                "gabapentin",
                "losartan",
            ],
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "compoundNames": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of pharmaceutical or chemical compound names to look up via NIH PubChem PUG-REST. Used when formulaQuery is empty; defaults to 20 high-value drugs when both compoundNames and formulaQuery are empty.",
                },
                "formulaQuery": {
                    "type": "string",
                    "description": "Optional case-sensitive molecular formula (e.g., 'C9H8O4' for aspirin isomers, 'C8H10N4O2' for caffeine isomers). When non-empty, runs fastformula CID discovery followed by batched property lookups.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized PubChem compound records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-13d-activist-holdings",
        method_name="scrape_sec_13d_activist_holdings",
        title="SEC 13D & 13G Activist Ownership XML Filings",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live SEC EDGAR Schedule 13D, 13D/A, 13G & 13G/A beneficial ownership XML filings with CUSIPs, reporting persons, shares, ownership % & Item 4 purpose.",
        default_input={
            "formFilter": "ALL_OWNERSHIP",
            "dateRange": "30d",
            "minPercentOwnership": 0,
            "parseXmlDetails": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_OWNERSHIP", "SCHEDULE_13D", "SCHEDULE_13G", "ACTIVIST_INITIAL_ONLY"],
                    "description": "Filter by SEC beneficial ownership schedule: 'ALL_OWNERSHIP' (13D, 13D/A, 13G, 13G/A), 'SCHEDULE_13D' (activist 13D & 13D/A), 'SCHEDULE_13G' (passive 13G & 13G/A), or 'ACTIVIST_INITIAL_ONLY' (initial Schedule 13D filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., activist fund name, issuer name, ticker, or keyword like 'board', 'merger', 'Icahn', 'Elliott'). Leave blank to stream all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-letter SEC business state or country code (e.g., 'CA', 'NY', 'TX', 'DE', 'NV') matched against filing biz_states.",
                },
                "minPercentOwnership": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Minimum reported percentOfClass threshold (0 to 100; e.g., 5 for >=5% stakes or 10 for >=10% stakes). Requires structured XML details; set to 0 to include all filings.",
                },
                "parseXmlDetails": {
                    "type": "boolean",
                    "description": "When enabled, fetches and parses each filing's structured EDGAR XML document to extract CUSIP, reportingPersons, aggregateShares, percentOfClass, eventDate, and Item 4 transactionPurpose.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Schedule 13D/13G stake records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="crates-io-rust-ecosystem",
        method_name="scrape_crates_io_rust",
        title="Crates.io Rust Packages & Maintainer Leads",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official Crates.io Registry API Rust packages with download trends, version metadata, repository/docs URLs & GitHub maintainer/team ownership.",
        default_input={
            "searchQuery": "ai",
            "sortBy": "recent-downloads",
            "minDownloads": 1000,
            "excludeYanked": True,
            "includeOwners": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Keyword or crate name query passed to Crates.io search (e.g., 'ai', 'serde', 'tokio', 'mcp'). Leave empty to browse all crates by the selected sort order.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["recent-downloads", "downloads", "recent-updates", "new", "relevance"],
                    "description": "Crates.io sort order for search results.",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000000000,
                    "description": "Minimum total all-time downloads required to include a crate in the dataset (0 to 10,000,000,000).",
                },
                "excludeYanked": {
                    "type": "boolean",
                    "description": "When enabled, excludes crates whose latest state is yanked.",
                },
                "includeOwners": {
                    "type": "boolean",
                    "description": "When enabled, fetches /api/v1/crates/{crate_id}/owners sequentially at <=1 req/sec to enrich ownerLogins, ownerNames, ownerGithubUrls, and ownerTeams.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized Crates.io records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="ror-research-org-graph",
        method_name="search_ror_organizations",
        title="ROR Research Organization & Lab Entity Graph",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official Research Organization Registry (ROR) v2 API R&D companies, universities, labs & funders with parent/child entity graphs, domains, FundRef, ISNI & Wikidata IDs.",
        default_input={
            "orgType": "company",
            "countryCode": "US",
            "statusFilter": "active",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "orgType": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "company",
                        "education",
                        "healthcare",
                        "funder",
                        "government",
                        "facility",
                        "nonprofit",
                        "archive",
                        "other",
                    ],
                    "description": "ROR v2 organization category filter ('ALL' disables type filtering; default 'company' targets commercial R&D entities).",
                },
                "countryCode": {
                    "type": "string",
                    "description": "Optional 2-letter ISO country code filtering headquarters location (e.g., 'US', 'DE', 'GB', 'JP'). Leave empty to query all countries.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional ROR v2 keyword search string (e.g., 'biotech', 'stanford', 'oncology'). Leave empty to browse by organization type and country.",
                },
                "statusFilter": {
                    "type": "string",
                    "enum": ["active", "inactive", "withdrawn", "ALL"],
                    "description": "Filter organizations by ROR lifecycle status ('active', 'inactive', 'withdrawn', or 'ALL').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized ROR organization records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-def14a-proxy-comp",
        method_name="search_sec_def14a_proxies",
        title="SEC DEF 14A Proxy Governance & Executive Filings",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Live SEC EDGAR DEF 14A, DEFM14A merger & DFAN14A contested activist proxy filings with CIKs, tickers, SIC codes, states & EDGAR URLs.",
        default_input={
            "formFilter": "ALL_PROXY",
            "dateRange": "90d",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": [
                        "ALL_PROXY",
                        "DEF_14A",
                        "DEFM14A_MERGER",
                        "CONTESTED_ACTIVIST_DFAN14A",
                        "PRE_14A",
                    ],
                    "description": "SEC proxy form type to retrieve: 'ALL_PROXY' (DEF 14A, DEFM14A, PRE 14A, DFAN14A), 'DEF_14A' (exact DEF 14A excluding DEFA14A), 'DEFM14A_MERGER' (M&A merger shareholder votes), 'CONTESTED_ACTIVIST_DFAN14A' (activist proxy fights), or 'PRE_14A' (preliminary proxy statements).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped strictly to SEC EFTS custom startdt/enddt dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR proxy filings (e.g., 'say on pay', 'chief executive officer', 'merger', 'AI governance', or company name/ticker).",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional uppercase 2-letter US state or SEC EDGAR location code filter matched against biz_states (e.g., 'CA', 'NY', 'TX', 'MA', 'DE'). Leave empty for all jurisdictions.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized SEC EDGAR proxy filing records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="dockerhub-container-intel",
        method_name="search_dockerhub_containers",
        title="Docker Hub Container Pulls & DevTool Adoption API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official Docker Hub Registry v2 API container repositories with exact pull counts, stars, official/automated flags, collaborators & timestamps.",
        default_input={
            "searchQuery": "vllm",
            "minPullCount": 100,
            "officialOnly": False,
            "automatedOnly": False,
            "enrichDetails": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Keyword or repository query passed to Docker Hub Registry v2 search (e.g., 'vllm', 'redis', 'postgres', 'ollama', 'mcp').",
                },
                "minPullCount": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum total pull count required to include a repository in the dataset (0 to 100,000,000,000). Set to 0 to include repositories of all pull volumes.",
                },
                "officialOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only Docker Official Images (is_official = true, canonical library namespace).",
                },
                "automatedOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only repositories flagged as automated builds (is_automated = true).",
                },
                "enrichDetails": {
                    "type": "boolean",
                    "description": "When enabled, fetches /v2/repositories/{namespace}/{name} with bounded concurrency (Semaphore(4), <= 4 req/sec) to enrich exact pullCount, starCount, full description, statusDescription, collaboratorCount, lastUpdated, and dateRegistered.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Docker Hub repository records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nuget-dotnet-packages",
        method_name="search_nuget_packages",
        title="NuGet .NET Package Downloads, Owners & CVE Audit API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official NuGet V3 Azure Search API .NET packages with download totals, verified owners, package types (DotnetTool/McpServer) & CVE/GHSA advisories.",
        default_input={
            "searchQuery": "mcp",
            "includePrerelease": False,
            "minDownloads": 100,
            "verifiedOnly": False,
            "vulnerableOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "NuGet search query string (e.g., 'mcp', 'Newtonsoft.Json', 'EntityFrameworkCore', 'tags:opentelemetry'). Leave empty to browse all NuGet packages ordered by search relevance and popularity.",
                },
                "packageType": {
                    "type": "string",
                    "description": "Optional NuGet V3 packageType filter (e.g., 'Dependency', 'DotnetTool', 'McpServer', 'Template'). Leave empty to include all package types.",
                },
                "includePrerelease": {
                    "type": "boolean",
                    "description": "When enabled, sets prerelease=true so preview, alpha, beta, and release-candidate NuGet package versions are included in results.",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Post-filter minimum cumulative totalDownloads required for a package to be pushed to the dataset (0 to 100,000,000,000).",
                },
                "verifiedOnly": {
                    "type": "boolean",
                    "description": "When enabled, only returns packages with verified=true (reserved NuGet ID prefixes verified by NuGet.org).",
                },
                "vulnerableOnly": {
                    "type": "boolean",
                    "description": "When enabled, only returns packages whose latest matched version has one or more known security vulnerability advisories.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized NuGet package records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nhtsa-vehicle-recalls",
        method_name="fetch_nhtsa_vehicle_recalls",
        title="NHTSA Vehicle Recalls & Safety Complaints API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US DOT NHTSA v1 vehicle safety recalls, owner complaints, component defects, remedies, crash/fire/injury counts & OTA update flags.",
        default_input={
            "dataType": "RECALLS",
            "makes": ["TESLA", "FORD", "TOYOTA"],
            "modelYears": [2024, 2023],
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataType": {
                    "type": "string",
                    "enum": ["RECALLS", "COMPLAINTS", "BOTH"],
                    "description": "NHTSA safety data to extract: 'RECALLS' (official NHTSA recall campaigns), 'COMPLAINTS' (owner safety complaints & ODI reports), or 'BOTH' (interleaved recalls and complaints).",
                },
                "makes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of vehicle manufacturer makes to query (e.g., 'TESLA', 'FORD', 'TOYOTA', 'HONDA').",
                },
                "models": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of vehicle models to query for each make/year (e.g., 'MODEL 3', 'CYBERTRUCK', 'BRONCO SPORT'). Leave empty ([]) to auto-discover models from NHTSA per make and model year.",
                },
                "modelYears": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "List of vehicle model years to inspect (e.g., [2024, 2023]).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of deduplicated NHTSA safety recall/complaint records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="wikimedia-brand-attention",
        method_name="fetch_wikimedia_brand_attention",
        title="Wikipedia Brand & Quant Ticker Attention Signal API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Wikimedia REST v1 Wikipedia pageview attention signals, 7d-vs-7d momentum percentages, daily time-series, Wikidata QIDs & top trending pages.",
        default_input={
            "mode": "WATCHLIST",
            "articles": [
                "Nvidia",
                "OpenAI",
                "Anthropic",
                "Apple Inc.",
                "Microsoft",
                "Eli Lilly and Company",
                "Novo Nordisk",
                "Palantir Technologies",
                "Tesla, Inc.",
                "Alphabet Inc.",
                "Amazon (company)",
                "Meta Platforms",
                "Taiwan Semiconductor Manufacturing Company",
                "Broadcom",
                "AMD",
                "SpaceX",
                "Stripe, Inc.",
                "Databricks",
                "Cloudflare",
                "Snowflake Inc.",
            ],
            "project": "en.wikipedia",
            "lookbackDays": 14,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "mode": {
                    "type": "string",
                    "enum": ["WATCHLIST", "TOP_TRENDING"],
                    "description": "Choose 'WATCHLIST' to compute daily pageview time-series and momentum metrics for a custom list of brands/entities, or 'TOP_TRENDING' to extract the most-viewed Wikipedia pages for the latest finalized UTC day.",
                },
                "articles": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Wikipedia article titles or brand/company names to track in 'WATCHLIST' mode. Canonical titles and casing (e.g., 'NVIDIA' -> 'Nvidia') are resolved automatically via Wikipedia Page Summary.",
                },
                "project": {
                    "type": "string",
                    "description": "Target Wikimedia project domain without protocol (e.g., 'en.wikipedia', 'de.wikipedia', 'ja.wikipedia', 'fr.wikipedia').",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 2,
                    "maximum": 90,
                    "description": "Number of finalized UTC days (ending yesterday UTC) to include in each 'WATCHLIST' daily pageview time-series and momentum calculation (2 to 90).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized Wikipedia attention records to emit to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="rubygems-maintainer-leads",
        method_name="scrape_rubygems_maintainers",
        title="RubyGems Packages, MFA Security & Maintainer API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official RubyGems.org REST v1 Ruby packages with download counts, MFA enforcement posture, source repositories & verified maintainer handles.",
        default_input={
            "searchQuery": "stripe",
            "minDownloads": 1000,
            "includeOwners": True,
            "requireSourceRepo": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Keyword or gem name to search on RubyGems.org (e.g., 'stripe', 'rails', 'oauth', 'graphql').",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum cumulative RubyGems download count required to retain a package record (0 to 100,000,000,000). Set to 0 to include all packages.",
                },
                "includeOwners": {
                    "type": "boolean",
                    "description": "When enabled, fetches /api/v1/gems/{name}/owners.json with bounded concurrency and rate limiting to populate ownerHandles and ownerCount.",
                },
                "requireSourceRepo": {
                    "type": "boolean",
                    "description": "When enabled, excludes gems that lack a valid normalized sourceCodeUrl (e.g., GitHub, GitLab, or Bitbucket repository link).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized RubyGems package records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="pypistats-python-downloads",
        method_name="scrape_pypi_package_stats",
        title="PyPI Python Package Downloads & Maintainers API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official PyPI JSON API and PyPIStats REST API Python packages with 30d/7d/1d download velocity, licenses, release dates, author emails & repository links.",
        default_input={
            "packages": [
                "fastapi",
                "pydantic",
                "httpx",
                "openai",
                "anthropic",
                "langchain",
                "pytest",
                "pandas",
                "numpy",
                "scikit-learn",
                "torch",
                "transformers",
                "requests",
                "beautifulsoup4",
                "lxml",
                "sqlalchemy",
                "celery",
                "uvicorn",
                "ruff",
                "mypy",
                "playwright",
                "apify-client",
                "boto3",
                "polars",
                "duckdb",
            ],
            "minMonthlyDownloads": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of PyPI package names to query (normalized per PEP 503). Defaults to 25 popular Python AI, data, and developer tooling packages when omitted or empty.",
                },
                "minMonthlyDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum trailing 30-day download count required for a package to be included (0 to 100,000,000,000). Set to 0 to include packages regardless of download volume or PyPIStats availability.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized PyPI package analytics records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-protocols-tvl",
        method_name="fetch_defillama_protocols",
        title="DefiLlama DeFi Protocols TVL, Chains & Audits API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Protocols REST API across 9,000+ DeFi protocols with TVL USD, 1h/1d/7d changes, market cap, chains, audit counts & links.",
        default_input={
            "sortBy": "TVL_DESC",
            "minTvlUsd": 1000000,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["TVL_DESC", "CHANGE_7D_DESC", "CHANGE_1D_DESC"],
                    "description": "Sort protocols descending by Total Value Locked (USD), 7-day percentage TVL change, or 24-hour percentage TVL change.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matching protocol name, slug, symbol, category, or description (e.g., 'Aave', 'Uniswap', 'Lido', 'EigenLayer').",
                },
                "category": {
                    "type": "string",
                    "description": "Optional case-insensitive category filter (e.g., 'Lending', 'Dexs', 'Liquid Staking', 'Restaking', 'Bridge', 'CEX', 'RWA').",
                },
                "chain": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain name filter matching primaryChain or chains (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base', 'Binance', 'Polygon').",
                },
                "minTvlUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum Total Value Locked in USD (default: 1000000 for $1M+ protocols). Set to 0 to include protocols of all TVL sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized DefiLlama protocol records to push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nasa-eonet-natural-hazards",
        method_name="fetch_nasa_eonet_hazards",
        title="NASA EONET Live Wildfires, Cyclones & Hazard API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official NASA EONET v3 API global wildfires, severe storms, cyclones, volcanoes, floods, landslides & sea/lake ice hazards with GeoJSON coordinates & observation history.",
        default_input={
            "status": "open",
            "category": "ALL",
            "days": 180,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "status": {
                    "type": "string",
                    "enum": ["open", "closed", "all"],
                    "description": "Filter NASA EONET events by lifecycle status: 'open' (currently active hazards), 'closed' (resolved historical events), or 'all'.",
                },
                "category": {
                    "type": "string",
                    "enum": ["ALL", "wildfires", "severeStorms", "volcanoes", "floods", "landslides", "seaLakeIce"],
                    "description": "NASA EONET hazard category filter. Select 'ALL' to include all hazard categories, or target a specific hazard category.",
                },
                "days": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Limit events to the trailing N days (1 to 3,650 days). Default 180 returns active global wildfires, tropical cyclones, and volcanic activity.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter applied to event titles (e.g., 'Wildfire', 'Cyclone', 'Volcano', 'Arizona').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized NASA EONET hazard events to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="dexscreener-token-pools",
        method_name="search_dexscreener_pools",
        title="DexScreener Live DEX Liquidity, Volume & Token API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DexScreener REST API live DEX token pools & boosted tokens with USD liquidity, 24h volume, buys/sells, price changes & FDV across 50+ chains.",
        default_input={
            "mode": "SEARCH",
            "searchQuery": "SOL USDC",
            "minLiquidityUsd": 1000,
            "minVolume24hUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "mode": {
                    "type": "string",
                    "enum": ["SEARCH", "BOOSTED_TOP"],
                    "description": "DexScreener endpoint mode: 'SEARCH' queries DEX pools by token symbol, pair, or address; 'BOOSTED_TOP' fetches top boosted tokens and resolves their live pools.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Token symbol, pair, or contract address query used in 'SEARCH' mode (e.g., 'SOL USDC', 'WETH USDC', or comma-separated queries like 'SOL USDC, WETH USDC').",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional DexScreener chain ID filter (e.g., 'solana', 'base', 'ethereum', 'arbitrum', 'bsc'). Leave empty to include all chains.",
                },
                "minLiquidityUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum pool liquidity in USD (0 to 100,000,000,000). Set to 0 to include pools of any liquidity tier.",
                },
                "minVolume24hUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum 24-hour trading volume in USD (0 to 100,000,000,000). Set to 0 to include all volume tiers.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized DEX pool records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="imf-weo-macro-forecasts",
        method_name="fetch_imf_weo_forecasts",
        title="IMF World Economic Outlook Macro Forecasts API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official IMF DataMapper REST API World Economic Outlook (WEO) country & regional macro forecasts across GDP growth, CPI inflation, debt, unemployment & current account.",
        default_input={
            "indicatorCode": "NGDP_RPCH",
            "startYear": 2024,
            "endYear": 2029,
            "includeAggregates": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "indicatorCode": {
                    "type": "string",
                    "enum": [
                        "NGDP_RPCH",
                        "PCPIPCH",
                        "NGDPD",
                        "NGDPDPC",
                        "GGXWDG_NGDP",
                        "LUR",
                        "BCA_NGDPD",
                    ],
                    "description": "Official IMF World Economic Outlook indicator code to extract from the IMF DataMapper API.",
                },
                "countryCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of 3-letter ISO country codes (e.g., USA, CHN, DEU, JPN, IND, GBR, VNM). Leave empty ([]) to extract all available sovereign countries (or include regional aggregates when includeAggregates is enabled).",
                },
                "startYear": {
                    "type": "integer",
                    "minimum": 1980,
                    "maximum": 2035,
                    "description": "First calendar year (inclusive) to include in each country's forecast time series (1980 to 2035).",
                },
                "endYear": {
                    "type": "integer",
                    "minimum": 1980,
                    "maximum": 2035,
                    "description": "Last calendar year (inclusive) to include in each country's forecast time series (1980 to 2035).",
                },
                "includeAggregates": {
                    "type": "boolean",
                    "description": "When enabled, includes IMF regional and analytical group aggregates (e.g., WEOWORLD, EURO, ADVEC, AFQ) alongside sovereign countries. When disabled, returns only sovereign countries.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized IMF WEO forecast records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="hackernews-yc-hiring-launches",
        method_name="scrape_hackernews_hiring_launches",
        title="Hacker News Who's Hiring & Show HN Startup Leads",
        category="Jobs & Recruiting",
        price_per_item_usd=0.002,
        description="Official Hacker News Algolia Search API v1 Ask HN: Who is hiring? startup job postings & Show HN launches with company names, roles, locations, remote flags, salaries, emails & URLs.",
        default_input={
            "mode": "WHO_IS_HIRING",
            "remoteOnly": False,
            "minPoints": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "mode": {
                    "type": "string",
                    "enum": ["WHO_IS_HIRING", "SHOW_HN"],
                    "description": "Hacker News data stream to extract: 'WHO_IS_HIRING' (latest monthly Ask HN: Who is hiring? top-level company job postings) or 'SHOW_HN' (recent Show HN startup and product launches).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword, technology stack, role, or location filter passed directly to the Hacker News Algolia API (e.g., 'Python', 'AI', 'Remote', 'San Francisco'). Leave empty to fetch all posts.",
                },
                "remoteOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only posts where remote work is mentioned (isRemote = true).",
                },
                "minPoints": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000,
                    "description": "Minimum Hacker News upvote points required in SHOW_HN mode (0 to 10,000). Set to 0 to include all Show HN launches.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Hacker News hiring or launch records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-form-c-crowdfunding",
        method_name="scrape_sec_form_c_crowdfunding",
        title="SEC Form C Startup Crowdfunding & Financials XML",
        category="Startups & VC",
        price_per_item_usd=0.0035,
        description="Live SEC EDGAR Form C, C/A, C-U & C-AR Reg CF startup crowdfunding XML filings with target/max offerings, funding portals, revenue, cash, net income, employees & CEO signers.",
        default_input={
            "formFilter": "ALL_CROWDFUNDING",
            "dateRange": "90d",
            "parseXmlDetails": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": [
                        "ALL_CROWDFUNDING",
                        "FORM_C_INITIAL",
                        "FORM_C_PROGRESS",
                        "FORM_C_ANNUAL",
                    ],
                    "description": "Regulation Crowdfunding form filter: 'ALL_CROWDFUNDING' (C, C/A, C-U, C-AR), 'FORM_C_INITIAL' (initial Form C offerings only), 'FORM_C_PROGRESS' (Form C-U progress updates), or 'FORM_C_ANNUAL' (Form C-AR annual reports).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form C filing dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., startup name, funding portal such as 'Wefunder' or 'StartEngine', or sector keyword like 'robotics' or 'biotech'). Leave blank to stream all recent filings.",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-character SEC issuer state or country code (e.g., 'CA', 'NY', 'TX', 'DE').",
                },
                "parseXmlDetails": {
                    "type": "boolean",
                    "description": "Fetch and parse each filing's primary_doc.xml from SEC EDGAR Archives for target/max offering amounts, intermediary portal, security type, revenue, cash, net income, employees, website, and CEO signer. Disable for faster EFTS-only metadata mode.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form C crowdfunding records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-device-510k",
        method_name="search_openfda_device_510k",
        title="FDA 510(k) Medical Device Clearances & Applicant API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official OpenFDA Medical Device 510(k) premarket clearances with K-numbers, applicants, contacts, product codes, advisory panels, decision dates & CDRH PMN links.",
        default_input={
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA 510(k) device clearance records to extract and push to the dataset (1 to 2,000).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional device name or applicant keyword (e.g., 'ai', 'surgical', 'imaging') or raw openFDA Lucene syntax when a field colon is present (e.g., 'product_code:QAS' or 'device_name:\"MRI\" AND decision_code:SESE'). Leave empty for latest clearances.",
                },
                "advisoryCommittee": {
                    "type": "string",
                    "description": "Optional 2-letter FDA advisory committee panel code (e.g., 'RA' for Radiology, 'CV' for Cardiovascular, 'SU' for General & Plastic Surgery, 'OR' for Orthopedic).",
                },
                "countryCode": {
                    "type": "string",
                    "description": "Optional 2-letter ISO applicant country code (e.g., 'US', 'DE', 'JP', 'GB', 'CN').",
                },
            }
        ),
    ),
    ActorSpec(
        slug="geckoterminal-dex-pools",
        method_name="fetch_geckoterminal_dex_pools",
        title="GeckoTerminal Multi-Chain DEX Trending Pools API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official GeckoTerminal REST API v2 trending, top liquidity & newly created on-chain DEX pools across Solana, Ethereum, Base, Arbitrum, BSC, Polygon, Avalanche, Sui & TON.",
        default_input={
            "mode": "TRENDING",
            "network": "ALL",
            "minLiquidityUsd": 1000,
            "minVolume24hUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "mode": {
                    "type": "string",
                    "enum": ["TRENDING", "TOP_POOLS", "NEW_POOLS"],
                    "description": "GeckoTerminal API v2 pool endpoint mode: 'TRENDING' fetches trending DEX pools, 'TOP_POOLS' extracts top liquidity/volume pools, and 'NEW_POOLS' captures newly created on-chain pools.",
                },
                "network": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "solana",
                        "eth",
                        "base",
                        "arbitrum",
                        "bsc",
                        "polygon_pos",
                        "avax",
                        "sui-network",
                        "ton",
                    ],
                    "description": "Target GeckoTerminal blockchain network slug or 'ALL' to query cross-network trending/new pools (and Solana, Ethereum, Base for TOP_POOLS).",
                },
                "minLiquidityUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum pool reserve liquidity in USD (0 to 100,000,000,000). Set to 0 to include newly launched pools of any liquidity tier.",
                },
                "minVolume24hUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum 24-hour trading volume in USD (0 to 100,000,000,000). Set to 0 to include all volume tiers.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized GeckoTerminal DEX pool records to extract and push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="kraken-spot-markets",
        method_name="fetch_kraken_spot_markets",
        title="Kraken Pro Spot Orderbook, VWAP & Volume API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Kraken Spot Public REST API trading pairs, top-of-book bid/ask spreads in bps, 24h OHLCV, VWAP, trade counts, max margin leverage & tick sizes.",
        default_input={
            "quoteCurrency": "USD",
            "onlineOnly": True,
            "sortBy": "TRADES_24H_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "quoteCurrency": {
                    "type": "string",
                    "enum": ["USD", "EUR", "USDC", "USDT", "BTC", "ALL"],
                    "description": "Filter spot pairs by quote currency ('USD', 'EUR', 'USDC', 'USDT', 'BTC'), or select 'ALL' to include all Kraken quote currencies.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive filter matched against Kraken pairKey, wsname, altname, baseAsset, or quoteAsset (e.g., 'BTC', 'XBT/USD', 'SOL', 'ETH').",
                },
                "onlineOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only actively trading spot pairs (status == 'online'). Disable to include cancel_only, post_only, or maintenance pairs.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["TRADES_24H_DESC", "VOLUME_24H_DESC", "PAIR_ASC"],
                    "description": "Sort extracted spot markets by 24h trade count descending, estimated 24h quote volume descending, or pair symbol ascending.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized Kraken spot market records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="orcid-research-scholars",
        method_name="search_orcid_scholars",
        title="ORCID Biotech & Academic Principal Investigators API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official ORCID Public API v3.0 Expanded Search academic researchers, ORCID iDs, public emails, alternate names & institutional affiliations.",
        default_input={
            "searchQuery": "crispr",
            "requireAffiliation": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "ORCID Solr search query supporting keywords, research topics, author names, and boolean expressions (e.g., 'crispr', 'machine learning', 'protein folding', or 'crispr OR cas9').",
                },
                "affiliationFilter": {
                    "type": "string",
                    "description": "Optional institution or organization name appended to the Solr query as AND affiliation-org-name:\"...\" (e.g., 'Stanford', 'MIT', 'Harvard University', 'Oxford').",
                },
                "requireAffiliation": {
                    "type": "boolean",
                    "description": "When enabled, post-filters extracted records to keep only researchers with at least one recorded institutional affiliation (institutionCount > 0).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized ORCID researcher records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="zenodo-open-research",
        method_name="search_zenodo_research",
        title="CERN Zenodo Open AI Datasets, Software & DOIs API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official CERN Zenodo REST API open AI datasets, software artifacts, publications, DOIs, creator ORCIDs, affiliations, file sizes & download/view metrics.",
        default_input={
            "searchQuery": "llm benchmark",
            "resourceType": "ALL",
            "accessRight": "ALL",
            "sortBy": "bestmatch",
            "minDownloads": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Zenodo full-text or Lucene query string (e.g., 'llm benchmark', 'genomics dataset', 'title:\"RAG\"'). Leave empty to browse all matching records by sort order.",
                },
                "resourceType": {
                    "type": "string",
                    "enum": ["ALL", "dataset", "software", "publication"],
                    "description": "Filter by Zenodo resource type: 'ALL', 'dataset', 'software', or 'publication'.",
                },
                "accessRight": {
                    "type": "string",
                    "enum": ["ALL", "open", "restricted"],
                    "description": "Filter by Zenodo access status: 'ALL', 'open', or 'restricted'.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["bestmatch", "mostrecent"],
                    "description": "Zenodo API result sort order: 'bestmatch' (relevance) or 'mostrecent' (newest first).",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000,
                    "description": "Minimum total Zenodo file downloads required to include a record (0 to 100,000,000). Set to 0 to include all records.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Zenodo research records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="deps-dev-openssf-intel",
        method_name="inspect_deps_dev_openssf",
        title="deps.dev OpenSSF Scorecard & Supply-Chain Risk Intel API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.003,
        description="Official Google Open Source Insights (deps.dev API v3) package risk intel across PyPI, npm, Cargo, Go, Maven & NuGet with OpenSSF Scorecard, OSS-Fuzz, SLSA attestations, advisories, GitHub stars & dependency counts.",
        default_input={
            "ecosystem": "PYPI",
            "packages": [
                "fastapi",
                "pydantic",
                "httpx",
                "requests",
                "urllib3",
                "cryptography",
                "openai",
                "anthropic",
                "pytest",
                "numpy",
                "pandas",
                "torch",
                "sqlalchemy",
                "uvicorn",
                "aiohttp",
                "celery",
                "ruff",
                "mypy",
                "beautifulsoup4",
                "lxml",
                "boto3",
                "flask",
            ],
            "includeDependencies": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "ecosystem": {
                    "type": "string",
                    "enum": ["PYPI", "NPM", "CARGO", "GO", "MAVEN", "NUGET"],
                    "description": "Target open-source package ecosystem supported by deps.dev v3: PYPI, NPM, CARGO, GO, MAVEN, or NUGET.",
                },
                "packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Package names to inspect in the selected ecosystem (e.g., 'fastapi' for PYPI, '@actions/core' for NPM, 'github.com/gin-gonic/gin' for GO, 'org.apache.logging.log4j:log4j-core' for MAVEN).",
                },
                "includeDependencies": {
                    "type": "boolean",
                    "description": "When enabled, fetches the deps.dev :dependencies graph for each package's default version to compute directDependenciesCount and totalDependenciesCount.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized package risk records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-food-enforcement",
        method_name="search_openfda_food_recalls",
        title="OpenFDA Food Recalls & Enforcement API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Food Enforcement Recall API with hazard classifications (Class I/II/III), status, recalling firms, distribution patterns, reasons for recall, ISO dates & IRES links.",
        default_input={
            "classification": "ALL",
            "status": "ALL",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "classification": {
                    "type": "string",
                    "enum": ["ALL", "Class I", "Class II", "Class III"],
                    "description": "Filter by FDA recall hazard classification (Class I, Class II, Class III) or select 'ALL' to include every classification.",
                },
                "status": {
                    "type": "string",
                    "enum": ["ALL", "Ongoing", "Completed", "Terminated"],
                    "description": "Filter by FDA food recall enforcement status ('Ongoing', 'Completed', 'Terminated') or select 'ALL' to include every status.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional food recall keyword/phrase (e.g., 'listeria', 'salmonella', 'undeclared peanut') or raw openFDA Lucene syntax when a field colon is present (e.g., 'recalling_firm:\"Trader Joe\" AND distribution_pattern:CA').",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-letter US state or territory postal code filter (e.g., 'CA', 'NY', 'TX', 'IL').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA food enforcement recall records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nws-active-weather-alerts",
        method_name="fetch_nws_weather_alerts",
        title="NOAA NWS Active Weather Alerts & Warnings API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US National Weather Service (NOAA/NWS) active alerts GeoJSON API for real-time watches, warnings & advisories with severity, certainty, UGC geocodes & affected zones.",
        default_input={
            "severity": "ALL",
            "certainty": "ALL",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "severity": {
                    "type": "string",
                    "enum": ["ALL", "Extreme", "Severe", "Moderate", "Minor"],
                    "description": "Filter active NWS alerts by severity level ('ALL', 'Extreme', 'Severe', 'Moderate', 'Minor'). Keep 'ALL' to return all active US weather alerts.",
                },
                "certainty": {
                    "type": "string",
                    "enum": ["ALL", "Observed", "Likely", "Possible"],
                    "description": "Filter active NWS alerts by forecast certainty ('ALL', 'Observed', 'Likely', 'Possible').",
                },
                "stateCode": {
                    "type": "string",
                    "description": "Optional 2-letter US state, territory, or NWS marine zone code (e.g., 'TX', 'CA', 'FL', 'AK', 'PZ'). Leave blank for nationwide active alerts.",
                },
                "eventFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring or comma-separated filter applied to alert event names (e.g., 'Tornado Warning', 'Flood', 'Gale Warning').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized NWS weather alert records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="coinbase-spot-market",
        method_name="fetch_coinbase_spot_markets",
        title="Coinbase Spot Market Data & Volume API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Coinbase Exchange REST API live spot market pairs, 24h OHLC prices, percentage changes, 24h/30d spot & RFQ volumes and USD-normalized liquidity.",
        default_input={
            "quoteCurrency": "USD",
            "activeOnly": True,
            "minVolume30dUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "quoteCurrency": {
                    "type": "string",
                    "enum": ["USD", "USDC", "EUR", "BTC", "ALL"],
                    "description": "Filter spot markets by quote currency ('USD', 'USDC', 'EUR', 'BTC'), or select 'ALL' to include all Coinbase Exchange quote markets.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive filter matched against product ID, base currency, or display name (e.g., 'BTC', 'SOL-USD', 'ETH'). Leave empty to rank top liquid pairs.",
                },
                "activeOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only actively trading spot pairs (status='online' and trading_disabled=false). Disable to include delisted or halted pairs.",
                },
                "minVolume30dUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000000,
                    "description": "Minimum 30-day spot trading volume in USD (e.g., 10000000 for $10M+ 30d volume). Set to 0 to include markets of any volume.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized Coinbase spot market records to extract and push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="aviationweather-metar-ops",
        method_name="fetch_aviation_metar_weather",
        title="Aviation Weather METAR Airport Ops & Flight Categories API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US NOAA/NWS Aviation Weather Center API live airport METAR reports, VFR/MVFR/IFR/LIFR flight categories, wind, visibility, pressure, cloud cover & raw METAR strings.",
        default_input={
            "airportCodes": [
                "KJFK",
                "KLAX",
                "KORD",
                "KATL",
                "KDFW",
                "KDEN",
                "KSFO",
                "KSEA",
                "KMIA",
                "KBOS",
                "KIAH",
                "KEWR",
                "KLAS",
                "KPHX",
                "KMEM",
                "KSDF",
                "PANC",
                "CYYZ",
                "EGLL",
                "LFPG",
                "EDDF",
                "EHAM",
                "OMDB",
                "VHHH",
                "RJTT",
            ],
            "flightCategoryFilter": "ALL",
            "hoursBack": 3,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "airportCodes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of 3-4 character ICAO/station codes (e.g., 'KJFK', 'EGLL', 'OMDB'). Automatically batched in chunks of up to 50 stations. Clear this list to use the geographic bounding box (bbox) instead.",
                },
                "bbox": {
                    "type": "string",
                    "description": "Optional geographic bounding box formatted as 'minLat,minLon,maxLat,maxLon' (e.g., '24,-125,50,-66' for US CONUS). Used when Airport ICAO Codes is explicitly empty.",
                },
                "flightCategoryFilter": {
                    "type": "string",
                    "enum": ["ALL", "VFR", "MVFR", "IFR_OR_WORSE"],
                    "description": "Filter stations after keeping the latest METAR per airport: ALL, VFR, MVFR, or IFR_OR_WORSE (matches IFR and LIFR low-visibility disruptions).",
                },
                "hoursBack": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 24,
                    "description": "Hours back to query the Aviation Weather METAR archive (1 to 24). Deduplicated to keep only the freshest observation per airport.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of unique airport METAR records to push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-form-144-insider-sales",
        method_name="scrape_sec_form_144_sales",
        title="SEC Form 144 Insider Planned Sales API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Form 144 & 144/A notices of proposed insider stock sales via EFTS search and primary_doc.xml parsing with seller, broker, shares, market value USD & % outstanding.",
        default_input={
            "formFilter": "ALL_144",
            "dateRange": "30d",
            "minMarketValueUsd": 0,
            "parseXmlDetails": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_144", "INITIAL_144_ONLY"],
                    "description": "Filter by SEC Form 144 filing type: 'ALL_144' (initial Form 144 & 144/A amendments) or 'INITIAL_144_ONLY' (initial Form 144 planned sale notices only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., broker name like 'Morgan Stanley', issuer name, ticker, or executive seller name). Leave blank to stream all recent Form 144 filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-letter SEC business state or country code (e.g., 'CA', 'NY', 'TX', 'MA') matched against filing biz_states.",
                },
                "minMarketValueUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum aggregate market value in USD of the planned sale (e.g., 1000000 for $1M+ insider sales). Requires structured XML details; set to 0 to include all filings.",
                },
                "parseXmlDetails": {
                    "type": "boolean",
                    "description": "When enabled, fetches and parses each filing's structured EDGAR XML document to extract sellerName, relationshipToIssuer, brokerName, exchangeName, sharesToBeSold, aggregateMarketValueUsd, sharesOutstanding, pctOfOutstanding, and approxSaleDate.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 144 planned insider sale records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="frankfurter-ecb-fx-rates",
        method_name="fetch_frankfurter_ecb_fx",
        title="Frankfurter ECB Foreign Exchange Rates & Analytics API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official European Central Bank (ECB) foreign exchange reference rates via Frankfurter v1 REST API with daily time series, period % change, high/low bounds & range volatility analytics.",
        default_input={
            "baseCurrency": "USD",
            "lookbackDays": 30,
            "sortBy": "CODE_ASC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "baseCurrency": {
                    "type": "string",
                    "description": "3-letter ISO 4217 base currency code supported by the ECB / Frankfurter API (e.g., 'USD', 'EUR', 'GBP', 'JPY').",
                },
                "targetCurrencies": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of 3-letter ISO 4217 target currency codes (e.g., ['EUR', 'GBP', 'JPY']). Leave empty to extract all available ECB quote currencies.",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 2,
                    "maximum": 3650,
                    "description": "Number of calendar days ending today (UTC) to retrieve daily ECB reference rates and compute period change and range volatility (2 to 3,650 days).",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["CODE_ASC", "CHANGE_ABS_DESC", "VOLATILITY_DESC"],
                    "description": "Sort extracted currency pairs by currency code alphabetically, largest absolute period % change, or highest period range volatility %.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized ECB currency pair analytics records to push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="apple-podcasts-top-charts",
        method_name="fetch_apple_podcasts_charts",
        title="Apple Podcasts Top Charts & RSS Feed Extractor",
        category="Creator & Media",
        price_per_item_usd=0.002,
        description="Live Apple Podcasts Top Charts by country and genre, batch-enriched via official iTunes Lookup API with direct RSS feed URLs, episode counts, latest episode dates, advisory ratings & artwork.",
        default_input={
            "country": "us",
            "enrichFeeds": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "country": {
                    "type": "string",
                    "description": "Two-letter ISO 3166-1 alpha-2 country code for the Apple Podcasts chart (e.g., 'us', 'gb', 'ca', 'au', 'de', 'jp').",
                },
                "genreFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against Apple chart genres (e.g., 'Business', 'Technology', 'News', 'Comedy', 'True Crime'). Leave blank for all genres.",
                },
                "enrichFeeds": {
                    "type": "boolean",
                    "description": "When enabled, calls the official iTunes Lookup API in chunks of up to 50 IDs to attach direct RSS feedUrl, episodeCount, primaryGenre, latestEpisodeDate, contentAdvisoryRating, and 600px artwork.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of top chart podcast records to extract and push to the dataset (1 to 100).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-reg-a-offerings",
        method_name="scrape_sec_reg_a_offerings",
        title="SEC Reg A+ (Form 1-A) Offerings & Financials API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Regulation A+ (Form 1-A & 1-A/A) mini-IPO offerings via EFTS search and primary XML parsing: Tier 1/2 offerings, aggregate raise, assets, cash, revenue, net income & jurisdictions.",
        default_input={
            "dateRange": "90d",
            "includeAmendments": True,
            "tierFilter": "ALL",
            "minAggregateOfferingUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form 1-A filing dates.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., issuer name, 'real estate', 'software', 'biotech', or 'DealMaker'). Leave blank to stream all recent Regulation A+ filings.",
                },
                "includeAmendments": {
                    "type": "boolean",
                    "description": "Include Form 1-A/A pre-qualification amendments alongside initial Form 1-A filings. Disable to return only initial Form 1-A offerings.",
                },
                "tierFilter": {
                    "type": "string",
                    "enum": ["ALL", "Tier1", "Tier2"],
                    "description": "Filter offerings by SEC Regulation A tier: 'ALL', 'Tier1' (up to $20M in 12 months), or 'Tier2' (up to $75M in 12 months).",
                },
                "minAggregateOfferingUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum total aggregate offering amount in USD (e.g., 5000000 for $5M+ raises). Set to 0 to include offerings of all sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized SEC Form 1-A Regulation A+ offering records to push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nyfed-reference-rates",
        method_name="fetch_nyfed_reference_rates",
        title="NY Fed Reference Rates API (SOFR, EFFR, OBFR, BGCR, TGCR)",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Federal Reserve Bank of New York Markets Reference Rates API for SOFR, EFFR, OBFR, TGCR, BGCR & SOFRAI with percentiles, repo volumes ($B), Fed Funds target ranges & compound averages.",
        default_input={
            "rateType": "ALL",
            "lookbackDays": 30,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "rateType": {
                    "type": "string",
                    "enum": ["ALL", "SOFR", "EFFR", "OBFR", "TGCR", "BGCR", "SOFRAI"],
                    "description": "NY Fed reference rate benchmark to extract: 'ALL' returns all published rate types, or filter to a single benchmark ('SOFR', 'EFFR', 'OBFR', 'TGCR', 'BGCR', or 'SOFRAI').",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 365,
                    "description": "Number of UTC calendar days to look back from today (1 to 365). When set to 1, automatically falls back to the NY Fed latest rates endpoint if the 1-day search window has no matching published rates (such as weekends or holidays).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized NY Fed reference rate records to extract and push to the dataset (1 to 2,000), sorted descending by effectiveDate and rateType.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="kraken-futures-funding",
        method_name="fetch_kraken_futures_funding",
        title="Kraken Futures Perpetual Funding Rates, OI & Basis API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Kraken Futures Public Market Data REST API perpetual & dated contracts with funding rates, funding predictions, mark-index basis (bps), open interest, 24h quote volume & VWAP.",
        default_input={
            "contractTag": "PERPETUAL",
            "quoteFilter": "USD",
            "excludeSuspended": True,
            "minVolumeQuoteUsd": 0,
            "sortBy": "VOLUME_QUOTE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "contractTag": {
                    "type": "string",
                    "enum": ["PERPETUAL", "ALL", "MONTH", "QUARTER"],
                    "description": "Filter Kraken Futures contracts by instrument lifecycle tag: 'PERPETUAL' (continuous perpetual swaps PF_*), 'ALL' (all perpetual and dated expiries), 'MONTH' (monthly expiries), or 'QUARTER' (quarterly expiries).",
                },
                "quoteFilter": {
                    "type": "string",
                    "description": "Optional quote currency suffix filter matched against the contract pair (e.g., 'USD' matches pairs ending with ':USD'). Leave empty ('') to include all quote currencies.",
                },
                "excludeSuspended": {
                    "type": "boolean",
                    "description": "When enabled, excludes contracts marked as suspended by Kraken Futures. Disable to include suspended contracts.",
                },
                "minVolumeQuoteUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Minimum 24-hour quote volume in USD (volumeQuote) required for a contract to be included. Set to 0 to include contracts of all volume levels.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["VOLUME_QUOTE_DESC", "ABS_FUNDING_DESC", "OPEN_INTEREST_DESC"],
                    "description": "Sort extracted futures contracts by 24h USD quote volume descending, absolute funding rate descending, or open interest descending.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized Kraken Futures contract records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-nport-fund-holdings",
        method_name="scrape_sec_nport_holdings",
        title="SEC Form NPORT-P Mutual Fund & ETF Holdings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Form NPORT-P & NPORT-P/A monthly mutual fund and ETF portfolio filings via EFTS search and primary_doc.xml parsing with fund CIK, LEI, net assets, issuer, CUSIP, ISIN, asset category & USD holding values.",
        default_input={
            "dateRange": "30d",
            "includeAmendments": True,
            "maxHoldingsPerFund": 25,
            "minHoldingValueUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window mapped to SEC EFTS custom startdt/enddt bounds ('7d', '30d', '90d', or '1y').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword, fund family, ETF name, or portfolio company searched via SEC EDGAR EFTS (e.g., 'Vanguard', 'iShares', 'BlackRock', 'NVIDIA', 'AI'). Leave empty for latest filings across all funds.",
                },
                "includeAmendments": {
                    "type": "boolean",
                    "description": "When enabled, searches both original Form NPORT-P filings and Form NPORT-P/A amendments. Disable to exclude NPORT-P/A filings.",
                },
                "maxHoldingsPerFund": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of top portfolio holdings (sorted largest valUSD first) extracted from each matched NPORT-P filing (1 to 500).",
                },
                "minHoldingValueUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Optional post-filter keeping only holdings with valUSD >= this USD threshold (e.g., 1000000 for $1M+ positions). Set 0 to include all holdings.",
                },
                "assetCategoryFilter": {
                    "type": "string",
                    "description": "Optional SEC NPORT-P assetCat filter (e.g., 'EC' for common equity, 'DBT' for debt, 'STIV' for short-term investment vehicles, 'DE' for equity derivatives; comma-separated supported). Leave empty for all asset types.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized holding records pushed to the dataset across matched NPORT-P filings (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="deribit-crypto-options-iv",
        method_name="fetch_deribit_options_iv",
        title="Deribit Crypto Options & Implied Volatility API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Deribit Public Market Data REST API live BTC, ETH & SOL crypto option chains with mark implied volatility (IV %), bid/ask/mark pricing, open interest (contracts & USD) & 24h volume.",
        default_input={
            "currency": "BTC",
            "optionType": "ALL",
            "minOpenInterest": 10,
            "sortBy": "OPEN_INTEREST_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "currency": {
                    "type": "string",
                    "enum": ["BTC", "ETH", "SOL", "ALL_BTC_ETH"],
                    "description": "Option underlying currency to query from Deribit ('BTC', 'ETH', 'SOL', or 'ALL_BTC_ETH' to combine both BTC and ETH option chains).",
                },
                "optionType": {
                    "type": "string",
                    "enum": ["ALL", "CALL", "PUT"],
                    "description": "Filter contracts by option right: 'ALL' (both calls and puts), 'CALL' only, or 'PUT' only.",
                },
                "minOpenInterest": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum contract open interest required to include an option contract (0 to 1,000,000,000). Set to 0 to include zero-OI contracts.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["OPEN_INTEREST_DESC", "VOLUME_USD_DESC", "MARK_IV_DESC", "EXPIRY_ASC"],
                    "description": "Ranking order applied before slicing to maxRecords: open interest descending, 24h USD volume descending, mark IV (%) descending, or nearest expiration ascending.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Deribit option contract records to push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="packagist-php-packages",
        method_name="search_packagist_packages",
        title="Packagist PHP Composer Packages & Maintainers API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official Packagist PHP Composer REST API packages with total/monthly/daily downloads, GitHub stars & forks, verified maintainer handles, package types & abandonment flags.",
        default_input={
            "searchQuery": "laravel",
            "minDownloads": 1000,
            "includeDetails": True,
            "excludeAbandoned": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Packagist package search query (e.g., 'laravel', 'symfony', 'monolog', 'guzzle'). Can be left empty only when packageType is set.",
                },
                "packageType": {
                    "type": "string",
                    "description": "Optional Packagist Composer package type filter sent as the 'type' query parameter (e.g., 'library', 'symfony-bundle', 'laravel-package', 'composer-plugin', 'project'). Leave empty to include all package types.",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Post-filter minimum cumulative totalDownloads required for a package to be pushed to the dataset (0 to 100,000,000,000).",
                },
                "includeDetails": {
                    "type": "boolean",
                    "description": "When enabled, fetches GET https://packagist.org/packages/{vendor}/{package}.json per package (rate-limited <= 5 req/sec) to extract maintainers, packageType, monthlyDownloads, dailyDownloads, githubStars, and githubForks.",
                },
                "excludeAbandoned": {
                    "type": "boolean",
                    "description": "When enabled, filters out packages marked as abandoned on Packagist.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Packagist package records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-ndc-directory",
        method_name="search_openfda_ndc_directory",
        title="OpenFDA Drug NDC Directory API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Drug NDC Directory API with product NDC codes, brand/generic names, labelers, NDA/OTC marketing categories, active ingredients, pharm classes, routes & dosage forms.",
        default_input={
            "productType": "ALL",
            "finishedOnly": True,
            "sortBy": "DEFAULT",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "productType": {
                    "type": "string",
                    "enum": ["ALL", "HUMAN PRESCRIPTION DRUG", "HUMAN OTC DRUG", "VACCINE", "CELLULAR THERAPY"],
                    "description": "Filter by FDA NDC product type classification, or select 'ALL' to include every product category.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional drug keyword (matches brand_name, generic_name, or labeler_name, e.g., 'Ibuprofen', 'Lipitor') or raw openFDA Lucene syntax when a field colon is present (e.g., 'marketing_category:NDA AND dosage_form:\"TABLET\"' or 'marketing_start_date:[20240101 TO 20261231]').",
                },
                "labelerName": {
                    "type": "string",
                    "description": "Optional pharmaceutical labeler/company name filter (e.g., 'AbbVie Inc.', 'Pfizer', 'Merck Sharp & Dohme LLC'). Queries labeler_name:\"<value>\".",
                },
                "finishedOnly": {
                    "type": "boolean",
                    "description": "When enabled, filters exclusively for finished drug products (finished:true) and excludes bulk ingredients or unfinished drugs for further processing.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DEFAULT", "MARKETING_START_DESC"],
                    "description": "Result ordering mode: 'DEFAULT' (openFDA default index order) or 'MARKETING_START_DESC' (most recent marketing_start_date first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA NDC drug directory records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-animal-vet-events",
        method_name="search_openfda_animal_vet_events",
        title="OpenFDA Animal & Veterinary Adverse Events API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Animal & Veterinary Adverse Events API by species, drug brand/active ingredient, VedDRA reactions, outcomes, seriousness flags & receive dates.",
        default_input={
            "species": "ALL",
            "seriousOnly": False,
            "dateRange": "5y",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "species": {
                    "type": "string",
                    "enum": ["ALL", "Dog", "Cat", "Horse", "Cattle", "Swine"],
                    "description": "Filter veterinary adverse event reports by animal species (animal.species:\"<species>\"; 'Swine' queries both 'Swine' and openFDA's 'Pig' term). Choose 'ALL' to return reports across all species.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional drug active ingredient, brand name, or VedDRA reaction term (e.g., 'Ivermectin', 'Heartgard', 'Vomiting', 'Fluralaner') searched across drug.active_ingredients.name, drug.brand_name, and reaction.veddra_term_name. Explicit openFDA Lucene clauses are also supported.",
                },
                "seriousOnly": {
                    "type": "boolean",
                    "description": "When enabled, filters exclusively for serious veterinary adverse event reports (serious_ae:true).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["ALL", "90d", "1y", "5y"],
                    "description": "Filter reports by original FDA receive date window (90d, 1y, or 5y) via original_receive_date:[YYYYMMDD TO YYYYMMDD], or select 'ALL' to omit the date filter.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA veterinary adverse event records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="homebrew-cli-analytics",
        method_name="fetch_homebrew_cli_analytics",
        title="Homebrew CLI Analytics & Package Intelligence API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official Homebrew Formulae Analytics & Metadata JSON API across explicit CLI tool installs, total formula installs & macOS casks over 30d/90d/365d windows with install shares, licenses, versions & dependencies.",
        default_input={
            "packageKind": "FORMULA_ON_REQUEST",
            "window": "30d",
            "minInstalls": 1000,
            "includeMetadata": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "packageKind": {
                    "type": "string",
                    "enum": ["FORMULA_INSTALL", "FORMULA_ON_REQUEST", "CASK_INSTALL"],
                    "description": "Homebrew analytics feed to extract: 'FORMULA_ON_REQUEST' (explicit user-requested CLI tool installs), 'FORMULA_INSTALL' (all formula installs including dependencies), or 'CASK_INSTALL' (macOS desktop app & binary cask installs).",
                },
                "window": {
                    "type": "string",
                    "enum": ["30d", "90d", "365d"],
                    "description": "Rolling Homebrew telemetry aggregation window ('30d', '90d', or '365d').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter applied to Homebrew package names (e.g., 'python', 'aws', 'node', 'claude') before fetching per-package metadata.",
                },
                "minInstalls": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum Homebrew install count within the selected window (0 to 1,000,000,000). Defaults to 1,000 to focus on actively adopted developer tools.",
                },
                "includeMetadata": {
                    "type": "boolean",
                    "description": "When enabled, enriches each filtered package concurrently from /api/formula/{name}.json or /api/cask/{token}.json with description, homepage, license, stableVersion, dependencies, and deprecation status.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Homebrew package records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n-cen-fund-census",
        method_name="scrape_sec_ncen_fund_census",
        title="SEC Form N-CEN Mutual Fund & ETF Census API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Form N-CEN & N-CEN/A annual registered investment company census filings via EFTS search and primary_doc.xml parsing with series IDs, LEIs, CCOs, advisers, custodians, auditors, underwriters, transfer agents & pricing services.",
        default_input={
            "dateRange": "90d",
            "includeAmendments": True,
            "maxSeriesPerFiling": 10,
            "minTotalSeries": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window mapped to SEC EFTS custom startdt/enddt bounds ('30d', '90d', or '1y').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword, fund family, trust name, or service provider searched via SEC EDGAR EFTS (e.g., 'Vanguard', 'Fidelity', 'BlackRock', 'ETF'). Leave empty for latest N-CEN filings.",
                },
                "includeAmendments": {
                    "type": "boolean",
                    "description": "When enabled, searches both original Form N-CEN filings and Form N-CEN/A amendments. Disable to exclude N-CEN/A filings.",
                },
                "maxSeriesPerFiling": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of fund series records emitted per matched N-CEN filing (1 to 200).",
                },
                "minTotalSeries": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000,
                    "description": "Optional filter keeping only filings whose registrant-level <totalSeries> count is at least this threshold (0 to 10,000). Set 0 to include all filings regardless of series count.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized N-CEN fund census records pushed to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-debt-auctions",
        method_name="fetch_treasury_debt_auctions",
        title="US Treasury Debt Auctions, Yields & Bid-to-Cover API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Auctions API for Bills, Notes, Bonds, TIPS, FRNs & CMBs with CUSIPs, high/median yields, coupon rates, bid-to-cover demand ratios & primary/indirect/direct bidder allocations.",
        default_input={
            "securityType": "ALL",
            "lookbackDays": 365,
            "minBidToCover": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "securityType": {
                    "type": "string",
                    "enum": ["ALL", "Bill", "Note", "Bond", "TIPS", "FRN", "CMB"],
                    "description": "Treasury security type to extract. 'Bill', 'Note', and 'Bond' filter security_type directly; 'TIPS', 'FRN', and 'CMB' filter Treasury's inflation-indexed, floating-rate, and cash management bill flags.",
                },
                "cusip": {
                    "type": "string",
                    "description": "Optional 9-character Treasury CUSIP identifier to filter auctions for a specific security (e.g., '912797WF0', '91282CRR4'). Leave empty to include all CUSIPs.",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of calendar days prior to today to filter auction record_date (1 to 3,650 days).",
                },
                "minBidToCover": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Optional minimum bid-to-cover demand ratio (0 to 100). Set to 0 to include all auctions, including upcoming announced auctions with pending bid-to-cover results.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized US Treasury auction records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="epa-tri-facilities",
        method_name="search_epa_tri_facilities",
        title="US EPA TRI Toxic Release Facilities & Contacts API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US EPA Envirofacts Toxics Release Inventory (TRI) REST API facility records with parent company hierarchies, DUNS numbers, public & technical contacts, coordinates, closure flags & EPA ECHO report URLs.",
        default_input={
            "stateAbbr": "ALL",
            "excludeClosed": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "stateAbbr": {
                    "type": "string",
                    "description": "2-letter US state or territory code (e.g., 'CA', 'TX', 'NY', 'OH', 'PR'), or 'ALL' to extract TRI facilities nationwide.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring match across facility name, parent company name, city, and public contact name (e.g., 'BAXTER', 'LOS ANGELES', 'SHELL').",
                },
                "excludeClosed": {
                    "type": "boolean",
                    "description": "When enabled, excludes facilities flagged as closed in EPA TRI (fac_closed_ind = '1' or 'Y'). Leave disabled to include all facilities.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized EPA TRI facility records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="fdic-bank-failures",
        method_name="search_fdic_bank_failures",
        title="FDIC Bank Failures & Resolutions API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US FDIC BankFind Suite Failures API historical & recent US bank failure records with acquiring institutions, resolution types, deposits, total assets & FDIC estimated resolution costs.",
        default_input={
            "minFailYear": 2000,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "minFailYear": {
                    "type": "integer",
                    "minimum": 1934,
                    "maximum": 2030,
                    "description": "Minimum bank failure year to include (1934 to 2030). Defaults to 2000 for modern FDIC failures; set to 1934 to include full historical records.",
                },
                "state": {
                    "type": "string",
                    "description": "Optional 2-letter US state or territory postal code (e.g., 'CA', 'NY', 'TX', 'IL'). Leave blank to include all states.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive filter matched across failed bank name (NAME), acquiring institution (BIDNAME), city/state (CITYST), CERT, or FIN (e.g., 'Silicon Valley', 'First-Citizens', 'Santa Clara').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDIC bank failure records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-nt-late-filings",
        method_name="scrape_sec_nt_late_filings",
        title="SEC Form NT Late Filings (NT 10-K & NT 10-Q) API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form NT 10-K & NT 10-Q (Rule 12b-25) late filing notifications via EFTS search and Archives HTML parsing with registrant CIK, ticker, SIC, locations, filing dates & Part III narrative delay explanations.",
        default_input={
            "formFilter": "ALL_NT",
            "dateRange": "90d",
            "includeNarrative": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_NT", "NT_10K", "NT_10Q"],
                    "description": "SEC Form NT type to retrieve: 'ALL_NT' (NT 10-K, NT 10-K/A, NT 10-Q, NT 10-Q/A), 'NT_10K' (NT 10-K & NT 10-K/A), or 'NT_10Q' (NT 10-Q & NT 10-Q/A).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR Form NT filings (e.g., company name, ticker, 'audit', 'going concern', 'restatement', or 'material weakness'). Leave empty for all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form NT filing dates.",
                },
                "includeNarrative": {
                    "type": "boolean",
                    "description": "When enabled, fetches each filing's primary SEC Archives HTML document to extract the Part III narrative excerpt and total clean character length.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form NT records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="hex-elixir-packages",
        method_name="search_hex_elixir_packages",
        title="Hex.pm Elixir & Erlang Packages Registry API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official Hex.pm Registry REST API Elixir & Erlang packages with semantic versions, total/recent/weekly/daily download metrics, licenses, GitHub/HexDocs links & retirement flags.",
        default_input={
            "sortBy": "RECENT_DOWNLOADS",
            "minTotalDownloads": 0,
            "excludeRetired": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["RECENT_DOWNLOADS", "TOTAL_DOWNLOADS", "UPDATED_AT", "INSERTED_AT", "NAME"],
                    "description": "Hex.pm package ranking order: RECENT_DOWNLOADS (trending/90-day downloads), TOTAL_DOWNLOADS (all-time), UPDATED_AT (most recently updated), INSERTED_AT (newly published), or NAME (alphabetical).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional Hex.pm package search query (e.g., 'phoenix', 'ecto', 'plug', 'telemetry'). Leave empty to browse all packages sorted by the chosen ranking.",
                },
                "minTotalDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000000,
                    "description": "Filter out packages whose cumulative all-time downloads are below this threshold. Set to 0 to include all packages regardless of download count.",
                },
                "excludeRetired": {
                    "type": "boolean",
                    "description": "When enabled, excludes packages that have retired release entries (bool(retirements)). Disable to include packages with retirement notices.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Hex.pm package records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="polymarket-prediction-markets",
        method_name="fetch_polymarket_prediction_markets",
        title="Polymarket Prediction Markets, Odds & Liquidity API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Polymarket Gamma Markets API live prediction markets with implied Yes/No probabilities, orderbook bid/ask spreads, 24h & total USD volumes, liquidity, end dates & event URLs.",
        default_input={
            "marketStatus": "ACTIVE",
            "sortBy": "VOLUME_24H_DESC",
            "minVolumeUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "marketStatus": {
                    "type": "string",
                    "enum": ["ACTIVE", "CLOSED", "ALL"],
                    "description": "Filter markets by lifecycle status: 'ACTIVE' (open for trading), 'CLOSED' (resolved/closed markets), or 'ALL' (unfiltered across statuses).",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["VOLUME_24H_DESC", "VOLUME_TOTAL_DESC", "LIQUIDITY_DESC", "NEWEST"],
                    "description": "Server-side ranking order from Polymarket Gamma API (descending).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matched against market question, slug, and event title (e.g., 'Bitcoin', 'Fed', 'Election', 'AI').",
                },
                "minVolumeUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000,
                    "description": "Minimum cumulative USD trading volume required per market (0 to 10,000,000,000). Set to 0 to include markets of all sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Polymarket market records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="kalshi-prediction-markets",
        method_name="fetch_kalshi_prediction_markets",
        title="Kalshi CFTC Prediction Markets & Contracts API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Kalshi Trade API v2 CFTC-regulated prediction market event contracts with Yes/No bid/ask prices, implied mid probabilities, contract volumes, open interest & close times.",
        default_input={
            "status": "open",
            "excludeParlays": True,
            "minVolumeContracts": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "status": {
                    "type": "string",
                    "enum": ["open", "closed", "settled", "ALL"],
                    "description": "Filter Kalshi markets by lifecycle status: 'open' (actively trading), 'closed' (awaiting settlement), 'settled' (finalized), or 'ALL' (omit status filter).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter applied across ticker, eventTicker, title, yesSubtitle, and noSubtitle (e.g., 'Fed', 'Bitcoin', 'Inflation', 'Mars').",
                },
                "eventTicker": {
                    "type": "string",
                    "description": "Optional Kalshi event ticker to retrieve all contracts belonging to a specific event (e.g., 'KXELONMARS-99', 'KXCPI-26DEC').",
                },
                "excludeParlays": {
                    "type": "boolean",
                    "description": "When enabled, passes mve_filter=exclude to exclude multivariate sports/cross-category combo parlays and return clean standalone event contracts.",
                },
                "minVolumeContracts": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum total traded contract volume required to include a market (0 to 1,000,000,000). Set to 0 to include newly listed or zero-volume contracts.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Kalshi market contract records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-25-nse-delistings",
        method_name="scrape_sec_25_nse_delistings",
        title="SEC Form 25-NSE Exchange Delistings XML API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 25 & 25-NSE exchange and issuer stock delisting notifications via EFTS search and XML parsing with exchange CIK, issuer CIK, security class, CFR rule provisions & signatures.",
        default_input={
            "formFilter": "ALL_25",
            "exchangeFilter": "ALL",
            "dateRange": "30d",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_25", "25_NSE_ONLY", "25_ISSUER_ONLY"],
                    "description": "Filter by SEC Form 25 filing type: 'ALL_25' (exchange-initiated 25-NSE, issuer-initiated 25, and /A amendments), '25_NSE_ONLY' (exchange-filed Form 25-NSE & 25-NSE/A), or '25_ISSUER_ONLY' (issuer-filed voluntary Form 25 & 25/A).",
                },
                "exchangeFilter": {
                    "type": "string",
                    "enum": ["ALL", "NASDAQ", "NYSE", "CBOE"],
                    "description": "Optional exchange filter matched case-insensitively against the parsed exchangeName ('ALL', 'NASDAQ', 'NYSE', or 'CBOE').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., issuer name, ticker symbol, exchange name, or CFR rule provision). Leave blank to stream all recent Form 25 delistings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 25 delisting records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-drug-enforcement",
        method_name="search_openfda_drug_enforcement",
        title="FDA Drug Enforcement & Pharma Recalls API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Drug Enforcement Recall API with hazard classifications (Class I/II/III), status, recalling firms, brand/generic names, NDCs, distribution patterns, reasons for recall & ISO dates.",
        default_input={
            "classification": "ALL",
            "status": "ALL",
            "sortBy": "REPORT_DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "classification": {
                    "type": "string",
                    "enum": ["ALL", "Class I", "Class II", "Class III"],
                    "description": "Filter by FDA drug recall hazard classification ('Class I', 'Class II', 'Class III') or select 'ALL' to include every classification.",
                },
                "status": {
                    "type": "string",
                    "enum": ["ALL", "Ongoing", "Terminated", "Completed", "Pending"],
                    "description": "Filter by FDA drug recall enforcement status ('Ongoing', 'Terminated', 'Completed', 'Pending') or select 'ALL' to include every status.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional drug recall keyword or phrase matching recalling firm, product description, and reason for recall (e.g., 'pantoprazole', 'impurity', 'sterility') or explicit openFDA Lucene syntax when a field colon is present (e.g., 'openfda.brand_name:\"LIPITOR\" AND state:NY').",
                },
                "state": {
                    "type": "string",
                    "description": "Optional 2-letter US state or territory postal code of the recalling firm (e.g., 'NJ', 'NY', 'CA', 'IL').",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["REPORT_DATE_DESC", "INITIATION_DATE_DESC"],
                    "description": "Sort drug recall records by FDA enforcement report publication date or recall initiation date (descending).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA drug recall records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-tga-liquidity",
        method_name="fetch_treasury_tga_liquidity",
        title="US Treasury TGA Daily Liquidity & Deposits API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Daily Treasury Statement (DTS) Operating Cash Balance API for daily Treasury General Account (TGA) opening/closing balances, deposits & withdrawals in millions USD.",
        default_input={
            "accountFilter": "ALL",
            "lookbackDays": 60,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "accountFilter": {
                    "type": "string",
                    "enum": ["ALL", "TGA_CLOSING_ONLY", "TGA_OPENING_ONLY", "DEPOSITS_WITHDRAWALS"],
                    "description": "Filter Daily Treasury Statement Operating Cash Balance rows by account category: 'ALL' (all rows), 'TGA_CLOSING_ONLY' (TGA Closing Balance), 'TGA_OPENING_ONLY' (TGA Opening Balance), or 'DEPOSITS_WITHDRAWALS' (Total TGA Deposits & Withdrawals).",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of calendar days prior to today (UTC) to include via record_date:gte:{start_date} (1 to 3,650 days).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Treasury TGA liquidity records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s3-shelf-registrations",
        method_name="scrape_sec_s3_shelf_registrations",
        title="SEC Form S-3 & F-3 Shelf Registrations & Dilution API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form S-3, S-3ASR (WKSI), S-3/A & S-3D shelf registration filings via EFTS search and Archives HTML parsing with tickers, SIC codes, cover offering amounts & ATM dilution detection.",
        default_input={
            "formFilter": "ALL_S3",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_S3", "S3_ONLY", "S3ASR_WKSI_ONLY"],
                    "description": "SEC Form S-3 shelf registration subset to query: 'ALL_S3' (S-3, S-3ASR, S-3/A, S-3D), 'S3_ONLY' (S-3 and S-3/A), or 'S3ASR_WKSI_ONLY' (automatic S-3ASR WKSI shelves only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query (e.g., 'at-the-market', 'Biotech', 'Therapeutics', company name, or ticker). Leave empty for all matching S-3 shelf filings.",
                },
                "sicCode": {
                    "type": "string",
                    "description": "Optional 1-to-4-digit SIC prefix or substring filter (e.g., '2834' for Pharmaceutical Preparations, '283' for Drugs/Biotech, or '6798' for REITs). Leave empty for all industries.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form S-3 filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, downloads each primary S-3 HTML filing from SEC Archives to extract coverOfferingAmountText, mentionsAtmOffering, and a 500-char summaryExcerpt.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form S-3 shelf registration records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-device-recalls",
        method_name="search_openfda_device_recalls",
        title="FDA Medical Device Recalls & Enforcement API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Medical Device Recall REST API with recall status, recalling firms, device names, product codes, medical specialties, device classes, K/PMA numbers, root causes & action notices.",
        default_input={
            "recallStatus": "ALL",
            "sortBy": "POSTED_DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "recallStatus": {
                    "type": "string",
                    "enum": ["ALL", "Ongoing", "Terminated", "Completed", "Open"],
                    "description": "Filter FDA medical device recalls by recall status ('ALL' for all statuses, 'Ongoing' or 'Open' for active 'Open, Classified' recalls, 'Terminated', or 'Completed').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matched against recalling_firm, product_description, reason_for_recall, and root_cause_description, or raw openFDA Lucene syntax when a field colon is present (e.g., 'recalling_firm:\"Boston Scientific\"' or 'product_code:IZL AND state:CA').",
                },
                "productCode": {
                    "type": "string",
                    "description": "Optional 3-letter FDA CDRH device product code (e.g., 'IZL', 'DQX', 'LLZ', 'KDI'). Leave empty for all device product codes.",
                },
                "state": {
                    "type": "string",
                    "description": "Optional 2-letter US state postal code of the recalling firm (e.g., 'CA', 'MN', 'MA', 'OH').",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["POSTED_DATE_DESC", "INITIATED_DATE_DESC"],
                    "description": "Sort results by recall posting date or initiation date (newest first). Automatically falls back to unsorted if a query rejects sort.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA medical device recall records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-food-adverse-events",
        method_name="search_openfda_food_adverse_events",
        title="FDA CAERS Food & Supplement Adverse Events API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA CAERS Food, Dietary Supplement & Cosmetic Adverse Events API with suspect brands, FDA industry categories, clinical reactions, outcomes, consumer demographics & ISO dates.",
        default_input={
            "outcomeFilter": "ALL",
            "dateRange": "5y",
            "sortBy": "DATE_CREATED_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "outcomeFilter": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "Hospitalization",
                        "Death",
                        "Life Threatening",
                        "Other Serious or Important Medical Event",
                        "Visited a Health Care Provider",
                    ],
                    "description": "Filter CAERS adverse event reports by clinical outcome (outcomes:\"<val>\"), or choose 'ALL' to include all reported outcomes.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matched across products.name_brand, products.industry_name, reactions, and outcomes (e.g., 'Citracal', 'Choking', 'Liver Injury'), or raw openFDA Lucene syntax when a field colon is present.",
                },
                "industryName": {
                    "type": "string",
                    "description": "Optional FDA product industry category filter for products.industry_name (e.g., 'Vit/Min/Prot/Unconv Diet(Human/Animal)', 'Cosmetics', 'Bakery Prod/Dough/Mix/Icing', 'Nuts/Edible Seed').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["ALL", "1y", "3y", "5y"],
                    "description": "Filter reports by FDA date_created window ('1y', '3y', or '5y' via date_created:[YYYYMMDD TO YYYYMMDD]), or select 'ALL' to omit the date filter.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DEFAULT", "DATE_CREATED_DESC"],
                    "description": "Result ordering: 'DATE_CREATED_DESC' sorts newest FDA CAERS reports first (date_created:desc, falling back cleanly without sort if rejected), or 'DEFAULT' omits explicit sorting.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized FDA CAERS adverse event records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-form-15-deregistrations",
        method_name="scrape_sec_form_15_deregistrations",
        title="SEC Form 15 Deregistrations & Going-Dark Signals API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 15 (15-12G, 15-12B, 15-15D & /A) deregistration and reporting-suspension filings via EFTS search and Archives HTML parsing with CIK, ticker, SIC, Rule 12g-4/15d-6 flags & summary excerpts.",
        default_input={
            "formFilter": "ALL_15",
            "dateRange": "90d",
            "excludeAbsTrusts": False,
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_15", "15_12G", "15_12B", "15_15D"],
                    "description": "SEC Form 15 type to retrieve: 'ALL_15' (15-12G, 15-12B, 15-15D & amendments), '15_12G' (Section 12(g) termination), '15_12B' (Section 12(b) suspension), or '15_15D' (Section 15(d) suspension).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR Form 15 filings (e.g., company name, ticker, 'merger', 'bankruptcy', or 'Rule 12g-4'). Leave empty for all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 15 filing dates.",
                },
                "excludeAbsTrusts": {
                    "type": "boolean",
                    "description": "When enabled, filters out asset-backed securitization, receivables trust, and auto trust vehicles to surface operating corporate issuers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, fetches each filing's primary SEC Archives HTML document to extract a clean summary excerpt (up to 450 chars), document length, and Rule 12g-4 / 15d-6 mention flags.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 15 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nhtsa-safety-complaints",
        method_name="search_nhtsa_safety_complaints",
        title="US DOT NHTSA Automotive Defect Complaints API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US DOT NHTSA Complaints By Vehicle REST API for automotive defect reports with ODI numbers, crash/fire flags, injury & death counts, affected components, VIN prefixes & incident narratives.",
        default_input={
            "make": "TESLA",
            "model": "MODEL 3",
            "modelYear": 2023,
            "crashOnly": False,
            "fireOnly": False,
            "minInjuries": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "make": {
                    "type": "string",
                    "description": "Vehicle manufacturer make (e.g., 'TESLA', 'TOYOTA', 'HONDA', 'FORD'). Automatically uppercased.",
                },
                "model": {
                    "type": "string",
                    "description": "Vehicle model name (e.g., 'MODEL 3', 'CAMRY', 'CIVIC', 'F-150'). Automatically uppercased.",
                },
                "modelYear": {
                    "type": "integer",
                    "minimum": 1995,
                    "maximum": 2030,
                    "description": "Vehicle model year to inspect (1995 to 2030).",
                },
                "componentFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter on affected vehicle components (e.g., 'BRAKES', 'STEERING', 'ELECTRICAL'). Leave empty for all components.",
                },
                "crashOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only safety complaints where a vehicle crash was reported (crash=true).",
                },
                "fireOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only safety complaints where a vehicle fire was reported (fire=true).",
                },
                "minInjuries": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000,
                    "description": "Minimum number of reported injuries per complaint (0 to 1,000). Set to 1 or higher to isolate injury-causing incidents.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized NHTSA safety complaint records to push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="uniprot-biotech-proteins",
        method_name="search_uniprot_biotech_proteins",
        title="UniProtKB Biotech Proteins, Drugs & Targets API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official EMBL-EBI / SIB UniProtKB REST Search API for reviewed Swiss-Prot & TrEMBL proteins with gene names, functional summaries, disease associations, DrugBank, ChEMBL & PDB target cross-references.",
        default_input={
            "organismId": 9606,
            "reviewedOnly": True,
            "minAnnotationScore": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "organismId": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000000,
                    "description": "NCBI Taxonomy organism ID filter (e.g., 9606 for Homo sapiens, 10090 for Mus musculus, 83333 for E. coli K-12). Set to 0 to search across all organisms.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional UniProtKB search query or keyword (e.g., 'TP53', 'EGFR', 'kinase', 'gene:BRCA1', or 'insulin receptor'). Leave empty to browse top proteins for the selected organism.",
                },
                "reviewedOnly": {
                    "type": "boolean",
                    "description": "When enabled, restricts results to manually curated Swiss-Prot entries (reviewed:true). Disable to include unreviewed TrEMBL records.",
                },
                "minAnnotationScore": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 5,
                    "description": "Minimum UniProt annotation score from 0 to 5 (e.g., 4 or 5 for deeply annotated targets). Set to 0 to include all annotation scores.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized UniProtKB protein records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-rw-withdrawn-offerings",
        method_name="scrape_sec_rw_withdrawn_offerings",
        title="SEC Form RW & AW Withdrawn IPOs & Offerings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form RW, RW WD, AW & AW WD withdrawn offering filings via EFTS search and Archives parsing with CIK, ticker, SIC, Rule 477 flags & withdrawal letter summary excerpts.",
        default_input={
            "formFilter": "ALL_RW_AW",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_RW_AW", "RW_ONLY", "AW_ONLY"],
                    "description": "SEC registration withdrawal form scope: 'ALL_RW_AW' (RW, RW WD, AW, AW WD), 'RW_ONLY' (Form RW & RW WD withdrawn registration statements), or 'AW_ONLY' (Form AW & AW WD withdrawn amendments).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text query against SEC EDGAR withdrawal filings (e.g., company name, ticker, 'Form S-1', 'Form F-1', 'Rule 477', or 'abandoned'). Leave empty for all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EDGAR custom startdt/enddt filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, fetches each filing's primary SEC Archives .htm/.txt document to extract summaryExcerpt (up to 450 chars), documentCharLength, and mentionsRule477.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form RW/AW records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-tender-offers-mna",
        method_name="scrape_sec_tender_offers_mna",
        title="SEC EDGAR M&A Tender Offers & Going-Private API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Schedule TO-T third-party M&A tender offers, Schedule TO-I issuer buybacks & Schedule 13E-3 going-private filings via EFTS search and Archives HTML parsing with tickers, SIC codes, offer prices & cover summary excerpts.",
        default_input={
            "formFilter": "ALL_TENDER_MNA",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_TENDER_MNA", "THIRD_PARTY_TO_T", "ISSUER_BUYBACK_TO_I", "GOING_PRIVATE_13E3"],
                    "description": "SEC EDGAR M&A tender offer and going-private form category to query (automatically includes initial filings and '/A' amendments).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text search query (e.g., company name, acquirer, ticker, or deal keyword like 'merger' or 'cash'). Leave empty for all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window mapped to SEC EFTS custom UTC date bounds (startdt to enddt).",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, fetches the primary filing HTML document from SEC EDGAR Archives (with multi-CIK 404 fallback) to extract summaryExcerpt, documentCharLength, and conservative detectedOfferPriceText.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of unique accession records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-drug-labels",
        method_name="search_openfda_drug_labels",
        title="OpenFDA Drug Labels, Boxed Warnings & SPL API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Drug Labeling (SPL) REST API with brand/generic names, manufacturers, administration routes, RxCUI codes, Black Box Warnings, indications, warnings & dosage excerpts.",
        default_input={
            "sortBy": "EFFECTIVE_TIME_DESC",
            "boxedWarningOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["EFFECTIVE_TIME_DESC", "DEFAULT"],
                    "description": "Sort FDA drug label records by SPL effective date descending ('EFFECTIVE_TIME_DESC') or openFDA default relevance order ('DEFAULT').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional drug keyword or phrase matching openfda.brand_name, openfda.generic_name, openfda.manufacturer_name, and indications_and_usage (e.g., 'ozempic', 'metformin', 'Pfizer') or explicit openFDA Lucene syntax when a field colon is present (e.g., 'openfda.brand_name:\"LIPITOR\" AND openfda.route:\"ORAL\"').",
                },
                "boxedWarningOnly": {
                    "type": "boolean",
                    "description": "When enabled, filters only FDA drug labels that contain an official Black Box Warning (_exists_:boxed_warning).",
                },
                "route": {
                    "type": "string",
                    "description": "Optional FDA route of administration filter (e.g., 'ORAL', 'INTRAVENOUS', 'SUBCUTANEOUS', 'TOPICAL'). Leave empty for all routes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA drug label records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-rates-of-exchange",
        method_name="fetch_treasury_rates_of_exchange",
        title="US Treasury Reporting Rates of Exchange (FX) API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Reporting Rates of Exchange v1 REST API with country/currency FX conversion rates, effective dates, fiscal quarters & calendar years.",
        default_input={
            "lookbackDays": 365,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of calendar days prior to today (UTC) to include via record_date:gte filter (1 to 3,650 days).",
                },
                "country": {
                    "type": "string",
                    "description": "Optional case-insensitive country substring filter (e.g., 'Mexico', 'Canada', 'Japan', 'Euro Zone'). Leave empty to include all countries.",
                },
                "currency": {
                    "type": "string",
                    "description": "Optional case-insensitive currency substring filter (e.g., 'Euro', 'Yen', 'Peso', 'Dollar'). Leave empty to include all currencies.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized US Treasury FX rate records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="noaa-coops-marine-tides",
        method_name="fetch_noaa_coops_marine_tides",
        title="NOAA CO-OPS Marine Tides & Water Levels API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US NOAA CO-OPS coastal and Great Lakes tide stations and real-time MLLW water level observations with coordinates, tide types, sigma values, quality flags & UTC timestamps.",
        default_input={
            "includeLatestWaterLevel": True,
            "greatLakesOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "includeLatestWaterLevel": {
                    "type": "boolean",
                    "description": "When enabled, queries the NOAA CO-OPS DataGetter API concurrently for each station's latest metric MLLW water level, standard deviation (sigma), quality flag, and UTC timestamp.",
                },
                "state": {
                    "type": "string",
                    "description": "Optional 2-letter ASCII US state or territory code (e.g., 'NY', 'FL', 'CA', 'TX', 'HI'). Leave blank for all stations.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against station name, station ID, or state/region (e.g., 'Honolulu', '8518750', 'Portland', 'Bermuda').",
                },
                "greatLakesOnly": {
                    "type": "boolean",
                    "description": "When enabled, retains only Great Lakes water-level stations (greatlakes=true). Disable to include all coastal and Great Lakes stations.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 300,
                    "description": "Maximum number of normalized NOAA CO-OPS station records to extract and push to the dataset (1 to 300).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-ncsr-fund-reports",
        method_name="scrape_sec_ncsr_fund_reports",
        title="SEC Form N-CSR & N-CSRS Fund Shareholder Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form N-CSR (annual) & N-CSRS (semi-annual) certified mutual fund and ETF shareholder reports via EFTS search and Archives HTML parsing with CIKs, file numbers, period endings & cover excerpts.",
        default_input={
            "formFilter": "ALL_NCSR",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_NCSR", "ANNUAL_NCSR", "SEMIANNUAL_NCSRS"],
                    "description": "SEC Form N-CSR subset to query: 'ALL_NCSR' (N-CSR, N-CSRS, N-CSR/A, N-CSRS/A), 'ANNUAL_NCSR' (N-CSR & N-CSR/A annual reports), or 'SEMIANNUAL_NCSRS' (N-CSRS & N-CSRS/A semi-annual reports).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query (e.g., 'Vanguard', 'Fidelity', 'BlackRock', 'ETF', trust name, or ticker). Leave empty for all recent N-CSR/N-CSRS fund filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form N-CSR/N-CSRS filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams the leading cover HTML of each primary N-CSR/N-CSRS filing from SEC Archives to extract a clean summaryExcerpt (up to 450 characters) without downloading massive multi-megabyte full report bodies.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-CSR/N-CSRS fund report records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openlibrary-books-catalog",
        method_name="search_openlibrary_books_catalog",
        title="Open Library Books Catalog & Metadata API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official Internet Archive Open Library Search API for book works, authors, first publish years, edition counts, ISO 639-2 languages, ebook access flags, cover URLs & fulltext availability.",
        default_input={
            "searchQuery": "artificial intelligence",
            "sortBy": "RELEVANCE",
            "minEditions": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "searchQuery": {
                    "type": "string",
                    "description": "Book title, author, subject, ISBN, or Open Library search expression (defaults to 'artificial intelligence' when omitted or empty).",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["RELEVANCE", "EDITIONS_DESC", "NEWEST", "OLDEST"],
                    "description": "Sort order for Open Library Search results: 'RELEVANCE' (default relevance ranking), 'EDITIONS_DESC' (most cataloged editions first), 'NEWEST' (newest publications first), or 'OLDEST' (oldest publications first).",
                },
                "language": {
                    "type": "string",
                    "description": "Optional ISO-639-2 3-letter language code filter (e.g., 'eng', 'fre', 'ger', 'spa'). Leave empty ('') to return works in any language.",
                },
                "minEditions": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000,
                    "description": "Optional client-side filter to keep only works with at least this many cataloged editions (0 to 100,000; set 0 to include all works).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Open Library book records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-f1-foreign-ipo",
        method_name="scrape_sec_f1_foreign_ipo",
        title="SEC Form F-1 Foreign IPO & F-3 Shelf Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form F-1 & F-1/A foreign private issuer IPOs, Form F-3/F-3A shelves & F-10 MJDS filings via EFTS search and Archives HTML parsing with CIK, ticker, country/state codes, offering amounts & ADR/ADS detection.",
        default_input={
            "formFilter": "F1_IPO_ONLY",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["F1_IPO_ONLY", "ALL_F1_F3", "F3_SHELF_ONLY"],
                    "description": "Foreign issuer registration scope: 'F1_IPO_ONLY' (Form F-1 and F-1/A IPO registrations), 'ALL_F1_F3' (F-1, F-1/A, F-3, F-3/A, and F-10), or 'F3_SHELF_ONLY' (F-3 and F-3/A shelf registrations).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query (e.g., 'American Depositary Shares', 'Cayman Islands', 'Biotech', company name, or ticker). Leave empty for all matching foreign filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, downloads each primary filing HTML document from SEC Archives to extract summaryExcerpt (up to 450 chars), detectedOfferingAmountText, and isAdrOffering.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC foreign issuer registration records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-424b5-equity-offerings",
        method_name="scrape_sec_424b5_equity_offerings",
        title="SEC 424B5 Equity Offerings & Prospectus Supplements API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 424B5, 424B3 & 424B4 prospectus supplements and equity offerings via EFTS search and Archives HTML parsing with CIK, multi-tickers, SIC codes, offer prices, warrant/ATM flags & cover excerpts.",
        default_input={
            "formFilter": "424B5_ONLY",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["424B5_ONLY", "424B5_424B3", "424B4_FINAL_IPO"],
                    "description": "SEC prospectus form subset to query: '424B5_ONLY' (Form 424B5 shelf takedowns & supplements), '424B5_424B3' (Form 424B5 and 424B3 supplements), or '424B4_FINAL_IPO' (Form 424B4 final IPO/offering prospectuses).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query (e.g., 'pre-funded warrants', 'underwriter', 'Biotech', company name, or ticker). Leave empty for all matching filings.",
                },
                "sicCode": {
                    "type": "string",
                    "description": "Optional 1-to-4-digit SIC prefix or substring filter on primary sics[0] (e.g., '2834' for Pharmaceutical Preparations, '283' for Drugs/Biotech, or '3674' for Semiconductors). Leave empty for all industries.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC prospectus filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, downloads each primary prospectus HTML filing from SEC Archives to extract summaryExcerpt (up to 450 chars), mentionsWarrants, mentionsAtm, and detectedOfferPriceText.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC equity offering records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="datacite-research-dois",
        method_name="search_datacite_research_dois",
        title="DataCite Research DOIs, Citations & Funding API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official DataCite REST API v2 for research datasets, software, preprints & publications with creators, funding agencies, ROR/funder IDs, grant award numbers, citations, downloads & views.",
        default_input={
            "resourceType": "ALL",
            "sortBy": "CREATED_DESC",
            "hasFundersOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "resourceType": {
                    "type": "string",
                    "enum": ["ALL", "dataset", "software", "preprint", "text"],
                    "description": "Filter DataCite DOIs by general resource type: 'ALL', 'dataset', 'software', 'preprint', or 'text'.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional Lucene or full-text search query across DataCite DOI metadata (e.g., 'climate change', 'LLM benchmark', 'titles.title:CRISPR'). Leave empty to browse all matching DOIs.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["CREATED_DESC", "UPDATED_DESC", "RELEVANCE"],
                    "description": "Sort order for DataCite API results: 'CREATED_DESC' (newest created), 'UPDATED_DESC' (most recently updated), or 'RELEVANCE' (default search relevance).",
                },
                "hasFundersOnly": {
                    "type": "boolean",
                    "description": "When enabled, restricts results to DataCite DOIs that include recorded funding references (funders, ROR/funder IDs, or grant award numbers).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DataCite DOI records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="mempool-bitcoin-network",
        method_name="fetch_mempool_bitcoin_network",
        title="Mempool.space Bitcoin Lightning, Mining Pools & Blocks API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official Mempool.space public REST API for ranked Lightning Network nodes (channels, BTC capacity, country), mining pool hashrate shares & recent Bitcoin blocks with transaction counts, total fees & median fee rates.",
        default_input={
            "datasetMode": "LIGHTNING_NODES",
            "poolWindow": "1w",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "datasetMode": {
                    "type": "string",
                    "enum": ["LIGHTNING_NODES", "MINING_POOLS", "RECENT_BLOCKS"],
                    "description": "Mempool.space endpoint mode to extract: 'LIGHTNING_NODES' (top 100 connectivity-ranked Lightning nodes), 'MINING_POOLS' (mining pool block counts & share %), or 'RECENT_BLOCKS' (latest Bitcoin blocks with fees & tx counts).",
                },
                "poolWindow": {
                    "type": "string",
                    "enum": ["24h", "3d", "1w", "1m", "3m"],
                    "description": "Aggregation window used when datasetMode is 'MINING_POOLS': '24h', '3d', '1w', '1m', or '3m'.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against entityName, identifier, and countryName (e.g., 'ACINQ', 'United States', 'Foundry', or a block height/hash).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized Mempool.space records to extract and push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-424b2-structured-notes",
        method_name="scrape_sec_424b2_structured_notes",
        title="SEC 424B2 Structured Notes & Bank Pricing API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 424B2 structured notes and bank pricing supplements from major issuers via EFTS search and Archives HTML parsing with multi-tickers, CUSIP detection, autocallable flags & cover excerpts.",
        default_input={
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 424B2 structured note filings, mapped to custom startdt/enddt.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Autocallable', 'JPMorgan', 'Goldman', 'NVDA', 'S&P 500'). Leave empty for all 424B2 structured notes.",
                },
                "issuerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against issuerBankName (e.g., 'BARCLAYS', 'JPMORGAN', 'MORGAN STANLEY', 'GOLDMAN', 'CITIGROUP', 'UBS'). Leave empty for all issuing banks.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 2 MB of each primary 424B2 HTML filing from SEC Archives to extract summaryExcerpt (up to 450 chars), detectedCusip, and mentionsAutocallable.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 424B2 structured note records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="ietf-rfc-standards",
        method_name="search_ietf_rfc_standards",
        title="IETF RFC Standards & Datatracker API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official IETF Datatracker REST API v1 for published RFC standards metadata, abstracts, standard levels (STD, PS, BCP, INF, EXP), publication streams, page counts & RFC Editor / Datatracker URLs.",
        default_input={
            "maxRecords": 20,
            "minPages": 0,
        },
        input_schema=_schema(
            {
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized IETF RFC standard records to extract and push to the dataset (1 to 1,000).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword, protocol phrase, or RFC number to filter standards (e.g., 'HTTP', 'QUIC', 'TLS 1.3', '9110', or 'RFC 9110'). Leave empty to browse the newest published RFCs.",
                },
                "minPages": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 2000,
                    "description": "Minimum RFC page count filter (0 to 2,000). Set to 0 to include RFCs of all lengths.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s4-merger-registrations",
        method_name="scrape_sec_s4_merger_registrations",
        title="SEC Form S-4 & F-4 M&A Merger Registrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form S-4, S-4/A, F-4 & F-4/A M&A merger, amalgamation, business combination & exchange offer registration statements via EFTS search and Archives HTML parsing with CIK, multi-tickers, SIC codes, deal flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_MA",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_MA", "DOMESTIC_S4", "FOREIGN_F4"],
                    "description": "M&A registration scope: 'ALL_MA' (S-4, S-4/A, F-4, and F-4/A), 'DOMESTIC_S4' (US domestic S-4 and S-4/A), or 'FOREIGN_F4' (foreign private issuer F-4 and F-4/A).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger', 'acquisition', 'stock', 'business combination'). Leave empty to retrieve all matching S-4/F-4 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against joined SEC EFTS display_names and parsed companyName (matches acquirer, target, or listed ticker).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 2 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsMergerOrExchange.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC S-4/F-4 merger registration records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-stablecoins-liquidity",
        method_name="fetch_defillama_stablecoins_liquidity",
        title="DefiLlama Stablecoins, Supply & Peg Deviation API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Stablecoins API for 470+ global stablecoins with USD prices, peg deviation in bps, circulating supply, 7d/30d supply changes, backing mechanisms & multi-chain distributions.",
        default_input={
            "pegType": "ALL",
            "pegMechanism": "ALL",
            "minCirculatingSupply": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "pegType": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "peggedUSD",
                        "peggedEUR",
                        "peggedGBP",
                        "peggedJPY",
                        "peggedCHF",
                        "peggedGOLD",
                        "peggedOTHER",
                    ],
                    "description": "Filter stablecoins by underlying peg asset. Choose 'ALL' for all pegs or 'peggedOTHER' for non-major currency pegs (e.g., RUB, SGD, TRY, BRL, VAR).",
                },
                "pegMechanism": {
                    "type": "string",
                    "enum": ["ALL", "fiat-backed", "crypto-backed", "algorithmic"],
                    "description": "Filter stablecoins by collateral and stabilization mechanism.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching stablecoin name, symbol, or CoinGecko ID (e.g., 'Tether', 'USDC', 'ethena-usde', 'DAI').",
                },
                "minCirculatingSupply": {
                    "type": "number",
                    "minimum": 0,
                    "description": "Minimum circulating supply threshold in native peg units (0 or greater). Set to 0 to include stablecoins of all sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized stablecoin records sorted by circulatingSupply descending to push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-avg-interest-rates",
        method_name="fetch_treasury_avg_interest_rates",
        title="US Treasury Average Interest Rates on Securities API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data REST API v2 for monthly average interest rates on Marketable and Non-marketable Treasury securities (Bills, Notes, Bonds, TIPS, FRNs & SLGS) with fiscal periods.",
        default_input={
            "securityTypeFilter": "ALL",
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "securityTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "Marketable", "Non-marketable"],
                    "description": "Filter by US Treasury security classification: 'ALL' (Marketable, Non-marketable & Total Interest-bearing Debt), 'Marketable' (Bills, Notes, Bonds, TIPS, FRNs), or 'Non-marketable' (SLGS, Savings, Govt Account Series).",
                },
                "securityDescFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter on security_desc (e.g., 'Treasury Bills', 'Treasury Notes', 'Inflation-Indexed', 'Floating Rate', 'TIPS'). Leave blank for all securities.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "RATE_DESC", "DATE_ASC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'RATE_DESC' (highest avg_interest_rate_amt first), or 'DATE_ASC' (oldest record_date first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Treasury interest rate records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-10-12b-corporate-spinoffs",
        method_name="scrape_sec_10_12b_corporate_spinoffs",
        title="SEC Form 10-12B & 10-12G Corporate Spin-Offs API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 10-12B, 10-12B/A, 10-12G & 10-12G/A corporate spin-off and Exchange Act registration filings via EFTS search and Archives HTML parsing with CIK, tickers, SIC codes, spin-off flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_FORM10",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_FORM10", "SPINOFF_10_12B", "EXCHANGE_10_12G"],
                    "description": "SEC Form 10 registration scope: 'ALL_FORM10' (10-12B, 10-12G & /A amendments), 'SPINOFF_10_12B' (Section 12(b) exchange listings / spin-offs & /A), or 'EXCHANGE_10_12G' (Section 12(g) registrations & /A).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'spin-off', 'separation', 'distribution', or company/parent name). Leave empty to retrieve all recent Form 10 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 10 filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 2 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect spin-off/separation/distribution keywords (mentionsSpinoffOrDistribution).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 10 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-drug-shortages",
        method_name="search_openfda_drug_shortages",
        title="OpenFDA Drug Shortages & Supply Chain API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Drug Shortages REST API with shortage status, update classifications, NDC codes, generic/brand names, manufacturers, therapeutic categories, presentations & posting dates.",
        default_input={
            "statusFilter": "ALL",
            "updateTypeFilter": "ALL",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "statusFilter": {
                    "type": "string",
                    "enum": ["ALL", "Current", "Discontinued", "To Be Discontinued", "Resolved"],
                    "description": "Filter FDA drug shortages by official shortage status ('ALL', 'Current', 'Discontinued', 'To Be Discontinued', or 'Resolved').",
                },
                "updateTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "New", "Revised", "Reinstated"],
                    "description": "Filter FDA drug shortages by update classification ('ALL', 'New', 'Revised', or 'Reinstated').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matching generic_name, openfda.brand_name, openfda.generic_name, company_name, openfda.manufacturer_name, package_ndc, and presentation (e.g., 'amphetamine', 'Sanofi', '0406-8891-01') or explicit openFDA Lucene syntax when a field colon is present (e.g., 'company_name:\"SpecGx LLC\"+AND+status:\"Current\"').",
                },
                "therapeuticCategory": {
                    "type": "string",
                    "description": "Optional therapeutic category substring or Lucene clause (e.g., 'Psychiatry', 'Oncology', 'Endocrinology', 'Endocrinology/Metabolism', 'Anti-Infective'). Leave empty for all categories.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA drug shortage records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="github-security-advisories",
        method_name="search_github_security_advisories",
        title="GitHub Security Advisories, CVSS & EPSS Intel API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official GitHub Global Security Advisories REST API across reviewed, unreviewed & malware feeds with GHSA/CVE IDs, CVSS scores & vectors, EPSS exploitation probabilities, CWEs & affected package ecosystems.",
        default_input={
            "advisoryType": "reviewed",
            "severity": "ALL",
            "ecosystem": "ALL",
            "minEpssScore": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "advisoryType": {
                    "type": "string",
                    "enum": ["reviewed", "unreviewed", "malware"],
                    "description": "GitHub advisory review status or type to query: 'reviewed' (GitHub-curated advisories), 'unreviewed' (NVD/CVE feed), or 'malware' (malicious packages).",
                },
                "severity": {
                    "type": "string",
                    "enum": ["ALL", "critical", "high", "medium", "low"],
                    "description": "Filter advisories by severity level. Choose 'ALL' to include critical, high, medium, and low advisories.",
                },
                "ecosystem": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "npm",
                        "pip",
                        "go",
                        "maven",
                        "rubygems",
                        "nuget",
                        "rust",
                        "composer",
                        "actions",
                    ],
                    "description": "Filter advisories by affected package ecosystem. Choose 'ALL' to include all ecosystems.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional client-side keyword filter matching GHSA ID, CVE ID, summary, or affected package names (caps scan at 10 pages for fast execution).",
                },
                "minEpssScore": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1,
                    "description": "Optional minimum EPSS exploitation probability score between 0.0 and 1.0 (e.g., 0.1 for >=10% exploitation probability). Set to 0 to include all advisories.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized GitHub security advisory records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n-px-proxy-votes",
        method_name="scrape_sec_npx_proxy_votes",
        title="SEC Form N-PX Proxy Votes & Fund Voting API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form N-PX & N-PX/A institutional investment manager and fund proxy voting filings via EFTS search and Archives XML/HTML parsing with CIKs, report types, vote counts & cover excerpts.",
        default_input={
            "formFilter": "ALL_NPX",
            "dateRange": "1y",
            "includeDocumentSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_NPX", "INITIAL_N_PX", "AMENDED_N_PX_A"],
                    "description": "Filter Form N-PX filings by submission type: 'ALL_NPX' (all N-PX, N-PX/A, and N-PXCR filings), 'INITIAL_N_PX' (exact initial 'N-PX' filings only), or 'AMENDED_N_PX_A' (amended '/A' filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text query (e.g., 'BlackRock', 'Vanguard', 'say-on-pay', 'Apple'). Leave empty for all matching Form N-PX filings.",
                },
                "managerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and normalized managerName (e.g., 'Vanguard', 'BlackRock', 'Fidelity').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt/enddt parameters.",
                },
                "includeDocumentSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 2 MB of the primary XML or HTML filing from SEC Archives to extract reportType, confidential omission metadata, sampled <proxyTable>/<proxyVotingRecord> row count, and a clean summaryExcerpt (up to 450 characters).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-PX proxy vote filing records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-cosmetic-events",
        method_name="search_openfda_cosmetic_events",
        title="OpenFDA Cosmetic Adverse Events & MoCRA Reports API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Cosmetic Adverse Events (MoCRA & CFSAN) REST API with clinical outcomes, MedDRA reactions, suspect & concomitant product roles, demographics & ISO dates.",
        default_input={
            "outcomeFilter": "ALL",
            "productRoleFilter": "ALL",
            "dateRange": "all",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "outcomeFilter": {
                    "type": "string",
                    "enum": [
                        "ALL",
                        "Death",
                        "Hospitalization",
                        "Life Threatening",
                        "Other Serious or Important Medical Event",
                        "Disability",
                        "Visited a Health Care Provider",
                        "Visited an ER",
                    ],
                    "description": "Filter cosmetic adverse event reports by clinical outcome (outcomes:\"<val>\"), or choose 'ALL' to include all reported outcomes.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional cosmetic product, reaction, outcome, or report type keyword/phrase (e.g., 'Shampoo', 'Baby Powder', 'Rash', 'Ovarian Cancer'), or explicit openFDA Lucene syntax when a field colon is present.",
                },
                "productRoleFilter": {
                    "type": "string",
                    "enum": ["ALL", "Suspect", "Concomitant"],
                    "description": "Filter reports by cosmetic product role (products.role:\"<val>\"): 'Suspect', 'Concomitant', or 'ALL' for any role.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["all", "5y", "1y"],
                    "description": "Filter reports by latest_received_date window ('all', '5y', or '1y' via latest_received_date:[YYYYMMDD TO YYYYMMDD]).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA cosmetic adverse event records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="worldbank-macro-indicators",
        method_name="fetch_worldbank_macro_indicators",
        title="World Bank WDI Macro & Economic Indicators API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official World Bank World Development Indicators (WDI) REST API v2 macroeconomic & sovereign time-series across GDP, growth, CPI inflation, unemployment, FDI, renewable energy & government debt.",
        default_input={
            "indicatorPreset": "GDP_USD",
            "countryCodes": "USA;CHN;DEU;JPN;GBR;IND;FRA;BRA;CAN;AUS",
            "startYear": 2020,
            "endYear": 2026,
            "dropNullValues": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "indicatorPreset": {
                    "type": "string",
                    "enum": [
                        "GDP_USD",
                        "GDP_GROWTH_PCT",
                        "CPI_INFLATION_PCT",
                        "UNEMPLOYMENT_PCT",
                        "FDI_NET_INFLOWS_PCT_GDP",
                        "RENEWABLE_ENERGY_PCT",
                        "CENTRAL_GOV_DEBT_PCT_GDP",
                        "CUSTOM",
                    ],
                    "description": "Pre-configured World Bank WDI macroeconomic indicator preset, or choose 'CUSTOM' and provide customIndicatorCode.",
                },
                "customIndicatorCode": {
                    "type": "string",
                    "description": "Optional World Bank WDI indicator code (e.g., 'SP.POP.TOTL', 'NY.GDP.PCAP.CD', 'NE.EXP.GNFS.ZS'). When non-empty (or when indicatorPreset is 'CUSTOM'), overrides indicatorPreset.",
                },
                "countryCodes": {
                    "type": "string",
                    "description": "Semicolon-delimited ISO-2/ISO-3 country or aggregate codes (e.g., 'USA;CHN;DEU;JPN;GBR;IND;FRA;BRA;CAN;AUS') or 'all' for every country and region.",
                },
                "startYear": {
                    "type": "integer",
                    "minimum": 1960,
                    "maximum": 2030,
                    "description": "First calendar year (inclusive) to request from the World Bank WDI API (1960 to 2030).",
                },
                "endYear": {
                    "type": "integer",
                    "minimum": 1960,
                    "maximum": 2030,
                    "description": "Last calendar year (inclusive) to request from the World Bank WDI API (1960 to 2030).",
                },
                "dropNullValues": {
                    "type": "boolean",
                    "description": "When enabled, skips country-year rows whose reported value is null (such as unpublished latest-year estimates). Disable to keep null rows.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized World Bank macro indicator records to return and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n-mfp-money-market",
        method_name="scrape_sec_nmfp_money_market",
        title="SEC Form N-MFP3 & N-MFP2 Money Market Funds API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Form N-MFP3 & N-MFP2 monthly money market fund filings via EFTS search and Archives XML parsing with series names, categories, net assets USD, WAM/WAL days & liquidity ratios.",
        default_input={
            "formFilter": "ALL_NMFP",
            "dateRange": "90d",
            "parseXmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_NMFP", "N_MFP3", "N_MFP2"],
                    "description": "SEC Form N-MFP scope: 'ALL_NMFP' (N-MFP3, N-MFP2 & /A amendments), 'N_MFP3' (Form N-MFP3 & N-MFP3/A), or 'N_MFP2' (historical Form N-MFP2 & N-MFP2/A).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'Treasury', 'Fidelity', 'BlackRock', 'JPMorgan'). Leave empty to retrieve all recent money market fund filings.",
                },
                "seriesFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, EFTS display_names, and XML seriesName.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS startdt/enddt bounds.",
                },
                "parseXmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 3 MB of each filing's primary SEC Archives XML to extract seriesName, fundCategory, totalNetAssetsUsd, wamDays, walDays, dailyLiquidAssetsPct, weeklyLiquidAssetsPct, and portfolioHoldingsCount.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-MFP records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-protocol-incidents",
        method_name="fetch_defillama_protocol_incidents",
        title="DefiLlama DeFi Protocol Incidents & Hacks Risk API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Hacks Registry REST API for DeFi protocol security incidents, bridge exploits & rugpulls with USD loss, returned funds, net loss, chains, smart contract languages & post-mortems.",
        default_input={
            "sortBy": "DATE_DESC",
            "bridgeOnly": False,
            "minLossUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "LOSS_DESC"],
                    "description": "Sort incidents descending by incident date (newest first) or gross USD loss (highest first).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matching protocol name, classification, technique, or post-mortem description (e.g., 'Euler', 'Flash Loan', 'Poly Network', 'Multisig').",
                },
                "classificationFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter on incident classification (e.g., 'Access Control', 'Bridge', 'Oracle', 'Reentrancy', 'Rugpull').",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain name filter matching affected chains (e.g., 'Ethereum', 'BSC', 'Solana', 'Arbitrum').",
                },
                "bridgeOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only cross-chain bridge security incidents (bridgeHack == true).",
                },
                "minLossUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum gross USD loss threshold (>= 0). Set to 0 to include incidents of all sizes, including unquantified incidents.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DeFi incident records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-tobacco-problems",
        method_name="search_openfda_tobacco_problems",
        title="OpenFDA Tobacco Product Problems & Reports API",
        category="Healthcare & Compliance",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Tobacco Problem Reports REST API for CTP e-cigarette/vaping & tobacco defects, reported health problems, product issues & non-user exposure flags.",
        default_input={
            "nonuserAffectedFilter": "ALL",
            "minHealthProblems": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "nonuserAffectedFilter": {
                    "type": "string",
                    "enum": ["ALL", "Yes", "No"],
                    "description": "Filter tobacco problem reports by whether a non-user / bystander was affected (nonuser_affected:\"Yes\" or nonuser_affected:\"No\"), or select 'ALL' to include all reports.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matched across tobacco_products, reported_health_problems, reported_product_problems, and report_id (e.g., 'burn', 'vaping', 'fire', 'Seizures'), or explicit openFDA Lucene syntax when a field colon is present (e.g., 'tobacco_products:\"Cigarette\" AND number_health_problems:[2 TO *]').",
                },
                "productKeyword": {
                    "type": "string",
                    "description": "Optional tobacco product keyword or phrase filter applied to tobacco_products (e.g., 'Electronic cigarette', 'Cigarette', 'Oral nicotine', 'Cigar'). Leave empty for all tobacco products.",
                },
                "minHealthProblems": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Minimum number of reported health problems per report (number_health_problems:[N TO *], from 0 to 100). Set to 0 to include reports with zero or unreported health problems.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA tobacco problem records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-daily-yield-curve",
        method_name="fetch_treasury_daily_yield_curve",
        title="US Treasury Daily Par Yield Curve & Spreads API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Department of the Treasury Daily Par Yield Curve rates (1 Mo through 30 Yr) with automatic multi-year walking, date filtering, sorting & 10Y-2Y / 10Y-3M spread calculation.",
        default_input={
            "year": 0,
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "year": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 2030,
                    "description": "Target calendar year (1990 to 2030), or 0 to auto-walk backwards from the current UTC year across preceding years until maxRecords or startDate is satisfied.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum observation date in YYYY-MM-DD format (e.g., '2025-12-15'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum observation date in YYYY-MM-DD format (e.g., '2026-12-16'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC"],
                    "description": "Chronological output order: 'DATE_DESC' (newest trading day first) or 'DATE_ASC' (oldest trading day first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized daily yield curve records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-dex-volumes",
        method_name="fetch_defillama_dex_volumes",
        title="DefiLlama DEX Volumes & Protocol Metrics API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama DEXs Overview REST API across 1,700+ decentralized exchanges, aggregators & trading venues with 24h/7d/30d/all-time USD volumes, % changes & multi-chain breakdowns.",
        default_input={
            "sortBy": "VOLUME_24H_DESC",
            "minVolume24h": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["VOLUME_24H_DESC", "VOLUME_7D_DESC", "VOLUME_30D_DESC", "CHANGE_7D_DESC"],
                    "description": "Sort matched DEX protocols descending by 24h volume, 7d volume, 30d volume, or 7d percentage change (nulls placed last).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matching protocol name, displayName, slug, module, or category (e.g., 'Uniswap', 'Curve', 'Aero', 'Orca').",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Solana', 'Ethereum', 'Base', 'Arbitrum', 'BSC').",
                },
                "categoryFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive protocol category filter (e.g., 'Dexs', 'DEX Aggregator', 'Derivatives', 'Prediction Market').",
                },
                "minVolume24h": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum 24-hour trading volume in USD (0 or greater). Set to 0 to include protocols of all volume sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DefiLlama DEX volume records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-abs-ee-securitizations",
        method_name="scrape_sec_absee_securitizations",
        title="SEC Form ABS-EE Asset-Backed Securitizations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form ABS-EE & ABS-EE/A asset-backed securitization filings via EFTS search and Archives parsing with trust names, co-filing entities, reporting periods, asset-class detection & cover excerpts.",
        default_input={
            "formFilter": "ALL_ABSEE",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_ABSEE", "INITIAL_ABS_EE", "AMENDED_ABS_EE_A"],
                    "description": "SEC Form ABS-EE submission filter: all ABS-EE filings (initial and /A amendments), initial ABS-EE filings only, or amended ABS-EE/A filings only.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Auto', 'Mortgage', 'Ford', 'Santander', 'Ally'). Leave empty for all ABS-EE securitization filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against entityName, coFilingEntities, and EFTS display_names (e.g., 'Ford', 'CarMax', 'Santander', 'GM Financial', 'Ally', 'BMO').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) for SEC Form ABS-EE filings, mapped to custom startdt/enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 500 KB of only the primary cover .htm/.xml filing document (never downloading 50MB+ EX-102 loan tapes) to extract summaryExcerpt (up to 450 chars) and detectedAssetClass.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form ABS-EE securitization records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n-2-closed-end-funds",
        method_name="scrape_sec_n2_closed_end_funds",
        title="SEC Form N-2 Closed-End Funds & BDC Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form N-2, N-2/A, N-2ASR & N-2 POSASR closed-end fund, interval fund and BDC registration filings via EFTS search and Archives HTML parsing with tickers, interval/BDC flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_N2",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_N2", "INITIAL_N2", "AUTOMATIC_SHELF_N2ASR"],
                    "description": "SEC Form N-2 registration scope: 'ALL_N2' (N-2, N-2/A, N-2ASR, and N-2 POSASR), 'INITIAL_N2' (initial Form N-2 filings only), or 'AUTOMATIC_SHELF_N2ASR' (WKSI automatic shelf N-2ASR and N-2 POSASR filings).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'private credit', 'interval', 'AI', 'CLO', or advisor name). Leave empty to retrieve all recent Form N-2 filings.",
                },
                "fundFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against fundName and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form N-2 filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 2 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect interval fund / closed-end / BDC / tender offer structure keywords (mentionsIntervalOrBdc).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-2 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="noaa-space-weather-alerts",
        method_name="fetch_noaa_space_weather_alerts",
        title="NOAA Space Weather Alerts, Solar Storms & G/S/R Scales",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US NOAA Space Weather Prediction Center (SWPC) alerts, warnings, watches & summaries with alert kinds, G/S/R severity scales, UTC timestamps, impact summaries & message excerpts.",
        default_input={
            "alertKindFilter": "ALL",
            "scaleCategory": "ALL",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "alertKindFilter": {
                    "type": "string",
                    "enum": ["ALL", "ALERT", "WARNING", "WATCH", "SUMMARY"],
                    "description": "Filter SWPC bulletins by message type: 'ALL', 'ALERT' (threshold reached), 'WARNING' (imminent event), 'WATCH' (predicted storm), or 'SUMMARY'.",
                },
                "scaleCategory": {
                    "type": "string",
                    "enum": ["ALL", "GEOMAGNETIC_G", "SOLAR_RADIATION_S", "RADIO_BLACKOUT_R"],
                    "description": "Optional NOAA Space Weather Scale category filter: 'ALL', 'GEOMAGNETIC_G' (G1-G5), 'SOLAR_RADIATION_S' (S1-S5), or 'RADIO_BLACKOUT_R' (R1-R5).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching headline, messageCode, productId, or messageExcerpt (e.g., 'Geomagnetic', 'WATA20', 'Electron', 'GOES').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized NOAA space weather alert records to extract and push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="cran-r-packages-analytics",
        method_name="search_cran_r_packages_analytics",
        title="CRAN R Packages & Maintainers Analytics API",
        category="B2B Enrichment & Security",
        price_per_item_usd=0.002,
        description="Official R-Hub cranlogs & crandb REST APIs for CRAN R package download rankings, maintainer names & emails, Author ORCID IDs, licenses, publication dates & homepage links.",
        default_input={
            "period": "last-week",
            "minDownloads": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "period": {
                    "type": "string",
                    "enum": ["last-day", "last-week", "last-month"],
                    "description": "Download aggregation window for cranlogs metrics ('last-day', 'last-week', or 'last-month').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional exact CRAN package slug (e.g., 'ggplot2'), comma-separated exact package names (e.g., 'ggplot2, dplyr, data.table'), or keyword substring matched against top 100 CRAN packages. Leave empty for top downloaded CRAN packages.",
                },
                "minDownloads": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100000000,
                    "description": "Minimum download count required for the selected period (0 to 100,000,000). Set to 0 to include all matching packages.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of normalized CRAN R package records to extract and push to the dataset (1 to 100).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="fed-h15-interest-rates",
        method_name="fetch_fed_h15_interest_rates",
        title="Federal Reserve H.15 Treasury Yield Curve & Rates API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Federal Reserve Board H.15 Data Download Program (DDP) daily US Treasury Constant Maturity yield curve rates (1Mo to 30Yr), 10Y-2Y curve spreads in bps, holiday filtering & ISO dates.",
        default_input={
            "sortBy": "DATE_DESC",
            "skipHolidayRows": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC"],
                    "description": "Sort extracted H.15 yield curve observations by recordDate descending ('DATE_DESC', newest first) or ascending ('DATE_ASC', oldest first).",
                },
                "skipHolidayRows": {
                    "type": "boolean",
                    "description": "When enabled (default), omits Federal Reserve bank holiday observations where all 11 maturity columns report 'ND' (no data). Disable to include holiday rows with null yields and isMarketHoliday=true.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum observation date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum observation date in YYYY-MM-DD format (e.g., '2026-12-15'). Leave blank for no upper date bound.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Federal Reserve H.15 yield curve records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-f6-adr-depositary-receipts",
        method_name="scrape_sec_f6_adr_depositary_receipts",
        title="SEC Form F-6 ADR Depositary Receipts Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form F-6, F-6/A, F-6EF & F-6 POS American Depositary Receipt (ADR) filings via EFTS search and Archives HTML parsing with issuer CIKs, depositary banks, co-filing entities, SICs & cover excerpts.",
        default_input={
            "formFilter": "ALL_F6",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_F6", "F6_STANDARD", "F6EF_IMMEDIATE"],
                    "description": "SEC Form F-6 registration scope: 'ALL_F6' (F-6, F-6/A, F-6EF, and F-6 POS), 'F6_STANDARD' (standard F-6 and F-6/A amendments), or 'F6EF_IMMEDIATE' (immediate-effective F-6EF filings).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query (e.g., 'ADR', 'Japan', 'Brazil', 'Citibank', or company name). Leave empty for all matching Form F-6 ADR filings.",
                },
                "bankOrIssuerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names, issuerName, and depositaryBank (e.g., 'Citibank', 'BANK OF NEW YORK', 'JPMorgan', 'Deutsche Bank', or 'Nissan').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped cleanly to custom startdt and enddt bounds.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (via candidate CIK fallback across all co-filing CIKs) to extract a clean cover-page summaryExcerpt (up to 450 chars).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form F-6 ADR records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="reactome-biotech-diseases",
        method_name="search_reactome_biotech_diseases",
        title="Reactome Biotech Diseases & Human Pathways API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official EMBL-EBI / OICR Reactome ContentService REST API for curated DOID/SYMP disease ontology definitions, synonyms & top-level human/species signaling pathways with PathwayBrowser URLs.",
        default_input={
            "datasetMode": "DISEASES",
            "requireDefinition": False,
            "speciesId": "9606",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "datasetMode": {
                    "type": "string",
                    "enum": ["DISEASES", "HUMAN_TOP_PATHWAYS"],
                    "description": "Reactome ContentService endpoint to query: 'DISEASES' (curated DOID/SYMP disease ontology definitions) or 'HUMAN_TOP_PATHWAYS' (top-level signaling and metabolic pathways for the target species).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter applied across displayName, definition, identifier, and stableId (e.g., 'carcinoma', 'DOID', 'Autophagy', 'R-HSA-9612973').",
                },
                "requireDefinition": {
                    "type": "boolean",
                    "description": "When enabled, excludes Reactome entries whose normalized definition text is missing or empty.",
                },
                "speciesId": {
                    "type": "string",
                    "description": "Optional NCBI taxonomy ID or species name used when datasetMode is 'HUMAN_TOP_PATHWAYS' (e.g., '9606' for Homo sapiens, '10090' for Mus musculus).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Reactome records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-fees-revenue",
        method_name="fetch_defillama_fees_revenue",
        title="DefiLlama Protocol Fees & Revenue API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Fees & Revenue REST API across 3,400+ DeFi protocols and blockchains with 24h/7d/30d/all-time USD protocol fees & revenue, 1d/7d % changes & multi-chain breakdowns.",
        default_input={
            "sortBy": "FEES_24H_DESC",
            "minFees24h": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["FEES_24H_DESC", "REVENUE_24H_DESC", "FEES_30D_DESC", "REVENUE_30D_DESC"],
                    "description": "Sort matched protocols descending by 24h fees, 24h revenue, 30d fees, or 30d revenue (nulls placed last).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matching protocol name, displayName, slug, or category (e.g., 'Uniswap', 'Aave', 'Tether', 'Hyperliquid').",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base').",
                },
                "categoryFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive protocol category filter (e.g., 'Dexs', 'Chain', 'Lending', 'Derivatives', 'Liquid Staking').",
                },
                "minFees24h": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum 24-hour protocol fees in USD (0 or greater). Set to 0 to include protocols of all fee sizes.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DefiLlama fees & revenue records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-497k-fund-prospectuses",
        method_name="scrape_sec_497k_fund_prospectuses",
        title="SEC Form 497K Mutual Fund & ETF Summary Prospectuses API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 497K mutual fund and ETF summary prospectuses via EFTS search and Archives HTML parsing with CIKs, trust names, tickers, file numbers, expense ratio hints & cover excerpts.",
        default_input={
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', or '30d').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Vanguard', 'BlackRock', 'Artificial Intelligence'). Leave empty to retrieve all recent Form 497K filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and parsed fundTrustName (e.g., 'WisdomTree', 'BlackRock', 'T. Rowe Price').",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497K HTML document to extract summaryExcerpt (up to 450 chars) and conservative detectedExpenseHint (Total Annual Fund Operating Expenses %).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 497K fund prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="noaa-ndbc-marine-buoys",
        method_name="fetch_noaa_ndbc_marine_buoys",
        title="NOAA NDBC Marine Buoys, Wave Heights & Ocean Observations",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official NOAA National Data Buoy Center (NDBC) live global marine buoy observations with wave heights, dominant wave periods, wind speeds/gusts, barometric pressure, air/water temperatures & coordinates.",
        default_input={
            "sortBy": "WAVE_HEIGHT_DESC",
            "minWaveHeightMeters": 0,
            "minWindSpeedMps": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["WAVE_HEIGHT_DESC", "WIND_SPEED_DESC", "STATION_ASC"],
                    "description": "Sort matched marine buoy observations by significant wave height descending, wind speed descending, or station ID ascending (null values always placed last).",
                },
                "stationFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring or exact station ID filter (e.g., '410' for US East Coast buoys, '460' for Pacific buoys, or '44137' for a single buoy).",
                },
                "minWaveHeightMeters": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 50,
                    "description": "Minimum significant wave height in meters (0 to 50). Set to 0 to include all stations regardless of wave height availability.",
                },
                "minWindSpeedMps": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 150,
                    "description": "Minimum sustained wind speed in meters per second (0 to 150). Set to 0 to include all stations regardless of wind speed availability.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 800,
                    "description": "Maximum number of normalized marine buoy observation records to extract and push to the dataset (1 to 800).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="usgs-water-streamflow",
        method_name="fetch_usgs_water_streamflow",
        title="USGS Water Streamflow & River Gauge API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US Geological Survey (USGS) Water Services Instantaneous Values API for live US river streamflow (discharge ft3/s) & gage height (ft) telemetry, coordinates, timestamps & quality flags.",
        default_input={
            "stateCode": "CA",
            "parameterType": "DISCHARGE_CFS",
            "minValue": 0,
            "sortBy": "VALUE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "stateCode": {
                    "type": "string",
                    "description": "2-letter ASCII US state code (e.g., 'CA', 'TX', 'WA', 'NY', 'FL'). Defaults to 'CA'.",
                },
                "parameterType": {
                    "type": "string",
                    "enum": ["DISCHARGE_CFS", "GAGE_HEIGHT_FT"],
                    "description": "USGS instantaneous parameter to retrieve: 'DISCHARGE_CFS' (parameterCd 00060, streamflow in ft3/s) or 'GAGE_HEIGHT_FT' (parameterCd 00065, water stage in ft).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against station name (siteName) or 8-digit+ USGS station identifier (siteCode), e.g., 'SACRAMENTO' or '11447650'.",
                },
                "minValue": {
                    "type": "number",
                    "minimum": 0,
                    "description": "Optional minimum threshold for latestValue (in ft3/s for discharge or ft for gage height). Values > 0 filter to stations with a finite reading >= minValue; set to 0 to include all stations.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["VALUE_DESC", "SITE_ASC"],
                    "description": "Order returned gauge records by highest reading first ('VALUE_DESC', with null readings placed last) or ascending USGS site code ('SITE_ASC').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized USGS water gauge records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-mts-outlays",
        method_name="fetch_treasury_mts_outlays",
        title="US Treasury MTS Table 5 Federal Outlays API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 5) REST API v1 for monthly US federal government outlays, applicable receipts & net outlays by agency and budget classification.",
        default_input={
            "dataTypeFilter": "ALL",
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dataTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "DETAIL_D", "TOTAL_T"],
                    "description": "Filter MTS Table 5 rows by Fiscal Data data_type_cd: 'ALL' (Details, Totals & Section Headers), 'DETAIL_D' (Detail line items only, data_type_cd=D), or 'TOTAL_T' (Subtotal and total rows only, data_type_cd=T).",
                },
                "classificationFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Defense', 'Medicare', 'Social Security', 'Interest', 'Energy'). Leave blank for all classifications.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,print_order_nbr) or 'DATE_ASC' (record_date,print_order_nbr).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized US Treasury MTS Table 5 outlay records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-options-volumes",
        method_name="fetch_defillama_options_volumes",
        title="DefiLlama On-Chain Options Volumes & Protocol Metrics API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Options Overview REST API for live 24h, 7d, 30d & all-time on-chain options trading volumes, % changes & multi-chain coverage across decentralized options protocols.",
        default_input={
            "sortBy": "VOLUME_30D_DESC",
            "minVolume30d": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["VOLUME_30D_DESC", "VOLUME_24H_DESC", "VOLUME_7D_DESC", "VOLUME_ALL_TIME_DESC"],
                    "description": "Sort matched on-chain options protocols descending by 30d volume, 24h volume, 7d volume, or all-time volume (nulls placed last).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matching protocol name, displayName, slug, module, or category (e.g., 'Derive', 'Paradex', 'Aevo', 'Hegic').",
                },
                "chainFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Ethereum', 'Arbitrum', 'Base', 'Hyperliquid L1').",
                },
                "minVolume30d": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum trailing 30-day trading volume in USD (0 or greater). Set to 0 to include protocols of all volume tiers.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "description": "Maximum number of normalized DefiLlama options volume records to push to the dataset (1 to 200).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-buybacks-operations",
        method_name="fetch_treasury_buybacks_operations",
        title="US Treasury Buybacks Operations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data API v1 for US Treasury buyback operations across Liquidity Support & Cash Management programs (Nominal Coupons & TIPS) with maturity buckets & bid-to-accept ratios.",
        default_input={
            "operationTypeFilter": "ALL",
            "securityTypeFilter": "ALL",
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "operationTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "Liquidity Support", "Cash Management"],
                    "description": "Filter buyback operations by program type: 'ALL', 'Liquidity Support', or 'Cash Management'.",
                },
                "securityTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "Nominal Coupons", "TIPS"],
                    "description": "Filter buyback operations by eligible US Treasury security class: 'ALL', 'Nominal Coupons', or 'TIPS'.",
                },
                "maturityFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring match against maturity_bucket (e.g., '5Y to 7Y', '10Y to 20Y', '20Y to 30Y', '1Mo to 2Y'). Leave blank for all maturity buckets.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum operation_date in YYYY-MM-DD format (e.g., '2024-05-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum operation_date in YYYY-MM-DD format (e.g., '2026-12-31'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest operation_date first) or 'DATE_ASC' (oldest operation_date first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized US Treasury buyback operation records to extract and push to the dataset (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n8f-fund-liquidations",
        method_name="scrape_sec_n8f_fund_liquidations",
        title="SEC Form N-8F Fund Liquidations & Deregistrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form N-8F, N-8F/A, N-8F NTC & N-8F ORDR fund liquidation, merger & deregistration filings via EFTS search and Archives HTML parsing with CIKs, file numbers, closure reasons & excerpts.",
        default_input={
            "formFilter": "ALL_N8F",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_N8F", "INITIAL_N_8F", "AMENDED_N_8F_A", "NOTICE_N_8F_NTC"],
                    "description": "SEC Form N-8F scope: 'ALL_N8F' (N-8F, N-8F/A, N-8F NTC, and N-8F ORDR), 'INITIAL_N_8F' (initial Form N-8F applications only), 'AMENDED_N_8F_A' (Form N-8F/A amendments only), or 'NOTICE_N_8F_NTC' (SEC staff N-8F NTC notices only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'ETF', 'liquidation', 'merger', 'Trust', or advisor name). Leave empty to retrieve all recent Form N-8F filings.",
                },
                "fundFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against fundName and EFTS display_names (e.g., 'BlackRock', 'Lord Abbett', 'Trust').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form N-8F filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/XML document to extract a clean summaryExcerpt (up to 450 chars) and detect closure reason hint (Liquidation, Merger / Reorganization, or Fewer than 100 Shareholders).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-8F records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-40f-canadian-filings",
        method_name="scrape_sec_40f_canadian_filings",
        title="SEC Form 40-F Canadian Filings & MJDS API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 40-F & 40-F/A Canadian MJDS annual reports and registrations via EFTS search and Archives HTML parsing with CIKs, tickers, SIC codes, exchange hints & cover excerpts.",
        default_input={
            "formFilter": "ALL_40F",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_40F", "INITIAL_40F", "AMENDED_40F_A"],
                    "description": "Form 40-F scope to extract: 'ALL_40F' (40-F & 40-F/A), 'INITIAL_40F' (initial 40-F annual reports & registrations only), or 'AMENDED_40F_A' (40-F/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'mining', 'Royal Bank', 'oil', 'Shopify', or a ticker symbol. Leave empty to retrieve all recent Form 40-F filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers and co-registrant names).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt/enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, fetches each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3)) to extract cover-page summaryExcerpt (up to 450 chars) and detectedExchangeHint (New York Stock Exchange, Nasdaq, NYSE American, or Toronto Stock Exchange).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 40-F records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-8a12b-exchange-listings",
        method_name="scrape_sec_8a12b_exchange_listings",
        title="SEC Form 8-A12B Exchange Listings & ETF Registrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 8-A12B & 8-A12B/A national securities exchange listing registrations for IPOs, ETFs, debt & dual-listings via EFTS search and Archives HTML parsing with CIKs, tickers, SICs, target exchanges & cover excerpts.",
        default_input={
            "formFilter": "ALL_8A12B",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_8A12B", "INITIAL_8A12B", "AMENDED_8A12B_A"],
                    "description": "SEC Form 8-A Section 12(b) filing scope: 'ALL_8A12B' (8-A12B & 8-A12B/A amendments), 'INITIAL_8A12B' (initial 8-A12B registrations only), or 'AMENDED_8A12B_A' (8-A12B/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'Nasdaq', 'New York Stock Exchange', 'Cboe', 'NYSE Arca', 'ETF', or issuer name). Leave empty to retrieve all recent Form 8-A12B listings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 8-A12B filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect the target listing exchange (detectedExchange).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 8-A12B records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-n14-fund-mergers",
        method_name="scrape_sec_n14_fund_mergers",
        title="SEC Form N-14 Fund Mergers & Reorganizations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form N-14 & N-14/A mutual fund & ETF merger, reorganization and conversion filings via EFTS search and Archives HTML parsing with CIKs, fund trust names, tickers, locations & cover excerpts.",
        default_input={
            "formFilter": "ALL_N14",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_N14", "INITIAL_N14", "AMENDED_N14_A"],
                    "description": "Form N-14 filing scope: 'ALL_N14' (both initial N-14 and amended N-14/A filings), 'INITIAL_N14' (initial N-14 registrations only), or 'AMENDED_N14_A' (amended N-14/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'reorganization', 'ETF', 'acquiring', 'merger', 'conversion'). Leave empty to retrieve all matching Form N-14 filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and parsed fundTrustName (matches fund trust name, series registrant, or listed ticker).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsReorgOrConversion.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form N-14 fund merger registration records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-historical-debt",
        method_name="fetch_treasury_historical_debt",
        title="US Treasury Historical Debt Outstanding API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data REST API v2 for 238+ years of annual US national debt (1790-present) with USD & trillions scaling, chronological YoY dollar change, growth percentage, fiscal year filtering & sorting.",
        default_input={
            "startYear": 1789,
            "endYear": 2030,
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "startYear": {
                    "type": "integer",
                    "minimum": 1789,
                    "maximum": 2030,
                    "description": "Inclusive minimum fiscal year to return (1789 to 2030). Chronological YoY deltas are still computed against prior fiscal years before filtering.",
                },
                "endYear": {
                    "type": "integer",
                    "minimum": 1789,
                    "maximum": 2030,
                    "description": "Inclusive maximum fiscal year to return (1789 to 2030).",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC"],
                    "description": "Output chronological sort order: 'DATE_DESC' (most recent fiscal year first) or 'DATE_ASC' (oldest fiscal year first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 300,
                    "description": "Maximum number of normalized US Treasury Historical Debt records to push to the dataset (1 to 300).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s8-employee-equity-plans",
        method_name="scrape_sec_s8_employee_equity_plans",
        title="SEC Form S-8 Employee Equity & ESPP Plans API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form S-8 & S-8 POS employee equity incentive, stock option, RSU and ESPP registration filings via EFTS search and Archives HTML parsing with CIKs, multi-tickers, SICs, plan flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_S8",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_S8", "INITIAL_S8", "POST_EFF_POS"],
                    "description": "SEC Form S-8 registration scope: 'ALL_S8' (both initial S-8 and post-effective S-8 POS), 'INITIAL_S8' (initial Form S-8 only), or 'POST_EFF_POS' (post-effective S-8 POS amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Omnibus', 'Equity Incentive', 'Employee Stock Purchase', or company/ticker). Leave empty for all matching S-8 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names and parsed companyName (matches registrant name or listed ticker).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing HTML document to extract summaryExcerpt (up to 450 chars) and mentionsIncentiveOrEspp.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form S-8 equity plan registration records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="aviationweather-sigmet-hazards",
        method_name="fetch_aviationweather_sigmet_hazards",
        title="Aviation Weather SIGMET & AIRMET Hazards API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US NOAA/FAA Aviation Weather Center API for live international SIGMETs and domestic US SIGMET/AIRMET flight hazards (volcanic ash, thunderstorms, turbulence, icing) with altitudes, polygon centroids & raw WMO bulletins.",
        default_input={
            "feedMode": "ALL_HAZARDS",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "feedMode": {
                    "type": "string",
                    "enum": ["ALL_HAZARDS", "INTERNATIONAL_SIGMET", "DOMESTIC_AIRSIGMET"],
                    "description": "Select which NOAA Aviation Weather Center feed(s) to query: 'ALL_HAZARDS' (both international SIGMETs and domestic US SIGMET/AIRMETs), 'INTERNATIONAL_SIGMET' (/api/data/isigmet), or 'DOMESTIC_AIRSIGMET' (/api/data/airsigmet).",
                },
                "hazardFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against hazard code, qualifier, or raw WMO bulletin (e.g., 'VA', 'CONVECTIVE', 'TURB', 'ICE', 'MTW', 'TS', 'FUEGO').",
                },
                "icaoFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive filter matched against issuing MWO ICAO code, FIR ID, or FIR name (e.g., 'MHTG', 'KKCI', 'EGRR', 'SHANWICK', 'CENTRAL AMERICAN').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized, deduplicated SIGMET/AIRMET hazard records to push to the dataset, sorted newest receipt time first (1 to 500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-11k-benefit-plan-reports",
        method_name="scrape_sec_11k_benefit_plan_reports",
        title="SEC Form 11-K Employee Benefit Plans API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 11-K & 11-K/A annual employee benefit, 401(k), savings and ESOP plan filings via EFTS search and Archives HTML parsing with CIKs, tickers, SICs, report periods, 401(k) flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_11K",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_11K", "INITIAL_11K", "AMENDED_11K_A"],
                    "description": "SEC Form 11-K filing scope: 'ALL_11K' (11-K & 11-K/A amendments), 'INITIAL_11K' (initial 11-K filings only), or 'AMENDED_11K_A' (11-K/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., '401(k)', 'Savings Plan', 'Retirement', 'Fidelity', 'Vanguard'). Leave empty to retrieve all recent Form 11-K filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 11-K filing dates.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect 401(k), savings plan, profit sharing, or ESOP keywords (mentions401kOrSavingsPlan).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 11-K records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-device-classification",
        method_name="search_openfda_device_classification",
        title="OpenFDA Medical Device Classification API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Device Classification REST API for medical device product codes, classes (I/II/III), implant/life-support flags, GMP exemptions, specialty panels, 21 CFR regulations, definitions & linked 510(k) numbers.",
        default_input={
            "deviceClassFilter": "ALL",
            "implantOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "deviceClassFilter": {
                    "type": "string",
                    "enum": ["ALL", "1", "2", "3"],
                    "description": "Filter by FDA medical device regulatory class: 'ALL' (all classes), '1' (Class I), '2' (Class II), or '3' (Class III).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional device keyword, product code, or CFR regulation (e.g., 'stent', 'catheter', '870.4290') matching device_name, definition, product_code, and regulation_number, or raw openFDA Lucene syntax when a field colon is present (e.g., 'product_code:\"NAC\" OR review_panel:\"CV\"').",
                },
                "implantOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only implantable medical devices (implant_flag:\"Y\").",
                },
                "medicalSpecialty": {
                    "type": "string",
                    "description": "Optional FDA medical specialty code or description substring (e.g., 'CV', 'Cardiovascular', 'Orthopedic', 'Radiology', 'General Hospital'). Leave empty for all specialties.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA device classification records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-pre14a-proxy-contests",
        method_name="scrape_sec_pre14a_proxy_contests",
        title="SEC Form PRE 14A Preliminary Proxy & Contest Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form PRE 14A, PREC14A, PREN14A & PREM14A preliminary proxy statements, activist proxy contests, and M&A merger proxies via EFTS search and Archives HTML parsing with tickers, co-filing entities, cover summaries & contested/merger flags.",
        default_input={
            "formFilter": "ALL_PRE14A",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_PRE14A", "STANDARD_PRE_14A", "CONTESTED_PREC14A", "MERGER_PREM14A"],
                    "description": "Preliminary proxy scope: 'ALL_PRE14A' (PRE 14A, PREC14A, PREN14A, and PREM14A), 'STANDARD_PRE_14A' (standard PRE 14A), 'CONTESTED_PREC14A' (contested PREC14A and dissident PREN14A), or 'MERGER_PREM14A' (merger proxy PREM14A).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger', 'board', 'activist', 'white proxy card'). Leave empty to retrieve all matching preliminary proxy filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against joined SEC EFTS display_names and parsed companyName (matches issuer, activist/dissident co-filer, or ticker).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and isContestedOrMerger.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form PRE 14A preliminary proxy records to extract and push (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-form3-initial-insiders",
        method_name="scrape_sec_form3_initial_insiders",
        title="SEC Form 3 Initial Insider Ownership API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.0035,
        description="Live US SEC EDGAR Form 3 & 3/A initial beneficial ownership filings for new corporate officers, directors & 10% owners via EFTS search and Ownership XML parsing with holdings, share counts & security titles.",
        default_input={
            "formFilter": "ALL_FORM3",
            "roleFilter": "ALL",
            "dateRange": "7d",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_FORM3", "INITIAL_3", "AMENDED_3A"],
                    "description": "Form 3 filing scope: 'ALL_FORM3' (both 3 & 3/A amendments), 'INITIAL_3' (initial Form 3 filings only), or 'AMENDED_3A' (Form 3/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EFTS full-text search query (e.g., 'Chief Executive Officer', 'Director', 'NVDA', or 'Funds'). Leave empty to retrieve all recent Form 3 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against issuer company name, issuer ticker, and EFTS display_names.",
                },
                "roleFilter": {
                    "type": "string",
                    "enum": ["ALL", "OFFICER", "DIRECTOR", "TEN_PERCENT_OWNER"],
                    "description": "Filter extracted Form 3 records by parsed XML reporting owner relationship: 'ALL', 'OFFICER', 'DIRECTOR', or 'TEN_PERCENT_OWNER'.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 3 filing dates.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 3 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-mspd-debt-summary",
        method_name="fetch_treasury_mspd_debt_summary",
        title="US Treasury MSPD Public Debt Summary API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data REST API v1 for Monthly Statement of the Public Debt (MSPD Table 1) summary records across Marketable & Nonmarketable securities, debt held by the public, intragovernmental holdings & total debt outstanding.",
        default_input={
            "securityTypeFilter": "ALL",
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "securityTypeFilter": {
                    "type": "string",
                    "enum": ["ALL", "MARKETABLE", "NONMARKETABLE", "TOTAL"],
                    "description": "Filter MSPD Table 1 rows by security type: 'ALL' (all rows), 'MARKETABLE' (Bills, Notes, Bonds, TIPS, FRNs, FFB), 'NONMARKETABLE' (Domestic, SLGS, Savings, Govt Account, Other), or 'TOTAL' (Total Marketable, Total Nonmarketable & Total Public Debt Outstanding).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against securityTypeDesc, securityClassDesc, fiscalPeriod, and recordDate (e.g., 'Bills', 'Notes', 'Inflation-Protected', 'Savings', 'Public Debt', 'FY2027 Q1'). Leave blank for all rows.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC", "TOTAL_DESC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest total_mil_amt first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized Treasury MSPD debt summary records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-sc14d9-takeover-defense",
        method_name="scrape_sec_sc14d9_takeover_defense",
        title="SEC Schedule 14D-9 Takeover Defense & M&A API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Schedule 14D-9 & 14D-9/A takeover defense and board recommendation filings via EFTS search and Archives HTML cover parsing with target tickers, co-filers & conservative board stance classification.",
        default_input={
            "formFilter": "ALL_14D9",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_14D9", "INITIAL_14D9", "AMENDED_14D9A"],
                    "description": "Filter by Schedule 14D-9 submission type: 'ALL_14D9' (both SC 14D9 and SC 14D9/A), 'INITIAL_14D9' (initial SC 14D9 statements only), or 'AMENDED_14D9A' (amended SC 14D9/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'tender offer', 'fairness opinion', 'recommend', or 'reject'). Leave empty to retrieve all matching Schedule 14D-9 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches target company name, co-filing entity, or ticker symbol).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML/XML document (with multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and classify boardRecommendation.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of unique accession Schedule 14D-9 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-debt-to-penny",
        method_name="fetch_treasury_debt_to_penny",
        title="US Treasury Debt to the Penny Daily National Debt API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data REST API v2 for daily US national debt outstanding to the penny with debt held by the public, intragovernmental holdings, trillions normalization, public share % & fiscal period tags.",
        default_input={
            "sortBy": "DATE_DESC",
            "minTotalTrillions": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC", "TOTAL_DESC"],
                    "description": "Sort order for returned records: 'DATE_DESC' (most recent date first), 'DATE_ASC' (oldest date first), or 'TOTAL_DESC' (highest total public debt first).",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave empty for no lower bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-12-31'). Leave empty for no upper bound.",
                },
                "minTotalTrillions": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000,
                    "description": "Optional minimum total public debt outstanding in trillions of USD (e.g., 35 or 40.5). Set to 0 to include all historical amounts.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized US Treasury Debt to the Penny records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-chains-tvl",
        method_name="fetch_defillama_chains_tvl",
        title="DefiLlama Blockchain TVL & Chain Rankings API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Chains v2 REST API for live Total Value Locked (TVL), global TVL rankings, EVM chain IDs, native gas tokens & CoinGecko/CoinMarketCap IDs across 400+ L1 and L2 blockchains.",
        default_input={
            "sortBy": "TVL_DESC",
            "minTvlUsd": 0,
            "evmOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["TVL_DESC", "TVL_ASC", "NAME_ASC"],
                    "description": "Sort matched blockchains descending by TVL (TVL_DESC), ascending by TVL (TVL_ASC), or alphabetically by chain name (NAME_ASC).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching chain name, tokenSymbol, or geckoId (e.g., 'Ethereum', 'Solana', 'ARB', 'Base').",
                },
                "minTvlUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000000,
                    "description": "Minimum Total Value Locked in USD (0 or greater). Set to 0 to include all chains including zero-TVL networks.",
                },
                "evmOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only EVM-compatible chains that have a numeric EVM chainId.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DefiLlama chain TVL records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-device-pma",
        method_name="search_openfda_device_pma",
        title="OpenFDA Medical Device PMA Approvals API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Device Premarket Approval (PMA) REST API for Class III medical device approvals, supplements, decision codes, expedited review flags & advisory committees.",
        default_input={
            "decisionCodeFilter": "ALL",
            "expeditedOnly": False,
            "dateRange": "3y",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "decisionCodeFilter": {
                    "type": "string",
                    "enum": ["ALL", "APPR", "DENY", "WDRN"],
                    "description": "Filter PMA approvals and supplements by FDA decision code ('ALL', 'APPR' for Approved, 'DENY' for Denied, or 'WDRN' for Withdrawn).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matched across trade_name, generic_name, applicant, pma_number, product_code, docket_number, and ao_statement (e.g., 'paclitaxel', 'Medtronic', 'P180040'), or explicit openFDA Lucene syntax when a field colon is present (e.g., 'advisory_committee:\"CV\" AND decision_code:\"APPR\"').",
                },
                "expeditedOnly": {
                    "type": "boolean",
                    "description": "When enabled, filters only PMA submissions granted FDA expedited review status (expedited_review_flag:\"Y\"). Note: set dateRange to 'all' when querying historical expedited approvals prior to the last 3 years.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["1y", "3y", "5y", "all"],
                    "description": "Filter PMA records by decision_date window relative to today ('1y', '3y', '5y', or 'all' for full historical records).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA Device PMA records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-sd-conflict-minerals",
        method_name="scrape_sec_sd_conflict_minerals",
        title="SEC Form SD Conflict Minerals & Specialized Disclosures API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form SD & SD/A conflict minerals (Rule 13p-1) and specialized disclosure filings via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, SICs & cover excerpts.",
        default_input={
            "formFilter": "ALL_SD",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_SD", "INITIAL_SD", "AMENDED_SDA"],
                    "description": "Form SD filing scope: 'ALL_SD' (initial Form SD and Form SD/A amendments), 'INITIAL_SD' (initial Form SD filings only), or 'AMENDED_SDA' (Form SD/A amended filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text search query passed via EFTS q parameter (e.g., 'conflict minerals', 'tin', 'gold', 'smelters', 'Rule 13p-1'). Leave empty to retrieve all recent Form SD filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, SEC EFTS display_names (including stock tickers), and co-filing entities.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsConflictMinerals (Rule 13p-1 / 3TG / tantalum / tungsten / tin / gold cover detection).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form SD records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-10ka-restatements",
        method_name="scrape_sec_10ka_restatements",
        title="SEC Form 10-K/A Restatements & Amendments API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 10-K/A annual report amendments and financial restatements via EFTS search and Archives HTML parsing with CIK, tickers, period of report, explanatory notes & restatement/material weakness flags.",
        default_input={
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'restatement', 'material weakness', 'explanatory note', 'executive compensation', or a company/ticker name. Leave empty for all recent Form 10-K/A filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsRestatementOrWeakness.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 10-K/A records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-device-udi",
        method_name="search_openfda_device_udi",
        title="OpenFDA Medical Device UDI & GUDID API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Device UDI (GUDID) REST API across 5M+ medical devices with brand/manufacturer, model/catalog numbers, MRI safety, commercial distribution status, Rx/OTC flags, product codes & GMDN terms.",
        default_input={
            "mriSafetyFilter": "ALL",
            "commercialStatusFilter": "ALL",
            "rxOnly": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "mriSafetyFilter": {
                    "type": "string",
                    "enum": ["ALL", "MR_SAFE", "MR_CONDITIONAL", "MR_UNSAFE"],
                    "description": "Filter medical devices by FDA GUDID MRI safety designation: 'ALL' (all designations), 'MR_SAFE' ('MR Safe'), 'MR_CONDITIONAL' ('MR Conditional'), or 'MR_UNSAFE' ('MR Unsafe').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional keyword or phrase matched across brand_name, company_name, version_or_model_number, catalog_number, device_description, product_codes.code, and gmdn_terms.name (e.g., 'stent', 'Medtronic', 'pacemaker'), or raw openFDA Lucene syntax when a field colon is present (e.g., 'company_name:\"Zimmer\" AND product_codes.code:\"MBH\"').",
                },
                "commercialStatusFilter": {
                    "type": "string",
                    "enum": ["ALL", "IN_COMMERCIAL_DISTRIBUTION", "NOT_IN_COMMERCIAL_DISTRIBUTION"],
                    "description": "Filter medical devices by GUDID commercial distribution status: 'ALL', 'IN_COMMERCIAL_DISTRIBUTION' ('In Commercial Distribution'), or 'NOT_IN_COMMERCIAL_DISTRIBUTION' ('Not in Commercial Distribution').",
                },
                "rxOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only prescription-only medical devices (is_rx:true).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA device UDI records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-interest-expense",
        method_name="fetch_treasury_interest_expense",
        title="US Treasury Interest Expense on Public Debt API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data REST API v2 for monthly and fiscal year-to-date (FYTD) interest expense on public debt (Notes, Bonds, Bills, TIPS, FRNs, Savings Bonds, SLGS & Govt Account Series) with USD billions normalization.",
        default_input={
            "expenseGroupFilter": "ALL",
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "expenseGroupFilter": {
                    "type": "string",
                    "enum": ["ALL", "MARKETABLE", "NONMARKETABLE"],
                    "description": "Filter US Treasury interest expense rows by debt classification: 'ALL' (all public issues and government account series), 'MARKETABLE' (Treasury Bills, Notes, Bonds, TIPS, FRNs), or 'NONMARKETABLE' (Savings Bonds, SLGS, Domestic/Foreign Series, Govt Account Series).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against expenseCategoryDesc, expenseGroupDesc, expenseTypeDesc, fiscalPeriod, and recordDate (e.g., 'Treasury Notes', 'TIPS', 'Savings Bonds', 'Govt Account', 'FY2027 Q1'). Leave blank for all rows.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC", "EXPENSE_DESC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'EXPENSE_DESC' (highest month_expense_amt first).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized US Treasury interest expense records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-424b3-merger-prospectuses",
        method_name="scrape_sec_424b3_merger_prospectuses",
        title="SEC 424B3 Merger, Resale & Note Prospectuses API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 424B3 merger proxy prospectuses, selling-stockholder resale registrations, and note pricing supplements via EFTS search and Archives HTML parsing with CIK, multi-ticker symbols, co-filing entities, cover summaries & category classification.",
        default_input={
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 424B3 filing dates, mapped cleanly to SEC EFTS custom startdt and enddt.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'selling stockholders', 'merger', 'resale', 'warrants', 'convertible'). Leave empty to retrieve all Form 424B3 prospectuses.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and classify prospectusCategory from cover wording.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 424B3 prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-6k-foreign-current-reports",
        method_name="scrape_sec_6k_foreign_current_reports",
        title="SEC Form 6-K Foreign Issuer Current Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 6-K and 6-K/A foreign private issuer current reports via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, period of report, cover-page excerpts & financial results flags.",
        default_input={
            "formFilter": "ALL_6K",
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_6K", "INITIAL_6K", "AMENDED_6KA"],
                    "description": "Form 6-K scope to extract: 'ALL_6K' (6-K & 6-K/A), 'INITIAL_6K' (initial Form 6-K reports only), or 'AMENDED_6KA' (Form 6-K/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'earnings', 'dividend', 'guidance', 'acquisition', or a ticker/company name. Leave empty for all recent Form 6-K filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsFinancialResults.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 6-K records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-20f-foreign-annual-reports",
        method_name="scrape_sec_20f_foreign_annual_reports",
        title="SEC Form 20-F Foreign Annual Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 20-F and 20-F/A foreign private issuer annual reports via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, SIC, locations, period of report, file numbers, accounting standard (IFRS / US GAAP) & cover excerpts.",
        default_input={
            "formFilter": "ALL_20F",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_20F", "INITIAL_20F", "AMENDED_20FA"],
                    "description": "Form 20-F scope to extract: 'ALL_20F' (20-F & 20-F/A), 'INITIAL_20F' (initial Form 20-F filings only), or 'AMENDED_20FA' (amended Form 20-F/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'IFRS', 'semiconductor', 'ADR', 'biotechnology', or a company/ticker name. Leave empty to retrieve all recent Form 20-F filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and accountingStandard ('IFRS', 'US_GAAP', or null).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 20-F records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-posam-effective-amendments",
        method_name="scrape_sec_posam_effective_amendments",
        title="SEC Form POS AM Post-Effective Amendments API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form POS AM post-effective registration amendments via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, file numbers, underlying S-1/S-3/F-1/S-4 form hints & cover-page summary excerpts.",
        default_input={
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'selling stockholders', 'warrants', 'deregister', 'Form S-1', or a company/ticker name. Leave empty for all recent Form POS AM filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and underlyingFormHint (FORM_S1, FORM_S3, FORM_F1, FORM_S4, or null).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form POS AM records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-424b4-final-prospectuses",
        method_name="scrape_sec_424b4_final_prospectuses",
        title="SEC 424B4 Final IPO & Offering Prospectuses API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 424B4 final IPO and priced offering prospectuses via EFTS search and Archives HTML parsing with CIK, multi-ticker symbols, co-filing entities, cover-page excerpts & IPO prospectus classification.",
        default_input={
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 424B4 filing dates, mapped cleanly to SEC EFTS custom startdt and enddt.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'initial public offering', 'underwriters', 'common stock', 'Nasdaq'). Leave empty to retrieve all Form 424B4 prospectuses.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and detect isIpoProspectus from cover wording.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 424B4 prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-fwp-deal-prospectuses",
        method_name="scrape_sec_fwp_deal_prospectuses",
        title="SEC Form FWP Deal Prospectuses & Term Sheets API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form FWP free writing prospectuses, bond pricing term sheets, bank structured note marketing filings, and equity deal summaries via EFTS search and Archives HTML parsing with CIK, tickers, co-filing entities, dealCategory & cover excerpts.",
        default_input={
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) for SEC Form FWP filing dates, mapped cleanly to SEC EFTS custom startdt and enddt ('1d', '7d', '30d', or '90d').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'pricing term sheet', 'senior notes', 'autocallable', 'Goldman'). Leave empty to retrieve all Form FWP filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form FWP HTML document to extract summaryExcerpt (up to 450 chars) and classify dealCategory conservatively from cover text.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form FWP deal prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-stablecoin-chains",
        method_name="fetch_defillama_stablecoin_chains",
        title="DefiLlama Stablecoin Chains & Dominance API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Stablecoins REST API for live circulating stablecoin supply, multi-peg USD totals, global chain dominance percentages & 1..N rankings across 215+ blockchains.",
        default_input={
            "sortBy": "SUPPLY_DESC",
            "minCirculatingUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["SUPPLY_DESC", "SUPPLY_ASC", "NAME_ASC"],
                    "description": "Sort matched blockchains descending by circulating peggedUSD supply (SUPPLY_DESC), ascending by supply (SUPPLY_ASC), or alphabetically by chain name (NAME_ASC).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching chainName (e.g., 'Ethereum', 'Tron', 'Solana', 'Arbitrum').",
                },
                "minCirculatingUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000000,
                    "description": "Minimum circulating peggedUSD stablecoin supply in USD (0 or greater). Set to 0 to include all chains including zero-supply networks.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized DefiLlama stablecoin chain records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-defm14a-merger-proxies",
        method_name="scrape_sec_defm14a_merger_proxies",
        title="SEC Form DEFM14A M&A Merger Proxy Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form DEFM14A definitive merger & acquisition proxy statements via EFTS search and Archives HTML parsing with stock tickers, co-filing entities, cover-page summary excerpts & merger consideration signals (ALL_CASH, CASH_AND_STOCK, STOCK_FOR_STOCK, MERGER_VOTE).",
        default_input={
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger agreement', 'special meeting', 'per share', 'fairness opinion'). Leave empty to retrieve all matching Form DEFM14A merger proxies.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and classify considerationSignal ('ALL_CASH', 'CASH_AND_STOCK', 'STOCK_FOR_STOCK', or 'MERGER_VOTE').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form DEFM14A merger proxy records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-485bpos-etf-prospectuses",
        method_name="scrape_sec_485bpos_etf_prospectuses",
        title="SEC Form 485BPOS ETF & Mutual Fund Prospectuses API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 485BPOS post-effective ETF and mutual fund prospectus filings via EFTS search and Archives HTML parsing with CIK, fund trust names, tickers, co-filing entities, file numbers, cover-page summaries & ETF detection.",
        default_input={
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', '30d', or '90d').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'iShares', 'Vanguard', 'Active ETF', 'expense ratio'). Leave empty to retrieve all recent Form 485BPOS filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed fundTrustName, coFilingEntities, and tickers (e.g., 'Tidal', 'iShares', 'Vanguard', 'Invesco').",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form 485BPOS HTML document to extract summaryExcerpt (up to 450 chars) and isEtfFiling (checking exchange-traded, ETF, NYSE Arca, Nasdaq, and Cboe BZX).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 485BPOS prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-mts-receipts",
        method_name="fetch_treasury_mts_receipts",
        title="US Treasury MTS Table 4 Federal Receipts API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 4) REST API v1 for monthly US federal government gross receipts, tax refunds, net receipts & FYTD YoY growth by tax and revenue classification.",
        default_input={
            "detailOnly": True,
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "detailOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only granular federal receipt line items (excluding summary total rows and section headers). Disable to include all MTS Table 4 rows (details, subtotals, totals, and section headers).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Income Taxes', 'Customs', 'Excise', 'Estate', 'FICA', 'Universal Service'). Leave blank for all receipt classifications.",
                },
                "startDate": {
                    "type": "string",
                    "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
                },
                "endDate": {
                    "type": "string",
                    "description": "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "DATE_ASC", "NET_RECEIPT_DESC"],
                    "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date), 'DATE_ASC' (record_date), or 'NET_RECEIPT_DESC' (-current_month_net_rcpt_amt).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of normalized US Treasury MTS Table 4 federal receipt records to extract and push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s11-reit-registrations",
        method_name="scrape_sec_s11_reit_registrations",
        title="SEC Form S-11 REIT & Real Estate Registrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form S-11 and S-11/A REIT and real estate registration statements via EFTS search and Archives HTML parsing with CIK, tickers, co-filing entities, SIC, filing dates, REIT strategy hints & cover summaries.",
        default_input={
            "formFilter": "ALL_S11",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_S11", "INITIAL_S11", "AMENDED_S11A"],
                    "description": "SEC Form S-11 registration subset to query: 'ALL_S11' (S-11 and S-11/A), 'INITIAL_S11' (initial S-11 registrations only), or 'AMENDED_S11A' (pre-effective S-11/A amendments only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text SEC EDGAR EFTS query ('q' parameter), such as 'REIT', 'mortgage', 'industrial', 'public offering', or a registrant name. Leave empty to retrieve all matching Form S-11 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary Form S-11 HTML document from SEC Archives (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract a clean summaryExcerpt (up to 450 chars) and conservative reitStrategyHint.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form S-11 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-def14c-info-statements",
        method_name="scrape_sec_def14c_info_statements",
        title="SEC Form DEF 14C Information Statements API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form DEF 14C definitive information statements (written consent actions, reverse splits, M&A mergers, reorgs & fund sub-adviser changes) via EFTS search and Archives HTML parsing with tickers, co-filers, cover summaries & action category signals.",
        default_input={
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'written consent', 'reverse stock split', 'name change', 'merger'). Leave empty to retrieve all matching Form DEF 14C filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and classify actionCategory ('REVERSE_SPLIT_OR_REORG', 'MERGER_OR_SALE', 'FUND_SUBADVISER_OR_GOVERNANCE', or 'CORPORATE_ACTION').",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form DEF 14C information statement records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-f10-canadian-registrations",
        method_name="scrape_sec_f10_canadian_registrations",
        title="SEC Form F-10 Canadian MJDS Registrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form F-10 and F-10/A Canadian MJDS cross-border shelf and securities registrations via EFTS search and Archives HTML cover pages with tickers, co-filers, shelf flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_F10",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_F10", "INITIAL_F10", "AMENDED_F10A"],
                    "description": "Filter by Form F-10 submission type: 'ALL_F10' (both initial F-10 and amended F-10/A), 'INITIAL_F10' (initial Form F-10 statements only), or 'AMENDED_F10A' (amended Form F-10/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'base shelf prospectus', 'medium term notes', 'common shares', or 'Toronto'). Leave empty to retrieve all matching Form F-10 filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches primary registrant name, co-filing entity, or stock ticker).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and classify isShelfProspectus.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of unique accession Form F-10 records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-24f2nt-fund-sales",
        method_name="scrape_sec_24f2nt_fund_sales",
        title="SEC Form 24F-2NT Mutual Fund & ETF Sales API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund, ETF, and unit trust annual sales filings via EFTS search and Archives XML with aggregate sales, redemptions, net sales, SEC registration fees, series counts, share classes & fiscal year-ends.",
        default_input={
            "formFilter": "ALL_24F2NT",
            "dateRange": "90d",
            "minNetSalesUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_24F2NT", "INITIAL_24F2NT", "AMENDED_24F2NTA"],
                    "description": "SEC Form 24F-2NT submission filter: 'ALL_24F2NT' (both initial 24F-2NT and amended 24F-2NT/A), 'INITIAL_24F2NT' (initial 24F-2NT filings only), or 'AMENDED_24F2NTA' (amended 24F-2NT/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query (e.g., 'ETF', 'Treasury', 'Index', 'Growth', or fund family name). Leave blank to stream all recent filings.",
                },
                "issuerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against the investment company name (companyName / XML <nameOfIssuer>, e.g., 'BlackRock', 'Vanguard', 'Allspring').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form 24F-2NT filing dates.",
                },
                "minNetSalesUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1000000000000,
                    "description": "Minimum net sales in USD (<item5>/<netSales>). When greater than 0, filings with null or lower netSalesUsd are excluded.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 24F-2NT records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-x17a5-broker-dealers",
        method_name="scrape_sec_x17a5_broker_dealers",
        title="SEC Form X-17A-5 Broker-Dealer Financial Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer annual audit reports via EFTS search and Archives XML with material weakness flags, CPA firms, reporting periods, contacts & oath signers.",
        default_input={
            "formFilter": "ALL_X17A5",
            "dateRange": "1y",
            "onlyMaterialWeakness": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_X17A5", "INITIAL_X17A5", "AMENDED_X17A5A"],
                    "description": "SEC Form X-17A-5 submission filter: 'ALL_X17A5' (both initial X-17A-5 and amended X-17A-5/A), 'INITIAL_X17A5' (initial X-17A-5 filings only), or 'AMENDED_X17A5A' (amended X-17A-5/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text SEC EFTS search query (e.g., 'Securities', 'Broker-dealer', 'Capital', 'OTC'). Leave blank to stream all recent filings.",
                },
                "brokerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring match against the broker-dealer / registrant legal name (e.g., 'Goldman', 'Morgan', 'Securities').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form X-17A-5 filing dates.",
                },
                "onlyMaterialWeakness": {
                    "type": "boolean",
                    "description": "When enabled, returns only broker-dealer filings reporting an internal control material weakness (<materialWeakness>Y</materialWeakness>) in the parsed XML.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form X-17A-5 broker-dealer records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-1k-rega-annuals",
        method_name="scrape_sec_1k_rega_annuals",
        title="SEC Form 1-K Reg A Annual Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports via EFTS search and Archives XML/HTML with issuer name, CIK, jurisdiction, IRS EIN, fiscal year end, issued securities, city, state, phone, shell flag & summary excerpts.",
        default_input={
            "formFilter": "ALL_1K",
            "dateRange": "1y",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_1K", "INITIAL_1K", "AMENDED_1KA"],
                    "description": "Regulation A annual report filing filter: 'ALL_1K' (1-K and 1-K/A amendments), 'INITIAL_1K' (initial Form 1-K only), or 'AMENDED_1KA' (amended Form 1-K/A only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'Series', 'real estate', 'revenue', or 'shares'. Leave blank to stream all recent Form 1-K filings.",
                },
                "issuerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against companyName / issuerName (e.g., 'Masterworks', 'Legion M', 'Pacaso').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window from today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 1-K records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-10d-abs-distributions",
        method_name="scrape_sec_10d_abs_distributions",
        title="SEC Form 10-D ABS Distributions & Pool Performance API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 10-D and 10-D/A asset-backed securities (ABS) distribution reports via EFTS search and Archives HTML parsing with trust CIKs, co-filing entities, reporting periods, pool performance flags & cover-page summaries.",
        default_input={
            "formFilter": "ALL_10D",
            "dateRange": "30d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_10D", "INITIAL_10D", "AMENDED_10DA"],
                    "description": "SEC Form 10-D submission filter: all 10-D filings (initial and /A amendments), initial 10-D filings only, or amended 10-D/A filings only.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Auto', 'Mortgage', 'Credit Card', 'Delinquency'). Leave empty for all recent Form 10-D filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Ford Credit', 'Ally Auto', 'BMW', 'Toyota', 'BMO').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["7d", "30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) for SEC Form 10-D filings, mapped to custom startdt/enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and hasPoolPerformanceData.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 10-D distribution records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-tips-cpi",
        method_name="fetch_treasury_tips_cpi",
        title="US Treasury TIPS & CPI Data Summary API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data TIPS CPI Summary REST API v1 for Treasury Inflation-Protected Securities (TIPS) CUSIPs, real coupon rates, Reference CPI on dated dates, auction/issue/maturity schedules & active status.",
        default_input={
            "securityTerm": "ALL",
            "minInterestRatePct": 0,
            "includeMatured": True,
            "sortBy": "AUCTION_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "securityTerm": {
                    "type": "string",
                    "enum": ["ALL", "5-Year", "10-Year", "20-Year", "30-Year"],
                    "description": "Filter US Treasury TIPS by original security term ('ALL', '5-Year', '10-Year', '20-Year', or '30-Year').",
                },
                "cusipFilter": {
                    "type": "string",
                    "description": "Optional exact 9-character CUSIP or CUSIP prefix filter (case-insensitive, e.g., '91282CRE3' or '912810'). Leave blank for all CUSIPs.",
                },
                "minInterestRatePct": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 20,
                    "description": "Minimum real annual coupon interest rate percentage (e.g., 1.25 or 2.0). Set to 0 to include all coupon rates.",
                },
                "includeMatured": {
                    "type": "boolean",
                    "description": "When enabled, includes matured TIPS issues alongside active outstanding TIPS. Disable to return only active TIPS with maturityDate >= today UTC.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["AUCTION_DESC", "MATURITY_DESC", "COUPON_DESC", "REF_CPI_DESC"],
                    "description": "Server-side Fiscal Data sort order: 'AUCTION_DESC' (-original_auction_date), 'MATURITY_DESC' (-maturity_date), 'COUPON_DESC' (-interest_rate), or 'REF_CPI_DESC' (-ref_cpi_on_dated_date).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized US Treasury TIPS CPI Summary records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="openfda-substance-unii",
        method_name="search_openfda_substance_unii",
        title="OpenFDA Substance & GSRS UNII Chemical Registry API",
        category="Government & Research",
        price_per_item_usd=0.002,
        description="Official US FDA openFDA Other/Substance GSRS UNII REST API for substance records, preferred names, synonyms, CAS numbers, InChIKeys, molecular formulas, molecular weights, SMILES & moiety counts.",
        default_input={
            "substanceClass": "ALL",
            "requireFormula": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "substanceClass": {
                    "type": "string",
                    "enum": ["ALL", "chemical", "protein", "nucleicAcid", "polymer", "mixture", "structurallyDiverse"],
                    "description": "Filter FDA GSRS substance records by classification ('ALL', 'chemical', 'protein', 'nucleicAcid', 'polymer', 'mixture', or 'structurallyDiverse').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional substance name, UNII code, CAS Registry Number, or molecular formula (e.g., 'caffeine', '3G6A5W338E', '58-08-2', 'C8H10N4O2') or explicit openFDA Lucene query when a field colon is present (e.g., 'names.stdName:\"CAFFEINE\" AND substance_class:\"chemical\"').",
                },
                "requireFormula": {
                    "type": "boolean",
                    "description": "When enabled, filters results to substances that define a non-empty molecular formula (_exists_:structure.formula).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized FDA UNII substance records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-1u-rega-events",
        method_name="scrape_sec_1u_rega_events",
        title="SEC Form 1-U Regulation A Current Events API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 1-U and 1-U/A Regulation A current reports via EFTS search and Archives HTML parsing with CIK, SIC, locations, file numbers, conservative eventTopic classification & cover-body summaries.",
        default_input={
            "formFilter": "ALL_1U",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_1U", "INITIAL_1U", "AMENDED_1UA"],
                    "description": "Form 1-U scope to extract: 'ALL_1U' (1-U & 1-U/A), 'INITIAL_1U' (initial Form 1-U reports only), or 'AMENDED_1UA' (amended Form 1-U/A reports only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text EFTS search query ('q' parameter), such as 'dividend', 'default', 'distribution', 'resignation', or an issuer name. Leave blank to retrieve all recent Form 1-U filings.",
                },
                "issuerFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against registrant companyName, co-filing entities, and EFTS display_names.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and conservative eventTopic.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 1-U records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-schedules-fed-debt",
        method_name="fetch_treasury_schedules_fed_debt",
        title="US Treasury Schedules of Federal Debt API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Schedules of Federal Debt REST API v1 for Debt Held by the Public and Intragovernmental Debt Holdings accounting records including principal, accrued interest payable & net unamortized balances.",
        default_input={
            "debtHolderType": "ALL",
            "lookbackMonths": 24,
            "minPrincipalMil": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "debtHolderType": {
                    "type": "string",
                    "enum": ["ALL", "Debt Held by the Public", "Intragovernmental Debt Holdings"],
                    "description": "Filter federal debt schedule records by holder category: 'ALL', 'Debt Held by the Public', or 'Intragovernmental Debt Holdings'.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching securityClass1Desc, securityClass2Desc, or debtHolderType (e.g., 'Borrowings', 'Accrued Interest', 'Repayments', 'Balance').",
                },
                "lookbackMonths": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 240,
                    "description": "Number of calendar months to look back from the current UTC date when filtering recordDate (1 to 240 months).",
                },
                "minPrincipalMil": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000,
                    "description": "Minimum absolute principal amount in millions of USD (abs(principalMilAmt or 0) >= minPrincipalMil). Set to 0 to include all schedule lines, including interest-only or null-principal items.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized Treasury Schedules of Federal Debt records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-stablecoin-prices",
        method_name="fetch_defillama_stablecoin_prices",
        title="DefiLlama Stablecoin Peg Prices & Depeg Risk API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Stablecoin Prices REST API for live and historical USD peg prices, basis-point deviation from $1.00, 7d/30d price ranges, 30d sample volatility %, history length & depeg flags across 260+ stablecoins.",
        default_input={
            "sortBy": "DEVIATION_DESC",
            "usdPegRangeOnly": True,
            "minDeviationBps": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["DEVIATION_DESC", "VOLATILITY_DESC", "HISTORY_DESC", "ID_ASC"],
                    "description": "Sort matched stablecoins descending by USD peg deviation in bps (DEVIATION_DESC), 30d volatility % (VOLATILITY_DESC), historical snapshot days (HISTORY_DESC), or alphabetically by stablecoinId (ID_ASC).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matching stablecoinId (e.g., 'tether', 'usd-coin', 'usde', 'dai', 'eur').",
                },
                "usdPegRangeOnly": {
                    "type": "boolean",
                    "description": "When enabled, returns only stablecoins whose latest price falls within the $0.75-$1.25 USD peg band (excluding non-USD pegs such as EUR, GBP, JPY, CHF, GOLD, and local fiat tokens).",
                },
                "minDeviationBps": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000,
                    "description": "Minimum absolute deviation from $1.00 in basis points (0 to 10,000; 100 bps = 1%). Set to 50 to surface stablecoins flagged as depegged (>= $0.005 off peg).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized stablecoin peg-price records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-ma-municipal-advisors",
        method_name="scrape_sec_ma_municipal_advisors",
        title="SEC Form MA Municipal Advisors API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form MA, MA/A, and MA-A municipal advisor registrations via EFTS search and Archives XML with firm names, CRD numbers, EINs, MA & BD file numbers, compliance contacts, office addresses & branch counts.",
        default_input={
            "formFilter": "ALL_MA",
            "dateRange": "1y",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_MA", "INITIAL_MA", "AMENDED_MAA"],
                    "description": "SEC Form MA filing type filter: 'ALL_MA' (initial MA, MA/A amendments, and MA-A annual updates), 'INITIAL_MA' (initial MA applications only), or 'AMENDED_MAA' (MA/A amendments and MA-A annual updates).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text SEC EFTS search query (e.g., 'Securities', 'Public Finance', 'Capital', 'Municipal'). Leave blank to stream all recent filings.",
                },
                "stateFilter": {
                    "type": "string",
                    "description": "Optional 2-character US state or SEC country code matching principalState case-insensitively (e.g., 'TX', 'CA', 'NY', 'TN').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form MA filing dates.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form MA municipal advisor records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-1z-rega-exits",
        method_name="scrape_sec_1z_rega_exits",
        title="SEC Form 1-Z Reg A Exit Reports API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports via EFTS search and Archives XML with offering proceeds, securities qualified/sold, share prices, underwriter/auditor/legal fees, record holders & filing URLs.",
        default_input={
            "formFilter": "ALL_1Z",
            "dateRange": "3y",
            "minNetProceedsUsd": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_1Z", "INITIAL_1Z", "AMENDED_1ZA"],
                    "description": "SEC Form 1-Z submission filter: 'ALL_1Z' (both initial 1-Z and amended 1-Z/A), 'INITIAL_1Z' (initial 1-Z exit filings only), or 'AMENDED_1ZA' (amended 1-Z/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text SEC EFTS search query (e.g., 'Real Estate', 'Securities', 'LLC', 'Units'). Leave blank to stream all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form 1-Z filing dates.",
                },
                "minNetProceedsUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000000000,
                    "description": "Optional minimum issuer net proceeds in USD (<issuerNetProceeds>). Set to 0 to return all Form 1-Z filings including zero-proceeds terminations and suspension-only reports.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form 1-Z Reg A exit records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-ta2-transfer-agents",
        method_name="scrape_sec_ta2_transfer_agents",
        title="SEC Form TA-2 Transfer Agent Annual Filings API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form TA-2 & TA-2/A registered transfer agent filings via EFTS search and Archives XML with file numbers, regulatory agencies, service companies, transfer items, shareholder accounts, dividends & compliance status.",
        default_input={
            "formFilter": "ALL_TA2",
            "dateRange": "1y",
            "minAccounts": 0,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_TA2", "INITIAL_TA2", "AMENDED_TA2A"],
                    "description": "SEC Form TA-2 submission filter: 'ALL_TA2' (both initial TA-2 and amended TA-2/A), 'INITIAL_TA2' (initial TA-2 filings only), or 'AMENDED_TA2A' (amended TA-2/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional full-text SEC EFTS search query (e.g., 'Transfer', 'Trust', 'Bank', 'Computershare'). Leave blank to stream all recent filings.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window from today (UTC) for SEC EDGAR Form TA-2 filing dates.",
                },
                "minAccounts": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000000000,
                    "description": "Minimum number of individual securityholder accounts (individualAccountsCount >= minAccounts) reported in Form TA-2 XML. Set to 0 to return all transfer agents regardless of account volume.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized SEC Form TA-2 transfer agent records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="treasury-net-cost",
        method_name="fetch_treasury_net_cost",
        title="US Treasury Statement of Net Cost Federal Agencies API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official US Treasury Fiscal Data Statement of Net Cost REST API v2 for annual US federal agency gross costs, earned revenues, assumption changes & net costs in billions USD with fiscal year, agency & restatement filtering.",
        default_input={
            "sortBy": "DATE_DESC",
            "minNetCostBilUsd": 0,
            "excludeRestated": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "NET_COST_DESC", "GROSS_COST_DESC"],
                    "description": "Sort order for returned Statement of Net Cost records: 'DATE_DESC' (most recent statement date and fiscal year first), 'NET_COST_DESC' (largest net cost in billions USD first), or 'GROSS_COST_DESC' (largest gross cost in billions USD first).",
                },
                "fiscalYear": {
                    "type": "string",
                    "description": "Optional 4-digit federal statement fiscal year filter (e.g., '2025', '2024', '2023'). Maps to stmt_fiscal_year:eq:<fiscalYear>. Leave blank for all available fiscal years.",
                },
                "agencyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against agencyName (e.g., 'Defense', 'Health', 'Treasury', 'Veterans', 'Social Security'). Leave blank for all federal agencies.",
                },
                "minNetCostBilUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000,
                    "description": "Minimum net cost in billions of USD (0 to 100,000; e.g., 100 for agencies with >= $100B net cost). Set to 0 to include all agencies including net-negative revenue agencies and null entries.",
                },
                "excludeRestated": {
                    "type": "boolean",
                    "description": "When enabled, drops restated prior-year comparison rows where restatedFlag equals 'Y', retaining non-restated statement filings.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized US Treasury Statement of Net Cost agency records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-497-fund-prospectuses",
        method_name="scrape_sec_497_fund_prospectuses",
        title="SEC Form 497 Mutual Fund & ETF Prospectuses API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 497, 497J & 497E definitive fund prospectuses and Rule 497 supplements via EFTS search and Archives HTML parsing with CIKs, company names, tickers, co-filing entities, file numbers, cover summaries & ETF/expense flags.",
        default_input={
            "formFilter": "ALL_497",
            "dateRange": "7d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_497", "FORM_497", "FORM_497J", "FORM_497E"],
                    "description": "SEC Rule 497 filing variant to retrieve: 'ALL_497' (497, 497J, and 497E), 'FORM_497' (definitive prospectuses/supplements), 'FORM_497J' (Rule 497(j) certifications), or 'FORM_497E' (Rule 497(e) filings).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'expense ratio', 'Bitcoin', 'Treasury'). Leave empty to retrieve all recent Form 497 filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'Tidal', 'WisdomTree', 'Vanguard', 'iShares').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["1d", "7d", "30d", "90d"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', '30d', or '90d').",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497 HTML document to extract summaryExcerpt (up to 450 chars) and mentionsEtfOrExpense.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 497 prospectus records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-cb-crossborder-deals",
        method_name="scrape_sec_cb_crossborder_deals",
        title="SEC Form CB Cross-Border Deals & Tender Offers",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form CB & CB/A cross-border tender offers, exchange offers, rights offerings and business combinations via EFTS search and Archives HTML parsing with company names, co-filing entities, locations, deal type hints & cover excerpts.",
        default_input={
            "formFilter": "ALL_CB",
            "dateRange": "3y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_CB", "INITIAL_CB", "AMENDED_CBA"],
                    "description": "Filter by Form CB submission type: 'ALL_CB' (both CB and CB/A), 'INITIAL_CB' (initial Form CB filings only), or 'AMENDED_CBA' (amended Form CB/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'tender offer', 'exchange offer', 'merger', or 'rights'). Leave empty to retrieve all matching Form CB filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches subject company, co-filing entity, or ticker symbol).",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML/XML document (with multi-CIK 404 fallback and PDF skip) to extract summaryExcerpt (up to 450 chars) and classify dealTypeHint.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of unique accession Form CB records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nyfed-soma-holdings",
        method_name="fetch_nyfed_soma_holdings",
        title="NY Fed SOMA Treasury Holdings API (Bills, Notes, TIPS, FRNs)",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Federal Reserve Bank of New York SOMA US Treasury holdings REST API by CUSIP (Bills, NotesBonds, TIPS, FRNs) with par values ($B), coupon rates, spreads, inflation compensation, % outstanding & weekly/annual changes.",
        default_input={
            "securityType": "ALL",
            "minParValueBil": 0,
            "sortBy": "PAR_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "securityType": {
                    "type": "string",
                    "enum": ["ALL", "Bills", "NotesBonds", "TIPS", "FRN"],
                    "description": "Filter SOMA Treasury holdings by security class: 'ALL' returns all Treasury securities, or restrict to 'Bills', 'NotesBonds', 'TIPS', or 'FRN' (matches NY Fed FRNs).",
                },
                "cusipFilter": {
                    "type": "string",
                    "description": "Optional exact 9-character CUSIP or CUSIP prefix filter (case-insensitive, e.g., '912828YS3' or '912810'). Leave blank to include all CUSIPs.",
                },
                "minParValueBil": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000,
                    "description": "Minimum SOMA par value threshold in billions of USD (0 to 10,000, e.g., 10 or 25.5). Set to 0 to return all holdings regardless of par size.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["PAR_DESC", "PCT_OUTSTANDING_DESC", "MATURITY_ASC", "WEEKLY_CHANGE_ABS_DESC"],
                    "description": "Sort extracted holdings by 'PAR_DESC' (largest par value), 'PCT_OUTSTANDING_DESC' (highest share of issue held), 'MATURITY_ASC' (nearest maturity date), or 'WEEKLY_CHANGE_ABS_DESC' (largest absolute weekly par change).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of normalized NY Fed SOMA Treasury holding records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nyfed-repo-operations",
        method_name="fetch_nyfed_repo_operations",
        title="NY Fed Repo & Reverse Repo Operations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Federal Reserve Bank of New York Markets Repo and Reverse Repo (ON RRP) desk operations API with submitted/accepted volumes ($B), offering/award rates, collateral security types & settlement schedules.",
        default_input={
            "operationType": "ALL",
            "minAcceptedBilUsd": 0,
            "onlyPositiveVolume": False,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "operationType": {
                    "type": "string",
                    "enum": ["ALL", "Reverse Repo", "Repo"],
                    "description": "Filter NY Fed desk operations by type: 'ALL' returns both Repo and Reverse Repo operations, or filter specifically to 'Reverse Repo' (ON RRP) or 'Repo'.",
                },
                "minAcceptedBilUsd": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10000,
                    "description": "Minimum total accepted operation volume in billions of USD (0 to 10,000). For example, set to 1.0 to return operations with at least $1B accepted.",
                },
                "onlyPositiveVolume": {
                    "type": "boolean",
                    "description": "When enabled, excludes zero-takeup operations (totalAmtAcceptedUsd == 0) and returns only operations with strictly positive accepted volume.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "description": "Maximum number of normalized NY Fed Repo/Reverse Repo operation records to extract and push to the dataset (1 to 500), sorted descending by operationDate and operationId.",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-485apos-etf-launches",
        method_name="scrape_sec_485apos_etf_launches",
        title="SEC Form 485APOS ETF Launches & Fund Amendments API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form 485APOS pre-effective ETF launch and mutual fund amendment filings via EFTS search and Archives HTML parsing with CIK, company names, tickers, co-filing entities, file numbers, cover-page summaries & ETF/ticker mentions.",
        default_input={
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Bitcoin', 'Buffered', 'Active'). Leave empty to retrieve all recent Form 485APOS filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'WisdomTree', 'iShares', 'ProShares', 'Tidal').",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives Form 485APOS HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsEtfOrTickers.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form 485APOS ETF launch and fund amendment records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="nyfed-primary-dealers",
        method_name="fetch_nyfed_primary_dealers",
        title="NY Fed Primary Dealers Positioning, Repo & Volume API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.002,
        description="Official Federal Reserve Bank of New York Primary Dealer weekly statistics (1,539+ time series) covering dealer positioning, repo financing, settlement fails & outright transaction volumes ($M/$B) joined with official series descriptions.",
        default_input={
            "category": "ALL",
            "minAbsValueMil": 0,
            "sortBy": "ABS_VALUE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "category": {
                    "type": "string",
                    "enum": ["ALL", "POSITIONING", "FINANCING_REPO", "FAILS", "OUTRIGHT_VOLUME"],
                    "description": "Filter NY Fed Primary Dealer statistics by derived series category: 'ALL' returns all series, or filter to 'POSITIONING', 'FINANCING_REPO', 'FAILS', or 'OUTRIGHT_VOLUME'.",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter applied across keyId and series description (e.g., 'TIPS', 'MBS', 'Corporate', 'Repo').",
                },
                "minAbsValueMil": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100000000,
                    "description": "Minimum absolute reported value in millions of USD (0 to 100,000,000). Set > 0 to filter to larger market series and exclude confidential '*' entries.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["ABS_VALUE_DESC", "VALUE_DESC", "VALUE_ASC", "KEYID_ASC"],
                    "description": "Deterministic ranking order for returned Primary Dealer series (non-numeric confidential '*' values sort last for numeric rankings).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1500,
                    "description": "Maximum number of normalized NY Fed Primary Dealer records to extract and push to the dataset (1 to 1,500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-stablecoin-flows",
        method_name="fetch_defillama_stablecoin_flows",
        title="DefiLlama Stablecoin Flows & Supply History API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Stablecoins Charts REST API for daily global and per-chain stablecoin circulating supply, 1D/7D/30D USD net capital flows & percentage changes across USD, EUR and multi-fiat pegs.",
        default_input={
            "chain": "ALL",
            "lookbackDays": 90,
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "chain": {
                    "type": "string",
                    "description": "Use 'ALL' for the global aggregate across all blockchains, or specify a DefiLlama chain slug such as 'Ethereum', 'Tron', 'Solana', 'BSC', 'Arbitrum', or 'Base'.",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of calendar days to include relative to the latest published date (1 to 3,650). Values greater than or equal to the chain's history span return all available days.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "ABS_FLOW_1D_DESC", "TOTAL_SUPPLY_DESC"],
                    "description": "Sort filtered daily flow records by most recent date (DATE_DESC), largest absolute 1-day USD net flow (ABS_FLOW_1D_DESC), or highest total supply (TOTAL_SUPPLY_DESC).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1500,
                    "description": "Maximum number of normalized daily stablecoin flow records to push to the dataset (1 to 1,500).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-f3-foreign-shelves",
        method_name="scrape_sec_f3_foreign_shelves",
        title="SEC Form F-3 Foreign Shelf Registrations API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form F-3, F-3ASR (WKSI automatic shelf) & F-3/A foreign private issuer shelf registrations via EFTS search and Archives HTML parsing with tickers, co-filing guarantors, WKSI flags & cover excerpts.",
        default_input={
            "formFilter": "ALL_F3",
            "dateRange": "1y",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_F3", "F3_ONLY", "F3ASR_WKSI_ONLY", "AMENDED_F3A"],
                    "description": "Filter by SEC Form F-3 filing type: 'ALL_F3' (all F-3, F-3ASR, and F-3/A shelf filings), 'F3_ONLY' (initial Form F-3 filings only), 'F3ASR_WKSI_ONLY' (automatic WKSI Form F-3ASR shelves only), or 'AMENDED_F3A' (amended Form F-3/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'ADS', 'ordinary shares', 'at-the-market', or 'warrants'). Leave empty to retrieve all matching Form F-3 shelf filings.",
                },
                "companyFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y", "3y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and detect WKSI shelf status on the cover page.",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated Form F-3 shelf registration records to extract and push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="defillama-tvl-history",
        method_name="fetch_defillama_tvl_history",
        title="DefiLlama Historical Chain TVL & Drawdown API",
        category="Web & Crypto",
        price_per_item_usd=0.002,
        description="Official DefiLlama Historical Chain TVL v2 REST API for daily Total Value Locked (TVL) time-series globally or per blockchain with rolling 1D/7D/30D percentage returns & running ATH drawdown.",
        default_input={
            "chain": "ALL",
            "lookbackDays": 90,
            "sortBy": "DATE_DESC",
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "chain": {
                    "type": "string",
                    "description": "Target DefiLlama blockchain name (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base', 'BSC', 'Tron', 'OP Mainnet'), or 'ALL' for aggregate DeFi TVL across all chains.",
                },
                "lookbackDays": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 3650,
                    "description": "Number of trailing daily observations to include from the latest data point (1 to 3,650) after computing full-history ATH drawdown and 1D/7D/30D returns.",
                },
                "sortBy": {
                    "type": "string",
                    "enum": ["DATE_DESC", "TVL_DESC", "ABS_CHANGE_1D_DESC"],
                    "description": "Sort matched historical TVL records descending by date (DATE_DESC), descending by TVL USD (TVL_DESC), or descending by absolute 1-day USD change (ABS_CHANGE_1D_DESC).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 2000,
                    "description": "Maximum number of daily historical TVL records to push to the dataset (1 to 2,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug="sec-s6-uit-trusts",
        method_name="scrape_sec_s6_uit_trusts",
        title="SEC Form S-6 Unit Investment Trusts (UIT) API",
        category="Financial & SEC Filings",
        price_per_item_usd=0.003,
        description="Live US SEC EDGAR Form S-6 & S-6/A Unit Investment Trust (UIT) registration filings via EFTS search and Archives HTML parsing with accession numbers, CIKs, trust names, co-filing entities, file numbers, sponsor hints & cover excerpts.",
        default_input={
            "formFilter": "ALL_S6",
            "dateRange": "90d",
            "includeHtmlSummary": True,
            "maxRecords": 20,
        },
        input_schema=_schema(
            {
                "formFilter": {
                    "type": "string",
                    "enum": ["ALL_S6", "INITIAL_S6", "AMENDED_S6A"],
                    "description": "SEC Form S-6 filing filter: 'ALL_S6' (both initial S-6 and amended S-6/A filings), 'INITIAL_S6' (initial Form S-6 filings only), or 'AMENDED_S6A' (amended Form S-6/A filings only).",
                },
                "searchQuery": {
                    "type": "string",
                    "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'First Trust', 'Guggenheim', 'Invesco', 'Buffered'). Leave blank to stream all recent Form S-6 filings.",
                },
                "trustFilter": {
                    "type": "string",
                    "description": "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'Guggenheim', 'Invesco', 'SmartTrust', 'FT 135', 'Advisors Disciplined').",
                },
                "dateRange": {
                    "type": "string",
                    "enum": ["30d", "90d", "1y"],
                    "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
                },
                "includeHtmlSummary": {
                    "type": "boolean",
                    "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form S-6 HTML filing to extract summaryExcerpt (up to 450 chars) and sponsorHint ('FIRST_TRUST', 'INVESCO', 'GUGGENHEIM', 'HENNION_WALSH', or null).",
                },
                "maxRecords": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "description": "Maximum number of deduplicated SEC Form S-6 UIT filing records to push to the dataset (1 to 1,000).",
                },
            }
        ),
    ),
    ActorSpec(
        slug='sec-n54a-bdc-elections',
        method_name='scrape_sec_n54a_bdc_elections',
        title='SEC Form N-54A & N-54C BDC Elections API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-54A (BDC election) and Form N-54C (BDC withdrawal) filings with CIK, company name, co-filing entities, file number, business location, election action, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_BDC', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "BDC filing scope: 'ALL_BDC' (both N-54A elections and N-54C withdrawals), 'N54A_ELECTIONS' (Form N-54A and N-54A/A BDC elections only), or 'N54C_WITHDRAWALS' (Form N-54C BDC withdrawals only).", 'enum': ['ALL_BDC', 'N54A_ELECTIONS', 'N54C_WITHDRAWALS'], 'default': 'ALL_BDC'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Credit', 'Lending', 'Apollo', 'Ares', or 'Capital'). Leave empty to retrieve all recent BDC filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Carlyle', 'North Haven', 'Private Income').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) for SEC Form N-54A and N-54C filing dates.', 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and confirm electionAction.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-54A/N-54C records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='hyperliquid-perps-funding',
        method_name='fetch_hyperliquid_perps_funding',
        title='Hyperliquid Perpetuals Funding Rates, OI & Volume API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live Hyperliquid perpetual futures funding rates (hourly & annualized), mark/oracle/mid prices, premium bps, open interest (base & USD), 24h notional volume, 24h price change, and max leverage via the official Hyperliquid Info REST API.',
        default_input={'sortBy': 'OPEN_INTEREST_USD_DESC', 'searchQuery': '', 'minOpenInterestUsd': 0, 'minLeverage': 1, 'excludeDelisted': True, 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': 'Sort matched perpetual markets by open interest USD descending, 24h notional volume USD descending, absolute funding rate descending, or coin ticker ascending.', 'enum': ['OPEN_INTEREST_USD_DESC', 'VOLUME_24H_DESC', 'FUNDING_ABS_DESC', 'COIN_ASC'], 'default': 'OPEN_INTEREST_USD_DESC'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against the perpetual market coin ticker (e.g., 'BTC', 'ETH', 'SOL', 'HYPE'). Leave empty to include all markets.", 'default': ''}, 'minOpenInterestUsd': {'type': 'number', 'description': 'Minimum notional open interest in USD (openInterest * oraclePx) required for a perpetual market to be included (0 to 100,000,000,000). Set to 0 to include all markets.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'minLeverage': {'type': 'integer', 'description': 'Minimum supported max leverage (1x to 100x) required for a perpetual market to be included.', 'minimum': 1, 'maximum': 100, 'default': 1}, 'excludeDelisted': {'type': 'boolean', 'description': 'When enabled, excludes perpetual contracts flagged as isDelisted by Hyperliquid. Disable to include delisted historical entries.', 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized Hyperliquid perpetual market records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='defillama-dex-aggregators',
        method_name='fetch_defillama_dex_aggregators',
        title='DefiLlama DEX Aggregators Volume & Routing Metrics API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live 24h, 7d, 30d, annualized 1y, and all-time DEX aggregator trading volumes, 1d/7d/1m percentage changes, and multi-chain coverage across 230+ aggregators via the official DefiLlama DEX Aggregators Overview API.',
        default_input={'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': 'Sort matched DEX aggregators descending by 24h volume, 7d volume, 30d volume, all-time volume, or 1d percentage change (nulls placed last).', 'enum': ['VOLUME_24H_DESC', 'VOLUME_7D_DESC', 'VOLUME_30D_DESC', 'ALL_TIME_DESC', 'CHANGE_1D_DESC'], 'default': 'VOLUME_24H_DESC'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive keyword filter matching aggregator name, displayName, slug, module, category, or defillamaId (e.g., 'Jupiter', '1inch', 'CoWSwap', 'KyberSwap').", 'default': ''}, 'chainFilter': {'type': 'string', 'description': "Optional case-insensitive exact blockchain filter matching the aggregator's chains array (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base').", 'default': ''}, 'minVolume24hUsd': {'type': 'number', 'description': 'Minimum 24-hour routed trading volume in USD (0 to 1,000,000,000,000). Set to 0 to include aggregators of all volume tiers.', 'minimum': 0, 'maximum': 1000000000000, 'default': 0}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized DefiLlama DEX aggregator records to push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-gold-reserves',
        method_name='fetch_treasury_gold_reserves',
        title='US Treasury Gold Reserves API (Fort Knox, Mint & Fed)',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract official US Treasury-owned gold reserves (fine troy ounces, metric tonnes, and statutory book value) across Fort Knox, Denver, West Point, Mint working stock, and Federal Reserve Banks via the US Treasury Fiscal Data Gold Reserve REST API v2.',
        default_input={'facilityFilter': 'ALL', 'locationFilter': '', 'minTroyOunces': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'facilityFilter': {'type': 'string', 'description': "Filter US Treasury gold reserve holdings by custodial facility classification ('ALL', 'Mint Held Gold - Deep Storage', 'Mint Held Gold - Working Stock', or 'Federal Reserve Banks').", 'enum': ['ALL', 'Mint Held Gold - Deep Storage', 'Mint Held Gold - Working Stock', 'Federal Reserve Banks'], 'default': 'ALL'}, 'locationFilter': {'type': 'string', 'description': "Optional case-insensitive vault or depository location substring filter (e.g., 'Fort Knox', 'Denver', 'West Point', 'New York'). Leave blank for all locations.", 'default': ''}, 'minTroyOunces': {'type': 'number', 'description': 'Minimum fine troy ounces threshold per reserve line item (0 to 1,000,000,000). Set to 0 to include all holdings.', 'minimum': 0, 'maximum': 1000000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date), 'OUNCES_DESC' (-fine_troy_ounce_qty), or 'DATE_ASC' (record_date).", 'enum': ['DATE_DESC', 'OUNCES_DESC', 'DATE_ASC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury gold reserve records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-balance-sheets',
        method_name='fetch_treasury_balance_sheets',
        title='US Treasury Balance Sheets & Fiscal Position API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract official U.S. Government federal balance sheet line items (assets, liabilities, net position, restated prior-year figures, and position amounts in billions USD) directly from the U.S. Treasury Fiscal Data Balance Sheets API.',
        default_input={'accountType': 'ALL', 'fiscalYear': '', 'searchQuery': '', 'excludeRestated': False, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'accountType': {'type': 'string', 'description': "Filter by balance sheet account category via case-insensitive substring match against accountDesc ('ALL', 'Assets', 'Liabilities', or 'Net Position').", 'enum': ['ALL', 'Assets', 'Liabilities', 'Net Position'], 'default': 'ALL'}, 'fiscalYear': {'type': 'string', 'description': "Optional 4-digit statement fiscal year filter (e.g., '2025', '2024', '2023'). Leave empty to include all available years.", 'default': ''}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matching lineItemDesc (e.g., 'Federal debt', 'Cash', 'Loans receivable', 'Total assets').", 'default': ''}, 'excludeRestated': {'type': 'boolean', 'description': "When enabled, excludes prior-year comparative/restated rows where restatedFlag is 'Y'.", 'default': False}, 'sortBy': {'type': 'string', 'description': 'Sort matched balance sheet rows by newest record date (DATE_DESC), largest absolute amount (ABS_AMOUNT_DESC), or highest signed amount (AMOUNT_DESC).', 'enum': ['DATE_DESC', 'ABS_AMOUNT_DESC', 'AMOUNT_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized U.S. Treasury balance sheet records to push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='defillama-bridge-aggregators',
        method_name='fetch_defillama_bridge_aggregators',
        title='DefiLlama Bridge Aggregators Volume & Chain API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live cross-chain bridge aggregator volumes (24h, 7d, 30d, annualized 1y, all-time), percentage changes, supported chains, categories, and DefiLlama URLs across 50+ bridge aggregators from the official DefiLlama Overview REST API.',
        default_input={'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': 'Sort matched bridge aggregators descending by 24h volume, 7d volume, 30d volume, all-time volume, or 1d percentage change (nulls placed last).', 'enum': ['VOLUME_24H_DESC', 'VOLUME_7D_DESC', 'VOLUME_30D_DESC', 'ALL_TIME_DESC', 'CHANGE_1D_DESC'], 'default': 'VOLUME_24H_DESC'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matching aggregator name, displayName, slug, defillamaId, module, or category (e.g., 'LI.FI', '0x', 'Rango', 'Rubic').", 'default': ''}, 'chainFilter': {'type': 'string', 'description': "Optional case-insensitive blockchain filter matching the aggregator's supported chains list (e.g., 'Arbitrum', 'Base', 'Ethereum', 'Solana').", 'default': ''}, 'minVolume24hUsd': {'type': 'number', 'description': 'Minimum trailing 24-hour cross-chain volume in USD (0 or greater). Set to 0 to include all bridge aggregators including zero or unreported 24h volume.', 'minimum': 0, 'maximum': 1000000000000, 'default': 0}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized DefiLlama bridge aggregator records to push to the dataset (1 to 200).', 'minimum': 1, 'maximum': 200, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n1a-fund-registrations',
        method_name='scrape_sec_n1a_fund_registrations',
        title='SEC Form N-1A Mutual Fund & ETF Registrations API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-1A and N-1A/A mutual fund and ETF registration filings with CIK, trust names, tickers, co-filing entities, file numbers, cover-page summaries, and ETF registration flags via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_N1A', 'searchQuery': '', 'trustFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Form N-1A registration scope: 'ALL_N1A' (both initial N-1A and amended N-1A/A filings), 'INITIAL_N1A' (initial Form N-1A filings only), or 'AMENDED_N1AA' (amended Form N-1A/A filings only).", 'enum': ['ALL_N1A', 'INITIAL_N1A', 'AMENDED_N1AA'], 'default': 'ALL_N1A'}, 'searchQuery': {'type': 'string', 'description': "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Series', 'Crypto', 'Income'). Leave empty to retrieve all recent Form N-1A filings.", 'default': ''}, 'trustFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'Teucrium', 'Manning', 'Victory', 'Dimensional').", 'default': ''}, 'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').", 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': 'When enabled, streams up to 1,500,000 bytes of each primary SEC Archives Form N-1A HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and refine isEtfRegistration.', 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-1A fund registration records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-atsn-dark-pools',
        method_name='scrape_sec_atsn_dark_pools',
        title='SEC Form ATS-N Dark Pool & ATS Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC EDGAR Form ATS-N, ATS-N/MA, ATS-N/UA, and ATS-N/CA dark pool filings via official EFTS search and Archives XML: venue names, MPIDs, broker-dealer CRDs, websites, primary matching-engine sites, trading permissions, and amendment summaries.',
        default_input={'formFilter': 'ALL_ATSN', 'searchQuery': '', 'venueFilter': '', 'dateRange': '3y', 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Filter SEC Form ATS-N filings: 'ALL_ATSN' (ATS-N, ATS-N/MA, ATS-N/UA, ATS-N/CA, ATS-N/O), 'INITIAL_ATSN' (initial Form ATS-N), 'MATERIAL_ATSN_MA' (material amendments ATS-N/MA), or 'UPDATING_ATSN_UA' (updating amendments ATS-N/UA).", 'enum': ['ALL_ATSN', 'INITIAL_ATSN', 'MATERIAL_ATSN_MA', 'UPDATING_ATSN_UA'], 'default': 'ALL_ATSN'}, 'searchQuery': {'type': 'string', 'description': "Optional SEC EDGAR EFTS full-text search query across filings and exhibits (e.g., 'Equinix', 'UBS', 'Morgan Stanley', 'Goldman', 'Blue Ocean'). Leave blank to stream all recent ATS-N filings.", 'default': ''}, 'venueFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against ATS venue name (atsName), broker-dealer operator company name, or MPID (e.g., 'Sigma X2', 'BOATS', 'SGMT', 'UBS', 'Goldman').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'UTC lookback window from today for SEC EDGAR Form ATS-N filing dates.', 'enum': ['90d', '1y', '3y'], 'default': '3y'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized SEC Form ATS-N dark pool filing records to push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='okx-perps-open-interest',
        method_name='fetch_okx_perps_open_interest',
        title='OKX Perpetual Swaps Open Interest & Market Telemetry API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live OKX perpetual swap open interest (USD & base), 24h prices & volume, bid-ask spread in bps, and 24h price change across 570+ USDT/USD/USDC SWAP contracts via the official OKX Public v5 API.',
        default_input={'quoteFilter': 'ALL', 'searchQuery': '', 'minOpenInterestUsd': 0, 'sortBy': 'OI_USD_DESC', 'maxRecords': 20},
        input_schema=_schema({'quoteFilter': {'type': 'string', 'description': "Filter perpetual swap contracts by quote/settlement currency: 'ALL' (all SWAP pairs), 'USDT', 'USD' (coin-margined inverse swaps), or 'USDC'.", 'enum': ['ALL', 'USDT', 'USD', 'USDC'], 'default': 'ALL'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against instrument ID (e.g., 'BTC', 'ETH', 'SOL', 'DOGE'). Leave empty to include all contracts.", 'default': ''}, 'minOpenInterestUsd': {'type': 'number', 'description': 'Minimum notional open interest in USD (oiUsd) required for a perpetual swap contract to be included (0 to 100,000,000,000). Set to 0 to include all contracts.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': 'Sort matched perpetual swap contracts by open interest USD descending, 24h currency volume descending, absolute 24h price change descending, or bid-ask spread bps ascending.', 'enum': ['OI_USD_DESC', 'VOL_24H_DESC', 'ABS_CHANGE_24H_DESC', 'SPREAD_ASC'], 'default': 'OI_USD_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized OKX perpetual swap records to extract and push to the dataset (1 to 600).', 'minimum': 1, 'maximum': 600, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n8a-investment-companies',
        method_name='scrape_sec_n8a_investment_companies',
        title='SEC Form N-8A Investment Companies API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-8A and N-8A/A investment company registration notifications with CIK, company name, co-filing entities, file number, business location, fund structure hints, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_N8A', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form N-8A registration scope: 'ALL_N8A' (both initial N-8A and amended N-8A/A filings), 'INITIAL_N8A' (initial Form N-8A notifications only), or 'AMENDED_N8AA' (Form N-8A/A amendments only).", 'enum': ['ALL_N8A', 'INITIAL_N8A', 'AMENDED_N8AA'], 'default': 'ALL_N8A'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Interval', 'Closed-End', 'ETF', 'Private Credit', or advisor name). Leave empty to stream all recent Form N-8A filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'WisdomTree', 'BlackRock', 'StepStone', 'Interval').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fundStructureHint ('CLOSED_END_OR_INTERVAL', 'OPEN_END_OR_ETF', 'UIT', or null).", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-8A records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='dydx-perps-markets',
        method_name='fetch_dydx_perps_markets',
        title='dYdX v4 Perpetual Markets, Funding & Open Interest API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live dYdX v4 perpetual futures markets, oracle prices, 24h volume & trades, open interest (base & USD), hourly & annualized funding rates, max leverage, and 24h price changes directly from the official dYdX v4 Indexer REST API.',
        default_input={'statusFilter': 'ACTIVE', 'searchQuery': '', 'minVolume24hUsd': 0, 'sortBy': 'VOLUME_24H_DESC', 'maxRecords': 20},
        input_schema=_schema({'statusFilter': {'type': 'string', 'description': "Filter dYdX v4 perpetual markets by lifecycle status ('ACTIVE' for actively trading contracts, or 'ALL' to include settled markets).", 'enum': ['ALL', 'ACTIVE'], 'default': 'ACTIVE'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against the market ticker (e.g., 'BTC', 'ETH', 'SOL'). Leave empty to include all markets.", 'default': ''}, 'minVolume24hUsd': {'type': 'number', 'description': 'Minimum 24-hour rolling trading volume in USD required for a perpetual market to be included (0 to 100,000,000,000). Set to 0 to include all markets.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': 'Sort matched perpetual markets by 24h volume USD descending, open interest USD descending, absolute funding rate descending, or 24h trades count descending.', 'enum': ['VOLUME_24H_DESC', 'OPEN_INTEREST_USD_DESC', 'FUNDING_ABS_DESC', 'TRADES_DESC'], 'default': 'VOLUME_24H_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized dYdX v4 perpetual market records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='hyperliquid-spot-markets',
        method_name='fetch_hyperliquid_spot_markets',
        title='Hyperliquid Spot Markets & Token Liquidity API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live Hyperliquid L1 spot orderbook pair prices, 24h notional volumes, price changes, circulating/total supply, implied market caps, and FDVs directly from the official Hyperliquid Info API.',
        default_input={'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'minVolume24hUsd': 0, 'canonicalOnly': False, 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': 'Sort normalized Hyperliquid spot pairs by 24h notional volume, implied market cap, 24h price change percentage, or alphabetical pair name.', 'enum': ['VOLUME_24H_DESC', 'MARKET_CAP_DESC', 'CHANGE_24H_DESC', 'PAIR_ASC'], 'default': 'VOLUME_24H_DESC'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against pairName (e.g., 'PURR/USDC', 'HYPE/USDC') or baseSymbol (e.g., 'HYPE', 'UBTC', 'UETH').", 'default': ''}, 'minVolume24hUsd': {'type': 'number', 'description': 'Minimum 24h notional trading volume in USD (0 to 100,000,000,000). Set to 0 to include all spot pairs regardless of volume.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'canonicalOnly': {'type': 'boolean', 'description': 'When enabled, filters results exclusively to Hyperliquid canonical spot pairs (isCanonical=true).', 'default': False}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized Hyperliquid spot market pair records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='openfda-historical-notices',
        method_name='fetch_openfda_historical_notices',
        title='OpenFDA Historical FDA Notices & Press Releases API',
        category='Government & Research',
        price_per_item_usd=0.002,
        description='Extract live US FDA historical press releases, Talk Papers, recalls, approvals, and safety notices (8,858+ official records, 1913–2014) from the openFDA Other/Historical Document REST API with keyword, year, and document type filtering.',
        default_input={'maxRecords': 20, 'searchQuery': '', 'year': '', 'docType': ''},
        input_schema=_schema({'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDA historical document records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}, 'searchQuery': {'type': 'string', 'description': 'Optional keyword or phrase matched against document text (e.g., \'recall\', \'approval\', \'vaccine\', \'warning\'), or explicit openFDA Lucene syntax when a field colon is present (e.g., \'text:"vaccine" AND year:[2010 TO 2014]\').', 'default': ''}, 'year': {'type': 'string', 'description': "Optional 4-digit publication year filter (e.g., '2013', '2006', '2010', '1991'). Filters results using year:<int>. Leave empty for all years (1913–2014).", 'default': ''}, 'docType': {'type': 'string', 'description': "Optional openFDA historical document type code (e.g., 'pr' for FDA press/news releases or 'talk' for FDA Talk Papers). Leave empty for all document types.", 'default': ''}}),
    ),
    ActorSpec(
        slug='gitlab-oss-projects',
        method_name='scrape_gitlab_oss_projects',
        title='GitLab Open-Source Projects & Repository Intelligence API',
        category='B2B Enrichment & Security',
        price_per_item_usd=0.002,
        description='Extract public GitLab open-source projects, star and fork counts, topics, namespaces, default branches, and repository/README URLs via the official GitLab REST API v4 with sorting, topic filtering, archived exclusion, and rate-limit resilience.',
        default_input={'orderBy': 'star_count', 'searchQuery': '', 'topicFilter': '', 'minStars': 10, 'excludeArchived': True, 'maxRecords': 20},
        input_schema=_schema({'orderBy': {'type': 'string', 'description': 'GitLab REST API v4 descending sort field for matching public projects.', 'enum': ['star_count', 'last_activity_at', 'created_at', 'updated_at'], 'default': 'star_count'}, 'searchQuery': {'type': 'string', 'description': "Optional keyword passed to GitLab's 'search' parameter (e.g., 'kubernetes', 'python', 'docker'). Leave empty ('') to browse top public OSS projects without search noise; GitLab trigram search requires >= 3 characters.", 'default': ''}, 'topicFilter': {'type': 'string', 'description': "Optional GitLab project topic slug (e.g., 'docker', 'kubernetes', 'python', 'linux', 'rust'). Lowercased and enforced both server-side (topic=) and client-side against project topics.", 'default': ''}, 'minStars': {'type': 'integer', 'description': 'Minimum GitLab star_count required to include a project in the output dataset (0 to 10,000,000). Set to 0 to include repositories with any star count.', 'minimum': 0, 'maximum': 10000000, 'default': 10}, 'excludeArchived': {'type': 'boolean', 'description': 'When enabled, passes archived=false to GitLab REST API v4 and excludes any project marked archived=true.', 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized GitLab project records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='okx-spot-markets',
        method_name='fetch_okx_spot_markets',
        title='OKX Spot Markets, Orderbook Spread & Volume API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live OKX spot market tickers, last/bid/ask prices, 24h OHLC, bid-ask spread in bps, 24h price change %, and base/quote volume across 1,250+ spot pairs via the official OKX Public v5 API.',
        default_input={'quoteFilter': 'ALL', 'searchQuery': '', 'minVolQuote24h': 0, 'sortBy': 'VOL_CCY_24H_DESC', 'maxRecords': 20},
        input_schema=_schema({'quoteFilter': {'type': 'string', 'description': "Filter spot pairs by quote currency: 'ALL' (all spot pairs), 'USDT', 'USDC', 'USD', 'BTC', 'ETH', or 'EUR'.", 'enum': ['ALL', 'USDT', 'USDC', 'USD', 'BTC', 'ETH', 'EUR'], 'default': 'ALL'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against instrument ID (e.g., 'BTC', 'ETH', 'SOL-USDT'). Leave empty to include all spot pairs.", 'default': ''}, 'minVolQuote24h': {'type': 'number', 'description': 'Minimum 24-hour rolling trading volume in quote currency (volCcy24h) required for a spot pair to be included (0 to 100,000,000,000). Set to 0 to include all pairs.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': 'Sort matched spot pairs by 24h quote volume descending, absolute 24h price change descending, bid-ask spread bps ascending, or pair symbol ascending.', 'enum': ['VOL_CCY_24H_DESC', 'ABS_CHANGE_24H_DESC', 'SPREAD_ASC', 'PAIR_ASC'], 'default': 'VOL_CCY_24H_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized OKX spot market records to extract and push to the dataset (1 to 1,500).', 'minimum': 1, 'maximum': 1500, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-sb-value',
        method_name='fetch_treasury_sb_value',
        title='US Treasury Savings Bonds Value API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Savings Bonds redemption values (Series I, EE, E, and Savings Notes) by issue year, issue month (Jan-Dec), and redemption period from the official US Treasury Fiscal Data Savings Bonds Value API v2.',
        default_input={'seriesFilter': 'ALL', 'issueYear': '', 'redemptionPeriod': '', 'maxRecords': 20},
        input_schema=_schema({'seriesFilter': {'type': 'string', 'description': "Filter by US Savings Bond series: 'ALL', 'I' (Series I), 'EE' (Series EE, mapped to Treasury code N), 'E' (Series E), or 'SN' (U.S. Savings Notes, mapped to Treasury code S).", 'enum': ['ALL', 'I', 'EE', 'E', 'SN'], 'default': 'ALL'}, 'issueYear': {'type': 'string', 'description': "Optional 4-digit bond issue year filter (e.g., '2020', '1995'). Leave blank to include all issue years.", 'default': ''}, 'redemptionPeriod': {'type': 'string', 'description': "Optional redemption period filter in YYYY-MM format (e.g., '2027-05', '2026-12'). Leave blank for all redemption periods.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury Savings Bonds Value records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n4-variable-annuities',
        method_name='scrape_sec_n4_variable_annuities',
        title='SEC Form N-4 Variable Annuities & RILA Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-4 & N-4/A variable annuity and RILA registration filings with accession numbers, CIKs, insurers, co-filing entities, locations, file dates, file numbers, product type hints, and streamed cover-page excerpts via SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_N4', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Form N-4 filing scope: 'ALL_N4' (both initial N-4 and amended N-4/A filings), 'INITIAL_N4' (initial Form N-4 filings only), or 'AMENDED_N4A' (amended Form N-4/A filings only).", 'enum': ['ALL_N4', 'INITIAL_N4', 'AMENDED_N4A'], 'default': 'ALL_N4'}, 'searchQuery': {'type': 'string', 'description': "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Annuity', 'Index', 'Buffer', 'Prudential', 'Equitable'). Leave blank to stream all recent Form N-4 filings.", 'default': ''}, 'insurerFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'Equitable', 'Pacific Life', 'Allianz', 'RiverSource', 'Prudential').", 'default': ''}, 'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').", 'enum': ['90d', '1y', '3y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each primary SEC Archives Form N-4 document to extract summaryExcerpt (up to 450 chars) and productTypeHint ('RILA_INDEX_LINKED', 'VARIABLE_ANNUITY', or null).", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-4 annuity records to push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='fdic-branch-deposits',
        method_name='fetch_fdic_branch_deposits',
        title='FDIC Bank Branch Deposits & Market Share API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US bank branch-level deposits, parent bank assets, main-office flags, MSA/county geography, and SIMS GPS coordinates from the official FDIC Summary of Deposits (SOD) API across 2.89M+ historical & 2026 branch-year records.',
        default_input={'year': '2026', 'stateFilter': '', 'bankFilter': '', 'minBranchDepositsMilUsd': 0, 'sortBy': 'DEPOSITS_DESC', 'maxRecords': 20},
        input_schema=_schema({'year': {'type': 'string', 'description': "Optional FDIC Summary of Deposits survey year (1994 to 2035, e.g., '2026', '2025', '2024'). Leave empty ('') to query all available historical survey years (1994-present).", 'default': '2026'}, 'stateFilter': {'type': 'string', 'description': "Optional 2-letter US state or territory postal code (e.g., 'NY', 'CA', 'TX', 'SD'). Leave empty to include branches across all states and territories.", 'default': ''}, 'bankFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against parent institution name NAMEFULL (e.g., 'JPMorgan Chase', 'Wells Fargo', 'Bank of America').", 'default': ''}, 'minBranchDepositsMilUsd': {'type': 'number', 'description': 'Minimum branch-level deposits in millions of USD (e.g., 100 for $100M+ branches, 1000 for $1B+ branches). Set to 0 to include branches of all deposit sizes.', 'minimum': 0, 'maximum': 1000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': 'Sort order for FDIC Summary of Deposits results: branch deposits descending (DEPSUMBR DESC), survey year descending (YEAR DESC), or parent bank assets descending (ASSET DESC).', 'enum': ['DEPOSITS_DESC', 'YEAR_DESC', 'BANK_ASSETS_DESC'], 'default': 'DEPOSITS_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDIC branch deposit records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='fdic-bank-branches',
        method_name='fetch_fdic_bank_branches',
        title='FDIC Bank Branches & Locations Directory API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US FDIC-insured bank branches, physical addresses, GPS coordinates, service types, CBSA metro areas, main office flags, and CERT links via the official FDIC BankFind Suite Locations API.',
        default_input={'maxRecords': 20, 'stateFilter': '', 'bankFilter': '', 'cityFilter': '', 'mainOfficeOnly': False},
        input_schema=_schema({'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDIC bank branch records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}, 'stateFilter': {'type': 'string', 'description': "Optional 2-letter USPS state or territory code (e.g., 'CA', 'FL', 'TX', 'NY'). Leave empty to include all states.", 'default': ''}, 'bankFilter': {'type': 'string', 'description': "Optional case-insensitive bank name filter matched against institution NAME (e.g., 'JPMorgan Chase', 'Bank of America', 'Wells Fargo').", 'default': ''}, 'cityFilter': {'type': 'string', 'description': "Optional case-insensitive branch city filter (e.g., 'San Francisco', 'Los Angeles', 'Miami', 'Austin').", 'default': ''}, 'mainOfficeOnly': {'type': 'boolean', 'description': 'When enabled, returns only institution headquarters / main office locations (MAINOFF:1). Disable to include all branch offices.', 'default': False}}),
    ),
    ActorSpec(
        slug='fdic-bank-mergers',
        method_name='fetch_fdic_bank_mergers',
        title='FDIC Bank Mergers, Charters & Branches API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US bank mergers, acquisitions, consolidations, charter changes, branch openings/closings, and relocations directly from the official FDIC BankFind Suite History API (586,000+ structural events).',
        default_input={'minYear': 2020, 'stateFilter': '', 'institutionFilter': '', 'changeKeyword': '', 'maxRecords': 20},
        input_schema=_schema({'minYear': {'type': 'integer', 'description': 'Minimum effective year (EFFYEAR) of structural events to return (1900 to 2035). Defaults to 2020 for recent bank M&A and structural changes.', 'minimum': 1900, 'maximum': 2035, 'default': 2020}, 'stateFilter': {'type': 'string', 'description': "Optional 2-letter US state or territory postal code (PSTALP, e.g., 'CA', 'NY', 'TX', 'IA'). Leave blank to include all states.", 'default': ''}, 'institutionFilter': {'type': 'string', 'description': "Optional bank or institution name filter (substring matched on INSTNAME and merger participant names, e.g., 'JPMorgan Chase', 'Wells Fargo', 'Farmers State Bank').", 'default': ''}, 'changeKeyword': {'type': 'string', 'description': "Optional keyword filter on CHANGECODE_DESC (e.g., 'Merger', 'Branch', 'Charter', 'Relocation').", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDIC structural history events to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='worldbank-development-projects',
        method_name='fetch_worldbank_development_projects',
        title='World Bank Global Development Projects & Financing API',
        category='Government & Research',
        price_per_item_usd=0.002,
        description='Extract live World Bank development projects across 22,700+ global operations via the official World Bank Projects API v2 with commitment amounts, lending instruments, sectors, approval and closing dates, team leads, and project URLs.',
        default_input={'statusFilter': 'ALL', 'searchQuery': '', 'countryCode': '', 'minCommitmentUsd': 0, 'maxRecords': 20},
        input_schema=_schema({'statusFilter': {'type': 'string', 'description': "Filter projects by World Bank operational status ('ALL', 'Active', 'Closed', or 'Pipeline').", 'enum': ['ALL', 'Active', 'Closed', 'Pipeline'], 'default': 'ALL'}, 'searchQuery': {'type': 'string', 'description': "Optional keyword query to search across World Bank project titles, objectives, sectors, and summaries (e.g. 'solar', 'water', 'digital', 'transport'). Leave empty to retrieve the latest projects globally.", 'default': ''}, 'countryCode': {'type': 'string', 'description': "Optional 2-letter (or ISO 3-letter) World Bank country code filter (e.g. 'IN', 'BR', 'VN', 'ID', 'KE'). Leave empty for all countries.", 'default': ''}, 'minCommitmentUsd': {'type': 'number', 'description': 'Optional minimum total World Bank financing commitment in USD (0 to 100,000,000,000). Projects below this threshold or without a reported commitment are filtered out when > 0.', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated World Bank project records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-10qa-restatements',
        method_name='scrape_sec_10qa_restatements',
        title='SEC Form 10-Q/A Restatements & Amendments API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 10-Q/A quarterly report amendments and financial restatements via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, period of report, explanatory note excerpts, and restatement flags.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'restate', 'material weakness', 'error', 'explanatory note', or a company/ticker name. Leave empty for all recent Form 10-Q/A filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsRestatement.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 10-Q/A records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n6-variable-life',
        method_name='scrape_sec_n6_variable_life',
        title='SEC Form N-6 Variable Life Insurance Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-6 & N-6/A variable universal life (VUL) separate account registrations via SEC EDGAR EFTS and Archives, with CIKs, insurers, co-filing entities, locations, file dates, file numbers, and cover-page excerpts.',
        default_input={'formFilter': 'ALL_N6', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Form N-6 filing scope: 'ALL_N6' (both initial N-6 and amended N-6/A filings), 'INITIAL_N6' (initial Form N-6 filings only), or 'AMENDED_N6A' (amended Form N-6/A filings only).", 'enum': ['ALL_N6', 'INITIAL_N6', 'AMENDED_N6A'], 'default': 'ALL_N6'}, 'searchQuery': {'type': 'string', 'description': "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Variable Life', 'Universal', 'Separate Account', 'Lincoln', 'Protective'). Leave blank to stream all recent Form N-6 filings.", 'default': ''}, 'insurerFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against parsed companyName, coFilingEntities, and EFTS display_names (e.g., 'Lincoln', 'Protective', 'John Hancock', 'New York Life', 'Nationwide').", 'default': ''}, 'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1y', '3y', or '5y').", 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': 'When enabled, streams up to 1.5 MB of each primary SEC Archives Form N-6 document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.', 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-6 variable life records to push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='nyfed-securities-lending',
        method_name='fetch_nyfed_securities_lending',
        title='NY Fed Securities Lending Operations & CUSIP API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live Federal Reserve Bank of New York SOMA Securities Lending operation results by CUSIP, including submitted/accepted par amounts, weighted average fee rates, SOMA holdings, actual available to borrow, and outstanding loans.',
        default_input={'numOperations': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'numOperations': {'type': 'integer', 'description': 'Number of most recent NY Fed Securities Lending operations to fetch via /last/{numOperations}.json (1 to 25).', 'minimum': 1, 'maximum': 25, 'default': 5}, 'cusipFilter': {'type': 'string', 'description': "Optional case-insensitive exact or substring filter matched against CUSIP or securityDescription (e.g., '912797TM9', '91282C', 'TII', 'B 01/21/27').", 'default': ''}, 'acceptedOnly': {'type': 'boolean', 'description': 'When enabled, emit only CUSIP operation records with parAcceptedUsd > 0.', 'default': False}, 'sortBy': {'type': 'string', 'description': 'Deterministic ranking order for returned Securities Lending CUSIP records (null values sort last).', 'enum': ['OP_DATE_DESC', 'ACCEPTED_DESC', 'RATE_DESC', 'SOMA_DESC'], 'default': 'OP_DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized NY Fed Securities Lending CUSIP records to push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-15f12b-foreign-exits',
        method_name='scrape_sec_15f12b_foreign_exits',
        title='SEC Form 15F Foreign Issuer Delistings & Exits API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 15F-12B, 15F-12G, and 15F-15D foreign private issuer delisting and reporting termination filings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, foreign location, file number, and cover summary.',
        default_input={'formFilter': 'ALL_15F', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Form 15F filing scope: 'ALL_15F' (15F-12B, 15F-12G, 15F-15D & /A amendments), '15F_12B' (Section 12(b) US exchange delistings), '15F_12G' (Section 12(g) deregistrations), or '15F_15D' (Section 15(d) reporting suspensions).", 'enum': ['ALL_15F', '15F_12B', '15F_12G', '15F_15D'], 'default': 'ALL_15F'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'Rule 12h-6', 'American Depositary Shares', 'ADR', 'merger', or a company name. Leave empty for all recent Form 15F filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 15F records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mspd-cusips',
        method_name='fetch_treasury_mspd_cusips',
        title='US Treasury MSPD CUSIPs & Outstanding Securities API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 3) CUSIP securities with coupon rate, yield, issue/maturity dates, and issued, inflation-adjusted, redeemed, and outstanding dollar amounts ($M USD) via the official Fiscal Data API.',
        default_input={'securityClass': 'ALL', 'cusipFilter': '', 'minOutstandingMil': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'securityClass': {'type': 'string', 'description': "Filter US Treasury MSPD Table 3 marketable issues by security class: 'ALL' returns all CUSIP classes, or select 'Bills' (Bills Maturity Value), 'Notes', 'Bonds', 'TIPS' (Inflation-Protected Securities), or 'FRN' (Floating Rate Notes).", 'enum': ['ALL', 'Bills', 'Notes', 'Bonds', 'TIPS', 'FRN'], 'default': 'ALL'}, 'cusipFilter': {'type': 'string', 'description': "Optional exact 9-character CUSIP (e.g., '912828ZQ6') or case-insensitive substring match against security_class2_desc / CUSIP (e.g., '912810' or '912797').", 'default': ''}, 'minOutstandingMil': {'type': 'number', 'description': 'Minimum outstanding dollar amount in millions of USD (0 to 100,000,000), filtered client-side using exact Decimal arithmetic. Values > 0 exclude reopened tranches with null outstanding_amt.', 'minimum': 0, 'maximum': 100000000, 'default': 0}, 'sortBy': {'type': 'string', 'description': "Deterministic ranking order: 'DATE_DESC' (newest record date and MSPD line order), 'OUTSTANDING_DESC' (newest date then largest outstandingMilUsd first), or 'RATE_DESC' (newest date then highest interestRatePct first).", 'enum': ['DATE_DESC', 'OUTSTANDING_DESC', 'RATE_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MSPD Table 3 CUSIP security records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='fdic-bank-demographics',
        method_name='fetch_fdic_bank_demographics',
        title='FDIC Bank Demographics & Office Network API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract historical and current US bank branch demographics, CBSA metro markets, FDIC supervisory territories, field offices, and total office counts from the official FDIC BankFind Suite Demographics API (1.66M+ bank-quarter snapshots).',
        default_input={'reportDate': '20250630', 'territoryFilter': '', 'cbsaSearch': '', 'minOffices': 0, 'sortBy': 'OFFICES_DESC', 'maxRecords': 20},
        input_schema=_schema({'reportDate': {'type': 'string', 'description': "Call Report date (REPDTE) in YYYYMMDD format (e.g., '20250630') or YYYY-MM-DD. Leave blank ('') to query across all historical periods / latest snapshots.", 'default': '20250630'}, 'territoryFilter': {'type': 'string', 'description': "Optional FDIC supervisory territory code (FDICTERR, e.g., 'WIS', 'DAL', 'ILL', 'KYO', 'SFO'). Leave blank to include all FDIC territories.", 'default': ''}, 'cbsaSearch': {'type': 'string', 'description': "Optional case-insensitive substring match against CBSA market name (CBSANAME) or FDIC field office (FLDOFDCA), e.g., 'Chicago', 'Dallas', 'Columbus'.", 'default': ''}, 'minOffices': {'type': 'integer', 'description': 'Minimum number of total bank offices (OFFTOT, 0 to 50,000). Defaults to 0 to include all institutions.', 'minimum': 0, 'maximum': 50000, 'default': 0}, 'sortBy': {'type': 'string', 'description': 'Order in which FDIC demographic snapshots are retrieved and pushed to the dataset.', 'enum': ['OFFICES_DESC', 'DATE_DESC', 'CERT_ASC'], 'default': 'OFFICES_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDIC bank demographic records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-posasr-shelf-amendments',
        method_name='scrape_sec_posasr_shelf_amendments',
        title='SEC Form POSASR Shelf Amendments API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form POSASR WKSI automatic shelf registration amendments via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filing entities, SIC, file numbers, and cover summary excerpts.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'deregister', 'guarantor', 'selling stockholders', or a company/ticker name. Leave empty for all recent Form POSASR filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form POSASR shelf amendment records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='defillama-lsd-staking',
        method_name='fetch_defillama_lsd_staking',
        title='DefiLlama LSD Staking Rates & ETH Peg API',
        category='Web & Crypto',
        price_per_item_usd=0.002,
        description='Extract live Ethereum liquid staking derivative (LSD) expected vs. market exchange rates, ETH peg deviation spreads (%), protocol fees, and mechanism types directly from the official DefiLlama Yields LSD API.',
        default_input={'mechanismType': 'ALL', 'searchQuery': '', 'maxAbsPegPct': 100, 'sortBy': 'PEG_CLOSEST', 'maxRecords': 20},
        input_schema=_schema({'mechanismType': {'type': 'string', 'description': "Filter LSD tokens by staking reward mechanism ('ALL', 'accruing' for exchange-rate appreciating tokens like rETH/cbETH, or 'rebase' for balance-rebasing tokens like stETH).", 'enum': ['ALL', 'accruing', 'rebase'], 'default': 'ALL'}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matching protocol name, token symbol, or ERC-20 contract address (e.g., 'Lido', 'rETH', 'cbETH', '0xae7ab9').", 'default': ''}, 'maxAbsPegPct': {'type': 'number', 'description': 'Maximum allowed absolute ETH peg spread percentage (0 to 100). When set below 100, keeps only LSD tokens with a finite ethPegSpreadPct satisfying abs(ethPegSpreadPct) <= maxAbsPegPct. Set to 100 to disable peg filtering.', 'minimum': 0, 'maximum': 100, 'default': 100}, 'sortBy': {'type': 'string', 'description': 'Deterministic ranking order applied before slicing maxRecords (null numeric values sort last).', 'enum': ['PEG_CLOSEST', 'DEPEG_LARGEST', 'FEE_ASC', 'SYMBOL_ASC'], 'default': 'PEG_CLOSEST'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized DefiLlama LSD rate records to push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-abs15g-securitizations',
        method_name='scrape_sec_abs15g_securitizations',
        title='SEC Form ABS-15G Securitizations & ABS API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form ABS-15G asset-backed securitizer filings (Rule 15Ga-1 repurchase demands & Rule 15Ga-2 due diligence) via the official SEC EDGAR EFTS API and Archives HTML/XML, with CIK, co-filing entities, SIC, file number, and item summaries.',
        default_input={'dateRange': '90d', 'searchQuery': '', 'issuerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'CMBS', 'CLO', 'Rule 15Ga-2', 'auto', or 'repurchase'. Leave empty for all recent Form ABS-15G filings.", 'default': ''}, 'issuerFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names.', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 500,000 bytes of each filing's primary SEC Archives HTML/XML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form ABS-15G records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mspd-debt-limit',
        method_name='fetch_treasury_mspd_debt_limit',
        title='US Treasury MSPD Statutory Debt Limit API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 2) Statutory Debt Limit, Total Public Debt Subject to Limit, and remaining debt limit headroom via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Sort order for extracted debt limit records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest totalMilUsd amount first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TOTAL_DESC'], 'default': 'DATE_DESC'}, 'categoryFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against debtLimitDesc, class1Desc, and class2Desc (e.g., 'Statutory Debt Limit', 'Balance', 'Public Debt Outstanding', 'Unamortized Discount', 'Other Debt'). Leave blank for all rows.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Mapped server-side to record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized Treasury MSPD Table 2 debt limit records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-424b1-prospectuses',
        method_name='scrape_sec_424b1_prospectuses',
        title='SEC Form 424B1 Prospectuses & Offerings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 424B1 prospectuses, IPOs, and securities offerings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, SIC, file numbers, and prospectus cover summaries.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'underwriters', 'initial public offering', 'common stock', or a security keyword. Leave empty for all recent Form 424B1 prospectuses.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and cover-page fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 424B1 prospectus records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-f8-f80-canadian-ma',
        method_name='scrape_sec_f8_f80_canadian_ma',
        title='SEC Form F-8/F-9/F-80 Canadian M&A API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form F-8, F-9, and F-80 Canadian MJDS cross-border M&A, exchange offer, amalgamation, and arrangement filings via official SEC EDGAR EFTS & Archives with CIK, tickers, co-filers, file number, filing URL, and HTML cover summaries.',
        default_input={'formFilter': 'ALL_CANADIAN_MJDS', 'searchQuery': '', 'companyFilter': '', 'dateRange': '5y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Canadian MJDS form scope: 'ALL_CANADIAN_MJDS' (F-8, F-9, and F-80 including amendments), 'F_8' (Form F-8 & F-8/A exchange offers and business combinations), 'F_9' (Form F-9 & F-9/A historical investment-grade debt/preferred offerings), or 'F_80' (Form F-80 & F-80/A rights/exchange offers and business combinations).", 'enum': ['ALL_CANADIAN_MJDS', 'F_8', 'F_9', 'F_80'], 'default': 'ALL_CANADIAN_MJDS'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text SEC EFTS query (e.g., 'amalgamation', 'arrangement', 'exchange offer', or issuer name). Leave empty to stream all matching Canadian MJDS filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (including stock tickers such as 'CURLF', 'BCE', 'SU', or 'CM').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['1y', '3y', '5y'], 'default': '5y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback, PDF/binary safe) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form F-8/F-9/F-80 records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-13fnt-institutional-notices',
        method_name='scrape_sec_13fnt_institutional_notices',
        title='SEC Form 13F-NT Institutional Notices API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 13F-NT and 13F-NT/A institutional manager notice filings via official SEC EDGAR EFTS and Archives XML/HTML, including CIK, manager name, co-filers, period of report, file number, filing URL, and parent manager/CRD cover summaries.',
        default_input={'dateRange': '90d', 'searchQuery': '', 'managerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EDGAR EFTS custom startdt and enddt parameters.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), e.g., 'BlackRock', 'Goldman', 'Capital', or 'Morgan Stanley'. Leave empty to stream all recent Form 13F-NT filings.", 'default': ''}, 'managerFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'Goldman Sachs', 'Brevan Howard').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 500 KB of each filing's primary SEC Archives XML/HTML cover document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (including parent manager CRD/name mentions, up to 450 chars) and backfill fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 13F-NT records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-sf1-sf3-securitizations',
        method_name='scrape_sec_sf1_sf3_securitizations',
        title='SEC Form SF-1 & SF-3 Securitizations API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form SF-1 and SF-3 asset-backed securitization registration filings with CIK, co-filing issuing trusts & depositors, SIC, file numbers, filing URLs, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_SF', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form SF filing scope: 'ALL_SF' (both Form SF-1/SF-1/A and Form SF-3/SF-3/A filings), 'SF_1' (Form SF-1 & SF-1/A standalone offerings), or 'SF_3' (Form SF-3 & SF-3/A shelf registrations).", 'enum': ['ALL_SF', 'SF_1', 'SF_3'], 'default': 'ALL_SF'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'receivables', 'auto', 'equipment', 'credit card', or 'mortgage'. Leave empty for all recent Form SF-1/SF-3 filings.", 'default': ''}, 'issuerFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against primary companyName, coFilingEntities (issuing trusts/SPVs), and EFTS display_names.', 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form SF-1/SF-3 records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-424b8-abs-prospectuses',
        method_name='scrape_sec_424b8_abs_prospectuses',
        title='SEC Form 424B8 & 424H ABS Prospectuses API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 424B8 and 424H asset-backed securities (ABS) and structured note prospectuses via the official SEC EDGAR EFTS API and Archives HTML, with CIK, co-filing issuing trusts, SIC codes, registration file numbers, and cover summary excerpts.',
        default_input={'formFilter': 'ALL_424B8_424H', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Select which SEC Rule 424 ABS / structured prospectus forms to query via EDGAR EFTS: all Form 424B8 and 424H filings ('ALL_424B8_424H'), Form 424B8 only ('424B8'), or Form 424H preliminary ABS prospectuses only ('424H').", 'enum': ['ALL_424B8_424H', '424B8', '424H'], 'default': 'ALL_424B8_424H'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'receivables', 'auto loan', 'mortgages', 'notes', or a trust/collateral keyword. Leave empty for all recent Form 424B8/424H filings.", 'default': ''}, 'issuerFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities (issuing trusts/co-registrants), and EFTS display_names.', 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 424B8/424H prospectus records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-485bxt-etf-delays',
        method_name='scrape_sec_485bxt_etf_delays',
        title='SEC Form 485BXT ETF Delay Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 485BXT ETF and mutual fund effective-date delay amendments from official SEC EDGAR EFTS and Archives HTML, including CIK, fund trust, tickers, co-filers, file date, file number, explanatory delay excerpt, and filing URL.',
        default_input={'dateRange': '90d', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS ('30d', '90d', or '1y').", 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'ETF', 'Bitcoin', 'iShares', 'Vanguard', or 'Trust'. Leave empty for all recent Form 485BXT filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, tickers, and EFTS display_names.', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 485BXT delay filing records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-summary',
        method_name='fetch_treasury_mts_summary',
        title='US Treasury MTS Table 9 Summary Receipts & Outlays API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract monthly US federal receipts by source, outlays by budget function, and FYTD YoY growth from the official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 9) REST API v1.',
        default_input={'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'excludeHeaderRows': {'type': 'boolean', 'description': "When enabled, skips section header rows where all three dollar columns (currentMonthUsd, currentFytdUsd, priorFytdUsd) are null ('null'). Disable to include section headers such as 'Receipts' and 'Net Outlays'.", 'default': True}, 'categoryFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Individual Income Taxes', 'National Defense', 'Social Security', 'Net Interest', 'Total'). Leave blank for all categories.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.", 'default': ''}, 'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,src_line_nbr), 'DATE_ASC' (record_date,src_line_nbr), or 'FYTD_DESC' (-current_fytd_rcpt_outly_amt).", 'enum': ['DATE_DESC', 'DATE_ASC', 'FYTD_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 9 summary records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='epa-ghg-emissions-facilities',
        method_name='fetch_epa_ghg_emissions_facilities',
        title='US EPA GHG Emissions Facilities (GHGRP) API',
        category='Government & Research',
        price_per_item_usd=0.002,
        description='Extract live US EPA Greenhouse Gas Reporting Program (GHGRP) industrial facility records with parent companies, NAICS codes, reporting subparts, industry types, CEMS usage, CO2 capture flags, coordinates, and FRS IDs from the official US EPA Envirofacts REST API.',
        default_input={'year': 2023, 'state': '', 'searchQuery': '', 'naicsPrefix': '', 'maxRecords': 20},
        input_schema=_schema({'year': {'type': 'integer', 'description': 'GHGRP reporting year (2010 to 2030). Defaults to 2023. Programmatic callers can pass 0 to omit the /YEAR/ path filter.', 'minimum': 2010, 'maximum': 2030, 'default': 2023}, 'state': {'type': 'string', 'description': "Optional 2-letter ASCII US state code (e.g., 'TX', 'LA', 'CA'). Leave blank to query facilities nationwide.", 'default': ''}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched across facilityName, parentCompany, city, reportedIndustryTypes, and naicsCode (e.g., 'REFINERY', 'EXXON', 'HOUSTON').", 'default': ''}, 'naicsPrefix': {'type': 'string', 'description': "Optional ASCII digit prefix filter on naicsCode (e.g., '2211' for electric power generation, '325' for chemical manufacturing, '324110' for petroleum refineries).", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized EPA GHGRP facility records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='usgs-monitoring-locations',
        method_name='fetch_usgs_monitoring_locations',
        title='USGS Water Monitoring Locations & Gauge Directory API',
        category='Government & Research',
        price_per_item_usd=0.002,
        description='Extract live US Geological Survey (USGS) water monitoring locations, streams, groundwater wells, lakes, springs, estuaries, agency codes, HUC codes, altitudes, drainage areas, and aquifer metadata via the official USGS Water Data OGC API.',
        default_input={'siteTypeCode': 'ALL', 'stateName': '', 'searchQuery': '', 'maxRecords': 20},
        input_schema=_schema({'siteTypeCode': {'type': 'string', 'description': "Filter monitoring locations by USGS hydrologic site type code ('ALL' for all site types, 'ST' for Stream, 'GW' for Groundwater, 'LK' for Lake, 'SP' for Spring, or 'ES' for Estuary).", 'enum': ['ALL', 'ST', 'GW', 'LK', 'SP', 'ES'], 'default': 'ALL'}, 'stateName': {'type': 'string', 'description': "Optional full US state or territory name (e.g., 'California', 'Texas', 'Florida', 'Rhode Island'). Leave blank to search across all states.", 'default': ''}, 'searchQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against monitoring location name, county name, agency name, and location ID (e.g., 'Sacramento', 'Travis County', 'USGS-11447650').", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized USGS monitoring location records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-497vpi-annuity-prospectuses',
        method_name='scrape_sec_497vpi_annuity_prospectuses',
        title='SEC Form 497VPI/VPU Annuity & Life Prospectuses API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 497VPI initial and 497VPU updating summary prospectuses for variable annuities, RILAs, and variable life insurance with accession numbers, CIKs, insurers, file numbers, dates, and streamed HTML excerpts via SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_VPI_VPU', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "SEC Form 497VP* filing scope: 'ALL_VPI_VPU' (both 497VPI initial and 497VPU updating summary prospectuses), '497VPI' (Initial Summary Prospectus only), or '497VPU' (Updating Summary Prospectus only).", 'enum': ['ALL_VPI_VPU', '497VPI', '497VPU'], 'default': 'ALL_VPI_VPU'}, 'searchQuery': {'type': 'string', 'description': "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Annuity', 'Life', 'Indexed', 'RILA'). Leave blank to stream all recent Form 497VPI/497VPU filings.", 'default': ''}, 'insurerFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'MassMutual', 'Prudential', 'Pruco', 'NYLIAC', 'Pacific Life').", 'default': ''}, 'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').", 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'includeHtmlSummary': {'type': 'boolean', 'description': 'When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497VPI/497VPU document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.', 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 497VPI/497VPU summary prospectus records to push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-cash-flows',
        method_name='fetch_treasury_dts_cash_flows',
        title='US Treasury DTS Daily Cash Flows API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table II) Deposits and Withdrawals of Operating Cash records across the Treasury General Account (TGA), tax receipts, federal agency outlays, and public debt cash flows via the official Fiscal Data API v1.',
        default_input={'transactionType': 'ALL', 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'transactionType': {'type': 'string', 'description': "Filter DTS Table II rows by transaction type: 'ALL' (both deposits and withdrawals), 'Deposits' (cash inflows), or 'Withdrawals' (cash outflows).", 'enum': ['ALL', 'Deposits', 'Withdrawals'], 'default': 'ALL'}, 'categoryFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against transactionCategory (transaction_catg) and transactionSubDesc (transaction_catg_desc), e.g., 'Taxes', 'Customs', 'Social Security', 'Public Debt', or 'USDA'. Leave blank for all categories.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave blank for no lower date bound.", 'default': ''}, 'sortBy': {'type': 'string', 'description': "Sort order for returned cash flow records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), 'TODAY_DESC' (largest daily todayMilUsd first via Decimal), or 'FYTD_DESC' (largest fiscal-year-to-date fytdMilUsd first via Decimal).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TODAY_DESC', 'FYTD_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS cash flow records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mspd-strips',
        method_name='fetch_treasury_mspd_strips',
        title='US Treasury MSPD STRIPS Holdings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 5) STRIPS holdings, stripped/unstripped balances, reconstituted amounts, and stripped share percentages per CUSIP via the official Fiscal Data API v1.',
        default_input={'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'cusipFilter': '', 'minStrippedAmt': 0, 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Result sort order: 'DATE_DESC' (newest record_date first), 'STRIPPED_DESC' (largest portion_stripped_amt first), or 'SHARE_DESC' (highest computed strippedSharePct first).", 'enum': ['DATE_DESC', 'STRIPPED_DESC', 'SHARE_DESC'], 'default': 'DATE_DESC'}, 'securityClassFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_class1_desc (e.g., 'Notes', 'Bonds', 'TIPS', 'Inflation-Protected'). Leave blank for all security classes.", 'default': ''}, 'cusipFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against either the stripped CUSIP (stripsCusip) or underlying Treasury CUSIP (underlyingCusip, e.g., '912821NT8', '91282CJP7', '912803'). Leave blank for all CUSIPs.", 'default': ''}, 'minStrippedAmt': {'type': 'number', 'description': 'Minimum portion_stripped_amt (in thousands of USD as reported by Treasury MSPD Table 5) required to include a record (0 to 100,000,000,000).', 'minimum': 0, 'maximum': 100000000000, 'default': 0}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized Treasury MSPD Table 5 STRIPS records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='fdic-bank-industry-summary',
        method_name='fetch_fdic_bank_industry_summary',
        title='FDIC Bank Industry Historical Summary API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US state, territory, and national banking industry aggregate balance sheet and income statistics (assets, deposits, equity, net loans, loan loss reserves, net income, securities, and headcount) directly from the official FDIC BankFind Suite Summary API.',
        default_input={'yearFilter': 2025, 'charterType': 'ALL', 'stateCode': '', 'stateNameQuery': '', 'sortBy': 'YEAR_DESC', 'maxRecords': 20},
        input_schema=_schema({'yearFilter': {'type': 'integer', 'description': '4-digit reporting year (YEAR, 1934 to 2030) to filter aggregate statistics. Defaults to 2025. Set to 0 to omit the year filter and pull across latest available years.', 'minimum': 0, 'maximum': 2030, 'default': 2025}, 'charterType': {'type': 'string', 'description': "Filter by FDIC institution charter category: 'ALL' (Commercial Banks and Savings Institutions), 'CB' (Commercial Banks), or 'SI' (Savings Institutions).", 'enum': ['ALL', 'CB', 'SI'], 'default': 'ALL'}, 'stateCode': {'type': 'string', 'description': "Optional 2-letter uppercase US state or territory postal code (PSTALP, e.g., 'TX', 'CA', 'NY', 'US'). Leave blank to include all jurisdictions.", 'default': ''}, 'stateNameQuery': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against stateName and stateCode (e.g., 'California', 'New York', 'All States', 'U.S. States'). Leave blank for all jurisdictions.", 'default': ''}, 'sortBy': {'type': 'string', 'description': "Server-side FDIC API sort order: 'YEAR_DESC' (newest year first), 'STATE_ASC' (alphabetical by state name), or 'ASSETS_DESC' (largest total assets first).", 'enum': ['YEAR_DESC', 'STATE_ASC', 'ASSETS_DESC'], 'default': 'YEAR_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized FDIC industry summary records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n23c-interval-funds',
        method_name='scrape_sec_n23c_interval_funds',
        title='SEC Form N-23C Interval Funds & Repurchase API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-23C (N-23C3A, N-23C3B, N-23C-2) interval fund repurchase offers and closed-end redemption notices with CIK, company name, co-filers, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_N23C', 'searchQuery': '', 'fundFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form N-23C scope: 'ALL_N23C' (N-23C3A, N-23C3B, and N-23C-2 filings including amendments), 'N_23C3A' (Form N-23c-3 periodic repurchase offers), 'N_23C3B' (Form N-23c-3 discretionary repurchase offers), or 'N_23C_2' (Rule 23c-2 notices of intention to redeem securities).", 'enum': ['ALL_N23C', 'N_23C3A', 'N_23C3B', 'N_23C_2'], 'default': 'ALL_N23C'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'repurchase', 'interval', 'tender', 'credit', or advisor name). Leave empty to stream all recent Form N-23C filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Clarion', 'Goldman Sachs', 'CION Ares', 'BlackRock').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and the Investment Company Act fileNumber (e.g., '811-*' or '814-*') with EFTS file_num fallback.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-23C records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-40app-exemptive-relief',
        method_name='scrape_sec_40app_exemptive_relief',
        title='SEC Form 40-APP Exemptive Relief API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 40-APP and 40-APP/A Investment Company Act exemptive relief applications with CIK, applicant name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_40APP', 'searchQuery': '', 'applicantFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form 40-APP filing scope: 'ALL_40APP' (both initial 40-APP and amended 40-APP/A applications), 'INITIAL_40APP' (initial Form 40-APP applications only), or 'AMENDED_40APPA' (Form 40-APP/A amendments only).", 'enum': ['ALL_40APP', 'INITIAL_40APP', 'AMENDED_40APPA'], 'default': 'ALL_40APP'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'co-investment', 'ETF', 'multi-class', 'BlackRock'). Leave empty to stream all recent Form 40-APP filings.", 'default': ''}, 'applicantFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'ProShare', 'VistaShares', 'Manager Directed').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 40-APP records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-public-debt-ops',
        method_name='fetch_treasury_dts_public_debt_ops',
        title='US Treasury DTS Public Debt Operations API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table IIIA) Public Debt Transactions across Issues and Redemptions of Marketable and Nonmarketable securities (Bills, Notes, Bonds, TIPS, Savings, Government Account Series) via the official Fiscal Data API v1.',
        default_input={'transactionType': 'ALL', 'securityMarket': 'ALL', 'securityTypeFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'transactionType': {'type': 'string', 'description': "Filter DTS Table IIIA public debt operations by transaction direction: 'ALL' (both Issues and Redemptions), 'Issues' (public debt issued), or 'Redemptions' (public debt redeemed).", 'enum': ['ALL', 'Issues', 'Redemptions'], 'default': 'ALL'}, 'securityMarket': {'type': 'string', 'description': "Filter DTS Table IIIA operations by marketability: 'ALL' (Marketable & Nonmarketable), 'Marketable' (Bills, Notes, Bonds, TIPS), or 'Nonmarketable' (Government Account Series, Savings, SLGS).", 'enum': ['ALL', 'Marketable', 'Nonmarketable'], 'default': 'ALL'}, 'securityTypeFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against securityType and securityTypeDesc (e.g., 'Bills', 'Notes', 'Bonds', 'Regular Series', 'Cash Management', 'Inflation-Protected', 'Government Account'). Leave blank for all security types.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TODAY_DESC' (largest transaction_today_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TODAY_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Public Debt Transactions records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='bis-central-bank-fx',
        method_name='fetch_bis_central_bank_fx',
        title='BIS Central Bank Foreign Exchange Rates API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract official Bank for International Settlements (BIS) WS_XRU central bank exchange rates against USD (Daily, Monthly, Quarterly) across global currencies and jurisdictions via the zero-auth BIS SDMX REST API v2.',
        default_input={'frequency': 'D', 'currencyFilter': '', 'countryCode': '', 'lastNObservations': 2, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'frequency': {'type': 'string', 'description': "BIS WS_XRU reporting frequency: Daily ('D'), Monthly ('M'), or Quarterly ('Q') period averages against USD.", 'enum': ['D', 'M', 'Q'], 'default': 'D'}, 'currencyFilter': {'type': 'string', 'description': "Optional case-insensitive currency code or name filter matched against BIS CURRENCY or TITLE (e.g., 'EUR', 'JPY', 'MXN', 'GBP', 'Swiss franc'). Leave empty for all currencies.", 'default': ''}, 'countryCode': {'type': 'string', 'description': "Optional 2-letter BIS REF_AREA code (e.g., 'JP', 'GB', 'CH', 'MX', 'XM'). Leave empty for all reporting jurisdictions.", 'default': ''}, 'lastNObservations': {'type': 'integer', 'description': 'Number of most recent observations to request per BIS exchange rate series (1 to 30).', 'minimum': 1, 'maximum': 30, 'default': 2}, 'sortBy': {'type': 'string', 'description': 'Sort extracted BIS FX records by latest observation period, currency code alphabetically, or exchange rate per USD descending.', 'enum': ['DATE_DESC', 'CURRENCY_ASC', 'RATE_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized BIS central bank FX records to push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-pos462b-upsize-offerings',
        method_name='scrape_sec_pos462b_upsize_offerings',
        title='SEC Rule 462(b) Upsize Offerings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Rule 462(b) upsize offering filings (Form S-1MEF, S-3MEF, F-3MEF) with CIK, tickers, co-filing entities, SIC, file number, filing URL, and streamed Explanatory Note / cover HTML summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_462B', 'searchQuery': '', 'companyFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Rule 462(b) upsize registration form scope: 'ALL_462B' (S-1MEF, S-3MEF, and F-3MEF), 'S_1MEF' (Form S-1MEF only), 'S_3MEF' (Form S-3MEF only), or 'F_3MEF' (Form F-3MEF only).", 'enum': ['ALL_462B', 'S_1MEF', 'S_3MEF', 'F_3MEF'], 'default': 'ALL_462B'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), e.g., '462(b)', 'offering', 'underwriter', or 'selling stockholders'. Leave empty to stream all recent Rule 462(b) upsize filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Rule 462(b) upsize filing records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-40-17f2-custody-audits',
        method_name='scrape_sec_40_17f2_custody_audits',
        title='SEC 40-17F2 Custody Audits & 40-17G Bonds API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 40-17F2 surprise custody audit certificates and Form 40-17G fidelity bond filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional streamed HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_CUSTODY_BOND', 'searchQuery': '', 'fundFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Filing scope: 'ALL_CUSTODY_BOND' (both Form 40-17F2 custody audits and Form 40-17G fidelity bonds), 'FORM_40_17F2' (Rule 17f-2 surprise custody verification certificates only), or 'FORM_40_17G' (Rule 17g-1 investment company fidelity bonds only).", 'enum': ['ALL_CUSTODY_BOND', 'FORM_40_17F2', 'FORM_40_17G'], 'default': 'ALL_CUSTODY_BOND'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'custodian', 'PricewaterhouseCoopers', 'Fidelity', 'JPMorgan'). Leave empty to stream all recent custody and fidelity bond filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Vanguard', 'JPMorgan', 'Russell', 'Deloitte').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/text document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber (PDF/binary attachments are skipped gracefully).", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 40-17F2 / 40-17G records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='nyfed-treasury-operations',
        method_name='fetch_nyfed_treasury_operations',
        title='NY Fed Treasury Securities Operations & Auctions API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live Federal Reserve Bank of New York Treasury securities outright purchase and sale auction results by CUSIP, including operation dates, par accepted, weighted average and least favorable accepted prices, and auction totals.',
        default_input={'numAuctions': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'numAuctions': {'type': 'integer', 'description': 'Number of most recent NY Fed Treasury operations to retrieve via /last/{numAuctions}.json (1 to 25).', 'minimum': 1, 'maximum': 25, 'default': 5}, 'cusipFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against CUSIP or securityDescription (e.g., '912797XM4', '91282C', 'B 06/17/27', 'TII').", 'default': ''}, 'acceptedOnly': {'type': 'boolean', 'description': 'When enabled, emit only CUSIP records where parAcceptedUsd > 0.', 'default': False}, 'sortBy': {'type': 'string', 'description': 'Deterministic ranking order for returned Treasury operations CUSIP records (null values sort last).', 'enum': ['OP_DATE_DESC', 'ACCEPTED_DESC', 'TOTAL_ACCEPTED_DESC'], 'default': 'OP_DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized NY Fed Treasury operation CUSIP records to push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='ecb-euro-yield-curve',
        method_name='fetch_ecb_euro_yield_curve',
        title='ECB Euro Area Yield Curve Spot Rates API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract official European Central Bank (ECB) daily euro area AAA government bond spot yield curves across 3M-30Y maturities (Svensson model) via the zero-auth ECB Data Portal SDMX API.',
        default_input={'maturity': 'ALL', 'lastNObservations': 5, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'maturity': {'type': 'string', 'description': "Filter by ECB AAA sovereign yield curve spot rate maturity: 'ALL' queries all 10 standard tenors (3M through 30Y), or select a single maturity code.", 'enum': ['ALL', 'SR_3M', 'SR_6M', 'SR_1Y', 'SR_2Y', 'SR_3Y', 'SR_5Y', 'SR_7Y', 'SR_10Y', 'SR_20Y', 'SR_30Y'], 'default': 'ALL'}, 'lastNObservations': {'type': 'integer', 'description': 'Number of most recent ECB business-day observations per maturity series to request from the ECB SDMX API (1 to 90).', 'minimum': 1, 'maximum': 90, 'default': 5}, 'sortBy': {'type': 'string', 'description': 'Deterministic sort order for returned yield curve observations: newest date first, oldest date first, or highest yield percentage first.', 'enum': ['DATE_DESC', 'DATE_ASC', 'YIELD_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized ECB yield curve records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='ecb-estr-benchmark',
        method_name='fetch_ecb_estr_benchmark',
        title='ECB ESTR Daily Benchmark, Volume & Percentile API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract official European Central Bank Euro Short-Term Rate (€STR) daily benchmarks—volume-weighted rate, 25th/75th rate percentiles, total EUR volume (millions), transaction count, active reporting banks, and top-5 bank share—via the zero-auth ECB SDMX API.',
        default_input={'lastNObservations': 30, 'minRatePct': -10, 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'lastNObservations': {'type': 'integer', 'description': 'Number of most recent ECB €STR publication days to fetch from the ECB Data Portal SDMX API (1 to 365).', 'minimum': 1, 'maximum': 365, 'default': 30}, 'minRatePct': {'type': 'number', 'description': 'Optional minimum volume-weighted €STR rate in percent per annum (-10 to 50). Keep at -10 to include all historical negative and positive rate regimes.', 'minimum': -10, 'maximum': 50, 'default': -10}, 'sortBy': {'type': 'string', 'description': 'Deterministic ranking order for returned daily €STR benchmark snapshots.', 'enum': ['DATE_DESC', 'DATE_ASC', 'VOLUME_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized daily €STR benchmark records to push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-tax-refunds',
        method_name='fetch_treasury_dts_tax_refunds',
        title='US Treasury DTS Income Tax Refunds Issued API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table V) Income Tax Refunds Issued records across Business and Individual checks, EFT refunds, and economic payments via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'refundTypeFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Sort order for returned tax refund records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TODAY_DESC' (largest daily todayMilUsd first via Decimal).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TODAY_DESC'], 'default': 'DATE_DESC'}, 'refundTypeFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against taxRefundType (tax_refund_type) and taxRefundSubDesc (tax_refund_type_desc), e.g., 'Individual', 'Business', 'EFT', 'Checks', or 'Economic Impact'. Leave blank for all refund types.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Income Tax Refunds Issued records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-mai-muni-reps',
        method_name='scrape_sec_mai_muni_reps',
        title='SEC Form MA-I Municipal Advisor Reps API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form MA-I and MA-I/A municipal advisor natural-person representative filings with CIK, advisory firm name, co-filing entities, file number, business location, filing URL, and streamed XML/HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_MAI', 'searchQuery': '', 'firmFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form MA-I filing scope: 'ALL_MAI' (both initial MA-I and amended MA-I/A filings), 'INITIAL_MAI' (initial Form MA-I filings only), or 'AMENDED_MAIA' (Form MA-I/A amendments only).", 'enum': ['ALL_MAI', 'INITIAL_MAI', 'AMENDED_MAIA'], 'default': 'ALL_MAI'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'PFM', 'Piper Sandler', 'Raymond James', 'Stifel', or representative name). Leave empty to stream all recent Form MA-I filings.", 'default': ''}, 'firmFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'PFM', 'Piper Sandler', 'Raymond James', 'Stifel').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 500 KB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form MA-I records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-n8b2-uit-registrations',
        method_name='scrape_sec_n8b2_uit_registrations',
        title='SEC Form N-8B-2 UIT Registrations API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-8B-2 and N-8B-2/A Unit Investment Trust (UIT) registration statements with CIK, trust name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '5y', 'searchQuery': '', 'sponsorFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['1y', '3y', '5y'], 'default': '5y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query passed as 'q' when non-empty (e.g., 'Trust', 'Series', 'Units', or 'Sponsors'). Leave empty to stream all Form N-8B-2 filings.", 'default': ''}, 'sponsorFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Advisors Disciplined', 'Smart Trust', 'FTP Series', 'Strategas').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/text document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback, PDF/binary safe) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-8B-2 UIT records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-t3-trust-indentures',
        method_name='scrape_sec_t3_trust_indentures',
        title='SEC Form T-3 Trust Indentures & Restructuring API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form T-3 and T-3/A Trust Indenture Act qualification applications for debt restructurings, exchange offers, Chapter 11 plans, and convertible notes with CIK, co-filing guarantors, SIC, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped to SEC EDGAR EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').", 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'Senior Notes', 'exchange offer', 'Chapter 11', 'Trustee', or 'convertible'. Leave empty to retrieve all recent Form T-3 filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form T-3 records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-253g-rega-supplements',
        method_name='scrape_sec_253g_rega_supplements',
        title='SEC Form 253G Reg A Supplements API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 253G1 and 253G2 Regulation A offering circulars and supplements with CIK, issuer name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_253G', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Regulation A supplement scope: 'ALL_253G' (both Form 253G1 and Form 253G2 filings), 'FORM_253G1' (Rule 253(g)(1) filings only), or 'FORM_253G2' (Rule 253(g)(2) filings only).", 'enum': ['ALL_253G', 'FORM_253G1', 'FORM_253G2'], 'default': 'ALL_253G'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Tier 2', 'Series', 'real estate', 'Series A', 'minimum investment'). Leave empty to stream all recent Form 253G filings.", 'default': ''}, 'issuerFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Arrived', 'Masterworks', 'Bequest', 'Greene').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback Regulation A fileNumber if missing from EFTS metadata.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 253G records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-financing',
        method_name='fetch_treasury_mts_financing',
        title='US Treasury MTS Table 6 Means of Financing API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement Table 6 (Means of Financing of Deficit or Disposition of Surplus) records across borrowing from the public, Treasury operating cash, SDR holdings, and debt financing via the official Fiscal Data API v1.',
        default_input={'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 20},
        input_schema=_schema({'excludeHeaderRows': {'type': 'boolean', 'description': "When enabled, skips section header rows where all three dollar columns (currentMonthNetUsd, fytdNetUsd, priorFytdNetUsd) are null ('null'). Disable to include section headers such as 'Liability Accounts:' and 'Borrowing from the Public:'.", 'default': True}, 'categoryFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Debt Held by the Public', 'Intragovernmental Holdings', 'Federal Reserve Account', 'Special Drawing Rights', 'Deposit Funds', 'Total'). Leave blank for all categories.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.", 'default': ''}, 'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,src_line_nbr), 'DATE_ASC' (record_date,src_line_nbr), or 'FYTD_DESC' (-fytd_net_txn_amt,-record_date,src_line_nbr).", 'enum': ['DATE_DESC', 'DATE_ASC', 'FYTD_DESC'], 'default': 'DATE_DESC'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 6 Means of Financing records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-s3d-drip-plans',
        method_name='scrape_sec_s3d_drip_plans',
        title='SEC Form S-3D & S-3DPOS DRIP Plans API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form S-3D and S-3DPOS dividend reinvestment and direct stock purchase plan filings with CIK, company name, primaryTicker, tickers, SIC, file number, co-filing entities, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_S3D', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form S-3D filing scope: 'ALL_S3D' (both Form S-3D and S-3DPOS filings), 'S_3D' (initial Form S-3D DRIP registrations only), or 'S_3DPOS' (Form S-3DPOS post-effective amendments only).", 'enum': ['ALL_S3D', 'S_3D', 'S_3DPOS'], 'default': 'ALL_S3D'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'dividend reinvestment', 'direct stock purchase', 'Computershare', or issuer name). Leave empty to stream all recent Form S-3D/S-3DPOS filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Energy Transfer', 'LXP', 'Carnival', 'Bank').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form S-3D/S-3DPOS records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-tax-deposits',
        method_name='fetch_treasury_dts_tax_deposits',
        title='US Treasury DTS Federal Tax Deposits API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table IV) Federal Tax Deposits records across Withheld Income, Individual, Corporate, Excise, Railroad, and Cash deposits via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'depositTypeFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Sort order for returned tax deposit records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), 'TODAY_DESC' (largest daily todayMilUsd first via Decimal), or 'FYTD_DESC' (largest fiscal-year-to-date fytdMilUsd first via Decimal).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TODAY_DESC', 'FYTD_DESC'], 'default': 'DATE_DESC'}, 'depositTypeFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against taxDepositType (tax_deposit_type) and taxDepositSubDesc (tax_deposit_type_desc), e.g., 'Withheld', 'Corporation', 'Individual', 'Railroad', 'Excise', or 'Through Depositaries'. Leave blank for all deposit types.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2023-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Federal Tax Deposits records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mspd-debt-held-public',
        method_name='fetch_treasury_mspd_debt_held_public',
        title='US Treasury MSPD Debt Held by Public API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 4 — Historical Comparison) data across Debt Held by the Public, Intragovernmental Holdings, and Total Public Debt Outstanding with YoY % change via Fiscal Data API v1.',
        default_input={'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'CURRENT_DESC' (largest curr_mth_mil_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CURRENT_DESC'], 'default': 'DATE_DESC'}, 'securityClassFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Public', 'Debt Held by the Public', 'Intragovernmental', 'Total'). Leave blank for all classes.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Mapped server-side to record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized Treasury MSPD Table 4 records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-form5-annual-insiders',
        method_name='scrape_sec_form5_annual_insiders',
        title='SEC Form 5 Annual Insider Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 5 and 5/A annual insider beneficial ownership filings with issuer ticker, reporting owner roles, officer title, transaction codes, derivative counts, total shares transacted, and raw XML URLs via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_FORM5', 'searchQuery': '', 'tickerOrCompany': '', 'dateRange': '90d', 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form 5 filing scope: 'ALL_FORM5' (both Form 5 and amended Form 5/A filings), 'INITIAL_5' (Form 5 filings only), or 'AMENDED_5A' (Form 5/A amendments only).", 'enum': ['ALL_FORM5', 'INITIAL_5', 'AMENDED_5A'], 'default': 'ALL_FORM5'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'gift', 'director', 'trust', 'officer', or 'stock'). Leave empty to stream all recent Form 5 filings.", 'default': ''}, 'tickerOrCompany': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against issuerTicker, issuerName, and EFTS display_names (e.g., 'AMAT', 'Applied Materials', 'Cohen', or 'GLQ').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 5 insider records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-424b7-resale-prospectuses',
        method_name='scrape_sec_424b7_resale_prospectuses',
        title='SEC Form 424B7 Resale Prospectuses API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 424B7 selling-stockholder resale prospectuses with CIK, ticker symbols, co-filing entities, SIC, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['30d', '90d', '1y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text SEC EFTS query (e.g., 'selling stockholders', 'common stock', 'warrants', 'secondary'). Leave empty to stream all recent Form 424B7 filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against companyName, tickers, coFilingEntities, and EFTS display_names.', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback cover fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 424B7 resale prospectus records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-debt-limit',
        method_name='fetch_treasury_dts_debt_limit',
        title='US Treasury DTS Debt Subject to Limit API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table III-C) Debt Subject to Limit balances across Debt Held by the Public, Intragovernmental Holdings, Unamortized Discount, and Statutory Debt Limit via the official Fiscal Data API v1.',
        default_input={'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'CLOSE_BAL_DESC' (largest close_today_bal first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CLOSE_BAL_DESC'], 'default': 'DATE_DESC'}, 'categoryFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against debtCategory and debtCategoryDesc (e.g., 'Statutory Debt Limit', 'Debt Held by the Public', 'Intragovernmental', 'Unamortized Discount', 'Guaranteed Debt'). Leave blank for all categories.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Table III-C Debt Subject to Limit records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-cash-investments',
        method_name='fetch_treasury_dts_cash_investments',
        title='US Treasury DTS Cash Investments API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table III-B — Short-Term Cash Investments) deposits, withdrawals, and depositary Type A/B/C balances via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'transactionFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest total_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TOTAL_DESC'], 'default': 'DATE_DESC'}, 'transactionFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against transactionType and transactionDesc (e.g., 'Deposits', 'Withdrawals', 'Opening Balance', 'Closing Balance', 'Transfers to Depositaries', 'Repo Investment', 'Taxes Received'). Leave blank for all transactions.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2022-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Short-Term Cash Investments records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-budget-results',
        method_name='fetch_treasury_mts_budget_results',
        title='US Treasury MTS Budget Results API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 2 — Summary of Budget and Off-Budget Results) across Receipts, Outlays, Surplus/Deficit, and Means of Financing via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).", 'enum': ['DATE_DESC', 'DATE_ASC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Surplus', 'Receipts', 'Outlays', 'On-Budget', 'Off-Budget', 'Borrowing'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 2 budget results records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-delam-ipo-delays',
        method_name='scrape_sec_delam_ipo_delays',
        title='SEC Form DEL AM IPO Delays API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form DEL AM (Rule 473 Delaying Amendment) IPO & registration delay filings with CIK, SIC code, company name, co-filing entities, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Rule 473', 'delaying amendment', 'registration statement', 'Form S-1', or 'Form F-1'). Leave empty to stream all recent Form DEL AM filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Tidal', 'Victory', 'iPower', 'Fossil').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and enrich fileNumber if omitted in EFTS metadata.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form DEL AM records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-18k-sovereign-debt',
        method_name='scrape_sec_18k_sovereign_debt',
        title='SEC Form 18-K Sovereign Debt Filings API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 18-K and 18-K/A foreign government & sovereign debt annual reports and amendments with CIK, sovereign issuer name, co-filing entities, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'formFilter': 'ALL_18K', 'searchQuery': '', 'sovereignFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'formFilter': {'type': 'string', 'description': "Form 18-K filing scope: 'ALL_18K' (both initial 18-K annual reports and 18-K/A amendments), 'INITIAL_18K' (initial Form 18-K filings only), or 'AMENDED_18KA' (Form 18-K/A amendments only).", 'enum': ['ALL_18K', 'INITIAL_18K', 'AMENDED_18KA'], 'default': 'ALL_18K'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Republic', 'Ministry', 'Kingdom', 'Export-Import', 'Bonds'). Leave empty to stream all recent Form 18-K sovereign filings.", 'default': ''}, 'sovereignFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Canada', 'Manitoba', 'Turkey', 'Uruguay', 'European Investment Bank').", 'default': ''}, 'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '3y'}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 18-K records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-497ad-fund-ads',
        method_name='scrape_sec_497ad_fund_ads',
        title='SEC Form 497AD Fund Advertisements API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 497AD Rule 482 investment company & ETF advertisement filings with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'ETF', 'Closed-End', 'Distribution', 'Yield'). Leave empty to stream all recent Form 497AD filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'Fundrise', 'Prospect', 'Pearl Diver').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber (handling PDF/binary filings gracefully).", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 497AD records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-receipts-outlays',
        method_name='fetch_treasury_mts_receipts_outlays',
        title='US Treasury MTS Receipts & Outlays API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 3 — Summary of Receipts and Outlays) across federal revenue, defense & social security outlays, and surplus/deficit via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).", 'enum': ['DATE_DESC', 'DATE_ASC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Individual Income', 'Defense', 'Social Security', 'Surplus', 'Medicare', 'Customs'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 3 receipts and outlays records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-425-merger-communications',
        method_name='scrape_sec_425_merger_communications',
        title='SEC Form 425 M&A Merger Communications API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Rule 425 M&A merger and business combination communications with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '30d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('7d', '30d', or '90d').", 'enum': ['7d', '30d', '90d'], 'default': '30d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'merger', 'synergies', 'acquisition', 'exchange ratio'). Leave empty to retrieve all recent Rule 425 communications.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Zscaler', 'NuCube', 'NextEra', 'D').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 425 M&A communication records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-monthly-flow',
        method_name='fetch_treasury_mts_monthly_flow',
        title='US Treasury MTS Monthly Flow API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 7 — Receipts and Outlays of the US Government by Month) across Oct-Sep monthly cash flows, individual/corporate tax receipts, and agency outlays via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).", 'enum': ['DATE_DESC', 'DATE_ASC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Individual Income', 'Defense', 'Surplus', 'Social Security'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 7 monthly flow records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-savings-bonds-pcs',
        method_name='fetch_treasury_savings_bonds_pcs',
        title='US Treasury Savings Bonds PCS API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Savings Bonds Issues, Redemptions, and Maturities by Series (Piece Information by Series — savings_bonds_pcs) across Series E, EE, I, H, HH, and legacy series via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'seriesFilter': '', 'typeFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'PIECES_DESC' (largest total_pcs_cnt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'PIECES_DESC'], 'default': 'DATE_DESC'}, 'seriesFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against series_cd (e.g., 'EE', 'I', 'E', 'HH', 'H'). Leave blank for all bond series.", 'default': ''}, 'typeFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against type_cd (e.g., 'Issued', 'Redeemed', 'Outstanding', 'Matured'). Leave blank for all transaction types.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury Savings Bonds PCS records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-posex-exhibit-amendments',
        method_name='scrape_sec_posex_exhibit_amendments',
        title='SEC Form POS EX Exhibit Amendments API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form POS EX post-effective exhibit-only amendments (Rule 462(d)) with CIK, company name, co-filing entities, SIC, business location, file number, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to custom SEC EDGAR EFTS startdt and enddt bounds.', 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query ('q' parameter), such as 'Rule 462(d)', 'opinion', 'exhibit', or 'underwriting'. Leave empty to stream all recent Form POS EX filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form POS EX records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-aw-amendment-withdrawals',
        method_name='scrape_sec_aw_amendment_withdrawals',
        title='SEC Form AW Amendment Withdrawals API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form AW registration & amendment withdrawal requests with CIK, SIC, company name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'withdrawal', 'Rule 477', 'post-effective', 'amendment', or registration type). Leave empty to stream all recent Form AW filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Invesco', 'Prudential', 'Trust', 'ETF').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form AW withdrawal records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-title-xii-advances',
        method_name='fetch_treasury_title_xii_advances',
        title='US Treasury Title XII Advances API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Title XII Advances to State Unemployment Funds (outstanding advance balances, interest rates, draws, and interest accrued/paid) via the official Fiscal Data REST API v2.',
        default_input={'sortBy': 'DATE_DESC', 'stateFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'BALANCE_DESC' (highest outstanding advance balance first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'BALANCE_DESC'], 'default': 'DATE_DESC'}, 'stateFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against state_nm (e.g., 'California', 'New York', 'Connecticut', 'Texas'). Leave blank for all states and territories.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury Title XII state unemployment advance records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-497j-fund-certifications',
        method_name='scrape_sec_497j_fund_certifications',
        title='SEC Form 497J Fund Certifications API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 497J definitive prospectus & SAI certifications of no change with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '30d', 'searchQuery': '', 'trustFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['7d', '30d', '90d'], 'default': '30d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Rule 497(j)', 'ETF', 'Trust', 'Series'). Leave empty to stream all recent Form 497J filings.", 'default': ''}, 'trustFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Tidal Trust', 'Guggenheim', 'UBS', 'Fidelity').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 497J records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-40-24b2-fund-literature',
        method_name='scrape_sec_40_24b2_fund_literature',
        title='SEC Form 40-24B2 Fund Literature API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 40-24B2 investment company sales literature filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '3y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.', 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Fund', 'Portfolio', 'Trust', 'Sales'). Leave empty to stream all recent Form 40-24B2 filings.", 'default': ''}, 'fundFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Northeast', 'AFL CIO', 'Sit', 'Paradigm').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (handling PDF/binary filings gracefully) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 40-24B2 records to extract and push to the dataset (1 to 500).', 'minimum': 1, 'maximum': 500, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-slgs-muni-securities',
        method_name='fetch_treasury_slgs_muni_securities',
        title='US Treasury SLGS Municipal Securities API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury State and Local Government Series (SLGS) municipal arbitrage & escrow securities statistics across Time and Demand Deposits, Certificates of Indebtedness, Notes, and Bonds via the official Fiscal Data REST API v2.',
        default_input={'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'PRINCIPAL_DESC' (largest principal_outstanding_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'PRINCIPAL_DESC'], 'default': 'DATE_DESC'}, 'securityTypeFilter': {'type': 'string', 'description': "Optional case-insensitive filter matched against security_type and security_type_desc, including SLGS category aliases (e.g., 'Time', 'Time Deposit', 'Demand', 'Demand Deposit', 'SLG Note', 'SLG Bond', 'SLG C of I', '90 Day C of I'). Leave blank for all security types.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury SLGS security statistics records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-ncsrs-semiannual-reports',
        method_name='scrape_sec_ncsrs_semiannual_reports',
        title='SEC Form N-CSRS Semi-Annual Reports API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form N-CSRS mutual fund and ETF certified semi-annual shareholder reports with CIK, fund tickers, entity name, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').", 'enum': ['30d', '90d', '1y'], 'default': '90d'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'Vanguard', 'Fidelity', 'iShares', 'bond'). Leave empty to retrieve all recent Form N-CSRS shareholder reports.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Vanguard', 'BlackRock', 'Nuveen', 'QQQX').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form N-CSRS semi-annual shareholder report records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-1sa-rega-semiannuals',
        method_name='scrape_sec_1sa_rega_semiannuals',
        title='SEC Form 1-SA Reg A Semiannual Reports API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form 1-SA & 1-SA/A Regulation A Tier 2 semiannual financial reports with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').", 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'real estate', 'revenue', 'offering', 'fund'). Leave empty to retrieve all recent Form 1-SA filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Arrived', 'Connect Invest', 'Greenfield').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form 1-SA Reg A semiannual financial report records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-securities-redemptions',
        method_name='fetch_treasury_securities_redemptions',
        title='US Treasury Securities Redemptions API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US TreasuryDirect Electronic Securities Redemptions (counts and USD amounts across Marketable Bills, Notes, Bonds, TIPS, and Savings Bonds E, EE, and I) via the official US Treasury Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'AMOUNT_DESC' (largest securities_redeemed_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'AMOUNT_DESC'], 'default': 'DATE_DESC'}, 'securityTypeFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_type_desc (e.g., 'Marketable', 'Non-marketable', 'Savings'). Leave blank for all security types.", 'default': ''}, 'securityClassFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Bill', 'Note', 'Bond', 'TIPS', 'EE', 'I'). Leave blank for all security classes.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury Securities Redemptions records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-car-regcf-annuals',
        method_name='scrape_sec_car_regcf_annuals',
        title='SEC Form C-AR Reg CF Annual Reports API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form C-AR Regulation Crowdfunding startup annual financial reports with CIK, company name, co-filing entities, SIC code, file number, business location, filing URL, and financial XML/HTML summaries via official SEC EDGAR EFTS & Archives.',
        default_input={'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').", 'enum': ['90d', '1y', '3y'], 'default': '1y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'revenue', 'software', 'AI', 'biotech'). Leave empty to retrieve all recent Form C-AR annual reports.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': 'Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names.', 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form C-AR Regulation Crowdfunding annual report records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='sec-ta1-transfer-agents',
        method_name='scrape_sec_ta1_transfer_agents',
        title='SEC Form TA-1 Transfer Agent Registrations API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.003,
        description='Extract live US SEC Form TA-1 & TA-1/A transfer agent registrations and amendments via official SEC EDGAR EFTS and Archives: CIK, company name, file number, business location, filing URL, and XML/HTML cover summaries.',
        default_input={'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 20},
        input_schema=_schema({'dateRange': {'type': 'string', 'description': "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('1y', '3y', or '5y').", 'enum': ['1y', '3y', '5y'], 'default': '3y'}, 'searchQuery': {'type': 'string', 'description': "Optional full-text EFTS search query (e.g., 'trust', 'transfer', 'bank', 'securities'). Leave empty to retrieve all recent Form TA-1 filings.", 'default': ''}, 'companyFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Computershare', 'Equiniti', 'Carta', 'Janus').", 'default': ''}, 'includeHtmlSummary': {'type': 'boolean', 'description': "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.", 'default': True}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of deduplicated SEC Form TA-1 transfer agent registration records to extract and push to the dataset (1 to 1,000).', 'minimum': 1, 'maximum': 1000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-securities-sales-term',
        method_name='fetch_treasury_securities_sales_term',
        title='US Treasury Securities Sales by Term API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US TreasuryDirect Securities Sales by Term records (Bills, Notes, Bonds, TIPS, and Series EE & I savings bonds) with sold counts, dollar volumes, and certificate-of-indebtedness flags via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'termFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'AMOUNT_DESC' (largest securities_sold_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'AMOUNT_DESC'], 'default': 'DATE_DESC'}, 'securityClassFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Bill', 'Note', 'Bond', 'TIPS', 'EE', 'I'). Leave blank for all security classes.", 'default': ''}, 'termFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against security_term_nbr (e.g., '4', '13', '26', '52' for Bills in weeks; '2', '5', '10', '30' for Notes/Bonds/TIPS in years; or '4-Week', '13-Week', '10-Year' if matching labeled terms). Leave blank for all terms.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US TreasuryDirect Securities Sales by Term records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-dts-tax-transfers',
        method_name='fetch_treasury_dts_tax_transfers',
        title='US Treasury DTS Tax Transfers API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Daily Treasury Statement (DTS Table IV — Inter-Agency Tax Transfers) daily, month-to-date, and fiscal-year-to-date federal tax transfer flows via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'TODAY_AMT_DESC' (largest daily today_amt transfer first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'TODAY_AMT_DESC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification (e.g., 'Withheld', 'Corporate Income', 'Railroad Retirement', 'Miscellaneous Excise'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury DTS Inter-Agency Tax Transfers records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-savings-bonds-mud',
        method_name='fetch_treasury_savings_bonds_mud',
        title='US Treasury Savings Bonds MUD API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Savings Bonds Matured Unredeemed Debt (savings_bonds_mud) monthly issued and unredeemed bond counts across Series E, EE, H, HH, SN, and legacy series via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'seriesFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'OUTSTANDING_DESC' (largest bonds_out_cnt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'OUTSTANDING_DESC'], 'default': 'DATE_DESC'}, 'seriesFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against series_cd (e.g., 'EE', 'E', 'H', 'HH', 'SN'). Leave blank for all bond series.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury Savings Bonds MUD records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-agency-borrowing',
        method_name='fetch_treasury_mts_agency_borrowing',
        title='US Treasury MTS Agency Borrowing API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 6C — Federal Agency Borrowing Financed Through the Issue of Treasury Securities) net transactions and monthly account balances via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CLOSING_BAL_DESC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Treasury', 'Housing', 'Agriculture', 'Education', 'Total'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 6C federal agency borrowing records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-trust-investments',
        method_name='fetch_treasury_mts_trust_investments',
        title='US Treasury MTS Trust Investments API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 6D — Investments of Federal Government Accounts in Federal Securities) across trust fund balances, net transactions, and FYTD flows via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CLOSING_BAL_DESC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Social Security', 'Medicare', 'Civil Service', 'Military', 'Total'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 6D trust investment records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-loan-financing',
        method_name='fetch_treasury_mts_loan_financing',
        title='US Treasury MTS Loan Financing API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 6E — Guaranteed and Direct Loan Financing Accounts) net transactions and monthly account balances via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CLOSING_BAL_DESC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Education', 'Housing', 'Small Business', 'Agriculture', 'Net Activity'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 6E guaranteed and direct loan financing records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
    ActorSpec(
        slug='treasury-mts-trust-fund-impact',
        method_name='fetch_treasury_mts_trust_fund_impact',
        title='US Treasury MTS Trust Fund Impact API',
        category='Financial & SEC Filings',
        price_per_item_usd=0.002,
        description='Extract live US Treasury Monthly Treasury Statement (MTS Table 8 — Trust Fund Impact on Budget Results and Investment Holdings) monthly/FYTD receipts, outlays, and trust fund investment balances via the official Fiscal Data REST API v1.',
        default_input={'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 20},
        input_schema=_schema({'sortBy': {'type': 'string', 'description': "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).", 'enum': ['DATE_DESC', 'DATE_ASC', 'CLOSING_BAL_DESC'], 'default': 'DATE_DESC'}, 'classificationFilter': {'type': 'string', 'description': "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Old-Age', 'Hospital Insurance', 'Highways', 'Airport', 'Military Retirement', 'Total'). Leave blank for all classifications.", 'default': ''}, 'startDate': {'type': 'string', 'description': "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.", 'default': ''}, 'maxRecords': {'type': 'integer', 'description': 'Maximum number of normalized US Treasury MTS Table 8 trust fund impact records to extract and push to the dataset (1 to 2,000).', 'minimum': 1, 'maximum': 2000, 'default': 20}}),
    ),
)

ACTORS_BY_SLUG: dict[str, ActorSpec] = {actor.slug: actor for actor in ACTORS}
ACTORS_BY_METHOD: dict[str, ActorSpec] = {actor.method_name: actor for actor in ACTORS}


def get_actor(identifier: str) -> ActorSpec:
    """Resolve an Actor by slug, ``username~slug``, or SDK method name."""
    cleaned = identifier.strip()
    if "~" in cleaned:
        _, cleaned = cleaned.split("~", 1)
    if cleaned in ACTORS_BY_SLUG:
        return ACTORS_BY_SLUG[cleaned]
    if cleaned in ACTORS_BY_METHOD:
        return ACTORS_BY_METHOD[cleaned]
    available = ", ".join(ACTORS_BY_SLUG.keys())
    raise KeyError(f"Unknown Actor '{identifier}'. Available slugs: {available}")


def list_actors(
    *,
    category: str | None = None,
    search: str | None = None,
) -> list[ActorSpec]:
    """Return Actors filtered by optional category or substring search."""
    results = list(ACTORS)
    if category:
        cat_lower = category.strip().lower()
        results = [a for a in results if cat_lower in a.category.lower()]
    if search:
        q = search.strip().lower()
        results = [
            a
            for a in results
            if q in a.slug.lower()
            or q in a.title.lower()
            or q in a.description.lower()
            or q in a.category.lower()
            or q in a.method_name.lower()
        ]
    return results


def estimate_actor_cost(identifier: str, items: int) -> CostEstimate:
    """Calculate estimated Pay-Per-Event USD cost for ``items`` dataset records."""
    if items < 0:
        raise ValueError("items must be >= 0")
    spec = get_actor(identifier)
    cost = round(spec.price_per_item_usd * items, 6)
    return CostEstimate(
        slug=spec.slug,
        title=spec.title,
        items=items,
        price_per_item_usd=spec.price_per_item_usd,
        estimated_cost_usd=cost,
        store_url=spec.store_url,
    )
