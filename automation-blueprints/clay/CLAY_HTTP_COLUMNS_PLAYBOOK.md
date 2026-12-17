# Clay.com HTTP API Enrichment Playbook (`murmuring_booth` Apify Actors)

Replace expensive Clay native enrichment credits with direct Pay-Per-Event Apify HTTP API columns powered by **`murmuring_booth`**'s 25 commercial Actors.

## Why Call Apify Directly from Clay HTTP API Columns?

| Enrichment Task | Typical Clay Native Cost (1,000 Rows) | `murmuring_booth` Apify Cost (1,000 Rows) | Savings |
| :--- | :--- | :--- | :--- |
| Domain Contact Emails + 35+ Tech Stack | ~\$15.00 – \$40.00 (2–5 credits/row) | **\$1.50** (`$0.0015/item`) | **10x – 26x cheaper** |
| DMARC / SPF / MX Security Audit (MSP) | Not natively available (custom script) | **\$1.50** (`$0.0015/item`) | **Instant turnkey** |
| Shopify / WooCommerce Store Stack & Emails | ~\$20.00 – \$35.00 | **\$1.80** (`$0.0018/item`) | **11x – 19x cheaper** |
| SEC Form D Funded Startups | ~\$25.00+ (third-party data) | **\$2.50** (`$0.0025/item`) | **10x cheaper** |
| Podcast Host Direct `<itunes:email>` | ~\$15.00 – \$30.00 | **\$2.00** (`$0.0020/item`) | **7x – 15x cheaper** |
| ATS Jobs Signal (Greenhouse/Lever/Ashby) | ~\$15.00 – \$25.00 | **\$1.50** (`$0.0015/item`) | **10x – 16x cheaper** |

> **Zero Clay Credits Consumed on HTTP API Columns:** On Clay's Explorer/Pro/Enterprise plans, HTTP API columns cost **0 Clay credits**—you only pay Apify's flat Pay-Per-Event rate (\$1.00–\$2.50 per 1,000 items).

---

## Quick Setup (60 Seconds)

1. In your Clay table, click **Add Column** -> **Add Enrichment** -> search **HTTP API**.
2. Set **Method** to `POST`.
3. Paste the **Endpoint** URL below (replace `YOUR_APIFY_TOKEN` with your token from `https://console.apify.com/account/integrations`, or use a Clay Secret).
4. Set **Headers**:
   ```json
   {
     "Content-Type": "application/json",
     "Accept": "application/json"
   }
   ```
5. Paste the **JSON Body** and replace `/Domain`, `/Company Name`, or `/Store URL` with your actual Clay column tokens (type `/` in Clay's JSON Body editor to insert them).
6. Click **Save & Run 10 Rows**, then click any response cell -> **Create Column from Field** using the field paths listed below.

---

## Copy-Paste Clay HTTP API Column Recipes

### 1. B2B Domain Emails, Phones & 35+ Tech Stack (`$0.0015/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~domain-contact-tech-leads/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "domains": ["/Domain"],
  "crawlContactPages": true,
  "maxConcurrency": 1
}
```
- **Field Mapping Paths:** `[0].emails`, `[0].phones`, `[0].technologies`, `[0].socials.linkedin`, `[0].socials.twitter`

### 2. MSP Email Security Audit: DMARC / SPF / MX / RDAP (`$0.0015/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~domain-whois-dns-security/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "domains": ["/Domain"],
  "maxConcurrency": 1,
  "includeHttpsProbe": true
}
```
- **Field Mapping Paths:** `[0].hasDmarc`, `[0].dmarcPolicy`, `[0].hasSpf`, `[0].mxProvider`, `[0].riskScore`

### 3. Shopify Store Leads, Emails & Marketing Stack (`$0.0018/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~shopify-leads-catalog/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "storeUrls": ["/Store URL"],
  "maxProductsPerStore": 5,
  "enrichStoreContacts": true,
  "inStockOnly": false,
  "includeCollections": false,
  "maxConcurrency": 1
}
```
- **Field Mapping Paths:** `[0].emails`, `[0].socials`, `[0].marketingStack`, `[0].productCount`

### 4. WooCommerce Store Leads & WP Plugin Stack (`$0.0018/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~woocommerce-leads-catalog/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "storeUrls": ["/Store URL"],
  "maxProductsPerStore": 5,
  "enrichStoreContacts": true
}
```
- **Field Mapping Paths:** `[0].emails`, `[0].socials`, `[0].plugins`, `[0].productCount`

### 5. SEC Form D Funded Startup Lookup (`$0.0025/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~sec-form-d-startup-leads/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "searchQuery": "/Company Name",
  "daysBack": 180,
  "maxFilings": 3,
  "minAmountSoldUsd": 0,
  "includeAmendments": true,
  "expandDateRangeIfSparse": true,
  "maxConcurrency": 2
}
```
- **Field Mapping Paths:** `[0].entityName`, `[0].totalAmountSold`, `[0].filingDate`, `[0].executives`, `[0].phone`

### 6. Unified ATS Open Roles Signal (`$0.0015/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~unified-ats-jobs-scraper/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "targets": ["/ATS Board Slug"],
  "keywordFilter": "",
  "remoteOnly": false,
  "maxJobsPerBoard": 10
}
```
- **Field Mapping Paths:** `[0].title`, `[0].location`, `[0].isRemote`, `[0].salary`, `[0].url`

### 7. Google News PR & Funding Signal Lookup (`$0.0010/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~google-news-pr-monitor/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "queries": ["/Company Name"],
  "country": "US",
  "language": "en",
  "timeWindow": "30d",
  "maxArticlesPerQuery": 3
}
```
- **Field Mapping Paths:** `[0].title`, `[0].source`, `[0].publishedAt`, `[0].url`

### 8. Podcast Host Direct Email Finder (`$0.0020/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~podcast-host-email-leads/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "searchTerms": ["/Keyword"],
  "country": "us",
  "maxPodcasts": 5,
  "requireEmail": true
}
```
- **Field Mapping Paths:** `[0].title`, `[0].author`, `[0].hostEmail`, `[0].feedUrl`

### 9. ClinicalTrials.gov Sponsor & PI Lookup (`$0.0025/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~clinical-trials-sponsor-leads/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "searchTerm": "",
  "condition": "",
  "sponsor": "/Company Name",
  "statuses": ["RECRUITING"],
  "industrySponsorsOnly": true,
  "maxStudies": 5
}
```
- **Field Mapping Paths:** `[0].nctId`, `[0].briefTitle`, `[0].leadSponsor`, `[0].emails`, `[0].phases`

### 10. Universal Sitemap & Schema.org JSON-LD Extractor (`$0.0014/item`)
- **Method:** `POST`
- **Endpoint:** `https://api.apify.com/v2/acts/murmuring_booth~sitemap-jsonld-extractor/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN`
- **Body:**
```json
{
  "siteUrls": ["/Website URL"],
  "urlIncludePattern": "",
  "maxPagesPerSite": 5,
  "maxSitemapsPerSite": 5,
  "concurrency": 3
}
```
- **Field Mapping Paths:** `[0].url`, `[0].title`, `[0].schemaTypes`, `[0].jsonLd`

---

## Machine-Readable Bundle
Import or reference all 10 configurations programmatically from [`clay-templates.json`](./clay-templates.json).
Explore all 25 Actors on the Apify Store: [https://apify.com/murmuring_booth](https://apify.com/murmuring_booth)
