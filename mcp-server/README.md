# @murmuring-booth/b2b-leads-mcp

> **Zero-dependency MCP Server, CLI & Node.js SDK for 308 Commercial B2B Lead Generation, Enrichment, Hiring, Compliance & Market Intelligence Apify Actors.**

Give Claude Desktop, Cursor, Windsurf, Antigravity, Clay, n8n, or any Model Context Protocol (MCP) AI agent instant access to **308 production-grade Pay-Per-Event Apify Actors** by [`murmuring_booth`](https://apify.com/murmuring_booth) — with **zero external runtime dependencies** and **<100ms cold-start latency** on Node.js 20+.

---

## Why Use `@murmuring-booth/b2b-leads-mcp`?

- **Zero Runtime Dependencies**: Built on native Node.js 20+ `fetch` and a spec-compliant JSON-RPC 2.0 MCP stdio server (supports both newline-delimited JSON-RPC and `Content-Length` framing).
- **310 Ready-to-Use MCP Tools**: All **308 commercial Apify Actors** plus **2 built-in meta-tools** (`list_b2b_lead_tools` and `estimate_b2b_lead_cost`) so AI agents can discover the right scraper and estimate exact USD cost before spending a cent.
- **Pay-Per-Event Pricing**: Transparent usage-based pricing from **\$1.00 to \$4.00 per 1,000 items** — no monthly platform subscriptions required.
- **Dual Mode**: Run as an MCP stdio server (`npx -y @murmuring-booth/b2b-leads-mcp`), a standalone CLI (`b2b-leads-mcp run ...`), or a typed ESM Node.js SDK.

---

## Prerequisites

1. **Node.js 20+**
2. An **Apify API Token** (`APIFY_TOKEN`) — grab a free token (includes \$5/mo free platform credit) at [console.apify.com/account/integrations](https://console.apify.com/account/integrations).

---

## 1-Click MCP Client Setup

### Claude Desktop

Add to your `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`, Windows: `%APPDATA%\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "b2b-leads": {
      "command": "npx",
      "args": ["-y", "@murmuring-booth/b2b-leads-mcp"],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

### Cursor

Add to `.cursor/mcp.json` in your project or global `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "b2b-leads": {
      "command": "npx",
      "args": ["-y", "@murmuring-booth/b2b-leads-mcp"],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

### Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "b2b-leads": {
      "command": "npx",
      "args": ["-y", "@murmuring-booth/b2b-leads-mcp"],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

### Google Antigravity

Add to your Antigravity MCP configuration (`mcp_config.json`):

```json
{
  "mcpServers": {
    "b2b-leads": {
      "command": "npx",
      "args": ["-y", "@murmuring-booth/b2b-leads-mcp", "--mcp"],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

---

## CLI Usage

```bash
# List all 308 B2B lead Actors & pricing
npx -y @murmuring-booth/b2b-leads-mcp list

# Inspect input schema & Apify Store URL for any Actor
npx -y @murmuring-booth/b2b-leads-mcp info sec_form_d_startup_leads

# Estimate USD cost before running
npx -y @murmuring-booth/b2b-leads-mcp estimate shopify_leads_catalog 5000

# Run an Actor directly and get clean JSON output
APIFY_TOKEN=apify_api_xxx npx -y @murmuring-booth/b2b-leads-mcp run domain_whois_dns_security --json '{"domains":["stripe.com","linear.app"]}'
```

---

## Node.js SDK Usage

```js
import { ApifyB2BClient, estimateCost } from '@murmuring-booth/b2b-leads-mcp';

const client = new ApifyB2BClient({
  token: process.env.APIFY_TOKEN,
});

// Check cost before running
console.log(estimateCost('sec_form_d_startup_leads', 1000));
// => { actorId: 'murmuring_booth/sec-form-d-startup-leads', estimatedUsd: 2.5, ... }

// Run any of the 308 Actors synchronously
const result = await client.runActor('sec_form_d_startup_leads', {
  searchQuery: 'AI',
  daysBack: 30,
  minAmountSoldUsd: 500000,
  maxFilings: 25,
});

console.log(`Extracted ${result.itemCount} funded startups (~$${result.estimatedCostUsd})`);
console.log(result.items);
```

---

## All 308 Included Apify Actors & Pay-Per-Event Pricing

Plus 2 built-in helper meta-tools: `list_b2b_lead_tools` and `estimate_b2b_lead_cost`.

| # | MCP Tool Name | Category | Price / 1,000 Items | Description | Apify Store |
|---|---|---|---:|---|---|
| 1 | `unified_ats_jobs_scraper` | Hiring & Jobs | \$1.50 | Greenhouse, Lever & Ashby career boards jobs, salaries & remote flags | [Open Actor](https://apify.com/murmuring_booth/unified-ats-jobs-scraper) |
| 2 | `shopify_leads_catalog` | Ecommerce & Catalogs | \$1.80 | Shopify SKU catalog + verified store emails, socials & marketing stack | [Open Actor](https://apify.com/murmuring_booth/shopify-leads-catalog) |
| 3 | `appstore_aso_reviews` | App Store & Mobile | \$1.00 | Apple App Store ASO metadata & multi-country customer reviews + churn flags | [Open Actor](https://apify.com/murmuring_booth/appstore-aso-reviews) |
| 4 | `google_play_reviews_intel` | App Store & Mobile | \$1.00 | Google Play app metrics, developer contacts & paginated reviews | [Open Actor](https://apify.com/murmuring_booth/google-play-reviews-intel) |
| 5 | `substack_creator_leads` | Creators & Media | \$2.00 | Substack newsletter discovery, creator socials, emails & recent posts | [Open Actor](https://apify.com/murmuring_booth/substack-creator-leads) |
| 6 | `sec_form_d_startup_leads` | Startups & Funding | \$2.50 | Official SEC EDGAR Form D funded US startups, capital raised, phone & execs | [Open Actor](https://apify.com/murmuring_booth/sec-form-d-startup-leads) |
| 7 | `yc_startup_founder_leads` | Startups & Funding | \$2.00 | Y Combinator startups by batch with founder LinkedIn/X & hiring signals | [Open Actor](https://apify.com/murmuring_booth/yc-startup-founder-leads) |
| 8 | `domain_contact_tech_leads` | B2B Enrichment & Security | \$1.50 | B2B domain email, phone, social links & 35+ SaaS/CMS/payment tech stack | [Open Actor](https://apify.com/murmuring_booth/domain-contact-tech-leads) |
| 9 | `chrome_webstore_intel` | App Store & Mobile | \$1.50 | Chrome Web Store extension stats, publisher emails & staleness deal-sourcing flags | [Open Actor](https://apify.com/murmuring_booth/chrome-webstore-intel) |
| 10 | `clinical_trials_sponsor_leads` | Compliance & GovTech | \$2.50 | ClinicalTrials.gov v2 recruiting pharma/biotech sponsors & PI contacts | [Open Actor](https://apify.com/murmuring_booth/clinical-trials-sponsor-leads) |
| 11 | `podcast_host_email_leads` | Creators & Media | \$2.00 | Apple Podcasts + RSS XML direct host `<itunes:email>` & active show filter | [Open Actor](https://apify.com/murmuring_booth/podcast-host-email-leads) |
| 12 | `woocommerce_leads_catalog` | Ecommerce & Catalogs | \$1.80 | WooCommerce Store API catalog + emails, socials & WP plugin stack | [Open Actor](https://apify.com/murmuring_booth/woocommerce-leads-catalog) |
| 13 | `google_news_pr_monitor` | Creators & Media | \$1.00 | Multi-country Google News RSS PR, brand & competitor monitoring | [Open Actor](https://apify.com/murmuring_booth/google-news-pr-monitor) |
| 14 | `remote_jobs_mega_feed` | Hiring & Jobs | \$1.20 | Unified remote jobs aggregator (Remotive, Arbeitnow, Jobicy, Himalayas) | [Open Actor](https://apify.com/murmuring_booth/remote-jobs-mega-feed) |
| 15 | `domain_whois_dns_security` | B2B Enrichment & Security | \$1.50 | ICANN RDAP + Google DoH MX/SPF/DMARC email security risk audit (MSP leads) | [Open Actor](https://apify.com/murmuring_booth/domain-whois-dns-security) |
| 16 | `hn_hiring_launch_leads` | Startups & Funding | \$1.80 | Hacker News Who-Is-Hiring founder emails & Show HN startup launches | [Open Actor](https://apify.com/murmuring_booth/hn-hiring-launch-leads) |
| 17 | `us_federal_contract_leads` | Compliance & GovTech | \$2.50 | Official USAspending.gov US Federal Government contract winners & awards | [Open Actor](https://apify.com/murmuring_booth/us-federal-contract-leads) |
| 18 | `youtube_video_intel_api` | Creators & Media | \$1.20 | YouTube video metadata, caption languages, sponsor links & creator emails | [Open Actor](https://apify.com/murmuring_booth/youtube-video-intel-api) |
| 19 | `openfda_recalls_intel` | Compliance & GovTech | \$2.20 | Official OpenFDA drug, medical device & food recalls compliance feed | [Open Actor](https://apify.com/murmuring_booth/openfda-recalls-intel) |
| 20 | `devtools_maintainer_leads` | Developer & Research | \$2.00 | npm, PyPI & Docker Hub open-source package maintainer emails & repos | [Open Actor](https://apify.com/murmuring_booth/devtools-maintainer-leads) |
| 21 | `arxiv_openalex_researchers` | Developer & Research | \$2.00 | OpenAlex & ArXiv AI/Biotech papers, authors, ORCID & R&D institutions | [Open Actor](https://apify.com/murmuring_booth/arxiv-openalex-researchers) |
| 22 | `dexscreener_token_intel` | Web3 & Social | \$1.50 | DexScreener new crypto tokens, liquidity, volume & Website/X/Telegram/Discord links | [Open Actor](https://apify.com/murmuring_booth/dexscreener-token-intel) |
| 23 | `mastodon_fediverse_leads` | Web3 & Social | \$1.20 | Mastodon hashtag monitor & creator verified `rel=me` websites | [Open Actor](https://apify.com/murmuring_booth/mastodon-fediverse-leads) |
| 24 | `sitemap_jsonld_extractor` | Ecommerce & Catalogs | \$1.40 | Universal `robots.txt`/`sitemap.xml` & Schema.org JSON-LD product/article extractor | [Open Actor](https://apify.com/murmuring_booth/sitemap-jsonld-extractor) |
| 25 | `devto_author_sponsor_leads` | Developer & Research | \$1.50 | Dev.to top technical writers with GitHub, Twitter/X & website links | [Open Actor](https://apify.com/murmuring_booth/devto-author-sponsor-leads) |
| 26 | `sec_form4_insider_trading` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 4 executive buy/sell insider transactions, prices & 10b5-1 flags | [Open Actor](https://apify.com/murmuring_booth/sec-form4-insider-trading) |
| 27 | `sec_13f_hedge_fund_holdings` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form 13F-HR institutional hedge fund holdings, USD values, CUSIPs & Put/Call | [Open Actor](https://apify.com/murmuring_booth/sec-13f-hedge-fund-holdings) |
| 28 | `sec_8k_material_events` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 8-K M&A deals, cyber incidents (Item 1.05) & executive changes | [Open Actor](https://apify.com/murmuring_booth/sec-8k-material-events) |
| 29 | `worldbank_procurement_tenders` | Compliance & GovTech | \$2.00 | World Bank global procurement tenders, RFPs & awards with buyer contacts & budgets | [Open Actor](https://apify.com/murmuring_booth/worldbank-procurement-tenders) |
| 30 | `eu_ted_public_tenders` | Compliance & GovTech | \$2.50 | EU TED API v3 public procurement tenders & awards, CPV codes & buyer emails | [Open Actor](https://apify.com/murmuring_booth/eu-ted-public-tenders) |
| 31 | `nvd_cisa_kev_vuln_intel` | B2B Enrichment & Security | \$2.50 | NIST NVD CVE 2.0, CISA KEV deadlines & ransomware flags + FIRST.org EPSS scores | [Open Actor](https://apify.com/murmuring_booth/nvd-cisa-kev-vuln-intel) |
| 32 | `crossref_grant_funded_labs` | Developer & Research | \$2.20 | Crossref grant-funded research labs, PIs, ORCID URLs, grant numbers & funder DOIs | [Open Actor](https://apify.com/murmuring_booth/crossref-grant-funded-labs) |
| 33 | `wikidata_company_entity_graph` | B2B Enrichment & Security | \$2.50 | Wikidata SPARQL corporate entity graph (LEI, SEC CIK, ISIN, tickers & parent/sub trees) | [Open Actor](https://apify.com/murmuring_booth/wikidata-company-entity-graph) |
| 34 | `apple_podcasts_episode_sponsors` | Creators & Media | \$2.50 | Apple Podcasts & RSS episode sponsors, clean sponsor domains, promo codes & URLs | [Open Actor](https://apify.com/murmuring_booth/apple-podcasts-episode-sponsors) |
| 35 | `chrome_firefox_addon_cross_market` | App Store & Mobile | \$2.00 | Mozilla AMO v5 Firefox extensions + Chrome Web Store cross-market & Micro-PE signals | [Open Actor](https://apify.com/murmuring_booth/chrome-firefox-addon-cross-market) |
| 36 | `nih_reporter_biotech_grants` | Developer & Research | \$3.00 | NIH RePORTER v2 funded biotech labs, PIs, SBIR/STTR small-business awards & budgets | [Open Actor](https://apify.com/murmuring_booth/nih-reporter-biotech-grants) |
| 37 | `federal_register_reg_intel` | Compliance & GovTech | \$2.00 | US Federal Register rules, executive orders, CFR citations, RINs & comment deadlines | [Open Actor](https://apify.com/murmuring_booth/federal-register-reg-intel) |
| 38 | `epa_echo_compliance_intel` | Compliance & GovTech | \$2.50 | US EPA ECHO Clean Water Act facility violations, enforcement actions & penalties | [Open Actor](https://apify.com/murmuring_booth/epa-echo-compliance-intel) |
| 39 | `openfda_maude_device_events` | Compliance & GovTech | \$2.50 | OpenFDA MAUDE medical device malfunctions, injuries, deaths & manufacturer intel | [Open Actor](https://apify.com/murmuring_booth/openfda-maude-device-events) |
| 40 | `clinicaltrials_gov_biotech` | Compliance & GovTech | \$4.00 | ClinicalTrials.gov v2 biotech pipeline trials, drug interventions, sponsors & sites | [Open Actor](https://apify.com/murmuring_booth/clinicaltrials-gov-biotech) |
| 41 | `sec_xbrl_financial_facts` | Financial & SEC Filings | \$3.00 | SEC EDGAR XBRL 10-K/10-Q company financial facts (revenues, net income, EPS, assets) | [Open Actor](https://apify.com/murmuring_booth/sec-xbrl-financial-facts) |
| 42 | `usaspending_gov_contracts` | Compliance & GovTech | \$3.00 | USAspending.gov v2 US federal procurement contracts, prime recipients & NAICS awards | [Open Actor](https://apify.com/murmuring_booth/usaspending-gov-contracts) |
| 43 | `cms_open_payments_pharma` | Compliance & GovTech | \$3.00 | US CMS Open Payments Sunshine Act pharma & MedTech payments to physicians & hospitals | [Open Actor](https://apify.com/murmuring_booth/cms-open-payments-pharma) |
| 44 | `fdic_bank_financials` | Financial & SEC Filings | \$2.00 | FDIC BankFind Suite active/failed US banks, balance sheets, deposits, ROA/ROE & charters | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-financials) |
| 45 | `treasury_fiscal_debt` | Financial & SEC Filings | \$2.00 | U.S. Treasury Fiscal Data Debt to the Penny, interest rates, auctions (CUSIPs) & MTS | [Open Actor](https://apify.com/murmuring_booth/treasury-fiscal-debt) |
| 46 | `openfda_fda_recalls_events` | Compliance & GovTech | \$2.00 | OpenFDA drug, device & food recalls + MAUDE medical device adverse events API | [Open Actor](https://apify.com/murmuring_booth/openfda-fda-recalls-events) |
| 47 | `nih_reporter_biomed_grants` | Compliance & GovTech | \$2.50 | NIH RePORTER v2 funded biomedical research grants, budgets, PIs & UEIs | [Open Actor](https://apify.com/murmuring_booth/nih-reporter-biomed-grants) |
| 48 | `federal_register_regulations` | Compliance & GovTech | \$2.00 | US Federal Register final/proposed rules, notices, CFR citations & dockets | [Open Actor](https://apify.com/murmuring_booth/federal-register-regulations) |
| 49 | `gleif_corporate_lei_graph` | Financial & SEC Filings | \$2.00 | GLEIF Legal Entity Identifier (LEI) records, BIC/MIC codes & parent ownership graphs | [Open Actor](https://apify.com/murmuring_booth/gleif-corporate-lei-graph) |
| 50 | `propublica_nonprofit_990` | Financial & SEC Filings | \$2.00 | ProPublica IRS Form 990/990-EZ/990-PF nonprofit financials, assets & foundations | [Open Actor](https://apify.com/murmuring_booth/propublica-nonprofit-990) |
| 51 | `europepmc_biomed_publications` | Developer & Research | \$2.00 | EMBL-EBI Europe PMC biomedical papers, abstracts, affiliations, grants & citations | [Open Actor](https://apify.com/murmuring_booth/europepmc-biomed-publications) |
| 52 | `sec_form_d_reg_d_offerings` | Startups & Funding | \$2.00 | SEC EDGAR Form D & D/A Reg D private placements, offering amounts & VC funds | [Open Actor](https://apify.com/murmuring_booth/sec-form-d-reg-d-offerings) |
| 53 | `defillama_yields_tvl_intel` | Web3 & Social | \$2.00 | DefiLlama DeFi protocol TVL, flows, audits & cross-chain yield pool APY intelligence | [Open Actor](https://apify.com/murmuring_booth/defillama-yields-tvl-intel) |
| 54 | `cpsc_product_recalls` | Compliance & GovTech | \$2.00 | US CPSC SaferProducts.gov consumer product safety recalls, hazards & manufacturers | [Open Actor](https://apify.com/murmuring_booth/cpsc-product-recalls) |
| 55 | `arxiv_ai_research_preprints` | Developer & Research | \$2.00 | Official arXiv Atom XML API AI, ML, NLP, CV & quant research preprints & PDF links | [Open Actor](https://apify.com/murmuring_booth/arxiv-ai-research-preprints) |
| 56 | `openfda_drugs_approvals_nda` | Compliance & GovTech | \$2.00 | US FDA OpenFDA Drugs@FDA NDA, ANDA (generics) & BLA approvals API | [Open Actor](https://apify.com/murmuring_booth/openfda-drugs-approvals-nda) |
| 57 | `sec_s1_ipo_filings` | Startups & Funding | \$2.00 | SEC EDGAR S-1, S-1/A, F-1 & 424B4 IPO registration filings API | [Open Actor](https://apify.com/murmuring_booth/sec-s1-ipo-filings) |
| 58 | `usgs_earthquakes_catastrophe` | Compliance & GovTech | \$2.00 | USGS global seismic, tsunami advisory, ShakeMap & PAGER catastrophe underwriting API | [Open Actor](https://apify.com/murmuring_booth/usgs-earthquakes-catastrophe) |
| 59 | `huggingface_models_spaces_intel` | Developer & Research | \$2.00 | HuggingFace Hub AI models & Spaces analytics, downloads, likes & trending scores API | [Open Actor](https://apify.com/murmuring_booth/huggingface-models-spaces-intel) |
| 60 | `osv_supply_chain_vuln_intel` | Developer & Research | \$2.00 | OSV.dev open-source supply-chain CVE advisories, CVSS & fixed remediation API | [Open Actor](https://apify.com/murmuring_booth/osv-supply-chain-vuln-intel) |
| 61 | `openfda_faers_drug_events` | Compliance & GovTech | \$2.00 | US FDA FAERS drug adverse event reports, MedDRA reactions & safety signals API | [Open Actor](https://apify.com/murmuring_booth/openfda-faers-drug-events) |
| 62 | `npm_registry_maintainer_leads` | Developer & Research | \$2.00 | npm Registry Search API package downloads, maintainer emails & GitHub repository links | [Open Actor](https://apify.com/murmuring_booth/npm-registry-maintainer-leads) |
| 63 | `sec_10k_10q_filings` | Financial & SEC Filings | \$2.00 | SEC EDGAR 10-K, 10-Q & 20-F annual/quarterly public earnings filings EFTS API | [Open Actor](https://apify.com/murmuring_booth/sec-10k-10q-filings) |
| 64 | `pubchem_pharma_compounds` | Compliance & GovTech | \$2.00 | NIH PubChem PUG-REST pharmaceutical compound SMILES, InChIKey & molecular properties API | [Open Actor](https://apify.com/murmuring_booth/pubchem-pharma-compounds) |
| 65 | `sec_13d_activist_holdings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Schedule 13D/13G activist ownership stakes, CUSIP, shares, % & Item 4 purpose XML API | [Open Actor](https://apify.com/murmuring_booth/sec-13d-activist-holdings) |
| 66 | `crates_io_rust_ecosystem` | Developer & Research | \$2.00 | Crates.io Rust packages, download metrics, versions, repos & GitHub maintainer/team leads API | [Open Actor](https://apify.com/murmuring_booth/crates-io-rust-ecosystem) |
| 67 | `ror_research_org_graph` | B2B Enrichment & Security | \$2.00 | ROR v2 research organizations, labs & biotech companies with parent/child graphs, domains & IDs | [Open Actor](https://apify.com/murmuring_booth/ror-research-org-graph) |
| 68 | `sec_def14a_proxy_comp` | Financial & SEC Filings | \$2.00 | SEC EDGAR DEF 14A, DEFM14A merger, DFAN14A activist & PRE 14A proxy statements EFTS API | [Open Actor](https://apify.com/murmuring_booth/sec-def14a-proxy-comp) |
| 69 | `dockerhub_container_intel` | Developer & Research | \$2.00 | Docker Hub Registry v2 container pull counts, stars, official flags & repository intel API | [Open Actor](https://apify.com/murmuring_booth/dockerhub-container-intel) |
| 70 | `nuget_dotnet_packages` | Developer & Research | \$2.00 | NuGet V3 .NET packages, download counts, owners, verified flags & CVE advisories API | [Open Actor](https://apify.com/murmuring_booth/nuget-dotnet-packages) |
| 71 | `nhtsa_vehicle_recalls` | Compliance & GovTech | \$2.00 | US DOT NHTSA vehicle safety recalls, owner complaints, component defects, remedies & OTA update flags API | [Open Actor](https://apify.com/murmuring_booth/nhtsa-vehicle-recalls) |
| 72 | `wikimedia_brand_attention` | Financial & SEC Filings | \$2.00 | Wikipedia brand & ticker pageview momentum, daily series, Wikidata QIDs & top trending articles API | [Open Actor](https://apify.com/murmuring_booth/wikimedia-brand-attention) |
| 73 | `rubygems_maintainer_leads` | Developer & Research | \$2.00 | RubyGems packages, download counts, MFA enforcement posture, source repos & verified maintainer handles API | [Open Actor](https://apify.com/murmuring_booth/rubygems-maintainer-leads) |
| 74 | `pypistats_python_downloads` | Developer & Research | \$2.00 | PyPI Python package download velocity, release metadata, author emails, licenses & repository links API | [Open Actor](https://apify.com/murmuring_booth/pypistats-python-downloads) |
| 75 | `defillama_protocols_tvl` | Web3 & Social | \$2.00 | DefiLlama DeFi protocols TVL, 1d/7d flows, multi-chain breakdown & audit links API | [Open Actor](https://apify.com/murmuring_booth/defillama-protocols-tvl) |
| 76 | `nasa_eonet_natural_hazards` | Compliance & GovTech | \$2.00 | NASA EONET live wildfires, tropical cyclones, volcanoes, floods & hazard coordinates API | [Open Actor](https://apify.com/murmuring_booth/nasa-eonet-natural-hazards) |
| 77 | `dexscreener_token_pools` | Web3 & Social | \$2.00 | DexScreener live DEX pools, liquidity, 24h volume, buys/sells, FDV & boosted tokens API | [Open Actor](https://apify.com/murmuring_booth/dexscreener-token-pools) |
| 78 | `imf_weo_macro_forecasts` | Financial & SEC Filings | \$2.00 | IMF World Economic Outlook sovereign GDP, inflation, debt & unemployment forecasts API | [Open Actor](https://apify.com/murmuring_booth/imf-weo-macro-forecasts) |
| 79 | `hackernews_yc_hiring_launches` | Hiring & Jobs | \$2.00 | Hacker News Who's Hiring & Show HN startup leads, salaries, remote flags & emails API | [Open Actor](https://apify.com/murmuring_booth/hackernews-yc-hiring-launches) |
| 80 | `sec_form_c_crowdfunding` | Startups & Funding | \$3.50 | SEC EDGAR Form C, C/A, C-U & C-AR Reg CF startup crowdfunding & XML financials API | [Open Actor](https://apify.com/murmuring_booth/sec-form-c-crowdfunding) |
| 81 | `openfda_device_510k` | Compliance & GovTech | \$2.00 | US FDA openFDA 510(k) premarket medical device clearances & applicant API | [Open Actor](https://apify.com/murmuring_booth/openfda-device-510k) |
| 82 | `geckoterminal_dex_pools` | Web3 & Social | \$2.00 | GeckoTerminal multi-chain DEX trending, top & newly launched pools API | [Open Actor](https://apify.com/murmuring_booth/geckoterminal-dex-pools) |
| 83 | `kraken_spot_markets` | Web3 & Social | \$2.00 | Kraken Pro Spot live orderbook spreads, 24h OHLCV, VWAP & volume API | [Open Actor](https://apify.com/murmuring_booth/kraken-spot-markets) |
| 84 | `orcid_research_scholars` | Developer & Research | \$2.00 | ORCID Public API v3.0 researcher profiles, public emails & institutional affiliations | [Open Actor](https://apify.com/murmuring_booth/orcid-research-scholars) |
| 85 | `zenodo_open_research` | Developer & Research | \$2.00 | CERN Zenodo open AI datasets, software artifacts, DOIs, ORCIDs & download stats | [Open Actor](https://apify.com/murmuring_booth/zenodo-open-research) |
| 86 | `deps_dev_openssf_intel` | B2B Enrichment & Security | \$3.00 | Google deps.dev v3 OpenSSF Scorecard, security advisories, SLSA & dependency counts API | [Open Actor](https://apify.com/murmuring_booth/deps-dev-openssf-intel) |
| 87 | `openfda_food_enforcement` | Compliance & GovTech | \$2.00 | US FDA openFDA food recalls, Class I/II/III hazards, enforcement status & state filters API | [Open Actor](https://apify.com/murmuring_booth/openfda-food-enforcement) |
| 88 | `nws_active_weather_alerts` | Compliance & GovTech | \$2.00 | US NOAA NWS active weather watches, warnings, advisories, severity & UGC geocodes API | [Open Actor](https://apify.com/murmuring_booth/nws-active-weather-alerts) |
| 89 | `coinbase_spot_market` | Web3 & Social | \$2.00 | Coinbase Exchange live spot pairs, 24h OHLC prices & 24h/30d spot & RFQ volumes API | [Open Actor](https://apify.com/murmuring_booth/coinbase-spot-market) |
| 90 | `aviationweather_metar_ops` | Compliance & GovTech | \$2.00 | NOAA Aviation Weather live airport METAR ops, VFR/MVFR/IFR flight categories & wind API | [Open Actor](https://apify.com/murmuring_booth/aviationweather-metar-ops) |
| 91 | `sec_form_144_insider_sales` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form 144 & 144/A planned insider sales, sellers, brokers, shares & market value XML API | [Open Actor](https://apify.com/murmuring_booth/sec-form-144-insider-sales) |
| 92 | `frankfurter_ecb_fx_rates` | Financial & SEC Filings | \$2.00 | ECB live & historical foreign exchange rates, % change & range volatility via Frankfurter v1 API | [Open Actor](https://apify.com/murmuring_booth/frankfurter-ecb-fx-rates) |
| 93 | `apple_podcasts_top_charts` | Creators & Media | \$2.00 | Apple Podcasts Top Charts by country & genre + iTunes batch-enriched direct RSS feed URLs API | [Open Actor](https://apify.com/murmuring_booth/apple-podcasts-top-charts) |
| 94 | `sec_reg_a_offerings` | Financial & SEC Filings | \$3.50 | SEC EDGAR Reg A+ (Form 1-A & 1-A/A) Tier 1/2 offerings, raise amounts & issuer financials XML API | [Open Actor](https://apify.com/murmuring_booth/sec-reg-a-offerings) |
| 95 | `nyfed_reference_rates` | Financial & SEC Filings | \$2.00 | NY Fed Markets API SOFR, EFFR, OBFR, TGCR, BGCR & SOFRAI reference interest rates & repo volumes | [Open Actor](https://apify.com/murmuring_booth/nyfed-reference-rates) |
| 96 | `kraken_futures_funding` | Web3 & Social | \$2.00 | Kraken Futures perpetual & dated contract funding rates, mark-index basis (bps), OI & volume API | [Open Actor](https://apify.com/murmuring_booth/kraken-futures-funding) |
| 97 | `sec_nport_fund_holdings` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form NPORT-P & NPORT-P/A mutual fund & ETF portfolio holdings, CUSIP/ISIN & USD values XML API | [Open Actor](https://apify.com/murmuring_booth/sec-nport-fund-holdings) |
| 98 | `deribit_crypto_options_iv` | Web3 & Social | \$2.00 | Deribit live BTC, ETH & SOL crypto option chains, mark implied volatility (IV %), OI & 24h volume API | [Open Actor](https://apify.com/murmuring_booth/deribit-crypto-options-iv) |
| 99 | `packagist_php_packages` | Developer & Research | \$2.00 | Packagist PHP Composer packages, total/monthly/daily downloads, GitHub stars & maintainer handles API | [Open Actor](https://apify.com/murmuring_booth/packagist-php-packages) |
| 100 | `openfda_ndc_directory` | Compliance & GovTech | \$2.00 | US FDA openFDA Drug NDC Directory product codes, brand/generic names, labelers & marketing categories API | [Open Actor](https://apify.com/murmuring_booth/openfda-ndc-directory) |
| 101 | `openfda_animal_vet_events` | Compliance & GovTech | \$2.00 | US FDA openFDA Animal & Veterinary adverse event reports by species, active ingredients & VedDRA reactions API | [Open Actor](https://apify.com/murmuring_booth/openfda-animal-vet-events) |
| 102 | `homebrew_cli_analytics` | Developer & Research | \$2.00 | Homebrew Formulae CLI & macOS cask install analytics across 30d/90d/365d windows & package metadata API | [Open Actor](https://apify.com/murmuring_booth/homebrew-cli-analytics) |
| 103 | `sec_n_cen_fund_census` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form N-CEN & N-CEN/A mutual fund & ETF census, series IDs, LEIs, CCOs, advisers & custodians XML API | [Open Actor](https://apify.com/murmuring_booth/sec-n-cen-fund-census) |
| 104 | `treasury_debt_auctions` | Financial & SEC Filings | \$2.00 | US Treasury securities auctions (Bills, Notes, Bonds, TIPS, FRNs, CMBs), CUSIPs, yields & bid-to-cover ratios API | [Open Actor](https://apify.com/murmuring_booth/treasury-debt-auctions) |
| 105 | `epa_tri_facilities` | Compliance & GovTech | \$2.00 | US EPA Toxics Release Inventory (TRI) facilities, parent DUNS, public & technical contacts & closure flags API | [Open Actor](https://apify.com/murmuring_booth/epa-tri-facilities) |
| 106 | `fdic_bank_failures` | Financial & SEC Filings | \$2.00 | US FDIC BankFind failed banks, acquiring institutions, resolution types, deposits, assets & estimated costs API | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-failures) |
| 107 | `sec_nt_late_filings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form NT 10-K & NT 10-Q (Rule 12b-25) late filing notices & Part III narrative delay explanations API | [Open Actor](https://apify.com/murmuring_booth/sec-nt-late-filings) |
| 108 | `hex_elixir_packages` | Developer & Research | \$2.00 | Hex.pm Elixir & Erlang packages registry, download velocity, semantic versions, licenses & GitHub links API | [Open Actor](https://apify.com/murmuring_booth/hex-elixir-packages) |
| 109 | `polymarket_prediction_markets` | Web3 & Social | \$2.00 | Polymarket Gamma prediction markets, implied Yes/No probabilities, orderbook spreads, 24h/total USD volume & liquidity API | [Open Actor](https://apify.com/murmuring_booth/polymarket-prediction-markets) |
| 110 | `kalshi_prediction_markets` | Financial & SEC Filings | \$2.00 | Kalshi CFTC prediction market contracts, binary YES/NO bid-ask prices, implied probability %, volume & open interest API | [Open Actor](https://apify.com/murmuring_booth/kalshi-prediction-markets) |
| 111 | `sec_25_nse_delistings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 25 & 25-NSE exchange stock delisting notices, issuer CIKs, security classes & rule provisions XML API | [Open Actor](https://apify.com/murmuring_booth/sec-25-nse-delistings) |
| 112 | `openfda_drug_enforcement` | Compliance & GovTech | \$2.00 | US FDA openFDA drug recalls, Class I/II/III hazards, enforcement status, brand/generic names & state filters API | [Open Actor](https://apify.com/murmuring_booth/openfda-drug-enforcement) |
| 113 | `treasury_tga_liquidity` | Financial & SEC Filings | \$2.00 | US Treasury Daily Treasury Statement (DTS) TGA opening/closing cash balances, deposits & withdrawals API | [Open Actor](https://apify.com/murmuring_booth/treasury-tga-liquidity) |
| 114 | `sec_s3_shelf_registrations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form S-3, S-3ASR (WKSI) & S-3D shelf registrations, cover offering amounts & ATM dilution flags API | [Open Actor](https://apify.com/murmuring_booth/sec-s3-shelf-registrations) |
| 115 | `openfda_device_recalls` | Compliance & GovTech | \$2.00 | US FDA openFDA medical device recalls, device class, K/PMA numbers, root cause & recall actions API | [Open Actor](https://apify.com/murmuring_booth/openfda-device-recalls) |
| 116 | `openfda_food_adverse_events` | Compliance & GovTech | \$2.00 | US FDA CAERS food, dietary supplement & cosmetic adverse events, outcomes & industry filters API | [Open Actor](https://apify.com/murmuring_booth/openfda-food-adverse-events) |
| 117 | `sec_form_15_deregistrations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 15 (15-12G, 15-12B, 15-15D) deregistrations, Rule 12g-4/15d-6 flags & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-form-15-deregistrations) |
| 118 | `nhtsa_safety_complaints` | Compliance & GovTech | \$2.00 | US DOT NHTSA vehicle safety complaints, crash/fire flags, injuries, components & ODI narratives API | [Open Actor](https://apify.com/murmuring_booth/nhtsa-safety-complaints) |
| 119 | `uniprot_biotech_proteins` | Developer & Research | \$2.00 | EMBL-EBI UniProtKB Swiss-Prot & TrEMBL proteins, genes, diseases, DrugBank, ChEMBL & PDB API | [Open Actor](https://apify.com/murmuring_booth/uniprot-biotech-proteins) |
| 120 | `sec_rw_withdrawn_offerings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form RW, RW WD, AW & AW WD withdrawn IPO/offering filings, Rule 477 flags & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-rw-withdrawn-offerings) |
| 121 | `sec_tender_offers_mna` | Financial & SEC Filings | \$3.50 | SEC EDGAR Schedule TO-T, TO-I & 13E-3 M&A tender offers, going-private filings & offer prices API | [Open Actor](https://apify.com/murmuring_booth/sec-tender-offers-mna) |
| 122 | `openfda_drug_labels` | Compliance & GovTech | \$2.00 | US FDA openFDA SPL drug labels, black box warnings, indications, dosage, routes & RxCUI API | [Open Actor](https://apify.com/murmuring_booth/openfda-drug-labels) |
| 123 | `treasury_rates_of_exchange` | Financial & SEC Filings | \$2.00 | US Treasury Fiscal Data Reporting Rates of Exchange FX rates across 170+ countries & currencies API | [Open Actor](https://apify.com/murmuring_booth/treasury-rates-of-exchange) |
| 124 | `noaa_coops_marine_tides` | Compliance & GovTech | \$2.00 | US NOAA CO-OPS coastal & Great Lakes tide stations, real-time MLLW water levels & quality flags API | [Open Actor](https://apify.com/murmuring_booth/noaa-coops-marine-tides) |
| 125 | `sec_ncsr_fund_reports` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form N-CSR & N-CSRS mutual fund & ETF shareholder reports, 811- files & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-ncsr-fund-reports) |
| 126 | `openlibrary_books_catalog` | Developer & Research | \$2.00 | Internet Archive Open Library books catalog, authors, edition counts, languages & ebook flags API | [Open Actor](https://apify.com/murmuring_booth/openlibrary-books-catalog) |
| 127 | `sec_f1_foreign_ipo` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form F-1 & F-1/A foreign IPO filings, F-3 shelves, offering amounts & ADR flags API | [Open Actor](https://apify.com/murmuring_booth/sec-f1-foreign-ipo) |
| 128 | `sec_424b5_equity_offerings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 424B5, 424B3 & 424B4 equity offerings, offer prices, warrant & ATM flags API | [Open Actor](https://apify.com/murmuring_booth/sec-424b5-equity-offerings) |
| 129 | `datacite_research_dois` | Developer & Research | \$2.00 | DataCite REST v2 research datasets, software & preprints with funders, ROR IDs & citations API | [Open Actor](https://apify.com/murmuring_booth/datacite-research-dois) |
| 130 | `mempool_bitcoin_network` | Web3 & Social | \$2.00 | Mempool.space Bitcoin Lightning Network nodes, mining pool block shares & recent blocks API | [Open Actor](https://apify.com/murmuring_booth/mempool-bitcoin-network) |
| 131 | `sec_424b2_structured_notes` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 424B2 structured notes, issuer banks, CUSIPs, multi-ticker & autocallable API | [Open Actor](https://apify.com/murmuring_booth/sec-424b2-structured-notes) |
| 132 | `ietf_rfc_standards` | Developer & Research | \$2.00 | IETF Datatracker v1 published RFC standards, abstracts, std levels, streams & page counts API | [Open Actor](https://apify.com/murmuring_booth/ietf-rfc-standards) |
| 133 | `sec_s4_merger_registrations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form S-4 & F-4 M&A merger, amalgamation & exchange offer registrations API | [Open Actor](https://apify.com/murmuring_booth/sec-s4-merger-registrations) |
| 134 | `defillama_stablecoins_liquidity` | Web3 & Social | \$2.00 | DefiLlama 470+ stablecoins, circulating supply, peg deviation bps & multi-chain liquidity API | [Open Actor](https://apify.com/murmuring_booth/defillama-stablecoins-liquidity) |
| 135 | `treasury_avg_interest_rates` | Financial & SEC Filings | \$2.00 | US Treasury Fiscal Data monthly average interest rates on Marketable & Non-marketable debt API | [Open Actor](https://apify.com/murmuring_booth/treasury-avg-interest-rates) |
| 136 | `sec_10_12b_corporate_spinoffs` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 10-12B & 10-12G corporate spin-offs & Section 12 registrations API | [Open Actor](https://apify.com/murmuring_booth/sec-10-12b-corporate-spinoffs) |
| 137 | `openfda_drug_shortages` | Compliance & GovTech | \$2.00 | US FDA openFDA drug shortages, NDCs, generic/brand names, manufacturers & supply status API | [Open Actor](https://apify.com/murmuring_booth/openfda-drug-shortages) |
| 138 | `github_security_advisories` | B2B Enrichment & Security | \$2.00 | GitHub Global Security Advisories (reviewed/unreviewed/malware), CVSS, EPSS & CWE intel API | [Open Actor](https://apify.com/murmuring_booth/github-security-advisories) |
| 139 | `sec_n_px_proxy_votes` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form N-PX & N-PX/A institutional manager, mutual fund & ETF proxy voting filings API | [Open Actor](https://apify.com/murmuring_booth/sec-n-px-proxy-votes) |
| 140 | `openfda_cosmetic_events` | Compliance & GovTech | \$2.00 | US FDA openFDA Cosmetic Adverse Events (MoCRA & CFSAN) clinical outcomes & product roles API | [Open Actor](https://apify.com/murmuring_booth/openfda-cosmetic-events) |
| 141 | `worldbank_macro_indicators` | Compliance & GovTech | \$2.00 | World Bank WDI macroeconomic & sovereign indicators (GDP, inflation, unemployment, FDI, debt) API | [Open Actor](https://apify.com/murmuring_booth/worldbank-macro-indicators) |
| 142 | `sec_n_mfp_money_market` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form N-MFP3 & N-MFP2 money market funds, AUM, WAM/WAL & daily/weekly liquidity XML API | [Open Actor](https://apify.com/murmuring_booth/sec-n-mfp-money-market) |
| 143 | `defillama_protocol_incidents` | Web3 & Social | \$2.00 | DefiLlama DeFi protocol security incidents, bridge exploits, USD losses & post-mortem risk API | [Open Actor](https://apify.com/murmuring_booth/defillama-protocol-incidents) |
| 144 | `openfda_tobacco_problems` | Compliance & GovTech | \$2.00 | US FDA openFDA Tobacco Product Problems, e-cigarette/vaping reports & non-user exposure flags API | [Open Actor](https://apify.com/murmuring_booth/openfda-tobacco-problems) |
| 145 | `treasury_daily_yield_curve` | Financial & SEC Filings | \$2.00 | US Treasury Daily Par Yield Curve rates (1 Mo to 30 Yr) & 10Y-2Y / 10Y-3M spreads API | [Open Actor](https://apify.com/murmuring_booth/treasury-daily-yield-curve) |
| 146 | `defillama_dex_volumes` | Web3 & Social | \$2.00 | DefiLlama DEX volumes, 24h/7d/30d/all-time USD trading metrics & chain filters API | [Open Actor](https://apify.com/murmuring_booth/defillama-dex-volumes) |
| 147 | `sec_abs_ee_securitizations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form ABS-EE & ABS-EE/A asset-backed securitizations & asset-class detection API | [Open Actor](https://apify.com/murmuring_booth/sec-abs-ee-securitizations) |
| 148 | `sec_n_2_closed_end_funds` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form N-2, N-2/A & N-2ASR closed-end fund, interval fund & BDC filings API | [Open Actor](https://apify.com/murmuring_booth/sec-n-2-closed-end-funds) |
| 149 | `noaa_space_weather_alerts` | Compliance & GovTech | \$2.00 | NOAA SWPC live space weather alerts, warnings, watches & G/S/R severity scale API | [Open Actor](https://apify.com/murmuring_booth/noaa-space-weather-alerts) |
| 150 | `cran_r_packages_analytics` | Developer & Research | \$2.00 | CRAN R packages download rankings, maintainer emails, ORCID IDs & licenses analytics API | [Open Actor](https://apify.com/murmuring_booth/cran-r-packages-analytics) |
| 151 | `fed_h15_interest_rates` | Financial & SEC Filings | \$2.00 | Federal Reserve H.15 daily US Treasury Constant Maturity yield curve (1Mo-30Yr) & 10Y-2Y spread API | [Open Actor](https://apify.com/murmuring_booth/fed-h15-interest-rates) |
| 152 | `sec_f6_adr_depositary_receipts` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form F-6, F-6/A & F-6EF ADR depositary receipt filings, depositary banks & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-f6-adr-depositary-receipts) |
| 153 | `reactome_biotech_diseases` | Developer & Research | \$2.00 | EMBL-EBI / OICR Reactome DOID/SYMP disease ontology definitions & human signaling pathways API | [Open Actor](https://apify.com/murmuring_booth/reactome-biotech-diseases) |
| 154 | `defillama_fees_revenue` | Web3 & Social | \$2.00 | DefiLlama 3,400+ DeFi protocols 24h/7d/30d/all-time fees, revenue & multi-chain coverage API | [Open Actor](https://apify.com/murmuring_booth/defillama-fees-revenue) |
| 155 | `sec_497k_fund_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 497K mutual fund & ETF summary prospectuses, trust filters & expense hints API | [Open Actor](https://apify.com/murmuring_booth/sec-497k-fund-prospectuses) |
| 156 | `noaa_ndbc_marine_buoys` | Compliance & GovTech | \$2.00 | NOAA NDBC live global marine buoy observations, wave heights, wind speed, pressure & ocean temps API | [Open Actor](https://apify.com/murmuring_booth/noaa-ndbc-marine-buoys) |
| 157 | `usgs_water_streamflow` | Compliance & GovTech | \$2.00 | USGS Water Services live US river streamflow (discharge ft3/s), gage height & station telemetry API | [Open Actor](https://apify.com/murmuring_booth/usgs-water-streamflow) |
| 158 | `treasury_mts_outlays` | Financial & SEC Filings | \$2.00 | US Treasury Fiscal Data MTS Table 5 monthly federal government outlays, receipts & net outlays API | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-outlays) |
| 159 | `defillama_options_volumes` | Web3 & Social | \$2.00 | DefiLlama 24h/7d/30d/all-time on-chain options volumes, % changes & multi-chain protocol metrics API | [Open Actor](https://apify.com/murmuring_booth/defillama-options-volumes) |
| 160 | `treasury_buybacks_operations` | Financial & SEC Filings | \$2.00 | US Treasury buyback operations (Liquidity Support & Cash Management, Nominal Coupons & TIPS) API | [Open Actor](https://apify.com/murmuring_booth/treasury-buybacks-operations) |
| 161 | `sec_n8f_fund_liquidations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form N-8F, N-8F/A, N-8F NTC & N-8F ORDR fund liquidations & deregistrations API | [Open Actor](https://apify.com/murmuring_booth/sec-n8f-fund-liquidations) |
| 162 | `sec_40f_canadian_filings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 40-F & 40-F/A Canadian MJDS annual reports, exchange hints & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-40f-canadian-filings) |
| 163 | `sec_8a12b_exchange_listings` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 8-A12B & 8-A12B/A exchange listing registrations, tickers, exchange detection & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-8a12b-exchange-listings) |
| 164 | `sec_n14_fund_mergers` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form N-14 & N-14/A mutual fund & ETF mergers, reorganizations, conversions & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-n14-fund-mergers) |
| 165 | `treasury_historical_debt` | Financial & SEC Filings | \$2.00 | US Treasury Fiscal Data 238+ years historical national debt (1790-present), trillions & YoY growth API | [Open Actor](https://apify.com/murmuring_booth/treasury-historical-debt) |
| 166 | `sec_s8_employee_equity_plans` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form S-8 & S-8 POS employee equity incentive, stock option, RSU & ESPP registrations API | [Open Actor](https://apify.com/murmuring_booth/sec-s8-employee-equity-plans) |
| 167 | `aviationweather_sigmet_hazards` | Compliance & GovTech | \$2.00 | NOAA Aviation Weather live international SIGMETs & US domestic SIGMET/AIRMET flight hazards API | [Open Actor](https://apify.com/murmuring_booth/aviationweather-sigmet-hazards) |
| 168 | `sec_11k_benefit_plan_reports` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 11-K & 11-K/A employee benefit, 401(k), savings & ESOP plan annual filings API | [Open Actor](https://apify.com/murmuring_booth/sec-11k-benefit-plan-reports) |
| 169 | `openfda_device_classification` | Compliance & GovTech | \$2.00 | US FDA openFDA medical device product codes, classes (I/II/III), implant flags, 21 CFR regulations & 510(k) links API | [Open Actor](https://apify.com/murmuring_booth/openfda-device-classification) |
| 170 | `sec_pre14a_proxy_contests` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form PRE 14A, PREC14A, PREN14A & PREM14A preliminary proxy statements, activist contests & M&A proxies API | [Open Actor](https://apify.com/murmuring_booth/sec-pre14a-proxy-contests) |
| 171 | `sec_form3_initial_insiders` | Financial & SEC Filings | \$3.50 | SEC EDGAR Form 3 & 3/A initial insider beneficial ownership filings, parsed XML holdings & share counts API | [Open Actor](https://apify.com/murmuring_booth/sec-form3-initial-insiders) |
| 172 | `treasury_mspd_debt_summary` | Financial & SEC Filings | \$2.00 | US Treasury MSPD Table 1 monthly public debt summary across Marketable & Nonmarketable securities API | [Open Actor](https://apify.com/murmuring_booth/treasury-mspd-debt-summary) |
| 173 | `sec_sc14d9_takeover_defense` | Financial & SEC Filings | \$3.00 | SEC EDGAR Schedule 14D-9 & 14D-9/A takeover defense & board recommendation filings API | [Open Actor](https://apify.com/murmuring_booth/sec-sc14d9-takeover-defense) |
| 174 | `treasury_debt_to_penny` | Financial & SEC Filings | \$2.00 | US Treasury Debt to the Penny daily national debt outstanding, public vs intragovernmental holdings & trillions API | [Open Actor](https://apify.com/murmuring_booth/treasury-debt-to-penny) |
| 175 | `defillama_chains_tvl` | Web3 & Social | \$2.00 | DefiLlama 400+ L1/L2 blockchains live TVL, rankings, EVM chain IDs & native gas tokens API | [Open Actor](https://apify.com/murmuring_booth/defillama-chains-tvl) |
| 176 | `openfda_device_pma` | Compliance & GovTech | \$2.00 | US FDA openFDA Class III Premarket Approval (PMA) medical device decisions & supplements API | [Open Actor](https://apify.com/murmuring_booth/openfda-device-pma) |
| 177 | `sec_sd_conflict_minerals` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form SD & SD/A conflict minerals (Rule 13p-1) & specialized disclosures API | [Open Actor](https://apify.com/murmuring_booth/sec-sd-conflict-minerals) |
| 178 | `sec_10ka_restatements` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 10-K/A annual report amendments, financial restatements & material weakness flags API | [Open Actor](https://apify.com/murmuring_booth/sec-10ka-restatements) |
| 179 | `openfda_device_udi` | Compliance & GovTech | \$2.00 | US FDA openFDA GUDID medical device UDI records (5M+ devices), MRI safety & GMDN terms API | [Open Actor](https://apify.com/murmuring_booth/openfda-device-udi) |
| 180 | `treasury_interest_expense` | Financial & SEC Filings | \$2.00 | US Treasury monthly & FYTD interest expense on public debt (Notes, Bonds, Bills, TIPS & Govt Account) API | [Open Actor](https://apify.com/murmuring_booth/treasury-interest-expense) |
| 181 | `sec_424b3_merger_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 424B3 merger proxy prospectuses, selling-stockholder resale & note pricing supplements API | [Open Actor](https://apify.com/murmuring_booth/sec-424b3-merger-prospectuses) |
| 182 | `sec_6k_foreign_current_reports` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 6-K & 6-K/A foreign private issuer current reports, earnings releases & material disclosures API | [Open Actor](https://apify.com/murmuring_booth/sec-6k-foreign-current-reports) |
| 183 | `sec_20f_foreign_annual_reports` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 20-F & 20-F/A foreign private issuer annual reports, IFRS/US GAAP detection & cover excerpts API | [Open Actor](https://apify.com/murmuring_booth/sec-20f-foreign-annual-reports) |
| 184 | `sec_posam_effective_amendments` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form POS AM post-effective registration amendments, S-1/S-3/F-1/S-4 form hints & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-posam-effective-amendments) |
| 185 | `sec_424b4_final_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 424B4 final IPO & priced offering prospectuses, IPO flags & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-424b4-final-prospectuses) |
| 186 | `sec_fwp_deal_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form FWP free writing prospectuses, bond term sheets, structured note deals & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-fwp-deal-prospectuses) |
| 187 | `defillama_stablecoin_chains` | Web3 & Social | \$2.00 | DefiLlama 215+ blockchains circulating stablecoin supply, multi-peg USD totals, dominance % & rankings API | [Open Actor](https://apify.com/murmuring_booth/defillama-stablecoin-chains) |
| 188 | `sec_defm14a_merger_proxies` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form DEFM14A M&A merger proxies, tickers, consideration signals (all-cash/stock) & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-defm14a-merger-proxies) |
| 189 | `sec_485bpos_etf_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 485BPOS post-effective ETF & mutual fund prospectuses, trust names, ETF flags & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-485bpos-etf-prospectuses) |
| 190 | `treasury_mts_receipts` | Financial & SEC Filings | \$2.00 | US Treasury MTS Table 4 monthly federal gross receipts, refunds, net receipts & FYTD YoY growth API | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-receipts) |
| 191 | `sec_s11_reit_registrations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form S-11 & S-11/A REIT and real estate registrations, strategy hints & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-s11-reit-registrations) |
| 192 | `sec_def14c_info_statements` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form DEF 14C definitive information statements, written consent actions, action categories & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-def14c-info-statements) |
| 193 | `sec_f10_canadian_registrations` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form F-10 & F-10/A Canadian MJDS registrations, tickers, shelf flags & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-f10-canadian-registrations) |
| 194 | `sec_24f2nt_fund_sales` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund & ETF annual sales, redemptions, net sales & SEC fees XML API | [Open Actor](https://apify.com/murmuring_booth/sec-24f2nt-fund-sales) |
| 195 | `sec_x17a5_broker_dealers` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer annual audits, material weakness flags & CPA firms XML API | [Open Actor](https://apify.com/murmuring_booth/sec-x17a5-broker-dealers) |
| 196 | `sec_1k_rega_annuals` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports, EINs, issued securities & shell flags API | [Open Actor](https://apify.com/murmuring_booth/sec-1k-rega-annuals) |
| 197 | `sec_10d_abs_distributions` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 10-D & 10-D/A ABS monthly distributions, trust CIKs, pool performance flags & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-10d-abs-distributions) |
| 198 | `treasury_tips_cpi` | Financial & SEC Filings | \$2.00 | US Treasury TIPS CUSIPs, real coupon rates, Reference CPI & auction/maturity schedules API | [Open Actor](https://apify.com/murmuring_booth/treasury-tips-cpi) |
| 199 | `openfda_substance_unii` | Compliance & GovTech | \$2.00 | US FDA GSRS UNII substance records, CAS numbers, InChIKeys, formulas, MW & SMILES API | [Open Actor](https://apify.com/murmuring_booth/openfda-substance-unii) |
| 200 | `sec_1u_rega_events` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 1-U & 1-U/A Regulation A current events, event topics & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-1u-rega-events) |
| 201 | `treasury_schedules_fed_debt` | Financial & SEC Filings | \$2.00 | US Treasury Schedules of Federal Debt principal, accrued interest & unamortized balances API | [Open Actor](https://apify.com/murmuring_booth/treasury-schedules-fed-debt) |
| 202 | `defillama_stablecoin_prices` | Web3 & Social | \$2.00 | DefiLlama 260+ stablecoin peg prices, bps deviation from $1.00, 30d volatility & depeg flags API | [Open Actor](https://apify.com/murmuring_booth/defillama-stablecoin-prices) |
| 203 | `sec_ma_municipal_advisors` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form MA, MA/A & MA-A municipal advisor registrations, CRD numbers & contacts XML API | [Open Actor](https://apify.com/murmuring_booth/sec-ma-municipal-advisors) |
| 204 | `sec_1z_rega_exits` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports, net proceeds, fees & record holders XML API | [Open Actor](https://apify.com/murmuring_booth/sec-1z-rega-exits) |
| 205 | `sec_ta2_transfer_agents` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form TA-2 & TA-2/A transfer agent filings, regulatory agencies, accounts & compliance XML API | [Open Actor](https://apify.com/murmuring_booth/sec-ta2-transfer-agents) |
| 206 | `treasury_net_cost` | Financial & SEC Filings | \$2.00 | US Treasury Statement of Net Cost federal agencies gross costs, earned revenues & net costs ($B) API | [Open Actor](https://apify.com/murmuring_booth/treasury-net-cost) |
| 207 | `sec_497_fund_prospectuses` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 497, 497J & 497E definitive mutual fund & ETF prospectuses, tickers & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-497-fund-prospectuses) |
| 208 | `sec_cb_crossborder_deals` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form CB & CB/A cross-border tender offers, exchange offers, rights offerings & M&A deals API | [Open Actor](https://apify.com/murmuring_booth/sec-cb-crossborder-deals) |
| 209 | `nyfed_soma_holdings` | Financial & SEC Filings | \$2.00 | NY Fed SOMA weekly US Treasury holdings by CUSIP (Bills, Notes, Bonds, TIPS, FRNs), par ($B) & % outstanding API | [Open Actor](https://apify.com/murmuring_booth/nyfed-soma-holdings) |
| 210 | `nyfed_repo_operations` | Financial & SEC Filings | \$2.00 | NY Fed Repo & Reverse Repo (ON RRP) desk operations, submitted/accepted volumes ($B) & award rates API | [Open Actor](https://apify.com/murmuring_booth/nyfed-repo-operations) |
| 211 | `sec_485apos_etf_launches` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form 485APOS pre-effective ETF launches & mutual fund amendments, tickers, co-filers & cover summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-485apos-etf-launches) |
| 212 | `nyfed_primary_dealers` | Financial & SEC Filings | \$2.00 | NY Fed Primary Dealers weekly positioning, repo financing, settlement fails & outright volumes (1,539+ series) API | [Open Actor](https://apify.com/murmuring_booth/nyfed-primary-dealers) |
| 213 | `defillama_stablecoin_flows` | Web3 & Social | \$2.00 | DefiLlama daily global & per-chain stablecoin supply, 1D/7D/30D USD net flows & % changes API | [Open Actor](https://apify.com/murmuring_booth/defillama-stablecoin-flows) |
| 214 | `sec_f3_foreign_shelves` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form F-3, F-3ASR (WKSI) & F-3/A foreign private issuer shelf registrations & guarantor summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-f3-foreign-shelves) |
| 215 | `defillama_tvl_history` | Web3 & Social | \$2.00 | DefiLlama daily historical chain TVL time-series, 1D/7D/30D % returns & drawdown from all-time high API | [Open Actor](https://apify.com/murmuring_booth/defillama-tvl-history) |
| 216 | `sec_s6_uit_trusts` | Financial & SEC Filings | \$3.00 | SEC EDGAR Form S-6 & S-6/A Unit Investment Trust (UIT) registrations, trust names, sponsor hints & summaries API | [Open Actor](https://apify.com/murmuring_booth/sec-s6-uit-trusts) |
| 217 | `sec_n54a_bdc_elections` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-54A (BDC election) and Form N-54C (BDC withdrawal) filings with CIK, company name, co-filing entities, file number, business location, election action, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n54a-bdc-elections) |
| 218 | `hyperliquid_perps_funding` | Web3 & Social | \$2.00 | Extract live Hyperliquid perpetual futures funding rates (hourly & annualized), mark/oracle/mid prices, premium bps, open interest (base & USD), 24h notional volume, 24h price change, and max leverage via the official Hyperliquid Info REST API. | [Open Actor](https://apify.com/murmuring_booth/hyperliquid-perps-funding) |
| 219 | `defillama_dex_aggregators` | Web3 & Social | \$2.00 | Extract live 24h, 7d, 30d, annualized 1y, and all-time DEX aggregator trading volumes, 1d/7d/1m percentage changes, and multi-chain coverage across 230+ aggregators via the official DefiLlama DEX Aggregators Overview API. | [Open Actor](https://apify.com/murmuring_booth/defillama-dex-aggregators) |
| 220 | `treasury_gold_reserves` | Financial & SEC Filings | \$2.00 | Extract official US Treasury-owned gold reserves (fine troy ounces, metric tonnes, and statutory book value) across Fort Knox, Denver, West Point, Mint working stock, and Federal Reserve Banks via the US Treasury Fiscal Data Gold Reserve REST API v2. | [Open Actor](https://apify.com/murmuring_booth/treasury-gold-reserves) |
| 221 | `treasury_balance_sheets` | Financial & SEC Filings | \$2.00 | Extract official U.S. Government federal balance sheet line items (assets, liabilities, net position, restated prior-year figures, and position amounts in billions USD) directly from the U.S. Treasury Fiscal Data Balance Sheets API. | [Open Actor](https://apify.com/murmuring_booth/treasury-balance-sheets) |
| 222 | `defillama_bridge_aggregators` | Web3 & Social | \$2.00 | Extract live cross-chain bridge aggregator volumes (24h, 7d, 30d, annualized 1y, all-time), percentage changes, supported chains, categories, and DefiLlama URLs across 50+ bridge aggregators from the official DefiLlama Overview REST API. | [Open Actor](https://apify.com/murmuring_booth/defillama-bridge-aggregators) |
| 223 | `sec_n1a_fund_registrations` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-1A and N-1A/A mutual fund and ETF registration filings with CIK, trust names, tickers, co-filing entities, file numbers, cover-page summaries, and ETF registration flags via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n1a-fund-registrations) |
| 224 | `sec_atsn_dark_pools` | Financial & SEC Filings | \$3.00 | Extract live US SEC EDGAR Form ATS-N, ATS-N/MA, ATS-N/UA, and ATS-N/CA dark pool filings via official EFTS search and Archives XML: venue names, MPIDs, broker-dealer CRDs, websites, primary matching-engine sites, trading permissions, and amendment summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-atsn-dark-pools) |
| 225 | `okx_perps_open_interest` | Web3 & Social | \$2.00 | Extract live OKX perpetual swap open interest (USD & base), 24h prices & volume, bid-ask spread in bps, and 24h price change across 570+ USDT/USD/USDC SWAP contracts via the official OKX Public v5 API. | [Open Actor](https://apify.com/murmuring_booth/okx-perps-open-interest) |
| 226 | `sec_n8a_investment_companies` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-8A and N-8A/A investment company registration notifications with CIK, company name, co-filing entities, file number, business location, fund structure hints, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n8a-investment-companies) |
| 227 | `dydx_perps_markets` | Web3 & Social | \$2.00 | Extract live dYdX v4 perpetual futures markets, oracle prices, 24h volume & trades, open interest (base & USD), hourly & annualized funding rates, max leverage, and 24h price changes directly from the official dYdX v4 Indexer REST API. | [Open Actor](https://apify.com/murmuring_booth/dydx-perps-markets) |
| 228 | `hyperliquid_spot_markets` | Web3 & Social | \$2.00 | Extract live Hyperliquid L1 spot orderbook pair prices, 24h notional volumes, price changes, circulating/total supply, implied market caps, and FDVs directly from the official Hyperliquid Info API. | [Open Actor](https://apify.com/murmuring_booth/hyperliquid-spot-markets) |
| 229 | `openfda_historical_notices` | Compliance & GovTech | \$2.00 | Extract live US FDA historical press releases, Talk Papers, recalls, approvals, and safety notices (8,858+ official records, 1913–2014) from the openFDA Other/Historical Document REST API with keyword, year, and document type filtering. | [Open Actor](https://apify.com/murmuring_booth/openfda-historical-notices) |
| 230 | `gitlab_oss_projects` | Developer & Research | \$2.00 | Extract public GitLab open-source projects, star and fork counts, topics, namespaces, default branches, and repository/README URLs via the official GitLab REST API v4 with sorting, topic filtering, archived exclusion, and rate-limit resilience. | [Open Actor](https://apify.com/murmuring_booth/gitlab-oss-projects) |
| 231 | `okx_spot_markets` | Web3 & Social | \$2.00 | Extract live OKX spot market tickers, last/bid/ask prices, 24h OHLC, bid-ask spread in bps, 24h price change %, and base/quote volume across 1,250+ spot pairs via the official OKX Public v5 API. | [Open Actor](https://apify.com/murmuring_booth/okx-spot-markets) |
| 232 | `treasury_sb_value` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Savings Bonds redemption values (Series I, EE, E, and Savings Notes) by issue year, issue month (Jan-Dec), and redemption period from the official US Treasury Fiscal Data Savings Bonds Value API v2. | [Open Actor](https://apify.com/murmuring_booth/treasury-sb-value) |
| 233 | `sec_n4_variable_annuities` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-4 & N-4/A variable annuity and RILA registration filings with accession numbers, CIKs, insurers, co-filing entities, locations, file dates, file numbers, product type hints, and streamed cover-page excerpts via SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n4-variable-annuities) |
| 234 | `fdic_branch_deposits` | Financial & SEC Filings | \$2.00 | Extract live US bank branch-level deposits, parent bank assets, main-office flags, MSA/county geography, and SIMS GPS coordinates from the official FDIC Summary of Deposits (SOD) API across 2.89M+ historical & 2026 branch-year records. | [Open Actor](https://apify.com/murmuring_booth/fdic-branch-deposits) |
| 235 | `fdic_bank_branches` | Financial & SEC Filings | \$2.00 | Extract live US FDIC-insured bank branches, physical addresses, GPS coordinates, service types, CBSA metro areas, main office flags, and CERT links via the official FDIC BankFind Suite Locations API. | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-branches) |
| 236 | `fdic_bank_mergers` | Financial & SEC Filings | \$2.00 | Extract live US bank mergers, acquisitions, consolidations, charter changes, branch openings/closings, and relocations directly from the official FDIC BankFind Suite History API (586,000+ structural events). | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-mergers) |
| 237 | `worldbank_development_projects` | Compliance & GovTech | \$2.00 | Extract live World Bank development projects across 22,700+ global operations via the official World Bank Projects API v2 with commitment amounts, lending instruments, sectors, approval and closing dates, team leads, and project URLs. | [Open Actor](https://apify.com/murmuring_booth/worldbank-development-projects) |
| 238 | `sec_10qa_restatements` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 10-Q/A quarterly report amendments and financial restatements via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, period of report, explanatory note excerpts, and restatement flags. | [Open Actor](https://apify.com/murmuring_booth/sec-10qa-restatements) |
| 239 | `sec_n6_variable_life` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-6 & N-6/A variable universal life (VUL) separate account registrations via SEC EDGAR EFTS and Archives, with CIKs, insurers, co-filing entities, locations, file dates, file numbers, and cover-page excerpts. | [Open Actor](https://apify.com/murmuring_booth/sec-n6-variable-life) |
| 240 | `nyfed_securities_lending` | Financial & SEC Filings | \$2.00 | Extract live Federal Reserve Bank of New York SOMA Securities Lending operation results by CUSIP, including submitted/accepted par amounts, weighted average fee rates, SOMA holdings, actual available to borrow, and outstanding loans. | [Open Actor](https://apify.com/murmuring_booth/nyfed-securities-lending) |
| 241 | `sec_15f12b_foreign_exits` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 15F-12B, 15F-12G, and 15F-15D foreign private issuer delisting and reporting termination filings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, foreign location, file number, and cover summary. | [Open Actor](https://apify.com/murmuring_booth/sec-15f12b-foreign-exits) |
| 242 | `treasury_mspd_cusips` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 3) CUSIP securities with coupon rate, yield, issue/maturity dates, and issued, inflation-adjusted, redeemed, and outstanding dollar amounts ($M USD) via the official Fiscal Data API. | [Open Actor](https://apify.com/murmuring_booth/treasury-mspd-cusips) |
| 243 | `fdic_bank_demographics` | Financial & SEC Filings | \$2.00 | Extract historical and current US bank branch demographics, CBSA metro markets, FDIC supervisory territories, field offices, and total office counts from the official FDIC BankFind Suite Demographics API (1.66M+ bank-quarter snapshots). | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-demographics) |
| 244 | `sec_posasr_shelf_amendments` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form POSASR WKSI automatic shelf registration amendments via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filing entities, SIC, file numbers, and cover summary excerpts. | [Open Actor](https://apify.com/murmuring_booth/sec-posasr-shelf-amendments) |
| 245 | `defillama_lsd_staking` | Web3 & Social | \$2.00 | Extract live Ethereum liquid staking derivative (LSD) expected vs. market exchange rates, ETH peg deviation spreads (%), protocol fees, and mechanism types directly from the official DefiLlama Yields LSD API. | [Open Actor](https://apify.com/murmuring_booth/defillama-lsd-staking) |
| 246 | `sec_abs15g_securitizations` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form ABS-15G asset-backed securitizer filings (Rule 15Ga-1 repurchase demands & Rule 15Ga-2 due diligence) via the official SEC EDGAR EFTS API and Archives HTML/XML, with CIK, co-filing entities, SIC, file number, and item summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-abs15g-securitizations) |
| 247 | `treasury_mspd_debt_limit` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 2) Statutory Debt Limit, Total Public Debt Subject to Limit, and remaining debt limit headroom via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mspd-debt-limit) |
| 248 | `sec_424b1_prospectuses` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 424B1 prospectuses, IPOs, and securities offerings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, SIC, file numbers, and prospectus cover summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-424b1-prospectuses) |
| 249 | `sec_f8_f80_canadian_ma` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form F-8, F-9, and F-80 Canadian MJDS cross-border M&A, exchange offer, amalgamation, and arrangement filings via official SEC EDGAR EFTS & Archives with CIK, tickers, co-filers, file number, filing URL, and HTML cover summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-f8-f80-canadian-ma) |
| 250 | `sec_13fnt_institutional_notices` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 13F-NT and 13F-NT/A institutional manager notice filings via official SEC EDGAR EFTS and Archives XML/HTML, including CIK, manager name, co-filers, period of report, file number, filing URL, and parent manager/CRD cover summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-13fnt-institutional-notices) |
| 251 | `sec_sf1_sf3_securitizations` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form SF-1 and SF-3 asset-backed securitization registration filings with CIK, co-filing issuing trusts & depositors, SIC, file numbers, filing URLs, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-sf1-sf3-securitizations) |
| 252 | `sec_424b8_abs_prospectuses` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 424B8 and 424H asset-backed securities (ABS) and structured note prospectuses via the official SEC EDGAR EFTS API and Archives HTML, with CIK, co-filing issuing trusts, SIC codes, registration file numbers, and cover summary excerpts. | [Open Actor](https://apify.com/murmuring_booth/sec-424b8-abs-prospectuses) |
| 253 | `sec_485bxt_etf_delays` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 485BXT ETF and mutual fund effective-date delay amendments from official SEC EDGAR EFTS and Archives HTML, including CIK, fund trust, tickers, co-filers, file date, file number, explanatory delay excerpt, and filing URL. | [Open Actor](https://apify.com/murmuring_booth/sec-485bxt-etf-delays) |
| 254 | `treasury_mts_summary` | Financial & SEC Filings | \$2.00 | Extract monthly US federal receipts by source, outlays by budget function, and FYTD YoY growth from the official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 9) REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-summary) |
| 255 | `epa_ghg_emissions_facilities` | Compliance & GovTech | \$2.00 | Extract live US EPA Greenhouse Gas Reporting Program (GHGRP) industrial facility records with parent companies, NAICS codes, reporting subparts, industry types, CEMS usage, CO2 capture flags, coordinates, and FRS IDs from the official US EPA Envirofacts REST API. | [Open Actor](https://apify.com/murmuring_booth/epa-ghg-emissions-facilities) |
| 256 | `usgs_monitoring_locations` | Compliance & GovTech | \$2.00 | Extract live US Geological Survey (USGS) water monitoring locations, streams, groundwater wells, lakes, springs, estuaries, agency codes, HUC codes, altitudes, drainage areas, and aquifer metadata via the official USGS Water Data OGC API. | [Open Actor](https://apify.com/murmuring_booth/usgs-monitoring-locations) |
| 257 | `sec_497vpi_annuity_prospectuses` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 497VPI initial and 497VPU updating summary prospectuses for variable annuities, RILAs, and variable life insurance with accession numbers, CIKs, insurers, file numbers, dates, and streamed HTML excerpts via SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-497vpi-annuity-prospectuses) |
| 258 | `treasury_dts_cash_flows` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table II) Deposits and Withdrawals of Operating Cash records across the Treasury General Account (TGA), tax receipts, federal agency outlays, and public debt cash flows via the official Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-cash-flows) |
| 259 | `treasury_mspd_strips` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 5) STRIPS holdings, stripped/unstripped balances, reconstituted amounts, and stripped share percentages per CUSIP via the official Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mspd-strips) |
| 260 | `fdic_bank_industry_summary` | Financial & SEC Filings | \$2.00 | Extract live US state, territory, and national banking industry aggregate balance sheet and income statistics (assets, deposits, equity, net loans, loan loss reserves, net income, securities, and headcount) directly from the official FDIC BankFind Suite Summary API. | [Open Actor](https://apify.com/murmuring_booth/fdic-bank-industry-summary) |
| 261 | `sec_n23c_interval_funds` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-23C (N-23C3A, N-23C3B, N-23C-2) interval fund repurchase offers and closed-end redemption notices with CIK, company name, co-filers, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n23c-interval-funds) |
| 262 | `sec_40app_exemptive_relief` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 40-APP and 40-APP/A Investment Company Act exemptive relief applications with CIK, applicant name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-40app-exemptive-relief) |
| 263 | `treasury_dts_public_debt_ops` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table IIIA) Public Debt Transactions across Issues and Redemptions of Marketable and Nonmarketable securities (Bills, Notes, Bonds, TIPS, Savings, Government Account Series) via the official Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-public-debt-ops) |
| 264 | `bis_central_bank_fx` | Financial & SEC Filings | \$2.00 | Extract official Bank for International Settlements (BIS) WS_XRU central bank exchange rates against USD (Daily, Monthly, Quarterly) across global currencies and jurisdictions via the zero-auth BIS SDMX REST API v2. | [Open Actor](https://apify.com/murmuring_booth/bis-central-bank-fx) |
| 265 | `sec_pos462b_upsize_offerings` | Financial & SEC Filings | \$3.00 | Extract live US SEC Rule 462(b) upsize offering filings (Form S-1MEF, S-3MEF, F-3MEF) with CIK, tickers, co-filing entities, SIC, file number, filing URL, and streamed Explanatory Note / cover HTML summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-pos462b-upsize-offerings) |
| 266 | `sec_40_17f2_custody_audits` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 40-17F2 surprise custody audit certificates and Form 40-17G fidelity bond filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-40-17f2-custody-audits) |
| 267 | `nyfed_treasury_operations` | Financial & SEC Filings | \$2.00 | Extract live Federal Reserve Bank of New York Treasury securities outright purchase and sale auction results by CUSIP, including operation dates, par accepted, weighted average and least favorable accepted prices, and auction totals. | [Open Actor](https://apify.com/murmuring_booth/nyfed-treasury-operations) |
| 268 | `ecb_euro_yield_curve` | Financial & SEC Filings | \$2.00 | Extract official European Central Bank (ECB) daily euro area AAA government bond spot yield curves across 3M-30Y maturities (Svensson model) via the zero-auth ECB Data Portal SDMX API. | [Open Actor](https://apify.com/murmuring_booth/ecb-euro-yield-curve) |
| 269 | `ecb_estr_benchmark` | Financial & SEC Filings | \$2.00 | Extract official European Central Bank Euro Short-Term Rate (€STR) daily benchmarks—volume-weighted rate, 25th/75th rate percentiles, total EUR volume (millions), transaction count, active reporting banks, and top-5 bank share—via the zero-auth ECB SDMX API. | [Open Actor](https://apify.com/murmuring_booth/ecb-estr-benchmark) |
| 270 | `treasury_dts_tax_refunds` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table V) Income Tax Refunds Issued records across Business and Individual checks, EFT refunds, and economic payments via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-tax-refunds) |
| 271 | `sec_mai_muni_reps` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form MA-I and MA-I/A municipal advisor natural-person representative filings with CIK, advisory firm name, co-filing entities, file number, business location, filing URL, and streamed XML/HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-mai-muni-reps) |
| 272 | `sec_n8b2_uit_registrations` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-8B-2 and N-8B-2/A Unit Investment Trust (UIT) registration statements with CIK, trust name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-n8b2-uit-registrations) |
| 273 | `sec_t3_trust_indentures` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form T-3 and T-3/A Trust Indenture Act qualification applications for debt restructurings, exchange offers, Chapter 11 plans, and convertible notes with CIK, co-filing guarantors, SIC, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-t3-trust-indentures) |
| 274 | `sec_253g_rega_supplements` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 253G1 and 253G2 Regulation A offering circulars and supplements with CIK, issuer name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-253g-rega-supplements) |
| 275 | `treasury_mts_financing` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement Table 6 (Means of Financing of Deficit or Disposition of Surplus) records across borrowing from the public, Treasury operating cash, SDR holdings, and debt financing via the official Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-financing) |
| 276 | `sec_s3d_drip_plans` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form S-3D and S-3DPOS dividend reinvestment and direct stock purchase plan filings with CIK, company name, primaryTicker, tickers, SIC, file number, co-filing entities, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-s3d-drip-plans) |
| 277 | `treasury_dts_tax_deposits` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table IV) Federal Tax Deposits records across Withheld Income, Individual, Corporate, Excise, Railroad, and Cash deposits via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-tax-deposits) |
| 278 | `treasury_mspd_debt_held_public` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 4 — Historical Comparison) data across Debt Held by the Public, Intragovernmental Holdings, and Total Public Debt Outstanding with YoY % change via Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mspd-debt-held-public) |
| 279 | `sec_form5_annual_insiders` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 5 and 5/A annual insider beneficial ownership filings with issuer ticker, reporting owner roles, officer title, transaction codes, derivative counts, total shares transacted, and raw XML URLs via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-form5-annual-insiders) |
| 280 | `sec_424b7_resale_prospectuses` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 424B7 selling-stockholder resale prospectuses with CIK, ticker symbols, co-filing entities, SIC, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-424b7-resale-prospectuses) |
| 281 | `treasury_dts_debt_limit` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table III-C) Debt Subject to Limit balances across Debt Held by the Public, Intragovernmental Holdings, Unamortized Discount, and Statutory Debt Limit via the official Fiscal Data API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-debt-limit) |
| 282 | `treasury_dts_cash_investments` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table III-B — Short-Term Cash Investments) deposits, withdrawals, and depositary Type A/B/C balances via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-cash-investments) |
| 283 | `treasury_mts_budget_results` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 2 — Summary of Budget and Off-Budget Results) across Receipts, Outlays, Surplus/Deficit, and Means of Financing via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-budget-results) |
| 284 | `sec_delam_ipo_delays` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form DEL AM (Rule 473 Delaying Amendment) IPO & registration delay filings with CIK, SIC code, company name, co-filing entities, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-delam-ipo-delays) |
| 285 | `sec_18k_sovereign_debt` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 18-K and 18-K/A foreign government & sovereign debt annual reports and amendments with CIK, sovereign issuer name, co-filing entities, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-18k-sovereign-debt) |
| 286 | `sec_497ad_fund_ads` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 497AD Rule 482 investment company & ETF advertisement filings with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-497ad-fund-ads) |
| 287 | `treasury_mts_receipts_outlays` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 3 — Summary of Receipts and Outlays) across federal revenue, defense & social security outlays, and surplus/deficit via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-receipts-outlays) |
| 288 | `sec_425_merger_communications` | Financial & SEC Filings | \$3.00 | Extract live US SEC Rule 425 M&A merger and business combination communications with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-425-merger-communications) |
| 289 | `treasury_mts_monthly_flow` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 7 — Receipts and Outlays of the US Government by Month) across Oct-Sep monthly cash flows, individual/corporate tax receipts, and agency outlays via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-monthly-flow) |
| 290 | `treasury_savings_bonds_pcs` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Savings Bonds Issues, Redemptions, and Maturities by Series (Piece Information by Series — savings_bonds_pcs) across Series E, EE, I, H, HH, and legacy series via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-savings-bonds-pcs) |
| 291 | `sec_posex_exhibit_amendments` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form POS EX post-effective exhibit-only amendments (Rule 462(d)) with CIK, company name, co-filing entities, SIC, business location, file number, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-posex-exhibit-amendments) |
| 292 | `sec_aw_amendment_withdrawals` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form AW registration & amendment withdrawal requests with CIK, SIC, company name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-aw-amendment-withdrawals) |
| 293 | `treasury_title_xii_advances` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Title XII Advances to State Unemployment Funds (outstanding advance balances, interest rates, draws, and interest accrued/paid) via the official Fiscal Data REST API v2. | [Open Actor](https://apify.com/murmuring_booth/treasury-title-xii-advances) |
| 294 | `sec_497j_fund_certifications` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 497J definitive prospectus & SAI certifications of no change with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-497j-fund-certifications) |
| 295 | `sec_40_24b2_fund_literature` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 40-24B2 investment company sales literature filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-40-24b2-fund-literature) |
| 296 | `treasury_slgs_muni_securities` | Financial & SEC Filings | \$2.00 | Extract live US Treasury State and Local Government Series (SLGS) municipal arbitrage & escrow securities statistics across Time and Demand Deposits, Certificates of Indebtedness, Notes, and Bonds via the official Fiscal Data REST API v2. | [Open Actor](https://apify.com/murmuring_booth/treasury-slgs-muni-securities) |
| 297 | `sec_ncsrs_semiannual_reports` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form N-CSRS mutual fund and ETF certified semi-annual shareholder reports with CIK, fund tickers, entity name, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-ncsrs-semiannual-reports) |
| 298 | `sec_1sa_rega_semiannuals` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form 1-SA & 1-SA/A Regulation A Tier 2 semiannual financial reports with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-1sa-rega-semiannuals) |
| 299 | `treasury_securities_redemptions` | Financial & SEC Filings | \$2.00 | Extract live US TreasuryDirect Electronic Securities Redemptions (counts and USD amounts across Marketable Bills, Notes, Bonds, TIPS, and Savings Bonds E, EE, and I) via the official US Treasury Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-securities-redemptions) |
| 300 | `sec_car_regcf_annuals` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form C-AR Regulation Crowdfunding startup annual financial reports with CIK, company name, co-filing entities, SIC code, file number, business location, filing URL, and financial XML/HTML summaries via official SEC EDGAR EFTS & Archives. | [Open Actor](https://apify.com/murmuring_booth/sec-car-regcf-annuals) |
| 301 | `sec_ta1_transfer_agents` | Financial & SEC Filings | \$3.00 | Extract live US SEC Form TA-1 & TA-1/A transfer agent registrations and amendments via official SEC EDGAR EFTS and Archives: CIK, company name, file number, business location, filing URL, and XML/HTML cover summaries. | [Open Actor](https://apify.com/murmuring_booth/sec-ta1-transfer-agents) |
| 302 | `treasury_securities_sales_term` | Financial & SEC Filings | \$2.00 | Extract live US TreasuryDirect Securities Sales by Term records (Bills, Notes, Bonds, TIPS, and Series EE & I savings bonds) with sold counts, dollar volumes, and certificate-of-indebtedness flags via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-securities-sales-term) |
| 303 | `treasury_dts_tax_transfers` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Daily Treasury Statement (DTS Table IV — Inter-Agency Tax Transfers) daily, month-to-date, and fiscal-year-to-date federal tax transfer flows via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-dts-tax-transfers) |
| 304 | `treasury_savings_bonds_mud` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Savings Bonds Matured Unredeemed Debt (savings_bonds_mud) monthly issued and unredeemed bond counts across Series E, EE, H, HH, SN, and legacy series via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-savings-bonds-mud) |
| 305 | `treasury_mts_agency_borrowing` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 6C — Federal Agency Borrowing Financed Through the Issue of Treasury Securities) net transactions and monthly account balances via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-agency-borrowing) |
| 306 | `treasury_mts_trust_investments` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 6D — Investments of Federal Government Accounts in Federal Securities) across trust fund balances, net transactions, and FYTD flows via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-trust-investments) |
| 307 | `treasury_mts_loan_financing` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 6E — Guaranteed and Direct Loan Financing Accounts) net transactions and monthly account balances via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-loan-financing) |
| 308 | `treasury_mts_trust_fund_impact` | Financial & SEC Filings | \$2.00 | Extract live US Treasury Monthly Treasury Statement (MTS Table 8 — Trust Fund Impact on Budget Results and Investment Holdings) monthly/FYTD receipts, outlays, and trust fund investment balances via the official Fiscal Data REST API v1. | [Open Actor](https://apify.com/murmuring_booth/treasury-mts-trust-fund-impact) |

---

## Development & Verification

```bash
# Syntax check all modules
npm run build

# Run full unit & MCP protocol test suite (zero dependencies)
npm test
```

## License

MIT © [murmuring_booth](https://apify.com/murmuring_booth)
