# apify-b2b-leads

Official Python SDK, CLI & AI Agent Tool Kit (**OpenAI Function Calling**, **Anthropic Claude**, **LangChain**, **CrewAI**, and **FastMCP**) for [`murmuring_booth`](https://apify.com/murmuring_booth)'s **308 commercial Pay-Per-Event B2B Lead Generation & Intelligence Apify Actors**.

- **Zero bloat:** Only `httpx>=0.27.0` and `pydantic>=2.0.0`.
- **Sync & Async clients:** Built-in exponential backoff retries on `429` / `5xx` / transient network errors.
- **308 typed convenience methods:** Full autocomplete for every Actor.
- **CRM & Excel-ready exports:** Flattens nested dicts & lists cleanly to UTF-8 BOM CSV or JSONL.
- **Drop-in AI Agent Tools:** Generate tool schemas for OpenAI, Anthropic, LangChain, CrewAI, or register all 308 Actors on a FastMCP server in one line.
- **CLI included:** `b2b-leads list`, `info`, `cost`, `run`, and `export-csv`.

Browse all 308 Actors on Apify Store: **https://apify.com/murmuring_booth**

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

# Pass all 308 (or a subset of) B2B lead-gen tools directly to OpenAI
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

#### FastMCP Server (All 308 Actors in One Line)

```python
from apify_b2b_leads import B2BLeadsClient, register_fastmcp_tools

# Works with any FastMCP server instance exposing @mcp.tool(name=..., description=...)
register_fastmcp_tools(mcp, client=B2BLeadsClient())
```

---

## CLI Usage (`b2b-leads`)

```bash
# List all 308 Actors with Pay-Per-Event pricing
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

## All 308 Apify Pay-Per-Event Actors (`murmuring_booth`)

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
| 26 | [`sec-form4-insider-trading`](https://apify.com/murmuring_booth/sec-form4-insider-trading) | `$0.0030` | `fetch_sec_form4_insider_trades` | SEC EDGAR Form 4 executive buy/sell insider transactions, share prices, USD values & 10b5-1 plan flags |
| 27 | [`sec-13f-hedge-fund-holdings`](https://apify.com/murmuring_booth/sec-13f-hedge-fund-holdings) | `$0.0035` | `fetch_sec_13f_holdings` | SEC EDGAR Form 13F-HR institutional holdings with normalized USD values, CUSIPs, Put/Call & voting authority |
| 28 | [`sec-8k-material-events`](https://apify.com/murmuring_booth/sec-8k-material-events) | `$0.0030` | `fetch_sec_8k_material_events` | SEC EDGAR Form 8-K material events: M&A deals (1.01/2.01), cyber incidents (1.05) & exec changes (5.02) |
| 29 | [`worldbank-procurement-tenders`](https://apify.com/murmuring_booth/worldbank-procurement-tenders) | `$0.0020` | `find_worldbank_tenders` | World Bank public procurement tenders, RFPs & contract awards with agency contacts, emails, budgets & winners |
| 30 | [`eu-ted-public-tenders`](https://apify.com/murmuring_booth/eu-ted-public-tenders) | `$0.0025` | `find_eu_ted_tenders` | Official EU TED v3 public procurement tenders & awards with buyer emails, CPV codes, budgets & winners |
| 31 | [`nvd-cisa-kev-vuln-intel`](https://apify.com/murmuring_booth/nvd-cisa-kev-vuln-intel) | `$0.0025` | `fetch_nvd_cisa_kev_vulns` | NIST NVD CVE 2.0 CVSS/CPE/CWE, CISA KEV deadlines & ransomware flags, plus FIRST.org EPSS probabilities |
| 32 | [`crossref-grant-funded-labs`](https://apify.com/murmuring_booth/crossref-grant-funded-labs) | `$0.0022` | `find_crossref_grant_labs` | Crossref grant-funded R&D labs, Principal Investigators, ORCID URLs, award numbers & funder DOIs |
| 33 | [`wikidata-company-entity-graph`](https://apify.com/murmuring_booth/wikidata-company-entity-graph) | `$0.0025` | `resolve_wikidata_entities` | Wikidata SPARQL corporate entity graph: LEI, SEC CIK, ISIN, tickers, parent/subsidiary trees & websites |
| 34 | [`apple-podcasts-episode-sponsors`](https://apify.com/murmuring_booth/apple-podcasts-episode-sponsors) | `$0.0025` | `extract_podcast_episode_sponsors` | Podcast episode sponsors, clean advertiser domains, promo codes, tracking URLs & host emails via RSS |
| 35 | [`chrome-firefox-addon-cross-market`](https://apify.com/murmuring_booth/chrome-firefox-addon-cross-market) | `$0.0020` | `scrape_firefox_cross_market_addons` | Mozilla AMO v5 Firefox Add-ons intel with Chrome Web Store cross-market checks & Micro-PE staleness flags |
| 36 | [`nih-reporter-biotech-grants`](https://apify.com/murmuring_booth/nih-reporter-biotech-grants) | `$0.0030` | `find_nih_biotech_grants` | NIH RePORTER v2 funded biotech labs, Principal Investigators, SBIR/STTR awards & grant amounts |
| 37 | [`federal-register-reg-intel`](https://apify.com/murmuring_booth/federal-register-reg-intel) | `$0.0020` | `monitor_federal_register` | US Federal Register Rules, Proposed Rules, Executive Orders, CFR citations, RINs & comment deadlines |
| 38 | [`epa-echo-compliance-intel`](https://apify.com/murmuring_booth/epa-echo-compliance-intel) | `$0.0025` | `fetch_epa_echo_compliance` | US EPA ECHO Clean Water Act facility violations, enforcement actions, penalties & SIC/NAICS geolocation |
| 39 | [`openfda-maude-device-events`](https://apify.com/murmuring_booth/openfda-maude-device-events) | `$0.0025` | `monitor_openfda_maude_events` | Official FDA MAUDE medical device malfunction, injury & death reports with manufacturers & clinical narratives |
| 40 | [`clinicaltrials-gov-biotech`](https://apify.com/murmuring_booth/clinicaltrials-gov-biotech) | `$0.0040` | `scrape_clinicaltrials_biotech` | Live ClinicalTrials.gov v2 biotech trials, interventions, lead sponsors, enrollment counts, investigator contacts & site countries |
| 41 | [`sec-xbrl-financial-facts`](https://apify.com/murmuring_booth/sec-xbrl-financial-facts) | `$0.0030` | `fetch_sec_xbrl_facts` | Normalized SEC EDGAR XBRL company financial facts (revenue, net income, operating income, EPS, assets, cash) from 10-K/10-Q filings |
| 42 | [`usaspending-gov-contracts`](https://apify.com/murmuring_booth/usaspending-gov-contracts) | `$0.0030` | `search_usaspending_contracts` | US federal government contracts, prime recipients, USD award amounts, NAICS codes, awarding agencies & performance locations |
| 43 | [`cms-open-payments-pharma`](https://apify.com/murmuring_booth/cms-open-payments-pharma) | `$0.0030` | `scrape_cms_open_payments` | US CMS Open Payments (Sunshine Act) pharma & MedTech payments to physicians & hospitals with NPI, drug/device, NDC & USD amounts |
| 44 | [`fdic-bank-financials`](https://apify.com/murmuring_booth/fdic-bank-financials) | `$0.0020` | `fetch_fdic_bank_financials` | US FDIC BankFind Suite institutions, quarterly Call Report balance sheets, deposits, ROA/ROE & failed bank resolutions |
| 45 | [`treasury-fiscal-debt`](https://apify.com/murmuring_booth/treasury-fiscal-debt) | `$0.0020` | `fetch_treasury_fiscal_data` | U.S. Treasury Debt to the Penny, average interest rates, Treasury securities auctions (CUSIPs, yields, bid-to-cover) & MTS receipts/outlays |
| 46 | [`openfda-fda-recalls-events`](https://apify.com/murmuring_booth/openfda-fda-recalls-events) | `$0.0020` | `scrape_openfda_recalls_events` | Official OpenFDA drug, medical device & food enforcement recalls plus MAUDE device adverse event reports with ISO dates |
| 47 | [`nih-reporter-biomed-grants`](https://apify.com/murmuring_booth/nih-reporter-biomed-grants) | `$0.0025` | `search_nih_biomed_grants` | NIH RePORTER v2 funded biomedical research grants, direct/indirect budgets, Principal Investigators, org UEIs & abstracts |
| 48 | [`federal-register-regulations`](https://apify.com/murmuring_booth/federal-register-regulations) | `$0.0020` | `fetch_federal_register_rules` | Official US Federal Register v1 final rules, proposed rules, notices & presidential documents with CFR citations, dockets & comment deadlines |
| 49 | [`gleif-corporate-lei-graph`](https://apify.com/murmuring_booth/gleif-corporate-lei-graph) | `$0.0020` | `fetch_gleif_lei_records` | Official GLEIF JSON:API Legal Entity Identifier (LEI) records, addresses, BIC/MIC codes & direct/ultimate parent ownership hierarchies |
| 50 | [`propublica-nonprofit-990`](https://apify.com/murmuring_booth/propublica-nonprofit-990) | `$0.0020` | `search_propublica_990_orgs` | ProPublica Nonprofit Explorer v2 IRS Form 990/990-EZ/990-PF revenues, expenses, assets, liabilities, officer pay ratios & PDF links |
| 51 | [`europepmc-biomed-publications`](https://apify.com/murmuring_booth/europepmc-biomed-publications) | `$0.0020` | `search_europepmc_publications` | EMBL-EBI Europe PMC peer-reviewed biomedical publications, preprints, abstracts, author affiliations, grants & citation counts |
| 52 | [`sec-form-d-reg-d-offerings`](https://apify.com/murmuring_booth/sec-form-d-reg-d-offerings) | `$0.0020` | `fetch_sec_form_d_offerings` | Live SEC EDGAR Form D & D/A Reg D private placement XML filings: offering sizes, amounts sold, investors, exemptions & execs |
| 53 | [`defillama-yields-tvl-intel`](https://apify.com/murmuring_booth/defillama-yields-tvl-intel) | `$0.0020` | `fetch_defillama_tvl_yields` | DefiLlama public JSON APIs for DeFi protocol TVL, 1d/7d flows, audits & cross-chain yield pool APY, base/reward yields & IL risk |
| 54 | [`cpsc-product-recalls`](https://apify.com/murmuring_booth/cpsc-product-recalls) | `$0.0020` | `search_cpsc_recalls` | Official US CPSC SaferProducts.gov consumer product recalls, hazards, injuries, units affected, manufacturers, importers & retailers |
| 55 | [`arxiv-ai-research-preprints`](https://apify.com/murmuring_booth/arxiv-ai-research-preprints) | `$0.0020` | `search_arxiv_preprints` | Official arXiv Atom API AI, ML, NLP, CV & quant preprints with titles, abstracts, authors, categories, DOIs, dates & PDF links |
| 56 | [`openfda-drugs-approvals-nda`](https://apify.com/murmuring_booth/openfda-drugs-approvals-nda) | `$0.0020` | `search_openfda_drug_approvals` | Official OpenFDA Drugs@FDA NDA, ANDA & BLA drug approvals with sponsors, brands, active ingredients, dosage forms & approval dates |
| 57 | [`sec-s1-ipo-filings`](https://apify.com/murmuring_booth/sec-s1-ipo-filings) | `$0.0020` | `fetch_sec_s1_ipo_filings` | Live SEC EDGAR S-1, S-1/A, F-1 & 424B4 IPO registration filings with CIKs, tickers, SIC codes, states & EDGAR URLs |
| 58 | [`usgs-earthquakes-catastrophe`](https://apify.com/murmuring_booth/usgs-earthquakes-catastrophe) | `$0.0020` | `fetch_usgs_seismic_events` | Official USGS FDSN GeoJSON global earthquake, tsunami advisory, ShakeMap MMI/CDI intensity & PAGER catastrophe alert feed |
| 59 | [`huggingface-models-spaces-intel`](https://apify.com/murmuring_booth/huggingface-models-spaces-intel) | `$0.0020` | `search_huggingface_hub` | Official HuggingFace Hub REST API for trending AI models & Spaces with downloads, likes, pipeline/SDK tags & gating flags |
| 60 | [`osv-supply-chain-vuln-intel`](https://apify.com/murmuring_booth/osv-supply-chain-vuln-intel) | `$0.0020` | `audit_osv_package_vulns` | Official OSV.dev REST API open-source supply-chain CVEs, CVSS vectors, CWE IDs & fixed remediation versions across 7 ecosystems |
| 61 | [`openfda-faers-drug-events`](https://apify.com/murmuring_booth/openfda-faers-drug-events) | `$0.0020` | `scrape_openfda_faers_events` | Official OpenFDA FAERS drug adverse event safety reports with suspect drugs, MedDRA reactions, seriousness flags & patient demographics |
| 62 | [`npm-registry-maintainer-leads`](https://apify.com/murmuring_booth/npm-registry-maintainer-leads) | `$0.0020` | `scrape_npm_maintainer_leads` | Official npm Registry Search API JavaScript/TypeScript packages with maintainer emails, 30d/7d downloads, dependents, quality scores & GitHub links |
| 63 | [`sec-10k-10q-filings`](https://apify.com/murmuring_booth/sec-10k-10q-filings) | `$0.0020` | `search_sec_10k_10q_filings` | Live SEC EDGAR 10-K, 10-Q & 20-F periodic earnings filings with CIKs, tickers, SIC codes, period-ending dates, states & EDGAR URLs |
| 64 | [`pubchem-pharma-compounds`](https://apify.com/murmuring_booth/pubchem-pharma-compounds) | `$0.0020` | `fetch_pubchem_compounds` | Official NIH PubChem PUG-REST API pharmaceutical compounds & formulas with CIDs, SMILES, InChIKeys, IUPAC names, XLogP, TPSA & Lipinski counts |
| 65 | [`sec-13d-activist-holdings`](https://apify.com/murmuring_booth/sec-13d-activist-holdings) | `$0.0030` | `scrape_sec_13d_activist_holdings` | Live SEC EDGAR Schedule 13D, 13D/A, 13G & 13G/A beneficial ownership XML filings with CUSIPs, reporting persons, shares, ownership % & Item 4 purpose |
| 66 | [`crates-io-rust-ecosystem`](https://apify.com/murmuring_booth/crates-io-rust-ecosystem) | `$0.0020` | `scrape_crates_io_rust` | Official Crates.io Registry API Rust packages with download trends, version metadata, repository/docs URLs & GitHub maintainer/team ownership |
| 67 | [`ror-research-org-graph`](https://apify.com/murmuring_booth/ror-research-org-graph) | `$0.0020` | `search_ror_organizations` | Official ROR v2 API R&D companies, universities, labs & funders with parent/child entity graphs, domains, FundRef, ISNI & Wikidata IDs |
| 68 | [`sec-def14a-proxy-comp`](https://apify.com/murmuring_booth/sec-def14a-proxy-comp) | `$0.0020` | `search_sec_def14a_proxies` | Live SEC EDGAR DEF 14A, DEFM14A merger & DFAN14A contested activist proxy filings with CIKs, tickers, SIC codes, states & EDGAR URLs |
| 69 | [`dockerhub-container-intel`](https://apify.com/murmuring_booth/dockerhub-container-intel) | `$0.0020` | `search_dockerhub_containers` | Official Docker Hub Registry v2 API container repositories with exact pull counts, stars, official/automated flags, collaborators & timestamps |
| 70 | [`nuget-dotnet-packages`](https://apify.com/murmuring_booth/nuget-dotnet-packages) | `$0.0020` | `search_nuget_packages` | Official NuGet V3 Azure Search API .NET packages with download totals, verified owners, package types (DotnetTool/McpServer) & CVE/GHSA advisories |
| 71 | [`nhtsa-vehicle-recalls`](https://apify.com/murmuring_booth/nhtsa-vehicle-recalls) | `$0.0020` | `fetch_nhtsa_vehicle_recalls` | Official US DOT NHTSA v1 vehicle safety recalls, owner complaints, component defects, remedies, crash/fire/injury counts & OTA update flags |
| 72 | [`wikimedia-brand-attention`](https://apify.com/murmuring_booth/wikimedia-brand-attention) | `$0.0020` | `fetch_wikimedia_brand_attention` | Official Wikimedia REST v1 Wikipedia pageview attention signals, 7d-vs-7d momentum percentages, daily time-series, Wikidata QIDs & top trending pages |
| 73 | [`rubygems-maintainer-leads`](https://apify.com/murmuring_booth/rubygems-maintainer-leads) | `$0.0020` | `scrape_rubygems_maintainers` | Official RubyGems.org REST v1 Ruby packages with download counts, MFA enforcement posture, source repositories & verified maintainer handles |
| 74 | [`pypistats-python-downloads`](https://apify.com/murmuring_booth/pypistats-python-downloads) | `$0.0020` | `scrape_pypi_package_stats` | Official PyPI JSON API and PyPIStats REST API Python packages with 30d/7d/1d download velocity, licenses, release dates, author emails & repository links |
| 75 | [`defillama-protocols-tvl`](https://apify.com/murmuring_booth/defillama-protocols-tvl) | `$0.0020` | `fetch_defillama_protocols` | Official DefiLlama Protocols REST API across 9,000+ DeFi protocols with TVL USD, 1h/1d/7d changes, market cap, chains, audit counts & links |
| 76 | [`nasa-eonet-natural-hazards`](https://apify.com/murmuring_booth/nasa-eonet-natural-hazards) | `$0.0020` | `fetch_nasa_eonet_hazards` | Official NASA EONET v3 API global wildfires, severe storms, cyclones, volcanoes, floods, landslides & sea/lake ice hazards with GeoJSON coordinates & observation history |
| 77 | [`dexscreener-token-pools`](https://apify.com/murmuring_booth/dexscreener-token-pools) | `$0.0020` | `search_dexscreener_pools` | Official DexScreener REST API live DEX token pools & boosted tokens with USD liquidity, 24h volume, buys/sells, price changes & FDV across 50+ chains |
| 78 | [`imf-weo-macro-forecasts`](https://apify.com/murmuring_booth/imf-weo-macro-forecasts) | `$0.0020` | `fetch_imf_weo_forecasts` | Official IMF DataMapper REST API World Economic Outlook (WEO) country & regional macro forecasts across GDP growth, CPI inflation, debt, unemployment & current account |
| 79 | [`hackernews-yc-hiring-launches`](https://apify.com/murmuring_booth/hackernews-yc-hiring-launches) | `$0.0020` | `scrape_hackernews_hiring_launches` | Official Hacker News Algolia Search API v1 Ask HN: Who is hiring? startup job postings & Show HN launches with company names, roles, locations, remote flags, salaries, emails & URLs |
| 80 | [`sec-form-c-crowdfunding`](https://apify.com/murmuring_booth/sec-form-c-crowdfunding) | `$0.0035` | `scrape_sec_form_c_crowdfunding` | Live SEC EDGAR Form C, C/A, C-U & C-AR Reg CF startup crowdfunding XML filings with target/max offerings, funding portals, revenue, cash, net income, employees & CEO signers |
| 81 | [`openfda-device-510k`](https://apify.com/murmuring_booth/openfda-device-510k) | `$0.0020` | `search_openfda_device_510k` | Official OpenFDA Medical Device 510(k) premarket clearances with K-numbers, applicants, contacts, product codes, advisory panels, decision dates & CDRH PMN links |
| 82 | [`geckoterminal-dex-pools`](https://apify.com/murmuring_booth/geckoterminal-dex-pools) | `$0.0020` | `fetch_geckoterminal_dex_pools` | Official GeckoTerminal REST API v2 trending, top liquidity & newly created on-chain DEX pools across Solana, Ethereum, Base, Arbitrum, BSC, Polygon, Avalanche, Sui & TON |
| 83 | [`kraken-spot-markets`](https://apify.com/murmuring_booth/kraken-spot-markets) | `$0.0020` | `fetch_kraken_spot_markets` | Official Kraken Spot Public REST API trading pairs, top-of-book bid/ask spreads in bps, 24h OHLCV, VWAP, trade counts, max margin leverage & tick sizes |
| 84 | [`orcid-research-scholars`](https://apify.com/murmuring_booth/orcid-research-scholars) | `$0.0020` | `search_orcid_scholars` | Official ORCID Public API v3.0 Expanded Search academic researchers, ORCID iDs, public emails, alternate names & institutional affiliations |
| 85 | [`zenodo-open-research`](https://apify.com/murmuring_booth/zenodo-open-research) | `$0.0020` | `search_zenodo_research` | Official CERN Zenodo REST API open AI datasets, software artifacts, publications, DOIs, creator ORCIDs, affiliations, file sizes & download/view metrics |
| 86 | [`deps-dev-openssf-intel`](https://apify.com/murmuring_booth/deps-dev-openssf-intel) | `$0.0030` | `inspect_deps_dev_openssf` | Official Google Open Source Insights (deps.dev API v3) package risk intel across PyPI, npm, Cargo, Go, Maven & NuGet with OpenSSF Scorecard, OSS-Fuzz, SLSA attestations, advisories, GitHub stars & dependency counts |
| 87 | [`openfda-food-enforcement`](https://apify.com/murmuring_booth/openfda-food-enforcement) | `$0.0020` | `search_openfda_food_recalls` | Official US FDA openFDA Food Enforcement Recall API with hazard classifications (Class I/II/III), status, recalling firms, distribution patterns, reasons for recall, ISO dates & IRES links |
| 88 | [`nws-active-weather-alerts`](https://apify.com/murmuring_booth/nws-active-weather-alerts) | `$0.0020` | `fetch_nws_weather_alerts` | Official US National Weather Service (NOAA/NWS) active alerts GeoJSON API for real-time watches, warnings & advisories with severity, certainty, UGC geocodes & affected zones |
| 89 | [`coinbase-spot-market`](https://apify.com/murmuring_booth/coinbase-spot-market) | `$0.0020` | `fetch_coinbase_spot_markets` | Official Coinbase Exchange REST API live spot market pairs, 24h OHLC prices, percentage changes, 24h/30d spot & RFQ volumes and USD-normalized liquidity |
| 90 | [`aviationweather-metar-ops`](https://apify.com/murmuring_booth/aviationweather-metar-ops) | `$0.0020` | `fetch_aviation_metar_weather` | Official US NOAA/NWS Aviation Weather Center API live airport METAR reports, VFR/MVFR/IFR/LIFR flight categories, wind, visibility, pressure, cloud cover & raw METAR strings |
| 91 | [`sec-form-144-insider-sales`](https://apify.com/murmuring_booth/sec-form-144-insider-sales) | `$0.0035` | `scrape_sec_form_144_sales` | Live US SEC EDGAR Form 144 & 144/A planned insider stock sales via EFTS search and primary_doc.xml parsing with seller, broker, shares, market value USD & % outstanding |
| 92 | [`frankfurter-ecb-fx-rates`](https://apify.com/murmuring_booth/frankfurter-ecb-fx-rates) | `$0.0020` | `fetch_frankfurter_ecb_fx` | Official European Central Bank (ECB) foreign exchange reference rates via Frankfurter v1 REST API with daily time series, period % change, high/low bounds & range volatility analytics |
| 93 | [`apple-podcasts-top-charts`](https://apify.com/murmuring_booth/apple-podcasts-top-charts) | `$0.0020` | `fetch_apple_podcasts_charts` | Live Apple Podcasts Top Charts by country and genre, batch-enriched via official iTunes Lookup API with direct RSS feed URLs, episode counts, latest episode dates, advisory ratings & artwork |
| 94 | [`sec-reg-a-offerings`](https://apify.com/murmuring_booth/sec-reg-a-offerings) | `$0.0035` | `scrape_sec_reg_a_offerings` | Live US SEC EDGAR Regulation A+ (Form 1-A & 1-A/A) mini-IPO offerings via EFTS search and primary XML parsing: Tier 1/2 offerings, aggregate raise, assets, cash, revenue, net income & jurisdictions |
| 95 | [`nyfed-reference-rates`](https://apify.com/murmuring_booth/nyfed-reference-rates) | `$0.0020` | `fetch_nyfed_reference_rates` | Official Federal Reserve Bank of New York Markets Reference Rates API for SOFR, EFFR, OBFR, TGCR, BGCR & SOFRAI with percentiles, repo volumes ($B), Fed Funds target ranges & compound averages |
| 96 | [`kraken-futures-funding`](https://apify.com/murmuring_booth/kraken-futures-funding) | `$0.0020` | `fetch_kraken_futures_funding` | Official Kraken Futures Public Market Data REST API perpetual & dated contracts with funding rates, funding predictions, mark-index basis (bps), open interest, 24h quote volume & VWAP |
| 97 | [`sec-nport-fund-holdings`](https://apify.com/murmuring_booth/sec-nport-fund-holdings) | `$0.0035` | `scrape_sec_nport_holdings` | Live US SEC EDGAR Form NPORT-P & NPORT-P/A monthly mutual fund and ETF portfolio filings via EFTS search and primary_doc.xml parsing with fund CIK, LEI, net assets, issuer, CUSIP, ISIN, asset category & USD holding values |
| 98 | [`deribit-crypto-options-iv`](https://apify.com/murmuring_booth/deribit-crypto-options-iv) | `$0.0020` | `fetch_deribit_options_iv` | Official Deribit Public Market Data REST API live BTC, ETH & SOL crypto option chains with mark implied volatility (IV %), bid/ask/mark pricing, open interest (contracts & USD) & 24h volume |
| 99 | [`packagist-php-packages`](https://apify.com/murmuring_booth/packagist-php-packages) | `$0.0020` | `search_packagist_packages` | Official Packagist PHP Composer REST API packages with total/monthly/daily downloads, GitHub stars & forks, verified maintainer handles, package types & abandonment flags |
| 100 | [`openfda-ndc-directory`](https://apify.com/murmuring_booth/openfda-ndc-directory) | `$0.0020` | `search_openfda_ndc_directory` | Official US FDA openFDA Drug NDC Directory API with product NDC codes, brand/generic names, labelers, NDA/OTC marketing categories, active ingredients, pharm classes, routes & dosage forms |
| 101 | [`openfda-animal-vet-events`](https://apify.com/murmuring_booth/openfda-animal-vet-events) | `$0.0020` | `search_openfda_animal_vet_events` | Official US FDA openFDA Animal & Veterinary Adverse Events API by species, drug brand/active ingredient, VedDRA reactions, outcomes, seriousness flags & receive dates |
| 102 | [`homebrew-cli-analytics`](https://apify.com/murmuring_booth/homebrew-cli-analytics) | `$0.0020` | `fetch_homebrew_cli_analytics` | Official Homebrew Formulae Analytics & Metadata JSON API across explicit CLI tool installs, total formula installs & macOS casks over 30d/90d/365d windows with install shares, licenses, versions & dependencies |
| 103 | [`sec-n-cen-fund-census`](https://apify.com/murmuring_booth/sec-n-cen-fund-census) | `$0.0035` | `scrape_sec_ncen_fund_census` | Live US SEC EDGAR Form N-CEN & N-CEN/A annual registered investment company census filings via EFTS search and primary_doc.xml parsing with series IDs, LEIs, CCOs, advisers, custodians, auditors, underwriters, transfer agents & pricing services |
| 104 | [`treasury-debt-auctions`](https://apify.com/murmuring_booth/treasury-debt-auctions) | `$0.0020` | `fetch_treasury_debt_auctions` | Official US Treasury Fiscal Data Auctions API for Bills, Notes, Bonds, TIPS, FRNs & CMBs with CUSIPs, high/median yields, coupon rates, bid-to-cover demand ratios & primary/indirect/direct bidder allocations |
| 105 | [`epa-tri-facilities`](https://apify.com/murmuring_booth/epa-tri-facilities) | `$0.0020` | `search_epa_tri_facilities` | Official US EPA Envirofacts Toxics Release Inventory (TRI) REST API facility records with parent company hierarchies, DUNS numbers, public & technical contacts, coordinates, closure flags & EPA ECHO report URLs |
| 106 | [`fdic-bank-failures`](https://apify.com/murmuring_booth/fdic-bank-failures) | `$0.0020` | `search_fdic_bank_failures` | Official US FDIC BankFind Suite Failures API historical & recent US bank failure records with acquiring institutions, resolution types, deposits, total assets & FDIC estimated resolution costs |
| 107 | [`sec-nt-late-filings`](https://apify.com/murmuring_booth/sec-nt-late-filings) | `$0.0030` | `scrape_sec_nt_late_filings` | Live US SEC EDGAR Form NT 10-K & NT 10-Q (Rule 12b-25) late filing notifications via EFTS search and Archives HTML parsing with registrant CIK, ticker, SIC, locations, filing dates & Part III narrative delay explanations |
| 108 | [`hex-elixir-packages`](https://apify.com/murmuring_booth/hex-elixir-packages) | `$0.0020` | `search_hex_elixir_packages` | Official Hex.pm Registry REST API Elixir & Erlang packages with semantic versions, total/recent/weekly/daily download metrics, licenses, GitHub/HexDocs links & retirement flags |
| 109 | [`polymarket-prediction-markets`](https://apify.com/murmuring_booth/polymarket-prediction-markets) | `$0.0020` | `fetch_polymarket_prediction_markets` | Official Polymarket Gamma Markets API live prediction markets with implied Yes/No probabilities, orderbook bid/ask spreads, 24h & total USD volumes, liquidity, end dates & event URLs |
| 110 | [`kalshi-prediction-markets`](https://apify.com/murmuring_booth/kalshi-prediction-markets) | `$0.0020` | `fetch_kalshi_prediction_markets` | Official Kalshi Trade API v2 CFTC-regulated prediction market event contracts with Yes/No bid/ask prices, implied mid probabilities, contract volumes, open interest & close times |
| 111 | [`sec-25-nse-delistings`](https://apify.com/murmuring_booth/sec-25-nse-delistings) | `$0.0030` | `scrape_sec_25_nse_delistings` | Live US SEC EDGAR Form 25 & 25-NSE exchange and issuer stock delisting notifications via EFTS search and XML parsing with exchange CIK, issuer CIK, security class, CFR rule provisions & signatures |
| 112 | [`openfda-drug-enforcement`](https://apify.com/murmuring_booth/openfda-drug-enforcement) | `$0.0020` | `search_openfda_drug_enforcement` | Official US FDA openFDA Drug Enforcement Recall API with hazard classifications (Class I/II/III), status, recalling firms, brand/generic names, NDCs, distribution patterns, reasons for recall & ISO dates |
| 113 | [`treasury-tga-liquidity`](https://apify.com/murmuring_booth/treasury-tga-liquidity) | `$0.0020` | `fetch_treasury_tga_liquidity` | Official US Treasury Fiscal Data Daily Treasury Statement (DTS) Operating Cash Balance API for daily Treasury General Account (TGA) opening/closing balances, deposits & withdrawals in millions USD |
| 114 | [`sec-s3-shelf-registrations`](https://apify.com/murmuring_booth/sec-s3-shelf-registrations) | `$0.0030` | `scrape_sec_s3_shelf_registrations` | Live US SEC EDGAR Form S-3, S-3ASR (WKSI), S-3/A & S-3D shelf registration filings via EFTS search and Archives HTML parsing with tickers, SIC codes, cover offering amounts & ATM dilution detection |
| 115 | [`openfda-device-recalls`](https://apify.com/murmuring_booth/openfda-device-recalls) | `$0.0020` | `search_openfda_device_recalls` | Official US FDA openFDA Medical Device Recall REST API with recall status, recalling firms, device names, product codes, medical specialties, device classes, K/PMA numbers, root causes & action notices |
| 116 | [`openfda-food-adverse-events`](https://apify.com/murmuring_booth/openfda-food-adverse-events) | `$0.0020` | `search_openfda_food_adverse_events` | Official US FDA CAERS Food, Dietary Supplement & Cosmetic Adverse Events API with suspect brands, FDA industry categories, clinical reactions, outcomes, consumer demographics & ISO dates |
| 117 | [`sec-form-15-deregistrations`](https://apify.com/murmuring_booth/sec-form-15-deregistrations) | `$0.0030` | `scrape_sec_form_15_deregistrations` | Live US SEC EDGAR Form 15 (15-12G, 15-12B, 15-15D & /A) deregistration and reporting-suspension filings via EFTS search and Archives HTML parsing with CIK, ticker, SIC, Rule 12g-4/15d-6 flags & summary excerpts |
| 118 | [`nhtsa-safety-complaints`](https://apify.com/murmuring_booth/nhtsa-safety-complaints) | `$0.0020` | `search_nhtsa_safety_complaints` | Official US DOT NHTSA Complaints By Vehicle REST API for automotive defect reports with ODI numbers, crash/fire flags, injury & death counts, affected components, VIN prefixes & incident narratives |
| 119 | [`uniprot-biotech-proteins`](https://apify.com/murmuring_booth/uniprot-biotech-proteins) | `$0.0020` | `search_uniprot_biotech_proteins` | Official EMBL-EBI / SIB UniProtKB REST Search API for reviewed Swiss-Prot & TrEMBL proteins with gene names, functional summaries, disease associations, DrugBank, ChEMBL & PDB target cross-references |
| 120 | [`sec-rw-withdrawn-offerings`](https://apify.com/murmuring_booth/sec-rw-withdrawn-offerings) | `$0.0030` | `scrape_sec_rw_withdrawn_offerings` | Live US SEC EDGAR Form RW, RW WD, AW & AW WD withdrawn offering filings via EFTS search and Archives parsing with CIK, ticker, SIC, Rule 477 flags & withdrawal letter summary excerpts |
| 121 | [`sec-tender-offers-mna`](https://apify.com/murmuring_booth/sec-tender-offers-mna) | `$0.0035` | `scrape_sec_tender_offers_mna` | Live US SEC EDGAR Schedule TO-T third-party M&A tender offers, Schedule TO-I issuer buybacks & Schedule 13E-3 going-private filings via EFTS search and Archives HTML parsing with tickers, SIC codes, offer prices & cover summary excerpts |
| 122 | [`openfda-drug-labels`](https://apify.com/murmuring_booth/openfda-drug-labels) | `$0.0020` | `search_openfda_drug_labels` | Official US FDA openFDA Drug Labeling (SPL) REST API with brand/generic names, manufacturers, administration routes, RxCUI codes, Black Box Warnings, indications, warnings & dosage excerpts |
| 123 | [`treasury-rates-of-exchange`](https://apify.com/murmuring_booth/treasury-rates-of-exchange) | `$0.0020` | `fetch_treasury_rates_of_exchange` | Official US Treasury Fiscal Data Reporting Rates of Exchange v1 REST API with country/currency FX conversion rates, effective dates, fiscal quarters & calendar years |
| 124 | [`noaa-coops-marine-tides`](https://apify.com/murmuring_booth/noaa-coops-marine-tides) | `$0.0020` | `fetch_noaa_coops_marine_tides` | Official US NOAA CO-OPS coastal and Great Lakes tide stations and real-time MLLW water level observations with coordinates, tide types, sigma values, quality flags & UTC timestamps |
| 125 | [`sec-ncsr-fund-reports`](https://apify.com/murmuring_booth/sec-ncsr-fund-reports) | `$0.0030` | `scrape_sec_ncsr_fund_reports` | Live US SEC EDGAR Form N-CSR (annual) & N-CSRS (semi-annual) certified mutual fund and ETF shareholder reports via EFTS search and Archives HTML parsing with CIKs, file numbers, period endings & cover excerpts |
| 126 | [`openlibrary-books-catalog`](https://apify.com/murmuring_booth/openlibrary-books-catalog) | `$0.0020` | `search_openlibrary_books_catalog` | Official Internet Archive Open Library Search API for book works, authors, first publish years, edition counts, ISO 639-2 languages, ebook access flags, cover URLs & fulltext availability |
| 127 | [`sec-f1-foreign-ipo`](https://apify.com/murmuring_booth/sec-f1-foreign-ipo) | `$0.0030` | `scrape_sec_f1_foreign_ipo` | Live US SEC EDGAR Form F-1 & F-1/A foreign private issuer IPOs, Form F-3/F-3A shelves & F-10 MJDS filings via EFTS search and Archives HTML parsing with CIK, ticker, country/state codes, offering amounts & ADR/ADS detection |
| 128 | [`sec-424b5-equity-offerings`](https://apify.com/murmuring_booth/sec-424b5-equity-offerings) | `$0.0030` | `scrape_sec_424b5_equity_offerings` | Live US SEC EDGAR Form 424B5, 424B3 & 424B4 prospectus supplements and equity offerings via EFTS search and Archives HTML parsing with CIK, multi-tickers, SIC codes, offer prices, warrant/ATM flags & cover excerpts |
| 129 | [`datacite-research-dois`](https://apify.com/murmuring_booth/datacite-research-dois) | `$0.0020` | `search_datacite_research_dois` | Official DataCite REST API v2 for research datasets, software, preprints & publications with creators, funding agencies, ROR/funder IDs, grant award numbers, citations, downloads & views |
| 130 | [`mempool-bitcoin-network`](https://apify.com/murmuring_booth/mempool-bitcoin-network) | `$0.0020` | `fetch_mempool_bitcoin_network` | Official Mempool.space public REST API for ranked Lightning Network nodes (channels, BTC capacity, country), mining pool hashrate shares & recent Bitcoin blocks with transaction counts, total fees & median fee rates |
| 131 | [`sec-424b2-structured-notes`](https://apify.com/murmuring_booth/sec-424b2-structured-notes) | `$0.0030` | `scrape_sec_424b2_structured_notes` | Live US SEC EDGAR Form 424B2 structured notes and bank pricing supplements from major issuers via EFTS search and Archives HTML parsing with multi-tickers, CUSIP detection, autocallable flags & cover excerpts |
| 132 | [`ietf-rfc-standards`](https://apify.com/murmuring_booth/ietf-rfc-standards) | `$0.0020` | `search_ietf_rfc_standards` | Official IETF Datatracker REST API v1 for published RFC standards metadata, abstracts, standard levels (STD, PS, BCP, INF, EXP), publication streams, page counts & RFC Editor / Datatracker URLs |
| 133 | [`sec-s4-merger-registrations`](https://apify.com/murmuring_booth/sec-s4-merger-registrations) | `$0.0030` | `scrape_sec_s4_merger_registrations` | Live US SEC EDGAR Form S-4, S-4/A, F-4 & F-4/A M&A merger, amalgamation, business combination & exchange offer registration statements via EFTS search and Archives HTML parsing with CIK, multi-tickers, SIC codes, deal flags & cover excerpts |
| 134 | [`defillama-stablecoins-liquidity`](https://apify.com/murmuring_booth/defillama-stablecoins-liquidity) | `$0.0020` | `fetch_defillama_stablecoins_liquidity` | Official DefiLlama Stablecoins API for 470+ global stablecoins with USD prices, peg deviation in bps, circulating supply, 7d/30d supply changes, backing mechanisms & multi-chain distributions |
| 135 | [`treasury-avg-interest-rates`](https://apify.com/murmuring_booth/treasury-avg-interest-rates) | `$0.0020` | `fetch_treasury_avg_interest_rates` | Official US Treasury Fiscal Data REST API v2 for monthly average interest rates on Marketable and Non-marketable Treasury securities (Bills, Notes, Bonds, TIPS, FRNs & SLGS) with fiscal periods |
| 136 | [`sec-10-12b-corporate-spinoffs`](https://apify.com/murmuring_booth/sec-10-12b-corporate-spinoffs) | `$0.0030` | `scrape_sec_10_12b_corporate_spinoffs` | Live US SEC EDGAR Form 10-12B, 10-12B/A, 10-12G & 10-12G/A corporate spin-off and Exchange Act registration filings via EFTS search and Archives HTML parsing with CIK, tickers, SIC codes, spin-off flags & cover excerpts |
| 137 | [`openfda-drug-shortages`](https://apify.com/murmuring_booth/openfda-drug-shortages) | `$0.0020` | `search_openfda_drug_shortages` | Official US FDA openFDA Drug Shortages REST API with shortage status, update classifications, NDC codes, generic/brand names, manufacturers, therapeutic categories, presentations & posting dates |
| 138 | [`github-security-advisories`](https://apify.com/murmuring_booth/github-security-advisories) | `$0.0020` | `search_github_security_advisories` | Official GitHub Global Security Advisories REST API across reviewed, unreviewed & malware feeds with GHSA/CVE IDs, CVSS scores & vectors, EPSS exploitation probabilities, CWEs & affected package ecosystems |
| 139 | [`sec-n-px-proxy-votes`](https://apify.com/murmuring_booth/sec-n-px-proxy-votes) | `$0.0030` | `scrape_sec_npx_proxy_votes` | Live US SEC EDGAR Form N-PX & N-PX/A institutional investment manager and fund proxy voting filings via EFTS search and Archives XML/HTML parsing with CIKs, report types, vote counts & cover excerpts |
| 140 | [`openfda-cosmetic-events`](https://apify.com/murmuring_booth/openfda-cosmetic-events) | `$0.0020` | `search_openfda_cosmetic_events` | Official US FDA openFDA Cosmetic Adverse Events (MoCRA & CFSAN) REST API with clinical outcomes, MedDRA reactions, suspect & concomitant product roles, demographics & ISO dates |
| 141 | [`worldbank-macro-indicators`](https://apify.com/murmuring_booth/worldbank-macro-indicators) | `$0.0020` | `fetch_worldbank_macro_indicators` | Official World Bank World Development Indicators (WDI) REST API v2 macroeconomic & sovereign time-series across GDP, growth, CPI inflation, unemployment, FDI, renewable energy & government debt |
| 142 | [`sec-n-mfp-money-market`](https://apify.com/murmuring_booth/sec-n-mfp-money-market) | `$0.0035` | `scrape_sec_nmfp_money_market` | Live US SEC EDGAR Form N-MFP3 & N-MFP2 monthly money market fund filings via EFTS search and Archives XML parsing with series names, categories, net assets USD, WAM/WAL days & liquidity ratios |
| 143 | [`defillama-protocol-incidents`](https://apify.com/murmuring_booth/defillama-protocol-incidents) | `$0.0020` | `fetch_defillama_protocol_incidents` | Official DefiLlama Hacks Registry REST API for DeFi protocol security incidents, bridge exploits & rugpulls with USD loss, returned funds, net loss, chains, smart contract languages & post-mortems |
| 144 | [`openfda-tobacco-problems`](https://apify.com/murmuring_booth/openfda-tobacco-problems) | `$0.0020` | `search_openfda_tobacco_problems` | Official US FDA openFDA Tobacco Product Problem Reports REST API for CTP e-cigarette/vaping & tobacco defects, reported health problems, product issues & non-user exposure flags |
| 145 | [`treasury-daily-yield-curve`](https://apify.com/murmuring_booth/treasury-daily-yield-curve) | `$0.0020` | `fetch_treasury_daily_yield_curve` | Official US Department of the Treasury Daily Par Yield Curve rates (1 Mo through 30 Yr) with automatic multi-year walking, date filtering, sorting & 10Y-2Y / 10Y-3M spread calculation |
| 146 | [`defillama-dex-volumes`](https://apify.com/murmuring_booth/defillama-dex-volumes) | `$0.0020` | `fetch_defillama_dex_volumes` | Official DefiLlama DEXs Overview REST API across 1,700+ decentralized exchanges, aggregators & trading venues with 24h/7d/30d/all-time USD volumes, % changes & multi-chain breakdowns |
| 147 | [`sec-abs-ee-securitizations`](https://apify.com/murmuring_booth/sec-abs-ee-securitizations) | `$0.0030` | `scrape_sec_absee_securitizations` | Live US SEC EDGAR Form ABS-EE & ABS-EE/A asset-backed securitization filings via EFTS search and Archives parsing with trust names, co-filing entities, reporting periods, asset-class detection & cover excerpts |
| 148 | [`sec-n-2-closed-end-funds`](https://apify.com/murmuring_booth/sec-n-2-closed-end-funds) | `$0.0030` | `scrape_sec_n2_closed_end_funds` | Live US SEC EDGAR Form N-2, N-2/A, N-2ASR & N-2 POSASR closed-end fund, interval fund and BDC registration filings via EFTS search and Archives HTML parsing with tickers, interval/BDC flags & cover excerpts |
| 149 | [`noaa-space-weather-alerts`](https://apify.com/murmuring_booth/noaa-space-weather-alerts) | `$0.0020` | `fetch_noaa_space_weather_alerts` | Official US NOAA Space Weather Prediction Center (SWPC) alerts, warnings, watches & summaries with alert kinds, G/S/R severity scales, UTC timestamps, impact summaries & message excerpts |
| 150 | [`cran-r-packages-analytics`](https://apify.com/murmuring_booth/cran-r-packages-analytics) | `$0.0020` | `search_cran_r_packages_analytics` | Official R-Hub cranlogs & crandb REST APIs for CRAN R package download rankings, maintainer names & emails, Author ORCID IDs, licenses, publication dates & homepage links |
| 151 | [`fed-h15-interest-rates`](https://apify.com/murmuring_booth/fed-h15-interest-rates) | `$0.0020` | `fetch_fed_h15_interest_rates` | Official Federal Reserve Board H.15 Data Download Program (DDP) daily US Treasury Constant Maturity yield curve rates (1Mo to 30Yr), 10Y-2Y curve spreads in bps, holiday filtering & ISO dates |
| 152 | [`sec-f6-adr-depositary-receipts`](https://apify.com/murmuring_booth/sec-f6-adr-depositary-receipts) | `$0.0030` | `scrape_sec_f6_adr_depositary_receipts` | Live US SEC EDGAR Form F-6, F-6/A, F-6EF & F-6 POS American Depositary Receipt (ADR) filings via EFTS search and Archives HTML parsing with issuer CIKs, depositary banks, co-filing entities, SICs & cover excerpts |
| 153 | [`reactome-biotech-diseases`](https://apify.com/murmuring_booth/reactome-biotech-diseases) | `$0.0020` | `search_reactome_biotech_diseases` | Official EMBL-EBI / OICR Reactome ContentService REST API for curated DOID/SYMP disease ontology definitions, synonyms & top-level human/species signaling pathways with PathwayBrowser URLs |
| 154 | [`defillama-fees-revenue`](https://apify.com/murmuring_booth/defillama-fees-revenue) | `$0.0020` | `fetch_defillama_fees_revenue` | Official DefiLlama Fees & Revenue REST API across 3,400+ DeFi protocols and blockchains with 24h/7d/30d/all-time USD protocol fees & revenue, 1d/7d % changes & multi-chain breakdowns |
| 155 | [`sec-497k-fund-prospectuses`](https://apify.com/murmuring_booth/sec-497k-fund-prospectuses) | `$0.0030` | `scrape_sec_497k_fund_prospectuses` | Live US SEC EDGAR Form 497K mutual fund and ETF summary prospectuses via EFTS search and Archives HTML parsing with CIKs, trust names, tickers, file numbers, expense ratio hints & cover excerpts |
| 156 | [`noaa-ndbc-marine-buoys`](https://apify.com/murmuring_booth/noaa-ndbc-marine-buoys) | `$0.0020` | `fetch_noaa_ndbc_marine_buoys` | Official NOAA National Data Buoy Center (NDBC) live global marine buoy observations with wave heights, dominant wave periods, wind speeds/gusts, barometric pressure, air/water temperatures & coordinates |
| 157 | [`usgs-water-streamflow`](https://apify.com/murmuring_booth/usgs-water-streamflow) | `$0.0020` | `fetch_usgs_water_streamflow` | Official US Geological Survey (USGS) Water Services Instantaneous Values API for live US river streamflow (discharge ft3/s) & gage height (ft) telemetry, coordinates, timestamps & quality flags |
| 158 | [`treasury-mts-outlays`](https://apify.com/murmuring_booth/treasury-mts-outlays) | `$0.0020` | `fetch_treasury_mts_outlays` | Official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 5) REST API v1 for monthly US federal government outlays, applicable receipts & net outlays by agency and budget classification |
| 159 | [`defillama-options-volumes`](https://apify.com/murmuring_booth/defillama-options-volumes) | `$0.0020` | `fetch_defillama_options_volumes` | Official DefiLlama Options Overview REST API for live 24h, 7d, 30d & all-time on-chain options trading volumes, % changes & multi-chain coverage across decentralized options protocols |
| 160 | [`treasury-buybacks-operations`](https://apify.com/murmuring_booth/treasury-buybacks-operations) | `$0.0020` | `fetch_treasury_buybacks_operations` | Official US Treasury Fiscal Data API v1 for US Treasury buyback operations across Liquidity Support & Cash Management programs (Nominal Coupons & TIPS) with maturity buckets & bid-to-accept ratios |
| 161 | [`sec-n8f-fund-liquidations`](https://apify.com/murmuring_booth/sec-n8f-fund-liquidations) | `$0.0030` | `scrape_sec_n8f_fund_liquidations` | Live US SEC EDGAR Form N-8F, N-8F/A, N-8F NTC & N-8F ORDR fund liquidation, merger & deregistration filings via EFTS search and Archives HTML parsing with CIKs, file numbers, closure reasons & excerpts |
| 162 | [`sec-40f-canadian-filings`](https://apify.com/murmuring_booth/sec-40f-canadian-filings) | `$0.0030` | `scrape_sec_40f_canadian_filings` | Live US SEC EDGAR Form 40-F & 40-F/A Canadian MJDS annual reports and registrations via EFTS search and Archives HTML parsing with CIKs, tickers, SIC codes, exchange hints & cover excerpts |
| 163 | [`sec-8a12b-exchange-listings`](https://apify.com/murmuring_booth/sec-8a12b-exchange-listings) | `$0.0030` | `scrape_sec_8a12b_exchange_listings` | Live US SEC EDGAR Form 8-A12B & 8-A12B/A national securities exchange listing registrations for IPOs, ETFs, debt & dual-listings via EFTS search and Archives HTML parsing with CIKs, tickers, SICs, target exchanges & cover excerpts |
| 164 | [`sec-n14-fund-mergers`](https://apify.com/murmuring_booth/sec-n14-fund-mergers) | `$0.0030` | `scrape_sec_n14_fund_mergers` | Live US SEC EDGAR Form N-14 & N-14/A mutual fund & ETF merger, reorganization and conversion filings via EFTS search and Archives HTML parsing with CIKs, fund trust names, tickers, locations & cover excerpts |
| 165 | [`treasury-historical-debt`](https://apify.com/murmuring_booth/treasury-historical-debt) | `$0.0020` | `fetch_treasury_historical_debt` | Official US Treasury Fiscal Data REST API v2 for 238+ years of annual US national debt (1790-present) with USD & trillions scaling, chronological YoY dollar change, growth percentage, fiscal year filtering & sorting |
| 166 | [`sec-s8-employee-equity-plans`](https://apify.com/murmuring_booth/sec-s8-employee-equity-plans) | `$0.0030` | `scrape_sec_s8_employee_equity_plans` | Live US SEC EDGAR Form S-8 & S-8 POS employee equity incentive, stock option, RSU and ESPP registration filings via EFTS search and Archives HTML parsing with CIKs, multi-tickers, SICs, plan flags & cover excerpts |
| 167 | [`aviationweather-sigmet-hazards`](https://apify.com/murmuring_booth/aviationweather-sigmet-hazards) | `$0.0020` | `fetch_aviationweather_sigmet_hazards` | Official US NOAA/FAA Aviation Weather Center API for live international SIGMETs and domestic US SIGMET/AIRMET flight hazards (volcanic ash, thunderstorms, turbulence, icing) with altitudes, polygon centroids & raw WMO bulletins |
| 168 | [`sec-11k-benefit-plan-reports`](https://apify.com/murmuring_booth/sec-11k-benefit-plan-reports) | `$0.0030` | `scrape_sec_11k_benefit_plan_reports` | Live US SEC EDGAR Form 11-K & 11-K/A annual employee benefit, 401(k), savings and ESOP plan filings via EFTS search and Archives HTML parsing with CIKs, tickers, SICs, report periods, 401(k) flags & cover excerpts |
| 169 | [`openfda-device-classification`](https://apify.com/murmuring_booth/openfda-device-classification) | `$0.0020` | `search_openfda_device_classification` | Official US FDA openFDA Device Classification REST API for medical device product codes, classes (I/II/III), implant/life-support flags, GMP exemptions, specialty panels, 21 CFR regulations, definitions & linked 510(k) numbers |
| 170 | [`sec-pre14a-proxy-contests`](https://apify.com/murmuring_booth/sec-pre14a-proxy-contests) | `$0.0030` | `scrape_sec_pre14a_proxy_contests` | Live US SEC EDGAR Form PRE 14A, PREC14A, PREN14A & PREM14A preliminary proxy statements, activist proxy contests, and M&A merger proxies via EFTS search and Archives HTML parsing with tickers, co-filing entities, cover summaries & contested/merger flags |
| 171 | [`sec-form3-initial-insiders`](https://apify.com/murmuring_booth/sec-form3-initial-insiders) | `$0.0035` | `scrape_sec_form3_initial_insiders` | Live US SEC EDGAR Form 3 & 3/A initial beneficial ownership filings for new corporate officers, directors & 10% owners via EFTS search and Ownership XML parsing with holdings, share counts & security titles |
| 172 | [`treasury-mspd-debt-summary`](https://apify.com/murmuring_booth/treasury-mspd-debt-summary) | `$0.0020` | `fetch_treasury_mspd_debt_summary` | Official US Treasury Fiscal Data REST API v1 for Monthly Statement of the Public Debt (MSPD Table 1) summary records across Marketable & Nonmarketable securities, debt held by the public, intragovernmental holdings & total debt outstanding |
| 173 | [`sec-sc14d9-takeover-defense`](https://apify.com/murmuring_booth/sec-sc14d9-takeover-defense) | `$0.0030` | `scrape_sec_sc14d9_takeover_defense` | Live US SEC EDGAR Schedule 14D-9 & 14D-9/A takeover defense and board recommendation filings via EFTS search and Archives HTML cover parsing with target tickers, co-filers & conservative board stance classification |
| 174 | [`treasury-debt-to-penny`](https://apify.com/murmuring_booth/treasury-debt-to-penny) | `$0.0020` | `fetch_treasury_debt_to_penny` | Official US Treasury Fiscal Data REST API v2 for daily US national debt outstanding to the penny with debt held by the public, intragovernmental holdings, trillions normalization, public share % & fiscal period tags |
| 175 | [`defillama-chains-tvl`](https://apify.com/murmuring_booth/defillama-chains-tvl) | `$0.0020` | `fetch_defillama_chains_tvl` | Official DefiLlama Chains v2 REST API for live Total Value Locked (TVL), global TVL rankings, EVM chain IDs, native gas tokens & CoinGecko/CoinMarketCap IDs across 400+ L1 and L2 blockchains |
| 176 | [`openfda-device-pma`](https://apify.com/murmuring_booth/openfda-device-pma) | `$0.0020` | `search_openfda_device_pma` | Official US FDA openFDA Device Premarket Approval (PMA) REST API for Class III medical device approvals, supplements, decision codes, expedited review flags & advisory committees |
| 177 | [`sec-sd-conflict-minerals`](https://apify.com/murmuring_booth/sec-sd-conflict-minerals) | `$0.0030` | `scrape_sec_sd_conflict_minerals` | Live US SEC EDGAR Form SD & SD/A conflict minerals (Rule 13p-1) and specialized disclosure filings via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, SICs & cover excerpts |
| 178 | [`sec-10ka-restatements`](https://apify.com/murmuring_booth/sec-10ka-restatements) | `$0.0030` | `scrape_sec_10ka_restatements` | Live US SEC EDGAR Form 10-K/A annual report amendments and financial restatements via EFTS search and Archives HTML parsing with CIK, tickers, period of report, explanatory notes & restatement/material weakness flags |
| 179 | [`openfda-device-udi`](https://apify.com/murmuring_booth/openfda-device-udi) | `$0.0020` | `search_openfda_device_udi` | Official US FDA openFDA Device UDI (GUDID) REST API across 5M+ medical devices with brand/manufacturer, model/catalog numbers, MRI safety, commercial distribution status, Rx/OTC flags, product codes & GMDN terms |
| 180 | [`treasury-interest-expense`](https://apify.com/murmuring_booth/treasury-interest-expense) | `$0.0020` | `fetch_treasury_interest_expense` | Official US Treasury Fiscal Data REST API v2 for monthly and fiscal year-to-date (FYTD) interest expense on public debt (Notes, Bonds, Bills, TIPS, FRNs, Savings Bonds, SLGS & Govt Account Series) with USD billions normalization |
| 181 | [`sec-424b3-merger-prospectuses`](https://apify.com/murmuring_booth/sec-424b3-merger-prospectuses) | `$0.0030` | `scrape_sec_424b3_merger_prospectuses` | Live US SEC EDGAR Form 424B3 merger proxy prospectuses, selling-stockholder resale registrations, and note pricing supplements via EFTS search and Archives HTML parsing with CIK, multi-ticker symbols, co-filing entities, cover summaries & category classification |
| 182 | [`sec-6k-foreign-current-reports`](https://apify.com/murmuring_booth/sec-6k-foreign-current-reports) | `$0.0030` | `scrape_sec_6k_foreign_current_reports` | Live US SEC EDGAR Form 6-K and 6-K/A foreign private issuer current reports via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, period of report, cover-page excerpts & financial results flags |
| 183 | [`sec-20f-foreign-annual-reports`](https://apify.com/murmuring_booth/sec-20f-foreign-annual-reports) | `$0.0030` | `scrape_sec_20f_foreign_annual_reports` | Live US SEC EDGAR Form 20-F and 20-F/A foreign private issuer annual reports via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, SIC, locations, period of report, file numbers, accounting standard (IFRS / US GAAP) & cover excerpts |
| 184 | [`sec-posam-effective-amendments`](https://apify.com/murmuring_booth/sec-posam-effective-amendments) | `$0.0030` | `scrape_sec_posam_effective_amendments` | Live US SEC EDGAR Form POS AM post-effective registration amendments via EFTS search and Archives HTML parsing with CIK, tickers, co-filers, file numbers, underlying S-1/S-3/F-1/S-4 form hints & cover-page summary excerpts |
| 185 | [`sec-424b4-final-prospectuses`](https://apify.com/murmuring_booth/sec-424b4-final-prospectuses) | `$0.0030` | `scrape_sec_424b4_final_prospectuses` | Live US SEC EDGAR Form 424B4 final IPO and priced offering prospectuses via EFTS search and Archives HTML parsing with CIK, multi-ticker symbols, co-filing entities, cover-page excerpts & IPO prospectus classification |
| 186 | [`sec-fwp-deal-prospectuses`](https://apify.com/murmuring_booth/sec-fwp-deal-prospectuses) | `$0.0030` | `scrape_sec_fwp_deal_prospectuses` | Live US SEC EDGAR Form FWP free writing prospectuses, bond pricing term sheets, bank structured note marketing filings, and equity deal summaries via EFTS search and Archives HTML parsing with CIK, tickers, co-filing entities, dealCategory & cover excerpts |
| 187 | [`defillama-stablecoin-chains`](https://apify.com/murmuring_booth/defillama-stablecoin-chains) | `$0.0020` | `fetch_defillama_stablecoin_chains` | Official DefiLlama Stablecoins REST API for live circulating stablecoin supply, multi-peg USD totals, global chain dominance percentages & 1..N rankings across 215+ blockchains |
| 188 | [`sec-defm14a-merger-proxies`](https://apify.com/murmuring_booth/sec-defm14a-merger-proxies) | `$0.0030` | `scrape_sec_defm14a_merger_proxies` | Live US SEC EDGAR Form DEFM14A definitive merger & acquisition proxy statements via EFTS search and Archives HTML parsing with stock tickers, co-filing entities, cover-page summary excerpts & merger consideration signals |
| 189 | [`sec-485bpos-etf-prospectuses`](https://apify.com/murmuring_booth/sec-485bpos-etf-prospectuses) | `$0.0030` | `scrape_sec_485bpos_etf_prospectuses` | Live US SEC EDGAR Form 485BPOS post-effective ETF and mutual fund prospectus filings via EFTS search and Archives HTML parsing with CIK, fund trust names, tickers, co-filing entities, file numbers, cover-page summaries & ETF detection |
| 190 | [`treasury-mts-receipts`](https://apify.com/murmuring_booth/treasury-mts-receipts) | `$0.0020` | `fetch_treasury_mts_receipts` | Official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 4) REST API v1 for monthly US federal government gross receipts, tax refunds, net receipts & FYTD YoY growth by tax and revenue classification |
| 191 | [`sec-s11-reit-registrations`](https://apify.com/murmuring_booth/sec-s11-reit-registrations) | `$0.0030` | `scrape_sec_s11_reit_registrations` | Live US SEC EDGAR Form S-11 and S-11/A REIT and real estate registration statements via EFTS search and Archives HTML parsing with CIK, tickers, co-filing entities, SIC, filing dates, REIT strategy hints & cover summaries |
| 192 | [`sec-def14c-info-statements`](https://apify.com/murmuring_booth/sec-def14c-info-statements) | `$0.0030` | `scrape_sec_def14c_info_statements` | Live US SEC EDGAR Form DEF 14C definitive information statements (written consent actions, reverse splits, M&A mergers, reorgs & fund sub-adviser changes) via EFTS search and Archives HTML parsing with tickers, co-filers, cover summaries & action category signals |
| 193 | [`sec-f10-canadian-registrations`](https://apify.com/murmuring_booth/sec-f10-canadian-registrations) | `$0.0030` | `scrape_sec_f10_canadian_registrations` | Live US SEC EDGAR Form F-10 and F-10/A Canadian MJDS cross-border shelf and securities registrations via EFTS search and Archives HTML cover pages with tickers, co-filers, shelf flags & cover excerpts |
| 194 | [`sec-24f2nt-fund-sales`](https://apify.com/murmuring_booth/sec-24f2nt-fund-sales) | `$0.0030` | `scrape_sec_24f2nt_fund_sales` | Live US SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund, ETF, and unit trust annual sales filings via EFTS search and Archives XML with aggregate sales, redemptions, net sales, SEC registration fees, series counts, share classes & fiscal year-ends |
| 195 | [`sec-x17a5-broker-dealers`](https://apify.com/murmuring_booth/sec-x17a5-broker-dealers) | `$0.0030` | `scrape_sec_x17a5_broker_dealers` | Live US SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer annual audit reports via EFTS search and Archives XML with material weakness flags, CPA firms, reporting periods, contacts & oath signers |
| 196 | [`sec-1k-rega-annuals`](https://apify.com/murmuring_booth/sec-1k-rega-annuals) | `$0.0030` | `scrape_sec_1k_rega_annuals` | Live US SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports via EFTS search and Archives XML/HTML with issuer name, CIK, jurisdiction, IRS EIN, fiscal year end, issued securities, city, state, phone, shell flag & summary excerpts |
| 197 | [`sec-10d-abs-distributions`](https://apify.com/murmuring_booth/sec-10d-abs-distributions) | `$0.0030` | `scrape_sec_10d_abs_distributions` | Live US SEC EDGAR Form 10-D and 10-D/A asset-backed securities (ABS) distribution reports via EFTS search and Archives HTML parsing with trust CIKs, co-filing entities, reporting periods, pool performance flags & cover-page summaries |
| 198 | [`treasury-tips-cpi`](https://apify.com/murmuring_booth/treasury-tips-cpi) | `$0.0020` | `fetch_treasury_tips_cpi` | Official US Treasury Fiscal Data TIPS CPI Summary REST API v1 for Treasury Inflation-Protected Securities (TIPS) CUSIPs, real coupon rates, Reference CPI on dated dates, auction/issue/maturity schedules & active status |
| 199 | [`openfda-substance-unii`](https://apify.com/murmuring_booth/openfda-substance-unii) | `$0.0020` | `search_openfda_substance_unii` | Official US FDA openFDA Other/Substance GSRS UNII REST API for substance records, preferred names, synonyms, CAS numbers, InChIKeys, molecular formulas, molecular weights, SMILES & moiety counts |
| 200 | [`sec-1u-rega-events`](https://apify.com/murmuring_booth/sec-1u-rega-events) | `$0.0030` | `scrape_sec_1u_rega_events` | Live US SEC EDGAR Form 1-U and 1-U/A Regulation A current reports via EFTS search and Archives HTML parsing with CIK, SIC, locations, file numbers, conservative eventTopic classification & cover-body summaries |
| 201 | [`treasury-schedules-fed-debt`](https://apify.com/murmuring_booth/treasury-schedules-fed-debt) | `$0.0020` | `fetch_treasury_schedules_fed_debt` | Official US Treasury Fiscal Data Schedules of Federal Debt REST API v1 for Debt Held by the Public and Intragovernmental Debt Holdings accounting records including principal, accrued interest payable & net unamortized balances |
| 202 | [`defillama-stablecoin-prices`](https://apify.com/murmuring_booth/defillama-stablecoin-prices) | `$0.0020` | `fetch_defillama_stablecoin_prices` | Official DefiLlama Stablecoin Prices REST API for live and historical USD peg prices, basis-point deviation from $1.00, 7d/30d price ranges, 30d sample volatility %, history length & depeg flags across 260+ stablecoins |
| 203 | [`sec-ma-municipal-advisors`](https://apify.com/murmuring_booth/sec-ma-municipal-advisors) | `$0.0030` | `scrape_sec_ma_municipal_advisors` | Live US SEC EDGAR Form MA, MA/A, and MA-A municipal advisor registrations via EFTS search and Archives XML with firm names, CRD numbers, EINs, MA & BD file numbers, compliance contacts, office addresses & branch counts |
| 204 | [`sec-1z-rega-exits`](https://apify.com/murmuring_booth/sec-1z-rega-exits) | `$0.0030` | `scrape_sec_1z_rega_exits` | Live US SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports via EFTS search and Archives XML with offering proceeds, securities qualified/sold, share prices, underwriter/auditor/legal fees, record holders & filing URLs |
| 205 | [`sec-ta2-transfer-agents`](https://apify.com/murmuring_booth/sec-ta2-transfer-agents) | `$0.0030` | `scrape_sec_ta2_transfer_agents` | Live US SEC EDGAR Form TA-2 & TA-2/A registered transfer agent filings via EFTS search and Archives XML with file numbers, regulatory agencies, service companies, transfer items, shareholder accounts, dividends & compliance status |
| 206 | [`treasury-net-cost`](https://apify.com/murmuring_booth/treasury-net-cost) | `$0.0020` | `fetch_treasury_net_cost` | Official US Treasury Fiscal Data Statement of Net Cost REST API v2 for annual US federal agency gross costs, earned revenues, assumption changes & net costs in billions USD with fiscal year, agency & restatement filtering |
| 207 | [`sec-497-fund-prospectuses`](https://apify.com/murmuring_booth/sec-497-fund-prospectuses) | `$0.0030` | `scrape_sec_497_fund_prospectuses` | Live US SEC EDGAR Form 497, 497J & 497E definitive fund prospectuses and Rule 497 supplements via EFTS search and Archives HTML parsing with CIKs, company names, tickers, co-filing entities, file numbers, cover summaries & ETF/expense flags |
| 208 | [`sec-cb-crossborder-deals`](https://apify.com/murmuring_booth/sec-cb-crossborder-deals) | `$0.0030` | `scrape_sec_cb_crossborder_deals` | Live US SEC EDGAR Form CB & CB/A cross-border tender offers, exchange offers, rights offerings and business combinations via EFTS search and Archives HTML parsing with company names, co-filing entities, locations, deal type hints & cover excerpts |
| 209 | [`nyfed-soma-holdings`](https://apify.com/murmuring_booth/nyfed-soma-holdings) | `$0.0020` | `fetch_nyfed_soma_holdings` | Official Federal Reserve Bank of New York SOMA US Treasury holdings REST API by CUSIP (Bills, NotesBonds, TIPS, FRNs) with par values ($B), coupon rates, spreads, inflation compensation, % outstanding & weekly/annual changes |
| 210 | [`nyfed-repo-operations`](https://apify.com/murmuring_booth/nyfed-repo-operations) | `$0.0020` | `fetch_nyfed_repo_operations` | Official Federal Reserve Bank of New York Markets Repo and Reverse Repo (ON RRP) desk operations API with submitted/accepted volumes ($B), offering/award rates, collateral security types & settlement schedules |
| 211 | [`sec-485apos-etf-launches`](https://apify.com/murmuring_booth/sec-485apos-etf-launches) | `$0.0030` | `scrape_sec_485apos_etf_launches` | Live US SEC EDGAR Form 485APOS pre-effective ETF launch and mutual fund amendment filings via EFTS search and Archives HTML parsing with CIK, company names, tickers, co-filing entities, file numbers, cover-page summaries & ETF/ticker mentions |
| 212 | [`nyfed-primary-dealers`](https://apify.com/murmuring_booth/nyfed-primary-dealers) | `$0.0020` | `fetch_nyfed_primary_dealers` | Official Federal Reserve Bank of New York Primary Dealer weekly statistics (1,539+ time series) covering dealer positioning, repo financing, settlement fails & outright transaction volumes ($M/$B) joined with official series descriptions |
| 213 | [`defillama-stablecoin-flows`](https://apify.com/murmuring_booth/defillama-stablecoin-flows) | `$0.0020` | `fetch_defillama_stablecoin_flows` | Official DefiLlama Stablecoins Charts REST API for daily global and per-chain stablecoin circulating supply, 1D/7D/30D USD net capital flows & percentage changes across USD, EUR and multi-fiat pegs |
| 214 | [`sec-f3-foreign-shelves`](https://apify.com/murmuring_booth/sec-f3-foreign-shelves) | `$0.0030` | `scrape_sec_f3_foreign_shelves` | Live US SEC EDGAR Form F-3, F-3ASR (WKSI automatic shelf) & F-3/A foreign private issuer shelf registrations via EFTS search and Archives HTML parsing with tickers, co-filing guarantors, WKSI flags & cover excerpts |
| 215 | [`defillama-tvl-history`](https://apify.com/murmuring_booth/defillama-tvl-history) | `$0.0020` | `fetch_defillama_tvl_history` | Official DefiLlama Historical Chain TVL v2 REST API for daily Total Value Locked (TVL) time-series globally or per blockchain with rolling 1D/7D/30D percentage returns & running ATH drawdown |
| 216 | [`sec-s6-uit-trusts`](https://apify.com/murmuring_booth/sec-s6-uit-trusts) | `$0.0030` | `scrape_sec_s6_uit_trusts` | Live US SEC EDGAR Form S-6 & S-6/A Unit Investment Trust (UIT) registration filings via EFTS search and Archives HTML parsing with accession numbers, CIKs, trust names, co-filing entities, file numbers, sponsor hints & cover excerpts |
| 217 | [`sec-n54a-bdc-elections`](https://apify.com/murmuring_booth/sec-n54a-bdc-elections) | `scrape_sec_n54a_bdc_elections` | Financial & SEC Filings | `$3.00` |
| 218 | [`hyperliquid-perps-funding`](https://apify.com/murmuring_booth/hyperliquid-perps-funding) | `fetch_hyperliquid_perps_funding` | Web & Crypto | `$2.00` |
| 219 | [`defillama-dex-aggregators`](https://apify.com/murmuring_booth/defillama-dex-aggregators) | `fetch_defillama_dex_aggregators` | Web & Crypto | `$2.00` |
| 220 | [`treasury-gold-reserves`](https://apify.com/murmuring_booth/treasury-gold-reserves) | `fetch_treasury_gold_reserves` | Financial & SEC Filings | `$2.00` |
| 221 | [`treasury-balance-sheets`](https://apify.com/murmuring_booth/treasury-balance-sheets) | `fetch_treasury_balance_sheets` | Financial & SEC Filings | `$2.00` |
| 222 | [`defillama-bridge-aggregators`](https://apify.com/murmuring_booth/defillama-bridge-aggregators) | `fetch_defillama_bridge_aggregators` | Web & Crypto | `$2.00` |
| 223 | [`sec-n1a-fund-registrations`](https://apify.com/murmuring_booth/sec-n1a-fund-registrations) | `scrape_sec_n1a_fund_registrations` | Financial & SEC Filings | `$3.00` |
| 224 | [`sec-atsn-dark-pools`](https://apify.com/murmuring_booth/sec-atsn-dark-pools) | `scrape_sec_atsn_dark_pools` | Financial & SEC Filings | `$3.00` |
| 225 | [`okx-perps-open-interest`](https://apify.com/murmuring_booth/okx-perps-open-interest) | `fetch_okx_perps_open_interest` | Web & Crypto | `$2.00` |
| 226 | [`sec-n8a-investment-companies`](https://apify.com/murmuring_booth/sec-n8a-investment-companies) | `scrape_sec_n8a_investment_companies` | Financial & SEC Filings | `$3.00` |
| 227 | [`dydx-perps-markets`](https://apify.com/murmuring_booth/dydx-perps-markets) | `fetch_dydx_perps_markets` | Web & Crypto | `$2.00` |
| 228 | [`hyperliquid-spot-markets`](https://apify.com/murmuring_booth/hyperliquid-spot-markets) | `fetch_hyperliquid_spot_markets` | Web & Crypto | `$2.00` |
| 229 | [`openfda-historical-notices`](https://apify.com/murmuring_booth/openfda-historical-notices) | `fetch_openfda_historical_notices` | Government & Research | `$2.00` |
| 230 | [`gitlab-oss-projects`](https://apify.com/murmuring_booth/gitlab-oss-projects) | `scrape_gitlab_oss_projects` | B2B Enrichment & Security | `$2.00` |
| 231 | [`okx-spot-markets`](https://apify.com/murmuring_booth/okx-spot-markets) | `fetch_okx_spot_markets` | Web & Crypto | `$2.00` |
| 232 | [`treasury-sb-value`](https://apify.com/murmuring_booth/treasury-sb-value) | `fetch_treasury_sb_value` | Financial & SEC Filings | `$2.00` |
| 233 | [`sec-n4-variable-annuities`](https://apify.com/murmuring_booth/sec-n4-variable-annuities) | `scrape_sec_n4_variable_annuities` | Financial & SEC Filings | `$3.00` |
| 234 | [`fdic-branch-deposits`](https://apify.com/murmuring_booth/fdic-branch-deposits) | `fetch_fdic_branch_deposits` | Financial & SEC Filings | `$2.00` |
| 235 | [`fdic-bank-branches`](https://apify.com/murmuring_booth/fdic-bank-branches) | `fetch_fdic_bank_branches` | Financial & SEC Filings | `$2.00` |
| 236 | [`fdic-bank-mergers`](https://apify.com/murmuring_booth/fdic-bank-mergers) | `fetch_fdic_bank_mergers` | Financial & SEC Filings | `$2.00` |
| 237 | [`worldbank-development-projects`](https://apify.com/murmuring_booth/worldbank-development-projects) | `fetch_worldbank_development_projects` | Government & Research | `$2.00` |
| 238 | [`sec-10qa-restatements`](https://apify.com/murmuring_booth/sec-10qa-restatements) | `scrape_sec_10qa_restatements` | Financial & SEC Filings | `$3.00` |
| 239 | [`sec-n6-variable-life`](https://apify.com/murmuring_booth/sec-n6-variable-life) | `scrape_sec_n6_variable_life` | Financial & SEC Filings | `$3.00` |
| 240 | [`nyfed-securities-lending`](https://apify.com/murmuring_booth/nyfed-securities-lending) | `fetch_nyfed_securities_lending` | Financial & SEC Filings | `$2.00` |
| 241 | [`sec-15f12b-foreign-exits`](https://apify.com/murmuring_booth/sec-15f12b-foreign-exits) | `scrape_sec_15f12b_foreign_exits` | Financial & SEC Filings | `$3.00` |
| 242 | [`treasury-mspd-cusips`](https://apify.com/murmuring_booth/treasury-mspd-cusips) | `fetch_treasury_mspd_cusips` | Financial & SEC Filings | `$2.00` |
| 243 | [`fdic-bank-demographics`](https://apify.com/murmuring_booth/fdic-bank-demographics) | `fetch_fdic_bank_demographics` | Financial & SEC Filings | `$2.00` |
| 244 | [`sec-posasr-shelf-amendments`](https://apify.com/murmuring_booth/sec-posasr-shelf-amendments) | `scrape_sec_posasr_shelf_amendments` | Financial & SEC Filings | `$3.00` |
| 245 | [`defillama-lsd-staking`](https://apify.com/murmuring_booth/defillama-lsd-staking) | `fetch_defillama_lsd_staking` | Web & Crypto | `$2.00` |
| 246 | [`sec-abs15g-securitizations`](https://apify.com/murmuring_booth/sec-abs15g-securitizations) | `scrape_sec_abs15g_securitizations` | Financial & SEC Filings | `$3.00` |
| 247 | [`treasury-mspd-debt-limit`](https://apify.com/murmuring_booth/treasury-mspd-debt-limit) | `fetch_treasury_mspd_debt_limit` | Financial & SEC Filings | `$2.00` |
| 248 | [`sec-424b1-prospectuses`](https://apify.com/murmuring_booth/sec-424b1-prospectuses) | `scrape_sec_424b1_prospectuses` | Financial & SEC Filings | `$3.00` |
| 249 | [`sec-f8-f80-canadian-ma`](https://apify.com/murmuring_booth/sec-f8-f80-canadian-ma) | `scrape_sec_f8_f80_canadian_ma` | Financial & SEC Filings | `$3.00` |
| 250 | [`sec-13fnt-institutional-notices`](https://apify.com/murmuring_booth/sec-13fnt-institutional-notices) | `scrape_sec_13fnt_institutional_notices` | Financial & SEC Filings | `$3.00` |
| 251 | [`sec-sf1-sf3-securitizations`](https://apify.com/murmuring_booth/sec-sf1-sf3-securitizations) | `scrape_sec_sf1_sf3_securitizations` | Financial & SEC Filings | `$3.00` |
| 252 | [`sec-424b8-abs-prospectuses`](https://apify.com/murmuring_booth/sec-424b8-abs-prospectuses) | `scrape_sec_424b8_abs_prospectuses` | Financial & SEC Filings | `$3.00` |
| 253 | [`sec-485bxt-etf-delays`](https://apify.com/murmuring_booth/sec-485bxt-etf-delays) | `scrape_sec_485bxt_etf_delays` | Financial & SEC Filings | `$3.00` |
| 254 | [`treasury-mts-summary`](https://apify.com/murmuring_booth/treasury-mts-summary) | `fetch_treasury_mts_summary` | Financial & SEC Filings | `$2.00` |
| 255 | [`epa-ghg-emissions-facilities`](https://apify.com/murmuring_booth/epa-ghg-emissions-facilities) | `fetch_epa_ghg_emissions_facilities` | Government & Research | `$2.00` |
| 256 | [`usgs-monitoring-locations`](https://apify.com/murmuring_booth/usgs-monitoring-locations) | `fetch_usgs_monitoring_locations` | Government & Research | `$2.00` |
| 257 | [`sec-497vpi-annuity-prospectuses`](https://apify.com/murmuring_booth/sec-497vpi-annuity-prospectuses) | `scrape_sec_497vpi_annuity_prospectuses` | Financial & SEC Filings | `$3.00` |
| 258 | [`treasury-dts-cash-flows`](https://apify.com/murmuring_booth/treasury-dts-cash-flows) | `fetch_treasury_dts_cash_flows` | Financial & SEC Filings | `$2.00` |
| 259 | [`treasury-mspd-strips`](https://apify.com/murmuring_booth/treasury-mspd-strips) | `fetch_treasury_mspd_strips` | Financial & SEC Filings | `$2.00` |
| 260 | [`fdic-bank-industry-summary`](https://apify.com/murmuring_booth/fdic-bank-industry-summary) | `fetch_fdic_bank_industry_summary` | Financial & SEC Filings | `$2.00` |
| 261 | [`sec-n23c-interval-funds`](https://apify.com/murmuring_booth/sec-n23c-interval-funds) | `scrape_sec_n23c_interval_funds` | Financial & SEC Filings | `$3.00` |
| 262 | [`sec-40app-exemptive-relief`](https://apify.com/murmuring_booth/sec-40app-exemptive-relief) | `scrape_sec_40app_exemptive_relief` | Financial & SEC Filings | `$3.00` |
| 263 | [`treasury-dts-public-debt-ops`](https://apify.com/murmuring_booth/treasury-dts-public-debt-ops) | `fetch_treasury_dts_public_debt_ops` | Financial & SEC Filings | `$2.00` |
| 264 | [`bis-central-bank-fx`](https://apify.com/murmuring_booth/bis-central-bank-fx) | `fetch_bis_central_bank_fx` | Financial & SEC Filings | `$2.00` |
| 265 | [`sec-pos462b-upsize-offerings`](https://apify.com/murmuring_booth/sec-pos462b-upsize-offerings) | `scrape_sec_pos462b_upsize_offerings` | Financial & SEC Filings | `$3.00` |
| 266 | [`sec-40-17f2-custody-audits`](https://apify.com/murmuring_booth/sec-40-17f2-custody-audits) | `scrape_sec_40_17f2_custody_audits` | Financial & SEC Filings | `$3.00` |
| 267 | [`nyfed-treasury-operations`](https://apify.com/murmuring_booth/nyfed-treasury-operations) | `fetch_nyfed_treasury_operations` | Financial & SEC Filings | `$2.00` |
| 268 | [`ecb-euro-yield-curve`](https://apify.com/murmuring_booth/ecb-euro-yield-curve) | `fetch_ecb_euro_yield_curve` | Financial & SEC Filings | `$2.00` |
| 269 | [`ecb-estr-benchmark`](https://apify.com/murmuring_booth/ecb-estr-benchmark) | `fetch_ecb_estr_benchmark` | Financial & SEC Filings | `$2.00` |
| 270 | [`treasury-dts-tax-refunds`](https://apify.com/murmuring_booth/treasury-dts-tax-refunds) | `fetch_treasury_dts_tax_refunds` | Financial & SEC Filings | `$2.00` |
| 271 | [`sec-mai-muni-reps`](https://apify.com/murmuring_booth/sec-mai-muni-reps) | `scrape_sec_mai_muni_reps` | Financial & SEC Filings | `$3.00` |
| 272 | [`sec-n8b2-uit-registrations`](https://apify.com/murmuring_booth/sec-n8b2-uit-registrations) | `scrape_sec_n8b2_uit_registrations` | Financial & SEC Filings | `$3.00` |
| 273 | [`sec-t3-trust-indentures`](https://apify.com/murmuring_booth/sec-t3-trust-indentures) | `scrape_sec_t3_trust_indentures` | Financial & SEC Filings | `$3.00` |
| 274 | [`sec-253g-rega-supplements`](https://apify.com/murmuring_booth/sec-253g-rega-supplements) | `scrape_sec_253g_rega_supplements` | Financial & SEC Filings | `$3.00` |
| 275 | [`treasury-mts-financing`](https://apify.com/murmuring_booth/treasury-mts-financing) | `fetch_treasury_mts_financing` | Financial & SEC Filings | `$2.00` |
| 276 | [`sec-s3d-drip-plans`](https://apify.com/murmuring_booth/sec-s3d-drip-plans) | `scrape_sec_s3d_drip_plans` | Financial & SEC Filings | `$3.00` |
| 277 | [`treasury-dts-tax-deposits`](https://apify.com/murmuring_booth/treasury-dts-tax-deposits) | `fetch_treasury_dts_tax_deposits` | Financial & SEC Filings | `$2.00` |
| 278 | [`treasury-mspd-debt-held-public`](https://apify.com/murmuring_booth/treasury-mspd-debt-held-public) | `fetch_treasury_mspd_debt_held_public` | Financial & SEC Filings | `$2.00` |
| 279 | [`sec-form5-annual-insiders`](https://apify.com/murmuring_booth/sec-form5-annual-insiders) | `scrape_sec_form5_annual_insiders` | Financial & SEC Filings | `$3.00` |
| 280 | [`sec-424b7-resale-prospectuses`](https://apify.com/murmuring_booth/sec-424b7-resale-prospectuses) | `scrape_sec_424b7_resale_prospectuses` | Financial & SEC Filings | `$3.00` |
| 281 | [`treasury-dts-debt-limit`](https://apify.com/murmuring_booth/treasury-dts-debt-limit) | `fetch_treasury_dts_debt_limit` | Financial & SEC Filings | `$2.00` |
| 282 | [`treasury-dts-cash-investments`](https://apify.com/murmuring_booth/treasury-dts-cash-investments) | `fetch_treasury_dts_cash_investments` | Financial & SEC Filings | `$2.00` |
| 283 | [`treasury-mts-budget-results`](https://apify.com/murmuring_booth/treasury-mts-budget-results) | `fetch_treasury_mts_budget_results` | Financial & SEC Filings | `$2.00` |
| 284 | [`sec-delam-ipo-delays`](https://apify.com/murmuring_booth/sec-delam-ipo-delays) | `scrape_sec_delam_ipo_delays` | Financial & SEC Filings | `$3.00` |
| 285 | [`sec-18k-sovereign-debt`](https://apify.com/murmuring_booth/sec-18k-sovereign-debt) | `scrape_sec_18k_sovereign_debt` | Financial & SEC Filings | `$3.00` |
| 286 | [`sec-497ad-fund-ads`](https://apify.com/murmuring_booth/sec-497ad-fund-ads) | `scrape_sec_497ad_fund_ads` | Financial & SEC Filings | `$3.00` |
| 287 | [`treasury-mts-receipts-outlays`](https://apify.com/murmuring_booth/treasury-mts-receipts-outlays) | `fetch_treasury_mts_receipts_outlays` | Financial & SEC Filings | `$2.00` |
| 288 | [`sec-425-merger-communications`](https://apify.com/murmuring_booth/sec-425-merger-communications) | `scrape_sec_425_merger_communications` | Financial & SEC Filings | `$3.00` |
| 289 | [`treasury-mts-monthly-flow`](https://apify.com/murmuring_booth/treasury-mts-monthly-flow) | `fetch_treasury_mts_monthly_flow` | Financial & SEC Filings | `$2.00` |
| 290 | [`treasury-savings-bonds-pcs`](https://apify.com/murmuring_booth/treasury-savings-bonds-pcs) | `fetch_treasury_savings_bonds_pcs` | Financial & SEC Filings | `$2.00` |
| 291 | [`sec-posex-exhibit-amendments`](https://apify.com/murmuring_booth/sec-posex-exhibit-amendments) | `scrape_sec_posex_exhibit_amendments` | Financial & SEC Filings | `$3.00` |
| 292 | [`sec-aw-amendment-withdrawals`](https://apify.com/murmuring_booth/sec-aw-amendment-withdrawals) | `scrape_sec_aw_amendment_withdrawals` | Financial & SEC Filings | `$3.00` |
| 293 | [`treasury-title-xii-advances`](https://apify.com/murmuring_booth/treasury-title-xii-advances) | `fetch_treasury_title_xii_advances` | Financial & SEC Filings | `$2.00` |
| 294 | [`sec-497j-fund-certifications`](https://apify.com/murmuring_booth/sec-497j-fund-certifications) | `scrape_sec_497j_fund_certifications` | Financial & SEC Filings | `$3.00` |
| 295 | [`sec-40-24b2-fund-literature`](https://apify.com/murmuring_booth/sec-40-24b2-fund-literature) | `scrape_sec_40_24b2_fund_literature` | Financial & SEC Filings | `$3.00` |
| 296 | [`treasury-slgs-muni-securities`](https://apify.com/murmuring_booth/treasury-slgs-muni-securities) | `fetch_treasury_slgs_muni_securities` | Financial & SEC Filings | `$2.00` |
| 297 | [`sec-ncsrs-semiannual-reports`](https://apify.com/murmuring_booth/sec-ncsrs-semiannual-reports) | `scrape_sec_ncsrs_semiannual_reports` | Financial & SEC Filings | `$3.00` |
| 298 | [`sec-1sa-rega-semiannuals`](https://apify.com/murmuring_booth/sec-1sa-rega-semiannuals) | `scrape_sec_1sa_rega_semiannuals` | Financial & SEC Filings | `$3.00` |
| 299 | [`treasury-securities-redemptions`](https://apify.com/murmuring_booth/treasury-securities-redemptions) | `fetch_treasury_securities_redemptions` | Financial & SEC Filings | `$2.00` |
| 300 | [`sec-car-regcf-annuals`](https://apify.com/murmuring_booth/sec-car-regcf-annuals) | `scrape_sec_car_regcf_annuals` | Financial & SEC Filings | `$3.00` |
| 301 | [`sec-ta1-transfer-agents`](https://apify.com/murmuring_booth/sec-ta1-transfer-agents) | `scrape_sec_ta1_transfer_agents` | Financial & SEC Filings | `$3.00` |
| 302 | [`treasury-securities-sales-term`](https://apify.com/murmuring_booth/treasury-securities-sales-term) | `fetch_treasury_securities_sales_term` | Financial & SEC Filings | `$2.00` |
| 303 | [`treasury-dts-tax-transfers`](https://apify.com/murmuring_booth/treasury-dts-tax-transfers) | `fetch_treasury_dts_tax_transfers` | Financial & SEC Filings | `$2.00` |
| 304 | [`treasury-savings-bonds-mud`](https://apify.com/murmuring_booth/treasury-savings-bonds-mud) | `fetch_treasury_savings_bonds_mud` | Financial & SEC Filings | `$2.00` |
| 305 | [`treasury-mts-agency-borrowing`](https://apify.com/murmuring_booth/treasury-mts-agency-borrowing) | `fetch_treasury_mts_agency_borrowing` | Financial & SEC Filings | `$2.00` |
| 306 | [`treasury-mts-trust-investments`](https://apify.com/murmuring_booth/treasury-mts-trust-investments) | `fetch_treasury_mts_trust_investments` | Financial & SEC Filings | `$2.00` |
| 307 | [`treasury-mts-loan-financing`](https://apify.com/murmuring_booth/treasury-mts-loan-financing) | `fetch_treasury_mts_loan_financing` | Financial & SEC Filings | `$2.00` |
| 308 | [`treasury-mts-trust-fund-impact`](https://apify.com/murmuring_booth/treasury-mts-trust-fund-impact) | `fetch_treasury_mts_trust_fund_impact` | Financial & SEC Filings | `$2.00` |

---

## License

MIT License — built for the Python & AI Agent developer community by [`murmuring_booth`](https://apify.com/murmuring_booth).
