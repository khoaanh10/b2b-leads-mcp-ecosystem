# Turnkey Automation Blueprint Library (`murmuring_booth` Apify Store)

A production-ready RevOps & No-Code Automation Blueprint Library wired to **`murmuring_booth`**'s 108 commercial Pay-Per-Event Apify Store Actors:

- **Storefront:** [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
- **Universal Sync Endpoint Pattern:**
  `https://api.apify.com/v2/acts/murmuring_booth~<actor-name>/run-sync-get-dataset-items?token=<APIFY_TOKEN>`

---

## What's Inside

| Platform | Count | Location | Quick Start |
| :--- | :--- | :--- | :--- |
| **n8n Workflows** | 53 ready-to-import JSONs | [`n8n/`](./n8n/) | Import JSON -> Set `APIFY_API_TOKEN` env var -> Activate |
| **Make.com Blueprints** | 46 ready-to-import JSONs | [`make/`](./make/) | Create Scenario -> Import Blueprint -> Set `APIFY_API_TOKEN` |
| **Clay.com HTTP API Pack** | 10 configs + Playbook | [`clay/`](./clay/) | Follow [`CLAY_HTTP_COLUMNS_PLAYBOOK.md`](./clay/CLAY_HTTP_COLUMNS_PLAYBOOK.md) (5–10x cheaper than Clay credits) |
| **Google Sheets Add-On** | 12-action Custom Menu | [`google-sheets/`](./google-sheets/) | Paste [`Code.gs`](./google-sheets/Code.gs) in Apps Script -> Reload Sheet |

---

## 1. n8n Workflows (53 Ready-to-Import Blueprints)

| # | Workflow File | Apify Actor(s) Wired | Use Case |
| :--- | :--- | :--- | :--- |
| 01 | [`01-sec-form-d-to-domain-enricher-outbound.json`](./n8n/01-sec-form-d-to-domain-enricher-outbound.json) | `sec-form-d-startup-leads`, `domain-contact-tech-leads` | Daily SEC Form D funded startups (>= \$1M) enriched with corporate emails & tech stack |
| 02 | [`02-yc-founders-hiring-outbound.json`](./n8n/02-yc-founders-hiring-outbound.json) | `yc-startup-founder-leads` | Weekly actively hiring YC B2B startups + founder LinkedIn/X routed to Sheets & sequencer |
| 03 | [`03-shopify-woocommerce-pixel-gap-prospecting.json`](./n8n/03-shopify-woocommerce-pixel-gap-prospecting.json) | `shopify-leads-catalog`, `woocommerce-leads-catalog` | Parallel Shopify + WooCommerce audit flagging missing Klaviyo/TikTok/Meta pixels |
| 04 | [`04-podcast-host-direct-email-pr-engine.json`](./n8n/04-podcast-host-direct-email-pr-engine.json) | `podcast-host-email-leads` | Verified `<itunes:email>` podcast host sourcing for automated PR guest pitching |
| 05 | [`05-msp-dmarc-spf-security-lead-scanner.json`](./n8n/05-msp-dmarc-spf-security-lead-scanner.json) | `domain-whois-dns-security` | RDAP + Google DoH audit flagging missing DMARC/SPF for MSP cybersecurity sales |
| 06 | [`06-hiring-signal-ats-hn-remote-trigger.json`](./n8n/06-hiring-signal-ats-hn-remote-trigger.json) | `unified-ats-jobs-scraper`, `hn-hiring-launch-leads`, `remote-jobs-mega-feed` | 3-source hiring-intent stream merging ATS career boards, HN Who-Is-Hiring & Remote feeds |
| 07 | [`07-us-federal-contract-govcon-winners.json`](./n8n/07-us-federal-contract-govcon-winners.json) | `us-federal-contract-leads` | Daily USAspending.gov >= \$250K federal contract winners routed to Sheets & Slack |
| 08 | [`08-clinical-trials-biotech-pi-prospecting.json`](./n8n/08-clinical-trials-biotech-pi-prospecting.json) | `clinical-trials-sponsor-leads` | Recruiting industry-sponsored ClinicalTrials.gov v2 studies with sponsor & PI contacts |
| 09 | [`09-chrome-extension-micro-pe-deal-sourcer.json`](./n8n/09-chrome-extension-micro-pe-deal-sourcer.json) | `chrome-webstore-intel` | Stale Chrome extensions (>=10k users, untouched >180 days) with publisher emails for Micro-PE |
| 10 | [`10-appstore-playstore-1star-churn-monitor.json`](./n8n/10-appstore-playstore-1star-churn-monitor.json) | `appstore-aso-reviews`, `google-play-reviews-intel` | Parallel iOS & Android 1–2 star churn review monitor alerting Slack & Sheets |
| 11 | [`11-openfda-recall-compliance-alert.json`](./n8n/11-openfda-recall-compliance-alert.json) | `openfda-recalls-intel` | Daily OpenFDA Class I drug/device/food recall compliance alert pipeline |
| 12 | [`12-devtools-oss-maintainer-outreach.json`](./n8n/12-devtools-oss-maintainer-outreach.json) | `devtools-maintainer-leads` | npm, PyPI & Docker Hub open-source maintainer email sourcing for DevRel & sponsorships |
| 13 | [`13-sec-form4-8k-13f-quant-event-alerts.json`](./n8n/13-sec-form4-8k-13f-quant-event-alerts.json) | `sec-form4-insider-trading`, `sec-8k-material-events`, `sec-13f-hedge-fund-holdings` | 3-feed SEC EDGAR quant stream combining insider buys/sells, 8-K M&A/cyber events & 13F whale positions |
| 14 | [`14-worldbank-eu-ted-global-tender-radar.json`](./n8n/14-worldbank-eu-ted-global-tender-radar.json) | `worldbank-procurement-tenders`, `eu-ted-public-tenders` | Parallel World Bank & EU TED procurement radar normalizing buyer emails & budgets |
| 15 | [`15-nvd-cisa-kev-epss-ciso-alert.json`](./n8n/15-nvd-cisa-kev-epss-ciso-alert.json) | `nvd-cisa-kev-vuln-intel` | NVD CVE 2.0 + CISA KEV remediation deadlines + EPSS exploit probability CISO alerts |
| 16 | [`16-nih-crossref-biotech-lab-outbound.json`](./n8n/16-nih-crossref-biotech-lab-outbound.json) | `nih-reporter-biotech-grants`, `crossref-grant-funded-labs` | Grant-funded biotech lab & PI outbound fusing NIH RePORTER awards & Crossref papers |
| 17 | [`17-apple-podcasts-sponsor-adtech-prospecting.json`](./n8n/17-apple-podcasts-sponsor-adtech-prospecting.json) | `apple-podcasts-episode-sponsors` | Extracts active podcast sponsor domains, promo codes & landing URLs for Ad-Tech sales |
| 18 | [`18-cross-market-extension-micro-pe-sourcer.json`](./n8n/18-cross-market-extension-micro-pe-sourcer.json) | `chrome-firefox-addon-cross-market` | Stale high-traffic Firefox + Chrome cross-market browser extensions for Micro-PE deal sourcing |
| 19 | [`19-clinicaltrials-openpayments-biotech-kol.json`](./n8n/19-clinicaltrials-openpayments-biotech-kol.json) | `clinicaltrials-gov-biotech`, `cms-open-payments-pharma` | Recruiting Phase 2/3 ClinicalTrials.gov biotech trials fused with CMS Open Payments Sunshine Act KOL spend |
| 20 | [`20-usaspending-fdic-treasury-macro-radar.json`](./n8n/20-usaspending-fdic-treasury-macro-radar.json) | `usaspending-gov-contracts`, `fdic-bank-financials`, `treasury-fiscal-debt` | 3-feed federal & macro radar combining USAspending contracts, FDIC bank balance sheets & Treasury debt |
| 21 | [`21-sec-form-d-gleif-investor-radar.json`](./n8n/21-sec-form-d-gleif-investor-radar.json) | `sec-form-d-reg-d-offerings`, `gleif-corporate-lei-graph` | Combines SEC EDGAR Form D/A Reg D private placement offerings (\$1M+) with GLEIF corporate LEI & parent ownership graph |
| 22 | [`22-openfda-cpsc-recall-compliance-alert.json`](./n8n/22-openfda-cpsc-recall-compliance-alert.json) | `openfda-fda-recalls-events`, `cpsc-product-recalls` | Dual-agency product safety compliance feed merging OpenFDA Class I drug/device/food recalls & US CPSC SaferProducts recalls |
| 23 | [`23-defillama-yields-arxiv-quant-feed.json`](./n8n/23-defillama-yields-arxiv-quant-feed.json) | `defillama-yields-tvl-intel`, `arxiv-ai-research-preprints` | Quant & crypto research feed uniting DefiLlama \$1M+ TVL yield pools (>=5% APY) with fresh arXiv AI & quant preprints |
| 24 | [`24-sec-s1-ipo-huggingface-ai-tracker.json`](./n8n/24-sec-s1-ipo-huggingface-ai-tracker.json) | `sec-s1-ipo-filings`, `huggingface-models-spaces-intel` | Combines SEC EDGAR S-1/F-1/424B4 IPO registration filings with trending HuggingFace Hub AI models (50+ likes) into Sheets & Slack |
| 25 | [`25-openfda-faers-drugs-safety-monitor.json`](./n8n/25-openfda-faers-drugs-safety-monitor.json) | `openfda-drugs-approvals-nda`, `openfda-faers-drug-events` | Daily pharmacovigilance & pharma BD pipeline unifying FDA Drugs@FDA NDA approvals with serious FAERS adverse event reports |
| 26 | [`26-npm-maintainer-leads-devrel-outreach.json`](./n8n/26-npm-maintainer-leads-devrel-outreach.json) | `npm-registry-maintainer-leads` | Weekly npm Registry Search v1 scan extracting verified non-noreply maintainer emails, downloads & GitHub repos for DevRel outreach |
| 27 | [`27-sec-10k-earnings-pubchem-rd-monitor.json`](./n8n/27-sec-10k-earnings-pubchem-rd-monitor.json) | `sec-10k-10q-filings`, `pubchem-pharma-compounds` | Daily earnings & pharma R&D monitor uniting SEC EDGAR 10-K/10-Q/20-F filings with NIH PubChem compound descriptors |
| 28 | [`28-sec-13d-activist-stake-radar.json`](./n8n/28-sec-13d-activist-stake-radar.json) | `sec-13d-activist-holdings` | Daily SEC EDGAR Schedule 13D/13G activist ownership radar (>=5% stakes, CUSIP & Item 4 purpose) routed to Sheets & Slack |
| 29 | [`29-crates-io-ror-enterprise-enrichment.json`](./n8n/29-crates-io-ror-enterprise-enrichment.json) | `crates-io-rust-ecosystem`, `ror-research-org-graph` | Weekly Rust Crates.io maintainer leads & Research Organization Registry (ROR) v2 enterprise entity-graph enrichment |
| 30 | [`30-sec-def14a-proxy-merger-tracker.json`](./n8n/30-sec-def14a-proxy-merger-tracker.json) | `sec-def14a-proxy-comp` | Daily SEC EDGAR DEF 14A executive compensation, DEFM14A merger vote & DFAN14A contested activist proxy tracker to Sheets & Slack |
| 31 | [`31-dockerhub-nuget-devtool-cve-radar.json`](./n8n/31-dockerhub-nuget-devtool-cve-radar.json) | `dockerhub-container-intel`, `nuget-dotnet-packages` | Weekly Docker Hub container adoption velocity + NuGet .NET package downloads, owners & CVE vulnerability radar |
| 32 | [`32-nhtsa-recall-alerts-insurance.json`](./n8n/32-nhtsa-recall-alerts-insurance.json) | `nhtsa-vehicle-recalls` | Daily US DOT NHTSA vehicle safety recalls & owner ODI complaints hazard-scoring feed for insurtech & fleet underwriting |
| 33 | [`33-wikimedia-attention-quant-signal.json`](./n8n/33-wikimedia-attention-quant-signal.json) | `wikimedia-brand-attention` | Daily UTC Wikimedia REST v1 7d-vs-7d Wikipedia pageview momentum & Wikidata QID quant attention signal feed |
| 34 | [`34-pypi-ai-sdk-growth-tracker.json`](./n8n/34-pypi-ai-sdk-growth-tracker.json) | `pypistats-python-downloads` | Weekly PyPI JSON & PyPIStats REST API Python AI/data SDK download velocity, `requiresPython` floors, licenses & author emails tracker |
| 35 | [`35-defillama-tvl-nasa-eonet-monitor.json`](./n8n/35-defillama-tvl-nasa-eonet-monitor.json) | `defillama-protocols-tvl`, `nasa-eonet-natural-hazards` | Parallel DefiLlama protocol TVL, 1d/7d flows & audit tracker + live NASA EONET v3 wildfires, cyclones & volcanoes macro risk feed |
| 36 | [`36-dexscreener-liquidity-momentum-radar.json`](./n8n/36-dexscreener-liquidity-momentum-radar.json) | `dexscreener-token-pools` | Every-4h DexScreener boosted token & DEX pool liquidity, 1h/24h volume, and buy/sell pressure momentum radar to Sheets & Slack |
| 37 | [`37-hn-hiring-yc-imf-macro-tracker.json`](./n8n/37-hn-hiring-yc-imf-macro-tracker.json) | `hackernews-yc-hiring-launches`, `imf-weo-macro-forecasts` | Parallel Hacker News Who's Hiring / Show HN startup lead stream + IMF World Economic Outlook (WEO) country GDP & inflation forecasts tracker |
| 38 | [`38-sec-form-c-startup-raise-outreach.json`](./n8n/38-sec-form-c-startup-raise-outreach.json) | `sec-form-c-crowdfunding` | Daily SEC EDGAR Form C / C-A / C-U / C-AR Reg CF startup crowdfunding raises, financials, websites, portals & CEO signers outbound tracker |
| 39 | [`39-fda-510k-medtech-geckoterminal-alerts.json`](./n8n/39-fda-510k-medtech-geckoterminal-alerts.json) | `openfda-device-510k`, `geckoterminal-dex-pools` | Parallel US FDA 510(k) medical device clearances feed + multi-chain GeckoTerminal v2 trending DEX liquidity pool alerts to Sheets & Slack |
| 40 | [`40-kraken-vwap-spread-crypto-desk.json`](./n8n/40-kraken-vwap-spread-crypto-desk.json) | `kraken-spot-markets` | Hourly Kraken Pro spot orderbook spreads (`spreadBps`), 24h VWAP divergence, quote volume & trade count crypto desk monitor to Sheets & Slack |
| 41 | [`41-orcid-biotech-kol-zenodo-radar.json`](./n8n/41-orcid-biotech-kol-zenodo-radar.json) | `orcid-research-scholars`, `zenodo-open-research` | Daily parallel ORCID Public API v3.0 Principal Investigators feed + CERN Zenodo open AI datasets, software & DOIs radar to Sheets & Slack |
| 42 | [`42-deps-dev-openssf-supply-chain-audit.json`](./n8n/42-deps-dev-openssf-supply-chain-audit.json) | `deps-dev-openssf-intel` | Daily Google `deps.dev` v3 PyPI + npm OpenSSF Scorecard, SLSA provenance, dependency count & advisory supply-chain risk audit to Sheets & Slack |
| 43 | [`43-nws-aviation-weather-logistics-ops.json`](./n8n/43-nws-aviation-weather-logistics-ops.json) | `nws-active-weather-alerts`, `aviationweather-metar-ops` | Hourly parallel NOAA NWS active severe weather alerts + Aviation Weather Center airport METAR flight categories (`VFR`/`MVFR`/`IFR`/`LIFR`) ops radar to Sheets & Slack |
| 44 | [`44-coinbase-spot-fda-recalls-digest.json`](./n8n/44-coinbase-spot-fda-recalls-digest.json) | `coinbase-spot-market`, `openfda-food-enforcement` | Daily parallel Coinbase Exchange spot OHLC/volume feeds + ongoing OpenFDA food enforcement recall alerts digest to Sheets & Slack |
| 45 | [`45-sec-form-144-nyfed-quant-desk.json`](./n8n/45-sec-form-144-nyfed-quant-desk.json) | `sec-form-144-insider-sales`, `nyfed-reference-rates` | Daily parallel SEC Form 144 planned insider stock sales & executing brokers + official NY Fed SOFR/EFFR/OBFR/TGCR/BGCR/SOFRAI reference rates quant desk feed to Sheets & Slack |
| 46 | [`46-kraken-futures-funding-arbitrage.json`](./n8n/46-kraken-futures-funding-arbitrage.json) | `kraken-futures-funding` | Hourly Kraken Futures perpetual annualized funding carry APR, mark-index basis (`markIndexBasisBps`), open interest & 24h USD quote volume arbitrage monitor to Sheets & Slack |
| 47 | [`47-apple-podcasts-reg-a-dealflow.json`](./n8n/47-apple-podcasts-reg-a-dealflow.json) | `apple-podcasts-top-charts`, `sec-reg-a-offerings` | Daily parallel Apple Podcasts Business top charts + RSS `feedUrl` enrichment alongside SEC Regulation A+ Form 1-A Tier 1/Tier 2 dealflow monitor to Sheets & Slack |
| 48 | [`48-sec-nport-deribit-quant-hedge-feed.json`](./n8n/48-sec-nport-deribit-quant-hedge-feed.json) | `sec-nport-fund-holdings`, `deribit-crypto-options-iv` | Daily parallel SEC Form NPORT-P mutual fund & ETF portfolio holdings + Deribit BTC/ETH options chains & mark implied volatility quant hedge feed to Sheets & Slack |
| 49 | [`49-fda-ndc-vet-pharma-monitoring.json`](./n8n/49-fda-ndc-vet-pharma-monitoring.json) | `openfda-ndc-directory`, `openfda-animal-vet-events` | Daily parallel OpenFDA Drug NDC Directory finished Rx product launches + serious OpenFDA Animal & Veterinary adverse event safety alerts to Sheets & Slack |
| 50 | [`50-packagist-homebrew-devtools-vc.json`](./n8n/50-packagist-homebrew-devtools-vc.json) | `packagist-php-packages`, `homebrew-cli-analytics` | Weekly parallel Packagist PHP Composer download velocity & maintainers + Homebrew CLI install rankings & metadata DevTools VC scouting feed to Sheets & Slack |
| 51 | [`51-sec-ncen-treasury-auctions-desk.json`](./n8n/51-sec-ncen-treasury-auctions-desk.json) | `sec-n-cen-fund-census`, `treasury-debt-auctions` | Daily parallel SEC Form N-CEN mutual fund & ETF trust/series census + US Treasury debt auction yields & bid-to-cover ratios institutional desk feed to Sheets & Slack |
| 52 | [`52-fdic-failures-sec-nt-distress-alert.json`](./n8n/52-fdic-failures-sec-nt-distress-alert.json) | `fdic-bank-failures`, `sec-nt-late-filings` | Daily parallel FDIC bank failures & resolution transactions + SEC Form NT 10-K/NT 10-Q late filing alerts with Part III narratives to Sheets & Slack |
| 53 | [`53-epa-tri-esg-compliance-outreach.json`](./n8n/53-epa-tri-esg-compliance-outreach.json) | `epa-tri-facilities` | Weekly US EPA Toxics Release Inventory (TRI) active industrial facilities with parent DUNS & public/technical EHS contacts outreach pipeline to Sheets & Slack |

---

## 2. Make.com Blueprints (46 Ready-to-Import Scenarios)

| # | Blueprint File | Apify Actor Wired | Pipeline Flow |
| :--- | :--- | :--- | :--- |
| 01 | [`01-sec-form-d-funded-startups.json`](./make/01-sec-form-d-funded-startups.json) | `sec-form-d-startup-leads` | HTTP -> Iterator -> Router (>= \$1M) -> Google Sheets + Slack |
| 02 | [`02-domain-contact-tech-enrichment.json`](./make/02-domain-contact-tech-enrichment.json) | `domain-contact-tech-leads` | HTTP -> Iterator -> Router (Has Email) -> Google Sheets + Slack |
| 03 | [`03-shopify-store-leads.json`](./make/03-shopify-store-leads.json) | `shopify-leads-catalog` | HTTP -> Iterator -> Router -> Google Sheets + Slack |
| 04 | [`04-podcast-host-emails.json`](./make/04-podcast-host-emails.json) | `podcast-host-email-leads` | HTTP -> Iterator -> Router (Valid Email) -> Google Sheets + Slack |
| 05 | [`05-msp-dmarc-audit.json`](./make/05-msp-dmarc-audit.json) | `domain-whois-dns-security` | HTTP -> Iterator -> Router (Missing DMARC) -> Google Sheets + Slack |
| 06 | [`06-unified-ats-jobs-monitor.json`](./make/06-unified-ats-jobs-monitor.json) | `unified-ats-jobs-scraper` | HTTP -> Iterator -> Router -> Google Sheets + Slack |
| 07 | [`07-google-news-pr-alerts.json`](./make/07-google-news-pr-alerts.json) | `google-news-pr-monitor` | HTTP -> Iterator -> Router -> Google Sheets + Slack |
| 08 | [`08-dexscreener-new-token-socials.json`](./make/08-dexscreener-new-token-socials.json) | `dexscreener-token-intel` | HTTP -> Iterator -> Router (>= \$5K Liq) -> Google Sheets + Slack |
| 09 | [`09-sec-form4-insider-alerts.json`](./make/09-sec-form4-insider-alerts.json) | `sec-form4-insider-trading` | HTTP -> Iterator -> Router (>= \$100K Trade) -> Google Sheets + Slack |
| 10 | [`10-nvd-cisa-kev-ciso-alerts.json`](./make/10-nvd-cisa-kev-ciso-alerts.json) | `nvd-cisa-kev-vuln-intel` | HTTP -> Iterator -> Router (CVSS >= 7.0) -> Google Sheets + Slack |
| 11 | [`11-eu-ted-public-tenders-radar.json`](./make/11-eu-ted-public-tenders-radar.json) | `eu-ted-public-tenders` | HTTP -> Iterator -> Router (Has Buyer Email) -> Google Sheets + Slack |
| 12 | [`12-wikidata-company-entity-enricher.json`](./make/12-wikidata-company-entity-enricher.json) | `wikidata-company-entity-graph` | HTTP -> Iterator -> Router (Has LEI) -> Google Sheets + Slack |
| 13 | [`13-usaspending-govcon-radar.json`](./make/13-usaspending-govcon-radar.json) | `usaspending-gov-contracts` | HTTP -> Iterator -> Router (>= \$100K Award) -> Google Sheets + Slack |
| 14 | [`14-fdic-treasury-bank-intel.json`](./make/14-fdic-treasury-bank-intel.json) | `fdic-bank-financials`, `treasury-fiscal-debt` | FDIC HTTP -> Treasury Rate HTTP -> Iterator -> Router (>= \$1B Assets) -> Sheets + Slack |
| 15 | [`15-gleif-lei-kyc-enrichment.json`](./make/15-gleif-lei-kyc-enrichment.json) | `gleif-corporate-lei-graph` | HTTP -> Iterator -> Router (Valid LEI) -> Google Sheets KYB + Slack |
| 16 | [`16-sec-form-d-vc-deal-radar.json`](./make/16-sec-form-d-vc-deal-radar.json) | `sec-form-d-reg-d-offerings` | HTTP -> Iterator -> Router (>= \$1M Reg D Offering) -> Google Sheets + Slack |
| 17 | [`17-sec-s1-ipo-filings-radar.json`](./make/17-sec-s1-ipo-filings-radar.json) | `sec-s1-ipo-filings` | HTTP -> Iterator -> Router (Valid Accession) -> Google Sheets + Slack |
| 18 | [`18-osv-supply-chain-vuln-alerts.json`](./make/18-osv-supply-chain-vuln-alerts.json) | `osv-supply-chain-vuln-intel` | HTTP -> Iterator -> Router (Sheet Log + CRITICAL/HIGH Slack Alert) |
| 19 | [`19-sec-10k-ai-risk-filing-alerts.json`](./make/19-sec-10k-ai-risk-filing-alerts.json) | `sec-10k-10q-filings` | HTTP -> Iterator -> Router (SEC AI Risk Filings Sheet + Slack Alert) |
| 20 | [`20-npm-maintainer-lead-enrichment.json`](./make/20-npm-maintainer-lead-enrichment.json) | `npm-registry-maintainer-leads` | HTTP -> Iterator -> Router (npm Maintainer Sheet + >=10k DL Slack Alert) |
| 21 | [`21-sec-13d-hedge-fund-stake-alerts.json`](./make/21-sec-13d-hedge-fund-stake-alerts.json) | `sec-13d-activist-holdings` | HTTP -> Iterator -> Router (SEC 13D/13G Sheet + >=5% Stake Slack Alert) |
| 22 | [`22-crates-io-rust-maintainer-crm.json`](./make/22-crates-io-rust-maintainer-crm.json) | `crates-io-rust-ecosystem` | HTTP -> Iterator -> Router (Crates.io Maintainer CRM Sheet + >=100k Recent DL Slack Alert) |
| 23 | [`23-sec-def14a-activist-proxy-alerts.json`](./make/23-sec-def14a-activist-proxy-alerts.json) | `sec-def14a-proxy-comp` | HTTP -> Iterator -> Router (SEC DEF 14A Sheet + Activist DFAN14A / Merger DEFM14A Slack Alert) |
| 24 | [`24-dockerhub-mlops-adoption-crm.json`](./make/24-dockerhub-mlops-adoption-crm.json) | `dockerhub-container-intel` | HTTP -> Iterator -> Router (Docker Hub MLOps CRM Sheet + >=100k Pulls Slack Alert) |
| 25 | [`25-nhtsa-recall-legal-pipeline.json`](./make/25-nhtsa-recall-legal-pipeline.json) | `nhtsa-vehicle-recalls` | HTTP -> Iterator -> Router (NHTSA Legal Docket Sheet + ParkIt/ParkOutside/Fire/Crash/Injury Slack Alert) |
| 26 | [`26-rubygems-mfa-security-outreach.json`](./make/26-rubygems-mfa-security-outreach.json) | `rubygems-maintainer-leads` | HTTP -> Iterator -> Router (RubyGems MFA Security Sheet + >=100k DL No-MFA Slack Alert) |
| 27 | [`27-pypi-maintainer-devrel-outreach.json`](./make/27-pypi-maintainer-devrel-outreach.json) | `pypistats-python-downloads` | HTTP -> Iterator -> Router (PyPI DevRel Leads Sheet + >=10M Monthly DL Email Slack Alert) |
| 28 | [`28-nasa-eonet-catastrophe-alerts.json`](./make/28-nasa-eonet-catastrophe-alerts.json) | `nasa-eonet-natural-hazards` | HTTP -> Iterator -> Router (NASA EONET Hazard Ledger Sheet + Active Severe Hazard Slack Alert) |
| 29 | [`29-hackernews-yc-recruiting-crm.json`](./make/29-hackernews-yc-recruiting-crm.json) | `hackernews-yc-hiring-launches` | HTTP -> Iterator -> Router (HN YC Recruiting CRM Sheet + Remote/Salary/Email Slack Alert) |
| 30 | [`30-dexscreener-solana-base-alerts.json`](./make/30-dexscreener-solana-base-alerts.json) | `dexscreener-token-pools` | HTTP -> Iterator -> Router (DexScreener Pools Sheet + >=$25k Solana/Base Liquidity Slack Alert) |
| 31 | [`31-sec-form-c-founders-crm.json`](./make/31-sec-form-c-founders-crm.json) | `sec-form-c-crowdfunding` | HTTP -> Iterator -> Router (SEC Form C Founders CRM Sheet + >=$500k Raise / >=$100k Rev Slack Alert) |
| 32 | [`32-openfda-510k-medtech-sales.json`](./make/32-openfda-510k-medtech-sales.json) | `openfda-device-510k` | HTTP -> Iterator -> Router (FDA 510(k) MedTech Leads Sheet + US/RA/CV Device Clearance Slack Alert) |
| 33 | [`33-orcid-biotech-recruiting-crm.json`](./make/33-orcid-biotech-recruiting-crm.json) | `orcid-research-scholars` | HTTP -> Iterator -> Router (ORCID Biotech Recruiting CRM Sheet + Affiliated Investigator Slack Alert) |
| 34 | [`34-zenodo-ai-datasets-tracker.json`](./make/34-zenodo-ai-datasets-tracker.json) | `zenodo-open-research` | HTTP -> Iterator -> Router (Zenodo AI Datasets Sheet + Open Dataset / >=50 Downloads Slack Alert) |
| 35 | [`35-deps-dev-appsec-scorecard-crm.json`](./make/35-deps-dev-appsec-scorecard-crm.json) | `deps-dev-openssf-intel` | HTTP -> Iterator -> Router (`deps.dev` AppSec CRM Sheet + Advisory / Deprecated / Scorecard <7.0 Slack Alert) |
| 36 | [`36-openfda-food-recall-compliance.json`](./make/36-openfda-food-recall-compliance.json) | `openfda-food-enforcement` | HTTP -> Iterator -> Router (FDA Food Recall Sheet + Class I / Ongoing Recall Slack Alert) |
| 37 | [`37-nws-weather-claims-dispatch.json`](./make/37-nws-weather-claims-dispatch.json) | `nws-active-weather-alerts` | HTTP -> Iterator -> Router (NWS Claims Dispatch Sheet + Extreme/Severe/Warning Slack Alert) |
| 38 | [`38-sec-form-144-insider-selling-crm.json`](./make/38-sec-form-144-insider-selling-crm.json) | `sec-form-144-insider-sales` | HTTP -> Iterator -> Router (Form 144 Insider Sales CRM Sheet + >=$1M / >=0.1% Outstanding Slack Alert) |
| 39 | [`39-nyfed-sofr-ecb-fx-treasury-sync.json`](./make/39-nyfed-sofr-ecb-fx-treasury-sync.json) | `nyfed-reference-rates`, `frankfurter-ecb-fx-rates` | NY Fed Rates HTTP -> ECB FX HTTP -> Iterator -> Router (Treasury Ledger Sheet + SOFR/EFFR/SOFRAI + Top FX Mover Slack Alert) |
| 40 | [`40-sec-reg-a-issuer-outreach.json`](./make/40-sec-reg-a-issuer-outreach.json) | `sec-reg-a-offerings` | HTTP -> Iterator -> Router (SEC Reg A+ Issuer Outreach Sheet + >=$5M / Tier 2 Offering Slack Alert) |
| 41 | [`41-sec-nport-etf-rebalance-sync.json`](./make/41-sec-nport-etf-rebalance-sync.json) | `sec-nport-fund-holdings` | HTTP -> Iterator -> Router (NPORT-P ETF Rebalance Sheet + >=$5M / >=5% NAV Holding Slack Alert) |
| 42 | [`42-deribit-iv-options-slack-alerts.json`](./make/42-deribit-iv-options-slack-alerts.json) | `deribit-crypto-options-iv` | HTTP -> Iterator -> Router (Deribit Options IV Sheet + >=80% Mark IV / >=$100M OI Slack Alert) |
| 43 | [`43-openfda-ndc-pharma-crm.json`](./make/43-openfda-ndc-pharma-crm.json) | `openfda-ndc-directory` | HTTP -> Iterator -> Router (OpenFDA NDC Pharma CRM Sheet + NDA/BLA Drug Launch Slack Alert) |
| 44 | [`44-sec-ncen-fund-trust-crm.json`](./make/44-sec-ncen-fund-trust-crm.json) | `sec-n-cen-fund-census` | HTTP -> Iterator -> Router (SEC N-CEN Fund Trust CRM Sheet + >=10 Series Trust Slack Alert) |
| 45 | [`45-sec-nt-short-distress-slack.json`](./make/45-sec-nt-short-distress-slack.json) | `sec-nt-late-filings` | HTTP -> Iterator -> Router (SEC Form NT Late Filings Sheet + Ticker / NT 10-K Distress Slack Alert) |
| 46 | [`46-epa-tri-environmental-leads.json`](./make/46-epa-tri-environmental-leads.json) | `epa-tri-facilities` | HTTP -> Iterator -> Router (EPA TRI Environmental Leads Sheet + Active Facility Contact Slack Alert) |

---

## 3. Clay.com HTTP API Enrichment Pack (10 Configs)

- **Playbook & Cost Comparison:** [`clay/CLAY_HTTP_COLUMNS_PLAYBOOK.md`](./clay/CLAY_HTTP_COLUMNS_PLAYBOOK.md)
- **Machine-Readable Bundle:** [`clay/clay-templates.json`](./clay/clay-templates.json)

Includes copy-paste HTTP API Column setups for Domain Emails & Tech Stack, MSP DMARC/SPF Audit, Shopify/WooCommerce Stores, SEC Form D, Unified ATS Jobs, Google News PR, Podcast Host Emails, ClinicalTrials.gov Sponsors, and Universal Sitemap JSON-LD Extraction.

---

## 4. Google Sheets Custom Menu Add-On (12 1-Click Actions)

- **Apps Script Source:** [`google-sheets/Code.gs`](./google-sheets/Code.gs)
- **2-Minute Install Guide:** [`google-sheets/README.md`](./google-sheets/README.md)

Adds a **`B2B Lead Suite (Apify)`** menu directly inside Google Sheets with `PropertiesService` token storage, automatic tab creation & header formatting, and 1-click enrichment for 12 top B2B Actors.

---

## 5. Hard-Protocol Synchronous HTTP Endpoint Reference (83 APIs)

All 83 Hard-Protocol Quantitative Financial, Tender, Compliance & Entity-Graph Actors support zero-config synchronous `POST` calls from **n8n HTTP Request**, **Make HTTP**, **Clay HTTP API Columns**, or **Zapier Webhooks** via:

`POST https://api.apify.com/v2/acts/murmuring_booth~<slug>/run-sync-get-dataset-items?token=<APIFY_TOKEN>`

| # | Actor Slug | Price / 1k | Minimal Trigger Payload | Docs & Apify Store |
|---:|---|---:|---|---|
| 01 | `sec-form4-insider-trading` | `$3.00` | `{"tickers": ["NVDA", "AAPL"], "transactionCodes": ["P", "S"], "maxTransactions": 20}` | [Docs](../docs/tools/sec-form4-insider-trading.html) · [Store](https://apify.com/murmuring_booth/sec-form4-insider-trading) |
| 02 | `sec-13f-hedge-fund-holdings` | `$3.50` | `{"managerCiks": ["0001067983", "0001336528"], "maxHoldingsPerFiling": 25}` | [Docs](../docs/tools/sec-13f-hedge-fund-holdings.html) · [Store](https://apify.com/murmuring_booth/sec-13f-hedge-fund-holdings) |
| 03 | `sec-8k-material-events` | `$3.00` | `{"tickers": ["NVDA", "MSFT", "AAPL"], "daysBack": 60, "maxFilings": 20}` | [Docs](../docs/tools/sec-8k-material-events.html) · [Store](https://apify.com/murmuring_booth/sec-8k-material-events) |
| 04 | `worldbank-procurement-tenders` | `$2.00` | `{"searchQuery": "software", "maxNotices": 20}` | [Docs](../docs/tools/worldbank-procurement-tenders.html) · [Store](https://apify.com/murmuring_booth/worldbank-procurement-tenders) |
| 05 | `eu-ted-public-tenders` | `$2.50` | `{"searchQuery": "software", "activeOnly": true, "daysBack": 60, "maxNotices": 20}` | [Docs](../docs/tools/eu-ted-public-tenders.html) · [Store](https://apify.com/murmuring_booth/eu-ted-public-tenders) |
| 06 | `nvd-cisa-kev-vuln-intel` | `$2.50` | `{"onlyCisaKev": true, "minCvssScore": 7.0, "includeEpss": true, "maxResults": 20}` | [Docs](../docs/tools/nvd-cisa-kev-vuln-intel.html) · [Store](https://apify.com/murmuring_booth/nvd-cisa-kev-vuln-intel) |
| 07 | `crossref-grant-funded-labs` | `$2.20` | `{"searchQuery": "CRISPR", "fromPubDate": "2025-01-01", "maxWorks": 20}` | [Docs](../docs/tools/crossref-grant-funded-labs.html) · [Store](https://apify.com/murmuring_booth/crossref-grant-funded-labs) |
| 08 | `wikidata-company-entity-graph` | `$2.50` | `{"tickers": ["AAPL", "MSFT", "NVDA"], "discoverMode": true, "maxCompanies": 20}` | [Docs](../docs/tools/wikidata-company-entity-graph.html) · [Store](https://apify.com/murmuring_booth/wikidata-company-entity-graph) |
| 09 | `apple-podcasts-episode-sponsors` | `$2.50` | `{"searchTerms": ["My First Million"], "onlySponsoredEpisodes": true, "maxEpisodesPerPodcast": 15}` | [Docs](../docs/tools/apple-podcasts-episode-sponsors.html) · [Store](https://apify.com/murmuring_booth/apple-podcasts-episode-sponsors) |
| 10 | `chrome-firefox-addon-cross-market` | `$2.00` | `{"searchQueries": ["productivity", "seo"], "minDailyUsers": 1000, "maxAddonsPerQuery": 15}` | [Docs](../docs/tools/chrome-firefox-addon-cross-market.html) · [Store](https://apify.com/murmuring_booth/chrome-firefox-addon-cross-market) |
| 11 | `nih-reporter-biotech-grants` | `$3.00` | `{"searchQuery": "CRISPR", "fiscalYears": [2025, 2026], "minAwardAmountUsd": 100000, "maxProjects": 20}` | [Docs](../docs/tools/nih-reporter-biotech-grants.html) · [Store](https://apify.com/murmuring_booth/nih-reporter-biotech-grants) |
| 12 | `federal-register-reg-intel` | `$2.00` | `{"searchQuery": "artificial intelligence", "documentTypes": ["RULE", "PRORULE"], "daysBack": 180, "maxDocuments": 20}` | [Docs](../docs/tools/federal-register-reg-intel.html) · [Store](https://apify.com/murmuring_booth/federal-register-reg-intel) |
| 13 | `epa-echo-compliance-intel` | `$2.50` | `{"states": ["CA", "TX"], "onlyWithViolations": true, "sortBy": "totalPenalties", "maxFacilities": 20}` | [Docs](../docs/tools/epa-echo-compliance-intel.html) · [Store](https://apify.com/murmuring_booth/epa-echo-compliance-intel) |
| 14 | `openfda-maude-device-events` | `$2.50` | `{"searchQuery": "insulin pump", "maxEvents": 20}` | [Docs](../docs/tools/openfda-maude-device-events.html) · [Store](https://apify.com/murmuring_booth/openfda-maude-device-events) |
| 15 | `clinicaltrials-gov-biotech` | `$4.00` | `{"searchTerm": "GLP-1", "overallStatus": "RECRUITING", "maxStudies": 20}` | [Docs](../docs/tools/clinicaltrials-gov-biotech.html) · [Store](https://apify.com/murmuring_booth/clinicaltrials-gov-biotech) |
| 16 | `sec-xbrl-financial-facts` | `$3.00` | `{"tickers": ["AAPL", "NVDA"], "forms": ["10-K", "10-Q"], "minFiscalYear": 2024, "maxFacts": 20}` | [Docs](../docs/tools/sec-xbrl-financial-facts.html) · [Store](https://apify.com/murmuring_booth/sec-xbrl-financial-facts) |
| 17 | `usaspending-gov-contracts` | `$3.00` | `{"daysBack": 365, "minAwardAmountUsd": 100000, "awardTypeCodes": ["A", "B", "C", "D"], "maxAwards": 20}` | [Docs](../docs/tools/usaspending-gov-contracts.html) · [Store](https://apify.com/murmuring_booth/usaspending-gov-contracts) |
| 18 | `cms-open-payments-pharma` | `$3.00` | `{"programYear": 2025, "payerName": "PFIZER", "minAmountUsd": 100, "maxRecords": 20}` | [Docs](../docs/tools/cms-open-payments-pharma.html) · [Store](https://apify.com/murmuring_booth/cms-open-payments-pharma) |
| 19 | `fdic-bank-financials` | `$2.00` | `{"dataset": "institutions", "activeOnly": true, "minAssetUsd": 1000000000, "maxRecords": 20}` | [Docs](../docs/tools/fdic-bank-financials.html) · [Store](https://apify.com/murmuring_booth/fdic-bank-financials) |
| 20 | `treasury-fiscal-debt` | `$2.00` | `{"dataset": "debt_to_penny", "maxRecords": 20}` | [Docs](../docs/tools/treasury-fiscal-debt.html) · [Store](https://apify.com/murmuring_booth/treasury-fiscal-debt) |
| 21 | `openfda-fda-recalls-events` | `$2.00` | `{"dataset": "drug_enforcement", "classification": "Class I", "maxRecords": 20}` | [Docs](../docs/tools/openfda-fda-recalls-events.html) · [Store](https://apify.com/murmuring_booth/openfda-fda-recalls-events) |
| 22 | `nih-reporter-biomed-grants` | `$2.50` | `{"searchText": "CRISPR", "minAwardAmount": 100000, "activeOnly": true, "maxRecords": 20}` | [Docs](../docs/tools/nih-reporter-biomed-grants.html) · [Store](https://apify.com/murmuring_booth/nih-reporter-biomed-grants) |
| 23 | `federal-register-regulations` | `$2.00` | `{"documentType": "RULE", "sortOrder": "newest", "maxRecords": 20}` | [Docs](../docs/tools/federal-register-regulations.html) · [Store](https://apify.com/murmuring_booth/federal-register-regulations) |
| 24 | `gleif-corporate-lei-graph` | `$2.00` | `{"entityName": "Stripe", "entityStatus": "ACTIVE", "resolveParents": true, "maxRecords": 20}` | [Docs](../docs/tools/gleif-corporate-lei-graph.html) · [Store](https://apify.com/murmuring_booth/gleif-corporate-lei-graph) |
| 25 | `propublica-nonprofit-990` | `$2.00` | `{"query": "research foundation", "fetchLatestFiling": true, "maxRecords": 20}` | [Docs](../docs/tools/propublica-nonprofit-990.html) · [Store](https://apify.com/murmuring_booth/propublica-nonprofit-990) |
| 26 | `europepmc-biomed-publications` | `$2.00` | `{"searchQuery": "CRISPR", "pubYear": 2025, "maxRecords": 20}` | [Docs](../docs/tools/europepmc-biomed-publications.html) · [Store](https://apify.com/murmuring_booth/europepmc-biomed-publications) |
| 27 | `sec-form-d-reg-d-offerings` | `$2.00` | `{"dateRange": "30d", "includeAmendments": true, "maxRecords": 20}` | [Docs](../docs/tools/sec-form-d-reg-d-offerings.html) · [Store](https://apify.com/murmuring_booth/sec-form-d-reg-d-offerings) |
| 28 | `defillama-yields-tvl-intel` | `$2.00` | `{"dataset": "protocols", "minTvlUsd": 1000000, "sortBy": "tvl", "maxRecords": 20}` | [Docs](../docs/tools/defillama-yields-tvl-intel.html) · [Store](https://apify.com/murmuring_booth/defillama-yields-tvl-intel) |
| 29 | `cpsc-product-recalls` | `$2.00` | `{"recallDateStart": "2025-01-01", "maxRecords": 20}` | [Docs](../docs/tools/cpsc-product-recalls.html) · [Store](https://apify.com/murmuring_booth/cpsc-product-recalls) |
| 30 | `arxiv-ai-research-preprints` | `$2.00` | `{"category": "cs.AI", "sortBy": "submittedDate", "sortOrder": "descending", "maxRecords": 20}` | [Docs](../docs/tools/arxiv-ai-research-preprints.html) · [Store](https://apify.com/murmuring_booth/arxiv-ai-research-preprints) |
| 31 | `openfda-drugs-approvals-nda` | `$2.00` | `{"applicationType": "NDA", "maxRecords": 20}` | [Docs](../docs/tools/openfda-drugs-approvals-nda.html) · [Store](https://apify.com/murmuring_booth/openfda-drugs-approvals-nda) |
| 32 | `sec-s1-ipo-filings` | `$2.00` | `{"formFilter": "ALL_IPO", "dateRange": "90d", "maxRecords": 20}` | [Docs](../docs/tools/sec-s1-ipo-filings.html) · [Store](https://apify.com/murmuring_booth/sec-s1-ipo-filings) |
| 33 | `usgs-earthquakes-catastrophe` | `$2.00` | `{"lookbackDays": 30, "minMagnitude": 4.5, "orderBy": "time", "maxRecords": 20}` | [Docs](../docs/tools/usgs-earthquakes-catastrophe.html) · [Store](https://apify.com/murmuring_booth/usgs-earthquakes-catastrophe) |
| 34 | `huggingface-models-spaces-intel` | `$2.00` | `{"resourceType": "models", "sortBy": "trendingScore", "maxRecords": 20}` | [Docs](../docs/tools/huggingface-models-spaces-intel.html) · [Store](https://apify.com/murmuring_booth/huggingface-models-spaces-intel) |
| 35 | `osv-supply-chain-vuln-intel` | `$2.00` | `{"packages": ["urllib3", "requests", "cryptography"], "ecosystem": "PyPI", "maxRecords": 20}` | [Docs](../docs/tools/osv-supply-chain-vuln-intel.html) · [Store](https://apify.com/murmuring_booth/osv-supply-chain-vuln-intel) |
| 36 | `openfda-faers-drug-events` | `$2.00` | `{"countryCode": "US", "seriousOnly": true, "maxRecords": 20}` | [Docs](../docs/tools/openfda-faers-drug-events.html) · [Store](https://apify.com/murmuring_booth/openfda-faers-drug-events) |
| 37 | `npm-registry-maintainer-leads` | `$2.00` | `{"searchQuery": "mcp", "minMonthlyDownloads": 1000, "requireEmail": true, "maxRecords": 20}` | [Docs](../docs/tools/npm-registry-maintainer-leads.html) · [Store](https://apify.com/murmuring_booth/npm-registry-maintainer-leads) |
| 38 | `sec-10k-10q-filings` | `$2.00` | `{"formFilter": "ALL_PERIODIC", "dateRange": "30d", "maxRecords": 20}` | [Docs](../docs/tools/sec-10k-10q-filings.html) · [Store](https://apify.com/murmuring_booth/sec-10k-10q-filings) |
| 39 | `pubchem-pharma-compounds` | `$2.00` | `{"compoundNames": ["semaglutide", "atorvastatin", "aspirin", "caffeine"], "maxRecords": 20}` | [Docs](../docs/tools/pubchem-pharma-compounds.html) · [Store](https://apify.com/murmuring_booth/pubchem-pharma-compounds) |
| 40 | `sec-13d-activist-holdings` | `$3.00` | `{"formFilter": "ALL_OWNERSHIP", "dateRange": "30d", "minPercentOwnership": 5, "maxRecords": 20}` | [Docs](../docs/tools/sec-13d-activist-holdings.html) · [Store](https://apify.com/murmuring_booth/sec-13d-activist-holdings) |
| 41 | `crates-io-rust-ecosystem` | `$2.00` | `{"searchQuery": "ai", "sortBy": "recent-downloads", "minDownloads": 1000, "maxRecords": 20}` | [Docs](../docs/tools/crates-io-rust-ecosystem.html) · [Store](https://apify.com/murmuring_booth/crates-io-rust-ecosystem) |
| 42 | `ror-research-org-graph` | `$2.00` | `{"orgType": "company", "countryCode": "US", "statusFilter": "active", "maxRecords": 20}` | [Docs](../docs/tools/ror-research-org-graph.html) · [Store](https://apify.com/murmuring_booth/ror-research-org-graph) |
| 43 | `sec-def14a-proxy-comp` | `$2.00` | `{"formFilter": "ALL_PROXY", "dateRange": "90d", "maxRecords": 20}` | [Docs](../docs/tools/sec-def14a-proxy-comp.html) · [Store](https://apify.com/murmuring_booth/sec-def14a-proxy-comp) |
| 44 | `dockerhub-container-intel` | `$2.00` | `{"searchQuery": "vllm", "minPullCount": 100, "enrichDetails": true, "maxRecords": 20}` | [Docs](../docs/tools/dockerhub-container-intel.html) · [Store](https://apify.com/murmuring_booth/dockerhub-container-intel) |
| 45 | `nuget-dotnet-packages` | `$2.00` | `{"searchQuery": "mcp", "minDownloads": 100, "maxRecords": 20}` | [Docs](../docs/tools/nuget-dotnet-packages.html) · [Store](https://apify.com/murmuring_booth/nuget-dotnet-packages) |
| 46 | `nhtsa-vehicle-recalls` | `$2.00` | `{"dataType": "RECALLS", "makes": ["TESLA", "FORD", "TOYOTA"], "modelYears": [2024, 2023], "maxRecords": 20}` | [Docs](../docs/tools/nhtsa-vehicle-recalls.html) · [Store](https://apify.com/murmuring_booth/nhtsa-vehicle-recalls) |
| 47 | `wikimedia-brand-attention` | `$2.00` | `{"mode": "WATCHLIST", "articles": ["Nvidia", "OpenAI", "Anthropic"], "lookbackDays": 14, "maxRecords": 20}` | [Docs](../docs/tools/wikimedia-brand-attention.html) · [Store](https://apify.com/murmuring_booth/wikimedia-brand-attention) |
| 48 | `rubygems-maintainer-leads` | `$2.00` | `{"searchQuery": "stripe", "minDownloads": 1000, "includeOwners": true, "maxRecords": 20}` | [Docs](../docs/tools/rubygems-maintainer-leads.html) · [Store](https://apify.com/murmuring_booth/rubygems-maintainer-leads) |
| 49 | `pypistats-python-downloads` | `$2.00` | `{"packages": ["fastapi", "pydantic", "openai", "anthropic", "langchain"], "minMonthlyDownloads": 0, "maxRecords": 20}` | [Docs](../docs/tools/pypistats-python-downloads.html) · [Store](https://apify.com/murmuring_booth/pypistats-python-downloads) |
| 50 | `defillama-protocols-tvl` | `$2.00` | `{"sortBy": "TVL_DESC", "category": "Lending", "minTvlUsd": 1000000, "maxRecords": 20}` | [Docs](../docs/tools/defillama-protocols-tvl.html) · [Store](https://apify.com/murmuring_booth/defillama-protocols-tvl) |
| 51 | `nasa-eonet-natural-hazards` | `$2.00` | `{"status": "open", "category": "ALL", "days": 180, "maxRecords": 20}` | [Docs](../docs/tools/nasa-eonet-natural-hazards.html) · [Store](https://apify.com/murmuring_booth/nasa-eonet-natural-hazards) |
| 52 | `dexscreener-token-pools` | `$2.00` | `{"mode": "SEARCH", "searchQuery": "SOL USDC", "minLiquidityUsd": 1000, "maxRecords": 20}` | [Docs](../docs/tools/dexscreener-token-pools.html) · [Store](https://apify.com/murmuring_booth/dexscreener-token-pools) |
| 53 | `imf-weo-macro-forecasts` | `$2.00` | `{"indicatorCode": "NGDP_RPCH", "startYear": 2024, "endYear": 2029, "includeAggregates": false, "maxRecords": 20}` | [Docs](../docs/tools/imf-weo-macro-forecasts.html) · [Store](https://apify.com/murmuring_booth/imf-weo-macro-forecasts) |
| 54 | `hackernews-yc-hiring-launches` | `$2.00` | `{"mode": "WHO_IS_HIRING", "searchQuery": "", "remoteOnly": false, "maxRecords": 20}` | [Docs](../docs/tools/hackernews-yc-hiring-launches.html) · [Store](https://apify.com/murmuring_booth/hackernews-yc-hiring-launches) |
| 55 | `sec-form-c-crowdfunding` | `$3.50` | `{"formFilter": "ALL_CROWDFUNDING", "dateRange": "90d", "parseXmlDetails": true, "maxRecords": 20}` | [Docs](../docs/tools/sec-form-c-crowdfunding.html) · [Store](https://apify.com/murmuring_booth/sec-form-c-crowdfunding) |
| 56 | `openfda-device-510k` | `$2.00` | `{"searchQuery": "", "advisoryCommittee": "", "countryCode": "", "maxRecords": 20}` | [Docs](../docs/tools/openfda-device-510k.html) · [Store](https://apify.com/murmuring_booth/openfda-device-510k) |
| 57 | `geckoterminal-dex-pools` | `$2.00` | `{"mode": "TRENDING", "network": "ALL", "minLiquidityUsd": 1000, "maxRecords": 20}` | [Docs](../docs/tools/geckoterminal-dex-pools.html) · [Store](https://apify.com/murmuring_booth/geckoterminal-dex-pools) |
| 58 | `kraken-spot-markets` | `$2.00` | `{"quoteCurrency": "USD", "onlineOnly": true, "sortBy": "TRADES_24H_DESC", "maxRecords": 20}` | [Docs](../docs/tools/kraken-spot-markets.html) · [Store](https://apify.com/murmuring_booth/kraken-spot-markets) |
| 59 | `orcid-research-scholars` | `$2.00` | `{"searchQuery": "crispr", "requireAffiliation": false, "maxRecords": 20}` | [Docs](../docs/tools/orcid-research-scholars.html) · [Store](https://apify.com/murmuring_booth/orcid-research-scholars) |
| 60 | `zenodo-open-research` | `$2.00` | `{"searchQuery": "llm benchmark", "resourceType": "ALL", "accessRight": "ALL", "sortBy": "bestmatch", "maxRecords": 20}` | [Docs](../docs/tools/zenodo-open-research.html) · [Store](https://apify.com/murmuring_booth/zenodo-open-research) |
| 61 | `deps-dev-openssf-intel` | `$3.00` | `{"ecosystem": "PYPI", "packages": ["fastapi", "pydantic", "requests"], "includeDependencies": true, "maxRecords": 20}` | [Docs](../docs/tools/deps-dev-openssf-intel.html) · [Store](https://apify.com/murmuring_booth/deps-dev-openssf-intel) |
| 62 | `openfda-food-enforcement` | `$2.00` | `{"classification": "ALL", "status": "Ongoing", "searchQuery": "", "stateFilter": "", "maxRecords": 20}` | [Docs](../docs/tools/openfda-food-enforcement.html) · [Store](https://apify.com/murmuring_booth/openfda-food-enforcement) |
| 63 | `nws-active-weather-alerts` | `$2.00` | `{"severity": "ALL", "certainty": "ALL", "stateCode": "", "eventFilter": "", "maxRecords": 20}` | [Docs](../docs/tools/nws-active-weather-alerts.html) · [Store](https://apify.com/murmuring_booth/nws-active-weather-alerts) |
| 64 | `coinbase-spot-market` | `$2.00` | `{"quoteCurrency": "USD", "searchQuery": "", "activeOnly": true, "minVolume30dUsd": 0, "maxRecords": 20}` | [Docs](../docs/tools/coinbase-spot-market.html) · [Store](https://apify.com/murmuring_booth/coinbase-spot-market) |
| 65 | `aviationweather-metar-ops` | `$2.00` | `{"airportCodes": ["KJFK", "KLAX", "KORD", "KMEM", "EGLL"], "bbox": "", "flightCategoryFilter": "ALL", "hoursBack": 3, "maxRecords": 20}` | [Docs](../docs/tools/aviationweather-metar-ops.html) · [Store](https://apify.com/murmuring_booth/aviationweather-metar-ops) |
| 66 | `sec-form-144-insider-sales` | `$3.50` | `{"formFilter": "ALL_144", "searchQuery": "", "dateRange": "30d", "stateFilter": "", "minMarketValueUsd": 0, "parseXmlDetails": true, "maxRecords": 20}` | [Docs](../docs/tools/sec-form-144-insider-sales.html) · [Store](https://apify.com/murmuring_booth/sec-form-144-insider-sales) |
| 67 | `frankfurter-ecb-fx-rates` | `$2.00` | `{"baseCurrency": "USD", "targetCurrencies": [], "lookbackDays": 30, "sortBy": "CODE_ASC", "maxRecords": 20}` | [Docs](../docs/tools/frankfurter-ecb-fx-rates.html) · [Store](https://apify.com/murmuring_booth/frankfurter-ecb-fx-rates) |
| 68 | `apple-podcasts-top-charts` | `$2.00` | `{"country": "us", "genreFilter": "", "enrichFeeds": true, "maxRecords": 20}` | [Docs](../docs/tools/apple-podcasts-top-charts.html) · [Store](https://apify.com/murmuring_booth/apple-podcasts-top-charts) |
| 69 | `sec-reg-a-offerings` | `$3.50` | `{"dateRange": "90d", "searchQuery": "", "includeAmendments": true, "tierFilter": "ALL", "minAggregateOfferingUsd": 0, "maxRecords": 20}` | [Docs](../docs/tools/sec-reg-a-offerings.html) · [Store](https://apify.com/murmuring_booth/sec-reg-a-offerings) |
| 70 | `nyfed-reference-rates` | `$2.00` | `{"rateType": "ALL", "lookbackDays": 30, "maxRecords": 20}` | [Docs](../docs/tools/nyfed-reference-rates.html) · [Store](https://apify.com/murmuring_booth/nyfed-reference-rates) |
| 71 | `kraken-futures-funding` | `$2.00` | `{"contractTag": "PERPETUAL", "quoteFilter": "USD", "excludeSuspended": true, "minVolumeQuoteUsd": 0, "sortBy": "VOLUME_QUOTE_DESC", "maxRecords": 20}` | [Docs](../docs/tools/kraken-futures-funding.html) · [Store](https://apify.com/murmuring_booth/kraken-futures-funding) |
| 72 | `sec-nport-fund-holdings` | `$3.50` | `{"dateRange": "30d", "searchQuery": "", "includeAmendments": true, "maxHoldingsPerFund": 25, "minHoldingValueUsd": 0, "assetCategoryFilter": "", "maxRecords": 20}` | [Docs](../docs/tools/sec-nport-fund-holdings.html) · [Store](https://apify.com/murmuring_booth/sec-nport-fund-holdings) |
| 73 | `deribit-crypto-options-iv` | `$2.00` | `{"currency": "BTC", "optionType": "ALL", "minOpenInterest": 10, "sortBy": "OPEN_INTEREST_DESC", "maxRecords": 20}` | [Docs](../docs/tools/deribit-crypto-options-iv.html) · [Store](https://apify.com/murmuring_booth/deribit-crypto-options-iv) |
| 74 | `packagist-php-packages` | `$2.00` | `{"searchQuery": "laravel", "packageType": "", "minDownloads": 1000, "includeDetails": true, "excludeAbandoned": true, "maxRecords": 20}` | [Docs](../docs/tools/packagist-php-packages.html) · [Store](https://apify.com/murmuring_booth/packagist-php-packages) |
| 75 | `openfda-ndc-directory` | `$2.00` | `{"productType": "ALL", "searchQuery": "", "labelerName": "", "finishedOnly": true, "sortBy": "DEFAULT", "maxRecords": 20}` | [Docs](../docs/tools/openfda-ndc-directory.html) · [Store](https://apify.com/murmuring_booth/openfda-ndc-directory) |
| 76 | `openfda-animal-vet-events` | `$2.00` | `{"species": "ALL", "searchQuery": "", "seriousOnly": false, "dateRange": "5y", "maxRecords": 20}` | [Docs](../docs/tools/openfda-animal-vet-events.html) · [Store](https://apify.com/murmuring_booth/openfda-animal-vet-events) |
| 77 | `homebrew-cli-analytics` | `$2.00` | `{"packageKind": "FORMULA_ON_REQUEST", "window": "30d", "searchQuery": "", "minInstalls": 1000, "includeMetadata": true, "maxRecords": 20}` | [Docs](../docs/tools/homebrew-cli-analytics.html) · [Store](https://apify.com/murmuring_booth/homebrew-cli-analytics) |
| 78 | `sec-n-cen-fund-census` | `$3.50` | `{"dateRange": "90d", "searchQuery": "", "includeAmendments": true, "maxSeriesPerFiling": 10, "minTotalSeries": 0, "maxRecords": 20}` | [Docs](../docs/tools/sec-n-cen-fund-census.html) · [Store](https://apify.com/murmuring_booth/sec-n-cen-fund-census) |
| 79 | `treasury-debt-auctions` | `$2.00` | `{"securityType": "ALL", "cusip": "", "lookbackDays": 365, "minBidToCover": 0, "maxRecords": 20}` | [Docs](../docs/tools/treasury-debt-auctions.html) · [Store](https://apify.com/murmuring_booth/treasury-debt-auctions) |
| 80 | `epa-tri-facilities` | `$2.00` | `{"stateAbbr": "ALL", "searchQuery": "", "excludeClosed": false, "maxRecords": 20}` | [Docs](../docs/tools/epa-tri-facilities.html) · [Store](https://apify.com/murmuring_booth/epa-tri-facilities) |
| 81 | `fdic-bank-failures` | `$2.00` | `{"minFailYear": 2000, "state": "", "searchQuery": "", "maxRecords": 20}` | [Docs](../docs/tools/fdic-bank-failures.html) · [Store](https://apify.com/murmuring_booth/fdic-bank-failures) |
| 82 | `sec-nt-late-filings` | `$3.00` | `{"formFilter": "ALL_NT", "searchQuery": "", "dateRange": "90d", "includeNarrative": true, "maxRecords": 20}` | [Docs](../docs/tools/sec-nt-late-filings.html) · [Store](https://apify.com/murmuring_booth/sec-nt-late-filings) |
| 83 | `hex-elixir-packages` | `$2.00` | `{"sortBy": "RECENT_DOWNLOADS", "searchQuery": "", "minTotalDownloads": 0, "excludeRetired": true, "maxRecords": 20}` | [Docs](../docs/tools/hex-elixir-packages.html) · [Store](https://apify.com/murmuring_booth/hex-elixir-packages) |

---

## Explore All 108 Commercial Actors
Visit the full **`murmuring_booth`** portfolio on Apify Store: [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
