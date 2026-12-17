# B2B Lead Suite (Apify) — Google Sheets Add-On

Turn any Google Sheet into a no-code B2B prospecting & enrichment workbench powered by **`murmuring_booth`**'s Pay-Per-Event Apify Store Actors.

## 2-Minute Non-Coder Install Guide

1. Open any new or existing **Google Sheet**.
2. In the top menu bar, click **Extensions** -> **Apps Script**.
3. Delete any placeholder code (`function myFunction() {}`) in `Code.gs`.
4. Copy the entire contents of [`Code.gs`](./Code.gs) and paste it into the Apps Script editor.
5. Click the **Save** icon (or press `Ctrl+S` / `Cmd+S`).
6. Close the Apps Script tab and **reload your Google Sheet**.
7. A new top-level menu **`B2B Lead Suite (Apify)`** will appear next to **Help**!

## First-Time Setup

1. Get your Apify API Token at [https://console.apify.com/account/integrations](https://console.apify.com/account/integrations) (Apify includes \$5/month free usage).
2. In your Google Sheet, click **`B2B Lead Suite (Apify)`** -> **`Set Apify API Token...`** and paste your token.
3. Google will ask you to authorize the script once (for `UrlFetchApp` and Spreadsheet access). Click **Continue** -> **Allow**.

## Included 1-Click Menu Actions

| Menu Item | Actor Used | How to Use |
| :--- | :--- | :--- |
| **1. Enrich Selected Domains -> Emails & Tech Stack** | `domain-contact-tech-leads` | Highlight a column of domains (e.g. `stripe.com`) and click! |
| **2. Audit Selected Domains -> DMARC/SPF/MX** | `domain-whois-dns-security` | Highlight prospect domains to flag missing DMARC/SPF for MSP sales. |
| **3. Pull Newly Funded SEC Form D Startups** | `sec-form-d-startup-leads` | Enter an industry keyword to pull funded US startups from SEC EDGAR. |
| **4. Pull YC Startups & Founders** | `yc-startup-founder-leads` | Enter YC batches (e.g. `W25,F24,S24`) to pull startups + founder socials. |
| **5. Find Podcast Host Emails** | `podcast-host-email-leads` | Enter niche keywords to extract verified `<itunes:email>` host addresses. |
| **6. Pull Shopify Store Leads** | `shopify-leads-catalog` | Highlight Shopify store URLs (or run defaults) for catalog + emails + stack. |
| **7. Pull Unified ATS Jobs** | `unified-ats-jobs-scraper` | Enter `greenhouse:slug`, `lever:slug`, or `ashby:slug` boards. |
| **8. Pull US Federal Contract Winners** | `us-federal-contract-leads` | Enter GovCon keywords to pull >= \$100K USAspending.gov awards. |
| **9. Pull ClinicalTrials Biotech Leads** | `clinical-trials-sponsor-leads` | Enter a therapeutic area (e.g. `oncology`) for recruiting sponsors & PIs. |
| **10. Find Stale Chrome Extensions** | `chrome-webstore-intel` | Enter keywords to find >=10k-user extensions untouched for 180+ days. |
| **11. Pull HN Who-Is-Hiring Leads** | `hn-hiring-launch-leads` | Pull founder emails & engineering hiring posts from Hacker News. |
| **12. Pull Google News PR Alerts** | `google-news-pr-monitor` | Enter brand or competitor queries for 7-day Google News PR monitoring. |

Explore all 25 Actors on the Apify Store: [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
