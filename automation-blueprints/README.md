# Turnkey Automation Blueprint Library (`murmuring_booth` Apify Store)

A production-ready RevOps & No-Code Automation Blueprint Library wired to **`murmuring_booth`**'s 25 commercial Pay-Per-Event Apify Store Actors:

- **Storefront:** [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
- **Universal Sync Endpoint Pattern:**
  `https://api.apify.com/v2/acts/murmuring_booth~<actor-name>/run-sync-get-dataset-items?token=<APIFY_TOKEN>`

---

## What's Inside

| Platform | Count | Location | Quick Start |
| :--- | :--- | :--- | :--- |
| **n8n Workflows** | 12 ready-to-import JSONs | [`n8n/`](./n8n/) | Import JSON -> Set `APIFY_API_TOKEN` env var -> Activate |
| **Make.com Blueprints** | 8 ready-to-import JSONs | [`make/`](./make/) | Create Scenario -> Import Blueprint -> Set `APIFY_API_TOKEN` |
| **Clay.com HTTP API Pack** | 10 configs + Playbook | [`clay/`](./clay/) | Follow [`CLAY_HTTP_COLUMNS_PLAYBOOK.md`](./clay/CLAY_HTTP_COLUMNS_PLAYBOOK.md) (5–10x cheaper than Clay credits) |
| **Google Sheets Add-On** | 12-action Custom Menu | [`google-sheets/`](./google-sheets/) | Paste [`Code.gs`](./google-sheets/Code.gs) in Apps Script -> Reload Sheet |

---

## 1. n8n Workflows (12 Ready-to-Import Blueprints)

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

---

## 2. Make.com Blueprints (8 Ready-to-Import Scenarios)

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

## Explore All 25 Commercial Actors
Visit the full **`murmuring_booth`** portfolio on Apify Store: [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
