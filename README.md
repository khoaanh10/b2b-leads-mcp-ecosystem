# B2B Leads & Hard-Protocol Intelligence Ecosystem — 45 Pure-HTTP Apify Actors, MCP Server, Python SDK, n8n/Make/Clay & Google Sheets Add-on

[![Live Portal & 15 GTM Playbooks](https://img.shields.io/badge/Live_Portal-45_Tool_Docs_%26_15_Playbooks-38bdf8?style=for-the-badge)](https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/)
[![Apify Store 45 Actors](https://img.shields.io/badge/Apify_Store-45_Pure--HTTP_%26_Hard--Protocol_Actors-22c55e?style=for-the-badge)](https://apify.com/murmuring_booth)
[![26 Free Live Sample Packs](https://img.shields.io/badge/Free_Sample_Packs-26_Live_CSV_%26_JSON_Datasets-a855f7?style=for-the-badge)](./free-sample-packs/)

Open-source **MCP Server (`@murmuring-booth/b2b-leads-mcp`)**, **Python SDK/CLI (`apify-b2b-leads`)**, **34 n8n & Make.com Workflows** (`20 n8n` + `14 Make`), **10 Clay.com HTTP Column Configs**, **Google Sheets Custom Menu Add-on (`Code.gs`)**, and **26 Free Live Sample Packs** powered by **45 fast, pure-HTTP & Hard-Protocol Apify Store Actors** (`25 B2B Lead Actors` + `20 Quantitative Financial, Tender, Compliance & Entity-Graph APIs`) starting at **`$1.00–$4.00` per 1,000 results** — replacing `$200–$2,000/mo` B2B & financial data subscriptions.

- **Live Interactive Portal, Live Sample Explorer & 15 Deep B2B Playbooks:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/
- **Interactive MCP Config Generator:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/mcp-config-generator.html
- **B2B Lead ROI & Margin Calculator:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/roi-calculator.html
- **Full 45-Actor Apify Store Catalog:** https://apify.com/murmuring_booth

---

## What's Inside This Repository

| Folder | Description | Best For |
| :--- | :--- | :--- |
| [`mcp-server/`](./mcp-server/) | Zero-dependency Node.js/ESM MCP Server (`@murmuring-booth/b2b-leads-mcp`) exposing all **45 Actors + 2 discovery/cost tools** (`47` MCP tools) + `smithery.yaml` & `glama.json` | Claude Desktop, Cursor, Windsurf, Antigravity, AI Agents |
| [`python-sdk/`](./python-sdk/) | Installable Python Sync/Async SDK (`apify-b2b-leads`), CLI (`b2b-leads`), 45 typed methods, CSV/JSONL exporter & OpenAI/Anthropic/LangChain/CrewAI/FastMCP tool generators | Python engineers, quants & AI agent pipelines |
| [`automation-blueprints/n8n/`](./automation-blueprints/n8n/) | **20 ready-to-import n8n workflow JSONs** for B2B outbound, SEC quant alerts, global tender radars, CISO KEV triage & biotech grants | n8n automation builders & RevOps |
| [`automation-blueprints/make/`](./automation-blueprints/make/) | **14 ready-to-import Make.com blueprint JSONs** (`$1.00–$4.00/1k` Pay-Per-Event triggers) | Make.com agencies & ops teams |
| [`automation-blueprints/clay/`](./automation-blueprints/clay/) | **10 Clay.com HTTP API enrichment column configs** (`$1.50/1k` vs expensive Clay credits) | Clay outbound agencies |
| [`automation-blueprints/google-sheets/`](./automation-blueprints/google-sheets/) | 1-paste `Code.gs` Apps Script adding a **B2B Lead Suite** 12-action menu directly inside Google Sheets | Non-coder marketers, recruiters & founders |
| [`free-sample-packs/`](./free-sample-packs/) | **26 real, live-extracted CSV + JSON sample packs** (`582` verified records across B2B leads, SEC Form 4/13F/8-K/XBRL, ClinicalTrials.gov, USAspending, CMS Open Payments, FDIC banks, U.S. Treasury, World Bank & EU TED tenders, NVD/CISA KEV, NIH grants, Wikidata entity graphs, podcast sponsors & cross-market extensions) | Immediate data inspection & testing |
| [`docs/`](./docs/) | Static SEO Web Portal featuring **45 Actor documentation pages** (`docs/tools/`), **15 GTM playbooks**, live daily B2B signals feed, MCP Config Generator & ROI Calculator | Self-hostable docs & interactive exploration |

---

## 20 Quantitative Financial, Tender, Compliance & Entity-Graph APIs (Hard-Protocol Suite)

Pure-HTTP, primary-source API & XML protocol extractors built for hedge funds, quant research, GovTech bid intelligence, CISO/SOC triage, ESG/MedTech compliance, R&D grant sourcing, and corporate entity resolution. Every Actor runs synchronously at `https://api.apify.com/v2/acts/murmuring_booth~<slug>/run-sync-get-dataset-items`.

| # | Actor | Category | Price / 1k | Capabilities | Docs & Apify Store |
|---:|---|---|---:|---|---|
| 26 | `sec-form4-insider-trading` | Financial & SEC Filings | `$3.00` | Real-time SEC EDGAR Form 4 XML Table I & II parser: insider buys/sells, prices, USD values, post-trade holdings & Rule `10b5-1` flags | [Docs](./docs/tools/sec-form4-insider-trading.html) · [Apify](https://apify.com/murmuring_booth/sec-form4-insider-trading) |
| 27 | `sec-13f-hedge-fund-holdings` | Financial & SEC Filings | `$3.50` | SEC Form `13F-HR` / `13F-HR/A` institutional holdings with automatic `X0202+` USD normalization, CUSIPs, Put/Call & voting authority | [Docs](./docs/tools/sec-13f-hedge-fund-holdings.html) · [Apify](https://apify.com/murmuring_booth/sec-13f-hedge-fund-holdings) |
| 28 | `sec-8k-material-events` | Financial & SEC Filings | `$3.00` | SEC Form `8-K` material events: M&A deals (`1.01`/`2.01`), cyber incidents (`1.05`), exec changes (`5.02`) & clean filing snippets | [Docs](./docs/tools/sec-8k-material-events.html) · [Apify](https://apify.com/murmuring_booth/sec-8k-material-events) |
| 29 | `worldbank-procurement-tenders` | Compliance & GovTech | `$2.00` | Live World Bank tenders, RFPs, expressions of interest & contract awards across 431,000+ notices with buyer emails, budgets & winners | [Docs](./docs/tools/worldbank-procurement-tenders.html) · [Apify](https://apify.com/murmuring_booth/worldbank-procurement-tenders) |
| 30 | `eu-ted-public-tenders` | Compliance & GovTech | `$2.50` | Official EU TED API v3 public procurement tenders & awards with multilingual normalization, CPV codes, buyer emails & deadlines | [Docs](./docs/tools/eu-ted-public-tenders.html) · [Apify](https://apify.com/murmuring_booth/eu-ted-public-tenders) |
| 31 | `nvd-cisa-kev-vuln-intel` | B2B Enrichment & Security | `$2.50` | Tri-source defensive feed uniting NIST NVD CVE 2.0 CVSS/CWE/CPE, CISA KEV remediation deadlines & ransomware flags + FIRST.org EPSS | [Docs](./docs/tools/nvd-cisa-kev-vuln-intel.html) · [Apify](https://apify.com/murmuring_booth/nvd-cisa-kev-vuln-intel) |
| 32 | `crossref-grant-funded-labs` | Developer & Research | `$2.20` | Crossref grant-funded R&D labs, Principal Investigators, ORCID URLs, grant award numbers, funder DOIs & institutional affiliations | [Docs](./docs/tools/crossref-grant-funded-labs.html) · [Apify](https://apify.com/murmuring_booth/crossref-grant-funded-labs) |
| 33 | `wikidata-company-entity-graph` | B2B Enrichment & Security | `$2.50` | Batched Wikidata SPARQL corporate entity graph resolving LEI, SEC CIK, ISIN, tickers, parent/subsidiary trees, HQ & websites | [Docs](./docs/tools/wikidata-company-entity-graph.html) · [Apify](https://apify.com/murmuring_booth/wikidata-company-entity-graph) |
| 34 | `apple-podcasts-episode-sponsors` | Creators & Media | `$2.50` | Extracts podcast episode sponsors, clean advertiser domains, promo codes, 1-hop resolved tracking URLs & host emails from RSS XML | [Docs](./docs/tools/apple-podcasts-episode-sponsors.html) · [Apify](https://apify.com/murmuring_booth/apple-podcasts-episode-sponsors) |
| 35 | `chrome-firefox-addon-cross-market` | App Store & Mobile | `$2.00` | Mozilla AMO v5 Firefox Add-ons intel with Chrome Web Store cross-market checks, Micro-PE staleness/permission flags & dev leads | [Docs](./docs/tools/chrome-firefox-addon-cross-market.html) · [Apify](https://apify.com/murmuring_booth/chrome-firefox-addon-cross-market) |
| 36 | `nih-reporter-biotech-grants` | Developer & Research | `$3.00` | Official NIH RePORTER v2 funded biotech labs, Principal Investigators, SBIR/STTR small-business awards (`R41`–`R44`) & USD amounts | [Docs](./docs/tools/nih-reporter-biotech-grants.html) · [Apify](https://apify.com/murmuring_booth/nih-reporter-biotech-grants) |
| 37 | `federal-register-reg-intel` | Compliance & GovTech | `$2.00` | US Federal Register Final Rules, Proposed Rules, Executive Orders, CFR citations, dockets, RINs & public comment deadline countdowns | [Docs](./docs/tools/federal-register-reg-intel.html) · [Apify](https://apify.com/murmuring_booth/federal-register-reg-intel) |
| 38 | `epa-echo-compliance-intel` | Compliance & GovTech | `$2.50` | US EPA ECHO Clean Water Act facility violations, significant noncompliance flags, enforcement actions, penalties & SIC/NAICS geolocation | [Docs](./docs/tools/epa-echo-compliance-intel.html) · [Apify](https://apify.com/murmuring_booth/epa-echo-compliance-intel) |
| 39 | `openfda-maude-device-events` | Compliance & GovTech | `$2.50` | Official OpenFDA MAUDE medical device malfunctions, injuries & deaths with manufacturer resolution, product codes & clinical narratives | [Docs](./docs/tools/openfda-maude-device-events.html) · [Apify](https://apify.com/murmuring_booth/openfda-maude-device-events) |
| 40 | `clinicaltrials-gov-biotech` | Compliance & GovTech | `$4.00` | Official ClinicalTrials.gov v2 biotech trials, drug interventions, lead sponsors, enrollment counts, phase filters, PI contacts & site countries | [Docs](./docs/tools/clinicaltrials-gov-biotech.html) · [Apify](https://apify.com/murmuring_booth/clinicaltrials-gov-biotech) |
| 41 | `sec-xbrl-financial-facts` | Financial & SEC Filings | `$3.00` | Normalized SEC EDGAR XBRL `10-K`/`10-Q` financials (`us-gaap`/`ifrs-full`/`dei`): revenue, net income, EPS, assets, cash & restatement deduplication | [Docs](./docs/tools/sec-xbrl-financial-facts.html) · [Apify](https://apify.com/murmuring_booth/sec-xbrl-financial-facts) |
| 42 | `usaspending-gov-contracts` | Compliance & GovTech | `$3.00` | USAspending.gov v2 federal contracts, prime recipients, exact obligation USD amounts, NAICS codes, awarding agencies & performance locations | [Docs](./docs/tools/usaspending-gov-contracts.html) · [Apify](https://apify.com/murmuring_booth/usaspending-gov-contracts) |
| 43 | `cms-open-payments-pharma` | Compliance & GovTech | `$3.00` | Official CMS Sunshine Act DKAN payments to physicians & teaching hospitals: NPI, specialty, pharma/MedTech payer, drug/NDC & USD amounts | [Docs](./docs/tools/cms-open-payments-pharma.html) · [Apify](https://apify.com/murmuring_booth/cms-open-payments-pharma) |
| 44 | `fdic-bank-financials` | Financial & SEC Filings | `$2.00` | Official FDIC BankFind Suite `institutions`, quarterly Call Report `financials` & `failures`: USD assets, deposits, equity, ROA/ROE & charters | [Docs](./docs/tools/fdic-bank-financials.html) · [Apify](https://apify.com/murmuring_booth/fdic-bank-financials) |
| 45 | `treasury-fiscal-debt` | Financial & SEC Filings | `$2.00` | Official Treasury Fiscal Data `debt_to_penny`, `avg_interest_rates`, `auctions_query` (CUSIPs/yields/bid-to-cover) & `mts_table_1` cashflows | [Docs](./docs/tools/treasury-fiscal-debt.html) · [Apify](https://apify.com/murmuring_booth/treasury-fiscal-debt) |

---

## 25 Pure-HTTP B2B Lead Generation & Enrichment Actors

| # | Actor | Category | Price / 1k | Capabilities | Docs & Apify Store |
|---:|---|---|---:|---|---|
| 1 | `unified-ats-jobs-scraper` | Hiring & Jobs | `$1.50` | Greenhouse, Lever & Ashby career boards jobs, salaries, departments & remote flags | [Docs](./docs/tools/unified-ats-jobs-scraper.html) · [Apify](https://apify.com/murmuring_booth/unified-ats-jobs-scraper) |
| 2 | `shopify-leads-catalog` | Ecommerce & Catalogs | `$1.80` | Shopify SKU catalogs + verified store contact emails, socials & marketing tech stack | [Docs](./docs/tools/shopify-leads-catalog.html) · [Apify](https://apify.com/murmuring_booth/shopify-leads-catalog) |
| 3 | `appstore-aso-reviews` | App Store & Mobile | `$1.00` | Apple App Store ASO metadata & multi-country customer reviews + churn-pain flags | [Docs](./docs/tools/appstore-aso-reviews.html) · [Apify](https://apify.com/murmuring_booth/appstore-aso-reviews) |
| 4 | `google-play-reviews-intel` | App Store & Mobile | `$1.00` | Google Play app metrics, developer contact emails/websites & paginated reviews | [Docs](./docs/tools/google-play-reviews-intel.html) · [Apify](https://apify.com/murmuring_booth/google-play-reviews-intel) |
| 5 | `substack-creator-leads` | Creators & Media | `$2.00` | Substack newsletter discovery, creator socials, contact emails & archive posts | [Docs](./docs/tools/substack-creator-leads.html) · [Apify](https://apify.com/murmuring_booth/substack-creator-leads) |
| 6 | `sec-form-d-startup-leads` | Startups & Funding | `$2.50` | Official SEC EDGAR Form D funded US startups, capital raised, phone & executive names | [Docs](./docs/tools/sec-form-d-startup-leads.html) · [Apify](https://apify.com/murmuring_booth/sec-form-d-startup-leads) |
| 7 | `yc-startup-founder-leads` | Startups & Funding | `$2.00` | Y Combinator startups by batch with founder LinkedIn/X profiles & hiring signals | [Docs](./docs/tools/yc-startup-founder-leads.html) · [Apify](https://apify.com/murmuring_booth/yc-startup-founder-leads) |
| 8 | `domain-contact-tech-leads` | B2B Enrichment & Security | `$1.50` | B2B domain email, phone, social links & 35+ SaaS/CMS/payment tech stack detection | [Docs](./docs/tools/domain-contact-tech-leads.html) · [Apify](https://apify.com/murmuring_booth/domain-contact-tech-leads) |
| 9 | `chrome-webstore-intel` | App Store & Mobile | `$1.50` | Chrome Web Store extension analytics, publisher emails & staleness deal-sourcing flags | [Docs](./docs/tools/chrome-webstore-intel.html) · [Apify](https://apify.com/murmuring_booth/chrome-webstore-intel) |
| 10 | `clinical-trials-sponsor-leads` | Compliance & GovTech | `$2.50` | Official ClinicalTrials.gov v2 recruiting pharma/biotech sponsors & PI contacts | [Docs](./docs/tools/clinical-trials-sponsor-leads.html) · [Apify](https://apify.com/murmuring_booth/clinical-trials-sponsor-leads) |
| 11 | `podcast-host-email-leads` | Creators & Media | `$2.00` | Apple Podcasts + RSS XML direct host `<itunes:email>` & active show filter | [Docs](./docs/tools/podcast-host-email-leads.html) · [Apify](https://apify.com/murmuring_booth/podcast-host-email-leads) |
| 12 | `woocommerce-leads-catalog` | Ecommerce & Catalogs | `$1.80` | WooCommerce Store API catalog + emails, socials & WordPress plugin stack | [Docs](./docs/tools/woocommerce-leads-catalog.html) · [Apify](https://apify.com/murmuring_booth/woocommerce-leads-catalog) |
| 13 | `google-news-pr-monitor` | Creators & Media | `$1.00` | Multi-country Google News RSS PR, brand & competitor monitoring | [Docs](./docs/tools/google-news-pr-monitor.html) · [Apify](https://apify.com/murmuring_booth/google-news-pr-monitor) |
| 14 | `remote-jobs-mega-feed` | Hiring & Jobs | `$1.20` | Unified remote jobs aggregator (Remotive, Arbeitnow, Jobicy, Himalayas) | [Docs](./docs/tools/remote-jobs-mega-feed.html) · [Apify](https://apify.com/murmuring_booth/remote-jobs-mega-feed) |
| 15 | `domain-whois-dns-security` | B2B Enrichment & Security | `$1.50` | ICANN RDAP + Google DoH MX/SPF/DMARC email security risk audit (MSP leads) | [Docs](./docs/tools/domain-whois-dns-security.html) · [Apify](https://apify.com/murmuring_booth/domain-whois-dns-security) |
| 16 | `hn-hiring-launch-leads` | Startups & Funding | `$1.80` | Hacker News Who-Is-Hiring founder emails & Show HN startup launches | [Docs](./docs/tools/hn-hiring-launch-leads.html) · [Apify](https://apify.com/murmuring_booth/hn-hiring-launch-leads) |
| 17 | `us-federal-contract-leads` | Compliance & GovTech | `$2.50` | Official USAspending.gov US Federal Government contract winners & UEIs | [Docs](./docs/tools/us-federal-contract-leads.html) · [Apify](https://apify.com/murmuring_booth/us-federal-contract-leads) |
| 18 | `youtube-video-intel-api` | Creators & Media | `$1.20` | YouTube video metadata, caption languages, sponsor links & creator emails | [Docs](./docs/tools/youtube-video-intel-api.html) · [Apify](https://apify.com/murmuring_booth/youtube-video-intel-api) |
| 19 | `openfda-recalls-intel` | Compliance & GovTech | `$2.20` | Official OpenFDA drug, medical device & food recalls compliance feed | [Docs](./docs/tools/openfda-recalls-intel.html) · [Apify](https://apify.com/murmuring_booth/openfda-recalls-intel) |
| 20 | `devtools-maintainer-leads` | Developer & Research | `$2.00` | npm, PyPI & Docker Hub open-source package maintainer emails & repos | [Docs](./docs/tools/devtools-maintainer-leads.html) · [Apify](https://apify.com/murmuring_booth/devtools-maintainer-leads) |
| 21 | `arxiv-openalex-researchers` | Developer & Research | `$2.00` | OpenAlex & ArXiv AI/Biotech papers, authors, ORCID & R&D institutions | [Docs](./docs/tools/arxiv-openalex-researchers.html) · [Apify](https://apify.com/murmuring_booth/arxiv-openalex-researchers) |
| 22 | `dexscreener-token-intel` | Web3 & Social | `$1.50` | DexScreener new crypto tokens, liquidity, volume & Website/X/Telegram/Discord links | [Docs](./docs/tools/dexscreener-token-intel.html) · [Apify](https://apify.com/murmuring_booth/dexscreener-token-intel) |
| 23 | `mastodon-fediverse-leads` | Web3 & Social | `$1.20` | Mastodon hashtag monitor & creator verified `rel=me` websites | [Docs](./docs/tools/mastodon-fediverse-leads.html) · [Apify](https://apify.com/murmuring_booth/mastodon-fediverse-leads) |
| 24 | `sitemap-jsonld-extractor` | Ecommerce & Catalogs | `$1.40` | Universal `robots.txt`/`sitemap.xml` & Schema.org JSON-LD product/article extractor | [Docs](./docs/tools/sitemap-jsonld-extractor.html) · [Apify](https://apify.com/murmuring_booth/sitemap-jsonld-extractor) |
| 25 | `devto-author-sponsor-leads` | Developer & Research | `$1.50` | Dev.to top technical writers with GitHub, Twitter/X & website links | [Docs](./docs/tools/devto-author-sponsor-leads.html) · [Apify](https://apify.com/murmuring_booth/devto-author-sponsor-leads) |

---

## 26 Free Live Sample Packs (`./free-sample-packs/`)

Inspect **582 live-extracted, verified CSV + JSON records** right inside the repo before spending a single Apify credit:

| # | Sample Pack Folder | Rows | Source Actor | Formats |
|---:|---|---:|---|---|
| 01 | [`01-newly-funded-us-startups-sec-form-d`](./free-sample-packs/01-newly-funded-us-startups-sec-form-d/) | 15 | `sec-form-d-startup-leads` | CSV + JSON |
| 02 | [`02-shopify-store-leads-and-tech-stack`](./free-sample-packs/02-shopify-store-leads-and-tech-stack/) | 30 | `shopify-leads-catalog` | CSV + JSON |
| 03 | [`03-woocommerce-store-leads-and-plugins`](./free-sample-packs/03-woocommerce-store-leads-and-plugins/) | 20 | `woocommerce-leads-catalog` | CSV + JSON |
| 04 | [`04-active-podcast-hosts-direct-emails`](./free-sample-packs/04-active-podcast-hosts-direct-emails/) | 20 | `podcast-host-email-leads` | CSV + JSON |
| 05 | [`05-msp-domain-dmarc-spf-security-audit`](./free-sample-packs/05-msp-domain-dmarc-spf-security-audit/) | 12 | `domain-whois-dns-security` | CSV + JSON |
| 06 | [`06-yc-startups-founders-and-hiring`](./free-sample-packs/06-yc-startups-founders-and-hiring/) | 15 | `yc-startup-founder-leads` | CSV + JSON |
| 07 | [`07-stale-chrome-extensions-micro-pe`](./free-sample-packs/07-stale-chrome-extensions-micro-pe/) | 24 | `chrome-webstore-intel` | CSV + JSON |
| 08 | [`08-us-federal-contract-winners-govcon`](./free-sample-packs/08-us-federal-contract-winners-govcon/) | 25 | `us-federal-contract-leads` | CSV + JSON |
| 09 | [`09-biotech-clinical-trials-pi-contacts`](./free-sample-packs/09-biotech-clinical-trials-pi-contacts/) | 20 | `clinical-trials-sponsor-leads` | CSV + JSON |
| 10 | [`10-b2b-hiring-signals-ats-and-hn`](./free-sample-packs/10-b2b-hiring-signals-ats-and-hn/) | 45 | `unified-ats-jobs-scraper` | CSV + JSON |
| 11 | [`11-sec-form4-insider-trading`](./free-sample-packs/11-sec-form4-insider-trading/) | 20 | `sec-form4-insider-trading` | CSV + JSON |
| 12 | [`12-sec-13f-hedge-fund-holdings`](./free-sample-packs/12-sec-13f-hedge-fund-holdings/) | 36 | `sec-13f-hedge-fund-holdings` | CSV + JSON |
| 13 | [`13-sec-8k-material-events`](./free-sample-packs/13-sec-8k-material-events/) | 20 | `sec-8k-material-events` | CSV + JSON |
| 14 | [`14-worldbank-procurement-tenders`](./free-sample-packs/14-worldbank-procurement-tenders/) | 20 | `worldbank-procurement-tenders` | CSV + JSON |
| 15 | [`15-eu-ted-public-tenders`](./free-sample-packs/15-eu-ted-public-tenders/) | 20 | `eu-ted-public-tenders` | CSV + JSON |
| 16 | [`16-nvd-cisa-kev-vuln-intel`](./free-sample-packs/16-nvd-cisa-kev-vuln-intel/) | 20 | `nvd-cisa-kev-vuln-intel` | CSV + JSON |
| 17 | [`17-nih-reporter-biotech-grants`](./free-sample-packs/17-nih-reporter-biotech-grants/) | 20 | `nih-reporter-biotech-grants` | CSV + JSON |
| 18 | [`18-wikidata-company-entity-graph`](./free-sample-packs/18-wikidata-company-entity-graph/) | 20 | `wikidata-company-entity-graph` | CSV + JSON |
| 19 | [`19-apple-podcasts-episode-sponsors`](./free-sample-packs/19-apple-podcasts-episode-sponsors/) | 30 | `apple-podcasts-episode-sponsors` | CSV + JSON |
| 20 | [`20-chrome-firefox-addon-cross-market`](./free-sample-packs/20-chrome-firefox-addon-cross-market/) | 30 | `chrome-firefox-addon-cross-market` | CSV + JSON |
| 21 | [`21-clinicaltrials-gov-biotech`](./free-sample-packs/21-clinicaltrials-gov-biotech/) | 20 | `clinicaltrials-gov-biotech` | CSV + JSON |
| 22 | [`22-sec-xbrl-financial-facts`](./free-sample-packs/22-sec-xbrl-financial-facts/) | 20 | `sec-xbrl-financial-facts` | CSV + JSON |
| 23 | [`23-usaspending-gov-contracts`](./free-sample-packs/23-usaspending-gov-contracts/) | 20 | `usaspending-gov-contracts` | CSV + JSON |
| 24 | [`24-cms-open-payments-pharma`](./free-sample-packs/24-cms-open-payments-pharma/) | 20 | `cms-open-payments-pharma` | CSV + JSON |
| 25 | [`25-fdic-bank-financials`](./free-sample-packs/25-fdic-bank-financials/) | 20 | `fdic-bank-financials` | CSV + JSON |
| 26 | [`26-treasury-fiscal-debt`](./free-sample-packs/26-treasury-fiscal-debt/) | 20 | `treasury-fiscal-debt` | CSV + JSON |

---

## Quick Start (MCP Server for Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "b2b-leads-mcp": {
      "command": "node",
      "args": ["./mcp-server/bin/cli.js"],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN"
      }
    }
  }
}
```

Get your free Apify API token (includes `$5/mo` free usage to test all 45 Actors immediately) at [console.apify.com](https://console.apify.com) and explore the live catalog at [apify.com/murmuring_booth](https://apify.com/murmuring_booth).
