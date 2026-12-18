/**
 * Complete registry of all 308 commercial Pay-Per-Event Apify Actors by murmuring_booth,
 * plus 2 MCP helper meta-tools for discovery and cost estimation.
 *
 * All inputSchemas are derived directly from each Actor's .actor/input_schema.json.
 */

export const APIFY_USERNAME = 'murmuring_booth';

const buildStoreUrl = (slug) => `https://apify.com/${APIFY_USERNAME}/${slug}`;
const buildActorId = (slug) => `${APIFY_USERNAME}/${slug}`;
const buildApiActorId = (slug) => `${APIFY_USERNAME}~${slug}`;

const rawActors = [
  {
    toolName: 'unified_ats_jobs_scraper',
    slug: 'unified-ats-jobs-scraper',
    title: 'Unified ATS Jobs Scraper',
    category: 'Hiring & Jobs',
    pricePerItemUsd: 0.0015,
    description:
      'Scrape Greenhouse, Lever, and Ashby career boards for normalized open roles, salaries, remote flags, and hiring velocity signals ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        targets: {
          type: 'array',
          description:
            "List of ATS boards to scrape. Supports shorthand strings (e.g. 'greenhouse:stripe', 'lever:palantir', 'ashby:linear'), career URLs, or objects ({ provider, slug }).",
          items: {
            oneOf: [{ type: 'string' }, { type: 'object' }],
          },
          default: ['greenhouse:stripe', 'lever:palantir', 'ashby:linear'],
        },
        keywordFilter: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter applied across job title, department, team, location, and description snippet (e.g. 'engineer', 'product', 'AI').",
          default: '',
        },
        remoteOnly: {
          type: 'boolean',
          description: 'When enabled, only returns postings flagged as remote or explicitly listing remote work eligibility.',
          default: false,
        },
        maxJobsPerBoard: {
          type: 'integer',
          description: 'Maximum number of matching jobs to extract per target ATS board (0 = unlimited).',
          default: 15,
          minimum: 0,
          maximum: 10000,
        },
      },
      required: ['targets'],
    },
  },
  {
    toolName: 'shopify_leads_catalog',
    slug: 'shopify-leads-catalog',
    title: 'Shopify Leads & Catalog Enricher',
    category: 'Ecommerce & Catalogs',
    pricePerItemUsd: 0.0018,
    description:
      'Extract Shopify SKU catalogs along with verified store contact emails, social profiles, currency, and marketing/payment tech stack ($1.80 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        storeUrls: {
          type: 'array',
          description: 'List of Shopify store URLs or domains to scrape products and B2B lead intelligence from.',
          items: { type: 'string' },
          default: ['https://www.allbirds.com', 'https://www.tentree.com'],
        },
        maxProductsPerStore: {
          type: 'integer',
          description: 'Maximum number of product records to extract per Shopify store.',
          default: 15,
          minimum: 1,
          maximum: 10000,
        },
        enrichStoreContacts: {
          type: 'boolean',
          description:
            'Fetch storefront homepage, contact pages, and policies to extract verified contact emails, social links, currency, and marketing/payment tech stack.',
          default: true,
        },
        inStockOnly: {
          type: 'boolean',
          description: 'When enabled, only return products that have at least one available variant in stock.',
          default: false,
        },
        includeCollections: {
          type: 'boolean',
          description: "Fetch /collections.json to enrich each record with the store's public collections count.",
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of Shopify stores to process concurrently.',
          default: 3,
          minimum: 1,
          maximum: 10,
        },
      },
      required: ['storeUrls'],
    },
  },
  {
    toolName: 'appstore_aso_reviews',
    slug: 'appstore-aso-reviews',
    title: 'Apple App Store ASO & Reviews Intel',
    category: 'App Store & Mobile',
    pricePerItemUsd: 0.001,
    description:
      'Extract Apple App Store ASO metadata and multi-country customer reviews with churn-risk and bug-report filtering ($1.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        appIds: {
          type: 'array',
          description:
            "List of Apple App Store numeric IDs (e.g. '6448311069') or App Store URLs (e.g. 'https://apps.apple.com/us/app/chatgpt/id6448311069').",
          items: { type: 'string' },
          default: ['6448311069'],
        },
        searchTerm: {
          type: 'string',
          description: 'Optional iTunes Search API keyword to discover matching iOS apps dynamically.',
          default: '',
        },
        searchLimit: {
          type: 'integer',
          description: 'Maximum number of apps to discover from searchTerm via the iTunes Search API.',
          default: 5,
          minimum: 1,
          maximum: 50,
        },
        countries: {
          type: 'array',
          description: "Two-letter ISO App Store country codes (e.g. 'us', 'gb', 'ca', 'au', 'de').",
          items: { type: 'string' },
          default: ['us'],
        },
        maxReviewsPerApp: {
          type: 'integer',
          description: 'Maximum number of filtered reviews to extract per app per storefront country.',
          default: 30,
          minimum: 1,
          maximum: 500,
        },
        minRating: {
          type: 'integer',
          description: 'Include only reviews with rating >= minRating (1 to 5).',
          default: 1,
          minimum: 1,
          maximum: 5,
        },
        maxRating: {
          type: 'integer',
          description: 'Include only reviews with rating <= maxRating (1 to 5). Set to 2 to isolate churn-pain reviews.',
          default: 5,
          minimum: 1,
          maximum: 5,
        },
        sortBy: {
          type: 'string',
          description: 'Apple RSS review ordering mode.',
          enum: ['mostrecent', 'mosthelpful'],
          default: 'mostrecent',
        },
        churnOnly: {
          type: 'boolean',
          description: 'When enabled, caps maxRating to 2 to surface high-signal complaints, crashes, and churn indicators.',
          default: false,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'google_play_reviews_intel',
    slug: 'google-play-reviews-intel',
    title: 'Google Play Reviews & Developer Intel',
    category: 'App Store & Mobile',
    pricePerItemUsd: 0.001,
    description:
      'Extract Google Play app metrics, developer contact emails/websites, and paginated reviews with star-rating filters ($1.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        appIds: {
          type: 'array',
          description: "List of Google Play package IDs (e.g. 'com.openai.chatgpt', 'notion.id') or full Play Store URLs.",
          items: { type: 'string' },
          default: ['com.openai.chatgpt', 'notion.id'],
        },
        searchQueries: {
          type: 'array',
          description: "Optional search keywords to discover Google Play apps dynamically (e.g. 'ai workspace', 'crm').",
          items: { type: 'string' },
          default: [],
        },
        maxAppsPerQuery: {
          type: 'integer',
          description: 'Maximum number of apps to discover from each keyword search query.',
          default: 5,
          minimum: 1,
          maximum: 30,
        },
        country: {
          type: 'string',
          description: "Two-letter ISO country code for Google Play storefront localization (e.g. 'us', 'gb', 'de', 'jp').",
          default: 'us',
        },
        language: {
          type: 'string',
          description: "Two-letter language code for Play Store metadata and reviews (e.g. 'en', 'es', 'fr', 'de').",
          default: 'en',
        },
        maxReviewsPerApp: {
          type: 'integer',
          description: 'Maximum number of reviews to extract per app. Set to 0 for app metadata and developer contacts only.',
          default: 20,
          minimum: 0,
          maximum: 1000,
        },
        sortBy: {
          type: 'string',
          description: 'Order in which reviews are retrieved via Google Play.',
          enum: ['most_relevant', 'newest', 'rating'],
          default: 'most_relevant',
        },
        minScore: {
          type: 'integer',
          description: 'Filter extracted reviews with star rating >= minScore (1 to 5).',
          default: 1,
          minimum: 1,
          maximum: 5,
        },
        maxScore: {
          type: 'integer',
          description: 'Filter extracted reviews with star rating <= maxScore (1 to 5).',
          default: 5,
          minimum: 1,
          maximum: 5,
        },
        includeAppMetadataOnlyIfNoReviews: {
          type: 'boolean',
          description: 'Emit an app_metadata record with developer contacts if an app has 0 matching reviews.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Number of apps to fetch concurrently.',
          default: 4,
          minimum: 1,
          maximum: 10,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'substack_creator_leads',
    slug: 'substack-creator-leads',
    title: 'Substack Creator & Newsletter Leads',
    category: 'Creators & Media',
    pricePerItemUsd: 0.002,
    description:
      'Discover Substack newsletters by category or direct URL and enrich creator socials, contact emails, and recent archive posts ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        categoryIds: {
          type: 'array',
          description:
            'Substack category IDs (4=Technology, 62=Business, 153=Finance, 96=Culture, 118=Crypto, 134=Science, 61=Design). Set [] if scraping only publicationUrls.',
          items: { type: 'integer' },
          default: [4],
        },
        publicationUrls: {
          type: 'array',
          description: 'Optional list of direct Substack publication URLs, custom domains, or creator profile URLs.',
          items: { type: 'string' },
          default: [],
        },
        keywordFilter: {
          type: 'string',
          description: 'Case-insensitive keyword filter applied to publication name, description, author name, and handle.',
          default: '',
        },
        maxPublications: {
          type: 'integer',
          description: 'Maximum total number of publication lead records to extract.',
          default: 15,
          minimum: 1,
          maximum: 500,
        },
        includeRecentPosts: {
          type: 'boolean',
          description: 'Fetch the most recent archive posts (title, URL, publish date, reactions, comments) per publication.',
          default: true,
        },
        recentPostsLimit: {
          type: 'integer',
          description: 'Number of latest posts to fetch from each publication archive.',
          default: 2,
          minimum: 1,
          maximum: 20,
        },
        enrichCreatorProfiles: {
          type: 'boolean',
          description: 'Fetch /about and creator profile pages to extract verified social links and public contact emails.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum concurrent HTTP requests for publication enrichment.',
          default: 5,
          minimum: 1,
          maximum: 15,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form_d_startup_leads',
    slug: 'sec-form-d-startup-leads',
    title: 'SEC Form D Funded Startup Leads',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.0025,
    description:
      'Extract freshly funded US startups from official SEC EDGAR Form D filings including capital raised, executive names, and phone numbers ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description: "Keyword or phrase to filter SEC Form D filings via EDGAR EFTS (e.g. 'software', 'AI', 'biotech', 'fintech').",
          default: 'software',
        },
        daysBack: {
          type: 'integer',
          description: 'Number of calendar days back from today to search for Form D filings.',
          default: 30,
          minimum: 1,
          maximum: 3650,
        },
        maxFilings: {
          type: 'integer',
          description: 'Maximum number of verified Form D startup records to extract.',
          default: 20,
          minimum: 1,
          maximum: 500,
        },
        minAmountSoldUsd: {
          type: 'integer',
          description: 'Only return filings with total capital already sold >= this USD threshold (e.g. 250000).',
          default: 0,
          minimum: 0,
        },
        includeAmendments: {
          type: 'boolean',
          description: 'Include Form D/A amendment filings alongside initial Form D notices.',
          default: true,
        },
        expandDateRangeIfSparse: {
          type: 'boolean',
          description: 'Progressively expand the date window newest-first if fewer than maxFilings match within daysBack.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum concurrent SEC EDGAR XML requests (throttled for SEC fair-access compliance).',
          default: 4,
          minimum: 1,
          maximum: 5,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'yc_startup_founder_leads',
    slug: 'yc-startup-founder-leads',
    title: 'Y Combinator Startup & Founder Leads',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.002,
    description:
      'Extract Y Combinator startups by batch with enriched founder LinkedIn/X profiles, open roles, and hiring signals ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        batches: {
          type: 'array',
          description: "Y Combinator batch codes or full names (e.g. 'W25', 'F24', 'S24'). Set [] for all batches.",
          items: { type: 'string' },
          default: ['W25', 'F24', 'S24'],
        },
        industryFilter: {
          type: 'string',
          description: "Case-insensitive filter matched against industries, tags, and one-liner (e.g. 'B2B', 'AI', 'Fintech').",
          default: '',
        },
        hiringOnly: {
          type: 'boolean',
          description: 'When enabled, extract only Y Combinator startups currently flagged as actively hiring.',
          default: false,
        },
        maxCompanies: {
          type: 'integer',
          description: 'Maximum number of Y Combinator startup lead records to extract and enrich.',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
        enrichFounders: {
          type: 'boolean',
          description: 'Fetch each startup profile page to extract founder LinkedIn/X, bio, company socials, and open jobs.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of concurrent HTTP requests for YC detail page enrichment.',
          default: 8,
          minimum: 1,
          maximum: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'domain_contact_tech_leads',
    slug: 'domain-contact-tech-leads',
    title: 'B2B Domain Contact & Tech Stack Enricher',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.0015,
    description:
      'Enrich B2B domains with verified emails, phone numbers, social links, and 35+ SaaS/CMS/payment tech stack detections ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        domains: {
          type: 'array',
          description: "List of B2B/SaaS/DTC domains (e.g. 'stripe.com') or full URLs (e.g. 'https://linear.app') to enrich.",
          items: { type: 'string' },
          default: ['stripe.com', 'linear.app', 'vercel.com', 'supabase.com'],
        },
        crawlContactPages: {
          type: 'boolean',
          description: 'Crawl root homepage plus up to 3 discovered /contact, /about, or /impressum subpages per domain.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of target domains enriched concurrently.',
          default: 6,
          minimum: 1,
          maximum: 20,
        },
      },
      required: ['domains'],
    },
  },
  {
    toolName: 'chrome_webstore_intel',
    slug: 'chrome-webstore-intel',
    title: 'Chrome Web Store Extension & Acquisition Intel',
    category: 'App Store & Mobile',
    pricePerItemUsd: 0.0015,
    description:
      'Extract Chrome Web Store extension stats, publisher emails, and staleness deal-sourcing flags for Micro-PE acquisition research ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQueries: {
          type: 'array',
          description: "Keywords to search on Chrome Web Store (e.g. 'productivity', 'seo', 'crm').",
          items: { type: 'string' },
          default: ['productivity', 'seo'],
        },
        extensionIds: {
          type: 'array',
          description: 'Optional list of 32-character Chrome Web Store extension IDs or full chromewebstore.google.com URLs.',
          items: { type: 'string' },
          default: [],
        },
        maxExtensionsPerQuery: {
          type: 'integer',
          description: 'Maximum number of extensions to discover and scrape per search query.',
          default: 15,
          minimum: 1,
          maximum: 100,
        },
        minUsers: {
          type: 'integer',
          description: 'Only output extensions with usersCount >= minUsers.',
          default: 0,
          minimum: 0,
        },
        staleOnly: {
          type: 'boolean',
          description: 'When enabled, emit only extensions flagged as isStaleOpportunity.',
          default: false,
        },
        staleMinUsers: {
          type: 'integer',
          description: 'Minimum active users required to flag an extension as isStaleOpportunity.',
          default: 10000,
          minimum: 0,
        },
        staleDaysThreshold: {
          type: 'integer',
          description: 'Minimum days since last update required to flag an extension as isStaleOpportunity.',
          default: 180,
          minimum: 1,
        },
        language: {
          type: 'string',
          description: "Language code for Chrome Web Store metadata (e.g. 'en', 'de', 'fr').",
          default: 'en',
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of extension detail pages fetched concurrently.',
          default: 6,
          minimum: 1,
          maximum: 15,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'clinical_trials_sponsor_leads',
    slug: 'clinical-trials-sponsor-leads',
    title: 'ClinicalTrials.gov Sponsor & PI Leads',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Query ClinicalTrials.gov API v2 for recruiting pharma/biotech sponsors, principal investigator contacts, and trial statuses ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchTerm: {
          type: 'string',
          description: "General search query matched across study titles, conditions, interventions, and sponsors (e.g. 'oncology', 'GLP-1').",
          default: 'oncology',
        },
        condition: {
          type: 'string',
          description: "Optional therapeutic indication or disease filter (e.g. 'Non-Small Cell Lung Cancer').",
          default: '',
        },
        sponsor: {
          type: 'string',
          description: "Optional pharma, biotech, or medical device sponsor filter (e.g. 'Pfizer', 'Moderna').",
          default: '',
        },
        statuses: {
          type: 'array',
          description: 'Filter studies by overallStatus (e.g. RECRUITING, NOT_YET_RECRUITING, COMPLETED). Leave empty for all.',
          items: { type: 'string' },
          default: ['RECRUITING', 'NOT_YET_RECRUITING'],
        },
        industrySponsorsOnly: {
          type: 'boolean',
          description: 'When enabled, returns only trials whose leadSponsorClass is INDUSTRY (commercial pharma/biotech).',
          default: false,
        },
        maxStudies: {
          type: 'integer',
          description: 'Maximum number of clinical trial records to extract (1 to 10,000).',
          default: 25,
          minimum: 1,
          maximum: 10000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'podcast_host_email_leads',
    slug: 'podcast-host-email-leads',
    title: 'Podcast Host Email & RSS Leads',
    category: 'Creators & Media',
    pricePerItemUsd: 0.002,
    description:
      'Discover Apple Podcasts shows by niche and parse RSS XML feeds for direct host <itunes:email> addresses and active show signals ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchTerms: {
          type: 'array',
          description: "List of podcast topics, niches, or keywords to search on Apple Podcasts (e.g. 'saas', 'b2b marketing').",
          items: { type: 'string' },
          default: ['saas', 'b2b marketing'],
        },
        country: {
          type: 'string',
          description: "Two-letter ISO 3166-1 alpha-2 store country code (e.g. 'us', 'gb', 'ca', 'au').",
          default: 'us',
        },
        maxPodcasts: {
          type: 'integer',
          description: 'Maximum number of unique podcast lead records to extract across all search terms.',
          default: 20,
          minimum: 1,
          maximum: 200,
        },
        requireEmail: {
          type: 'boolean',
          description: 'If enabled, only podcasts with a valid extracted hostEmail in their RSS feed are returned.',
          default: false,
        },
      },
      required: ['searchTerms'],
    },
  },
  {
    toolName: 'woocommerce_leads_catalog',
    slug: 'woocommerce-leads-catalog',
    title: 'WooCommerce Catalog & Store Leads',
    category: 'Ecommerce & Catalogs',
    pricePerItemUsd: 0.0018,
    description:
      'Extract WooCommerce Store REST API product catalogs plus B2B store emails, social links, and detected WordPress plugins ($1.80 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        storeUrls: {
          type: 'array',
          description: 'List of public WooCommerce store root URLs exposing the WooCommerce Store REST API v1.',
          items: { type: 'string' },
          default: ['https://www.jococups.com', 'https://www.nutribullet.com'],
        },
        maxProductsPerStore: {
          type: 'integer',
          description: 'Maximum number of products to extract per WooCommerce store.',
          default: 15,
          minimum: 1,
          maximum: 500,
        },
        enrichStoreContacts: {
          type: 'boolean',
          description: 'Fetch homepage, /wp-json/, and /contact pages to extract B2B emails, socials, and WordPress plugins.',
          default: true,
        },
      },
      required: ['storeUrls'],
    },
  },
  {
    toolName: 'google_news_pr_monitor',
    slug: 'google-news-pr-monitor',
    title: 'Google News PR & Brand Monitor',
    category: 'Creators & Media',
    pricePerItemUsd: 0.001,
    description:
      'Monitor multi-country Google News RSS feeds for PR coverage, brand mentions, funding alerts, and competitor news ($1.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        queries: {
          type: 'array',
          description: 'List of brand names, competitors, executives, or PR topics to monitor on Google News.',
          items: { type: 'string' },
          default: ['artificial intelligence funding', 'cybersecurity breach'],
        },
        country: {
          type: 'string',
          description: 'Two-letter ISO 3166-1 alpha-2 country code for the Google News edition (e.g. US, GB, DE, FR, JP).',
          default: 'US',
        },
        language: {
          type: 'string',
          description: 'Two-letter ISO 639-1 language code for Google News results (e.g. en, de, fr, es).',
          default: 'en',
        },
        timeWindow: {
          type: 'string',
          description: "Filter articles by publication recency using Google News 'when:' operator. Leave empty for any time.",
          enum: ['', '1h', '24h', '7d', '30d'],
          default: '7d',
        },
        maxArticlesPerQuery: {
          type: 'integer',
          description: 'Maximum number of articles to extract per search query (1 to 100).',
          default: 15,
          minimum: 1,
          maximum: 100,
        },
      },
      required: ['queries'],
    },
  },
  {
    toolName: 'remote_jobs_mega_feed',
    slug: 'remote-jobs-mega-feed',
    title: 'Remote Jobs Mega Feed Aggregator',
    category: 'Hiring & Jobs',
    pricePerItemUsd: 0.0012,
    description:
      'Aggregate deduplicated remote jobs across Remotive, Arbeitnow, Jobicy, and Himalayas with keyword and worldwide filters ($1.20 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sources: {
          type: 'array',
          description: 'List of remote job board sources to aggregate: remotive, arbeitnow, jobicy, himalayas.',
          items: { type: 'string' },
          default: ['remotive', 'arbeitnow', 'jobicy', 'himalayas'],
        },
        keywordFilter: {
          type: 'string',
          description: 'Optional case-insensitive keyword matched against job title, company, category, tags, or description.',
          default: '',
        },
        worldwideOnly: {
          type: 'boolean',
          description: 'When enabled, return only jobs open to applicants worldwide (no geographic restrictions).',
          default: false,
        },
        maxJobs: {
          type: 'integer',
          description: 'Maximum number of deduplicated remote job records to return across all selected boards.',
          default: 30,
          minimum: 1,
          maximum: 500,
        },
      },
      required: ['sources'],
    },
  },
  {
    toolName: 'domain_whois_dns_security',
    slug: 'domain-whois-dns-security',
    title: 'Domain WHOIS, RDAP & DNS Security Auditor',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.0015,
    description:
      'Audit B2B domains via ICANN RDAP and Google DoH for MX/SPF/DMARC email security posture and MSP lead scoring ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        domains: {
          type: 'array',
          description: 'List of domain names or URLs to audit (e.g. stripe.com, linear.app).',
          items: { type: 'string' },
          default: ['stripe.com', 'linear.app', 'vercel.com'],
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of domains audited concurrently.',
          default: 6,
          minimum: 1,
          maximum: 20,
        },
        includeHttpsProbe: {
          type: 'boolean',
          description: 'Perform a lightweight HTTPS HEAD/GET probe to detect HTTPS availability and HTTP Server header.',
          default: true,
        },
      },
      required: ['domains'],
    },
  },
  {
    toolName: 'hn_hiring_launch_leads',
    slug: 'hn-hiring-launch-leads',
    title: 'Hacker News Hiring & Show HN Launch Leads',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.0018,
    description:
      'Extract Hacker News monthly Who-Is-Hiring founder emails, Show HN startup launches, and tech stack mentions ($1.80 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          description: "Choose 'who_is_hiring', 'show_hn', or 'story_search'.",
          enum: ['who_is_hiring', 'show_hn', 'story_search'],
          default: 'who_is_hiring',
        },
        keywordFilter: {
          type: 'string',
          description: "Optional keyword or tech stack filter (e.g. 'Python', 'AI', 'Rust', 'YC').",
          default: '',
        },
        remoteOnly: {
          type: 'boolean',
          description: "When enabled in 'who_is_hiring' mode, only return hiring leads that support remote work.",
          default: false,
        },
        maxItems: {
          type: 'integer',
          description: 'Maximum number of structured leads to extract.',
          default: 25,
          minimum: 1,
          maximum: 500,
        },
        storyId: {
          type: 'string',
          description: "Optional HN item ID to scrape a specific monthly 'Who is hiring?' thread.",
          default: '',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'us_federal_contract_leads',
    slug: 'us-federal-contract-leads',
    title: 'US Federal Contract Award Leads (USAspending)',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Query official USAspending.gov data for US Federal Government contract winners, obligated amounts, agencies, and NAICS codes ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        keywords: {
          type: 'array',
          description: "Keywords to match against federal contract award descriptions (e.g. ['software', 'cybersecurity', 'cloud']).",
          items: { type: 'string' },
          default: ['software'],
        },
        startDate: {
          type: 'string',
          description: 'Start of the award date window in YYYY-MM-DD format.',
          default: '2026-01-01',
        },
        endDate: {
          type: 'string',
          description: 'End of the date window in YYYY-MM-DD format. Leave blank to default to today (UTC).',
          default: '',
        },
        minAwardAmountUsd: {
          type: 'integer',
          description: 'Filter for contract awards with total obligated amount >= this USD threshold.',
          default: 50000,
          minimum: 0,
        },
        maxAwards: {
          type: 'integer',
          description: 'Maximum number of US federal contract award records to retrieve.',
          default: 25,
          minimum: 1,
          maximum: 5000,
        },
        awardingAgency: {
          type: 'string',
          description: "Optional top-tier federal agency name filter (e.g. 'Department of Defense').",
          default: '',
        },
        placeOfPerformanceState: {
          type: 'string',
          description: "Optional 2-letter US state code filter for primary place of performance (e.g. 'VA', 'CA').",
          default: '',
        },
        sortBy: {
          type: 'string',
          description: 'USAspending.gov field used to sort returned contract awards.',
          enum: ['Award Amount', 'Start Date', 'End Date'],
          default: 'Award Amount',
        },
        sortOrder: {
          type: 'string',
          description: 'Sort direction for contract award results.',
          enum: ['desc', 'asc'],
          default: 'desc',
        },
      },
      required: ['keywords'],
    },
  },
  {
    toolName: 'youtube_video_intel_api',
    slug: 'youtube-video-intel-api',
    title: 'YouTube Video, Sponsor & Creator Intel',
    category: 'Creators & Media',
    pricePerItemUsd: 0.0012,
    description:
      'Extract YouTube video metadata, caption languages, sponsor outbound links, and creator contact emails ($1.20 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQueries: {
          type: 'array',
          description: 'List of YouTube search queries to discover videos and enrich metadata, sponsor links, and creator emails.',
          items: { type: 'string' },
          default: ['mcp server tutorial', 'b2b cold email clay'],
        },
        videoIds: {
          type: 'array',
          description: 'Optional list of specific 11-character YouTube video IDs or full youtube.com/youtu.be URLs.',
          items: { type: 'string' },
          default: [],
        },
        maxVideosPerQuery: {
          type: 'integer',
          description: 'Maximum number of search results to enrich per query (1 to 50).',
          default: 8,
          minimum: 1,
          maximum: 50,
        },
        language: {
          type: 'string',
          description: "Two-letter language code passed to YouTube (hl parameter), e.g. 'en', 'de', 'es'.",
          default: 'en',
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum number of concurrent HTTP requests to YouTube watch pages.',
          default: 5,
          minimum: 1,
          maximum: 15,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_recalls_intel',
    slug: 'openfda-recalls-intel',
    title: 'OpenFDA Recalls & Compliance Intel',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0022,
    description:
      'Query official OpenFDA enforcement feeds for drug, medical device, and food recalls with hazard classification filters ($2.20 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        categories: {
          type: 'array',
          description: 'OpenFDA enforcement categories to query: drug, device, food.',
          items: { type: 'string' },
          default: ['drug', 'device'],
        },
        statusFilter: {
          type: 'string',
          description: 'Optional recall status filter: Ongoing, Completed, or Terminated. Leave blank for all.',
          default: '',
        },
        classificationFilter: {
          type: 'string',
          description: 'Optional FDA hazard classification filter: Class I, Class II, or Class III. Leave blank for all.',
          default: '',
        },
        searchTerm: {
          type: 'string',
          description: 'Optional keyword or OpenFDA Lucene query (e.g. firm name, product keyword, allergen).',
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description: 'Total maximum number of recall records to extract across all selected categories.',
          default: 25,
          minimum: 1,
          maximum: 10000,
        },
      },
      required: ['categories'],
    },
  },
  {
    toolName: 'devtools_maintainer_leads',
    slug: 'devtools-maintainer-leads',
    title: 'OSS Maintainer & DevTools Leads',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract npm, PyPI, and Docker Hub open-source package maintainer emails, GitHub repositories, and download stats ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description: "Keyword or technology topic to search on npm Registry and Docker Hub (e.g. 'mcp', 'langchain', 'postgres').",
          default: 'mcp',
        },
        ecosystems: {
          type: 'array',
          description: "List of ecosystems to search using searchQuery: 'npm', 'dockerhub', 'pypi'.",
          items: { type: 'string' },
          default: ['npm', 'dockerhub'],
        },
        pypiPackages: {
          type: 'array',
          description: 'Specific PyPI package names to enrich via the official PyPI JSON API.',
          items: { type: 'string' },
          default: ['httpx', 'fastapi', 'pydantic'],
        },
        maxItems: {
          type: 'integer',
          description: 'Maximum total number of OSS maintainer lead records to return.',
          default: 25,
          minimum: 1,
          maximum: 500,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'arxiv_openalex_researchers',
    slug: 'arxiv-openalex-researchers',
    title: 'ArXiv & OpenAlex Researcher Leads',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract AI, biotech, and deep-tech papers, researcher authors, ORCID profiles, and R&D institutions from OpenAlex and ArXiv ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description: "Keywords, research topic, or domain to search across OpenAlex and ArXiv (e.g. 'autonomous agents', 'CRISPR').",
          default: 'autonomous agents',
        },
        sources: {
          type: 'array',
          description: "Academic APIs to query: 'openalex', 'arxiv'.",
          items: { type: 'string' },
          default: ['openalex', 'arxiv'],
        },
        openAccessOnly: {
          type: 'boolean',
          description: 'When enabled, returns only open-access papers with publicly readable full text or PDF links.',
          default: false,
        },
        maxWorks: {
          type: 'integer',
          description: 'Maximum total number of research works and researcher leads to extract (1 to 200).',
          default: 25,
          minimum: 1,
          maximum: 200,
        },
      },
      required: ['searchQuery'],
    },
  },
  {
    toolName: 'dexscreener_token_intel',
    slug: 'dexscreener-token-intel',
    title: 'DexScreener Token Launch & Project Intel',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.0015,
    description:
      'Track DexScreener new crypto tokens, liquidity, trading volume, and project Website/X/Telegram/Discord links ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        feedMode: {
          type: 'string',
          description: 'Fetch newly published token profiles, search pairs by keyword, or combine both feeds.',
          enum: ['latest_profiles_and_search', 'latest_profiles', 'search'],
          default: 'latest_profiles_and_search',
        },
        searchQuery: {
          type: 'string',
          description: "Keyword, ticker, token name, or contract address used when feedMode includes search (e.g. 'ai', 'sol').",
          default: 'ai',
        },
        chainFilter: {
          type: 'string',
          description: "Optional blockchain slug filter (e.g. 'solana', 'base', 'ethereum', 'bsc', 'arbitrum').",
          default: '',
        },
        minLiquidityUsd: {
          type: 'number',
          description: 'Only return token pairs with at least this much USD pool liquidity (0 = include all).',
          default: 1000,
          minimum: 0,
        },
        maxTokens: {
          type: 'integer',
          description: 'Maximum number of unique token intelligence records to extract.',
          default: 20,
          minimum: 1,
          maximum: 500,
        },
      },
      required: ['feedMode'],
    },
  },
  {
    toolName: 'mastodon_fediverse_leads',
    slug: 'mastodon-fediverse-leads',
    title: 'Mastodon & Fediverse Creator Leads',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.0012,
    description:
      'Monitor Mastodon hashtags across Fediverse instances and extract creator profiles with verified rel=me websites ($1.20 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        hashtags: {
          type: 'array',
          description: "List of hashtags to monitor across Fediverse instances (with or without leading '#').",
          items: { type: 'string' },
          default: ['ai', 'opensource'],
        },
        instances: {
          type: 'array',
          description: 'List of public Mastodon/Fediverse instance hostnames to query (e.g. mastodon.social, fosstodon.org).',
          items: { type: 'string' },
          default: ['mastodon.social', 'fosstodon.org'],
        },
        maxPosts: {
          type: 'integer',
          description: 'Maximum number of unique deduplicated posts & creator leads to collect.',
          default: 25,
          minimum: 1,
          maximum: 2000,
        },
        minFollowers: {
          type: 'integer',
          description: 'Filter out accounts with fewer than this many followers (0 = include all).',
          default: 0,
          minimum: 0,
        },
        onlyWithWebsites: {
          type: 'boolean',
          description: 'When enabled, only return posts from creators who list at least one website in their profile fields.',
          default: false,
        },
        language: {
          type: 'string',
          description: "Optional two-letter ISO 639-1 language code filter (e.g. 'en', 'de', 'fr').",
          default: '',
        },
      },
      required: ['hashtags'],
    },
  },
  {
    toolName: 'sitemap_jsonld_extractor',
    slug: 'sitemap-jsonld-extractor',
    title: 'Universal Sitemap & Schema.org JSON-LD Extractor',
    category: 'Ecommerce & Catalogs',
    pricePerItemUsd: 0.0014,
    description:
      'Crawl robots.txt/sitemap.xml on any website and extract structured Schema.org JSON-LD products, articles, and pricing ($1.40 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        siteUrls: {
          type: 'array',
          description: 'List of root website URLs or direct XML sitemap URLs to crawl and extract Schema.org JSON-LD data from.',
          items: { type: 'string' },
          default: ['https://www.peakdesign.com', 'https://www.chubbiesshorts.com'],
        },
        urlIncludePattern: {
          type: 'string',
          description: "Optional substring or regex to filter discovered sitemap URLs (e.g. '/products/', '/blog/').",
          default: '/products/',
        },
        maxPagesPerSite: {
          type: 'integer',
          description: 'Maximum number of matched pages to fetch and extract per website.',
          default: 10,
          minimum: 1,
          maximum: 500,
        },
        maxSitemapsPerSite: {
          type: 'integer',
          description: 'Safety limit on the number of nested XML/XML.GZ sitemap files fetched per website.',
          default: 15,
          minimum: 1,
          maximum: 100,
        },
        concurrency: {
          type: 'integer',
          description: 'Maximum number of concurrent HTTP page requests.',
          default: 6,
          minimum: 1,
          maximum: 20,
        },
      },
      required: ['siteUrls'],
    },
  },
  {
    toolName: 'devto_author_sponsor_leads',
    slug: 'devto-author-sponsor-leads',
    title: 'Dev.to Technical Writer & Sponsor Leads',
    category: 'Developer & Research',
    pricePerItemUsd: 0.0015,
    description:
      'Discover top Dev.to technical writers by topic tag with GitHub, Twitter/X, website links, and engagement metrics ($1.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        tags: {
          type: 'array',
          description: 'Dev.to tags to query for top-performing technical articles (e.g. ai, webdev, python, devops).',
          items: { type: 'string' },
          default: ['ai', 'webdev'],
        },
        topDays: {
          type: 'integer',
          description: 'Number of recent days used by Dev.to to rank top articles for each tag (1 to 365).',
          default: 30,
          minimum: 1,
          maximum: 365,
        },
        maxArticles: {
          type: 'integer',
          description: 'Maximum total number of enriched article/author lead records to return.',
          default: 20,
          minimum: 1,
          maximum: 500,
        },
        minReactions: {
          type: 'integer',
          description: 'Optional minimum public reactions count required to include an article lead.',
          default: 0,
          minimum: 0,
        },
        deduplicateAuthors: {
          type: 'boolean',
          description: 'When enabled, keeps only the highest-ranked article per unique Dev.to author.',
          default: false,
        },
      },
      required: ['tags'],
    },
  },
  {
    toolName: 'sec_form4_insider_trading',
    slug: 'sec-form4-insider-trading',
    title: 'SEC Form 4 Insider Trading & Executive Transactions API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract real-time SEC EDGAR Form 4 executive buy/sell insider transactions, share prices, USD values, post-trade holdings, and 10b5-1 plan flags by ticker or EFTS search ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        tickers: {
          type: 'array',
          description:
            'Optional list of US stock ticker symbols (e.g. NVDA, AAPL). When empty, the Actor uses SEC EDGAR EFTS full-text Form 4 search across all issuers.',
          items: { type: 'string' },
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query for SEC EDGAR EFTS search (e.g. company name, insider name, or '10b5-1'). Runs market-wide EFTS search when tickers is empty, or filters filings when tickers is provided.",
          default: '',
        },
        transactionCodes: {
          type: 'array',
          description:
            'SEC Form 4 transaction codes to include: P (Open-Market Purchase), S (Open-Market Sale), A (Award/Grant), M (Exercise), F (Tax Withholding), G (Gift). Leave empty to return all codes.',
          items: { type: 'string' },
          default: ['P', 'S'],
        },
        daysBack: {
          type: 'integer',
          description: 'Lookback window in calendar days from today (UTC) based on SEC filing date.',
          default: 45,
          minimum: 1,
          maximum: 3650,
        },
        maxTransactions: {
          type: 'integer',
          description: 'Maximum number of insider transaction records to extract and charge.',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
        minTransactionValueUsd: {
          type: 'number',
          description:
            'Exclude transactions whose total USD value (shares * pricePerShare) is below this threshold. Set to 0 to include all transactions.',
          default: 0,
          minimum: 0,
        },
        includeDerivatives: {
          type: 'boolean',
          description:
            'Include Form 4 Table II derivative transactions (options, RSUs, warrants) alongside Table I non-derivative equity transactions.',
          default: true,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_13f_hedge_fund_holdings',
    slug: 'sec-13f-hedge-fund-holdings',
    title: 'SEC 13F Hedge Fund & Institutional Portfolio Holdings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Extract verified SEC EDGAR Form 13F-HR and 13F-HR/A institutional portfolio holdings by manager CIK or keyword search with USD values, CUSIPs, Put/Call options, and voting authority ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        managerCiks: {
          type: 'array',
          description:
            "List of 10-digit SEC Central Index Keys (CIKs) for institutional investment managers (e.g. '0001067983' for Berkshire Hathaway, '0001336528' for Pershing Square, '0001649339' for Scion Asset Management).",
          items: { type: 'string' },
          default: ['0001067983', '0001336528'],
        },
        searchQuery: {
          type: 'string',
          description:
            "Keyword, fund name, or security/issuer term searched via SEC EDGAR EFTS full-text index across Form 13F-HR and 13F-HR/A filings (e.g. 'Bridgewater', 'Citadel', 'NVIDIA'). When set, EFTS discovery runs alongside or instead of managerCiks.",
          default: '',
        },
        issuerFilter: {
          type: 'string',
          description:
            "Case-insensitive substring filter applied to issuerName or CUSIP (e.g. 'APPLE', 'NVIDIA', '037833100'). Leave empty to include all holdings.",
          default: '',
        },
        maxHoldingsPerFiling: {
          type: 'integer',
          description: 'Maximum number of holding rows to extract per 13F filing, sorted largest USD position first.',
          default: 25,
          minimum: 1,
          maximum: 5000,
        },
        maxFilings: {
          type: 'integer',
          description: 'Maximum number of Form 13F-HR / 13F-HR/A filings to inspect across the specified manager CIKs or EFTS search results.',
          default: 2,
          minimum: 1,
          maximum: 100,
        },
        minPositionValueUsd: {
          type: 'integer',
          description:
            'Only return holdings with normalized market value >= this exact USD amount (e.g. 1000000 for $1M+ positions, or 0 for all holdings).',
          default: 0,
          minimum: 0,
        },
        includeAmendments: {
          type: 'boolean',
          description: 'Include Form 13F-HR/A amendment filings alongside original 13F-HR holdings reports.',
          default: true,
        },
        maxConcurrency: {
          type: 'integer',
          description: 'Maximum concurrent SEC EDGAR HTTP requests (1-5, globally throttled below 5 requests/second for SEC fair-access compliance).',
          default: 3,
          minimum: 1,
          maximum: 5,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_8k_material_events',
    slug: 'sec-8k-material-events',
    title: 'SEC Form 8-K Material Events, M&A & Exec Changes API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract real-time SEC EDGAR Form 8-K material corporate events including M&A agreements (Item 1.01/2.01), cybersecurity incidents (Item 1.05), and executive changes (Item 5.02) by ticker or EFTS search ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        tickers: {
          type: 'array',
          description:
            'List of US stock ticker symbols (e.g. NVDA, MSFT, AAPL) or 10-digit CIKs. Leave empty ([]) to run a market-wide SEC EDGAR EFTS search across all filers.',
          items: { type: 'string' },
          default: ['NVDA', 'MSFT', 'AAPL'],
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query for SEC EDGAR EFTS search (e.g. 'cybersecurity', 'merger', or 'credit agreement'). Empty string fetches latest 8-K filings.",
          default: '',
        },
        itemFilter: {
          type: 'array',
          description:
            'Optional list of SEC Form 8-K Item codes to keep (e.g. 1.01, 1.05, 2.01, 2.02, 5.02, 7.01, 8.01). Leave empty ([]) to return all 8-K items.',
          items: { type: 'string' },
          default: [],
        },
        daysBack: {
          type: 'integer',
          description: 'Lookback window in calendar days from today (UTC) based on SEC filing date.',
          default: 60,
          minimum: 1,
          maximum: 3650,
        },
        maxFilings: {
          type: 'integer',
          description: 'Maximum number of SEC Form 8-K filing records to extract and charge.',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'worldbank_procurement_tenders',
    slug: 'worldbank-procurement-tenders',
    title: 'World Bank Global Procurement Tenders & Contract Awards API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live World Bank public procurement tenders, RFPs, expressions of interest, and contract awards with parsed agency emails, phones, budgets, deadlines, and awarded bidders ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Keyword query to search across World Bank procurement notices, project titles, bid descriptions, and tender documents (e.g. 'software', 'cybersecurity', 'solar', 'bridge'). Leave empty to retrieve the latest notices globally.",
          default: 'software',
        },
        noticeTypes: {
          type: 'array',
          description:
            "Optional filter by notice type(s). Supported values: 'Invitation for Bids', 'Request for Expression of Interest', 'Contract Award', 'General Procurement Notice', 'Invitation for Prequalification'. Leave empty to include all notice types.",
          items: { type: 'string' },
          default: [],
        },
        countryFilter: {
          type: 'string',
          description:
            "Optional World Bank project country or region name filter (e.g. 'India', 'Rwanda', 'Indonesia', 'Brazil', 'Kenya'). Leave empty to search all countries.",
          default: '',
        },
        procurementGroups: {
          type: 'array',
          description:
            "Optional filter by procurement group code(s): 'GO' (Goods), 'CW' (Works), 'CS' (Consulting Services), 'NC' (Non-consulting Services). Leave empty for all groups.",
          items: { type: 'string' },
          default: [],
        },
        maxNotices: {
          type: 'integer',
          description: 'Maximum number of procurement notices to extract and push to the dataset.',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'eu_ted_public_tenders',
    slug: 'eu-ted-public-tenders',
    title: 'EU TED Public Procurement Tenders & Contracts API (v3)',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Search official EU Tenders Electronic Daily (TED API v3) public procurement notices and contract awards with buyer emails, submission URLs, CPV codes, contract values, deadlines, and winner intelligence ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Plain keyword/phrase (automatically wrapped into TED v3 expert syntax, e.g. 'software', 'cloud computing', 'cybersecurity') OR a raw TED Expert Search query containing operators like '~', '=', '>=', '<=', 'IN', 'AND', or 'OR' (e.g. 'FT~software AND CY=DEU'). Leave empty to pull latest notices matching your filters.",
          default: 'software',
        },
        countryCode: {
          type: 'string',
          description:
            "Optional ISO 3166-1 alpha-3 buyer country code (e.g. 'DEU', 'FRA', 'POL', 'ESP', 'NLD') or comma-separated list (e.g. 'DEU,FRA'). Common 2-letter EU codes like 'DE' or 'FR' are also automatically mapped.",
          default: '',
        },
        cpvCodes: {
          type: 'array',
          description:
            "Optional Common Procurement Vocabulary (CPV) 8-digit classification codes to filter by (e.g. '48000000' for software packages, '72000000' for IT services).",
          items: { type: 'string' },
          default: [],
        },
        activeOnly: {
          type: 'boolean',
          description:
            "When enabled, searches TED's ACTIVE scope and filters to open competition tenders (form-type=competition) unless overridden by your raw expert query. Disable to search all notices including historical tenders and contract award notices with winners.",
          default: true,
        },
        daysBack: {
          type: 'integer',
          description:
            'Lookback window in calendar days from today for the notice publication date (PD>=YYYYMMDD). Ignored if your raw expert query already specifies a PD date filter.',
          default: 60,
          minimum: 1,
          maximum: 3650,
        },
        maxNotices: {
          type: 'integer',
          description: 'Maximum number of EU TED notices to extract and push to the dataset.',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nvd_cisa_kev_vuln_intel',
    slug: 'nvd-cisa-kev-vuln-intel',
    title: 'NVD CVE 2.0, CISA KEV & EPSS Vulnerability Compliance API',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.0025,
    description:
      'Defensive CISO/SOC/GRC vulnerability compliance feed uniting NIST NVD CVE 2.0 CVSS/CPE/CWE metadata, CISA KEV remediation deadlines & ransomware flags, and FIRST.org EPSS probabilities ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        onlyCisaKev: {
          type: 'boolean',
          description: "Restrict results to vulnerabilities listed in CISA's Known Exploited Vulnerabilities (KEV) catalog.",
          default: true,
        },
        minCvssScore: {
          type: 'number',
          description: 'Filter vulnerabilities with CVSS base score greater than or equal to this threshold (0.0 to 10.0).',
          default: 7.0,
          minimum: 0,
          maximum: 10,
        },
        maxResults: {
          type: 'integer',
          description: 'Maximum number of enriched defensive vulnerability records to return.',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
        keywordSearch: {
          type: 'string',
          description:
            "Optional NVD keyword query (e.g., vendor, product, or technology such as 'openssl', 'microsoft', 'fortinet'). Leave empty for latest vulnerabilities.",
          default: '',
        },
        includeEpss: {
          type: 'boolean',
          description: 'Enrich matched CVEs with live Exploit Prediction Scoring System (EPSS) probabilities and percentiles from FIRST.org.',
          default: true,
        },
        cvssV3Severity: {
          type: 'string',
          description: 'Optional NIST NVD CVSS v3 severity filter. Keep ALL to filter purely by Minimum CVSS Base Score.',
          enum: ['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'],
          default: 'ALL',
        },
        cveId: {
          type: 'string',
          description: 'Optional exact CVE identifier to inspect (e.g., CVE-2022-32793). Overrides keyword pagination when provided.',
          default: '',
        },
        nvdApiKey: {
          type: 'string',
          description: 'Optional NIST NVD API key for higher request throughput on large exports.',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'crossref_grant_funded_labs',
    slug: 'crossref-grant-funded-labs',
    title: 'Crossref Grant-Funded R&D Labs & Principal Investigators API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.0022,
    description:
      'Extract grant-funded research labs, Principal Investigators (PIs), ORCID profiles, grant award numbers, funder DOIs, and institutional affiliations from the Crossref Works API ($2.20 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Research topic, technology, target, or disease query matched across Crossref works (e.g. 'CRISPR', 'genomics', 'machine learning', 'mRNA'). Leave empty only when filtering solely by Funder DOI.",
          default: 'CRISPR',
        },
        funderDoi: {
          type: 'string',
          description:
            "Optional Crossref Funder Registry DOI to filter works backed by a specific grant agency (e.g. '10.13039/100000002' for NIH, '10.13039/100000001' for NSF, '10.13039/501100000781' for ERC, '10.13039/100010269' for Wellcome Trust).",
          default: '',
        },
        fromPubDate: {
          type: 'string',
          description:
            "Earliest publication date filter in YYYY-MM-DD, YYYY-MM, or YYYY format (Crossref from-pub-date filter, e.g. '2025-01-01').",
          default: '2025-01-01',
        },
        requireAffiliation: {
          type: 'boolean',
          description:
            'When enabled, adds Crossref filter has-affiliation:true so every returned record includes institutional/lab affiliation metadata.',
          default: false,
        },
        maxWorks: {
          type: 'integer',
          description: 'Maximum number of grant-funded publication and lab records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'wikidata_company_entity_graph',
    slug: 'wikidata-company-entity-graph',
    title: 'Wikidata Corporate Entity Graph (LEI, ISIN, CIK, Ticker)',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.0025,
    description:
      'Resolve corporate entity graphs via Wikidata SPARQL including LEI, SEC CIK, ISIN, stock tickers, parent & subsidiary trees, headquarters, industries, and official websites ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        tickers: {
          type: 'array',
          description: 'Stock ticker symbols to resolve via Wikidata P249 and exchange qualifiers P414/P249 (e.g., AAPL, MSFT, NVDA).',
          items: { type: 'string' },
          default: [],
        },
        companyNames: {
          type: 'array',
          description: 'Company names to search via Wikidata wbsearchentities with corporate disambiguation (e.g., Stripe, SpaceX, TSMC).',
          items: { type: 'string' },
          default: [],
        },
        discoverMode: {
          type: 'boolean',
          description:
            'If resolved entity count is below maxCompanies, supplement with top Wikidata corporations carrying both SEC CIK (P5531) and LEI (P1278).',
          default: true,
        },
        maxCompanies: {
          type: 'integer',
          description: 'Maximum number of enriched corporate entity records to emit.',
          default: 20,
          minimum: 1,
          maximum: 500,
        },
        requireLeiAndCik: {
          type: 'boolean',
          description: 'Filter output records to include only entities with both a Legal Entity Identifier (P1278) and an SEC CIK (P5531).',
          default: false,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'apple_podcasts_episode_sponsors',
    slug: 'apple-podcasts-episode-sponsors',
    title: 'Apple Podcasts Episode Sponsor, Promo Code & URL Extractor',
    category: 'Creators & Media',
    pricePerItemUsd: 0.0025,
    description:
      'Extract podcast episode sponsors, clean sponsor domains, promo codes, tracking URLs, host emails, and ad-read snippets from Apple Podcasts and live RSS XML feeds ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchTerms: {
          type: 'array',
          description:
            "List of podcast names or topics to search via the iTunes Podcast Search API (e.g., 'My First Million', 'The Tim Ferriss Show', 'Acquired', 'Lex Fridman').",
          items: { type: 'string' },
          default: ['My First Million', 'The Tim Ferriss Show'],
        },
        rssFeedUrls: {
          type: 'array',
          description: 'Optional list of direct podcast RSS XML feed URLs to parse alongside or instead of iTunes search results.',
          items: { type: 'string' },
          default: [],
        },
        country: {
          type: 'string',
          description: "Two-letter ISO country code for Apple Podcasts search (e.g., 'us', 'gb', 'ca', 'au').",
          default: 'us',
        },
        maxPodcastsPerTerm: {
          type: 'integer',
          description: 'Maximum number of unique podcasts to resolve per search term from Apple Podcasts.',
          default: 2,
          minimum: 1,
          maximum: 50,
        },
        maxEpisodesPerPodcast: {
          type: 'integer',
          description: 'Maximum number of most recent RSS episodes to inspect per podcast feed.',
          default: 15,
          minimum: 1,
          maximum: 200,
        },
        onlySponsoredEpisodes: {
          type: 'boolean',
          description: 'When enabled, only episodes with detected sponsor URLs, sponsor domains, or promo codes are emitted.',
          default: true,
        },
        resolveSponsorRedirects: {
          type: 'boolean',
          description:
            'When enabled, resolves 1-hop HTTP redirect headers for podcast-owned sponsor shortlinks (such as link.<host>/...) to uncover the underlying advertiser domain.',
          default: true,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'chrome_firefox_addon_cross_market',
    slug: 'chrome-firefox-addon-cross-market',
    title: 'Firefox & Cross-Market Browser Extension Deal Sourcing API',
    category: 'App Store & Mobile',
    pricePerItemUsd: 0.002,
    description:
      'Extract Firefox Add-ons intelligence from Mozilla AMO v5 with optional Chrome Web Store cross-market availability checks, Micro-PE staleness & permission flags, and developer leads ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQueries: {
          type: 'array',
          description:
            'Keywords to search on Mozilla Add-ons (e.g. \'productivity\', \'seo\', \'privacy\'). Pass an empty string ("") inside the list to fetch top Firefox extensions globally.',
          items: { type: 'string' },
          default: ['productivity', 'seo'],
        },
        category: {
          type: 'string',
          description:
            "Optional Mozilla Add-ons category slug to narrow results (e.g. 'web-development', 'privacy-security', 'search-tools', 'shopping').",
          default: '',
        },
        sortBy: {
          type: 'string',
          description: 'Mozilla Add-ons API v5 sort order.',
          enum: ['users', 'rating', 'updated', 'hotness'],
          default: 'users',
        },
        minDailyUsers: {
          type: 'integer',
          description: 'Only emit extensions with averageDailyUsers >= minDailyUsers.',
          default: 1000,
          minimum: 0,
        },
        maxAddonsPerQuery: {
          type: 'integer',
          description: 'Maximum number of matching Firefox extensions to collect per search query.',
          default: 15,
          minimum: 1,
          maximum: 100,
        },
        checkChromeStore: {
          type: 'boolean',
          description:
            'When enabled, performs a gently rate-limited lookup on Chrome Web Store public search to detect whether a matching Chrome extension exists.',
          default: false,
        },
        staleOnly: {
          type: 'boolean',
          description: 'When enabled, output only extensions flagged with staleHighTrafficFlag=true.',
          default: false,
        },
        staleMinUsers: {
          type: 'integer',
          description: 'Minimum averageDailyUsers threshold used to compute staleHighTrafficFlag.',
          default: 10000,
          minimum: 0,
        },
        staleDaysThreshold: {
          type: 'integer',
          description: 'Minimum daysSinceLastUpdate threshold used to compute staleHighTrafficFlag.',
          default: 180,
          minimum: 1,
        },
        locale: {
          type: 'string',
          description:
            'Preferred locale code for localized extension names, summaries, and support URLs (falls back to default_locale or first available).',
          default: 'en-US',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nih_reporter_biotech_grants',
    slug: 'nih-reporter-biotech-grants',
    title: 'NIH RePORTER Funded Biotech Labs & PI Grants API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.003,
    description:
      'Extract NIH RePORTER funded biotech labs, Principal Investigators (PIs), SBIR/STTR small-business awards, grant dollar amounts, abstracts, and institution locations via the official NIH RePORTER v2 API ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Research keyword, modality, target, or therapeutic area matched across NIH RePORTER titles, abstracts, and terms (e.g., 'CRISPR', 'mRNA', 'CAR-T', 'monoclonal antibody'). Leave empty to retrieve latest grants matching the remaining filters.",
          default: 'CRISPR',
        },
        fiscalYears: {
          type: 'array',
          description: 'List of federal fiscal years to include (e.g., [2025, 2026]). Leave empty ([]) to search across all available fiscal years.',
          items: { type: 'integer' },
          default: [2025, 2026],
        },
        minAwardAmountUsd: {
          type: 'integer',
          description:
            'Minimum total annual NIH grant award amount in USD (e.g., 100000 for $100k+ funded labs). Set to 0 to include all award amounts.',
          default: 100000,
          minimum: 0,
          maximum: 2000000000,
        },
        smallBusinessOnly: {
          type: 'boolean',
          description:
            'When enabled, restricts results exclusively to SBIR/STTR commercial biotech grants (activity codes R41, R42, R43, and R44).',
          default: false,
        },
        maxProjects: {
          type: 'integer',
          description: 'Maximum number of NIH RePORTER grant records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'federal_register_reg_intel',
    slug: 'federal-register-reg-intel',
    title: 'US Federal Register Rules, Executive Orders & Dockets API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US Federal Register Final Rules, Proposed Rules, Executive Orders, Notices, CFR citations, agency slugs, dockets, RINs, and public comment deadlines ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Full-text search query across US Federal Register documents (e.g., 'artificial intelligence', 'semiconductor', 'cybersecurity', 'PFAS'). Leave empty to retrieve all recent documents matching your filters.",
          default: 'artificial intelligence',
        },
        documentTypes: {
          type: 'array',
          description:
            'Federal Register document type codes to include: RULE (Final Rules), PRORULE (Proposed Rules), PRESDOCU (Presidential Documents / Executive Orders), NOTICE (Notices). Leave empty to include all document types.',
          items: { type: 'string' },
          default: ['RULE', 'PRORULE'],
        },
        daysBack: {
          type: 'integer',
          description: 'Include Federal Register documents published within the last N days.',
          default: 180,
          minimum: 1,
          maximum: 3650,
        },
        maxDocuments: {
          type: 'integer',
          description: 'Maximum number of normalized regulatory intelligence records to return (1 to 2000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
        agencies: {
          type: 'array',
          description:
            "Optional list of Federal Register agency slugs to filter by (e.g., 'food-and-drug-administration', 'securities-and-exchange-commission', 'environmental-protection-agency').",
          items: { type: 'string' },
          default: [],
        },
        cfrTitle: {
          type: 'string',
          description:
            "Optional Code of Federal Regulations title number (1-50, e.g., '15', '17', '21', '45'). Leave blank for all CFR titles.",
          default: '',
        },
        significantOnly: {
          type: 'boolean',
          description: 'Restrict results to rules flagged as significant under Executive Order 12866.',
          default: false,
        },
        openCommentsOnly: {
          type: 'boolean',
          description: 'Restrict results to documents whose public comment deadline has not yet closed (daysUntilCommentsClose >= 0).',
          default: false,
        },
        sortOrder: {
          type: 'string',
          description: 'Sort order returned by the Federal Register API.',
          enum: ['newest', 'relevance', 'oldest'],
          default: 'newest',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'epa_echo_compliance_intel',
    slug: 'epa-echo-compliance-intel',
    title: 'US EPA ECHO Facility Violations & Enforcement Intel API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Query live US EPA ECHO Clean Water Act (ICIS-NPDES) facility violations, significant noncompliance flags, formal enforcement actions, penalties, SIC/NAICS codes, and geolocation ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        states: {
          type: 'array',
          description:
            "Two-letter USPS state or territory abbreviations to query (e.g., 'CA', 'TX', 'NY', 'LA', 'OH'). Multiple states are queried cleanly and interleaved up to maxFacilities.",
          items: { type: 'string' },
          default: ['CA', 'TX'],
        },
        onlyWithViolations: {
          type: 'boolean',
          description: 'Restrict results to facilities with at least 1 quarter in noncompliance over the past 3 years (EPA ECHO p_qiv=GE1).',
          default: true,
        },
        facilityNameFilter: {
          type: 'string',
          description:
            "Optional case-insensitive facility name filter (EPA ECHO p_fn, e.g., 'REFINERY', 'CHEVRON', 'WWTP'). Leave empty for all matching facilities.",
          default: '',
        },
        maxFacilities: {
          type: 'integer',
          description: 'Maximum number of facility compliance records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
        sortBy: {
          type: 'string',
          description: 'EPA ECHO server-side sort criterion when retrieving paginated facility rows.',
          enum: ['totalPenalties', 'quartersInNoncompliance', 'formalEnforcementActions', 'facilityName'],
          default: 'totalPenalties',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_maude_device_events',
    slug: 'openfda-maude-device-events',
    title: 'OpenFDA MAUDE Medical Device Adverse Events & Manufacturers',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Query the official OpenFDA MAUDE database for medical device malfunctions, injuries, deaths, manufacturers, CDRH product codes, device class, and clinical problem narratives ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Keyword, device brand/generic name, manufacturer, or OpenFDA Lucene query (e.g., 'insulin pump', 'pacemaker', 'Omnipod'). Leave empty to retrieve latest reports across all devices.",
          default: 'insulin pump',
        },
        eventType: {
          type: 'string',
          description:
            'Optional FDA MAUDE event classification filter: Malfunction, Injury, Death, or Other. Leave empty to include all event types.',
          default: '',
        },
        maxEvents: {
          type: 'integer',
          description: 'Maximum number of normalized MAUDE device adverse event records to extract and charge.',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
        manufacturerName: {
          type: 'string',
          description:
            "Optional device manufacturer name filter (e.g., 'Tandem Diabetes Care', 'Insulet Corporation', 'Boston Scientific Corporation').",
          default: '',
        },
        productCode: {
          type: 'string',
          description: "Optional 3-letter FDA CDRH device product code filter (e.g., 'QFG', 'OZO', 'LWS').",
          default: '',
        },
        dateFrom: {
          type: 'string',
          description: 'Optional inclusive start date for FDA report receipt (YYYY-MM-DD or YYYYMMDD).',
          default: '',
        },
        dateTo: {
          type: 'string',
          description: 'Optional inclusive end date for FDA report receipt (YYYY-MM-DD or YYYYMMDD).',
          default: '',
        },
        openfdaApiKey: {
          type: 'string',
          description: 'Optional open.fda.gov API key for higher request rate limits on large regulatory exports.',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'clinicaltrials_gov_biotech',
    slug: 'clinicaltrials-gov-biotech',
    title: 'ClinicalTrials.gov Biotech Pipeline & Sites API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.004,
    description:
      'Extract live ClinicalTrials.gov v2 biotech pipeline trials, drug interventions, lead sponsors, collaborators, enrollment counts, phase filters, study URLs, investigator contacts, and trial site countries ($4.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchTerm: {
          type: 'string',
          description:
            'Keyword, drug modality, target, or therapeutic mechanism matched across ClinicalTrials.gov study records (e.g., \'GLP-1\', \'CRISPR\', \'ADC\', \'tirzepatide\'). Leave empty ("") to ignore.',
          default: 'GLP-1',
        },
        condition: {
          type: 'string',
          description:
            'Optional disease or indication filter (e.g., \'Obesity\', \'Non-Small Cell Lung Cancer\', \'Type 2 Diabetes\', \'NASH\'). Leave empty ("") to search all conditions.',
          default: '',
        },
        sponsor: {
          type: 'string',
          description:
            'Optional pharma, biotech, or academic sponsor filter (e.g., \'Eli Lilly\', \'Novo Nordisk\', \'Pfizer\', \'Moderna\'). Leave empty ("") to include all sponsors.',
          default: '',
        },
        overallStatus: {
          type: 'string',
          description:
            'Comma-separated ClinicalTrials.gov recruitment statuses (e.g., \'RECRUITING\', \'RECRUITING,ACTIVE_NOT_RECRUITING\', \'NOT_YET_RECRUITING\'). Leave empty ("") to include all statuses.',
          default: 'RECRUITING',
        },
        phases: {
          type: 'array',
          description:
            "Optional list of trial phases to filter via ClinicalTrials.gov advanced query syntax (e.g., ['PHASE2', 'PHASE3']). Supported values: EARLY_PHASE1, PHASE1, PHASE2, PHASE3, PHASE4, NA. Leave empty ([]) to include all phases.",
          items: { type: 'string' },
          default: [],
        },
        maxStudies: {
          type: 'integer',
          description: 'Maximum number of ClinicalTrials.gov study records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_xbrl_financial_facts',
    slug: 'sec-xbrl-financial-facts',
    title: 'SEC EDGAR XBRL Company Facts & Financials API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract normalized SEC EDGAR XBRL company financial facts (revenues, net income, operating income, EPS, assets, cash) from official 10-K and 10-Q filings via data.sec.gov by ticker/CIK, XBRL concept, and fiscal year ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        tickers: {
          type: 'array',
          description: 'List of US stock ticker symbols (e.g., AAPL, NVDA, MSFT) or 10-digit SEC CIK strings (e.g., 0000320193).',
          items: { type: 'string' },
          default: ['AAPL', 'NVDA'],
        },
        concepts: {
          type: 'array',
          description:
            'US-GAAP, IFRS, or DEI XBRL concept names to extract (e.g., Revenues, NetIncomeLoss, Assets, EarningsPerShareDiluted). Leave empty ([]) to extract top core financial concepts.',
          items: { type: 'string' },
          default: [
            'Revenues',
            'RevenueFromContractWithCustomerExcludingAssessedTax',
            'NetIncomeLoss',
            'OperatingIncomeLoss',
            'Assets',
            'CashAndCashEquivalentsAtCarryingValue',
            'EarningsPerShareDiluted',
          ],
        },
        forms: {
          type: 'array',
          description: 'SEC filing form types to include (e.g., 10-K, 10-Q, 10-K/A, 20-F). Leave empty ([]) to include all available forms.',
          items: { type: 'string' },
          default: ['10-K', '10-Q'],
        },
        minFiscalYear: {
          type: 'integer',
          description: 'Minimum fiscal year (fy) of XBRL financial facts to return (2009 to 2030).',
          default: 2024,
          minimum: 2009,
          maximum: 2030,
        },
        maxFacts: {
          type: 'integer',
          description:
            'Maximum number of normalized XBRL financial fact records to extract and push to the dataset (1 to 5,000), distributed cleanly across requested tickers.',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'usaspending_gov_contracts',
    slug: 'usaspending-gov-contracts',
    title: 'USAspending.gov Federal Contracts & Awards API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.003,
    description:
      'Extract US federal government contracts, prime recipients, dollar award amounts, NAICS codes, awarding agencies, performance locations, and contract descriptions via the official USAspending.gov v2 API ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        daysBack: {
          type: 'integer',
          description: 'Number of calendar days back from today (UTC) for the contract action time period filter (1 to 3,650 days).',
          default: 365,
          minimum: 1,
          maximum: 3650,
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword filter matched across contract descriptions and awards (e.g., 'cybersecurity', 'AI', 'aerospace'). Leave empty to extract top federal awards matching the remaining filters.",
          default: '',
        },
        minAwardAmountUsd: {
          type: 'number',
          description:
            'Minimum total contract award amount in USD (e.g., 100000 for $100k+ federal awards). Set to 0 to include all award amounts.',
          default: 100000,
          minimum: 0,
          maximum: 100000000000,
        },
        awardTypeCodes: {
          type: 'array',
          description:
            "USAspending award type codes to query. Default ['A', 'B', 'C', 'D'] covers federal procurement contracts (BPA Calls, Purchase Orders, Delivery Orders, Definitive Contracts). Also supports IDV codes (IDV_A..IDV_E) or assistance codes (02..11).",
          items: { type: 'string' },
          default: ['A', 'B', 'C', 'D'],
        },
        naicsCodes: {
          type: 'array',
          description:
            "Optional 2-to-6 digit NAICS industry classification codes to filter awards (e.g., '541512' for Computer Systems Design, '336411' for Aircraft Manufacturing, '541715' for R&D). Leave empty ([]) to include all industries.",
          items: { type: 'string' },
          default: [],
        },
        maxAwards: {
          type: 'integer',
          description: 'Maximum number of USAspending.gov award records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'cms_open_payments_pharma',
    slug: 'cms-open-payments-pharma',
    title: 'CMS Open Payments Pharma & MedTech Payments API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.003,
    description:
      'Extract US CMS Open Payments (Sunshine Act) pharma and MedTech payments to physicians, non-physician practitioners, and teaching hospitals including NPI, specialty, payer, drug/device name, NDC/PDI, nature of payment, and exact USD amounts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        programYear: {
          type: 'integer',
          description:
            'CMS Open Payments program reporting year to query (2016 to 2030). Automatically discovers the corresponding DKAN dataset ID via the CMS metastore.',
          default: 2025,
          minimum: 2016,
          maximum: 2030,
        },
        payerName: {
          type: 'string',
          description:
            "Optional pharma manufacturer or MedTech GPO name substring (e.g., 'PFIZER', 'ELI LILLY', 'MEDTRONIC'). Leave empty to query across all reporting payers.",
          default: 'PFIZER',
        },
        recipientState: {
          type: 'string',
          description: "Optional 2-letter US state code filter for the covered recipient (e.g., 'CA', 'NY', 'MA'). Leave empty for all states.",
          default: '',
        },
        specialty: {
          type: 'string',
          description:
            "Optional physician or practitioner taxonomy keyword matched against primary specialty (e.g., 'Oncology', 'Cardiology', 'Surgery'). Leave empty for all specialties.",
          default: '',
        },
        drugOrDeviceName: {
          type: 'string',
          description:
            "Optional drug, biological, medical device, or supply name substring (e.g., 'ELIQUIS', 'VYNDAMAX', 'MINIMED'). Leave empty for all products.",
          default: '',
        },
        minAmountUsd: {
          type: 'number',
          description: 'Minimum payment or transfer-of-value amount in USD (0 to 100,000,000). Set to 0 to include all payment amounts.',
          default: 100,
          minimum: 0,
          maximum: 100000000,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized CMS Open Payments records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'fdic_bank_financials',
    slug: 'fdic-bank-financials',
    title: 'FDIC Bank Financials, Institutions & Failures API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US bank balance sheets, deposits, equity, net income, ROA/ROE, regulatory charters, and FDIC bank failure resolutions via the official FDIC BankFind Suite API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataset: {
          type: 'string',
          description:
            "FDIC BankFind Suite endpoint to query: 'institutions' (bank directory & latest financials), 'financials' (quarterly Call Report history), or 'failures' (failed banks & FDIC resolutions).",
          enum: ['institutions', 'financials', 'failures'],
          default: 'institutions',
        },
        stateCode: {
          type: 'string',
          description:
            "Optional 2-letter US state or territory code (e.g., 'CA', 'NY', 'TX', 'OH'). Filters STALP on institutions/financials and PSTALP on failures.",
          default: '',
        },
        certNumber: {
          type: 'string',
          description:
            "Optional FDIC Certificate number to target a specific bank across institutions, quarterly financials, or failures (e.g., '628' for JPMorgan Chase Bank, '24735' for Silicon Valley Bank).",
          default: '',
        },
        bankName: {
          type: 'string',
          description: "Optional institution name filter (e.g., 'JPMorgan Chase', 'Wells Fargo', 'Silicon Valley').",
          default: '',
        },
        activeOnly: {
          type: 'boolean',
          description:
            "When enabled on the 'institutions' dataset, returns only currently active FDIC-insured institutions (ACTIVE:1). Disable to include closed/inactive banks.",
          default: true,
        },
        minAssetUsd: {
          type: 'number',
          description:
            'Minimum total assets in USD (converted to thousands for FDIC ASSET / QBFASSET filters; e.g., 1000000000 for $1B+ banks). Set to 0 to include institutions of all asset sizes.',
          default: 1000000000,
          minimum: 0,
          maximum: 10000000000000,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized FDIC records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_fiscal_debt',
    slug: 'treasury-fiscal-debt',
    title: 'U.S. Treasury Fiscal Data, Debt & Auctions API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract U.S. Treasury Debt to the Penny, average interest rates, Treasury securities auctions (CUSIPs, yields, bid-to-cover), and Monthly Treasury Statement receipts & outlays via the official Treasury Fiscal Data API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataset: {
          type: 'string',
          description: 'Official U.S. Treasury Fiscal Data dataset to extract.',
          enum: ['debt_to_penny', 'avg_interest_rates', 'auctions_query', 'mts_table_1'],
          default: 'debt_to_penny',
        },
        startDate: {
          type: 'string',
          description: "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave empty for latest records.",
          default: '',
        },
        endDate: {
          type: 'string',
          description: "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-12-31'). Leave empty for no upper bound.",
          default: '',
        },
        securityFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched across security type, security/classification description, and CUSIP (e.g., 'Treasury Bills', 'Note', 'Bond', 'TIPS'). Leave empty to include all records.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized Treasury fiscal records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_fda_recalls_events',
    slug: 'openfda-fda-recalls-events',
    title: 'OpenFDA Pharma & Device Recalls + MAUDE API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA OpenFDA API across drug, medical device, and food enforcement recalls plus MAUDE medical device adverse event reports with Lucene query filtering ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataset: {
          type: 'string',
          description:
            'Official OpenFDA endpoint to query: drug/device/food enforcement recall reports or MAUDE medical device adverse events.',
          enum: ['drug_enforcement', 'device_enforcement', 'food_enforcement', 'device_events'],
          default: 'drug_enforcement',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional raw OpenFDA Lucene search clause (e.g., recalling_firm:"Pfizer", reason_for_recall:"contamination", or device.manufacturer_d_name:"Medtronic"). Combined with AND alongside other active filters.',
          default: '',
        },
        classification: {
          type: 'string',
          description:
            'Optional FDA recall hazard classification filter for enforcement datasets (drug_enforcement, device_enforcement, food_enforcement). Ignored for device_events.',
          enum: ['', 'Class I', 'Class II', 'Class III'],
          default: '',
        },
        status: {
          type: 'string',
          description:
            'Optional FDA enforcement action status filter for enforcement datasets. Ignored for device_events.',
          enum: ['', 'Ongoing', 'Terminated', 'Completed', 'Pending'],
          default: '',
        },
        stateCode: {
          type: 'string',
          description:
            "Optional 2-letter US state postal code filter (e.g., 'CA', 'NY', 'TX', 'NJ') applied to enforcement datasets. Ignored for device_events.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized OpenFDA records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nih_reporter_biomed_grants',
    slug: 'nih-reporter-biomed-grants',
    title: 'NIH RePORTER Biotech R&D Grants & PI Leads API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.0025,
    description:
      'Extract structured US NIH biomedical research grants, direct and indirect budgets, Principal Investigators, organization UEIs, and project abstracts directly from the official NIH RePORTER v2 API ($2.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchText: {
          type: 'string',
          description:
            "Optional biomedical keyword, modality, target, or disease matched across project titles, abstracts, and scientific terms (e.g., 'CRISPR', 'mRNA', 'Alzheimer'). Leave empty to retrieve top grants matching the remaining filters.",
          default: '',
        },
        fiscalYear: {
          type: 'integer',
          description: 'Federal fiscal year to query (e.g., 2025 or 2026). Set to 0 to query recent fiscal years [2025, 2026].',
          default: 0,
          minimum: 0,
          maximum: 2030,
        },
        orgState: {
          type: 'string',
          description:
            "Optional 2-letter uppercase US state or territory code for the recipient organization (e.g., 'CA', 'MA', 'NY', 'TX').",
          default: '',
        },
        minAwardAmount: {
          type: 'integer',
          description: 'Minimum total grant award amount in USD (0 to include awards of all sizes).',
          default: 0,
          minimum: 0,
          maximum: 1000000000,
        },
        activeOnly: {
          type: 'boolean',
          description:
            'When enabled, returns only currently active NIH projects (isActive=true). Disable to include inactive/completed projects.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NIH RePORTER grant records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'federal_register_regulations',
    slug: 'federal-register-regulations',
    title: 'US Federal Register Rules & Compliance API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Federal Register Final Rules, Proposed Rules, Notices, and Presidential Documents via the official Federal Register API v1 with agency slugs, CFR citations, docket IDs, and significance flags ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        documentType: {
          type: 'string',
          description:
            "Federal Register document type code to filter by: 'RULE' (Final Rules), 'PRORULE' (Proposed Rules), 'NOTICE' (Notices), 'PRESDOCU' (Presidential Documents), or '' for all document types.",
          enum: ['', 'RULE', 'PRORULE', 'NOTICE', 'PRESDOCU'],
          default: 'RULE',
        },
        searchTerm: {
          type: 'string',
          description:
            "Optional full-text keyword or phrase query across Federal Register documents (e.g., 'artificial intelligence', 'cybersecurity', 'PFAS', 'capital requirements').",
          default: '',
        },
        agencySlug: {
          type: 'string',
          description:
            "Optional official Federal Register agency slug filter (e.g., 'securities-and-exchange-commission', 'food-and-drug-administration', 'environmental-protection-agency').",
          default: '',
        },
        publishedSince: {
          type: 'string',
          description:
            "Optional earliest publication date inclusive filter in YYYY-MM-DD format (e.g., '2026-01-01'). Leave empty for no start date bound.",
          default: '',
        },
        significantOnly: {
          type: 'boolean',
          description:
            'When enabled, restricts results to regulatory actions flagged as significant under Executive Order 12866 (conditions[significant]=1).',
          default: false,
        },
        sortOrder: {
          type: 'string',
          description: "Result ordering returned by the Federal Register API: 'newest', 'relevance', or 'oldest'.",
          enum: ['newest', 'relevance', 'oldest'],
          default: 'newest',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Federal Register records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'gleif_corporate_lei_graph',
    slug: 'gleif-corporate-lei-graph',
    title: 'GLEIF Legal Entity Identifier (LEI) & Parent Graph',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Legal Entity Identifier (LEI) records, legal & headquarters addresses, BIC/MIC codes, and direct/ultimate parent corporate ownership hierarchies via the official public GLEIF JSON:API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        entityName: {
          type: 'string',
          description: "Optional legal name filter (filter[entity.legalName], e.g., 'Stripe', 'Alphabet', 'JPMorgan').",
          default: '',
        },
        fulltextQuery: {
          type: 'string',
          description:
            'Optional fulltext search across LEI entity fields (filter[fulltext]). Leave empty when filtering strictly by legal name.',
          default: '',
        },
        country: {
          type: 'string',
          description:
            "Optional 2-letter ISO country code for the entity's legal address (e.g., 'US', 'GB', 'DE', 'IE').",
          default: '',
        },
        registrationStatus: {
          type: 'string',
          description: 'Optional LEI registration status filter (filter[registration.status]).',
          enum: ['', 'ISSUED', 'LAPSED', 'RETIRED'],
          default: '',
        },
        entityStatus: {
          type: 'string',
          description: 'Optional legal entity operating status filter (filter[entity.status]).',
          enum: ['', 'ACTIVE', 'INACTIVE'],
          default: 'ACTIVE',
        },
        resolveParents: {
          type: 'boolean',
          description:
            'When enabled, fetches linked direct-parent and ultimate-parent LEI records concurrently to populate directParentLei, directParentName, ultimateParentLei, and ultimateParentName.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized LEI records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'propublica_nonprofit_990',
    slug: 'propublica-nonprofit-990',
    title: 'IRS 990 Nonprofit Financials & Foundations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Search US tax-exempt nonprofit organizations and foundations via the ProPublica Nonprofit Explorer API v2 and extract latest IRS Form 990/990-EZ/990-PF revenue, expenses, assets, liabilities, and officer compensation ratios ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        query: {
          type: 'string',
          description:
            "Keyword or organization name query to search ProPublica Nonprofit Explorer (e.g., 'research foundation', 'climate', 'hospital'). Leave empty to browse by state, NTEE group, or subsection filter.",
          default: '',
        },
        stateCode: {
          type: 'string',
          description:
            "Optional 2-letter US state or territory postal code filter (e.g., 'NY', 'CA', 'TX', 'DC'). Leave empty for all states.",
          default: '',
        },
        nteeGroup: {
          type: 'integer',
          description:
            'Optional NTEE major category group (1=Arts & Culture, 2=Education, 3=Environment & Animals, 4=Health, 5=Human Services, 6=International, 7=Public & Societal Benefit, 8=Religion, 9=Mutual & Membership, 10=Unknown). Set 0 for all categories.',
          default: 0,
          minimum: 0,
          maximum: 10,
        },
        subsectionCode: {
          type: 'integer',
          description:
            'Optional IRS tax-exempt subsection code (e.g., 3 for 501(c)(3) charities/foundations, 4 for 501(c)(4) social welfare, 6 for 501(c)(6) trade associations). Set 0 for all subsections.',
          default: 0,
          minimum: 0,
          maximum: 92,
        },
        fetchLatestFiling: {
          type: 'boolean',
          description:
            'When enabled, enriches each organization via /organizations/{ein}.json to extract latest Form 990/990-EZ/990-PF revenue, expenses, assets, liabilities, officer compensation ratio, tax year, and PDF link.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized nonprofit records to extract and push to the dataset (1 to 1,000).',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'europepmc_biomed_publications',
    slug: 'europepmc-biomed-publications',
    title: 'Europe PMC Biomedical Research & Grants API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract peer-reviewed biomedical literature, preprints, abstracts, author affiliations, grant funding awards, keywords, and citation counts from the official EMBL-EBI Europe PMC REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            'Europe PMC search query (e.g., \'CRISPR\', \'mRNA vaccine\', \'TITLE:"base editing"\', or \'CRISPR OR Cas9\'). Supports Europe PMC Lucene query syntax.',
          default: 'CRISPR',
        },
        pubYear: {
          type: 'integer',
          description: 'Optional 4-digit publication year filter (e.g., 2025). Set to 0 to include publications from all years.',
          default: 0,
          minimum: 0,
          maximum: 2030,
        },
        openAccessOnly: {
          type: 'boolean',
          description: 'When enabled, restricts results to Europe PMC Open Access publications (OPEN_ACCESS:y).',
          default: false,
        },
        hasGrantOnly: {
          type: 'boolean',
          description:
            'When enabled, restricts results to publications linked to funding agencies or grant IDs ((GRANT_ID:* OR GRANT_AGENCY:*)).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Europe PMC publication records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form_d_reg_d_offerings',
    slug: 'sec-form-d-reg-d-offerings',
    title: 'SEC Form D Private Placements & VC Fundraising',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.002,
    description:
      'Query live US SEC EDGAR Form D and D/A Regulation D private placement filings via EFTS search and primary XML parsing for issuer details, offering amounts, amount sold, exemptions, and executives ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form D filing dates.',
          enum: ['1d', '7d', '30d', '90d', '1y'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., company name, fund family, 'artificial intelligence', 'biotech', or 'venture'). Leave blank to stream all recent filings.",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description: "Optional 2-character SEC issuer state or country code (e.g., 'CA', 'NY', 'TX', 'DE', 'IL').",
          default: '',
        },
        includeAmendments: {
          type: 'boolean',
          description:
            'Include Form D/A amendments alongside initial Form D filings. Disable to return only initial Form D offerings.',
          default: true,
        },
        minOfferingUsd: {
          type: 'number',
          description:
            'Minimum total offering amount in USD (e.g., 1000000 for $1M+ rounds). When > 0, Indefinite offerings are excluded. Set to 0 to include all offerings.',
          default: 0,
          minimum: 0,
          maximum: 100000000000,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form D offering records to push to the dataset (1 to 1,000).',
          default: 20,
          minimum: 1,
          maximum: 1000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_yields_tvl_intel',
    slug: 'defillama-yields-tvl-intel',
    title: 'DefiLlama DeFi Protocols TVL & Yield Pools API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live DeFi protocol TVL, 1d/7d flows, audit counts, and cross-chain yield pool APY intelligence (base/reward yields, IL risk, stablecoin filters) from official DefiLlama public JSON APIs ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataset: {
          type: 'string',
          description:
            "DefiLlama endpoint to query: 'protocols' (protocol TVL, chains, categories, audits) or 'yield_pools' (cross-chain DeFi yield pool APYs, base/reward breakdown, IL risk).",
          enum: ['protocols', 'yield_pools'],
          default: 'protocols',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional case-insensitive keyword search across protocol name/symbol/description (protocols mode) or pool project/symbol/meta (yield_pools mode).',
          default: '',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain name filter (e.g., 'Ethereum', 'Arbitrum', 'Solana', 'Base', 'BSC').",
          default: '',
        },
        categoryOrProject: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter: matches protocol category in 'protocols' mode (e.g., 'Dexs', 'Lending', 'Liquid Staking') or project slug in 'yield_pools' mode (e.g., 'aave-v3', 'lido').",
          default: '',
        },
        stablecoinOnly: {
          type: 'boolean',
          description:
            "When enabled in 'yield_pools' mode, returns only stablecoin yield pools (stablecoin == true). Ignored in 'protocols' mode.",
          default: false,
        },
        minTvlUsd: {
          type: 'number',
          description:
            'Minimum Total Value Locked (TVL) in USD (default: 1000000 for $1M+ protocols/pools). Set to 0 to include all TVL sizes.',
          default: 1000000,
          minimum: 0,
          maximum: 1000000000000,
        },
        minApyPct: {
          type: 'number',
          description:
            "Minimum total APY percentage in 'yield_pools' mode (e.g., 5 for >= 5% APY). Ignored in 'protocols' mode.",
          default: 0,
          minimum: 0,
          maximum: 100000,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort direction descending by TVL (USD), total APY (%) in yield_pools mode, or 7-day percentage change.',
          enum: ['tvl', 'apy', 'change7d'],
          default: 'tvl',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DefiLlama records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'cpsc_product_recalls',
    slug: 'cpsc-product-recalls',
    title: 'US CPSC Consumer Product Safety Recalls API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Consumer Product Safety Commission (CPSC) recalls, hazard reports, injuries, affected unit counts, manufacturers, importers, and retailers via the official SaferProducts.gov REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        recallDateStart: {
          type: 'string',
          description:
            "Optional inclusive start date filter (YYYY-MM-DD) for CPSC RecallDate (e.g., '2025-01-01'). Leave empty to query all historical recalls.",
          default: '',
        },
        recallDateEnd: {
          type: 'string',
          description:
            "Optional inclusive end date filter (YYYY-MM-DD) for CPSC RecallDate (e.g., '2026-12-31').",
          default: '',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive search terms matched across recall number, title, description, products, hazards, injuries, manufacturers, importers, and retailers (e.g., 'lithium-ion', 'Amazon', 'drowning').",
          default: '',
        },
        productName: {
          type: 'string',
          description: "Optional CPSC ProductName substring filter (e.g., 'battery', 'stroller', 'power bank').",
          default: '',
        },
        manufacturer: {
          type: 'string',
          description: "Optional CPSC Manufacturer substring filter (e.g., 'Bestway', 'Samsung', 'LG').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized CPSC recall records sorted newest-first to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'arxiv_ai_research_preprints',
    slug: 'arxiv-ai-research-preprints',
    title: 'arXiv AI, Quant & Scientific Preprints XML API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live arXiv AI, ML, NLP, CV, and quantitative research preprints via the official arXiv Atom XML API with titles, abstracts, authors, categories, DOIs, journal references, and PDF links ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        category: {
          type: 'string',
          description:
            "arXiv subject taxonomy code to filter preprints (e.g., 'cs.AI', 'cs.LG', 'cs.CL', 'cs.CV', 'stat.ML', 'q-fin.MF'). Leave empty ('') when providing a searchQuery to search across all arXiv categories.",
          default: 'cs.AI',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword or arXiv query expression (e.g., 'transformer', 'diffusion', 'multi-agent', or 'ti:attention'). Combined with category via AND when both are provided.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description: 'Field used by the arXiv API to sort matching preprints.',
          enum: ['submittedDate', 'lastUpdatedDate', 'relevance'],
          default: 'submittedDate',
        },
        sortOrder: {
          type: 'string',
          description: 'Sort direction for matching preprints.',
          enum: ['descending', 'ascending'],
          default: 'descending',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized arXiv preprint records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_drugs_approvals_nda',
    slug: 'openfda-drugs-approvals-nda',
    title: 'FDA Drugs@FDA NDA/ANDA/BLA Approvals API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA OpenFDA Drugs@FDA API for approved New Drug Applications (NDA), generics (ANDA), and biologics (BLA) with sponsor, brand, active ingredient, dosage form, submission status, and ISO approval date normalization ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        applicationType: {
          type: 'string',
          description:
            "Optional FDA drug application prefix filter: 'NDA' (New Drug Application), 'ANDA' (Abbreviated New Drug Application / generic), 'BLA' (Biologics License Application), or '' for all application types.",
          enum: ['', 'NDA', 'ANDA', 'BLA'],
          default: '',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional raw OpenFDA Lucene search clause (e.g., products.active_ingredients.name:"SEMAGLUTIDE", submissions.submission_status:"TA", or sponsor_name:"PFIZER" OR sponsor_name:"ABBVIE"). Combined with AND alongside other active filters.',
          default: '',
        },
        sponsorName: {
          type: 'string',
          description:
            "Optional pharmaceutical sponsor/applicant company name filter (e.g., 'PFIZER', 'ABBVIE', 'NOVARTIS', 'ELI LILLY AND CO'). Normalized to uppercase for OpenFDA exact-match sponsor indexing.",
          default: '',
        },
        brandName: {
          type: 'string',
          description:
            "Optional drug brand/proprietary name filter (e.g., 'LIPITOR', 'OZEMPIC', 'VENCLEXTA', 'TYLENOL').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Drugs@FDA application records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s1_ipo_filings',
    slug: 'sec-s1-ipo-filings',
    title: 'SEC EDGAR S-1 / F-1 IPO Registration Filings API',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.002,
    description:
      'Search and extract live US SEC EDGAR IPO registration statements (S-1, S-1/A, F-1, F-1/A) and final IPO prospectuses (424B4) with CIK, ticker, SIC codes, business/incorporation states, and direct EDGAR filing URLs via the official SEC EFTS API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC registration or prospectus form type to retrieve: 'ALL_IPO' (S-1, S-1/A, F-1, F-1/A), 'S-1', 'S-1/A', 'F-1', or '424B4'.",
          enum: ['ALL_IPO', 'S-1', 'S-1/A', 'F-1', '424B4'],
          default: 'ALL_IPO',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR filings (company name, ticker, or prospectus keywords such as 'biotech', 'semiconductor', or 'AI').",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional 2-letter US state or SEC EDGAR location code filter (e.g., 'CA', 'NY', 'TX', 'MA', 'DE'). Leave empty for all jurisdictions.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC EDGAR IPO filing records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'usgs_earthquakes_catastrophe',
    slug: 'usgs-earthquakes-catastrophe',
    title: 'USGS Global Seismic & Catastrophe Underwriting API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US Geological Survey (USGS) FDSN Event Web Service GeoJSON API for global earthquakes, tsunami advisories, ShakeMap MMI/CDI intensities, and PAGER catastrophe alert levels ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        lookbackDays: {
          type: 'integer',
          description:
            'Number of UTC days before run start to query (1 to 3,650 days). Used to compute starttime and endtime when explicit timestamps are not supplied.',
          default: 30,
          minimum: 1,
          maximum: 3650,
        },
        minMagnitude: {
          type: 'number',
          description:
            'Minimum earthquake magnitude threshold (0.0 to 10.0). Default 4.5 targets globally significant and insurance-relevant seismic events.',
          default: 4.5,
          minimum: 0,
          maximum: 10,
        },
        maxMagnitude: {
          type: 'number',
          description: 'Optional upper magnitude bound (0.0 to 10.0). Set to 0 to disable upper magnitude filtering.',
          default: 0,
          minimum: 0,
          maximum: 10,
        },
        alertLevel: {
          type: 'string',
          description:
            "Optional USGS PAGER fatality/economic loss alert level filter ('green', 'yellow', 'orange', 'red'), or leave empty for all events.",
          enum: ['', 'green', 'yellow', 'orange', 'red'],
          default: '',
        },
        tsunamiOnly: {
          type: 'boolean',
          description:
            'When enabled, retains only seismic events flagged with a tsunami advisory/warning (tsunami=1).',
          default: false,
        },
        orderBy: {
          type: 'string',
          description:
            "Sort order supported by the USGS FDSN Event API: newest first ('time'), largest magnitude first ('magnitude'), oldest first ('time-asc'), or smallest first ('magnitude-asc').",
          enum: ['time', 'magnitude', 'time-asc', 'magnitude-asc'],
          default: 'time',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized USGS earthquake records to extract and push to the dataset (1 to 5,000).',
          default: 20,
          minimum: 1,
          maximum: 5000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'huggingface_models_spaces_intel',
    slug: 'huggingface-models-spaces-intel',
    title: 'HuggingFace Models & AI Spaces Analytics API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official HuggingFace Hub REST API across public AI models and hosted Spaces with Link-header pagination, downloads, likes, trending scores, pipeline/SDK tags, gating status, and repository file counts ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        resourceType: {
          type: 'string',
          description:
            "HuggingFace Hub endpoint to query: 'models' (Model Hub repositories) or 'spaces' (hosted ML applications).",
          enum: ['models', 'spaces'],
          default: 'models',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional search query passed to the HuggingFace Hub API 'search' parameter (e.g., 'deepseek', 'qwen', 'whisper', 'rag').",
          default: '',
        },
        authorFilter: {
          type: 'string',
          description:
            "Optional HuggingFace user or organization slug passed to the API 'author' parameter (e.g., 'deepseek-ai', 'meta-llama', 'Qwen', 'google').",
          default: '',
        },
        pipelineTag: {
          type: 'string',
          description:
            "Optional HuggingFace 'filter' tag: model pipeline tag (e.g., 'text-generation', 'image-text-to-text', 'feature-extraction') or Space SDK/tag (e.g., 'gradio', 'streamlit', 'docker').",
          default: '',
        },
        sortBy: {
          type: 'string',
          description: 'Metric used by the HuggingFace Hub API to sort results in descending order.',
          enum: ['trendingScore', 'downloads', 'likes', 'lastModified'],
          default: 'trendingScore',
        },
        minLikes: {
          type: 'integer',
          description:
            'Minimum HuggingFace likes threshold applied cleanly after fetch (0 to 1,000,000). Set to 0 to include all matching repositories.',
          default: 0,
          minimum: 0,
          maximum: 1000000,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized HuggingFace Hub records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'osv_supply_chain_vuln_intel',
    slug: 'osv-supply-chain-vuln-intel',
    title: 'OSV.dev Open-Source Supply Chain CVE Compliance API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official OSV.dev Vulnerability Database API for open-source supply-chain CVE advisories, CVSS vectors, CWE IDs, SBOM audit records, and fixed remediation versions across PyPI, npm, Go, crates.io, Maven, NuGet, and RubyGems ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        packages: {
          type: 'array',
          description:
            "Packages to query in OSV.dev (e.g., 'urllib3', 'pypi:urllib3', 'npm:lodash', 'Go:golang.org/x/net', 'Maven:org.apache.logging.log4j:log4j-core'). Bare package names use the selected Default Ecosystem. Defaults to ['urllib3', 'requests', 'cryptography'] when empty.",
          items: { type: 'string' },
          default: ['urllib3', 'requests', 'cryptography'],
        },
        ecosystem: {
          type: 'string',
          description:
            "Default OSV.dev package ecosystem applied to bare package names without an 'ecosystem:' prefix.",
          enum: ['PyPI', 'npm', 'Go', 'crates.io', 'Maven', 'NuGet', 'RubyGems'],
          default: 'PyPI',
        },
        severityFilter: {
          type: 'string',
          description:
            'Optional advisory severity filter (CRITICAL, HIGH, MODERATE, or LOW). Leave blank to include all severities.',
          enum: ['', 'CRITICAL', 'HIGH', 'MODERATE', 'LOW'],
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated OSV advisory records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_faers_drug_events',
    slug: 'openfda-faers-drug-events',
    title: 'FDA FAERS Drug Adverse Events & Safety Signals',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA Adverse Event Reporting System (FAERS) via OpenFDA Drug Event API for suspect drugs, MedDRA reactions, seriousness outcomes, country codes, and patient demographics with Lucene filtering ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FAERS adverse event reports to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional raw OpenFDA Lucene search clause (e.g., patient.drug.openfda.generic_name:"SEMAGLUTIDE" OR patient.drug.medicinalproduct:"OZEMPIC", or receivedate:[20250101 TO 20261231]). Combined with AND alongside active filters.',
          default: '',
        },
        drugName: {
          type: 'string',
          description:
            'Optional medicinal product name filter (e.g., \'OZEMPIC\', \'HUMIRA\', \'ELIQUIS\', \'ASPIRIN\'). Queries patient.drug.medicinalproduct:"<val>".',
          default: '',
        },
        reactionTerm: {
          type: 'string',
          description:
            'Optional MedDRA Preferred Term adverse reaction filter (e.g., \'Nausea\', \'Headache\', \'Fatigue\', \'Rash\'). Queries patient.reaction.reactionmeddrapt:"<val>".',
          default: '',
        },
        countryCode: {
          type: 'string',
          description:
            "Optional 2-letter ISO country code where the event occurred (e.g., 'US', 'GB', 'CA', 'JP', 'DE'). Normalized to uppercase for occurcountry:<VAL>.",
          default: '',
        },
        seriousOnly: {
          type: 'boolean',
          description:
            'When enabled, filters exclusively for serious adverse event reports (serious:1: death, hospitalization, life-threatening, disability, or congenital anomaly).',
          default: false,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'npm_registry_maintainer_leads',
    slug: 'npm-registry-maintainer-leads',
    title: 'npm Registry Package Downloads & Maintainer Leads',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live npm package maintainer emails, usernames, download velocity, dependents, quality/popularity scores, license, and GitHub repository URLs via the official npm Registry Search API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "npm search query passed to the Registry Search API 'text' parameter (e.g., 'mcp', 'ai agent', 'playwright', 'cli'). Defaults to 'mcp' when all search filters are empty.",
          default: 'mcp',
        },
        keywordFilter: {
          type: 'string',
          description:
            "Optional npm package keyword filter appended as keywords:{keywordFilter} (comma or space separated for multiple keywords, e.g., 'typescript', 'ai,agent').",
          default: '',
        },
        authorFilter: {
          type: 'string',
          description:
            "Optional npm package author username filter appended as author:{authorFilter} (e.g., 'sindresorhus').",
          default: '',
        },
        maintainerFilter: {
          type: 'string',
          description:
            "Optional npm maintainer username filter appended as maintainer:{maintainerFilter} (e.g., 'pavelfeldman').",
          default: '',
        },
        minMonthlyDownloads: {
          type: 'integer',
          description:
            'Minimum 30-day npm download count required for a package to be included (0 to 1,000,000,000). Set to 0 to include low-traffic or newly published packages.',
          default: 1000,
          minimum: 0,
          maximum: 1000000000,
        },
        requireEmail: {
          type: 'boolean',
          description:
            'When enabled, excludes packages that have zero valid non-noreply maintainer email addresses.',
          default: true,
        },
        requireRepository: {
          type: 'boolean',
          description:
            'When enabled, excludes packages that do not declare a valid normalized repository URL.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized npm package records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_10k_10q_filings',
    slug: 'sec-10k-10q-filings',
    title: 'SEC EDGAR 10-K / 10-Q Public Earnings Filings',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Search and extract live US SEC EDGAR 10-K, 10-Q, and 20-F annual and quarterly earnings filings (including 10-K/A and 10-Q/A amendments) with CIK, ticker, SIC codes, business/incorporation states, and direct EDGAR URLs via the official SEC EFTS API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC periodic filing form type to retrieve: 'ALL_PERIODIC' (10-K, 10-K/A, 10-Q, 10-Q/A, 20-F), '10-K' (excluding amendments), '10-Q' (excluding amendments), or '20-F' (excluding amendments).",
          enum: ['ALL_PERIODIC', '10-K', '10-Q', '20-F'],
          default: 'ALL_PERIODIC',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR filings (company name, ticker, or risk/MD&A keywords such as 'artificial intelligence', 'tariff', 'cybersecurity', or 'going concern').",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional 2-letter US state or SEC EDGAR location code filter (e.g., 'CA', 'NY', 'TX', 'IL', 'DE'). Leave empty for all jurisdictions.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC EDGAR periodic filing records to extract and push to the dataset (1 to 2,000).',
          default: 20,
          minimum: 1,
          maximum: 2000,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'pubchem_pharma_compounds',
    slug: 'pubchem-pharma-compounds',
    title: 'NIH PubChem Pharma & Chemical Properties API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official NIH PubChem PUG-REST API by pharmaceutical compound names or molecular formula to extract molecular weights, canonical/isomeric SMILES, InChIKey, IUPAC names, XLogP, TPSA, and Lipinski hydrogen-bond counts ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        compoundNames: {
          type: 'array',
          description:
            'List of pharmaceutical or chemical compound names to look up via NIH PubChem PUG-REST. Used when formulaQuery is empty; defaults to 20 high-value drugs when both compoundNames and formulaQuery are empty.',
          items: { type: 'string' },
          default: [
            'semaglutide',
            'tirzepatide',
            'atorvastatin',
            'metformin',
            'imatinib',
            'lenalidomide',
            'osimertinib',
            'acetaminophen',
            'ibuprofen',
            'aspirin',
            'caffeine',
            'sildenafil',
            'apixaban',
            'rivaroxaban',
            'warfarin',
            'lisinopril',
            'amlodipine',
            'omeprazole',
            'gabapentin',
            'losartan',
          ],
        },
        formulaQuery: {
          type: 'string',
          description:
            "Optional case-sensitive molecular formula (e.g., 'C9H8O4' for aspirin isomers, 'C8H10N4O2' for caffeine isomers). When non-empty, runs fastformula CID discovery followed by batched property lookups.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized PubChem compound records to extract and push to the dataset (1 to 500).',
          default: 20,
          minimum: 1,
          maximum: 500,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_13d_activist_holdings',
    slug: 'sec-13d-activist-holdings',
    title: 'SEC 13D & 13G Activist Ownership XML Filings',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Schedule 13D, 13D/A, 13G, and 13G/A beneficial ownership and activist investor stakes via EFTS search and primary XML parsing: issuer details, CUSIP, reporting persons, share counts, ownership %, and Item 4 transaction purpose ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by SEC beneficial ownership schedule: 'ALL_OWNERSHIP' (13D, 13D/A, 13G, 13G/A), 'SCHEDULE_13D' (activist 13D & 13D/A), 'SCHEDULE_13G' (passive 13G & 13G/A), or 'ACTIVIST_INITIAL_ONLY' (initial Schedule 13D filings only).",
          enum: ['ALL_OWNERSHIP', 'SCHEDULE_13D', 'SCHEDULE_13G', 'ACTIVIST_INITIAL_ONLY'],
          default: 'ALL_OWNERSHIP',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., activist fund name, issuer name, ticker, or keyword like 'board', 'merger', 'Icahn', 'Elliott'). Leave blank to stream all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional 2-letter SEC business state or country code (e.g., 'CA', 'NY', 'TX', 'DE', 'NV') matched against filing biz_states.",
          default: '',
        },
        minPercentOwnership: {
          type: 'number',
          description:
            'Minimum reported percentOfClass threshold (0 to 100; e.g., 5 for >=5% stakes or 10 for >=10% stakes). Requires structured XML details; set to 0 to include all filings.',
          minimum: 0,
          maximum: 100,
          default: 0,
        },
        parseXmlDetails: {
          type: 'boolean',
          description:
            "When enabled, fetches and parses each filing's structured EDGAR XML document to extract CUSIP, reportingPersons, aggregateShares, percentOfClass, eventDate, and Item 4 transactionPurpose.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Schedule 13D/13G stake records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'crates_io_rust_ecosystem',
    slug: 'crates-io-rust-ecosystem',
    title: 'Crates.io Rust Packages & Maintainer Leads',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Rust crates, download metrics, version history, repository/docs URLs, and GitHub maintainer/team ownership directly from the official Crates.io Registry API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Keyword or crate name query passed to Crates.io search (e.g., 'ai', 'serde', 'tokio', 'mcp'). Leave empty to browse all crates by the selected sort order.",
          default: 'ai',
        },
        sortBy: {
          type: 'string',
          description: 'Crates.io sort order for search results.',
          enum: ['recent-downloads', 'downloads', 'recent-updates', 'new', 'relevance'],
          default: 'recent-downloads',
        },
        minDownloads: {
          type: 'integer',
          description:
            'Minimum total all-time downloads required to include a crate in the dataset (0 to 10,000,000,000).',
          minimum: 0,
          maximum: 10000000000,
          default: 1000,
        },
        excludeYanked: {
          type: 'boolean',
          description: 'When enabled, excludes crates whose latest state is yanked.',
          default: true,
        },
        includeOwners: {
          type: 'boolean',
          description:
            'When enabled, fetches /api/v1/crates/{crate_id}/owners sequentially at <=1 req/sec to enrich ownerLogins, ownerNames, ownerGithubUrls, and ownerTeams.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Crates.io records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'ror_research_org_graph',
    slug: 'ror-research-org-graph',
    title: 'ROR Research Organization & Lab Entity Graph',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured R&D organizations, universities, biotech companies, labs, and funders from the official ROR v2 API with parent/child relationship graphs, geolocation, domains, FundRef, ISNI, and Wikidata IDs ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        orgType: {
          type: 'string',
          description:
            "ROR v2 organization category filter ('ALL' disables type filtering; default 'company' targets commercial R&D entities).",
          enum: [
            'ALL',
            'company',
            'education',
            'healthcare',
            'funder',
            'government',
            'facility',
            'nonprofit',
            'archive',
            'other',
          ],
          default: 'company',
        },
        countryCode: {
          type: 'string',
          description:
            "Optional 2-letter ISO country code filtering headquarters location (e.g., 'US', 'DE', 'GB', 'JP'). Leave empty to query all countries.",
          default: 'US',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional ROR v2 keyword search string (e.g., 'biotech', 'stanford', 'oncology'). Leave empty to browse by organization type and country.",
          default: '',
        },
        statusFilter: {
          type: 'string',
          description:
            "Filter organizations by ROR lifecycle status ('active', 'inactive', 'withdrawn', or 'ALL').",
          enum: ['active', 'inactive', 'withdrawn', 'ALL'],
          default: 'active',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized ROR organization records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_def14a_proxy_comp',
    slug: 'sec-def14a-proxy-comp',
    title: 'SEC DEF 14A Proxy Governance & Executive Filings',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US SEC EDGAR proxy statements (DEF 14A, DEFM14A merger votes, DFAN14A activist proxy fights, PRE 14A) with CIK, ticker, file number, annual meeting period, SIC codes, business/incorporation states, and direct EDGAR URLs via the official SEC EFTS API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC proxy form type to retrieve: 'ALL_PROXY' (DEF 14A, DEFM14A, PRE 14A, DFAN14A), 'DEF_14A' (exact DEF 14A excluding DEFA14A), 'DEFM14A_MERGER' (M&A merger shareholder votes), 'CONTESTED_ACTIVIST_DFAN14A' (activist proxy fights), or 'PRE_14A' (preliminary proxy statements).",
          enum: ['ALL_PROXY', 'DEF_14A', 'DEFM14A_MERGER', 'CONTESTED_ACTIVIST_DFAN14A', 'PRE_14A'],
          default: 'ALL_PROXY',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped strictly to SEC EFTS custom startdt/enddt dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR proxy filings (e.g., 'say on pay', 'chief executive officer', 'merger', 'AI governance', or company name/ticker).",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional uppercase 2-letter US state or SEC EDGAR location code filter matched against biz_states (e.g., 'CA', 'NY', 'TX', 'MA', 'DE'). Leave empty for all jurisdictions.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC EDGAR proxy filing records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'dockerhub_container_intel',
    slug: 'dockerhub-container-intel',
    title: 'Docker Hub Container Pulls & DevTool Adoption API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Docker Hub container repository intelligence via the official Registry v2 Search and Repository APIs: pull counts, star counts, official/automated flags, collaborator counts, descriptions, timestamps, and canonical URLs ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Keyword or repository query passed to Docker Hub Registry v2 search (e.g., 'vllm', 'redis', 'postgres', 'ollama', 'mcp').",
          default: 'vllm',
        },
        minPullCount: {
          type: 'integer',
          description:
            'Minimum total pull count required to include a repository in the dataset (0 to 100,000,000,000). Set to 0 to include repositories of all pull volumes.',
          minimum: 0,
          maximum: 100000000000,
          default: 100,
        },
        officialOnly: {
          type: 'boolean',
          description:
            'When enabled, returns only Docker Official Images (is_official = true, canonical library namespace).',
          default: false,
        },
        automatedOnly: {
          type: 'boolean',
          description: 'When enabled, returns only repositories flagged as automated builds (is_automated = true).',
          default: false,
        },
        enrichDetails: {
          type: 'boolean',
          description:
            'When enabled, fetches /v2/repositories/{namespace}/{name} with bounded concurrency (Semaphore(4), <= 4 req/sec) to enrich exact pullCount, starCount, full description, statusDescription, collaboratorCount, lastUpdated, and dateRegistered.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Docker Hub repository records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nuget_dotnet_packages',
    slug: 'nuget-dotnet-packages',
    title: 'NuGet .NET Package Downloads, Owners & CVE Audit API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live .NET NuGet package metadata, cumulative download counts, owners/authors, verified publisher flags, package types (including McpServer and DotnetTool), tags, version counts, and known security vulnerability advisories directly from the official NuGet V3 Search API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "NuGet search query string (e.g., 'mcp', 'Newtonsoft.Json', 'EntityFrameworkCore', 'tags:opentelemetry'). Leave empty to browse all NuGet packages ordered by search relevance and popularity.",
          default: 'mcp',
        },
        packageType: {
          type: 'string',
          description:
            "Optional NuGet V3 packageType filter (e.g., 'Dependency', 'DotnetTool', 'McpServer', 'Template'). Leave empty to include all package types.",
          default: '',
        },
        includePrerelease: {
          type: 'boolean',
          description:
            'When enabled, sets prerelease=true so preview, alpha, beta, and release-candidate NuGet package versions are included in results.',
          default: false,
        },
        minDownloads: {
          type: 'integer',
          description:
            'Post-filter minimum cumulative totalDownloads required for a package to be pushed to the dataset (0 to 100,000,000,000).',
          minimum: 0,
          maximum: 100000000000,
          default: 100,
        },
        verifiedOnly: {
          type: 'boolean',
          description:
            'When enabled, only returns packages with verified=true (reserved NuGet ID prefixes verified by NuGet.org).',
          default: false,
        },
        vulnerableOnly: {
          type: 'boolean',
          description:
            'When enabled, only returns packages whose latest matched version has one or more known security vulnerability advisories.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NuGet package records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nhtsa_vehicle_recalls',
    slug: 'nhtsa-vehicle-recalls',
    title: 'NHTSA Vehicle Recalls & Safety Complaints API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract official US DOT NHTSA vehicle safety recalls, owner complaints, component defects, remedies, crash/fire/injury counts, park-outside warnings, and OTA update flags via the live NHTSA API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataType: {
          type: 'string',
          description:
            "NHTSA safety data to extract: 'RECALLS' (official NHTSA recall campaigns), 'COMPLAINTS' (owner safety complaints & ODI reports), or 'BOTH' (interleaved recalls and complaints).",
          enum: ['RECALLS', 'COMPLAINTS', 'BOTH'],
          default: 'RECALLS',
        },
        makes: {
          type: 'array',
          description: "List of vehicle manufacturer makes to query (e.g., 'TESLA', 'FORD', 'TOYOTA', 'HONDA').",
          items: { type: 'string' },
          default: ['TESLA', 'FORD', 'TOYOTA'],
        },
        models: {
          type: 'array',
          description:
            "Optional list of vehicle models to query for each make/year (e.g., 'MODEL 3', 'CYBERTRUCK', 'BRONCO SPORT'). Leave empty ([]) to auto-discover models from NHTSA per make and model year.",
          items: { type: 'string' },
          default: [],
        },
        modelYears: {
          type: 'array',
          description: 'List of vehicle model years to inspect (e.g., [2024, 2023]).',
          items: { type: 'integer' },
          default: [2024, 2023],
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated NHTSA safety recall/complaint records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'wikimedia_brand_attention',
    slug: 'wikimedia-brand-attention',
    title: 'Wikipedia Brand & Quant Ticker Attention Signal API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract institutional Wikipedia pageview attention signals, 7d-vs-7d momentum percentages, daily traffic time-series, peak attention dates, Wikidata QIDs, and daily top-trending articles via the official Wikimedia REST v1 API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          description:
            "Choose 'WATCHLIST' to compute daily pageview time-series and momentum metrics for a custom list of brands/entities, or 'TOP_TRENDING' to extract the most-viewed Wikipedia pages for the latest finalized UTC day.",
          enum: ['WATCHLIST', 'TOP_TRENDING'],
          default: 'WATCHLIST',
        },
        articles: {
          type: 'array',
          description:
            "Wikipedia article titles or brand/company names to track in 'WATCHLIST' mode. Canonical titles and casing (e.g., 'NVIDIA' -> 'Nvidia') are resolved automatically via Wikipedia Page Summary.",
          items: { type: 'string' },
          default: [
            'Nvidia',
            'OpenAI',
            'Anthropic',
            'Apple Inc.',
            'Microsoft',
            'Eli Lilly and Company',
            'Novo Nordisk',
            'Palantir Technologies',
            'Tesla, Inc.',
            'Alphabet Inc.',
            'Amazon (company)',
            'Meta Platforms',
            'Taiwan Semiconductor Manufacturing Company',
            'Broadcom',
            'AMD',
            'SpaceX',
            'Stripe, Inc.',
            'Databricks',
            'Cloudflare',
            'Snowflake Inc.',
          ],
        },
        project: {
          type: 'string',
          description:
            "Target Wikimedia project domain without protocol (e.g., 'en.wikipedia', 'de.wikipedia', 'ja.wikipedia', 'fr.wikipedia').",
          default: 'en.wikipedia',
        },
        lookbackDays: {
          type: 'integer',
          description:
            "Number of finalized UTC days (ending yesterday UTC) to include in each 'WATCHLIST' daily pageview time-series and momentum calculation (2 to 90).",
          minimum: 2,
          maximum: 90,
          default: 14,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized Wikipedia attention records to emit to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'rubygems_maintainer_leads',
    slug: 'rubygems-maintainer-leads',
    title: 'RubyGems Packages, MFA Security & Maintainer API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official RubyGems.org REST API v1 to extract package metadata, download counts, MFA enforcement posture, source code repositories, and verified maintainer handles ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description: "Keyword or gem name to search on RubyGems.org (e.g., 'stripe', 'rails', 'oauth', 'graphql').",
          default: 'stripe',
        },
        minDownloads: {
          type: 'integer',
          description:
            'Minimum cumulative RubyGems download count required to retain a package record (0 to 100,000,000,000). Set to 0 to include all packages.',
          minimum: 0,
          maximum: 100000000000,
          default: 1000,
        },
        includeOwners: {
          type: 'boolean',
          description:
            'When enabled, fetches /api/v1/gems/{name}/owners.json with bounded concurrency and rate limiting to populate ownerHandles and ownerCount.',
          default: true,
        },
        requireSourceRepo: {
          type: 'boolean',
          description:
            'When enabled, excludes gems that lack a valid normalized sourceCodeUrl (e.g., GitHub, GitLab, or Bitbucket repository link).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized RubyGems package records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'pypistats_python_downloads',
    slug: 'pypistats-python-downloads',
    title: 'PyPI Python Package Downloads & Maintainers API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official PyPI JSON API and PyPIStats REST API for Python package download velocity, release metadata, author emails, licenses, and repository links ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        packages: {
          type: 'array',
          description:
            'List of PyPI package names to query (normalized per PEP 503). Defaults to 25 popular Python AI, data, and developer tooling packages when omitted or empty.',
          items: { type: 'string' },
          default: [
            'fastapi',
            'pydantic',
            'httpx',
            'openai',
            'anthropic',
            'langchain',
            'pytest',
            'pandas',
            'numpy',
            'scikit-learn',
            'torch',
            'transformers',
            'requests',
            'beautifulsoup4',
            'lxml',
            'sqlalchemy',
            'celery',
            'uvicorn',
            'ruff',
            'mypy',
            'playwright',
            'apify-client',
            'boto3',
            'polars',
            'duckdb',
          ],
        },
        minMonthlyDownloads: {
          type: 'integer',
          description:
            'Minimum trailing 30-day download count required for a package to be included (0 to 100,000,000,000). Set to 0 to include packages regardless of download volume or PyPIStats availability.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized PyPI package analytics records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_protocols_tvl',
    slug: 'defillama-protocols-tvl',
    title: 'DefiLlama DeFi Protocols TVL, Chains & Audits API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Query and filter the official DefiLlama Protocols REST API across 9,000+ global DeFi protocols by search query, category, blockchain, minimum TVL, audit links, and sort metric ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort protocols descending by Total Value Locked (USD), 7-day percentage TVL change, or 24-hour percentage TVL change.',
          enum: ['TVL_DESC', 'CHANGE_7D_DESC', 'CHANGE_1D_DESC'],
          default: 'TVL_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matching protocol name, slug, symbol, category, or description (e.g., 'Aave', 'Uniswap', 'Lido', 'EigenLayer').",
          default: '',
        },
        category: {
          type: 'string',
          description:
            "Optional case-insensitive category filter (e.g., 'Lending', 'Dexs', 'Liquid Staking', 'Restaking', 'Bridge', 'CEX', 'RWA').",
          default: '',
        },
        chain: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain name filter matching primaryChain or chains (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base', 'Binance', 'Polygon').",
          default: '',
        },
        minTvlUsd: {
          type: 'number',
          description:
            'Minimum Total Value Locked in USD (default: 1000000 for $1M+ protocols). Set to 0 to include protocols of all TVL sizes.',
          minimum: 0,
          maximum: 1000000000000,
          default: 1000000,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized DefiLlama protocol records to push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nasa_eonet_natural_hazards',
    slug: 'nasa-eonet-natural-hazards',
    title: 'NASA EONET Live Wildfires, Cyclones & Hazard API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official NASA Earth Observatory Natural Event Tracker (EONET) v3 API for live or historical global wildfires, tropical storms, volcanic eruptions, floods, landslides, and sea/lake ice events ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        status: {
          type: 'string',
          description:
            "Filter NASA EONET events by lifecycle status: 'open' (currently active hazards), 'closed' (resolved historical events), or 'all'.",
          enum: ['open', 'closed', 'all'],
          default: 'open',
        },
        category: {
          type: 'string',
          description:
            "NASA EONET hazard category filter. Select 'ALL' to include all hazard categories, or target a specific hazard category.",
          enum: ['ALL', 'wildfires', 'severeStorms', 'volcanoes', 'floods', 'landslides', 'seaLakeIce'],
          default: 'ALL',
        },
        days: {
          type: 'integer',
          description:
            'Limit events to the trailing N days (1 to 3,650 days). Default 180 returns active global wildfires, tropical cyclones, and volcanic activity.',
          minimum: 1,
          maximum: 3650,
          default: 180,
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter applied to event titles (e.g., 'Wildfire', 'Cyclone', 'Volcano', 'Arizona').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized NASA EONET hazard events to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'dexscreener_token_pools',
    slug: 'dexscreener-token-pools',
    title: 'DexScreener Live DEX Liquidity, Volume & Token API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract real-time DEX token pools, liquidity, 24h volume, buys/sells, price changes, FDV, and top boosted tokens across Solana, Base, Ethereum, Arbitrum, and 50+ chains via the official DexScreener REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          description:
            "DexScreener endpoint mode: 'SEARCH' queries DEX pools by token symbol, pair, or address; 'BOOSTED_TOP' fetches top boosted tokens and resolves their live pools.",
          enum: ['SEARCH', 'BOOSTED_TOP'],
          default: 'SEARCH',
        },
        searchQuery: {
          type: 'string',
          description:
            "Token symbol, pair, or contract address query used in 'SEARCH' mode (e.g., 'SOL USDC', 'WETH USDC', or comma-separated queries like 'SOL USDC, WETH USDC').",
          default: 'SOL USDC',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional DexScreener chain ID filter (e.g., 'solana', 'base', 'ethereum', 'arbitrum', 'bsc'). Leave empty to include all chains.",
          default: '',
        },
        minLiquidityUsd: {
          type: 'number',
          description: 'Minimum pool liquidity in USD (0 to 100,000,000,000). Set to 0 to include pools of any liquidity tier.',
          minimum: 0,
          maximum: 100000000000,
          default: 1000,
        },
        minVolume24hUsd: {
          type: 'number',
          description: 'Minimum 24-hour trading volume in USD (0 to 100,000,000,000). Set to 0 to include all volume tiers.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized DEX pool records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'imf_weo_macro_forecasts',
    slug: 'imf-weo-macro-forecasts',
    title: 'IMF World Economic Outlook Macro Forecasts API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured IMF World Economic Outlook (WEO) country macroeconomic forecasts (real GDP growth, CPI inflation, nominal GDP, GDP per capita, government debt, unemployment, current account) via the official IMF DataMapper API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        indicatorCode: {
          type: 'string',
          description: 'Official IMF World Economic Outlook indicator code to extract from the IMF DataMapper API.',
          enum: ['NGDP_RPCH', 'PCPIPCH', 'NGDPD', 'NGDPDPC', 'GGXWDG_NGDP', 'LUR', 'BCA_NGDPD'],
          default: 'NGDP_RPCH',
        },
        countryCodes: {
          type: 'array',
          description:
            'Optional list of 3-letter ISO country codes (e.g., USA, CHN, DEU, JPN, IND, GBR, VNM). Leave empty ([]) to extract all available sovereign countries (or include regional aggregates when includeAggregates is enabled).',
          items: { type: 'string' },
          default: [],
        },
        startYear: {
          type: 'integer',
          description: "First calendar year (inclusive) to include in each country's forecast time series (1980 to 2035).",
          minimum: 1980,
          maximum: 2035,
          default: 2024,
        },
        endYear: {
          type: 'integer',
          description: "Last calendar year (inclusive) to include in each country's forecast time series (1980 to 2035).",
          minimum: 1980,
          maximum: 2035,
          default: 2029,
        },
        includeAggregates: {
          type: 'boolean',
          description:
            'When enabled, includes IMF regional and analytical group aggregates (e.g., WEOWORLD, EURO, ADVEC, AFQ) alongside sovereign countries. When disabled, returns only sovereign countries.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized IMF WEO forecast records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'hackernews_yc_hiring_launches',
    slug: 'hackernews-yc-hiring-launches',
    title: "Hacker News Who's Hiring & Show HN Startup Leads",
    category: 'Hiring & Jobs',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured startup job postings from Ask HN: Who is hiring? threads and Show HN product launches via the official Hacker News Algolia Search API v1, including company names, roles, locations, remote flags, salaries, emails, and URLs ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          description:
            "Hacker News data stream to extract: 'WHO_IS_HIRING' (latest monthly Ask HN: Who is hiring? top-level company job postings) or 'SHOW_HN' (recent Show HN startup and product launches).",
          enum: ['WHO_IS_HIRING', 'SHOW_HN'],
          default: 'WHO_IS_HIRING',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword, technology stack, role, or location filter passed directly to the Hacker News Algolia API (e.g., 'Python', 'AI', 'Remote', 'San Francisco'). Leave empty to fetch all posts.",
          default: '',
        },
        remoteOnly: {
          type: 'boolean',
          description: 'When enabled, returns only posts where remote work is mentioned (isRemote = true).',
          default: false,
        },
        minPoints: {
          type: 'integer',
          description: 'Minimum Hacker News upvote points required in SHOW_HN mode (0 to 10,000). Set to 0 to include all Show HN launches.',
          minimum: 0,
          maximum: 10000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized Hacker News hiring or launch records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form_c_crowdfunding',
    slug: 'sec-form-c-crowdfunding',
    title: 'SEC Form C Startup Crowdfunding & Financials XML',
    category: 'Startups & Funding',
    pricePerItemUsd: 0.0035,
    description:
      'Extract live US SEC EDGAR Form C, C/A, C-U & C-AR Reg CF startup crowdfunding filings via official EFTS search and Archives XML: target and max offering amounts, funding portals, revenue, cash, net income, employees, deadlines, websites, and CEO signers ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Regulation Crowdfunding form filter: 'ALL_CROWDFUNDING' (C, C/A, C-U, C-AR), 'FORM_C_INITIAL' (initial Form C offerings only), 'FORM_C_PROGRESS' (Form C-U progress updates), or 'FORM_C_ANNUAL' (Form C-AR annual reports).",
          enum: ['ALL_CROWDFUNDING', 'FORM_C_INITIAL', 'FORM_C_PROGRESS', 'FORM_C_ANNUAL'],
          default: 'ALL_CROWDFUNDING',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form C filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., startup name, funding portal such as 'Wefunder' or 'StartEngine', or sector keyword like 'robotics' or 'biotech'). Leave blank to stream all recent filings.",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description: "Optional 2-character SEC issuer state or country code (e.g., 'CA', 'NY', 'TX', 'DE').",
          default: '',
        },
        parseXmlDetails: {
          type: 'boolean',
          description:
            "Fetch and parse each filing's primary_doc.xml from SEC EDGAR Archives for target/max offering amounts, intermediary portal, security type, revenue, cash, net income, employees, website, and CEO signer. Disable for faster EFTS-only metadata mode.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized SEC Form C crowdfunding records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_device_510k',
    slug: 'openfda-device-510k',
    title: 'FDA 510(k) Medical Device Clearances & Applicant API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA 510(k) premarket medical device clearances via the official openFDA 510(k) API, filtering by keyword, Lucene query, FDA advisory committee panel, or country code with decision dates, product codes, applicants, and CDRH PMN links ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized FDA 510(k) device clearance records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional device name or applicant keyword (e.g., \'ai\', \'surgical\', \'imaging\') or raw openFDA Lucene syntax when a field colon is present (e.g., \'product_code:QAS\' or \'device_name:"MRI" AND decision_code:SESE\'). Leave empty for latest clearances.',
          default: '',
        },
        advisoryCommittee: {
          type: 'string',
          description:
            "Optional 2-letter FDA advisory committee panel code (e.g., 'RA' for Radiology, 'CV' for Cardiovascular, 'SU' for General & Plastic Surgery, 'OR' for Orthopedic).",
          default: '',
        },
        countryCode: {
          type: 'string',
          description: "Optional 2-letter ISO applicant country code (e.g., 'US', 'DE', 'JP', 'GB', 'CN').",
          default: '',
        },
      },
      required: [],
    },
  },
  {
    toolName: 'geckoterminal_dex_pools',
    slug: 'geckoterminal-dex-pools',
    title: 'GeckoTerminal Multi-Chain DEX Trending Pools API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live DEX trending pools, top liquidity pools, and newly launched pairs across Solana, Ethereum, Base, Arbitrum, BSC, Polygon, Avalanche, Sui, and TON via the official GeckoTerminal REST API v2 with USD volume, 24h transactions, FDV, and token/DEX metadata ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          description:
            "GeckoTerminal API v2 pool endpoint mode: 'TRENDING' fetches trending DEX pools, 'TOP_POOLS' extracts top liquidity/volume pools, and 'NEW_POOLS' captures newly created on-chain pools.",
          enum: ['TRENDING', 'TOP_POOLS', 'NEW_POOLS'],
          default: 'TRENDING',
        },
        network: {
          type: 'string',
          description:
            "Target GeckoTerminal blockchain network slug or 'ALL' to query cross-network trending/new pools (and Solana, Ethereum, Base for TOP_POOLS).",
          enum: ['ALL', 'solana', 'eth', 'base', 'arbitrum', 'bsc', 'polygon_pos', 'avax', 'sui-network', 'ton'],
          default: 'ALL',
        },
        minLiquidityUsd: {
          type: 'number',
          description: 'Minimum pool reserve liquidity in USD (0 to 100,000,000,000). Set to 0 to include newly launched pools of any liquidity tier.',
          minimum: 0,
          maximum: 100000000000,
          default: 1000,
        },
        minVolume24hUsd: {
          type: 'number',
          description: 'Minimum 24-hour trading volume in USD (0 to 100,000,000,000). Set to 0 to include all volume tiers.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized GeckoTerminal DEX pool records to extract and push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'kraken_spot_markets',
    slug: 'kraken-spot-markets',
    title: 'Kraken Pro Spot Orderbook, VWAP & Volume API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Kraken Spot trading pairs, top-of-book bid/ask spreads (bps), 24h OHLCV, VWAP, trade counts, max margin leverage, and tick sizes via the official Kraken Spot Public REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        quoteCurrency: {
          type: 'string',
          description:
            "Filter spot pairs by quote currency ('USD', 'EUR', 'USDC', 'USDT', 'BTC'), or select 'ALL' to include all Kraken quote currencies.",
          enum: ['USD', 'EUR', 'USDC', 'USDT', 'BTC', 'ALL'],
          default: 'USD',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive filter matched against Kraken pairKey, wsname, altname, baseAsset, or quoteAsset (e.g., 'BTC', 'XBT/USD', 'SOL', 'ETH').",
          default: '',
        },
        onlineOnly: {
          type: 'boolean',
          description:
            "When enabled, returns only actively trading spot pairs (status == 'online'). Disable to include cancel_only, post_only, or maintenance pairs.",
          default: true,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort extracted spot markets by 24h trade count descending, estimated 24h quote volume descending, or pair symbol ascending.',
          enum: ['TRADES_24H_DESC', 'VOLUME_24H_DESC', 'PAIR_ASC'],
          default: 'TRADES_24H_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized Kraken spot market records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'orcid_research_scholars',
    slug: 'orcid-research-scholars',
    title: 'ORCID Biotech & Academic Principal Investigators API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live researcher profiles, ORCID iDs, verified public emails, alternate names, and institutional affiliations directly from the official ORCID Public API v3.0 Expanded Search endpoint ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "ORCID Solr search query supporting keywords, research topics, author names, and boolean expressions (e.g., 'crispr', 'machine learning', 'protein folding', or 'crispr OR cas9').",
          default: 'crispr',
        },
        affiliationFilter: {
          type: 'string',
          description:
            'Optional institution or organization name appended to the Solr query as AND affiliation-org-name:"..." (e.g., \'Stanford\', \'MIT\', \'Harvard University\', \'Oxford\').',
          default: '',
        },
        requireAffiliation: {
          type: 'boolean',
          description:
            'When enabled, post-filters extracted records to keep only researchers with at least one recorded institutional affiliation (institutionCount > 0).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized ORCID researcher records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'zenodo_open_research',
    slug: 'zenodo-open-research',
    title: 'CERN Zenodo Open AI Datasets, Software & DOIs API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract open research datasets, software repositories, preprints, DOIs, creator ORCIDs, affiliations, file counts, byte sizes, and download/view stats from the official CERN Zenodo REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            'Zenodo full-text or Lucene query string (e.g., \'llm benchmark\', \'genomics dataset\', \'title:"RAG"\'). Leave empty to browse all matching records by sort order.',
          default: 'llm benchmark',
        },
        resourceType: {
          type: 'string',
          description: "Filter by Zenodo resource type: 'ALL', 'dataset', 'software', or 'publication'.",
          enum: ['ALL', 'dataset', 'software', 'publication'],
          default: 'ALL',
        },
        accessRight: {
          type: 'string',
          description: "Filter by Zenodo access status: 'ALL', 'open', or 'restricted'.",
          enum: ['ALL', 'open', 'restricted'],
          default: 'ALL',
        },
        sortBy: {
          type: 'string',
          description: "Zenodo API result sort order: 'bestmatch' (relevance) or 'mostrecent' (newest first).",
          enum: ['bestmatch', 'mostrecent'],
          default: 'bestmatch',
        },
        minDownloads: {
          type: 'integer',
          description: 'Minimum total Zenodo file downloads required to include a record (0 to 100,000,000). Set to 0 to include all records.',
          minimum: 0,
          maximum: 100000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized Zenodo research records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'deps_dev_openssf_intel',
    slug: 'deps-dev-openssf-intel',
    title: 'deps.dev OpenSSF Scorecard & Supply-Chain Risk Intel API',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.003,
    description:
      'Query the official Google Open Source Insights (deps.dev API v3) across PyPI, npm, Cargo, Go, Maven, and NuGet for package security advisories, SLSA/publish attestations, dependency graph counts, OpenSSF Scorecard scores, GitHub stars/forks, and OSS-Fuzz coverage ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        ecosystem: {
          type: 'string',
          description:
            'Target open-source package ecosystem supported by deps.dev v3: PYPI, NPM, CARGO, GO, MAVEN, or NUGET.',
          enum: ['PYPI', 'NPM', 'CARGO', 'GO', 'MAVEN', 'NUGET'],
          default: 'PYPI',
        },
        packages: {
          type: 'array',
          description:
            "Package names to inspect in the selected ecosystem (e.g., 'fastapi' for PYPI, '@actions/core' for NPM, 'github.com/gin-gonic/gin' for GO, 'org.apache.logging.log4j:log4j-core' for MAVEN).",
          items: { type: 'string' },
          default: [
            'fastapi',
            'pydantic',
            'httpx',
            'requests',
            'urllib3',
            'cryptography',
            'openai',
            'anthropic',
            'pytest',
            'numpy',
            'pandas',
            'torch',
            'sqlalchemy',
            'uvicorn',
            'aiohttp',
            'celery',
            'ruff',
            'mypy',
            'beautifulsoup4',
            'lxml',
            'boto3',
            'flask',
          ],
        },
        includeDependencies: {
          type: 'boolean',
          description:
            "When enabled, fetches the deps.dev :dependencies graph for each package's default version to compute directDependenciesCount and totalDependenciesCount.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized package risk records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_food_enforcement',
    slug: 'openfda-food-enforcement',
    title: 'OpenFDA Food Recalls & Enforcement API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA openFDA Food Enforcement Recall API by keyword or Lucene syntax, hazard classification (Class I/II/III), recall status, recalling firm, distribution pattern, and US state ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        classification: {
          type: 'string',
          description:
            "Filter by FDA recall hazard classification (Class I, Class II, Class III) or select 'ALL' to include every classification.",
          enum: ['ALL', 'Class I', 'Class II', 'Class III'],
          default: 'ALL',
        },
        status: {
          type: 'string',
          description:
            "Filter by FDA food recall enforcement status ('Ongoing', 'Completed', 'Terminated') or select 'ALL' to include every status.",
          enum: ['ALL', 'Ongoing', 'Completed', 'Terminated'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional food recall keyword/phrase (e.g., \'listeria\', \'salmonella\', \'undeclared peanut\') or raw openFDA Lucene syntax when a field colon is present (e.g., \'recalling_firm:"Trader Joe" AND distribution_pattern:CA\').',
          default: '',
        },
        stateFilter: {
          type: 'string',
          description: "Optional 2-letter US state or territory postal code filter (e.g., 'CA', 'NY', 'TX', 'IL').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA food enforcement recall records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nws_active_weather_alerts',
    slug: 'nws-active-weather-alerts',
    title: 'NOAA NWS Active Weather Alerts & Warnings API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US National Weather Service (NOAA/NWS) active alerts GeoJSON API for real-time watches, warnings, advisories, severity/urgency/certainty ratings, UGC geocodes, and effective/expiry windows across US states, territories, and marine zones ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        severity: {
          type: 'string',
          description:
            "Filter active NWS alerts by severity level ('ALL', 'Extreme', 'Severe', 'Moderate', 'Minor'). Keep 'ALL' to return all active US weather alerts.",
          enum: ['ALL', 'Extreme', 'Severe', 'Moderate', 'Minor'],
          default: 'ALL',
        },
        certainty: {
          type: 'string',
          description: "Filter active NWS alerts by forecast certainty ('ALL', 'Observed', 'Likely', 'Possible').",
          enum: ['ALL', 'Observed', 'Likely', 'Possible'],
          default: 'ALL',
        },
        stateCode: {
          type: 'string',
          description:
            "Optional 2-letter US state, territory, or NWS marine zone code (e.g., 'TX', 'CA', 'FL', 'AK', 'PZ'). Leave blank for nationwide active alerts.",
          default: '',
        },
        eventFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring or comma-separated filter applied to alert event names (e.g., 'Tornado Warning', 'Flood', 'Gale Warning').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized NWS weather alert records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'coinbase_spot_market',
    slug: 'coinbase-spot-market',
    title: 'Coinbase Spot Market Data & Volume API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Query live spot market pairs, 24h OHLC prices, 24h percentage change, and 24h/30d spot & RFQ volumes from the official Coinbase Exchange REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        quoteCurrency: {
          type: 'string',
          description:
            "Filter spot markets by quote currency ('USD', 'USDC', 'EUR', 'BTC'), or select 'ALL' to include all Coinbase Exchange quote markets.",
          enum: ['USD', 'USDC', 'EUR', 'BTC', 'ALL'],
          default: 'USD',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive filter matched against product ID, base currency, or display name (e.g., 'BTC', 'SOL-USD', 'ETH'). Leave empty to rank top liquid pairs.",
          default: '',
        },
        activeOnly: {
          type: 'boolean',
          description:
            "When enabled, returns only actively trading spot pairs (status='online' and trading_disabled=false). Disable to include delisted or halted pairs.",
          default: true,
        },
        minVolume30dUsd: {
          type: 'number',
          description:
            'Minimum 30-day spot trading volume in USD (e.g., 10000000 for $10M+ 30d volume). Set to 0 to include markets of any volume.',
          minimum: 0,
          maximum: 10000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Coinbase spot market records to extract and push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'aviationweather_metar_ops',
    slug: 'aviationweather-metar-ops',
    title: 'Aviation Weather METAR Airport Ops & Flight Categories API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query live airport METAR weather reports, flight categories (VFR/MVFR/IFR/LIFR), temperature, dewpoint, wind speed/gusts, visibility, cloud cover, and altimeter pressure from the official US NOAA/NWS Aviation Weather Center API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        airportCodes: {
          type: 'array',
          description:
            "List of 3-4 character ICAO/station codes (e.g., 'KJFK', 'EGLL', 'OMDB'). Automatically batched in chunks of up to 50 stations. Clear this list to use the geographic bounding box (bbox) instead.",
          items: { type: 'string' },
          default: [
            'KJFK',
            'KLAX',
            'KORD',
            'KATL',
            'KDFW',
            'KDEN',
            'KSFO',
            'KSEA',
            'KMIA',
            'KBOS',
            'KIAH',
            'KEWR',
            'KLAS',
            'KPHX',
            'KMEM',
            'KSDF',
            'PANC',
            'CYYZ',
            'EGLL',
            'LFPG',
            'EDDF',
            'EHAM',
            'OMDB',
            'VHHH',
            'RJTT',
          ],
        },
        bbox: {
          type: 'string',
          description:
            "Optional geographic bounding box formatted as 'minLat,minLon,maxLat,maxLon' (e.g., '24,-125,50,-66' for US CONUS). Used when Airport ICAO Codes is explicitly empty.",
          default: '',
        },
        flightCategoryFilter: {
          type: 'string',
          description:
            'Filter stations after keeping the latest METAR per airport: ALL, VFR, MVFR, or IFR_OR_WORSE (matches IFR and LIFR low-visibility disruptions).',
          enum: ['ALL', 'VFR', 'MVFR', 'IFR_OR_WORSE'],
          default: 'ALL',
        },
        hoursBack: {
          type: 'integer',
          description:
            'Hours back to query the Aviation Weather METAR archive (1 to 24). Deduplicated to keep only the freshest observation per airport.',
          minimum: 1,
          maximum: 24,
          default: 3,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of unique airport METAR records to push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form_144_insider_sales',
    slug: 'sec-form-144-insider-sales',
    title: 'SEC Form 144 Insider Planned Sales API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Query live US SEC EDGAR Form 144 and Form 144/A planned insider stock sale notices via official EFTS search and structured primary_doc.xml parsing: issuer, ticker, seller, relationship, broker, shares to sell, market value USD, shares outstanding, % outstanding, and approx sale date ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by SEC Form 144 filing type: 'ALL_144' (initial Form 144 & 144/A amendments) or 'INITIAL_144_ONLY' (initial Form 144 planned sale notices only).",
          enum: ['ALL_144', 'INITIAL_144_ONLY'],
          default: 'ALL_144',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., broker name like 'Morgan Stanley', issuer name, ticker, or executive seller name). Leave blank to stream all recent Form 144 filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional 2-letter SEC business state or country code (e.g., 'CA', 'NY', 'TX', 'MA') matched against filing biz_states.",
          default: '',
        },
        minMarketValueUsd: {
          type: 'number',
          description:
            'Minimum aggregate market value in USD of the planned sale (e.g., 1000000 for $1M+ insider sales). Requires structured XML details; set to 0 to include all filings.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        parseXmlDetails: {
          type: 'boolean',
          description:
            "When enabled, fetches and parses each filing's structured EDGAR XML document to extract sellerName, relationshipToIssuer, brokerName, exchangeName, sharesToBeSold, aggregateMarketValueUsd, sharesOutstanding, pctOfOutstanding, and approxSaleDate.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form 144 planned insider sale records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'frankfurter_ecb_fx_rates',
    slug: 'frankfurter-ecb-fx-rates',
    title: 'Frankfurter ECB Foreign Exchange Rates & Analytics API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live and historical European Central Bank (ECB) foreign exchange reference rates, daily time series, period % change, high/low bounds, and range volatility analytics via the official Frankfurter v1 REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        baseCurrency: {
          type: 'string',
          description:
            "3-letter ISO 4217 base currency code supported by the ECB / Frankfurter API (e.g., 'USD', 'EUR', 'GBP', 'JPY').",
          default: 'USD',
        },
        targetCurrencies: {
          type: 'array',
          description:
            "Optional list of 3-letter ISO 4217 target currency codes (e.g., ['EUR', 'GBP', 'JPY']). Leave empty to extract all available ECB quote currencies.",
          items: { type: 'string' },
          default: [],
        },
        lookbackDays: {
          type: 'integer',
          description:
            'Number of calendar days ending today (UTC) to retrieve daily ECB reference rates and compute period change and range volatility (2 to 3,650 days).',
          minimum: 2,
          maximum: 3650,
          default: 30,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort extracted currency pairs by currency code alphabetically, largest absolute period % change, or highest period range volatility %.',
          enum: ['CODE_ASC', 'CHANGE_ABS_DESC', 'VOLATILITY_DESC'],
          default: 'CODE_ASC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized ECB currency pair analytics records to push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'apple_podcasts_top_charts',
    slug: 'apple-podcasts-top-charts',
    title: 'Apple Podcasts Top Charts & RSS Feed Extractor',
    category: 'Creators & Media',
    pricePerItemUsd: 0.002,
    description:
      'Fetch live Apple Podcasts Top Charts by country and optional genre filter, batch-enriched via the official iTunes Lookup API with direct RSS feed URLs, episode counts, latest episode dates, advisory ratings, and 600px artwork ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        country: {
          type: 'string',
          description:
            "Two-letter ISO 3166-1 alpha-2 country code for the Apple Podcasts chart (e.g., 'us', 'gb', 'ca', 'au', 'de', 'jp').",
          default: 'us',
        },
        genreFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against Apple chart genres (e.g., 'Business', 'Technology', 'News', 'Comedy', 'True Crime'). Leave blank for all genres.",
          default: '',
        },
        enrichFeeds: {
          type: 'boolean',
          description:
            'When enabled, calls the official iTunes Lookup API in chunks of up to 50 IDs to attach direct RSS feedUrl, episodeCount, primaryGenre, latestEpisodeDate, contentAdvisoryRating, and 600px artwork.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of top chart podcast records to extract and push to the dataset (1 to 100).',
          minimum: 1,
          maximum: 100,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_reg_a_offerings',
    slug: 'sec-reg-a-offerings',
    title: 'SEC Reg A+ (Form 1-A) Offerings & Financials API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Query live US SEC EDGAR Regulation A+ Form 1-A and Form 1-A/A offerings via official EFTS search and primary XML parsing: Tier 1/2 classification, aggregate offering USD, price per security, assets, cash, revenue, net income, employees, auditors, and state jurisdictions ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form 1-A filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., issuer name, 'real estate', 'software', 'biotech', or 'DealMaker'). Leave blank to stream all recent Regulation A+ filings.",
          default: '',
        },
        includeAmendments: {
          type: 'boolean',
          description:
            'Include Form 1-A/A pre-qualification amendments alongside initial Form 1-A filings. Disable to return only initial Form 1-A offerings.',
          default: true,
        },
        tierFilter: {
          type: 'string',
          description:
            "Filter offerings by SEC Regulation A tier: 'ALL', 'Tier1' (up to $20M in 12 months), or 'Tier2' (up to $75M in 12 months).",
          enum: ['ALL', 'Tier1', 'Tier2'],
          default: 'ALL',
        },
        minAggregateOfferingUsd: {
          type: 'number',
          description:
            'Minimum total aggregate offering amount in USD (e.g., 5000000 for $5M+ raises). Set to 0 to include offerings of all sizes.',
          minimum: 0,
          maximum: 1000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form 1-A Regulation A+ offering records to push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nyfed_reference_rates',
    slug: 'nyfed-reference-rates',
    title: 'NY Fed Reference Rates API (SOFR, EFFR, OBFR, BGCR, TGCR)',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Query official Federal Reserve Bank of New York reference interest rates (SOFR, EFFR, OBFR, TGCR, BGCR) and SOFR Averages & Index (SOFRAI) with percentiles, Fed Funds target ranges, repo volumes ($B), and compound averages via the live NY Fed Markets API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        rateType: {
          type: 'string',
          description:
            "NY Fed reference rate benchmark to extract: 'ALL' returns all published rate types, or filter to a single benchmark ('SOFR', 'EFFR', 'OBFR', 'TGCR', 'BGCR', or 'SOFRAI').",
          enum: ['ALL', 'SOFR', 'EFFR', 'OBFR', 'TGCR', 'BGCR', 'SOFRAI'],
          default: 'ALL',
        },
        lookbackDays: {
          type: 'integer',
          description:
            'Number of UTC calendar days to look back from today (1 to 365). When set to 1, automatically falls back to the NY Fed latest rates endpoint if the 1-day search window has no matching published rates (such as weekends or holidays).',
          minimum: 1,
          maximum: 365,
          default: 30,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NY Fed reference rate records to extract and push to the dataset (1 to 2,000), sorted descending by effectiveDate and rateType.',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'kraken_futures_funding',
    slug: 'kraken-futures-funding',
    title: 'Kraken Futures Perpetual Funding Rates, OI & Basis API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Query live Kraken Futures perpetual and dated contract tickers, funding rates, funding predictions, mark-index basis (bps), open interest, 24h quote volume, and VWAP from the official Kraken Futures Public Market Data REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        contractTag: {
          type: 'string',
          description:
            "Filter Kraken Futures contracts by instrument lifecycle tag: 'PERPETUAL' (continuous perpetual swaps PF_*), 'ALL' (all perpetual and dated expiries), 'MONTH' (monthly expiries), or 'QUARTER' (quarterly expiries).",
          enum: ['PERPETUAL', 'ALL', 'MONTH', 'QUARTER'],
          default: 'PERPETUAL',
        },
        quoteFilter: {
          type: 'string',
          description:
            "Optional quote currency suffix filter matched against the contract pair (e.g., 'USD' matches pairs ending with ':USD'). Leave empty ('') to include all quote currencies.",
          default: 'USD',
        },
        excludeSuspended: {
          type: 'boolean',
          description:
            'When enabled, excludes contracts marked as suspended by Kraken Futures. Disable to include suspended contracts.',
          default: true,
        },
        minVolumeQuoteUsd: {
          type: 'number',
          description:
            'Minimum 24-hour quote volume in USD (volumeQuote) required for a contract to be included. Set to 0 to include contracts of all volume levels.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort extracted futures contracts by 24h USD quote volume descending, absolute funding rate descending, or open interest descending.',
          enum: ['VOLUME_QUOTE_DESC', 'ABS_FUNDING_DESC', 'OPEN_INTEREST_DESC'],
          default: 'VOLUME_QUOTE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Kraken Futures contract records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_nport_fund_holdings',
    slug: 'sec-nport-fund-holdings',
    title: 'SEC Form NPORT-P Mutual Fund & ETF Holdings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Search official US SEC EDGAR Form NPORT-P and NPORT-P/A mutual fund & ETF monthly portfolio filings via EFTS and XML parsing: fund CIK/LEI, net assets, issuer name, CUSIP, ISIN, asset category, balance, USD market value, and % of net assets ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window mapped to SEC EFTS custom startdt/enddt bounds ('7d', '30d', '90d', or '1y').",
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword, fund family, ETF name, or portfolio company searched via SEC EDGAR EFTS (e.g., 'Vanguard', 'iShares', 'BlackRock', 'NVIDIA', 'AI'). Leave empty for latest filings across all funds.",
          default: '',
        },
        includeAmendments: {
          type: 'boolean',
          description:
            'When enabled, searches both original Form NPORT-P filings and Form NPORT-P/A amendments. Disable to exclude NPORT-P/A filings.',
          default: true,
        },
        maxHoldingsPerFund: {
          type: 'integer',
          description:
            'Maximum number of top portfolio holdings (sorted largest valUSD first) extracted from each matched NPORT-P filing (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 25,
        },
        minHoldingValueUsd: {
          type: 'number',
          description:
            'Optional post-filter keeping only holdings with valUSD >= this USD threshold (e.g., 1000000 for $1M+ positions). Set 0 to include all holdings.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        assetCategoryFilter: {
          type: 'string',
          description:
            "Optional SEC NPORT-P assetCat filter (e.g., 'EC' for common equity, 'DBT' for debt, 'STIV' for short-term investment vehicles, 'DE' for equity derivatives; comma-separated supported). Leave empty for all asset types.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized holding records pushed to the dataset across matched NPORT-P filings (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'deribit_crypto_options_iv',
    slug: 'deribit-crypto-options-iv',
    title: 'Deribit Crypto Options & Implied Volatility API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Fetch live BTC, ETH, and SOL crypto option chains, mark implied volatility (IV %), bid/ask/mid/mark pricing, strike, expiration, open interest (contracts & USD), and 24h trading volume from the official Deribit public market data API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        currency: {
          type: 'string',
          description:
            "Option underlying currency to query from Deribit ('BTC', 'ETH', 'SOL', or 'ALL_BTC_ETH' to combine both BTC and ETH option chains).",
          enum: ['BTC', 'ETH', 'SOL', 'ALL_BTC_ETH'],
          default: 'BTC',
        },
        optionType: {
          type: 'string',
          description:
            "Filter contracts by option right: 'ALL' (both calls and puts), 'CALL' only, or 'PUT' only.",
          enum: ['ALL', 'CALL', 'PUT'],
          default: 'ALL',
        },
        minOpenInterest: {
          type: 'number',
          description:
            'Minimum contract open interest required to include an option contract (0 to 1,000,000,000). Set to 0 to include zero-OI contracts.',
          minimum: 0,
          maximum: 1000000000,
          default: 10,
        },
        sortBy: {
          type: 'string',
          description:
            'Ranking order applied before slicing to maxRecords: open interest descending, 24h USD volume descending, mark IV (%) descending, or nearest expiration ascending.',
          enum: ['OPEN_INTEREST_DESC', 'VOLUME_USD_DESC', 'MARK_IV_DESC', 'EXPIRY_ASC'],
          default: 'OPEN_INTEREST_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Deribit option contract records to push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'packagist_php_packages',
    slug: 'packagist-php-packages',
    title: 'Packagist PHP Composer Packages & Maintainers API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official Packagist PHP Composer REST API for packages, total/monthly/daily downloads, GitHub stars & forks, repository URLs, maintainer handles, and abandonment status ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Packagist package search query (e.g., 'laravel', 'symfony', 'monolog', 'guzzle'). Can be left empty only when packageType is set.",
          default: 'laravel',
        },
        packageType: {
          type: 'string',
          description:
            "Optional Packagist Composer package type filter sent as the 'type' query parameter (e.g., 'library', 'symfony-bundle', 'laravel-package', 'composer-plugin', 'project'). Leave empty to include all package types.",
          default: '',
        },
        minDownloads: {
          type: 'integer',
          description:
            'Post-filter minimum cumulative totalDownloads required for a package to be pushed to the dataset (0 to 100,000,000,000).',
          minimum: 0,
          maximum: 100000000000,
          default: 1000,
        },
        includeDetails: {
          type: 'boolean',
          description:
            'When enabled, fetches GET https://packagist.org/packages/{vendor}/{package}.json per package (rate-limited <= 5 req/sec) to extract maintainers, packageType, monthlyDownloads, dailyDownloads, githubStars, and githubForks.',
          default: true,
        },
        excludeAbandoned: {
          type: 'boolean',
          description: 'When enabled, filters out packages marked as abandoned on Packagist.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Packagist package records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_ndc_directory',
    slug: 'openfda-ndc-directory',
    title: 'OpenFDA Drug NDC Directory API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA openFDA Drug NDC Directory API for product NDC codes, brand/generic names, labelers, NDA/OTC marketing categories, dosage forms, routes, active ingredients, and pharm classes ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        productType: {
          type: 'string',
          description:
            "Filter by FDA NDC product type classification, or select 'ALL' to include every product category.",
          enum: ['ALL', 'HUMAN PRESCRIPTION DRUG', 'HUMAN OTC DRUG', 'VACCINE', 'CELLULAR THERAPY'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional drug keyword (matches brand_name, generic_name, or labeler_name, e.g., \'Ibuprofen\', \'Lipitor\') or raw openFDA Lucene syntax when a field colon is present (e.g., \'marketing_category:NDA AND dosage_form:"TABLET"\' or \'marketing_start_date:[20240101 TO 20261231]\').',
          default: '',
        },
        labelerName: {
          type: 'string',
          description:
            'Optional pharmaceutical labeler/company name filter (e.g., \'AbbVie Inc.\', \'Pfizer\', \'Merck Sharp & Dohme LLC\'). Queries labeler_name:"<value>".',
          default: '',
        },
        finishedOnly: {
          type: 'boolean',
          description:
            'When enabled, filters exclusively for finished drug products (finished:true) and excludes bulk ingredients or unfinished drugs for further processing.',
          default: true,
        },
        sortBy: {
          type: 'string',
          description:
            "Result ordering mode: 'DEFAULT' (openFDA default index order) or 'MARKETING_START_DESC' (most recent marketing_start_date first).",
          enum: ['DEFAULT', 'MARKETING_START_DESC'],
          default: 'DEFAULT',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA NDC drug directory records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_animal_vet_events',
    slug: 'openfda-animal-vet-events',
    title: 'OpenFDA Animal & Veterinary Adverse Events API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query the official US FDA openFDA Animal & Veterinary Adverse Events API for CVM veterinary safety reports by species, drug brand/active ingredients, VedDRA reactions, seriousness flags, outcomes, and receive date ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        species: {
          type: 'string',
          description:
            'Filter veterinary adverse event reports by animal species (animal.species:"<species>"; \'Swine\' queries both \'Swine\' and openFDA\'s \'Pig\' term). Choose \'ALL\' to return reports across all species.',
          enum: ['ALL', 'Dog', 'Cat', 'Horse', 'Cattle', 'Swine'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional drug active ingredient, brand name, or VedDRA reaction term (e.g., 'Ivermectin', 'Heartgard', 'Vomiting', 'Fluralaner') searched across drug.active_ingredients.name, drug.brand_name, and reaction.veddra_term_name. Explicit openFDA Lucene clauses are also supported.",
          default: '',
        },
        seriousOnly: {
          type: 'boolean',
          description:
            'When enabled, filters exclusively for serious veterinary adverse event reports (serious_ae:true).',
          default: false,
        },
        dateRange: {
          type: 'string',
          description:
            "Filter reports by original FDA receive date window (90d, 1y, or 5y) via original_receive_date:[YYYYMMDD TO YYYYMMDD], or select 'ALL' to omit the date filter.",
          enum: ['ALL', '90d', '1y', '5y'],
          default: '5y',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA veterinary adverse event records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'homebrew_cli_analytics',
    slug: 'homebrew-cli-analytics',
    title: 'Homebrew CLI Analytics & Package Intelligence API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query the official Homebrew Formulae Analytics & Metadata JSON API for explicit CLI installs, formula installs, and macOS cask installs across 30d/90d/365d windows with install shares, homepages, licenses, versions, and dependencies ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        packageKind: {
          type: 'string',
          description:
            "Homebrew analytics feed to extract: 'FORMULA_ON_REQUEST' (explicit user-requested CLI tool installs), 'FORMULA_INSTALL' (all formula installs including dependencies), or 'CASK_INSTALL' (macOS desktop app & binary cask installs).",
          enum: ['FORMULA_INSTALL', 'FORMULA_ON_REQUEST', 'CASK_INSTALL'],
          default: 'FORMULA_ON_REQUEST',
        },
        window: {
          type: 'string',
          description: "Rolling Homebrew telemetry aggregation window ('30d', '90d', or '365d').",
          enum: ['30d', '90d', '365d'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter applied to Homebrew package names (e.g., 'python', 'aws', 'node', 'claude') before fetching per-package metadata.",
          default: '',
        },
        minInstalls: {
          type: 'integer',
          description:
            'Minimum Homebrew install count within the selected window (0 to 1,000,000,000). Defaults to 1,000 to focus on actively adopted developer tools.',
          minimum: 0,
          maximum: 1000000000,
          default: 1000,
        },
        includeMetadata: {
          type: 'boolean',
          description:
            'When enabled, enriches each filtered package concurrently from /api/formula/{name}.json or /api/cask/{token}.json with description, homepage, license, stableVersion, dependencies, and deprecation status.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Homebrew package records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n_cen_fund_census',
    slug: 'sec-n-cen-fund-census',
    title: 'SEC Form N-CEN Mutual Fund & ETF Census API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Extract mutual fund, ETF, closed-end fund, and UIT census data—series IDs, LEIs, CCOs, advisers, custodians, auditors, underwriters, transfer agents, and pricing services—from official US SEC EDGAR Form N-CEN and N-CEN/A XML filings ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window mapped to SEC EFTS custom startdt/enddt bounds ('30d', '90d', or '1y').",
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword, fund family, trust name, or service provider searched via SEC EDGAR EFTS (e.g., 'Vanguard', 'Fidelity', 'BlackRock', 'ETF'). Leave empty for latest N-CEN filings.",
          default: '',
        },
        includeAmendments: {
          type: 'boolean',
          description:
            'When enabled, searches both original Form N-CEN filings and Form N-CEN/A amendments. Disable to exclude N-CEN/A filings.',
          default: true,
        },
        maxSeriesPerFiling: {
          type: 'integer',
          description: 'Maximum number of fund series records emitted per matched N-CEN filing (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 10,
        },
        minTotalSeries: {
          type: 'integer',
          description:
            'Optional filter keeping only filings whose registrant-level <totalSeries> count is at least this threshold (0 to 10,000). Set 0 to include all filings regardless of series count.',
          minimum: 0,
          maximum: 10000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized N-CEN fund census records pushed to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_debt_auctions',
    slug: 'treasury-debt-auctions',
    title: 'US Treasury Debt Auctions, Yields & Bid-to-Cover API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Treasury securities auctions (Bills, Notes, Bonds, TIPS, FRNs, CMBs), CUSIPs, high/median yields, coupon rates, bid-to-cover demand ratios, and primary/indirect/direct bidder allocations via the official US Treasury Fiscal Data API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        securityType: {
          type: 'string',
          description:
            "Treasury security type to extract. 'Bill', 'Note', and 'Bond' filter security_type directly; 'TIPS', 'FRN', and 'CMB' filter Treasury's inflation-indexed, floating-rate, and cash management bill flags.",
          enum: ['ALL', 'Bill', 'Note', 'Bond', 'TIPS', 'FRN', 'CMB'],
          default: 'ALL',
        },
        cusip: {
          type: 'string',
          description:
            "Optional 9-character Treasury CUSIP identifier to filter auctions for a specific security (e.g., '912797WF0', '91282CRR4'). Leave empty to include all CUSIPs.",
          default: '',
        },
        lookbackDays: {
          type: 'integer',
          description: 'Number of calendar days prior to today to filter auction record_date (1 to 3,650 days).',
          minimum: 1,
          maximum: 3650,
          default: 365,
        },
        minBidToCover: {
          type: 'number',
          description:
            'Optional minimum bid-to-cover demand ratio (0 to 100). Set to 0 to include all auctions, including upcoming announced auctions with pending bid-to-cover results.',
          minimum: 0,
          maximum: 100,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury auction records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'epa_tri_facilities',
    slug: 'epa-tri-facilities',
    title: 'US EPA TRI Toxic Release Facilities & Contacts API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US EPA Toxics Release Inventory (TRI) facility records, parent company hierarchies, DUNS numbers, public & technical contacts, coordinates, closure flags, and EPA ECHO report URLs from the official US EPA Envirofacts REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        stateAbbr: {
          type: 'string',
          description:
            "2-letter US state or territory code (e.g., 'CA', 'TX', 'NY', 'OH', 'PR'), or 'ALL' to extract TRI facilities nationwide.",
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring match across facility name, parent company name, city, and public contact name (e.g., 'BAXTER', 'LOS ANGELES', 'SHELL').",
          default: '',
        },
        excludeClosed: {
          type: 'boolean',
          description:
            "When enabled, excludes facilities flagged as closed in EPA TRI (fac_closed_ind = '1' or 'Y'). Leave disabled to include all facilities.",
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized EPA TRI facility records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'fdic_bank_failures',
    slug: 'fdic-bank-failures',
    title: 'FDIC Bank Failures & Resolutions API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US bank failure records, acquiring institutions, resolution types, deposits, total assets, and FDIC estimated resolution costs from the official US FDIC BankFind Suite Failures API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        minFailYear: {
          type: 'integer',
          description:
            'Minimum bank failure year to include (1934 to 2030). Defaults to 2000 for modern FDIC failures; set to 1934 to include full historical records.',
          minimum: 1934,
          maximum: 2030,
          default: 2000,
        },
        state: {
          type: 'string',
          description:
            "Optional 2-letter US state or territory postal code (e.g., 'CA', 'NY', 'TX', 'IL'). Leave blank to include all states.",
          default: '',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive filter matched across failed bank name (NAME), acquiring institution (BIDNAME), city/state (CITYST), CERT, or FIN (e.g., 'Silicon Valley', 'First-Citizens', 'Santa Clara').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDIC bank failure records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_nt_late_filings',
    slug: 'sec-nt-late-filings',
    title: 'SEC Form NT Late Filings (NT 10-K & NT 10-Q) API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form NT 10-K and NT 10-Q (Rule 12b-25) late filing notifications with registrant CIK, ticker, SIC, locations, filing dates, and Part III narrative delay explanations via official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form NT type to retrieve: 'ALL_NT' (NT 10-K, NT 10-K/A, NT 10-Q, NT 10-Q/A), 'NT_10K' (NT 10-K & NT 10-K/A), or 'NT_10Q' (NT 10-Q & NT 10-Q/A).",
          enum: ['ALL_NT', 'NT_10K', 'NT_10Q'],
          default: 'ALL_NT',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR Form NT filings (e.g., company name, ticker, 'audit', 'going concern', 'restatement', or 'material weakness'). Leave empty for all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form NT filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        includeNarrative: {
          type: 'boolean',
          description:
            "When enabled, fetches each filing's primary SEC Archives HTML document to extract the Part III narrative excerpt and total clean character length.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form NT records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'hex_elixir_packages',
    slug: 'hex-elixir-packages',
    title: 'Hex.pm Elixir & Erlang Packages Registry API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Elixir and Erlang package metadata, semantic versions, download metrics (total, recent, weekly, daily), licenses, GitHub/HexDocs links, and retirement status from the official Hex.pm Registry REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Hex.pm package ranking order: RECENT_DOWNLOADS (trending/90-day downloads), TOTAL_DOWNLOADS (all-time), UPDATED_AT (most recently updated), INSERTED_AT (newly published), or NAME (alphabetical).',
          enum: ['RECENT_DOWNLOADS', 'TOTAL_DOWNLOADS', 'UPDATED_AT', 'INSERTED_AT', 'NAME'],
          default: 'RECENT_DOWNLOADS',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional Hex.pm package search query (e.g., 'phoenix', 'ecto', 'plug', 'telemetry'). Leave empty to browse all packages sorted by the chosen ranking.",
          default: '',
        },
        minTotalDownloads: {
          type: 'integer',
          description:
            'Filter out packages whose cumulative all-time downloads are below this threshold. Set to 0 to include all packages regardless of download count.',
          minimum: 0,
          maximum: 100000000000,
          default: 0,
        },
        excludeRetired: {
          type: 'boolean',
          description:
            'When enabled, excludes packages that have retired release entries (bool(retirements)). Disable to include packages with retirement notices.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Hex.pm package records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'polymarket_prediction_markets',
    slug: 'polymarket-prediction-markets',
    title: 'Polymarket Prediction Markets, Odds & Liquidity API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Polymarket prediction markets, implied Yes/No probabilities, orderbook bid/ask spreads, 24h and total USD volume, and liquidity metrics directly from the official Polymarket Gamma Markets API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        marketStatus: {
          type: 'string',
          description:
            "Filter markets by lifecycle status: 'ACTIVE' (open for trading), 'CLOSED' (resolved/closed markets), or 'ALL' (unfiltered across statuses).",
          enum: ['ACTIVE', 'CLOSED', 'ALL'],
          default: 'ACTIVE',
        },
        sortBy: {
          type: 'string',
          description: 'Server-side ranking order from Polymarket Gamma API (descending).',
          enum: ['VOLUME_24H_DESC', 'VOLUME_TOTAL_DESC', 'LIQUIDITY_DESC', 'NEWEST'],
          default: 'VOLUME_24H_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matched against market question, slug, and event title (e.g., 'Bitcoin', 'Fed', 'Election', 'AI').",
          default: '',
        },
        minVolumeUsd: {
          type: 'number',
          description:
            'Minimum cumulative USD trading volume required per market (0 to 10,000,000,000). Set to 0 to include markets of all sizes.',
          minimum: 0,
          maximum: 10000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Polymarket market records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'kalshi_prediction_markets',
    slug: 'kalshi-prediction-markets',
    title: 'Kalshi CFTC Prediction Markets & Contracts API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Kalshi CFTC-regulated prediction market contracts, binary YES/NO bid-ask dollar prices, implied probability %, 24h & total volume, open interest, and event URLs directly from the official Kalshi Trade API v2 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        status: {
          type: 'string',
          description:
            "Filter Kalshi markets by lifecycle status: 'open' (actively trading), 'closed' (awaiting settlement), 'settled' (finalized), or 'ALL' (omit status filter).",
          enum: ['open', 'closed', 'settled', 'ALL'],
          default: 'open',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter applied across ticker, eventTicker, title, yesSubtitle, and noSubtitle (e.g., 'Fed', 'Bitcoin', 'Inflation', 'Mars').",
          default: '',
        },
        eventTicker: {
          type: 'string',
          description:
            "Optional Kalshi event ticker to retrieve all contracts belonging to a specific event (e.g., 'KXELONMARS-99', 'KXCPI-26DEC').",
          default: '',
        },
        excludeParlays: {
          type: 'boolean',
          description:
            'When enabled, passes mve_filter=exclude to exclude multivariate sports/cross-category combo parlays and return clean standalone event contracts.',
          default: true,
        },
        minVolumeContracts: {
          type: 'number',
          description:
            'Minimum total traded contract volume required to include a market (0 to 1,000,000,000). Set to 0 to include newly listed or zero-volume contracts.',
          minimum: 0,
          maximum: 1000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Kalshi market contract records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_25_nse_delistings',
    slug: 'sec-25-nse-delistings',
    title: 'SEC Form 25-NSE Exchange Delistings XML API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form 25, 25-NSE, and amendment delisting notices via EFTS search and Archives XML/HTML parsing: exchange, issuer CIK/name, file number, address, security class, rule provision, and authorized signatory details ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by SEC Form 25 filing type: 'ALL_25' (exchange-initiated 25-NSE, issuer-initiated 25, and /A amendments), '25_NSE_ONLY' (exchange-filed Form 25-NSE & 25-NSE/A), or '25_ISSUER_ONLY' (issuer-filed voluntary Form 25 & 25/A).",
          enum: ['ALL_25', '25_NSE_ONLY', '25_ISSUER_ONLY'],
          default: 'ALL_25',
        },
        exchangeFilter: {
          type: 'string',
          description:
            "Optional exchange filter matched case-insensitively against the parsed exchangeName ('ALL', 'NASDAQ', 'NYSE', or 'CBOE').",
          enum: ['ALL', 'NASDAQ', 'NYSE', 'CBOE'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional full-text EFTS search query (e.g., issuer name, ticker symbol, exchange name, or CFR rule provision). Leave blank to stream all recent Form 25 delistings.',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) mapped to custom SEC EFTS startdt/enddt dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form 25 delisting records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_drug_enforcement',
    slug: 'openfda-drug-enforcement',
    title: 'FDA Drug Enforcement & Pharma Recalls API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA drug recall and enforcement reports directly from the official openFDA Drug Enforcement API with hazard classification, recall status, keyword or Lucene query, US state filters, normalized brand/generic drug names, and ISO dates ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        classification: {
          type: 'string',
          description:
            "Filter by FDA drug recall hazard classification ('Class I', 'Class II', 'Class III') or select 'ALL' to include every classification.",
          enum: ['ALL', 'Class I', 'Class II', 'Class III'],
          default: 'ALL',
        },
        status: {
          type: 'string',
          description:
            "Filter by FDA drug recall enforcement status ('Ongoing', 'Terminated', 'Completed', 'Pending') or select 'ALL' to include every status.",
          enum: ['ALL', 'Ongoing', 'Terminated', 'Completed', 'Pending'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional drug recall keyword or phrase matching recalling firm, product description, and reason for recall (e.g., \'pantoprazole\', \'impurity\', \'sterility\') or explicit openFDA Lucene syntax when a field colon is present (e.g., \'openfda.brand_name:"LIPITOR" AND state:NY\').',
          default: '',
        },
        state: {
          type: 'string',
          description:
            "Optional 2-letter US state or territory postal code of the recalling firm (e.g., 'NJ', 'NY', 'CA', 'IL').",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            'Sort drug recall records by FDA enforcement report publication date or recall initiation date (descending).',
          enum: ['REPORT_DATE_DESC', 'INITIATION_DATE_DESC'],
          default: 'REPORT_DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA drug recall records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_tga_liquidity',
    slug: 'treasury-tga-liquidity',
    title: 'US Treasury TGA Daily Liquidity & Deposits API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract daily US Treasury General Account (TGA) opening and closing cash balances, deposits, and withdrawals (in millions of USD) via the official US Treasury Fiscal Data Daily Treasury Statement (DTS) API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        accountFilter: {
          type: 'string',
          description:
            "Filter Daily Treasury Statement Operating Cash Balance rows by account category: 'ALL' (all rows), 'TGA_CLOSING_ONLY' (TGA Closing Balance), 'TGA_OPENING_ONLY' (TGA Opening Balance), or 'DEPOSITS_WITHDRAWALS' (Total TGA Deposits & Withdrawals).",
          enum: ['ALL', 'TGA_CLOSING_ONLY', 'TGA_OPENING_ONLY', 'DEPOSITS_WITHDRAWALS'],
          default: 'ALL',
        },
        lookbackDays: {
          type: 'integer',
          description:
            'Number of calendar days prior to today (UTC) to include via record_date:gte:{start_date} (1 to 3,650 days).',
          minimum: 1,
          maximum: 3650,
          default: 60,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Treasury TGA liquidity records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s3_shelf_registrations',
    slug: 'sec-s3-shelf-registrations',
    title: 'SEC Form S-3 & F-3 Shelf Registrations & Dilution API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form S-3, S-3ASR (WKSI), S-3/A, and S-3D shelf registrations with CIK, multi-ticker symbols, SIC, filing dates, cover-page offering amounts, and ATM offering flags via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form S-3 shelf registration subset to query: 'ALL_S3' (S-3, S-3ASR, S-3/A, S-3D), 'S3_ONLY' (S-3 and S-3/A), or 'S3ASR_WKSI_ONLY' (automatic S-3ASR WKSI shelves only).",
          enum: ['ALL_S3', 'S3_ONLY', 'S3ASR_WKSI_ONLY'],
          default: 'ALL_S3',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query (e.g., 'at-the-market', 'Biotech', 'Therapeutics', company name, or ticker). Leave empty for all matching S-3 shelf filings.",
          default: '',
        },
        sicCode: {
          type: 'string',
          description:
            "Optional 1-to-4-digit SIC prefix or substring filter (e.g., '2834' for Pharmaceutical Preparations, '283' for Drugs/Biotech, or '6798' for REITs). Leave empty for all industries.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form S-3 filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, downloads each primary S-3 HTML filing from SEC Archives to extract coverOfferingAmountText, mentionsAtmOffering, and a 500-char summaryExcerpt.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form S-3 shelf registration records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_device_recalls',
    slug: 'openfda-device-recalls',
    title: 'FDA Medical Device Recalls & Enforcement API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA medical device recall records via the official openFDA Device Recall API. Filter by recall status, keyword or Lucene query, 3-letter product code, or US state with device class, specialty, K/PMA numbers, root cause, and recall action details ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        recallStatus: {
          type: 'string',
          description:
            "Filter FDA medical device recalls by recall status ('ALL' for all statuses, 'Ongoing' or 'Open' for active 'Open, Classified' recalls, 'Terminated', or 'Completed').",
          enum: ['ALL', 'Ongoing', 'Terminated', 'Completed', 'Open'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional keyword or phrase matched against recalling_firm, product_description, reason_for_recall, and root_cause_description, or raw openFDA Lucene syntax when a field colon is present (e.g., \'recalling_firm:"Boston Scientific"\' or \'product_code:IZL AND state:CA\').',
          default: '',
        },
        productCode: {
          type: 'string',
          description:
            "Optional 3-letter FDA CDRH device product code (e.g., 'IZL', 'DQX', 'LLZ', 'KDI'). Leave empty for all device product codes.",
          default: '',
        },
        state: {
          type: 'string',
          description:
            "Optional 2-letter US state postal code of the recalling firm (e.g., 'CA', 'MN', 'MA', 'OH').",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            'Sort results by recall posting date or initiation date (newest first). Automatically falls back to unsorted if a query rejects sort.',
          enum: ['POSTED_DATE_DESC', 'INITIATED_DATE_DESC'],
          default: 'POSTED_DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA medical device recall records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_food_adverse_events',
    slug: 'openfda-food-adverse-events',
    title: 'FDA CAERS Food & Supplement Adverse Events API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA CAERS adverse event reports for foods, dietary supplements, and cosmetics from the official openFDA Food Event API. Filter by product brand, industry category, health outcome, and date range with clean schema normalization ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        outcomeFilter: {
          type: 'string',
          description:
            'Filter CAERS adverse event reports by clinical outcome (outcomes:"<val>"), or choose \'ALL\' to include all reported outcomes.',
          enum: [
            'ALL',
            'Hospitalization',
            'Death',
            'Life Threatening',
            'Other Serious or Important Medical Event',
            'Visited a Health Care Provider',
          ],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword or phrase matched across products.name_brand, products.industry_name, reactions, and outcomes (e.g., 'Citracal', 'Choking', 'Liver Injury'), or raw openFDA Lucene syntax when a field colon is present.",
          default: '',
        },
        industryName: {
          type: 'string',
          description:
            "Optional FDA product industry category filter for products.industry_name (e.g., 'Vit/Min/Prot/Unconv Diet(Human/Animal)', 'Cosmetics', 'Bakery Prod/Dough/Mix/Icing', 'Nuts/Edible Seed').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            "Filter reports by FDA date_created window ('1y', '3y', or '5y' via date_created:[YYYYMMDD TO YYYYMMDD]), or select 'ALL' to omit the date filter.",
          enum: ['ALL', '1y', '3y', '5y'],
          default: '5y',
        },
        sortBy: {
          type: 'string',
          description:
            "Result ordering: 'DATE_CREATED_DESC' sorts newest FDA CAERS reports first (date_created:desc, falling back cleanly without sort if rejected), or 'DEFAULT' omits explicit sorting.",
          enum: ['DEFAULT', 'DATE_CREATED_DESC'],
          default: 'DATE_CREATED_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA CAERS adverse event records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form_15_deregistrations',
    slug: 'sec-form-15-deregistrations',
    title: 'SEC Form 15 Deregistrations & Going-Dark Signals API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 15 (15-12G, 15-12B, 15-15D & /A) deregistration and reporting-suspension filings with CIK, ticker, SIC, location, filing URL, Rule 12g-4 / 15d-6 flags, and clean HTML summary excerpts via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 15 type to retrieve: 'ALL_15' (15-12G, 15-12B, 15-15D & amendments), '15_12G' (Section 12(g) termination), '15_12B' (Section 12(b) suspension), or '15_15D' (Section 15(d) suspension).",
          enum: ['ALL_15', '15_12G', '15_12B', '15_15D'],
          default: 'ALL_15',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR Form 15 filings (e.g., company name, ticker, 'merger', 'bankruptcy', or 'Rule 12g-4'). Leave empty for all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form 15 filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        excludeAbsTrusts: {
          type: 'boolean',
          description:
            'When enabled, filters out asset-backed securitization, receivables trust, and auto trust vehicles to surface operating corporate issuers.',
          default: false,
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, fetches each filing's primary SEC Archives HTML document to extract a clean summary excerpt (up to 450 chars), document length, and Rule 12g-4 / 15d-6 mention flags.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form 15 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nhtsa_safety_complaints',
    slug: 'nhtsa-safety-complaints',
    title: 'US DOT NHTSA Automotive Defect Complaints API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured US DOT NHTSA vehicle safety complaints, crash/fire flags, injury/death counts, affected components, VIN prefixes, and ODI narratives from the official NHTSA Complaints By Vehicle API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        make: {
          type: 'string',
          description:
            "Vehicle manufacturer make (e.g., 'TESLA', 'TOYOTA', 'HONDA', 'FORD'). Automatically uppercased.",
          default: 'TESLA',
        },
        model: {
          type: 'string',
          description:
            "Vehicle model name (e.g., 'MODEL 3', 'CAMRY', 'CIVIC', 'F-150'). Automatically uppercased.",
          default: 'MODEL 3',
        },
        modelYear: {
          type: 'integer',
          description: 'Vehicle model year to inspect (1995 to 2030).',
          minimum: 1995,
          maximum: 2030,
          default: 2023,
        },
        componentFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter on affected vehicle components (e.g., 'BRAKES', 'STEERING', 'ELECTRICAL'). Leave empty for all components.",
          default: '',
        },
        crashOnly: {
          type: 'boolean',
          description: 'When enabled, returns only safety complaints where a vehicle crash was reported (crash=true).',
          default: false,
        },
        fireOnly: {
          type: 'boolean',
          description: 'When enabled, returns only safety complaints where a vehicle fire was reported (fire=true).',
          default: false,
        },
        minInjuries: {
          type: 'integer',
          description:
            'Minimum number of reported injuries per complaint (0 to 1,000). Set to 1 or higher to isolate injury-causing incidents.',
          minimum: 0,
          maximum: 1000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NHTSA safety complaint records to push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'uniprot_biotech_proteins',
    slug: 'uniprot-biotech-proteins',
    title: 'UniProtKB Biotech Proteins, Drugs & Targets API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract reviewed Swiss-Prot & TrEMBL protein metadata, gene symbols, functional summaries, disease associations, DrugBank, ChEMBL, and PDB cross-references directly from the official EMBL-EBI / SIB UniProtKB REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        organismId: {
          type: 'integer',
          description:
            'NCBI Taxonomy organism ID filter (e.g., 9606 for Homo sapiens, 10090 for Mus musculus, 83333 for E. coli K-12). Set to 0 to search across all organisms.',
          minimum: 0,
          maximum: 10000000,
          default: 9606,
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional UniProtKB search query or keyword (e.g., 'TP53', 'EGFR', 'kinase', 'gene:BRCA1', or 'insulin receptor'). Leave empty to browse top proteins for the selected organism.",
          default: '',
        },
        reviewedOnly: {
          type: 'boolean',
          description:
            'When enabled, restricts results to manually curated Swiss-Prot entries (reviewed:true). Disable to include unreviewed TrEMBL records.',
          default: true,
        },
        minAnnotationScore: {
          type: 'number',
          description:
            'Minimum UniProt annotation score from 0 to 5 (e.g., 4 or 5 for deeply annotated targets). Set to 0 to include all annotation scores.',
          minimum: 0,
          maximum: 5,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized UniProtKB protein records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_rw_withdrawn_offerings',
    slug: 'sec-rw-withdrawn-offerings',
    title: 'SEC Form RW & AW Withdrawn IPOs & Offerings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form RW, RW WD, AW, and AW WD withdrawn offering filings with registrant CIK, ticker, SIC, locations, filing dates, Rule 477 flags, and clean withdrawal letter summaries via official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC registration withdrawal form scope: 'ALL_RW_AW' (RW, RW WD, AW, AW WD), 'RW_ONLY' (Form RW & RW WD withdrawn registration statements), or 'AW_ONLY' (Form AW & AW WD withdrawn amendments).",
          enum: ['ALL_RW_AW', 'RW_ONLY', 'AW_ONLY'],
          default: 'ALL_RW_AW',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text query against SEC EDGAR withdrawal filings (e.g., company name, ticker, 'Form S-1', 'Form F-1', 'Rule 477', or 'abandoned'). Leave empty for all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EDGAR custom startdt/enddt filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, fetches each filing's primary SEC Archives .htm/.txt document to extract summaryExcerpt (up to 450 chars), documentCharLength, and mentionsRule477.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form RW/AW records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_tender_offers_mna',
    slug: 'sec-tender-offers-mna',
    title: 'SEC EDGAR M&A Tender Offers & Going-Private API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Extract live US M&A tender offers (Schedule TO-T), issuer buyback tenders (Schedule TO-I), and going-private filings (Schedule 13E-3) from the official SEC EDGAR EFTS API and Archives HTML cover pages, including target tickers, co-filing counterparties, and offer prices ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC EDGAR M&A tender offer and going-private form category to query (automatically includes initial filings and '/A' amendments).",
          enum: ['ALL_TENDER_MNA', 'THIRD_PARTY_TO_T', 'ISSUER_BUYBACK_TO_I', 'GOING_PRIVATE_13E3'],
          default: 'ALL_TENDER_MNA',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text search query (e.g., company name, acquirer, ticker, or deal keyword like 'merger' or 'cash'). Leave empty for all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window mapped to SEC EFTS custom UTC date bounds (startdt to enddt).',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, fetches the primary filing HTML document from SEC EDGAR Archives (with multi-CIK 404 fallback) to extract summaryExcerpt, documentCharLength, and conservative detectedOfferPriceText.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of unique accession records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_drug_labels',
    slug: 'openfda-drug-labels',
    title: 'OpenFDA Drug Labels, Boxed Warnings & SPL API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US FDA Structured Product Labeling (SPL) drug labels, black box warnings, indications, dosage, routes, manufacturers, and RxCUI codes via the official openFDA Drug Labeling API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            "Sort FDA drug label records by SPL effective date descending ('EFFECTIVE_TIME_DESC') or openFDA default relevance order ('DEFAULT').",
          enum: ['EFFECTIVE_TIME_DESC', 'DEFAULT'],
          default: 'EFFECTIVE_TIME_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional drug keyword or phrase matching openfda.brand_name, openfda.generic_name, openfda.manufacturer_name, and indications_and_usage (e.g., \'ozempic\', \'metformin\', \'Pfizer\') or explicit openFDA Lucene syntax when a field colon is present (e.g., \'openfda.brand_name:"LIPITOR" AND openfda.route:"ORAL"\').',
          default: '',
        },
        boxedWarningOnly: {
          type: 'boolean',
          description:
            'When enabled, filters only FDA drug labels that contain an official Black Box Warning (_exists_:boxed_warning).',
          default: false,
        },
        route: {
          type: 'string',
          description:
            "Optional FDA route of administration filter (e.g., 'ORAL', 'INTRAVENOUS', 'SUBCUTANEOUS', 'TOPICAL'). Leave empty for all routes.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA drug label records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_rates_of_exchange',
    slug: 'treasury-rates-of-exchange',
    title: 'US Treasury Reporting Rates of Exchange (FX) API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract official US Treasury foreign exchange rates across 170+ countries and currencies via the Fiscal Data Reporting Rates of Exchange v1 API. Filter by lookback window, country, or currency with normalized ISO dates, numeric FX rates, and fiscal metadata ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        lookbackDays: {
          type: 'integer',
          description:
            'Number of calendar days prior to today (UTC) to include via record_date:gte filter (1 to 3,650 days).',
          minimum: 1,
          maximum: 3650,
          default: 365,
        },
        country: {
          type: 'string',
          description:
            "Optional case-insensitive country substring filter (e.g., 'Mexico', 'Canada', 'Japan', 'Euro Zone'). Leave empty to include all countries.",
          default: '',
        },
        currency: {
          type: 'string',
          description:
            "Optional case-insensitive currency substring filter (e.g., 'Euro', 'Yen', 'Peso', 'Dollar'). Leave empty to include all currencies.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury FX rate records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'noaa_coops_marine_tides',
    slug: 'noaa-coops-marine-tides',
    title: 'NOAA CO-OPS Marine Tides & Water Levels API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US coastal & Great Lakes tide gauge water levels (MLLW), quality flags, observation timestamps, tidal regimes, and station metadata from the official US NOAA CO-OPS Tides & Currents API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        includeLatestWaterLevel: {
          type: 'boolean',
          description:
            "When enabled, queries the NOAA CO-OPS DataGetter API concurrently for each station's latest metric MLLW water level, standard deviation (sigma), quality flag, and UTC timestamp.",
          default: true,
        },
        state: {
          type: 'string',
          description:
            "Optional 2-letter ASCII US state or territory code (e.g., 'NY', 'FL', 'CA', 'TX', 'HI'). Leave blank for all stations.",
          default: '',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against station name, station ID, or state/region (e.g., 'Honolulu', '8518750', 'Portland', 'Bermuda').",
          default: '',
        },
        greatLakesOnly: {
          type: 'boolean',
          description:
            'When enabled, retains only Great Lakes water-level stations (greatlakes=true). Disable to include all coastal and Great Lakes stations.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NOAA CO-OPS station records to extract and push to the dataset (1 to 300).',
          minimum: 1,
          maximum: 300,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_ncsr_fund_reports',
    slug: 'sec-ncsr-fund-reports',
    title: 'SEC Form N-CSR & N-CSRS Fund Shareholder Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form N-CSR annual and N-CSRS semi-annual mutual fund & ETF shareholder reports with CIK, trust name, ticker, Investment Company Act file number (811-), filing dates, and HTML cover-page summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form N-CSR subset to query: 'ALL_NCSR' (N-CSR, N-CSRS, N-CSR/A, N-CSRS/A), 'ANNUAL_NCSR' (N-CSR & N-CSR/A annual reports), or 'SEMIANNUAL_NCSRS' (N-CSRS & N-CSRS/A semi-annual reports).",
          enum: ['ALL_NCSR', 'ANNUAL_NCSR', 'SEMIANNUAL_NCSRS'],
          default: 'ALL_NCSR',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query (e.g., 'Vanguard', 'Fidelity', 'BlackRock', 'ETF', trust name, or ticker). Leave empty for all recent N-CSR/N-CSRS fund filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form N-CSR/N-CSRS filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams the leading cover HTML of each primary N-CSR/N-CSRS filing from SEC Archives to extract a clean summaryExcerpt (up to 450 characters) without downloading massive multi-megabyte full report bodies.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form N-CSR/N-CSRS fund report records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openlibrary_books_catalog',
    slug: 'openlibrary-books-catalog',
    title: 'Open Library Books Catalog & Metadata API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured book works, authors, edition counts, publication years, languages, ebook availability, fulltext flags, cover images, and Open Library URLs via the official Internet Archive Open Library Search REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        searchQuery: {
          type: 'string',
          description:
            "Book title, author, subject, ISBN, or Open Library search expression (defaults to 'artificial intelligence' when omitted or empty).",
          default: 'artificial intelligence',
        },
        sortBy: {
          type: 'string',
          description:
            "Sort order for Open Library Search results: 'RELEVANCE' (default relevance ranking), 'EDITIONS_DESC' (most cataloged editions first), 'NEWEST' (newest publications first), or 'OLDEST' (oldest publications first).",
          enum: ['RELEVANCE', 'EDITIONS_DESC', 'NEWEST', 'OLDEST'],
          default: 'RELEVANCE',
        },
        language: {
          type: 'string',
          description:
            "Optional ISO-639-2 3-letter language code filter (e.g., 'eng', 'fre', 'ger', 'spa'). Leave empty ('') to return works in any language.",
          default: '',
        },
        minEditions: {
          type: 'integer',
          description:
            'Optional client-side filter to keep only works with at least this many cataloged editions (0 to 100,000; set 0 to include all works).',
          minimum: 0,
          maximum: 100000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Open Library book records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_f1_foreign_ipo',
    slug: 'sec-f1-foreign-ipo',
    title: 'SEC Form F-1 Foreign IPO & F-3 Shelf Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form F-1 & F-1/A foreign private issuer IPO registrations, Form F-3 & F-3/A shelves, and Form F-10 filings with CIK, ticker, SIC, jurisdiction, cover-page offering amounts, ADR/ADS flags, and HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Foreign issuer registration scope: 'F1_IPO_ONLY' (Form F-1 and F-1/A IPO registrations), 'ALL_F1_F3' (F-1, F-1/A, F-3, F-3/A, and F-10), or 'F3_SHELF_ONLY' (F-3 and F-3/A shelf registrations).",
          enum: ['F1_IPO_ONLY', 'ALL_F1_F3', 'F3_SHELF_ONLY'],
          default: 'F1_IPO_ONLY',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query (e.g., 'American Depositary Shares', 'Cayman Islands', 'Biotech', company name, or ticker). Leave empty for all matching foreign filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, downloads each primary filing HTML document from SEC Archives to extract summaryExcerpt (up to 450 chars), detectedOfferingAmountText, and isAdrOffering.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC foreign issuer registration records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_424b5_equity_offerings',
    slug: 'sec-424b5-equity-offerings',
    title: 'SEC 424B5 Equity Offerings & Prospectus Supplements API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 424B5, 424B3, and 424B4 prospectus supplements and equity offerings with CIK, tickers, SIC, offer prices, pre-funded warrant and ATM flags, and cover-page HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC prospectus form subset to query: '424B5_ONLY' (Form 424B5 shelf takedowns & supplements), '424B5_424B3' (Form 424B5 and 424B3 supplements), or '424B4_FINAL_IPO' (Form 424B4 final IPO/offering prospectuses).",
          enum: ['424B5_ONLY', '424B5_424B3', '424B4_FINAL_IPO'],
          default: '424B5_ONLY',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query (e.g., 'pre-funded warrants', 'underwriter', 'Biotech', company name, or ticker). Leave empty for all matching filings.",
          default: '',
        },
        sicCode: {
          type: 'string',
          description:
            "Optional 1-to-4-digit SIC prefix or substring filter on primary sics[0] (e.g., '2834' for Pharmaceutical Preparations, '283' for Drugs/Biotech, or '3674' for Semiconductors). Leave empty for all industries.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC prospectus filing dates.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, downloads each primary prospectus HTML filing from SEC Archives to extract summaryExcerpt (up to 450 chars), mentionsWarrants, mentionsAtm, and detectedOfferPriceText.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC equity offering records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'datacite_research_dois',
    slug: 'datacite-research-dois',
    title: 'DataCite Research DOIs, Citations & Funding API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract research datasets, software, preprints, and publications with creators, funder ROR/Crossref IDs, grant award numbers, and citation, download, and view metrics directly from the official DataCite REST API v2 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        resourceType: {
          type: 'string',
          description:
            "Filter DataCite DOIs by general resource type: 'ALL', 'dataset', 'software', 'preprint', or 'text'.",
          enum: ['ALL', 'dataset', 'software', 'preprint', 'text'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional Lucene or full-text search query across DataCite DOI metadata (e.g., 'climate change', 'LLM benchmark', 'titles.title:CRISPR'). Leave empty to browse all matching DOIs.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Sort order for DataCite API results: 'CREATED_DESC' (newest created), 'UPDATED_DESC' (most recently updated), or 'RELEVANCE' (default search relevance).",
          enum: ['CREATED_DESC', 'UPDATED_DESC', 'RELEVANCE'],
          default: 'CREATED_DESC',
        },
        hasFundersOnly: {
          type: 'boolean',
          description:
            'When enabled, restricts results to DataCite DOIs that include recorded funding references (funders, ROR/funder IDs, or grant award numbers).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DataCite DOI records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'mempool_bitcoin_network',
    slug: 'mempool-bitcoin-network',
    title: 'Mempool.space Bitcoin Lightning, Mining Pools & Blocks API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract connectivity-ranked Bitcoin Lightning Network nodes, mining pool block shares across time windows, and recent Bitcoin blocks with transaction counts and fee metrics via the official Mempool.space public REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        datasetMode: {
          type: 'string',
          description:
            "Mempool.space endpoint mode to extract: 'LIGHTNING_NODES' (top 100 connectivity-ranked Lightning nodes), 'MINING_POOLS' (mining pool block counts & share %), or 'RECENT_BLOCKS' (latest Bitcoin blocks with fees & tx counts).",
          enum: ['LIGHTNING_NODES', 'MINING_POOLS', 'RECENT_BLOCKS'],
          default: 'LIGHTNING_NODES',
        },
        poolWindow: {
          type: 'string',
          description:
            "Aggregation window used when datasetMode is 'MINING_POOLS': '24h', '3d', '1w', '1m', or '3m'.",
          enum: ['24h', '3d', '1w', '1m', '3m'],
          default: '1w',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against entityName, identifier, and countryName (e.g., 'ACINQ', 'United States', 'Foundry', or a block height/hash).",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Mempool.space records to extract and push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_424b2_structured_notes',
    slug: 'sec-424b2-structured-notes',
    title: 'SEC 424B2 Structured Notes & Bank Pricing API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 424B2 structured notes and bank pricing supplements with issuer bank names, multi-ticker underlyings, CUSIP detection, autocallable flags, and HTML cover-page summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) for SEC Form 424B2 structured note filings, mapped to custom startdt/enddt.',
          enum: ['1d', '7d', '30d'],
          default: '7d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Autocallable', 'JPMorgan', 'Goldman', 'NVDA', 'S&P 500'). Leave empty for all 424B2 structured notes.",
          default: '',
        },
        issuerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against issuerBankName (e.g., 'BARCLAYS', 'JPMORGAN', 'MORGAN STANLEY', 'GOLDMAN', 'CITIGROUP', 'UBS'). Leave empty for all issuing banks.",
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 2 MB of each primary 424B2 HTML filing from SEC Archives to extract summaryExcerpt (up to 450 chars), detectedCusip, and mentionsAutocallable.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 424B2 structured note records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'ietf_rfc_standards',
    slug: 'ietf-rfc-standards',
    title: 'IETF RFC Standards & Datatracker API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract published IETF RFC standards with RFC numbers, titles, abstracts, standards levels, streams, page counts, publication dates, and RFC Editor/Datatracker URLs directly from the official IETF Datatracker REST API v1 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized IETF RFC standard records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword, protocol phrase, or RFC number to filter standards (e.g., 'HTTP', 'QUIC', 'TLS 1.3', '9110', or 'RFC 9110'). Leave empty to browse the newest published RFCs.",
          default: '',
        },
        minPages: {
          type: 'integer',
          description:
            'Minimum RFC page count filter (0 to 2,000). Set to 0 to include RFCs of all lengths.',
          minimum: 0,
          maximum: 2000,
          default: 0,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s4_merger_registrations',
    slug: 'sec-s4-merger-registrations',
    title: 'SEC Form S-4 & F-4 M&A Merger Registrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form S-4, S-4/A, F-4, and F-4/A M&A merger, amalgamation, business combination, and exchange offer registration statements with CIKs, tickers, SIC codes, deal summaries, and Archives URLs via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "M&A registration scope: 'ALL_MA' (S-4, S-4/A, F-4, and F-4/A), 'DOMESTIC_S4' (US domestic S-4 and S-4/A), or 'FOREIGN_F4' (foreign private issuer F-4 and F-4/A).",
          enum: ['ALL_MA', 'DOMESTIC_S4', 'FOREIGN_F4'],
          default: 'ALL_MA',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger', 'acquisition', 'stock', 'business combination'). Leave empty to retrieve all matching S-4/F-4 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against joined SEC EFTS display_names and parsed companyName (matches acquirer, target, or listed ticker).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 2 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsMergerOrExchange.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC S-4/F-4 merger registration records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_stablecoins_liquidity',
    slug: 'defillama-stablecoins-liquidity',
    title: 'DefiLlama Stablecoins, Supply & Peg Deviation API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract 470+ global stablecoins from the official DefiLlama Stablecoins API with live prices, peg deviation bps, circulating supply, 7d/30d supply changes, peg mechanisms, and multi-chain counts ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        pegType: {
          type: 'string',
          description:
            "Filter stablecoins by underlying peg asset. Choose 'ALL' for all pegs or 'peggedOTHER' for non-major currency pegs (e.g., RUB, SGD, TRY, BRL, VAR).",
          enum: ['ALL', 'peggedUSD', 'peggedEUR', 'peggedGBP', 'peggedJPY', 'peggedCHF', 'peggedGOLD', 'peggedOTHER'],
          default: 'ALL',
        },
        pegMechanism: {
          type: 'string',
          description: 'Filter stablecoins by collateral and stabilization mechanism.',
          enum: ['ALL', 'fiat-backed', 'crypto-backed', 'algorithmic'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching stablecoin name, symbol, or CoinGecko ID (e.g., 'Tether', 'USDC', 'ethena-usde', 'DAI').",
          default: '',
        },
        minCirculatingSupply: {
          type: 'number',
          description:
            'Minimum circulating supply threshold in native peg units (0 or greater). Set to 0 to include stablecoins of all sizes.',
          minimum: 0,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized stablecoin records sorted by circulatingSupply descending to push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_avg_interest_rates',
    slug: 'treasury-avg-interest-rates',
    title: 'US Treasury Average Interest Rates on Securities API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract monthly average interest rates on US Treasury Marketable (Bills, Notes, Bonds, TIPS, FRNs) and Non-marketable securities with fiscal calendar periods via the official US Treasury Fiscal Data REST API v2 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        securityTypeFilter: {
          type: 'string',
          description:
            "Filter by US Treasury security classification: 'ALL' (Marketable, Non-marketable & Total Interest-bearing Debt), 'Marketable' (Bills, Notes, Bonds, TIPS, FRNs), or 'Non-marketable' (SLGS, Savings, Govt Account Series).",
          enum: ['ALL', 'Marketable', 'Non-marketable'],
          default: 'ALL',
        },
        securityDescFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter on security_desc (e.g., 'Treasury Bills', 'Treasury Notes', 'Inflation-Indexed', 'Floating Rate', 'TIPS'). Leave blank for all securities.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'RATE_DESC' (highest avg_interest_rate_amt first), or 'DATE_ASC' (oldest record_date first).",
          enum: ['DATE_DESC', 'RATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Treasury interest rate records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_10_12b_corporate_spinoffs',
    slug: 'sec-10-12b-corporate-spinoffs',
    title: 'SEC Form 10-12B & 10-12G Corporate Spin-Offs API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 10-12B, 10-12B/A, 10-12G, and 10-12G/A corporate spin-off and Exchange Act Section 12 registration filings with tickers, SIC codes, spin-off keyword flags, and HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 10 registration scope: 'ALL_FORM10' (10-12B, 10-12G & /A amendments), 'SPINOFF_10_12B' (Section 12(b) exchange listings / spin-offs & /A), or 'EXCHANGE_10_12G' (Section 12(g) registrations & /A).",
          enum: ['ALL_FORM10', 'SPINOFF_10_12B', 'EXCHANGE_10_12G'],
          default: 'ALL_FORM10',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'spin-off', 'separation', 'distribution', or company/parent name). Leave empty to retrieve all recent Form 10 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form 10 filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 2 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect spin-off/separation/distribution keywords (mentionsSpinoffOrDistribution).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 10 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_drug_shortages',
    slug: 'openfda-drug-shortages',
    title: 'OpenFDA Drug Shortages & Supply Chain API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US FDA openFDA Drug Shortages supply-chain records with shortage status, package NDCs, generic/brand names, manufacturers, therapeutic categories, dosage forms, and update dates ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        statusFilter: {
          type: 'string',
          description:
            "Filter FDA drug shortages by official shortage status ('ALL', 'Current', 'Discontinued', 'To Be Discontinued', or 'Resolved').",
          enum: ['ALL', 'Current', 'Discontinued', 'To Be Discontinued', 'Resolved'],
          default: 'ALL',
        },
        updateTypeFilter: {
          type: 'string',
          description:
            "Filter FDA drug shortages by update classification ('ALL', 'New', 'Revised', or 'Reinstated').",
          enum: ['ALL', 'New', 'Revised', 'Reinstated'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional keyword or phrase matching generic_name, openfda.brand_name, openfda.generic_name, company_name, openfda.manufacturer_name, package_ndc, and presentation (e.g., 'amphetamine', 'Sanofi', '0406-8891-01') or explicit openFDA Lucene syntax when a field colon is present (e.g., 'company_name:\"SpecGx LLC\"+AND+status:\"Current\"').",
          default: '',
        },
        therapeuticCategory: {
          type: 'string',
          description:
            "Optional therapeutic category substring or Lucene clause (e.g., 'Psychiatry', 'Oncology', 'Endocrinology', 'Endocrinology/Metabolism', 'Anti-Infective'). Leave empty for all categories.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA drug shortage records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'github_security_advisories',
    slug: 'github-security-advisories',
    title: 'GitHub Security Advisories, CVSS & EPSS Intel API',
    category: 'B2B Enrichment & Security',
    pricePerItemUsd: 0.002,
    description:
      'Extract GitHub Global Security Advisories (reviewed, unreviewed, and malware) with GHSA/CVE IDs, CVSS scores & vectors, EPSS exploitation probabilities, CWEs, and affected package ecosystems via the official GitHub REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        advisoryType: {
          type: 'string',
          description:
            "GitHub advisory review status or type to query: 'reviewed' (GitHub-curated advisories), 'unreviewed' (NVD/CVE feed), or 'malware' (malicious packages).",
          enum: ['reviewed', 'unreviewed', 'malware'],
          default: 'reviewed',
        },
        severity: {
          type: 'string',
          description:
            "Filter advisories by severity level. Choose 'ALL' to include critical, high, medium, and low advisories.",
          enum: ['ALL', 'critical', 'high', 'medium', 'low'],
          default: 'ALL',
        },
        ecosystem: {
          type: 'string',
          description:
            "Filter advisories by affected package ecosystem. Choose 'ALL' to include all ecosystems.",
          enum: ['ALL', 'npm', 'pip', 'go', 'maven', 'rubygems', 'nuget', 'rust', 'composer', 'actions'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional client-side keyword filter matching GHSA ID, CVE ID, summary, or affected package names (caps scan at 10 pages for fast execution).',
          default: '',
        },
        minEpssScore: {
          type: 'number',
          description:
            'Optional minimum EPSS exploitation probability score between 0.0 and 1.0 (e.g., 0.1 for >=10% exploitation probability). Set to 0 to include all advisories.',
          minimum: 0,
          maximum: 1,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized GitHub security advisory records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n_px_proxy_votes',
    slug: 'sec-n-px-proxy-votes',
    title: 'SEC Form N-PX Proxy Votes & Fund Voting API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Search and extract live US SEC Form N-PX & N-PX/A mutual fund, ETF, and institutional investment manager proxy voting filings with CIKs, file numbers, filing dates, report types, vote counts, and XML/HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter Form N-PX filings by submission type: 'ALL_NPX' (all N-PX, N-PX/A, and N-PXCR filings), 'INITIAL_N_PX' (exact initial 'N-PX' filings only), or 'AMENDED_N_PX_A' (amended '/A' filings only).",
          enum: ['ALL_NPX', 'INITIAL_N_PX', 'AMENDED_N_PX_A'],
          default: 'ALL_NPX',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text query (e.g., 'BlackRock', 'Vanguard', 'say-on-pay', 'Apple'). Leave empty for all matching Form N-PX filings.",
          default: '',
        },
        managerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against EFTS display_names and normalized managerName (e.g., 'Vanguard', 'BlackRock', 'Fidelity').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt/enddt parameters.',
          enum: ['30d', '90d', '1y'],
          default: '1y',
        },
        includeDocumentSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 2 MB of the primary XML or HTML filing from SEC Archives to extract reportType, confidential omission metadata, sampled <proxyTable>/<proxyVotingRecord> row count, and a clean summaryExcerpt (up to 450 characters).',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form N-PX proxy vote filing records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_cosmetic_events',
    slug: 'openfda-cosmetic-events',
    title: 'OpenFDA Cosmetic Adverse Events & MoCRA Reports API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query official US FDA openFDA Cosmetic Adverse Events REST API (MoCRA & CFSAN) reports with clinical outcomes, suspect/concomitant product roles, MedDRA reactions, patient demographics, and received date ranges ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        outcomeFilter: {
          type: 'string',
          description:
            'Filter cosmetic adverse event reports by clinical outcome (outcomes:"<val>"), or choose \'ALL\' to include all reported outcomes.',
          enum: [
            'ALL',
            'Death',
            'Hospitalization',
            'Life Threatening',
            'Other Serious or Important Medical Event',
            'Disability',
            'Visited a Health Care Provider',
            'Visited an ER',
          ],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional cosmetic product, reaction, outcome, or report type keyword/phrase (e.g., 'Shampoo', 'Baby Powder', 'Rash', 'Ovarian Cancer'), or explicit openFDA Lucene syntax when a field colon is present.",
          default: '',
        },
        productRoleFilter: {
          type: 'string',
          description:
            'Filter reports by cosmetic product role (products.role:"<val>"): \'Suspect\', \'Concomitant\', or \'ALL\' for any role.',
          enum: ['ALL', 'Suspect', 'Concomitant'],
          default: 'ALL',
        },
        dateRange: {
          type: 'string',
          description:
            "Filter reports by latest_received_date window ('all', '5y', or '1y' via latest_received_date:[YYYYMMDD TO YYYYMMDD]).",
          enum: ['all', '5y', '1y'],
          default: 'all',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA cosmetic adverse event records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'worldbank_macro_indicators',
    slug: 'worldbank-macro-indicators',
    title: 'World Bank WDI Macro & Economic Indicators API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract structured macroeconomic and sovereign country time-series indicators (GDP, GDP growth, CPI inflation, unemployment, FDI, renewable energy, central government debt, or any custom WDI indicator code) from the official World Bank WDI REST API v2 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        indicatorPreset: {
          type: 'string',
          description:
            "Pre-configured World Bank WDI macroeconomic indicator preset, or choose 'CUSTOM' and provide customIndicatorCode.",
          enum: [
            'GDP_USD',
            'GDP_GROWTH_PCT',
            'CPI_INFLATION_PCT',
            'UNEMPLOYMENT_PCT',
            'FDI_NET_INFLOWS_PCT_GDP',
            'RENEWABLE_ENERGY_PCT',
            'CENTRAL_GOV_DEBT_PCT_GDP',
            'CUSTOM',
          ],
          default: 'GDP_USD',
        },
        customIndicatorCode: {
          type: 'string',
          description:
            "Optional World Bank WDI indicator code (e.g., 'SP.POP.TOTL', 'NY.GDP.PCAP.CD', 'NE.EXP.GNFS.ZS'). When non-empty (or when indicatorPreset is 'CUSTOM'), overrides indicatorPreset.",
          default: '',
        },
        countryCodes: {
          type: 'string',
          description:
            "Semicolon-delimited ISO-2/ISO-3 country or aggregate codes (e.g., 'USA;CHN;DEU;JPN;GBR;IND;FRA;BRA;CAN;AUS') or 'all' for every country and region.",
          default: 'USA;CHN;DEU;JPN;GBR;IND;FRA;BRA;CAN;AUS',
        },
        startYear: {
          type: 'integer',
          description:
            'First calendar year (inclusive) to request from the World Bank WDI API (1960 to 2030).',
          minimum: 1960,
          maximum: 2030,
          default: 2020,
        },
        endYear: {
          type: 'integer',
          description:
            'Last calendar year (inclusive) to request from the World Bank WDI API (1960 to 2030).',
          minimum: 1960,
          maximum: 2030,
          default: 2026,
        },
        dropNullValues: {
          type: 'boolean',
          description:
            'When enabled, skips country-year rows whose reported value is null (such as unpublished latest-year estimates). Disable to keep null rows.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized World Bank macro indicator records to return and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n_mfp_money_market',
    slug: 'sec-n-mfp-money-market',
    title: 'SEC Form N-MFP3 & N-MFP2 Money Market Funds API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Extract live US SEC Form N-MFP3 & N-MFP2 money market fund filings, series names, fund categories, total net assets (USD), WAM/WAL maturity days, daily & weekly liquidity ratios, and portfolio holding counts via official SEC EDGAR EFTS & Archives XML ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form N-MFP scope: 'ALL_NMFP' (N-MFP3, N-MFP2 & /A amendments), 'N_MFP3' (Form N-MFP3 & N-MFP3/A), or 'N_MFP2' (historical Form N-MFP2 & N-MFP2/A).",
          enum: ['ALL_NMFP', 'N_MFP3', 'N_MFP2'],
          default: 'ALL_NMFP',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'Treasury', 'Fidelity', 'BlackRock', 'JPMorgan'). Leave empty to retrieve all recent money market fund filings.",
          default: '',
        },
        seriesFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, EFTS display_names, and XML seriesName.',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EFTS startdt/enddt bounds.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        parseXmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 3 MB of each filing's primary SEC Archives XML to extract seriesName, fundCategory, totalNetAssetsUsd, wamDays, walDays, dailyLiquidAssetsPct, weeklyLiquidAssetsPct, and portfolioHoldingsCount.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form N-MFP records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_protocol_incidents',
    slug: 'defillama-protocol-incidents',
    title: 'DefiLlama DeFi Protocol Incidents & Hacks Risk API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract historical DeFi protocol security incidents, bridge exploits, rugpulls, gross/net USD loss & returned funds, smart contract languages, affected chains, and post-mortem summaries from the official DefiLlama Hacks Registry API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort incidents descending by incident date (newest first) or gross USD loss (highest first).',
          enum: ['DATE_DESC', 'LOSS_DESC'],
          default: 'DATE_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matching protocol name, classification, technique, or post-mortem description (e.g., 'Euler', 'Flash Loan', 'Poly Network', 'Multisig').",
          default: '',
        },
        classificationFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter on incident classification (e.g., 'Access Control', 'Bridge', 'Oracle', 'Reentrancy', 'Rugpull').",
          default: '',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain name filter matching affected chains (e.g., 'Ethereum', 'BSC', 'Solana', 'Arbitrum').",
          default: '',
        },
        bridgeOnly: {
          type: 'boolean',
          description:
            'When enabled, returns only cross-chain bridge security incidents (bridgeHack == true).',
          default: false,
        },
        minLossUsd: {
          type: 'number',
          description:
            'Minimum gross USD loss threshold (>= 0). Set to 0 to include incidents of all sizes, including unquantified incidents.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DeFi incident records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_tobacco_problems',
    slug: 'openfda-tobacco-problems',
    title: 'OpenFDA Tobacco Product Problems & Reports API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US FDA Center for Tobacco Products (CTP) problem reports, e-cigarette/vaping adverse events, reported health problems, product defects, and non-user exposure flags via the official openFDA Tobacco Problem Reports REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        nonuserAffectedFilter: {
          type: 'string',
          description:
            'Filter tobacco problem reports by whether a non-user / bystander was affected (nonuser_affected:"Yes" or nonuser_affected:"No"), or select \'ALL\' to include all reports.',
          enum: ['ALL', 'Yes', 'No'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional keyword or phrase matched across tobacco_products, reported_health_problems, reported_product_problems, and report_id (e.g., \'burn\', \'vaping\', \'fire\', \'Seizures\'), or explicit openFDA Lucene syntax when a field colon is present (e.g., \'tobacco_products:"Cigarette" AND number_health_problems:[2 TO *]\').',
          default: '',
        },
        productKeyword: {
          type: 'string',
          description:
            "Optional tobacco product keyword or phrase filter applied to tobacco_products (e.g., 'Electronic cigarette', 'Cigarette', 'Oral nicotine', 'Cigar'). Leave empty for all tobacco products.",
          default: '',
        },
        minHealthProblems: {
          type: 'integer',
          description:
            'Minimum number of reported health problems per report (number_health_problems:[N TO *], from 0 to 100). Set to 0 to include reports with zero or unreported health problems.',
          minimum: 0,
          maximum: 100,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA tobacco problem records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_daily_yield_curve',
    slug: 'treasury-daily-yield-curve',
    title: 'US Treasury Daily Par Yield Curve & Spreads API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Query official US Department of the Treasury Daily Par Yield Curve rates (1 Mo through 30 Yr) with automatic multi-year walking, date filtering, sorting, and 10Y-2Y / 10Y-3M spread calculation ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        year: {
          type: 'integer',
          description:
            'Target calendar year (1990 to 2030), or 0 to auto-walk backwards from the current UTC year across preceding years until maxRecords or startDate is satisfied.',
          minimum: 0,
          maximum: 2030,
          default: 0,
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum observation date in YYYY-MM-DD format (e.g., '2025-12-15'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum observation date in YYYY-MM-DD format (e.g., '2026-12-16'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Chronological output order: 'DATE_DESC' (newest trading day first) or 'DATE_ASC' (oldest trading day first).",
          enum: ['DATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized daily yield curve records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_dex_volumes',
    slug: 'defillama-dex-volumes',
    title: 'DefiLlama DEX Volumes & Protocol Metrics API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Query and filter the official DefiLlama DEXs Overview REST API across 1,700+ decentralized exchanges, aggregators, and trading venues by search query, blockchain, category, minimum 24h volume, and sort metric ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched DEX protocols descending by 24h volume, 7d volume, 30d volume, or 7d percentage change (nulls placed last).',
          enum: ['VOLUME_24H_DESC', 'VOLUME_7D_DESC', 'VOLUME_30D_DESC', 'CHANGE_7D_DESC'],
          default: 'VOLUME_24H_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matching protocol name, displayName, slug, module, or category (e.g., 'Uniswap', 'Curve', 'Aero', 'Orca').",
          default: '',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Solana', 'Ethereum', 'Base', 'Arbitrum', 'BSC').",
          default: '',
        },
        categoryFilter: {
          type: 'string',
          description:
            "Optional case-insensitive protocol category filter (e.g., 'Dexs', 'DEX Aggregator', 'Derivatives', 'Prediction Market').",
          default: '',
        },
        minVolume24h: {
          type: 'number',
          description:
            'Minimum 24-hour trading volume in USD (0 or greater). Set to 0 to include protocols of all volume sizes.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DefiLlama DEX volume records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_abs_ee_securitizations',
    slug: 'sec-abs-ee-securitizations',
    title: 'SEC Form ABS-EE Asset-Backed Securitizations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Search and extract live US SEC Form ABS-EE and ABS-EE/A asset-backed securitization filings with trust filtering, co-filing entity extraction, reporting periods, asset-class inference, and bounded cover-page summaries via SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            'SEC Form ABS-EE submission filter: all ABS-EE filings (initial and /A amendments), initial ABS-EE filings only, or amended ABS-EE/A filings only.',
          enum: ['ALL_ABSEE', 'INITIAL_ABS_EE', 'AMENDED_ABS_EE_A'],
          default: 'ALL_ABSEE',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Auto', 'Mortgage', 'Ford', 'Santander', 'Ally'). Leave empty for all ABS-EE securitization filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against entityName, coFilingEntities, and EFTS display_names (e.g., 'Ford', 'CarMax', 'Santander', 'GM Financial', 'Ally', 'BMO').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) for SEC Form ABS-EE filings, mapped to custom startdt/enddt.',
          enum: ['7d', '30d', '90d'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 500 KB of only the primary cover .htm/.xml filing document (never downloading 50MB+ EX-102 loan tapes) to extract summaryExcerpt (up to 450 chars) and detectedAssetClass.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form ABS-EE securitization records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n_2_closed_end_funds',
    slug: 'sec-n-2-closed-end-funds',
    title: 'SEC Form N-2 Closed-End Funds & BDC Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Search and extract live SEC Form N-2, N-2/A, N-2ASR, and N-2 POSASR closed-end fund, interval fund, and BDC registration filings directly from the official US SEC EDGAR EFTS and Archives APIs ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form N-2 registration scope: 'ALL_N2' (N-2, N-2/A, N-2ASR, and N-2 POSASR), 'INITIAL_N2' (initial Form N-2 filings only), or 'AUTOMATIC_SHELF_N2ASR' (WKSI automatic shelf N-2ASR and N-2 POSASR filings).",
          enum: ['ALL_N2', 'INITIAL_N2', 'AUTOMATIC_SHELF_N2ASR'],
          default: 'ALL_N2',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'private credit', 'interval', 'AI', 'CLO', or advisor name). Leave empty to retrieve all recent Form N-2 filings.",
          default: '',
        },
        fundFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against fundName and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form N-2 filing dates.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 2 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect interval fund / closed-end / BDC / tender offer structure keywords (mentionsIntervalOrBdc).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form N-2 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'noaa_space_weather_alerts',
    slug: 'noaa-space-weather-alerts',
    title: 'NOAA Space Weather Alerts, Solar Storms & G/S/R Scales',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Query live official NOAA Space Weather Prediction Center (SWPC) alerts, warnings, watches, and summaries with alert kind, G/S/R severity scale category, keyword search, and record limit filters ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        alertKindFilter: {
          type: 'string',
          description:
            "Filter SWPC bulletins by message type: 'ALL', 'ALERT' (threshold reached), 'WARNING' (imminent event), 'WATCH' (predicted storm), or 'SUMMARY'.",
          enum: ['ALL', 'ALERT', 'WARNING', 'WATCH', 'SUMMARY'],
          default: 'ALL',
        },
        scaleCategory: {
          type: 'string',
          description:
            "Optional NOAA Space Weather Scale category filter: 'ALL', 'GEOMAGNETIC_G' (G1-G5), 'SOLAR_RADIATION_S' (S1-S5), or 'RADIO_BLACKOUT_R' (R1-R5).",
          enum: ['ALL', 'GEOMAGNETIC_G', 'SOLAR_RADIATION_S', 'RADIO_BLACKOUT_R'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching headline, messageCode, productId, or messageExcerpt (e.g., 'Geomagnetic', 'WATA20', 'Electron', 'GOES').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NOAA space weather alert records to extract and push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'cran_r_packages_analytics',
    slug: 'cran-r-packages-analytics',
    title: 'CRAN R Packages & Maintainers Analytics API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Query official R-Hub cranlogs and crandb REST APIs for CRAN R package download rankings, maintainer emails, Author ORCID IDs, licenses, and publication dates ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        period: {
          type: 'string',
          description:
            "Download aggregation window for cranlogs metrics ('last-day', 'last-week', or 'last-month').",
          enum: ['last-day', 'last-week', 'last-month'],
          default: 'last-week',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional exact CRAN package slug (e.g., 'ggplot2'), comma-separated exact package names (e.g., 'ggplot2, dplyr, data.table'), or keyword substring matched against top 100 CRAN packages. Leave empty for top downloaded CRAN packages.",
          default: '',
        },
        minDownloads: {
          type: 'integer',
          description:
            'Minimum download count required for the selected period (0 to 100,000,000). Set to 0 to include all matching packages.',
          minimum: 0,
          maximum: 100000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized CRAN R package records to extract and push to the dataset (1 to 100).',
          minimum: 1,
          maximum: 100,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'fed_h15_interest_rates',
    slug: 'fed-h15-interest-rates',
    title: 'Federal Reserve H.15 Treasury Yield Curve & Rates API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract daily US Treasury Constant Maturity yield curve rates (1Mo to 30Yr) and 10Y-2Y curve spread in bps directly from the official Federal Reserve Board H.15 Data Download Program (DDP) CSV endpoint with holiday filtering and ISO date normalization ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            "Sort extracted H.15 yield curve observations by recordDate descending ('DATE_DESC', newest first) or ascending ('DATE_ASC', oldest first).",
          enum: ['DATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        skipHolidayRows: {
          type: 'boolean',
          description:
            "When enabled (default), omits Federal Reserve bank holiday observations where all 11 maturity columns report 'ND' (no data). Disable to include holiday rows with null yields and isMarketHoliday=true.",
          default: true,
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum observation date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum observation date in YYYY-MM-DD format (e.g., '2026-12-15'). Leave blank for no upper date bound.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Federal Reserve H.15 yield curve records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_f6_adr_depositary_receipts',
    slug: 'sec-f6-adr-depositary-receipts',
    title: 'SEC Form F-6 ADR Depositary Receipts Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form F-6, F-6/A, F-6EF, and F-6 POS American Depositary Receipt (ADR) filings with issuer CIK, depositary bank (BNY, Citibank, JPMorgan, Deutsche Bank), co-filing entities, SIC, locations, and cover-page HTML summaries via SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form F-6 registration scope: 'ALL_F6' (F-6, F-6/A, F-6EF, and F-6 POS), 'F6_STANDARD' (standard F-6 and F-6/A amendments), or 'F6EF_IMMEDIATE' (immediate-effective F-6EF filings).",
          enum: ['ALL_F6', 'F6_STANDARD', 'F6EF_IMMEDIATE'],
          default: 'ALL_F6',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query (e.g., 'ADR', 'Japan', 'Brazil', 'Citibank', or company name). Leave empty for all matching Form F-6 ADR filings.",
          default: '',
        },
        bankOrIssuerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against EFTS display_names, issuerName, and depositaryBank (e.g., 'Citibank', 'BANK OF NEW YORK', 'JPMorgan', 'Deutsche Bank', or 'Nissan').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped cleanly to custom startdt and enddt bounds.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (via candidate CIK fallback across all co-filing CIKs) to extract a clean cover-page summaryExcerpt (up to 450 chars).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form F-6 ADR records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'reactome_biotech_diseases',
    slug: 'reactome-biotech-diseases',
    title: 'Reactome Biotech Diseases & Human Pathways API',
    category: 'Developer & Research',
    pricePerItemUsd: 0.002,
    description:
      'Extract curated DOID/SYMP disease ontology definitions, synonyms, and top-level human/species signaling pathways from the official EMBL-EBI / OICR Reactome ContentService REST API with PathwayBrowser links ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        datasetMode: {
          type: 'string',
          description:
            "Reactome ContentService endpoint to query: 'DISEASES' (curated DOID/SYMP disease ontology definitions) or 'HUMAN_TOP_PATHWAYS' (top-level signaling and metabolic pathways for the target species).",
          enum: ['DISEASES', 'HUMAN_TOP_PATHWAYS'],
          default: 'DISEASES',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter applied across displayName, definition, identifier, and stableId (e.g., 'carcinoma', 'DOID', 'Autophagy', 'R-HSA-9612973').",
          default: '',
        },
        requireDefinition: {
          type: 'boolean',
          description:
            'When enabled, excludes Reactome entries whose normalized definition text is missing or empty.',
          default: false,
        },
        speciesId: {
          type: 'string',
          description:
            "Optional NCBI taxonomy ID or species name used when datasetMode is 'HUMAN_TOP_PATHWAYS' (e.g., '9606' for Homo sapiens, '10090' for Mus musculus).",
          default: '9606',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Reactome records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_fees_revenue',
    slug: 'defillama-fees-revenue',
    title: 'DefiLlama Protocol Fees & Revenue API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live 24h, 7d, 30d, and all-time protocol fees, protocol revenue, 1d/7d percentage changes, categories, and multi-chain coverage across 3,400+ DeFi protocols and blockchains from the official DefiLlama Fees & Revenue API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched protocols descending by 24h fees, 24h revenue, 30d fees, or 30d revenue (nulls placed last).',
          enum: ['FEES_24H_DESC', 'REVENUE_24H_DESC', 'FEES_30D_DESC', 'REVENUE_30D_DESC'],
          default: 'FEES_24H_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matching protocol name, displayName, slug, or category (e.g., 'Uniswap', 'Aave', 'Tether', 'Hyperliquid').",
          default: '',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base').",
          default: '',
        },
        categoryFilter: {
          type: 'string',
          description:
            "Optional case-insensitive protocol category filter (e.g., 'Dexs', 'Chain', 'Lending', 'Derivatives', 'Liquid Staking').",
          default: '',
        },
        minFees24h: {
          type: 'number',
          description:
            'Minimum 24-hour protocol fees in USD (0 or greater). Set to 0 to include protocols of all fee sizes.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DefiLlama fees & revenue records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_497k_fund_prospectuses',
    slug: 'sec-497k-fund-prospectuses',
    title: 'SEC Form 497K Mutual Fund & ETF Summary Prospectuses API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 497K mutual fund and ETF summary prospectuses with CIK, fund trust names, tickers, file numbers, location codes, cover-page summaries, and conservative expense ratio detection via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', or '30d').",
          enum: ['1d', '7d', '30d'],
          default: '7d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Vanguard', 'BlackRock', 'Artificial Intelligence'). Leave empty to retrieve all recent Form 497K filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against EFTS display_names and parsed fundTrustName (e.g., 'WisdomTree', 'BlackRock', 'T. Rowe Price').",
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497K HTML document to extract summaryExcerpt (up to 450 chars) and conservative detectedExpenseHint (Total Annual Fund Operating Expenses %).',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 497K fund prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'noaa_ndbc_marine_buoys',
    slug: 'noaa-ndbc-marine-buoys',
    title: 'NOAA NDBC Marine Buoys, Wave Heights & Ocean Observations',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live global marine buoy observations from NOAA National Data Buoy Center (NDBC), including wave height, dominant wave period, wind speed/gusts, barometric pressure, air/water temperature, visibility, and coordinates ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched marine buoy observations by significant wave height descending, wind speed descending, or station ID ascending (null values always placed last).',
          enum: ['WAVE_HEIGHT_DESC', 'WIND_SPEED_DESC', 'STATION_ASC'],
          default: 'WAVE_HEIGHT_DESC',
        },
        stationFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring or exact station ID filter (e.g., '410' for US East Coast buoys, '460' for Pacific buoys, or '44137' for a single buoy).",
          default: '',
        },
        minWaveHeightMeters: {
          type: 'number',
          description:
            'Minimum significant wave height in meters (0 to 50). Set to 0 to include all stations regardless of wave height availability.',
          minimum: 0,
          maximum: 50,
          default: 0,
        },
        minWindSpeedMps: {
          type: 'number',
          description:
            'Minimum sustained wind speed in meters per second (0 to 150). Set to 0 to include all stations regardless of wind speed availability.',
          minimum: 0,
          maximum: 150,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized marine buoy observation records to extract and push to the dataset (1 to 800).',
          minimum: 1,
          maximum: 800,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'usgs_water_streamflow',
    slug: 'usgs-water-streamflow',
    title: 'USGS Water Streamflow & River Gauge API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US river streamflow (discharge ft3/s) and gage height (ft) telemetry, coordinates, observation timestamps, and quality flags from the official US Geological Survey (USGS) Water Services Instantaneous Values API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        stateCode: {
          type: 'string',
          description: "2-letter ASCII US state code (e.g., 'CA', 'TX', 'WA', 'NY', 'FL'). Defaults to 'CA'.",
          default: 'CA',
        },
        parameterType: {
          type: 'string',
          description:
            "USGS instantaneous parameter to retrieve: 'DISCHARGE_CFS' (parameterCd 00060, streamflow in ft3/s) or 'GAGE_HEIGHT_FT' (parameterCd 00065, water stage in ft).",
          enum: ['DISCHARGE_CFS', 'GAGE_HEIGHT_FT'],
          default: 'DISCHARGE_CFS',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against station name (siteName) or 8-digit+ USGS station identifier (siteCode), e.g., 'SACRAMENTO' or '11447650'.",
          default: '',
        },
        minValue: {
          type: 'number',
          description:
            'Optional minimum threshold for latestValue (in ft3/s for discharge or ft for gage height). Values > 0 filter to stations with a finite reading >= minValue; set to 0 to include all stations.',
          minimum: 0,
          default: 0,
        },
        sortBy: {
          type: 'string',
          description:
            "Order returned gauge records by highest reading first ('VALUE_DESC', with null readings placed last) or ascending USGS site code ('SITE_ASC').",
          enum: ['VALUE_DESC', 'SITE_ASC'],
          default: 'VALUE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized USGS water gauge records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_mts_outlays',
    slug: 'treasury-mts-outlays',
    title: 'US Treasury MTS Table 5 Federal Outlays API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract monthly US federal government outlays, applicable receipts, and net outlays by agency and budget classification from the official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 5) REST API v1 with date, data type, and classification filtering ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dataTypeFilter: {
          type: 'string',
          description:
            "Filter MTS Table 5 rows by Fiscal Data data_type_cd: 'ALL' (Details, Totals & Section Headers), 'DETAIL_D' (Detail line items only, data_type_cd=D), or 'TOTAL_T' (Subtotal and total rows only, data_type_cd=T).",
          enum: ['ALL', 'DETAIL_D', 'TOTAL_T'],
          default: 'ALL',
        },
        classificationFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Defense', 'Medicare', 'Social Security', 'Interest', 'Energy'). Leave blank for all classifications.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,print_order_nbr) or 'DATE_ASC' (record_date,print_order_nbr).",
          enum: ['DATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized US Treasury MTS Table 5 outlay records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_options_volumes',
    slug: 'defillama-options-volumes',
    title: 'DefiLlama On-Chain Options Volumes & Protocol Metrics API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live 24h, 7d, 30d, and all-time on-chain options trading volumes, 1d/7d/30d percentage changes, and multi-chain coverage across decentralized options protocols from the official DefiLlama Options Overview API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched on-chain options protocols descending by 30d volume, 24h volume, 7d volume, or all-time volume (nulls placed last).',
          enum: ['VOLUME_30D_DESC', 'VOLUME_24H_DESC', 'VOLUME_7D_DESC', 'VOLUME_ALL_TIME_DESC'],
          default: 'VOLUME_30D_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive keyword filter matching protocol name, displayName, slug, module, or category (e.g., 'Derive', 'Paradex', 'Aevo', 'Hegic').",
          default: '',
        },
        chainFilter: {
          type: 'string',
          description:
            "Optional case-insensitive blockchain filter matching the protocol's chains list (e.g., 'Ethereum', 'Arbitrum', 'Base', 'Hyperliquid L1').",
          default: '',
        },
        minVolume30d: {
          type: 'number',
          description:
            'Minimum trailing 30-day trading volume in USD (0 or greater). Set to 0 to include protocols of all volume tiers.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized DefiLlama options volume records to push to the dataset (1 to 200).',
          minimum: 1,
          maximum: 200,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_buybacks_operations',
    slug: 'treasury-buybacks-operations',
    title: 'US Treasury Buybacks Operations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Treasury buyback operations across Liquidity Support and Cash Management programs (Nominal Coupons & TIPS) from the official US Treasury Fiscal Data API v1 with date filtering, maturity bucket matching, and bid-to-accept ratios ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        operationTypeFilter: {
          type: 'string',
          description: "Filter buyback operations by program type: 'ALL', 'Liquidity Support', or 'Cash Management'.",
          enum: ['ALL', 'Liquidity Support', 'Cash Management'],
          default: 'ALL',
        },
        securityTypeFilter: {
          type: 'string',
          description: "Filter buyback operations by eligible US Treasury security class: 'ALL', 'Nominal Coupons', or 'TIPS'.",
          enum: ['ALL', 'Nominal Coupons', 'TIPS'],
          default: 'ALL',
        },
        maturityFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring match against maturity_bucket (e.g., '5Y to 7Y', '10Y to 20Y', '20Y to 30Y', '1Mo to 2Y'). Leave blank for all maturity buckets.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum operation_date in YYYY-MM-DD format (e.g., '2024-05-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum operation_date in YYYY-MM-DD format (e.g., '2026-12-31'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (newest operation_date first) or 'DATE_ASC' (oldest operation_date first).",
          enum: ['DATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized US Treasury buyback operation records to extract and push to the dataset (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n8f_fund_liquidations',
    slug: 'sec-n8f-fund-liquidations',
    title: 'SEC Form N-8F Fund Liquidations & Deregistrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form N-8F, N-8F/A, N-8F NTC, and N-8F ORDR fund liquidation, merger, and deregistration filings with CIK, file number, location, filing URL, closure reason detection, and HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form N-8F scope: 'ALL_N8F' (N-8F, N-8F/A, N-8F NTC, and N-8F ORDR), 'INITIAL_N_8F' (initial Form N-8F applications only), 'AMENDED_N_8F_A' (Form N-8F/A amendments only), or 'NOTICE_N_8F_NTC' (SEC staff N-8F NTC notices only).",
          enum: ['ALL_N8F', 'INITIAL_N_8F', 'AMENDED_N_8F_A', 'NOTICE_N_8F_NTC'],
          default: 'ALL_N8F',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'ETF', 'liquidation', 'merger', 'Trust', or advisor name). Leave empty to retrieve all recent Form N-8F filings.",
          default: '',
        },
        fundFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against fundName and EFTS display_names (e.g., 'BlackRock', 'Lord Abbett', 'Trust').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form N-8F filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/XML document to extract a clean summaryExcerpt (up to 450 chars) and detect closure reason hint (Liquidation, Merger / Reorganization, or Fewer than 100 Shareholders).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form N-8F records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_40f_canadian_filings',
    slug: 'sec-40f-canadian-filings',
    title: 'SEC Form 40-F Canadian Filings & MJDS API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live SEC Form 40-F and 40-F/A Canadian MJDS annual reports and registrations via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, SIC, locations, period of report, file numbers, exchange hints, and cover-page excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form 40-F scope to extract: 'ALL_40F' (40-F & 40-F/A), 'INITIAL_40F' (initial 40-F annual reports & registrations only), or 'AMENDED_40F_A' (40-F/A amendments only).",
          enum: ['ALL_40F', 'INITIAL_40F', 'AMENDED_40F_A'],
          default: 'ALL_40F',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'mining', 'Royal Bank', 'oil', 'Shopify', or a ticker symbol. Leave empty to retrieve all recent Form 40-F filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers and co-registrant names).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to custom startdt/enddt parameters on SEC EDGAR EFTS.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, fetches each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3)) to extract cover-page summaryExcerpt (up to 450 chars) and detectedExchangeHint (New York Stock Exchange, Nasdaq, NYSE American, or Toronto Stock Exchange).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 40-F records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_8a12b_exchange_listings',
    slug: 'sec-8a12b-exchange-listings',
    title: 'SEC Form 8-A12B Exchange Listings & ETF Registrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 8-A12B and 8-A12B/A national securities exchange listing registrations for IPOs, ETFs, debt, and dual-listings with CIK, tickers, SIC, target exchange detection, and clean HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 8-A Section 12(b) filing scope: 'ALL_8A12B' (8-A12B & 8-A12B/A amendments), 'INITIAL_8A12B' (initial 8-A12B registrations only), or 'AMENDED_8A12B_A' (8-A12B/A amendments only).",
          enum: ['ALL_8A12B', 'INITIAL_8A12B', 'AMENDED_8A12B_A'],
          default: 'ALL_8A12B',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'Nasdaq', 'New York Stock Exchange', 'Cboe', 'NYSE Arca', 'ETF', or issuer name). Leave empty to retrieve all recent Form 8-A12B listings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form 8-A12B filing dates.',
          enum: ['7d', '30d', '90d'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect the target listing exchange (detectedExchange).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 8-A12B records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_n14_fund_mergers',
    slug: 'sec-n14-fund-mergers',
    title: 'SEC Form N-14 Fund Mergers & Reorganizations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form N-14 and N-14/A mutual fund & ETF merger, reorganization, and conversion filings with CIK, fund trust names, ticker symbols, location metadata, cover-page summaries, and keyword detection via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form N-14 filing scope: 'ALL_N14' (both initial N-14 and amended N-14/A filings), 'INITIAL_N14' (initial N-14 registrations only), or 'AMENDED_N14_A' (amended N-14/A filings only).",
          enum: ['ALL_N14', 'INITIAL_N14', 'AMENDED_N14_A'],
          default: 'ALL_N14',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'reorganization', 'ETF', 'acquiring', 'merger', 'conversion'). Leave empty to retrieve all matching Form N-14 filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against EFTS display_names and parsed fundTrustName (matches fund trust name, series registrant, or listed ticker).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsReorgOrConversion.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form N-14 fund merger registration records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_historical_debt',
    slug: 'treasury-historical-debt',
    title: 'US Treasury Historical Debt Outstanding API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract 238+ years of official US national debt (1790-present) from the US Treasury Fiscal Data REST API v2 (debt_outstanding) with USD and trillions scaling, chronological YoY dollar change and growth percentage, fiscal year filtering, and sorting ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        startYear: {
          type: 'integer',
          description:
            'Inclusive minimum fiscal year to return (1789 to 2030). Chronological YoY deltas are still computed against prior fiscal years before filtering.',
          minimum: 1789,
          maximum: 2030,
          default: 1789,
        },
        endYear: {
          type: 'integer',
          description: 'Inclusive maximum fiscal year to return (1789 to 2030).',
          minimum: 1789,
          maximum: 2030,
          default: 2030,
        },
        sortBy: {
          type: 'string',
          description:
            "Output chronological sort order: 'DATE_DESC' (most recent fiscal year first) or 'DATE_ASC' (oldest fiscal year first).",
          enum: ['DATE_DESC', 'DATE_ASC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized US Treasury Historical Debt records to push to the dataset (1 to 300).',
          minimum: 1,
          maximum: 300,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s8_employee_equity_plans',
    slug: 'sec-s8-employee-equity-plans',
    title: 'SEC Form S-8 Employee Equity & ESPP Plans API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form S-8 and S-8 POS employee equity incentive, stock option, RSU, and ESPP registration statements with CIK, multi-ticker symbols, SIC, locations, cover-page summaries, and equity plan flags via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form S-8 registration scope: 'ALL_S8' (both initial S-8 and post-effective S-8 POS), 'INITIAL_S8' (initial Form S-8 only), or 'POST_EFF_POS' (post-effective S-8 POS amendments only).",
          enum: ['ALL_S8', 'INITIAL_S8', 'POST_EFF_POS'],
          default: 'ALL_S8',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Omnibus', 'Equity Incentive', 'Employee Stock Purchase', or company/ticker). Leave empty for all matching S-8 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names and parsed companyName (matches registrant name or listed ticker).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.',
          enum: ['7d', '30d', '90d'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing HTML document to extract summaryExcerpt (up to 450 chars) and mentionsIncentiveOrEspp.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form S-8 equity plan registration records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'aviationweather_sigmet_hazards',
    slug: 'aviationweather-sigmet-hazards',
    title: 'Aviation Weather SIGMET & AIRMET Hazards API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live international SIGMETs and US domestic SIGMET/AIRMET aviation weather hazards (volcanic ash, convective thunderstorms, turbulence, icing, mountain wave) with altitudes, polygon centroids, and raw WMO bulletins via the official NOAA Aviation Weather Center API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        feedMode: {
          type: 'string',
          description:
            "Select which NOAA Aviation Weather Center feed(s) to query: 'ALL_HAZARDS' (both international SIGMETs and domestic US SIGMET/AIRMETs), 'INTERNATIONAL_SIGMET' (/api/data/isigmet), or 'DOMESTIC_AIRSIGMET' (/api/data/airsigmet).",
          enum: ['ALL_HAZARDS', 'INTERNATIONAL_SIGMET', 'DOMESTIC_AIRSIGMET'],
          default: 'ALL_HAZARDS',
        },
        hazardFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against hazard code, qualifier, or raw WMO bulletin (e.g., 'VA', 'CONVECTIVE', 'TURB', 'ICE', 'MTW', 'TS', 'FUEGO').",
          default: '',
        },
        icaoFilter: {
          type: 'string',
          description:
            "Optional case-insensitive filter matched against issuing MWO ICAO code, FIR ID, or FIR name (e.g., 'MHTG', 'KKCI', 'EGRR', 'SHANWICK', 'CENTRAL AMERICAN').",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized, deduplicated SIGMET/AIRMET hazard records to push to the dataset, sorted newest receipt time first (1 to 500).',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_11k_benefit_plan_reports',
    slug: 'sec-11k-benefit-plan-reports',
    title: 'SEC Form 11-K Employee Benefit Plans API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 11-K and 11-K/A employee benefit, 401(k), and stock savings plan filings with CIK, tickers, SIC, locations, period of report, filing URLs, plan-type detection flags, and clean HTML summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 11-K filing scope: 'ALL_11K' (11-K & 11-K/A amendments), 'INITIAL_11K' (initial 11-K filings only), or 'AMENDED_11K_A' (11-K/A amendments only).",
          enum: ['ALL_11K', 'INITIAL_11K', 'AMENDED_11K_A'],
          default: 'ALL_11K',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., '401(k)', 'Savings Plan', 'Retirement', 'Fidelity', 'Vanguard'). Leave empty to retrieve all recent Form 11-K filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form 11-K filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and detect 401(k), savings plan, profit sharing, or ESOP keywords (mentions401kOrSavingsPlan).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 11-K records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_device_classification',
    slug: 'openfda-device-classification',
    title: 'OpenFDA Medical Device Classification API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US FDA medical device product codes, classes (I/II/III), implant/life-support flags, GMP exemptions, specialty panels, 21 CFR regulations, definitions, and linked 510(k) numbers via the official openFDA Device Classification API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        deviceClassFilter: {
          type: 'string',
          description:
            "Filter by FDA medical device regulatory class: 'ALL' (all classes), '1' (Class I), '2' (Class II), or '3' (Class III).",
          enum: ['ALL', '1', '2', '3'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional device keyword, product code, or CFR regulation (e.g., 'stent', 'catheter', '870.4290') matching device_name, definition, product_code, and regulation_number, or raw openFDA Lucene syntax when a field colon is present (e.g., 'product_code:\"NAC\" OR review_panel:\"CV\"').",
          default: '',
        },
        implantOnly: {
          type: 'boolean',
          description: 'When enabled, returns only implantable medical devices (implant_flag:"Y").',
          default: false,
        },
        medicalSpecialty: {
          type: 'string',
          description:
            "Optional FDA medical specialty code or description substring (e.g., 'CV', 'Cardiovascular', 'Orthopedic', 'Radiology', 'General Hospital'). Leave empty for all specialties.",
          default: '',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA device classification records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_pre14a_proxy_contests',
    slug: 'sec-pre14a-proxy-contests',
    title: 'SEC Form PRE 14A Preliminary Proxy & Contest Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form PRE 14A, PREC14A, PREN14A, and PREM14A preliminary proxy statements, activist proxy contests, and M&A merger proxies with tickers, co-filing entities, cover-page summaries, and contested/merger detection via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Preliminary proxy scope: 'ALL_PRE14A' (PRE 14A, PREC14A, PREN14A, and PREM14A), 'STANDARD_PRE_14A' (standard PRE 14A), 'CONTESTED_PREC14A' (contested PREC14A and dissident PREN14A), or 'MERGER_PREM14A' (merger proxy PREM14A).",
          enum: ['ALL_PRE14A', 'STANDARD_PRE_14A', 'CONTESTED_PREC14A', 'MERGER_PREM14A'],
          default: 'ALL_PRE14A',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger', 'board', 'activist', 'white proxy card'). Leave empty to retrieve all matching preliminary proxy filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against joined SEC EFTS display_names and parsed companyName (matches issuer, activist/dissident co-filer, or ticker).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and isContestedOrMerger.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form PRE 14A preliminary proxy records to extract and push (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_form3_initial_insiders',
    slug: 'sec-form3-initial-insiders',
    title: 'SEC Form 3 Initial Insider Ownership API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.0035,
    description:
      'Extract live US SEC Form 3 and 3/A initial beneficial ownership filings for new corporate officers, directors, and 10% owners with parsed XML holdings, share counts, and security titles via official SEC EDGAR EFTS & Archives ($3.50 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form 3 filing scope: 'ALL_FORM3' (both 3 & 3/A amendments), 'INITIAL_3' (initial Form 3 filings only), or 'AMENDED_3A' (Form 3/A amendments only).",
          enum: ['ALL_FORM3', 'INITIAL_3', 'AMENDED_3A'],
          default: 'ALL_FORM3',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EFTS full-text search query (e.g., 'Chief Executive Officer', 'Director', 'NVDA', or 'Funds'). Leave empty to retrieve all recent Form 3 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against issuer company name, issuer ticker, and EFTS display_names.',
          default: '',
        },
        roleFilter: {
          type: 'string',
          description:
            "Filter extracted Form 3 records by parsed XML reporting owner relationship: 'ALL', 'OFFICER', 'DIRECTOR', or 'TEN_PERCENT_OWNER'.",
          enum: ['ALL', 'OFFICER', 'DIRECTOR', 'TEN_PERCENT_OWNER'],
          default: 'ALL',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) for SEC Form 3 filing dates.',
          enum: ['1d', '7d', '30d'],
          default: '7d',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 3 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_mspd_debt_summary',
    slug: 'treasury-mspd-debt-summary',
    title: 'US Treasury MSPD Public Debt Summary API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 1) summary records across Marketable and Nonmarketable securities, debt held by the public, intragovernmental holdings, and total debt outstanding via the official Fiscal Data API v1 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        securityTypeFilter: {
          type: 'string',
          description:
            "Filter MSPD Table 1 rows by security type: 'ALL' (all rows), 'MARKETABLE' (Bills, Notes, Bonds, TIPS, FRNs, FFB), 'NONMARKETABLE' (Domestic, SLGS, Savings, Govt Account, Other), or 'TOTAL' (Total Marketable, Total Nonmarketable & Total Public Debt Outstanding).",
          enum: ['ALL', 'MARKETABLE', 'NONMARKETABLE', 'TOTAL'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against securityTypeDesc, securityClassDesc, fiscalPeriod, and recordDate (e.g., 'Bills', 'Notes', 'Inflation-Protected', 'Savings', 'Public Debt', 'FY2027 Q1'). Leave blank for all rows.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest total_mil_amt first).",
          enum: ['DATE_DESC', 'DATE_ASC', 'TOTAL_DESC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Treasury MSPD debt summary records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_sc14d9_takeover_defense',
    slug: 'sec-sc14d9-takeover-defense',
    title: 'SEC Schedule 14D-9 Takeover Defense & M&A API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Schedule 14D-9 and 14D-9/A takeover defense and board recommendation filings from the official SEC EDGAR EFTS API and Archives HTML cover pages, including target tickers, co-filers, and conservative board stance classification ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by Schedule 14D-9 submission type: 'ALL_14D9' (both SC 14D9 and SC 14D9/A), 'INITIAL_14D9' (initial SC 14D9 statements only), or 'AMENDED_14D9A' (amended SC 14D9/A filings only).",
          enum: ['ALL_14D9', 'INITIAL_14D9', 'AMENDED_14D9A'],
          default: 'ALL_14D9',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'tender offer', 'fairness opinion', 'recommend', or 'reject'). Leave empty to retrieve all matching Schedule 14D-9 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches target company name, co-filing entity, or ticker symbol).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML/XML document (with multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and classify boardRecommendation.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of unique accession Schedule 14D-9 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_debt_to_penny',
    slug: 'treasury-debt-to-penny',
    title: 'US Treasury Debt to the Penny Daily National Debt API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract daily US national debt outstanding to the penny from the official US Treasury Fiscal Data REST API v2, including debt held by the public, intragovernmental holdings, trillions normalization, public share percentage, and fiscal period tags ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            "Sort order for returned records: 'DATE_DESC' (most recent date first), 'DATE_ASC' (oldest date first), or 'TOTAL_DESC' (highest total public debt first).",
          enum: ['DATE_DESC', 'DATE_ASC', 'TOTAL_DESC'],
          default: 'DATE_DESC',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave empty for no lower bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-12-31'). Leave empty for no upper bound.",
          default: '',
        },
        minTotalTrillions: {
          type: 'number',
          description:
            'Optional minimum total public debt outstanding in trillions of USD (e.g., 35 or 40.5). Set to 0 to include all historical amounts.',
          minimum: 0,
          maximum: 1000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury Debt to the Penny records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_chains_tvl',
    slug: 'defillama-chains-tvl',
    title: 'DefiLlama Blockchain TVL & Chain Rankings API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live Total Value Locked (TVL), global TVL rankings, EVM chain IDs, native gas tokens, CoinGecko/CoinMarketCap IDs, and DefiLlama chain dashboard URLs across 400+ L1 and L2 blockchains from the official DefiLlama Chains v2 REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched blockchains descending by TVL (TVL_DESC), ascending by TVL (TVL_ASC), or alphabetically by chain name (NAME_ASC).',
          enum: ['TVL_DESC', 'TVL_ASC', 'NAME_ASC'],
          default: 'TVL_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching chain name, tokenSymbol, or geckoId (e.g., 'Ethereum', 'Solana', 'ARB', 'Base').",
          default: '',
        },
        minTvlUsd: {
          type: 'number',
          description:
            'Minimum Total Value Locked in USD (0 or greater). Set to 0 to include all chains including zero-TVL networks.',
          minimum: 0,
          maximum: 10000000000000,
          default: 0,
        },
        evmOnly: {
          type: 'boolean',
          description: 'When enabled, returns only EVM-compatible chains that have a numeric EVM chainId.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized DefiLlama chain TVL records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_device_pma',
    slug: 'openfda-device-pma',
    title: 'OpenFDA Medical Device PMA Approvals API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA Class III Premarket Approval (PMA) medical device decisions and supplements via the official openFDA Device PMA REST API. Filter by keyword, Lucene query, decision code, expedited review flag, or date range ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        decisionCodeFilter: {
          type: 'string',
          description:
            "Filter PMA approvals and supplements by FDA decision code ('ALL', 'APPR' for Approved, 'DENY' for Denied, or 'WDRN' for Withdrawn).",
          enum: ['ALL', 'APPR', 'DENY', 'WDRN'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional keyword or phrase matched across trade_name, generic_name, applicant, pma_number, product_code, docket_number, and ao_statement (e.g., \'paclitaxel\', \'Medtronic\', \'P180040\'), or explicit openFDA Lucene syntax when a field colon is present (e.g., \'advisory_committee:"CV" AND decision_code:"APPR"\').',
          default: '',
        },
        expeditedOnly: {
          type: 'boolean',
          description:
            'When enabled, filters only PMA submissions granted FDA expedited review status (expedited_review_flag:"Y"). Note: set dateRange to \'all\' when querying historical expedited approvals prior to the last 3 years.',
          default: false,
        },
        dateRange: {
          type: 'string',
          description:
            "Filter PMA records by decision_date window relative to today ('1y', '3y', '5y', or 'all' for full historical records).",
          enum: ['1y', '3y', '5y', 'all'],
          default: '3y',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized FDA Device PMA records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_sd_conflict_minerals',
    slug: 'sec-sd-conflict-minerals',
    title: 'SEC Form SD Conflict Minerals & Specialized Disclosures API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form SD & SD/A conflict minerals (Rule 13p-1) and specialized disclosure filings with CIK, tickers, co-filing entities, SIC, locations, filing URLs, conflict minerals flags, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form SD filing scope: 'ALL_SD' (initial Form SD and Form SD/A amendments), 'INITIAL_SD' (initial Form SD filings only), or 'AMENDED_SDA' (Form SD/A amended filings only).",
          enum: ['ALL_SD', 'INITIAL_SD', 'AMENDED_SDA'],
          default: 'ALL_SD',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text search query passed via EFTS q parameter (e.g., 'conflict minerals', 'tin', 'gold', 'smelters', 'Rule 13p-1'). Leave empty to retrieve all recent Form SD filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, SEC EFTS display_names (including stock tickers), and co-filing entities.',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and mentionsConflictMinerals (Rule 13p-1 / 3TG / tantalum / tungsten / tin / gold cover detection).',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form SD records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_10ka_restatements',
    slug: 'sec-10ka-restatements',
    title: 'SEC Form 10-K/A Restatements & Amendments API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 10-K/A annual report amendments and financial restatements via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, period of report, explanatory note excerpts, and restatement/material weakness flags ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'restatement', 'material weakness', 'explanatory note', 'executive compensation', or a company/ticker name. Leave empty for all recent Form 10-K/A filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsRestatementOrWeakness.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 10-K/A records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_device_udi',
    slug: 'openfda-device-udi',
    title: 'OpenFDA Medical Device UDI & GUDID API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract US FDA medical device UDI records from the official openFDA GUDID REST API across 5M+ devices, including brand, manufacturer, model/catalog numbers, MRI safety, commercial distribution status, Rx/OTC/single-use flags, product codes, and GMDN terms ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        mriSafetyFilter: {
          type: 'string',
          description:
            "Filter medical devices by FDA GUDID MRI safety designation: 'ALL' (all designations), 'MR_SAFE' ('MR Safe'), 'MR_CONDITIONAL' ('MR Conditional'), or 'MR_UNSAFE' ('MR Unsafe').",
          enum: ['ALL', 'MR_SAFE', 'MR_CONDITIONAL', 'MR_UNSAFE'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            'Optional keyword or phrase matched across brand_name, company_name, version_or_model_number, catalog_number, device_description, product_codes.code, and gmdn_terms.name (e.g., \'stent\', \'Medtronic\', \'pacemaker\'), or raw openFDA Lucene syntax when a field colon is present (e.g., \'company_name:"Zimmer" AND product_codes.code:"MBH"\').',
          default: '',
        },
        commercialStatusFilter: {
          type: 'string',
          description:
            "Filter medical devices by GUDID commercial distribution status: 'ALL', 'IN_COMMERCIAL_DISTRIBUTION' ('In Commercial Distribution'), or 'NOT_IN_COMMERCIAL_DISTRIBUTION' ('Not in Commercial Distribution').",
          enum: ['ALL', 'IN_COMMERCIAL_DISTRIBUTION', 'NOT_IN_COMMERCIAL_DISTRIBUTION'],
          default: 'ALL',
        },
        rxOnly: {
          type: 'boolean',
          description: 'When enabled, returns only prescription-only medical devices (is_rx:true).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized FDA device UDI records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_interest_expense',
    slug: 'treasury-interest-expense',
    title: 'US Treasury Interest Expense on Public Debt API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Treasury monthly and fiscal year-to-date (FYTD) interest expense on public debt (Notes, Bonds, Bills, TIPS, FRNs, Savings Bonds, SLGS, and Govt Account Series) from the official Fiscal Data REST API v2 with USD billions normalization and filtering ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        expenseGroupFilter: {
          type: 'string',
          description:
            "Filter US Treasury interest expense rows by debt classification: 'ALL' (all public issues and government account series), 'MARKETABLE' (Treasury Bills, Notes, Bonds, TIPS, FRNs), or 'NONMARKETABLE' (Savings Bonds, SLGS, Domestic/Foreign Series, Govt Account Series).",
          enum: ['ALL', 'MARKETABLE', 'NONMARKETABLE'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against expenseCategoryDesc, expenseGroupDesc, expenseTypeDesc, fiscalPeriod, and recordDate (e.g., 'Treasury Notes', 'TIPS', 'Savings Bonds', 'Govt Account', 'FY2027 Q1'). Leave blank for all rows.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive maximum record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'EXPENSE_DESC' (highest month_expense_amt first).",
          enum: ['DATE_DESC', 'DATE_ASC', 'EXPENSE_DESC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury interest expense records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_424b3_merger_prospectuses',
    slug: 'sec-424b3-merger-prospectuses',
    title: 'SEC 424B3 Merger, Resale & Note Prospectuses API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 424B3 merger proxy prospectuses, selling-stockholder resale registrations, and note pricing supplements with CIK, multi-ticker symbols, co-filing entities, cover summaries, and category classification via SEC EDGAR EFTS ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) for SEC Form 424B3 filing dates, mapped cleanly to SEC EFTS custom startdt and enddt.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'selling stockholders', 'merger', 'resale', 'warrants', 'convertible'). Leave empty to retrieve all Form 424B3 prospectuses.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and classify prospectusCategory from cover wording.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 424B3 prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_6k_foreign_current_reports',
    slug: 'sec-6k-foreign-current-reports',
    title: 'SEC Form 6-K Foreign Issuer Current Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live SEC Form 6-K and 6-K/A foreign private issuer current reports via official SEC EDGAR EFTS and Archives HTML, with CIK, tickers, co-filers, period of report, cover-page excerpts, and financial results flags ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form 6-K scope to extract: 'ALL_6K' (6-K & 6-K/A), 'INITIAL_6K' (initial Form 6-K reports only), or 'AMENDED_6KA' (Form 6-K/A amendments only).",
          enum: ['ALL_6K', 'INITIAL_6K', 'AMENDED_6KA'],
          default: 'ALL_6K',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'earnings', 'dividend', 'guidance', 'acquisition', or a ticker/company name. Leave empty for all recent Form 6-K filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['1d', '7d', '30d', '90d'],
          default: '7d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsFinancialResults.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 6-K records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_20f_foreign_annual_reports',
    slug: 'sec-20f-foreign-annual-reports',
    title: 'SEC Form 20-F Foreign Annual Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 20-F and 20-F/A foreign private issuer annual reports via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, SIC, locations, period of report, file numbers, accounting standard (IFRS / US GAAP), and cover-page excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form 20-F scope to extract: 'ALL_20F' (20-F & 20-F/A), 'INITIAL_20F' (initial Form 20-F filings only), or 'AMENDED_20FA' (amended Form 20-F/A filings only).",
          enum: ['ALL_20F', 'INITIAL_20F', 'AMENDED_20FA'],
          default: 'ALL_20F',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'IFRS', 'semiconductor', 'ADR', 'biotechnology', or a company/ticker name. Leave empty to retrieve all recent Form 20-F filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['30d', '90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and accountingStandard ('IFRS', 'US_GAAP', or null).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 20-F records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_posam_effective_amendments',
    slug: 'sec-posam-effective-amendments',
    title: 'SEC Form POS AM Post-Effective Amendments API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form POS AM post-effective registration amendments via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, file numbers, underlying S-1/S-3/F-1/S-4 form hints, and cover-page summary excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'selling stockholders', 'warrants', 'deregister', 'Form S-1', or a company/ticker name. Leave empty for all recent Form POS AM filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and underlyingFormHint (FORM_S1, FORM_S3, FORM_F1, FORM_S4, or null).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form POS AM records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_424b4_final_prospectuses',
    slug: 'sec-424b4-final-prospectuses',
    title: 'SEC 424B4 Final IPO & Offering Prospectuses API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 424B4 final IPO and priced offering prospectuses with CIK, multi-ticker symbols, co-filing entities, streamed cover-page excerpts, and IPO prospectus classification via official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) for SEC Form 424B4 filing dates, mapped cleanly to SEC EFTS custom startdt and enddt.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'initial public offering', 'underwriters', 'common stock', 'Nasdaq'). Leave empty to retrieve all Form 424B4 prospectuses.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and detect isIpoProspectus from cover wording.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 424B4 prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_fwp_deal_prospectuses',
    slug: 'sec-fwp-deal-prospectuses',
    title: 'SEC Form FWP Deal Prospectuses & Term Sheets API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form FWP free writing prospectuses, bond pricing term sheets, bank structured note marketing filings, and equity deal summaries with CIK, tickers, co-filing entities, dealCategory classification, and cover excerpts via SEC EDGAR EFTS ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) for SEC Form FWP filing dates, mapped cleanly to SEC EFTS custom startdt and enddt ('1d', '7d', '30d', or '90d').",
          enum: ['1d', '7d', '30d', '90d'],
          default: '7d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS 'q' parameter (e.g., 'pricing term sheet', 'senior notes', 'autocallable', 'Goldman'). Leave empty to retrieve all Form FWP filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives Form FWP HTML document to extract summaryExcerpt (up to 450 chars) and classify dealCategory conservatively from cover text.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form FWP deal prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_stablecoin_chains',
    slug: 'defillama-stablecoin-chains',
    title: 'DefiLlama Stablecoin Chains & Dominance API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live circulating stablecoin supply, multi-peg USD totals, global chain dominance percentages, and 1..N rankings across 215+ blockchains directly from the official DefiLlama Stablecoins REST API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched blockchains descending by circulating peggedUSD supply (SUPPLY_DESC), ascending by supply (SUPPLY_ASC), or alphabetically by chain name (NAME_ASC).',
          enum: ['SUPPLY_DESC', 'SUPPLY_ASC', 'NAME_ASC'],
          default: 'SUPPLY_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching chainName (e.g., 'Ethereum', 'Tron', 'Solana', 'Arbitrum').",
          default: '',
        },
        minCirculatingUsd: {
          type: 'number',
          description:
            'Minimum circulating peggedUSD stablecoin supply in USD (0 or greater). Set to 0 to include all chains including zero-supply networks.',
          minimum: 0,
          maximum: 10000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized DefiLlama stablecoin chain records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_defm14a_merger_proxies',
    slug: 'sec-defm14a-merger-proxies',
    title: 'SEC Form DEFM14A M&A Merger Proxy Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form DEFM14A definitive merger & acquisition proxy statements with stock tickers, co-filing entities, streamed cover-page summary excerpts, and merger consideration signals (ALL_CASH, CASH_AND_STOCK, STOCK_FOR_STOCK, MERGER_VOTE) via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'merger agreement', 'special meeting', 'per share', 'fairness opinion'). Leave empty to retrieve all matching Form DEFM14A merger proxies.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and classify considerationSignal ('ALL_CASH', 'CASH_AND_STOCK', 'STOCK_FOR_STOCK', or 'MERGER_VOTE').",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form DEFM14A merger proxy records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_485bpos_etf_prospectuses',
    slug: 'sec-485bpos-etf-prospectuses',
    title: 'SEC Form 485BPOS ETF & Mutual Fund Prospectuses API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 485BPOS post-effective ETF and mutual fund prospectus filings with CIK, fund trust names, tickers, co-filing entities, file numbers, location codes, cover-page summaries, and ETF detection via official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', '30d', or '90d').",
          enum: ['1d', '7d', '30d', '90d'],
          default: '7d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'iShares', 'Vanguard', 'Active ETF', 'expense ratio'). Leave empty to retrieve all recent Form 485BPOS filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed fundTrustName, coFilingEntities, and tickers (e.g., 'Tidal', 'iShares', 'Vanguard', 'Invesco').",
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives Form 485BPOS HTML document to extract summaryExcerpt (up to 450 chars) and isEtfFiling (checking exchange-traded, ETF, NYSE Arca, Nasdaq, and Cboe BZX).',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 485BPOS prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_mts_receipts',
    slug: 'treasury-mts-receipts',
    title: 'US Treasury MTS Table 4 Federal Receipts API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract monthly US federal government gross receipts, refunds, net receipts, and FYTD YoY growth by tax and revenue classification from the official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 4) REST API v1 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        detailOnly: {
          type: 'boolean',
          description:
            'When enabled, returns only granular federal receipt line items (excluding summary total rows and section headers). Disable to include all MTS Table 4 rows (details, subtotals, totals, and section headers).',
          default: true,
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Income Taxes', 'Customs', 'Excise', 'Estate', 'FICA', 'Universal Service'). Leave blank for all receipt classifications.",
          default: '',
        },
        startDate: {
          type: 'string',
          description:
            "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
          default: '',
        },
        endDate: {
          type: 'string',
          description:
            "Optional inclusive upper bound on record_date in YYYY-MM-DD format (e.g., '2026-11-30'). Leave blank for no upper date bound.",
          default: '',
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date), 'DATE_ASC' (record_date), or 'NET_RECEIPT_DESC' (-current_month_net_rcpt_amt).",
          enum: ['DATE_DESC', 'DATE_ASC', 'NET_RECEIPT_DESC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury MTS Table 4 federal receipt records to extract and push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s11_reit_registrations',
    slug: 'sec-s11-reit-registrations',
    title: 'SEC Form S-11 REIT & Real Estate Registrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form S-11 and S-11/A REIT and real estate registration statements with CIK, tickers, co-filing entities, SIC, filing dates, REIT strategy hints, and streamed HTML cover summaries via official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form S-11 registration subset to query: 'ALL_S11' (S-11 and S-11/A), 'INITIAL_S11' (initial S-11 registrations only), or 'AMENDED_S11A' (pre-effective S-11/A amendments only).",
          enum: ['ALL_S11', 'INITIAL_S11', 'AMENDED_S11A'],
          default: 'ALL_S11',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text SEC EDGAR EFTS query ('q' parameter), such as 'REIT', 'mortgage', 'industrial', 'public offering', or a registrant name. Leave empty to retrieve all matching Form S-11 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary Form S-11 HTML document from SEC Archives (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract a clean summaryExcerpt (up to 450 chars) and conservative reitStrategyHint.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form S-11 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_def14c_info_statements',
    slug: 'sec-def14c-info-statements',
    title: 'SEC Form DEF 14C Information Statements API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form DEF 14C definitive information statements (written consent actions, reverse splits, M&A mergers, reorgs, and fund sub-adviser changes) with tickers, co-filers, cover summaries, and action category signals via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'written consent', 'reverse stock split', 'name change', 'merger'). Leave empty to retrieve all matching Form DEF 14C filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against SEC EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives filing document to extract summaryExcerpt (up to 450 chars) and classify actionCategory ('REVERSE_SPLIT_OR_REORG', 'MERGER_OR_SALE', 'FUND_SUBADVISER_OR_GOVERNANCE', or 'CORPORATE_ACTION').",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form DEF 14C information statement records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_f10_canadian_registrations',
    slug: 'sec-f10-canadian-registrations',
    title: 'SEC Form F-10 Canadian MJDS Registrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form F-10 and F-10/A Canadian MJDS cross-border shelf and securities registrations via the official SEC EDGAR EFTS API and Archives HTML cover pages, with tickers, co-filers, shelf flags, and cover excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by Form F-10 submission type: 'ALL_F10' (both initial F-10 and amended F-10/A), 'INITIAL_F10' (initial Form F-10 statements only), or 'AMENDED_F10A' (amended Form F-10/A filings only).",
          enum: ['ALL_F10', 'INITIAL_F10', 'AMENDED_F10A'],
          default: 'ALL_F10',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'base shelf prospectus', 'medium term notes', 'common shares', or 'Toronto'). Leave empty to retrieve all matching Form F-10 filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches primary registrant name, co-filing entity, or stock ticker).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and classify isShelfProspectus.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of unique accession Form F-10 records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_24f2nt_fund_sales',
    slug: 'sec-24f2nt-fund-sales',
    title: 'SEC Form 24F-2NT Mutual Fund & ETF Sales API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form 24F-2NT & 24F-2NT/A mutual fund, ETF, and unit trust annual sales filings via official EFTS search and Archives XML: aggregate sales, redemptions, net sales, SEC registration fees, series counts, share classes, and fiscal year-ends ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 24F-2NT submission filter: 'ALL_24F2NT' (both initial 24F-2NT and amended 24F-2NT/A), 'INITIAL_24F2NT' (initial 24F-2NT filings only), or 'AMENDED_24F2NTA' (amended 24F-2NT/A filings only).",
          enum: ['ALL_24F2NT', 'INITIAL_24F2NT', 'AMENDED_24F2NTA'],
          default: 'ALL_24F2NT',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query (e.g., 'ETF', 'Treasury', 'Index', 'Growth', or fund family name). Leave blank to stream all recent filings.",
          default: '',
        },
        issuerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against the investment company name (companyName / XML <nameOfIssuer>, e.g., 'BlackRock', 'Vanguard', 'Allspring').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form 24F-2NT filing dates.',
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        minNetSalesUsd: {
          type: 'number',
          description:
            'Minimum net sales in USD (<item5>/<netSales>). When greater than 0, filings with null or lower netSalesUsd are excluded.',
          minimum: 0,
          maximum: 1000000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized SEC Form 24F-2NT records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_x17a5_broker_dealers',
    slug: 'sec-x17a5-broker-dealers',
    title: 'SEC Form X-17A-5 Broker-Dealer Financial Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form X-17A-5 & X-17A-5/A broker-dealer annual audit reports via official EFTS search and Archives XML: material weakness flags, CPA firms, reporting periods, contacts, and oath signers ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form X-17A-5 submission filter: 'ALL_X17A5' (both initial X-17A-5 and amended X-17A-5/A), 'INITIAL_X17A5' (initial X-17A-5 filings only), or 'AMENDED_X17A5A' (amended X-17A-5/A filings only).",
          enum: ['ALL_X17A5', 'INITIAL_X17A5', 'AMENDED_X17A5A'],
          default: 'ALL_X17A5',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text SEC EFTS search query (e.g., 'Securities', 'Broker-dealer', 'Capital', 'OTC'). Leave blank to stream all recent filings.",
          default: '',
        },
        brokerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring match against the broker-dealer / registrant legal name (e.g., 'Goldman', 'Morgan', 'Securities').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form X-17A-5 filing dates.',
          enum: ['30d', '90d', '1y'],
          default: '1y',
        },
        onlyMaterialWeakness: {
          type: 'boolean',
          description:
            'When enabled, returns only broker-dealer filings reporting an internal control material weakness (<materialWeakness>Y</materialWeakness>) in the parsed XML.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form X-17A-5 broker-dealer records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_1k_rega_annuals',
    slug: 'sec-1k-rega-annuals',
    title: 'SEC Form 1-K Reg A Annual Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form 1-K & 1-K/A Regulation A annual reports via official EFTS search and Archives XML/HTML: issuer name, CIK, jurisdiction, IRS EIN, fiscal year end, issued securities, city, state, phone, shell flag, and summary excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Regulation A annual report filing filter: 'ALL_1K' (1-K and 1-K/A amendments), 'INITIAL_1K' (initial Form 1-K only), or 'AMENDED_1KA' (amended Form 1-K/A only).",
          enum: ['ALL_1K', 'INITIAL_1K', 'AMENDED_1KA'],
          default: 'ALL_1K',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'Series', 'real estate', 'revenue', or 'shares'. Leave blank to stream all recent Form 1-K filings.",
          default: '',
        },
        issuerFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against companyName / issuerName (e.g., 'Masterworks', 'Legion M', 'Pacaso').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window from today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized SEC Form 1-K records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_10d_abs_distributions',
    slug: 'sec-10d-abs-distributions',
    title: 'SEC Form 10-D ABS Distributions & Pool Performance API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 10-D and 10-D/A asset-backed securities (ABS) distribution reports via SEC EDGAR EFTS and Archives HTML, including trust CIKs, co-filing entities, reporting periods, pool performance flags, and cover-page summaries ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            'SEC Form 10-D submission filter: all 10-D filings (initial and /A amendments), initial 10-D filings only, or amended 10-D/A filings only.',
          enum: ['ALL_10D', 'INITIAL_10D', 'AMENDED_10DA'],
          default: 'ALL_10D',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed to EFTS 'q' (e.g., 'Auto', 'Mortgage', 'Credit Card', 'Delinquency'). Leave empty for all recent Form 10-D filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Ford Credit', 'Ally Auto', 'BMW', 'Toyota', 'BMO').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) for SEC Form 10-D filings, mapped to custom startdt/enddt parameters on SEC EDGAR EFTS.',
          enum: ['7d', '30d', '90d', '1y'],
          default: '30d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and hasPoolPerformanceData.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 10-D distribution records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_tips_cpi',
    slug: 'treasury-tips-cpi',
    title: 'US Treasury TIPS & CPI Data Summary API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract US Treasury Inflation-Protected Securities (TIPS) CUSIPs, real coupon rates, Reference CPI on dated dates, auction/issue/maturity schedules, and active status from the official US Treasury Fiscal Data TIPS CPI Summary REST API v1 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        securityTerm: {
          type: 'string',
          description:
            "Filter US Treasury TIPS by original security term ('ALL', '5-Year', '10-Year', '20-Year', or '30-Year').",
          enum: ['ALL', '5-Year', '10-Year', '20-Year', '30-Year'],
          default: 'ALL',
        },
        cusipFilter: {
          type: 'string',
          description:
            "Optional exact 9-character CUSIP or CUSIP prefix filter (case-insensitive, e.g., '91282CRE3' or '912810'). Leave blank for all CUSIPs.",
          default: '',
        },
        minInterestRatePct: {
          type: 'number',
          description:
            'Minimum real annual coupon interest rate percentage (e.g., 1.25 or 2.0). Set to 0 to include all coupon rates.',
          minimum: 0,
          maximum: 20,
          default: 0,
        },
        includeMatured: {
          type: 'boolean',
          description:
            'When enabled, includes matured TIPS issues alongside active outstanding TIPS. Disable to return only active TIPS with maturityDate >= today UTC.',
          default: true,
        },
        sortBy: {
          type: 'string',
          description:
            "Server-side Fiscal Data sort order: 'AUCTION_DESC' (-original_auction_date), 'MATURITY_DESC' (-maturity_date), 'COUPON_DESC' (-interest_rate), or 'REF_CPI_DESC' (-ref_cpi_on_dated_date).",
          enum: ['AUCTION_DESC', 'MATURITY_DESC', 'COUPON_DESC', 'REF_CPI_DESC'],
          default: 'AUCTION_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury TIPS CPI Summary records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'openfda_substance_unii',
    slug: 'openfda-substance-unii',
    title: 'OpenFDA Substance & GSRS UNII Chemical Registry API',
    category: 'Compliance & GovTech',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US FDA GSRS UNII substance records, preferred names, synonyms, CAS numbers, InChIKeys, molecular formulas, molecular weights, SMILES, and moiety counts via the official openFDA Substance API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        substanceClass: {
          type: 'string',
          description:
            "Filter FDA GSRS substance records by classification ('ALL', 'chemical', 'protein', 'nucleicAcid', 'polymer', 'mixture', or 'structurallyDiverse').",
          enum: ['ALL', 'chemical', 'protein', 'nucleicAcid', 'polymer', 'mixture', 'structurallyDiverse'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional substance name, UNII code, CAS Registry Number, or molecular formula (e.g., 'caffeine', '3G6A5W338E', '58-08-2', 'C8H10N4O2') or explicit openFDA Lucene query when a field colon is present (e.g., 'names.stdName:\"CAFFEINE\" AND substance_class:\"chemical\"').",
          default: '',
        },
        requireFormula: {
          type: 'boolean',
          description:
            'When enabled, filters results to substances that define a non-empty molecular formula (_exists_:structure.formula).',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized FDA UNII substance records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_1u_rega_events',
    slug: 'sec-1u-rega-events',
    title: 'SEC Form 1-U Regulation A Current Events API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 1-U and 1-U/A Regulation A current reports via official SEC EDGAR EFTS and Archives HTML, with CIK, SIC, locations, file numbers, conservative eventTopic classification (fundamental changes, distress/default, officer changes, distributions), and cover-body summaries ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Form 1-U scope to extract: 'ALL_1U' (1-U & 1-U/A), 'INITIAL_1U' (initial Form 1-U reports only), or 'AMENDED_1UA' (amended Form 1-U/A reports only).",
          enum: ['ALL_1U', 'INITIAL_1U', 'AMENDED_1UA'],
          default: 'ALL_1U',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text EFTS search query ('q' parameter), such as 'dividend', 'default', 'distribution', 'resignation', or an issuer name. Leave blank to retrieve all recent Form 1-U filings.",
          default: '',
        },
        issuerFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against registrant companyName, co-filing entities, and EFTS display_names.',
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            'Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.',
          enum: ['30d', '90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and conservative eventTopic.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of deduplicated SEC Form 1-U records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_schedules_fed_debt',
    slug: 'treasury-schedules-fed-debt',
    title: 'US Treasury Schedules of Federal Debt API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract live US Treasury Schedules of Federal Debt accounting records across Debt Held by the Public and Intragovernmental Debt Holdings—including principal, accrued interest payable, and net unamortized balances—via the official Fiscal Data API v1 ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        debtHolderType: {
          type: 'string',
          description:
            "Filter federal debt schedule records by holder category: 'ALL', 'Debt Held by the Public', or 'Intragovernmental Debt Holdings'.",
          enum: ['ALL', 'Debt Held by the Public', 'Intragovernmental Debt Holdings'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching securityClass1Desc, securityClass2Desc, or debtHolderType (e.g., 'Borrowings', 'Accrued Interest', 'Repayments', 'Balance').",
          default: '',
        },
        lookbackMonths: {
          type: 'integer',
          description:
            'Number of calendar months to look back from the current UTC date when filtering recordDate (1 to 240 months).',
          minimum: 1,
          maximum: 240,
          default: 24,
        },
        minPrincipalMil: {
          type: 'number',
          description:
            'Minimum absolute principal amount in millions of USD (abs(principalMilAmt or 0) >= minPrincipalMil). Set to 0 to include all schedule lines, including interest-only or null-principal items.',
          minimum: 0,
          maximum: 100000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized Treasury Schedules of Federal Debt records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_stablecoin_prices',
    slug: 'defillama-stablecoin-prices',
    title: 'DefiLlama Stablecoin Peg Prices & Depeg Risk API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract live and historical USD peg prices, basis-point deviation from $1.00, 7d/30d price ranges, 30d sample volatility %, history length, and depeg flags across 260+ stablecoins from the official DefiLlama Stablecoin Prices API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            'Sort matched stablecoins descending by USD peg deviation in bps (DEVIATION_DESC), 30d volatility % (VOLATILITY_DESC), historical snapshot days (HISTORY_DESC), or alphabetically by stablecoinId (ID_ASC).',
          enum: ['DEVIATION_DESC', 'VOLATILITY_DESC', 'HISTORY_DESC', 'ID_ASC'],
          default: 'DEVIATION_DESC',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matching stablecoinId (e.g., 'tether', 'usd-coin', 'usde', 'dai', 'eur').",
          default: '',
        },
        usdPegRangeOnly: {
          type: 'boolean',
          description:
            'When enabled, returns only stablecoins whose latest price falls within the $0.75-$1.25 USD peg band (excluding non-USD pegs such as EUR, GBP, JPY, CHF, GOLD, and local fiat tokens).',
          default: true,
        },
        minDeviationBps: {
          type: 'number',
          description:
            'Minimum absolute deviation from $1.00 in basis points (0 to 10,000; 100 bps = 1%). Set to 50 to surface stablecoins flagged as depegged (>= $0.005 off peg).',
          minimum: 0,
          maximum: 10000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized stablecoin peg-price records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_ma_municipal_advisors',
    slug: 'sec-ma-municipal-advisors',
    title: 'SEC Form MA Municipal Advisors API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form MA, MA/A, and MA-A municipal advisor registrations via official EFTS search and Archives XML: firm names, CRD numbers, EINs, MA & BD file numbers, compliance contacts, office addresses, and branch counts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form MA filing type filter: 'ALL_MA' (initial MA, MA/A amendments, and MA-A annual updates), 'INITIAL_MA' (initial MA applications only), or 'AMENDED_MAA' (MA/A amendments and MA-A annual updates).",
          enum: ['ALL_MA', 'INITIAL_MA', 'AMENDED_MAA'],
          default: 'ALL_MA',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text SEC EFTS search query (e.g., 'Securities', 'Public Finance', 'Capital', 'Municipal'). Leave blank to stream all recent filings.",
          default: '',
        },
        stateFilter: {
          type: 'string',
          description:
            "Optional 2-character US state or SEC country code matching principalState case-insensitively (e.g., 'TX', 'CA', 'NY', 'TN').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form MA filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized SEC Form MA municipal advisor records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_1z_rega_exits',
    slug: 'sec-1z-rega-exits',
    title: 'SEC Form 1-Z Reg A Exit Reports API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form 1-Z & 1-Z/A Regulation A exit reports via official EFTS search and Archives XML: offering proceeds, securities qualified/sold, share prices, underwriter/auditor/legal fees, record holders, and SEC filing URLs ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form 1-Z submission filter: 'ALL_1Z' (both initial 1-Z and amended 1-Z/A), 'INITIAL_1Z' (initial 1-Z exit filings only), or 'AMENDED_1ZA' (amended 1-Z/A filings only).",
          enum: ['ALL_1Z', 'INITIAL_1Z', 'AMENDED_1ZA'],
          default: 'ALL_1Z',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text SEC EFTS search query (e.g., 'Real Estate', 'Securities', 'LLC', 'Units'). Leave blank to stream all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form 1-Z filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '3y',
        },
        minNetProceedsUsd: {
          type: 'number',
          description:
            'Optional minimum issuer net proceeds in USD (<issuerNetProceeds>). Set to 0 to return all Form 1-Z filings including zero-proceeds terminations and suspension-only reports.',
          minimum: 0,
          maximum: 10000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized SEC Form 1-Z Reg A exit records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_ta2_transfer_agents',
    slug: 'sec-ta2-transfer-agents',
    title: 'SEC Form TA-2 Transfer Agent Annual Filings API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC EDGAR Form TA-2 & TA-2/A registered transfer agent filings via official EFTS search and Archives XML: file numbers, regulatory agencies, service company usage, transfer items, shareholder accounts, dividend distributions, and compliance status ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form TA-2 submission filter: 'ALL_TA2' (both initial TA-2 and amended TA-2/A), 'INITIAL_TA2' (initial TA-2 filings only), or 'AMENDED_TA2A' (amended TA-2/A filings only).",
          enum: ['ALL_TA2', 'INITIAL_TA2', 'AMENDED_TA2A'],
          default: 'ALL_TA2',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional full-text SEC EFTS search query (e.g., 'Transfer', 'Trust', 'Bank', 'Computershare'). Leave blank to stream all recent filings.",
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window from today (UTC) for SEC EDGAR Form TA-2 filing dates.',
          enum: ['90d', '1y', '3y'],
          default: '1y',
        },
        minAccounts: {
          type: 'integer',
          description:
            'Minimum number of individual securityholder accounts (individualAccountsCount >= minAccounts) reported in Form TA-2 XML. Set to 0 to return all transfer agents regardless of account volume.',
          minimum: 0,
          maximum: 1000000000,
          default: 0,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized SEC Form TA-2 transfer agent records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'treasury_net_cost',
    slug: 'treasury-net-cost',
    title: 'US Treasury Statement of Net Cost Federal Agencies API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract annual US federal agency Statement of Net Cost financials from the official US Treasury Fiscal Data REST API v2, including gross costs, earned revenues, assumption changes, and net costs in billions of USD with fiscal year, agency, and restatement filtering ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        sortBy: {
          type: 'string',
          description:
            "Sort order for returned Statement of Net Cost records: 'DATE_DESC' (most recent statement date and fiscal year first), 'NET_COST_DESC' (largest net cost in billions USD first), or 'GROSS_COST_DESC' (largest gross cost in billions USD first).",
          enum: ['DATE_DESC', 'NET_COST_DESC', 'GROSS_COST_DESC'],
          default: 'DATE_DESC',
        },
        fiscalYear: {
          type: 'string',
          description:
            "Optional 4-digit federal statement fiscal year filter (e.g., '2025', '2024', '2023'). Maps to stmt_fiscal_year:eq:<fiscalYear>. Leave blank for all available fiscal years.",
          default: '',
        },
        agencyFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against agencyName (e.g., 'Defense', 'Health', 'Treasury', 'Veterans', 'Social Security'). Leave blank for all federal agencies.",
          default: '',
        },
        minNetCostBilUsd: {
          type: 'number',
          description:
            'Minimum net cost in billions of USD (0 to 100,000; e.g., 100 for agencies with >= $100B net cost). Set to 0 to include all agencies including net-negative revenue agencies and null entries.',
          minimum: 0,
          maximum: 100000,
          default: 0,
        },
        excludeRestated: {
          type: 'boolean',
          description:
            "When enabled, drops restated prior-year comparison rows where restatedFlag equals 'Y', retaining non-restated statement filings.",
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized US Treasury Statement of Net Cost agency records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_497_fund_prospectuses',
    slug: 'sec-497-fund-prospectuses',
    title: 'SEC Form 497 Mutual Fund & ETF Prospectuses API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 497, 497J, and 497E definitive fund prospectuses and Rule 497 supplements with CIK, company names, tickers, co-filing entities, file numbers, cover-page summaries, and ETF/expense mentions via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Rule 497 filing variant to retrieve: 'ALL_497' (497, 497J, and 497E), 'FORM_497' (definitive prospectuses/supplements), 'FORM_497J' (Rule 497(j) certifications), or 'FORM_497E' (Rule 497(e) filings).",
          enum: ['ALL_497', 'FORM_497', 'FORM_497J', 'FORM_497E'],
          default: 'ALL_497',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'expense ratio', 'Bitcoin', 'Treasury'). Leave empty to retrieve all recent Form 497 filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'Tidal', 'WisdomTree', 'Vanguard', 'iShares').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1d', '7d', '30d', or '90d').",
          enum: ['1d', '7d', '30d', '90d'],
          default: '7d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497 HTML document to extract summaryExcerpt (up to 450 chars) and mentionsEtfOrExpense.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 497 prospectus records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_cb_crossborder_deals',
    slug: 'sec-cb-crossborder-deals',
    title: 'SEC Form CB Cross-Border Deals & Tender Offers',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form CB and CB/A cross-border tender offers, exchange offers, rights offerings, and business combinations directly from the official SEC EDGAR EFTS Search API and Archives HTML cover pages ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by Form CB submission type: 'ALL_CB' (both CB and CB/A), 'INITIAL_CB' (initial Form CB filings only), or 'AMENDED_CBA' (amended Form CB/A filings only).",
          enum: ['ALL_CB', 'INITIAL_CB', 'AMENDED_CBA'],
          default: 'ALL_CB',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'tender offer', 'exchange offer', 'merger', or 'rights'). Leave empty to retrieve all matching Form CB filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against EFTS display_names and parsed companyName (matches subject company, co-filing entity, or ticker symbol).',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['90d', '1y', '3y'],
          default: '3y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML/XML document (with multi-CIK 404 fallback and PDF skip) to extract summaryExcerpt (up to 450 chars) and classify dealTypeHint.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of unique accession Form CB records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nyfed_soma_holdings',
    slug: 'nyfed-soma-holdings',
    title: 'NY Fed SOMA Treasury Holdings API (Bills, Notes, TIPS, FRNs)',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract weekly Federal Reserve Bank of New York System Open Market Account (SOMA) US Treasury holdings by CUSIP (Bills, NotesBonds, TIPS, FRNs) with par values ($B), coupon rates, spreads, inflation compensation, share of issue outstanding, and weekly/annual changes ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        securityType: {
          type: 'string',
          description:
            "Filter SOMA Treasury holdings by security class: 'ALL' returns all Treasury securities, or restrict to 'Bills', 'NotesBonds', 'TIPS', or 'FRN' (matches NY Fed FRNs).",
          enum: ['ALL', 'Bills', 'NotesBonds', 'TIPS', 'FRN'],
          default: 'ALL',
        },
        cusipFilter: {
          type: 'string',
          description:
            "Optional exact 9-character CUSIP or CUSIP prefix filter (case-insensitive, e.g., '912828YS3' or '912810'). Leave blank to include all CUSIPs.",
          default: '',
        },
        minParValueBil: {
          type: 'number',
          description:
            'Minimum SOMA par value threshold in billions of USD (0 to 10,000, e.g., 10 or 25.5). Set to 0 to return all holdings regardless of par size.',
          minimum: 0,
          maximum: 10000,
          default: 0,
        },
        sortBy: {
          type: 'string',
          description:
            "Sort extracted holdings by 'PAR_DESC' (largest par value), 'PCT_OUTSTANDING_DESC' (highest share of issue held), 'MATURITY_ASC' (nearest maturity date), or 'WEEKLY_CHANGE_ABS_DESC' (largest absolute weekly par change).",
          enum: ['PAR_DESC', 'PCT_OUTSTANDING_DESC', 'MATURITY_ASC', 'WEEKLY_CHANGE_ABS_DESC'],
          default: 'PAR_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NY Fed SOMA Treasury holding records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nyfed_repo_operations',
    slug: 'nyfed-repo-operations',
    title: 'NY Fed Repo & Reverse Repo Operations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract official Federal Reserve Bank of New York Repo and Reverse Repo (ON RRP) desk operations with submitted/accepted volumes ($B), offering/award rates, collateral security types, and settlement schedules via the live NY Fed Markets API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        operationType: {
          type: 'string',
          description:
            "Filter NY Fed desk operations by type: 'ALL' returns both Repo and Reverse Repo operations, or filter specifically to 'Reverse Repo' (ON RRP) or 'Repo'.",
          enum: ['ALL', 'Reverse Repo', 'Repo'],
          default: 'ALL',
        },
        minAcceptedBilUsd: {
          type: 'number',
          description:
            'Minimum total accepted operation volume in billions of USD (0 to 10,000). For example, set to 1.0 to return operations with at least $1B accepted.',
          minimum: 0,
          maximum: 10000,
          default: 0,
        },
        onlyPositiveVolume: {
          type: 'boolean',
          description:
            'When enabled, excludes zero-takeup operations (totalAmtAcceptedUsd == 0) and returns only operations with strictly positive accepted volume.',
          default: false,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NY Fed Repo/Reverse Repo operation records to extract and push to the dataset (1 to 500), sorted descending by operationDate and operationId.',
          minimum: 1,
          maximum: 500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_485apos_etf_launches',
    slug: 'sec-485apos-etf-launches',
    title: 'SEC Form 485APOS ETF Launches & Fund Amendments API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form 485APOS pre-effective ETF launch and mutual fund amendment filings with CIK, company names, tickers, co-filing entities, file numbers, cover-page summaries, and ETF/ticker mentions via official SEC EDGAR EFTS & Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Bitcoin', 'Buffered', 'Active'). Leave empty to retrieve all recent Form 485APOS filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'WisdomTree', 'iShares', 'ProShares', 'Tidal').",
          default: '',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            'When enabled, streams up to 1,500,000 bytes of each primary SEC Archives Form 485APOS HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsEtfOrTickers.',
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form 485APOS ETF launch and fund amendment records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'nyfed_primary_dealers',
    slug: 'nyfed-primary-dealers',
    title: 'NY Fed Primary Dealers Positioning, Repo & Volume API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.002,
    description:
      'Extract weekly Federal Reserve Bank of New York Primary Dealer statistics (1,539+ time series) covering dealer positioning, repo financing, settlement fails, and outright transaction volumes ($M/$B) joined with official series descriptions ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        category: {
          type: 'string',
          description:
            "Filter NY Fed Primary Dealer statistics by derived series category: 'ALL' returns all series, or filter to 'POSITIONING', 'FINANCING_REPO', 'FAILS', or 'OUTRIGHT_VOLUME'.",
          enum: ['ALL', 'POSITIONING', 'FINANCING_REPO', 'FAILS', 'OUTRIGHT_VOLUME'],
          default: 'ALL',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter applied across keyId and series description (e.g., 'TIPS', 'MBS', 'Corporate', 'Repo').",
          default: '',
        },
        minAbsValueMil: {
          type: 'number',
          description:
            "Minimum absolute reported value in millions of USD (0 to 100,000,000). Set > 0 to filter to larger market series and exclude confidential '*' entries.",
          minimum: 0,
          maximum: 100000000,
          default: 0,
        },
        sortBy: {
          type: 'string',
          description:
            "Deterministic ranking order for returned Primary Dealer series (non-numeric confidential '*' values sort last for numeric rankings).",
          enum: ['ABS_VALUE_DESC', 'VALUE_DESC', 'VALUE_ASC', 'KEYID_ASC'],
          default: 'ABS_VALUE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of normalized NY Fed Primary Dealer records to extract and push to the dataset (1 to 1,500).',
          minimum: 1,
          maximum: 1500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_stablecoin_flows',
    slug: 'defillama-stablecoin-flows',
    title: 'DefiLlama Stablecoin Flows & Supply History API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract daily global and per-chain stablecoin supply, 1D/7D/30D USD net flows, and percentage changes across USD, EUR, and multi-fiat pegs via the live DefiLlama Stablecoins Charts API ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        chain: {
          type: 'string',
          description:
            "Use 'ALL' for the global aggregate across all blockchains, or specify a DefiLlama chain slug such as 'Ethereum', 'Tron', 'Solana', 'BSC', 'Arbitrum', or 'Base'.",
          default: 'ALL',
        },
        lookbackDays: {
          type: 'integer',
          description:
            "Number of calendar days to include relative to the latest published date (1 to 3,650). Values greater than or equal to the chain's history span return all available days.",
          minimum: 1,
          maximum: 3650,
          default: 90,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort filtered daily flow records by most recent date (DATE_DESC), largest absolute 1-day USD net flow (ABS_FLOW_1D_DESC), or highest total supply (TOTAL_SUPPLY_DESC).',
          enum: ['DATE_DESC', 'ABS_FLOW_1D_DESC', 'TOTAL_SUPPLY_DESC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of normalized daily stablecoin flow records to push to the dataset (1 to 1,500).',
          minimum: 1,
          maximum: 1500,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_f3_foreign_shelves',
    slug: 'sec-f3-foreign-shelves',
    title: 'SEC Form F-3 Foreign Shelf Registrations API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form F-3, F-3ASR (WKSI automatic shelf), and F-3/A foreign private issuer shelf registrations via official SEC EDGAR EFTS & Archives, with tickers, co-filing guarantors, WKSI flags, and cover excerpts ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "Filter by SEC Form F-3 filing type: 'ALL_F3' (all F-3, F-3ASR, and F-3/A shelf filings), 'F3_ONLY' (initial Form F-3 filings only), 'F3ASR_WKSI_ONLY' (automatic WKSI Form F-3ASR shelves only), or 'AMENDED_F3A' (amended Form F-3/A filings only).",
          enum: ['ALL_F3', 'F3_ONLY', 'F3ASR_WKSI_ONLY', 'AMENDED_F3A'],
          default: 'ALL_F3',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR EFTS full-text query passed via the q parameter (e.g., 'ADS', 'ordinary shares', 'at-the-market', or 'warrants'). Leave empty to retrieve all matching Form F-3 shelf filings.",
          default: '',
        },
        companyFilter: {
          type: 'string',
          description:
            'Optional case-insensitive substring filter matched against EFTS display_names, parsed companyName, coFilingEntities, and stock tickers.',
          default: '',
        },
        dateRange: {
          type: 'string',
          description: 'Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.',
          enum: ['30d', '90d', '1y', '3y'],
          default: '1y',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1,500,000 bytes of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and detect WKSI shelf status on the cover page.",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated Form F-3 shelf registration records to extract and push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'defillama_tvl_history',
    slug: 'defillama-tvl-history',
    title: 'DefiLlama Historical Chain TVL & Drawdown API',
    category: 'Web3 & Social',
    pricePerItemUsd: 0.002,
    description:
      'Extract daily historical Total Value Locked (TVL) time-series globally or per blockchain from the official DefiLlama Historical TVL API, including 1D/7D/30D percentage returns and drawdown from all-time high ($2.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        chain: {
          type: 'string',
          description:
            "Target DefiLlama blockchain name (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base', 'BSC', 'Tron', 'OP Mainnet'), or 'ALL' for aggregate DeFi TVL across all chains.",
          default: 'ALL',
        },
        lookbackDays: {
          type: 'integer',
          description:
            'Number of trailing daily observations to include from the latest data point (1 to 3,650) after computing full-history ATH drawdown and 1D/7D/30D returns.',
          minimum: 1,
          maximum: 3650,
          default: 90,
        },
        sortBy: {
          type: 'string',
          description:
            'Sort matched historical TVL records descending by date (DATE_DESC), descending by TVL USD (TVL_DESC), or descending by absolute 1-day USD change (ABS_CHANGE_1D_DESC).',
          enum: ['DATE_DESC', 'TVL_DESC', 'ABS_CHANGE_1D_DESC'],
          default: 'DATE_DESC',
        },
        maxRecords: {
          type: 'integer',
          description: 'Maximum number of daily historical TVL records to push to the dataset (1 to 2,000).',
          minimum: 1,
          maximum: 2000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    toolName: 'sec_s6_uit_trusts',
    slug: 'sec-s6-uit-trusts',
    title: 'SEC Form S-6 Unit Investment Trusts (UIT) API',
    category: 'Financial & SEC Filings',
    pricePerItemUsd: 0.003,
    description:
      'Extract live US SEC Form S-6 & S-6/A Unit Investment Trust (UIT) registration filings with accession numbers, CIKs, trust names, co-filing entities, file dates, file numbers, sponsor hints, and streamed cover-page excerpts from official SEC EDGAR EFTS and Archives ($3.00 / 1,000 items).',
    inputSchema: {
      type: 'object',
      properties: {
        formFilter: {
          type: 'string',
          description:
            "SEC Form S-6 filing filter: 'ALL_S6' (both initial S-6 and amended S-6/A filings), 'INITIAL_S6' (initial Form S-6 filings only), or 'AMENDED_S6A' (amended Form S-6/A filings only).",
          enum: ['ALL_S6', 'INITIAL_S6', 'AMENDED_S6A'],
          default: 'ALL_S6',
        },
        searchQuery: {
          type: 'string',
          description:
            "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'First Trust', 'Guggenheim', 'Invesco', 'Buffered'). Leave blank to stream all recent Form S-6 filings.",
          default: '',
        },
        trustFilter: {
          type: 'string',
          description:
            "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'Guggenheim', 'Invesco', 'SmartTrust', 'FT 135', 'Advisors Disciplined').",
          default: '',
        },
        dateRange: {
          type: 'string',
          description:
            "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
          enum: ['30d', '90d', '1y'],
          default: '90d',
        },
        includeHtmlSummary: {
          type: 'boolean',
          description:
            "When enabled, streams up to 1.5 MB of each primary SEC Archives Form S-6 HTML filing to extract summaryExcerpt (up to 450 chars) and sponsorHint ('FIRST_TRUST', 'INVESCO', 'GUGGENHEIM', 'HENNION_WALSH', or null).",
          default: true,
        },
        maxRecords: {
          type: 'integer',
          description:
            'Maximum number of deduplicated SEC Form S-6 UIT filing records to push to the dataset (1 to 1,000).',
          minimum: 1,
          maximum: 1000,
          default: 20,
        },
      },
      required: [],
    },
  },
  {
    "toolName": "sec_n54a_bdc_elections",
    "slug": "sec-n54a-bdc-elections",
    "title": "SEC Form N-54A & N-54C BDC Elections API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-54A (BDC election) and Form N-54C (BDC withdrawal) filings with CIK, company name, co-filing entities, file number, business location, election action, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "BDC filing scope: 'ALL_BDC' (both N-54A elections and N-54C withdrawals), 'N54A_ELECTIONS' (Form N-54A and N-54A/A BDC elections only), or 'N54C_WITHDRAWALS' (Form N-54C BDC withdrawals only).",
          "enum": [
            "ALL_BDC",
            "N54A_ELECTIONS",
            "N54C_WITHDRAWALS"
          ],
          "default": "ALL_BDC"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Credit', 'Lending', 'Apollo', 'Ares', or 'Capital'). Leave empty to retrieve all recent BDC filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Carlyle', 'North Haven', 'Private Income').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) for SEC Form N-54A and N-54C filing dates.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract a clean summaryExcerpt (up to 450 chars) and confirm electionAction.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-54A/N-54C records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "hyperliquid_perps_funding",
    "slug": "hyperliquid-perps-funding",
    "title": "Hyperliquid Perpetuals Funding Rates, OI & Volume API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live Hyperliquid perpetual futures funding rates (hourly & annualized), mark/oracle/mid prices, premium bps, open interest (base & USD), 24h notional volume, 24h price change, and max leverage via the official Hyperliquid Info REST API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort matched perpetual markets by open interest USD descending, 24h notional volume USD descending, absolute funding rate descending, or coin ticker ascending.",
          "enum": [
            "OPEN_INTEREST_USD_DESC",
            "VOLUME_24H_DESC",
            "FUNDING_ABS_DESC",
            "COIN_ASC"
          ],
          "default": "OPEN_INTEREST_USD_DESC"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against the perpetual market coin ticker (e.g., 'BTC', 'ETH', 'SOL', 'HYPE'). Leave empty to include all markets.",
          "default": ""
        },
        "minOpenInterestUsd": {
          "type": "number",
          "description": "Minimum notional open interest in USD (openInterest * oraclePx) required for a perpetual market to be included (0 to 100,000,000,000). Set to 0 to include all markets.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "minLeverage": {
          "type": "integer",
          "description": "Minimum supported max leverage (1x to 100x) required for a perpetual market to be included.",
          "minimum": 1,
          "maximum": 100,
          "default": 1
        },
        "excludeDelisted": {
          "type": "boolean",
          "description": "When enabled, excludes perpetual contracts flagged as isDelisted by Hyperliquid. Disable to include delisted historical entries.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized Hyperliquid perpetual market records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "defillama_dex_aggregators",
    "slug": "defillama-dex-aggregators",
    "title": "DefiLlama DEX Aggregators Volume & Routing Metrics API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live 24h, 7d, 30d, annualized 1y, and all-time DEX aggregator trading volumes, 1d/7d/1m percentage changes, and multi-chain coverage across 230+ aggregators via the official DefiLlama DEX Aggregators Overview API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort matched DEX aggregators descending by 24h volume, 7d volume, 30d volume, all-time volume, or 1d percentage change (nulls placed last).",
          "enum": [
            "VOLUME_24H_DESC",
            "VOLUME_7D_DESC",
            "VOLUME_30D_DESC",
            "ALL_TIME_DESC",
            "CHANGE_1D_DESC"
          ],
          "default": "VOLUME_24H_DESC"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive keyword filter matching aggregator name, displayName, slug, module, category, or defillamaId (e.g., 'Jupiter', '1inch', 'CoWSwap', 'KyberSwap').",
          "default": ""
        },
        "chainFilter": {
          "type": "string",
          "description": "Optional case-insensitive exact blockchain filter matching the aggregator's chains array (e.g., 'Ethereum', 'Solana', 'Arbitrum', 'Base').",
          "default": ""
        },
        "minVolume24hUsd": {
          "type": "number",
          "description": "Minimum 24-hour routed trading volume in USD (0 to 1,000,000,000,000). Set to 0 to include aggregators of all volume tiers.",
          "minimum": 0,
          "maximum": 1000000000000,
          "default": 0
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized DefiLlama DEX aggregator records to push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_gold_reserves",
    "slug": "treasury-gold-reserves",
    "title": "US Treasury Gold Reserves API (Fort Knox, Mint & Fed)",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract official US Treasury-owned gold reserves (fine troy ounces, metric tonnes, and statutory book value) across Fort Knox, Denver, West Point, Mint working stock, and Federal Reserve Banks via the US Treasury Fiscal Data Gold Reserve REST API v2. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "facilityFilter": {
          "type": "string",
          "description": "Filter US Treasury gold reserve holdings by custodial facility classification ('ALL', 'Mint Held Gold - Deep Storage', 'Mint Held Gold - Working Stock', or 'Federal Reserve Banks').",
          "enum": [
            "ALL",
            "Mint Held Gold - Deep Storage",
            "Mint Held Gold - Working Stock",
            "Federal Reserve Banks"
          ],
          "default": "ALL"
        },
        "locationFilter": {
          "type": "string",
          "description": "Optional case-insensitive vault or depository location substring filter (e.g., 'Fort Knox', 'Denver', 'West Point', 'New York'). Leave blank for all locations.",
          "default": ""
        },
        "minTroyOunces": {
          "type": "number",
          "description": "Minimum fine troy ounces threshold per reserve line item (0 to 1,000,000,000). Set to 0 to include all holdings.",
          "minimum": 0,
          "maximum": 1000000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date), 'OUNCES_DESC' (-fine_troy_ounce_qty), or 'DATE_ASC' (record_date).",
          "enum": [
            "DATE_DESC",
            "OUNCES_DESC",
            "DATE_ASC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury gold reserve records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_balance_sheets",
    "slug": "treasury-balance-sheets",
    "title": "US Treasury Balance Sheets & Fiscal Position API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract official U.S. Government federal balance sheet line items (assets, liabilities, net position, restated prior-year figures, and position amounts in billions USD) directly from the U.S. Treasury Fiscal Data Balance Sheets API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "accountType": {
          "type": "string",
          "description": "Filter by balance sheet account category via case-insensitive substring match against accountDesc ('ALL', 'Assets', 'Liabilities', or 'Net Position').",
          "enum": [
            "ALL",
            "Assets",
            "Liabilities",
            "Net Position"
          ],
          "default": "ALL"
        },
        "fiscalYear": {
          "type": "string",
          "description": "Optional 4-digit statement fiscal year filter (e.g., '2025', '2024', '2023'). Leave empty to include all available years.",
          "default": ""
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matching lineItemDesc (e.g., 'Federal debt', 'Cash', 'Loans receivable', 'Total assets').",
          "default": ""
        },
        "excludeRestated": {
          "type": "boolean",
          "description": "When enabled, excludes prior-year comparative/restated rows where restatedFlag is 'Y'.",
          "default": false
        },
        "sortBy": {
          "type": "string",
          "description": "Sort matched balance sheet rows by newest record date (DATE_DESC), largest absolute amount (ABS_AMOUNT_DESC), or highest signed amount (AMOUNT_DESC).",
          "enum": [
            "DATE_DESC",
            "ABS_AMOUNT_DESC",
            "AMOUNT_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized U.S. Treasury balance sheet records to push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "defillama_bridge_aggregators",
    "slug": "defillama-bridge-aggregators",
    "title": "DefiLlama Bridge Aggregators Volume & Chain API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live cross-chain bridge aggregator volumes (24h, 7d, 30d, annualized 1y, all-time), percentage changes, supported chains, categories, and DefiLlama URLs across 50+ bridge aggregators from the official DefiLlama Overview REST API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort matched bridge aggregators descending by 24h volume, 7d volume, 30d volume, all-time volume, or 1d percentage change (nulls placed last).",
          "enum": [
            "VOLUME_24H_DESC",
            "VOLUME_7D_DESC",
            "VOLUME_30D_DESC",
            "ALL_TIME_DESC",
            "CHANGE_1D_DESC"
          ],
          "default": "VOLUME_24H_DESC"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matching aggregator name, displayName, slug, defillamaId, module, or category (e.g., 'LI.FI', '0x', 'Rango', 'Rubic').",
          "default": ""
        },
        "chainFilter": {
          "type": "string",
          "description": "Optional case-insensitive blockchain filter matching the aggregator's supported chains list (e.g., 'Arbitrum', 'Base', 'Ethereum', 'Solana').",
          "default": ""
        },
        "minVolume24hUsd": {
          "type": "number",
          "description": "Minimum trailing 24-hour cross-chain volume in USD (0 or greater). Set to 0 to include all bridge aggregators including zero or unreported 24h volume.",
          "minimum": 0,
          "maximum": 1000000000000,
          "default": 0
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized DefiLlama bridge aggregator records to push to the dataset (1 to 200).",
          "minimum": 1,
          "maximum": 200,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n1a_fund_registrations",
    "slug": "sec-n1a-fund-registrations",
    "title": "SEC Form N-1A Mutual Fund & ETF Registrations API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-1A and N-1A/A mutual fund and ETF registration filings with CIK, trust names, tickers, co-filing entities, file numbers, cover-page summaries, and ETF registration flags via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Form N-1A registration scope: 'ALL_N1A' (both initial N-1A and amended N-1A/A filings), 'INITIAL_N1A' (initial Form N-1A filings only), or 'AMENDED_N1AA' (amended Form N-1A/A filings only).",
          "enum": [
            "ALL_N1A",
            "INITIAL_N1A",
            "AMENDED_N1AA"
          ],
          "default": "ALL_N1A"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'ETF', 'Series', 'Crypto', 'Income'). Leave empty to retrieve all recent Form N-1A filings.",
          "default": ""
        },
        "trustFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, SEC EFTS display_names, coFilingEntities, and tickers (e.g., 'Teucrium', 'Manning', 'Victory', 'Dimensional').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1,500,000 bytes of each primary SEC Archives Form N-1A HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and refine isEtfRegistration.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-1A fund registration records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_atsn_dark_pools",
    "slug": "sec-atsn-dark-pools",
    "title": "SEC Form ATS-N Dark Pool & ATS Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC EDGAR Form ATS-N, ATS-N/MA, ATS-N/UA, and ATS-N/CA dark pool filings via official EFTS search and Archives XML: venue names, MPIDs, broker-dealer CRDs, websites, primary matching-engine sites, trading permissions, and amendment summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Filter SEC Form ATS-N filings: 'ALL_ATSN' (ATS-N, ATS-N/MA, ATS-N/UA, ATS-N/CA, ATS-N/O), 'INITIAL_ATSN' (initial Form ATS-N), 'MATERIAL_ATSN_MA' (material amendments ATS-N/MA), or 'UPDATING_ATSN_UA' (updating amendments ATS-N/UA).",
          "enum": [
            "ALL_ATSN",
            "INITIAL_ATSN",
            "MATERIAL_ATSN_MA",
            "UPDATING_ATSN_UA"
          ],
          "default": "ALL_ATSN"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional SEC EDGAR EFTS full-text search query across filings and exhibits (e.g., 'Equinix', 'UBS', 'Morgan Stanley', 'Goldman', 'Blue Ocean'). Leave blank to stream all recent ATS-N filings.",
          "default": ""
        },
        "venueFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against ATS venue name (atsName), broker-dealer operator company name, or MPID (e.g., 'Sigma X2', 'BOATS', 'SGMT', 'UBS', 'Goldman').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "UTC lookback window from today for SEC EDGAR Form ATS-N filing dates.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "3y"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized SEC Form ATS-N dark pool filing records to push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "okx_perps_open_interest",
    "slug": "okx-perps-open-interest",
    "title": "OKX Perpetual Swaps Open Interest & Market Telemetry API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live OKX perpetual swap open interest (USD & base), 24h prices & volume, bid-ask spread in bps, and 24h price change across 570+ USDT/USD/USDC SWAP contracts via the official OKX Public v5 API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "quoteFilter": {
          "type": "string",
          "description": "Filter perpetual swap contracts by quote/settlement currency: 'ALL' (all SWAP pairs), 'USDT', 'USD' (coin-margined inverse swaps), or 'USDC'.",
          "enum": [
            "ALL",
            "USDT",
            "USD",
            "USDC"
          ],
          "default": "ALL"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against instrument ID (e.g., 'BTC', 'ETH', 'SOL', 'DOGE'). Leave empty to include all contracts.",
          "default": ""
        },
        "minOpenInterestUsd": {
          "type": "number",
          "description": "Minimum notional open interest in USD (oiUsd) required for a perpetual swap contract to be included (0 to 100,000,000,000). Set to 0 to include all contracts.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Sort matched perpetual swap contracts by open interest USD descending, 24h currency volume descending, absolute 24h price change descending, or bid-ask spread bps ascending.",
          "enum": [
            "OI_USD_DESC",
            "VOL_24H_DESC",
            "ABS_CHANGE_24H_DESC",
            "SPREAD_ASC"
          ],
          "default": "OI_USD_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized OKX perpetual swap records to extract and push to the dataset (1 to 600).",
          "minimum": 1,
          "maximum": 600,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n8a_investment_companies",
    "slug": "sec-n8a-investment-companies",
    "title": "SEC Form N-8A Investment Companies API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-8A and N-8A/A investment company registration notifications with CIK, company name, co-filing entities, file number, business location, fund structure hints, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form N-8A registration scope: 'ALL_N8A' (both initial N-8A and amended N-8A/A filings), 'INITIAL_N8A' (initial Form N-8A notifications only), or 'AMENDED_N8AA' (Form N-8A/A amendments only).",
          "enum": [
            "ALL_N8A",
            "INITIAL_N8A",
            "AMENDED_N8AA"
          ],
          "default": "ALL_N8A"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Interval', 'Closed-End', 'ETF', 'Private Credit', or advisor name). Leave empty to stream all recent Form N-8A filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'WisdomTree', 'BlackRock', 'StepStone', 'Interval').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fundStructureHint ('CLOSED_END_OR_INTERVAL', 'OPEN_END_OR_ETF', 'UIT', or null).",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-8A records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "dydx_perps_markets",
    "slug": "dydx-perps-markets",
    "title": "dYdX v4 Perpetual Markets, Funding & Open Interest API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live dYdX v4 perpetual futures markets, oracle prices, 24h volume & trades, open interest (base & USD), hourly & annualized funding rates, max leverage, and 24h price changes directly from the official dYdX v4 Indexer REST API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "statusFilter": {
          "type": "string",
          "description": "Filter dYdX v4 perpetual markets by lifecycle status ('ACTIVE' for actively trading contracts, or 'ALL' to include settled markets).",
          "enum": [
            "ALL",
            "ACTIVE"
          ],
          "default": "ACTIVE"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against the market ticker (e.g., 'BTC', 'ETH', 'SOL'). Leave empty to include all markets.",
          "default": ""
        },
        "minVolume24hUsd": {
          "type": "number",
          "description": "Minimum 24-hour rolling trading volume in USD required for a perpetual market to be included (0 to 100,000,000,000). Set to 0 to include all markets.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Sort matched perpetual markets by 24h volume USD descending, open interest USD descending, absolute funding rate descending, or 24h trades count descending.",
          "enum": [
            "VOLUME_24H_DESC",
            "OPEN_INTEREST_USD_DESC",
            "FUNDING_ABS_DESC",
            "TRADES_DESC"
          ],
          "default": "VOLUME_24H_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized dYdX v4 perpetual market records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "hyperliquid_spot_markets",
    "slug": "hyperliquid-spot-markets",
    "title": "Hyperliquid Spot Markets & Token Liquidity API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live Hyperliquid L1 spot orderbook pair prices, 24h notional volumes, price changes, circulating/total supply, implied market caps, and FDVs directly from the official Hyperliquid Info API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort normalized Hyperliquid spot pairs by 24h notional volume, implied market cap, 24h price change percentage, or alphabetical pair name.",
          "enum": [
            "VOLUME_24H_DESC",
            "MARKET_CAP_DESC",
            "CHANGE_24H_DESC",
            "PAIR_ASC"
          ],
          "default": "VOLUME_24H_DESC"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against pairName (e.g., 'PURR/USDC', 'HYPE/USDC') or baseSymbol (e.g., 'HYPE', 'UBTC', 'UETH').",
          "default": ""
        },
        "minVolume24hUsd": {
          "type": "number",
          "description": "Minimum 24h notional trading volume in USD (0 to 100,000,000,000). Set to 0 to include all spot pairs regardless of volume.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "canonicalOnly": {
          "type": "boolean",
          "description": "When enabled, filters results exclusively to Hyperliquid canonical spot pairs (isCanonical=true).",
          "default": false
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized Hyperliquid spot market pair records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "openfda_historical_notices",
    "slug": "openfda-historical-notices",
    "title": "OpenFDA Historical FDA Notices & Press Releases API",
    "category": "Compliance & GovTech",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US FDA historical press releases, Talk Papers, recalls, approvals, and safety notices (8,858+ official records, 1913–2014) from the openFDA Other/Historical Document REST API with keyword, year, and document type filtering. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDA historical document records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional keyword or phrase matched against document text (e.g., 'recall', 'approval', 'vaccine', 'warning'), or explicit openFDA Lucene syntax when a field colon is present (e.g., 'text:\"vaccine\" AND year:[2010 TO 2014]').",
          "default": ""
        },
        "year": {
          "type": "string",
          "description": "Optional 4-digit publication year filter (e.g., '2013', '2006', '2010', '1991'). Filters results using year:<int>. Leave empty for all years (1913–2014).",
          "default": ""
        },
        "docType": {
          "type": "string",
          "description": "Optional openFDA historical document type code (e.g., 'pr' for FDA press/news releases or 'talk' for FDA Talk Papers). Leave empty for all document types.",
          "default": ""
        }
      },
      "required": []
    }
  },
  {
    "toolName": "gitlab_oss_projects",
    "slug": "gitlab-oss-projects",
    "title": "GitLab Open-Source Projects & Repository Intelligence API",
    "category": "Developer & Research",
    "pricePerItemUsd": 0.002,
    "description": "Extract public GitLab open-source projects, star and fork counts, topics, namespaces, default branches, and repository/README URLs via the official GitLab REST API v4 with sorting, topic filtering, archived exclusion, and rate-limit resilience. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "orderBy": {
          "type": "string",
          "description": "GitLab REST API v4 descending sort field for matching public projects.",
          "enum": [
            "star_count",
            "last_activity_at",
            "created_at",
            "updated_at"
          ],
          "default": "star_count"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional keyword passed to GitLab's 'search' parameter (e.g., 'kubernetes', 'python', 'docker'). Leave empty ('') to browse top public OSS projects without search noise; GitLab trigram search requires >= 3 characters.",
          "default": ""
        },
        "topicFilter": {
          "type": "string",
          "description": "Optional GitLab project topic slug (e.g., 'docker', 'kubernetes', 'python', 'linux', 'rust'). Lowercased and enforced both server-side (topic=) and client-side against project topics.",
          "default": ""
        },
        "minStars": {
          "type": "integer",
          "description": "Minimum GitLab star_count required to include a project in the output dataset (0 to 10,000,000). Set to 0 to include repositories with any star count.",
          "minimum": 0,
          "maximum": 10000000,
          "default": 10
        },
        "excludeArchived": {
          "type": "boolean",
          "description": "When enabled, passes archived=false to GitLab REST API v4 and excludes any project marked archived=true.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized GitLab project records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "okx_spot_markets",
    "slug": "okx-spot-markets",
    "title": "OKX Spot Markets, Orderbook Spread & Volume API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live OKX spot market tickers, last/bid/ask prices, 24h OHLC, bid-ask spread in bps, 24h price change %, and base/quote volume across 1,250+ spot pairs via the official OKX Public v5 API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "quoteFilter": {
          "type": "string",
          "description": "Filter spot pairs by quote currency: 'ALL' (all spot pairs), 'USDT', 'USDC', 'USD', 'BTC', 'ETH', or 'EUR'.",
          "enum": [
            "ALL",
            "USDT",
            "USDC",
            "USD",
            "BTC",
            "ETH",
            "EUR"
          ],
          "default": "ALL"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against instrument ID (e.g., 'BTC', 'ETH', 'SOL-USDT'). Leave empty to include all spot pairs.",
          "default": ""
        },
        "minVolQuote24h": {
          "type": "number",
          "description": "Minimum 24-hour rolling trading volume in quote currency (volCcy24h) required for a spot pair to be included (0 to 100,000,000,000). Set to 0 to include all pairs.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Sort matched spot pairs by 24h quote volume descending, absolute 24h price change descending, bid-ask spread bps ascending, or pair symbol ascending.",
          "enum": [
            "VOL_CCY_24H_DESC",
            "ABS_CHANGE_24H_DESC",
            "SPREAD_ASC",
            "PAIR_ASC"
          ],
          "default": "VOL_CCY_24H_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized OKX spot market records to extract and push to the dataset (1 to 1,500).",
          "minimum": 1,
          "maximum": 1500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_sb_value",
    "slug": "treasury-sb-value",
    "title": "US Treasury Savings Bonds Value API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Savings Bonds redemption values (Series I, EE, E, and Savings Notes) by issue year, issue month (Jan-Dec), and redemption period from the official US Treasury Fiscal Data Savings Bonds Value API v2. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "seriesFilter": {
          "type": "string",
          "description": "Filter by US Savings Bond series: 'ALL', 'I' (Series I), 'EE' (Series EE, mapped to Treasury code N), 'E' (Series E), or 'SN' (U.S. Savings Notes, mapped to Treasury code S).",
          "enum": [
            "ALL",
            "I",
            "EE",
            "E",
            "SN"
          ],
          "default": "ALL"
        },
        "issueYear": {
          "type": "string",
          "description": "Optional 4-digit bond issue year filter (e.g., '2020', '1995'). Leave blank to include all issue years.",
          "default": ""
        },
        "redemptionPeriod": {
          "type": "string",
          "description": "Optional redemption period filter in YYYY-MM format (e.g., '2027-05', '2026-12'). Leave blank for all redemption periods.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury Savings Bonds Value records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n4_variable_annuities",
    "slug": "sec-n4-variable-annuities",
    "title": "SEC Form N-4 Variable Annuities & RILA Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-4 & N-4/A variable annuity and RILA registration filings with accession numbers, CIKs, insurers, co-filing entities, locations, file dates, file numbers, product type hints, and streamed cover-page excerpts via SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Form N-4 filing scope: 'ALL_N4' (both initial N-4 and amended N-4/A filings), 'INITIAL_N4' (initial Form N-4 filings only), or 'AMENDED_N4A' (amended Form N-4/A filings only).",
          "enum": [
            "ALL_N4",
            "INITIAL_N4",
            "AMENDED_N4A"
          ],
          "default": "ALL_N4"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Annuity', 'Index', 'Buffer', 'Prudential', 'Equitable'). Leave blank to stream all recent Form N-4 filings.",
          "default": ""
        },
        "insurerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'Equitable', 'Pacific Life', 'Allianz', 'RiverSource', 'Prudential').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form N-4 document to extract summaryExcerpt (up to 450 chars) and productTypeHint ('RILA_INDEX_LINKED', 'VARIABLE_ANNUITY', or null).",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-4 annuity records to push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "fdic_branch_deposits",
    "slug": "fdic-branch-deposits",
    "title": "FDIC Bank Branch Deposits & Market Share API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US bank branch-level deposits, parent bank assets, main-office flags, MSA/county geography, and SIMS GPS coordinates from the official FDIC Summary of Deposits (SOD) API across 2.89M+ historical & 2026 branch-year records. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "year": {
          "type": "string",
          "description": "Optional FDIC Summary of Deposits survey year (1994 to 2035, e.g., '2026', '2025', '2024'). Leave empty ('') to query all available historical survey years (1994-present).",
          "default": "2026"
        },
        "stateFilter": {
          "type": "string",
          "description": "Optional 2-letter US state or territory postal code (e.g., 'NY', 'CA', 'TX', 'SD'). Leave empty to include branches across all states and territories.",
          "default": ""
        },
        "bankFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against parent institution name NAMEFULL (e.g., 'JPMorgan Chase', 'Wells Fargo', 'Bank of America').",
          "default": ""
        },
        "minBranchDepositsMilUsd": {
          "type": "number",
          "description": "Minimum branch-level deposits in millions of USD (e.g., 100 for $100M+ branches, 1000 for $1B+ branches). Set to 0 to include branches of all deposit sizes.",
          "minimum": 0,
          "maximum": 1000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Sort order for FDIC Summary of Deposits results: branch deposits descending (DEPSUMBR DESC), survey year descending (YEAR DESC), or parent bank assets descending (ASSET DESC).",
          "enum": [
            "DEPOSITS_DESC",
            "YEAR_DESC",
            "BANK_ASSETS_DESC"
          ],
          "default": "DEPOSITS_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDIC branch deposit records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "fdic_bank_branches",
    "slug": "fdic-bank-branches",
    "title": "FDIC Bank Branches & Locations Directory API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US FDIC-insured bank branches, physical addresses, GPS coordinates, service types, CBSA metro areas, main office flags, and CERT links via the official FDIC BankFind Suite Locations API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDIC bank branch records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        },
        "stateFilter": {
          "type": "string",
          "description": "Optional 2-letter USPS state or territory code (e.g., 'CA', 'FL', 'TX', 'NY'). Leave empty to include all states.",
          "default": ""
        },
        "bankFilter": {
          "type": "string",
          "description": "Optional case-insensitive bank name filter matched against institution NAME (e.g., 'JPMorgan Chase', 'Bank of America', 'Wells Fargo').",
          "default": ""
        },
        "cityFilter": {
          "type": "string",
          "description": "Optional case-insensitive branch city filter (e.g., 'San Francisco', 'Los Angeles', 'Miami', 'Austin').",
          "default": ""
        },
        "mainOfficeOnly": {
          "type": "boolean",
          "description": "When enabled, returns only institution headquarters / main office locations (MAINOFF:1). Disable to include all branch offices.",
          "default": false
        }
      },
      "required": []
    }
  },
  {
    "toolName": "fdic_bank_mergers",
    "slug": "fdic-bank-mergers",
    "title": "FDIC Bank Mergers, Charters & Branches API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US bank mergers, acquisitions, consolidations, charter changes, branch openings/closings, and relocations directly from the official FDIC BankFind Suite History API (586,000+ structural events). ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "minYear": {
          "type": "integer",
          "description": "Minimum effective year (EFFYEAR) of structural events to return (1900 to 2035). Defaults to 2020 for recent bank M&A and structural changes.",
          "minimum": 1900,
          "maximum": 2035,
          "default": 2020
        },
        "stateFilter": {
          "type": "string",
          "description": "Optional 2-letter US state or territory postal code (PSTALP, e.g., 'CA', 'NY', 'TX', 'IA'). Leave blank to include all states.",
          "default": ""
        },
        "institutionFilter": {
          "type": "string",
          "description": "Optional bank or institution name filter (substring matched on INSTNAME and merger participant names, e.g., 'JPMorgan Chase', 'Wells Fargo', 'Farmers State Bank').",
          "default": ""
        },
        "changeKeyword": {
          "type": "string",
          "description": "Optional keyword filter on CHANGECODE_DESC (e.g., 'Merger', 'Branch', 'Charter', 'Relocation').",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDIC structural history events to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "worldbank_development_projects",
    "slug": "worldbank-development-projects",
    "title": "World Bank Global Development Projects & Financing API",
    "category": "Compliance & GovTech",
    "pricePerItemUsd": 0.002,
    "description": "Extract live World Bank development projects across 22,700+ global operations via the official World Bank Projects API v2 with commitment amounts, lending instruments, sectors, approval and closing dates, team leads, and project URLs. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "statusFilter": {
          "type": "string",
          "description": "Filter projects by World Bank operational status ('ALL', 'Active', 'Closed', or 'Pipeline').",
          "enum": [
            "ALL",
            "Active",
            "Closed",
            "Pipeline"
          ],
          "default": "ALL"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional keyword query to search across World Bank project titles, objectives, sectors, and summaries (e.g. 'solar', 'water', 'digital', 'transport'). Leave empty to retrieve the latest projects globally.",
          "default": ""
        },
        "countryCode": {
          "type": "string",
          "description": "Optional 2-letter (or ISO 3-letter) World Bank country code filter (e.g. 'IN', 'BR', 'VN', 'ID', 'KE'). Leave empty for all countries.",
          "default": ""
        },
        "minCommitmentUsd": {
          "type": "number",
          "description": "Optional minimum total World Bank financing commitment in USD (0 to 100,000,000,000). Projects below this threshold or without a reported commitment are filtered out when > 0.",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated World Bank project records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_10qa_restatements",
    "slug": "sec-10qa-restatements",
    "title": "SEC Form 10-Q/A Restatements & Amendments API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 10-Q/A quarterly report amendments and financial restatements via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, period of report, explanatory note excerpts, and restatement flags. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'restate', 'material weakness', 'error', 'explanatory note', or a company/ticker name. Leave empty for all recent Form 10-Q/A filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and mentionsRestatement.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 10-Q/A records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n6_variable_life",
    "slug": "sec-n6-variable-life",
    "title": "SEC Form N-6 Variable Life Insurance Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-6 & N-6/A variable universal life (VUL) separate account registrations via SEC EDGAR EFTS and Archives, with CIKs, insurers, co-filing entities, locations, file dates, file numbers, and cover-page excerpts. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Form N-6 filing scope: 'ALL_N6' (both initial N-6 and amended N-6/A filings), 'INITIAL_N6' (initial Form N-6 filings only), or 'AMENDED_N6A' (amended Form N-6/A filings only).",
          "enum": [
            "ALL_N6",
            "INITIAL_N6",
            "AMENDED_N6A"
          ],
          "default": "ALL_N6"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Variable Life', 'Universal', 'Separate Account', 'Lincoln', 'Protective'). Leave blank to stream all recent Form N-6 filings.",
          "default": ""
        },
        "insurerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against parsed companyName, coFilingEntities, and EFTS display_names (e.g., 'Lincoln', 'Protective', 'John Hancock', 'New York Life', 'Nationwide').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('1y', '3y', or '5y').",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form N-6 document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-6 variable life records to push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "nyfed_securities_lending",
    "slug": "nyfed-securities-lending",
    "title": "NY Fed Securities Lending Operations & CUSIP API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live Federal Reserve Bank of New York SOMA Securities Lending operation results by CUSIP, including submitted/accepted par amounts, weighted average fee rates, SOMA holdings, actual available to borrow, and outstanding loans. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "numOperations": {
          "type": "integer",
          "description": "Number of most recent NY Fed Securities Lending operations to fetch via /last/{numOperations}.json (1 to 25).",
          "minimum": 1,
          "maximum": 25,
          "default": 5
        },
        "cusipFilter": {
          "type": "string",
          "description": "Optional case-insensitive exact or substring filter matched against CUSIP or securityDescription (e.g., '912797TM9', '91282C', 'TII', 'B 01/21/27').",
          "default": ""
        },
        "acceptedOnly": {
          "type": "boolean",
          "description": "When enabled, emit only CUSIP operation records with parAcceptedUsd > 0.",
          "default": false
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic ranking order for returned Securities Lending CUSIP records (null values sort last).",
          "enum": [
            "OP_DATE_DESC",
            "ACCEPTED_DESC",
            "RATE_DESC",
            "SOMA_DESC"
          ],
          "default": "OP_DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized NY Fed Securities Lending CUSIP records to push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_15f12b_foreign_exits",
    "slug": "sec-15f12b-foreign-exits",
    "title": "SEC Form 15F Foreign Issuer Delistings & Exits API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 15F-12B, 15F-12G, and 15F-15D foreign private issuer delisting and reporting termination filings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, foreign location, file number, and cover summary. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Form 15F filing scope: 'ALL_15F' (15F-12B, 15F-12G, 15F-15D & /A amendments), '15F_12B' (Section 12(b) US exchange delistings), '15F_12G' (Section 12(g) deregistrations), or '15F_15D' (Section 15(d) reporting suspensions).",
          "enum": [
            "ALL_15F",
            "15F_12B",
            "15F_12G",
            "15F_15D"
          ],
          "default": "ALL_15F"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'Rule 12h-6', 'American Depositary Shares', 'ADR', 'merger', or a company name. Leave empty for all recent Form 15F filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 15F records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mspd_cusips",
    "slug": "treasury-mspd-cusips",
    "title": "US Treasury MSPD CUSIPs & Outstanding Securities API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 3) CUSIP securities with coupon rate, yield, issue/maturity dates, and issued, inflation-adjusted, redeemed, and outstanding dollar amounts ($M USD) via the official Fiscal Data API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "securityClass": {
          "type": "string",
          "description": "Filter US Treasury MSPD Table 3 marketable issues by security class: 'ALL' returns all CUSIP classes, or select 'Bills' (Bills Maturity Value), 'Notes', 'Bonds', 'TIPS' (Inflation-Protected Securities), or 'FRN' (Floating Rate Notes).",
          "enum": [
            "ALL",
            "Bills",
            "Notes",
            "Bonds",
            "TIPS",
            "FRN"
          ],
          "default": "ALL"
        },
        "cusipFilter": {
          "type": "string",
          "description": "Optional exact 9-character CUSIP (e.g., '912828ZQ6') or case-insensitive substring match against security_class2_desc / CUSIP (e.g., '912810' or '912797').",
          "default": ""
        },
        "minOutstandingMil": {
          "type": "number",
          "description": "Minimum outstanding dollar amount in millions of USD (0 to 100,000,000), filtered client-side using exact Decimal arithmetic. Values > 0 exclude reopened tranches with null outstanding_amt.",
          "minimum": 0,
          "maximum": 100000000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic ranking order: 'DATE_DESC' (newest record date and MSPD line order), 'OUTSTANDING_DESC' (newest date then largest outstandingMilUsd first), or 'RATE_DESC' (newest date then highest interestRatePct first).",
          "enum": [
            "DATE_DESC",
            "OUTSTANDING_DESC",
            "RATE_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MSPD Table 3 CUSIP security records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "fdic_bank_demographics",
    "slug": "fdic-bank-demographics",
    "title": "FDIC Bank Demographics & Office Network API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract historical and current US bank branch demographics, CBSA metro markets, FDIC supervisory territories, field offices, and total office counts from the official FDIC BankFind Suite Demographics API (1.66M+ bank-quarter snapshots). ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "reportDate": {
          "type": "string",
          "description": "Call Report date (REPDTE) in YYYYMMDD format (e.g., '20250630') or YYYY-MM-DD. Leave blank ('') to query across all historical periods / latest snapshots.",
          "default": "20250630"
        },
        "territoryFilter": {
          "type": "string",
          "description": "Optional FDIC supervisory territory code (FDICTERR, e.g., 'WIS', 'DAL', 'ILL', 'KYO', 'SFO'). Leave blank to include all FDIC territories.",
          "default": ""
        },
        "cbsaSearch": {
          "type": "string",
          "description": "Optional case-insensitive substring match against CBSA market name (CBSANAME) or FDIC field office (FLDOFDCA), e.g., 'Chicago', 'Dallas', 'Columbus'.",
          "default": ""
        },
        "minOffices": {
          "type": "integer",
          "description": "Minimum number of total bank offices (OFFTOT, 0 to 50,000). Defaults to 0 to include all institutions.",
          "minimum": 0,
          "maximum": 50000,
          "default": 0
        },
        "sortBy": {
          "type": "string",
          "description": "Order in which FDIC demographic snapshots are retrieved and pushed to the dataset.",
          "enum": [
            "OFFICES_DESC",
            "DATE_DESC",
            "CERT_ASC"
          ],
          "default": "OFFICES_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDIC bank demographic records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_posasr_shelf_amendments",
    "slug": "sec-posasr-shelf-amendments",
    "title": "SEC Form POSASR Shelf Amendments API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form POSASR WKSI automatic shelf registration amendments via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filing entities, SIC, file numbers, and cover summary excerpts. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'deregister', 'guarantor', 'selling stockholders', or a company/ticker name. Leave empty for all recent Form POSASR filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form POSASR shelf amendment records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "defillama_lsd_staking",
    "slug": "defillama-lsd-staking",
    "title": "DefiLlama LSD Staking Rates & ETH Peg API",
    "category": "Web3 & Social",
    "pricePerItemUsd": 0.002,
    "description": "Extract live Ethereum liquid staking derivative (LSD) expected vs. market exchange rates, ETH peg deviation spreads (%), protocol fees, and mechanism types directly from the official DefiLlama Yields LSD API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mechanismType": {
          "type": "string",
          "description": "Filter LSD tokens by staking reward mechanism ('ALL', 'accruing' for exchange-rate appreciating tokens like rETH/cbETH, or 'rebase' for balance-rebasing tokens like stETH).",
          "enum": [
            "ALL",
            "accruing",
            "rebase"
          ],
          "default": "ALL"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matching protocol name, token symbol, or ERC-20 contract address (e.g., 'Lido', 'rETH', 'cbETH', '0xae7ab9').",
          "default": ""
        },
        "maxAbsPegPct": {
          "type": "number",
          "description": "Maximum allowed absolute ETH peg spread percentage (0 to 100). When set below 100, keeps only LSD tokens with a finite ethPegSpreadPct satisfying abs(ethPegSpreadPct) <= maxAbsPegPct. Set to 100 to disable peg filtering.",
          "minimum": 0,
          "maximum": 100,
          "default": 100
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic ranking order applied before slicing maxRecords (null numeric values sort last).",
          "enum": [
            "PEG_CLOSEST",
            "DEPEG_LARGEST",
            "FEE_ASC",
            "SYMBOL_ASC"
          ],
          "default": "PEG_CLOSEST"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized DefiLlama LSD rate records to push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_abs15g_securitizations",
    "slug": "sec-abs15g-securitizations",
    "title": "SEC Form ABS-15G Securitizations & ABS API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form ABS-15G asset-backed securitizer filings (Rule 15Ga-1 repurchase demands & Rule 15Ga-2 due diligence) via the official SEC EDGAR EFTS API and Archives HTML/XML, with CIK, co-filing entities, SIC, file number, and item summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'CMBS', 'CLO', 'Rule 15Ga-2', 'auto', or 'repurchase'. Leave empty for all recent Form ABS-15G filings.",
          "default": ""
        },
        "issuerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names.",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 500,000 bytes of each filing's primary SEC Archives HTML/XML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form ABS-15G records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mspd_debt_limit",
    "slug": "treasury-mspd-debt-limit",
    "title": "US Treasury MSPD Statutory Debt Limit API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 2) Statutory Debt Limit, Total Public Debt Subject to Limit, and remaining debt limit headroom via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort order for extracted debt limit records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest totalMilUsd amount first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TOTAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "categoryFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against debtLimitDesc, class1Desc, and class2Desc (e.g., 'Statutory Debt Limit', 'Balance', 'Public Debt Outstanding', 'Unamortized Discount', 'Other Debt'). Leave blank for all rows.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Mapped server-side to record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized Treasury MSPD Table 2 debt limit records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_424b1_prospectuses",
    "slug": "sec-424b1-prospectuses",
    "title": "SEC Form 424B1 Prospectuses & Offerings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 424B1 prospectuses, IPOs, and securities offerings via the official SEC EDGAR EFTS API and Archives HTML, with CIK, tickers, co-filers, SIC, file numbers, and prospectus cover summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'underwriters', 'initial public offering', 'common stock', or a security keyword. Leave empty for all recent Form 424B1 prospectuses.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and cover-page fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 424B1 prospectus records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_f8_f80_canadian_ma",
    "slug": "sec-f8-f80-canadian-ma",
    "title": "SEC Form F-8/F-9/F-80 Canadian M&A API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form F-8, F-9, and F-80 Canadian MJDS cross-border M&A, exchange offer, amalgamation, and arrangement filings via official SEC EDGAR EFTS & Archives with CIK, tickers, co-filers, file number, filing URL, and HTML cover summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Canadian MJDS form scope: 'ALL_CANADIAN_MJDS' (F-8, F-9, and F-80 including amendments), 'F_8' (Form F-8 & F-8/A exchange offers and business combinations), 'F_9' (Form F-9 & F-9/A historical investment-grade debt/preferred offerings), or 'F_80' (Form F-80 & F-80/A rights/exchange offers and business combinations).",
          "enum": [
            "ALL_CANADIAN_MJDS",
            "F_8",
            "F_9",
            "F_80"
          ],
          "default": "ALL_CANADIAN_MJDS"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text SEC EFTS query (e.g., 'amalgamation', 'arrangement', 'exchange offer', or issuer name). Leave empty to stream all matching Canadian MJDS filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (including stock tickers such as 'CURLF', 'BCE', 'SU', or 'CM').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "5y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback, PDF/binary safe) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form F-8/F-9/F-80 records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_13fnt_institutional_notices",
    "slug": "sec-13fnt-institutional-notices",
    "title": "SEC Form 13F-NT Institutional Notices API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 13F-NT and 13F-NT/A institutional manager notice filings via official SEC EDGAR EFTS and Archives XML/HTML, including CIK, manager name, co-filers, period of report, file number, filing URL, and parent manager/CRD cover summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EDGAR EFTS custom startdt and enddt parameters.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), e.g., 'BlackRock', 'Goldman', 'Capital', or 'Morgan Stanley'. Leave empty to stream all recent Form 13F-NT filings.",
          "default": ""
        },
        "managerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'Goldman Sachs', 'Brevan Howard').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 500 KB of each filing's primary SEC Archives XML/HTML cover document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (including parent manager CRD/name mentions, up to 450 chars) and backfill fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 13F-NT records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_sf1_sf3_securitizations",
    "slug": "sec-sf1-sf3-securitizations",
    "title": "SEC Form SF-1 & SF-3 Securitizations API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form SF-1 and SF-3 asset-backed securitization registration filings with CIK, co-filing issuing trusts & depositors, SIC, file numbers, filing URLs, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form SF filing scope: 'ALL_SF' (both Form SF-1/SF-1/A and Form SF-3/SF-3/A filings), 'SF_1' (Form SF-1 & SF-1/A standalone offerings), or 'SF_3' (Form SF-3 & SF-3/A shelf registrations).",
          "enum": [
            "ALL_SF",
            "SF_1",
            "SF_3"
          ],
          "default": "ALL_SF"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'receivables', 'auto', 'equipment', 'credit card', or 'mortgage'. Leave empty for all recent Form SF-1/SF-3 filings.",
          "default": ""
        },
        "issuerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against primary companyName, coFilingEntities (issuing trusts/SPVs), and EFTS display_names.",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form SF-1/SF-3 records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_424b8_abs_prospectuses",
    "slug": "sec-424b8-abs-prospectuses",
    "title": "SEC Form 424B8 & 424H ABS Prospectuses API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 424B8 and 424H asset-backed securities (ABS) and structured note prospectuses via the official SEC EDGAR EFTS API and Archives HTML, with CIK, co-filing issuing trusts, SIC codes, registration file numbers, and cover summary excerpts. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Select which SEC Rule 424 ABS / structured prospectus forms to query via EDGAR EFTS: all Form 424B8 and 424H filings ('ALL_424B8_424H'), Form 424B8 only ('424B8'), or Form 424H preliminary ABS prospectuses only ('424H').",
          "enum": [
            "ALL_424B8_424H",
            "424B8",
            "424H"
          ],
          "default": "ALL_424B8_424H"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'receivables', 'auto loan', 'mortgages', 'notes', or a trust/collateral keyword. Leave empty for all recent Form 424B8/424H filings.",
          "default": ""
        },
        "issuerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities (issuing trusts/co-registrants), and EFTS display_names.",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 424B8/424H prospectus records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_485bxt_etf_delays",
    "slug": "sec-485bxt-etf-delays",
    "title": "SEC Form 485BXT ETF Delay Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 485BXT ETF and mutual fund effective-date delay amendments from official SEC EDGAR EFTS and Archives HTML, including CIK, fund trust, tickers, co-filers, file date, file number, explanatory delay excerpt, and filing URL. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom startdt and enddt parameters on SEC EDGAR EFTS ('30d', '90d', or '1y').",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'ETF', 'Bitcoin', 'iShares', 'Vanguard', or 'Trust'. Leave empty for all recent Form 485BXT filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, tickers, and EFTS display_names.",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 485BXT delay filing records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_summary",
    "slug": "treasury-mts-summary",
    "title": "US Treasury MTS Table 9 Summary Receipts & Outlays API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract monthly US federal receipts by source, outlays by budget function, and FYTD YoY growth from the official US Treasury Fiscal Data Monthly Treasury Statement (MTS Table 9) REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "excludeHeaderRows": {
          "type": "boolean",
          "description": "When enabled, skips section header rows where all three dollar columns (currentMonthUsd, currentFytdUsd, priorFytdUsd) are null ('null'). Disable to include section headers such as 'Receipts' and 'Net Outlays'.",
          "default": true
        },
        "categoryFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Individual Income Taxes', 'National Defense', 'Social Security', 'Net Interest', 'Total'). Leave blank for all categories.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
          "default": ""
        },
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,src_line_nbr), 'DATE_ASC' (record_date,src_line_nbr), or 'FYTD_DESC' (-current_fytd_rcpt_outly_amt).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "FYTD_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 9 summary records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "epa_ghg_emissions_facilities",
    "slug": "epa-ghg-emissions-facilities",
    "title": "US EPA GHG Emissions Facilities (GHGRP) API",
    "category": "Compliance & GovTech",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US EPA Greenhouse Gas Reporting Program (GHGRP) industrial facility records with parent companies, NAICS codes, reporting subparts, industry types, CEMS usage, CO2 capture flags, coordinates, and FRS IDs from the official US EPA Envirofacts REST API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "year": {
          "type": "integer",
          "description": "GHGRP reporting year (2010 to 2030). Defaults to 2023. Programmatic callers can pass 0 to omit the /YEAR/ path filter.",
          "minimum": 2010,
          "maximum": 2030,
          "default": 2023
        },
        "state": {
          "type": "string",
          "description": "Optional 2-letter ASCII US state code (e.g., 'TX', 'LA', 'CA'). Leave blank to query facilities nationwide.",
          "default": ""
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched across facilityName, parentCompany, city, reportedIndustryTypes, and naicsCode (e.g., 'REFINERY', 'EXXON', 'HOUSTON').",
          "default": ""
        },
        "naicsPrefix": {
          "type": "string",
          "description": "Optional ASCII digit prefix filter on naicsCode (e.g., '2211' for electric power generation, '325' for chemical manufacturing, '324110' for petroleum refineries).",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized EPA GHGRP facility records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "usgs_monitoring_locations",
    "slug": "usgs-monitoring-locations",
    "title": "USGS Water Monitoring Locations & Gauge Directory API",
    "category": "Compliance & GovTech",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Geological Survey (USGS) water monitoring locations, streams, groundwater wells, lakes, springs, estuaries, agency codes, HUC codes, altitudes, drainage areas, and aquifer metadata via the official USGS Water Data OGC API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "siteTypeCode": {
          "type": "string",
          "description": "Filter monitoring locations by USGS hydrologic site type code ('ALL' for all site types, 'ST' for Stream, 'GW' for Groundwater, 'LK' for Lake, 'SP' for Spring, or 'ES' for Estuary).",
          "enum": [
            "ALL",
            "ST",
            "GW",
            "LK",
            "SP",
            "ES"
          ],
          "default": "ALL"
        },
        "stateName": {
          "type": "string",
          "description": "Optional full US state or territory name (e.g., 'California', 'Texas', 'Florida', 'Rhode Island'). Leave blank to search across all states.",
          "default": ""
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against monitoring location name, county name, agency name, and location ID (e.g., 'Sacramento', 'Travis County', 'USGS-11447650').",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized USGS monitoring location records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_497vpi_annuity_prospectuses",
    "slug": "sec-497vpi-annuity-prospectuses",
    "title": "SEC Form 497VPI/VPU Annuity & Life Prospectuses API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 497VPI initial and 497VPU updating summary prospectuses for variable annuities, RILAs, and variable life insurance with accession numbers, CIKs, insurers, file numbers, dates, and streamed HTML excerpts via SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "SEC Form 497VP* filing scope: 'ALL_VPI_VPU' (both 497VPI initial and 497VPU updating summary prospectuses), '497VPI' (Initial Summary Prospectus only), or '497VPU' (Updating Summary Prospectus only).",
          "enum": [
            "ALL_VPI_VPU",
            "497VPI",
            "497VPU"
          ],
          "default": "ALL_VPI_VPU"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional SEC EDGAR full-text query passed via EFTS q parameter (e.g., 'Annuity', 'Life', 'Indexed', 'RILA'). Leave blank to stream all recent Form 497VPI/497VPU filings.",
          "default": ""
        },
        "insurerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against parsed companyName and EFTS display_names (e.g., 'MassMutual', 'Prudential', 'Pruco', 'NYLIAC', 'Pacific Life').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each primary SEC Archives Form 497VPI/497VPU document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 497VPI/497VPU summary prospectus records to push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_cash_flows",
    "slug": "treasury-dts-cash-flows",
    "title": "US Treasury DTS Daily Cash Flows API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table II) Deposits and Withdrawals of Operating Cash records across the Treasury General Account (TGA), tax receipts, federal agency outlays, and public debt cash flows via the official Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "transactionType": {
          "type": "string",
          "description": "Filter DTS Table II rows by transaction type: 'ALL' (both deposits and withdrawals), 'Deposits' (cash inflows), or 'Withdrawals' (cash outflows).",
          "enum": [
            "ALL",
            "Deposits",
            "Withdrawals"
          ],
          "default": "ALL"
        },
        "categoryFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against transactionCategory (transaction_catg) and transactionSubDesc (transaction_catg_desc), e.g., 'Taxes', 'Customs', 'Social Security', 'Public Debt', or 'USDA'. Leave blank for all categories.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Leave blank for no lower date bound.",
          "default": ""
        },
        "sortBy": {
          "type": "string",
          "description": "Sort order for returned cash flow records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), 'TODAY_DESC' (largest daily todayMilUsd first via Decimal), or 'FYTD_DESC' (largest fiscal-year-to-date fytdMilUsd first via Decimal).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TODAY_DESC",
            "FYTD_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS cash flow records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mspd_strips",
    "slug": "treasury-mspd-strips",
    "title": "US Treasury MSPD STRIPS Holdings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 5) STRIPS holdings, stripped/unstripped balances, reconstituted amounts, and stripped share percentages per CUSIP via the official Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Result sort order: 'DATE_DESC' (newest record_date first), 'STRIPPED_DESC' (largest portion_stripped_amt first), or 'SHARE_DESC' (highest computed strippedSharePct first).",
          "enum": [
            "DATE_DESC",
            "STRIPPED_DESC",
            "SHARE_DESC"
          ],
          "default": "DATE_DESC"
        },
        "securityClassFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_class1_desc (e.g., 'Notes', 'Bonds', 'TIPS', 'Inflation-Protected'). Leave blank for all security classes.",
          "default": ""
        },
        "cusipFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against either the stripped CUSIP (stripsCusip) or underlying Treasury CUSIP (underlyingCusip, e.g., '912821NT8', '91282CJP7', '912803'). Leave blank for all CUSIPs.",
          "default": ""
        },
        "minStrippedAmt": {
          "type": "number",
          "description": "Minimum portion_stripped_amt (in thousands of USD as reported by Treasury MSPD Table 5) required to include a record (0 to 100,000,000,000).",
          "minimum": 0,
          "maximum": 100000000000,
          "default": 0
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized Treasury MSPD Table 5 STRIPS records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "fdic_bank_industry_summary",
    "slug": "fdic-bank-industry-summary",
    "title": "FDIC Bank Industry Historical Summary API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US state, territory, and national banking industry aggregate balance sheet and income statistics (assets, deposits, equity, net loans, loan loss reserves, net income, securities, and headcount) directly from the official FDIC BankFind Suite Summary API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "yearFilter": {
          "type": "integer",
          "description": "4-digit reporting year (YEAR, 1934 to 2030) to filter aggregate statistics. Defaults to 2025. Set to 0 to omit the year filter and pull across latest available years.",
          "minimum": 0,
          "maximum": 2030,
          "default": 2025
        },
        "charterType": {
          "type": "string",
          "description": "Filter by FDIC institution charter category: 'ALL' (Commercial Banks and Savings Institutions), 'CB' (Commercial Banks), or 'SI' (Savings Institutions).",
          "enum": [
            "ALL",
            "CB",
            "SI"
          ],
          "default": "ALL"
        },
        "stateCode": {
          "type": "string",
          "description": "Optional 2-letter uppercase US state or territory postal code (PSTALP, e.g., 'TX', 'CA', 'NY', 'US'). Leave blank to include all jurisdictions.",
          "default": ""
        },
        "stateNameQuery": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against stateName and stateCode (e.g., 'California', 'New York', 'All States', 'U.S. States'). Leave blank for all jurisdictions.",
          "default": ""
        },
        "sortBy": {
          "type": "string",
          "description": "Server-side FDIC API sort order: 'YEAR_DESC' (newest year first), 'STATE_ASC' (alphabetical by state name), or 'ASSETS_DESC' (largest total assets first).",
          "enum": [
            "YEAR_DESC",
            "STATE_ASC",
            "ASSETS_DESC"
          ],
          "default": "YEAR_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized FDIC industry summary records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n23c_interval_funds",
    "slug": "sec-n23c-interval-funds",
    "title": "SEC Form N-23C Interval Funds & Repurchase API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-23C (N-23C3A, N-23C3B, N-23C-2) interval fund repurchase offers and closed-end redemption notices with CIK, company name, co-filers, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form N-23C scope: 'ALL_N23C' (N-23C3A, N-23C3B, and N-23C-2 filings including amendments), 'N_23C3A' (Form N-23c-3 periodic repurchase offers), 'N_23C3B' (Form N-23c-3 discretionary repurchase offers), or 'N_23C_2' (Rule 23c-2 notices of intention to redeem securities).",
          "enum": [
            "ALL_N23C",
            "N_23C3A",
            "N_23C3B",
            "N_23C_2"
          ],
          "default": "ALL_N23C"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'repurchase', 'interval', 'tender', 'credit', or advisor name). Leave empty to stream all recent Form N-23C filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Clarion', 'Goldman Sachs', 'CION Ares', 'BlackRock').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and the Investment Company Act fileNumber (e.g., '811-*' or '814-*') with EFTS file_num fallback.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-23C records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_40app_exemptive_relief",
    "slug": "sec-40app-exemptive-relief",
    "title": "SEC Form 40-APP Exemptive Relief API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 40-APP and 40-APP/A Investment Company Act exemptive relief applications with CIK, applicant name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form 40-APP filing scope: 'ALL_40APP' (both initial 40-APP and amended 40-APP/A applications), 'INITIAL_40APP' (initial Form 40-APP applications only), or 'AMENDED_40APPA' (Form 40-APP/A amendments only).",
          "enum": [
            "ALL_40APP",
            "INITIAL_40APP",
            "AMENDED_40APPA"
          ],
          "default": "ALL_40APP"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'co-investment', 'ETF', 'multi-class', 'BlackRock'). Leave empty to stream all recent Form 40-APP filings.",
          "default": ""
        },
        "applicantFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'ProShare', 'VistaShares', 'Manager Directed').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 40-APP records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_public_debt_ops",
    "slug": "treasury-dts-public-debt-ops",
    "title": "US Treasury DTS Public Debt Operations API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table IIIA) Public Debt Transactions across Issues and Redemptions of Marketable and Nonmarketable securities (Bills, Notes, Bonds, TIPS, Savings, Government Account Series) via the official Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "transactionType": {
          "type": "string",
          "description": "Filter DTS Table IIIA public debt operations by transaction direction: 'ALL' (both Issues and Redemptions), 'Issues' (public debt issued), or 'Redemptions' (public debt redeemed).",
          "enum": [
            "ALL",
            "Issues",
            "Redemptions"
          ],
          "default": "ALL"
        },
        "securityMarket": {
          "type": "string",
          "description": "Filter DTS Table IIIA operations by marketability: 'ALL' (Marketable & Nonmarketable), 'Marketable' (Bills, Notes, Bonds, TIPS), or 'Nonmarketable' (Government Account Series, Savings, SLGS).",
          "enum": [
            "ALL",
            "Marketable",
            "Nonmarketable"
          ],
          "default": "ALL"
        },
        "securityTypeFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against securityType and securityTypeDesc (e.g., 'Bills', 'Notes', 'Bonds', 'Regular Series', 'Cash Management', 'Inflation-Protected', 'Government Account'). Leave blank for all security types.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TODAY_DESC' (largest transaction_today_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TODAY_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Public Debt Transactions records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "bis_central_bank_fx",
    "slug": "bis-central-bank-fx",
    "title": "BIS Central Bank Foreign Exchange Rates API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract official Bank for International Settlements (BIS) WS_XRU central bank exchange rates against USD (Daily, Monthly, Quarterly) across global currencies and jurisdictions via the zero-auth BIS SDMX REST API v2. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "frequency": {
          "type": "string",
          "description": "BIS WS_XRU reporting frequency: Daily ('D'), Monthly ('M'), or Quarterly ('Q') period averages against USD.",
          "enum": [
            "D",
            "M",
            "Q"
          ],
          "default": "D"
        },
        "currencyFilter": {
          "type": "string",
          "description": "Optional case-insensitive currency code or name filter matched against BIS CURRENCY or TITLE (e.g., 'EUR', 'JPY', 'MXN', 'GBP', 'Swiss franc'). Leave empty for all currencies.",
          "default": ""
        },
        "countryCode": {
          "type": "string",
          "description": "Optional 2-letter BIS REF_AREA code (e.g., 'JP', 'GB', 'CH', 'MX', 'XM'). Leave empty for all reporting jurisdictions.",
          "default": ""
        },
        "lastNObservations": {
          "type": "integer",
          "description": "Number of most recent observations to request per BIS exchange rate series (1 to 30).",
          "minimum": 1,
          "maximum": 30,
          "default": 2
        },
        "sortBy": {
          "type": "string",
          "description": "Sort extracted BIS FX records by latest observation period, currency code alphabetically, or exchange rate per USD descending.",
          "enum": [
            "DATE_DESC",
            "CURRENCY_ASC",
            "RATE_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized BIS central bank FX records to push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_pos462b_upsize_offerings",
    "slug": "sec-pos462b-upsize-offerings",
    "title": "SEC Rule 462(b) Upsize Offerings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Rule 462(b) upsize offering filings (Form S-1MEF, S-3MEF, F-3MEF) with CIK, tickers, co-filing entities, SIC, file number, filing URL, and streamed Explanatory Note / cover HTML summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Rule 462(b) upsize registration form scope: 'ALL_462B' (S-1MEF, S-3MEF, and F-3MEF), 'S_1MEF' (Form S-1MEF only), 'S_3MEF' (Form S-3MEF only), or 'F_3MEF' (Form F-3MEF only).",
          "enum": [
            "ALL_462B",
            "S_1MEF",
            "S_3MEF",
            "F_3MEF"
          ],
          "default": "ALL_462B"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), e.g., '462(b)', 'offering', 'underwriter', or 'selling stockholders'. Leave empty to stream all recent Rule 462(b) upsize filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Rule 462(b) upsize filing records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_40_17f2_custody_audits",
    "slug": "sec-40-17f2-custody-audits",
    "title": "SEC 40-17F2 Custody Audits & 40-17G Bonds API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 40-17F2 surprise custody audit certificates and Form 40-17G fidelity bond filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Filing scope: 'ALL_CUSTODY_BOND' (both Form 40-17F2 custody audits and Form 40-17G fidelity bonds), 'FORM_40_17F2' (Rule 17f-2 surprise custody verification certificates only), or 'FORM_40_17G' (Rule 17g-1 investment company fidelity bonds only).",
          "enum": [
            "ALL_CUSTODY_BOND",
            "FORM_40_17F2",
            "FORM_40_17G"
          ],
          "default": "ALL_CUSTODY_BOND"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'custodian', 'PricewaterhouseCoopers', 'Fidelity', 'JPMorgan'). Leave empty to stream all recent custody and fidelity bond filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Vanguard', 'JPMorgan', 'Russell', 'Deloitte').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/text document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber (PDF/binary attachments are skipped gracefully).",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 40-17F2 / 40-17G records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "nyfed_treasury_operations",
    "slug": "nyfed-treasury-operations",
    "title": "NY Fed Treasury Securities Operations & Auctions API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live Federal Reserve Bank of New York Treasury securities outright purchase and sale auction results by CUSIP, including operation dates, par accepted, weighted average and least favorable accepted prices, and auction totals. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "numAuctions": {
          "type": "integer",
          "description": "Number of most recent NY Fed Treasury operations to retrieve via /last/{numAuctions}.json (1 to 25).",
          "minimum": 1,
          "maximum": 25,
          "default": 5
        },
        "cusipFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against CUSIP or securityDescription (e.g., '912797XM4', '91282C', 'B 06/17/27', 'TII').",
          "default": ""
        },
        "acceptedOnly": {
          "type": "boolean",
          "description": "When enabled, emit only CUSIP records where parAcceptedUsd > 0.",
          "default": false
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic ranking order for returned Treasury operations CUSIP records (null values sort last).",
          "enum": [
            "OP_DATE_DESC",
            "ACCEPTED_DESC",
            "TOTAL_ACCEPTED_DESC"
          ],
          "default": "OP_DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized NY Fed Treasury operation CUSIP records to push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "ecb_euro_yield_curve",
    "slug": "ecb-euro-yield-curve",
    "title": "ECB Euro Area Yield Curve Spot Rates API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract official European Central Bank (ECB) daily euro area AAA government bond spot yield curves across 3M-30Y maturities (Svensson model) via the zero-auth ECB Data Portal SDMX API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "maturity": {
          "type": "string",
          "description": "Filter by ECB AAA sovereign yield curve spot rate maturity: 'ALL' queries all 10 standard tenors (3M through 30Y), or select a single maturity code.",
          "enum": [
            "ALL",
            "SR_3M",
            "SR_6M",
            "SR_1Y",
            "SR_2Y",
            "SR_3Y",
            "SR_5Y",
            "SR_7Y",
            "SR_10Y",
            "SR_20Y",
            "SR_30Y"
          ],
          "default": "ALL"
        },
        "lastNObservations": {
          "type": "integer",
          "description": "Number of most recent ECB business-day observations per maturity series to request from the ECB SDMX API (1 to 90).",
          "minimum": 1,
          "maximum": 90,
          "default": 5
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic sort order for returned yield curve observations: newest date first, oldest date first, or highest yield percentage first.",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "YIELD_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized ECB yield curve records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "ecb_estr_benchmark",
    "slug": "ecb-estr-benchmark",
    "title": "ECB ESTR Daily Benchmark, Volume & Percentile API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract official European Central Bank Euro Short-Term Rate (€STR) daily benchmarks—volume-weighted rate, 25th/75th rate percentiles, total EUR volume (millions), transaction count, active reporting banks, and top-5 bank share—via the zero-auth ECB SDMX API. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "lastNObservations": {
          "type": "integer",
          "description": "Number of most recent ECB €STR publication days to fetch from the ECB Data Portal SDMX API (1 to 365).",
          "minimum": 1,
          "maximum": 365,
          "default": 30
        },
        "minRatePct": {
          "type": "number",
          "description": "Optional minimum volume-weighted €STR rate in percent per annum (-10 to 50). Keep at -10 to include all historical negative and positive rate regimes.",
          "minimum": -10,
          "maximum": 50,
          "default": -10
        },
        "sortBy": {
          "type": "string",
          "description": "Deterministic ranking order for returned daily €STR benchmark snapshots.",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "VOLUME_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized daily €STR benchmark records to push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_tax_refunds",
    "slug": "treasury-dts-tax-refunds",
    "title": "US Treasury DTS Income Tax Refunds Issued API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table V) Income Tax Refunds Issued records across Business and Individual checks, EFT refunds, and economic payments via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort order for returned tax refund records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TODAY_DESC' (largest daily todayMilUsd first via Decimal).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TODAY_DESC"
          ],
          "default": "DATE_DESC"
        },
        "refundTypeFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against taxRefundType (tax_refund_type) and taxRefundSubDesc (tax_refund_type_desc), e.g., 'Individual', 'Business', 'EFT', 'Checks', or 'Economic Impact'. Leave blank for all refund types.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Income Tax Refunds Issued records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_mai_muni_reps",
    "slug": "sec-mai-muni-reps",
    "title": "SEC Form MA-I Municipal Advisor Reps API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form MA-I and MA-I/A municipal advisor natural-person representative filings with CIK, advisory firm name, co-filing entities, file number, business location, filing URL, and streamed XML/HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form MA-I filing scope: 'ALL_MAI' (both initial MA-I and amended MA-I/A filings), 'INITIAL_MAI' (initial Form MA-I filings only), or 'AMENDED_MAIA' (Form MA-I/A amendments only).",
          "enum": [
            "ALL_MAI",
            "INITIAL_MAI",
            "AMENDED_MAIA"
          ],
          "default": "ALL_MAI"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'PFM', 'Piper Sandler', 'Raymond James', 'Stifel', or representative name). Leave empty to stream all recent Form MA-I filings.",
          "default": ""
        },
        "firmFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'PFM', 'Piper Sandler', 'Raymond James', 'Stifel').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 500 KB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form MA-I records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_n8b2_uit_registrations",
    "slug": "sec-n8b2-uit-registrations",
    "title": "SEC Form N-8B-2 UIT Registrations API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-8B-2 and N-8B-2/A Unit Investment Trust (UIT) registration statements with CIK, trust name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "5y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query passed as 'q' when non-empty (e.g., 'Trust', 'Series', 'Units', or 'Sponsors'). Leave empty to stream all Form N-8B-2 filings.",
          "default": ""
        },
        "sponsorFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Advisors Disciplined', 'Smart Trust', 'FTP Series', 'Strategas').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML/text document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback, PDF/binary safe) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-8B-2 UIT records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_t3_trust_indentures",
    "slug": "sec-t3-trust-indentures",
    "title": "SEC Form T-3 Trust Indentures & Restructuring API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form T-3 and T-3/A Trust Indenture Act qualification applications for debt restructurings, exchange offers, Chapter 11 plans, and convertible notes with CIK, co-filing guarantors, SIC, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EDGAR EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'Senior Notes', 'exchange offer', 'Chapter 11', 'Trustee', or 'convertible'. Leave empty to retrieve all recent Form T-3 filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form T-3 records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_253g_rega_supplements",
    "slug": "sec-253g-rega-supplements",
    "title": "SEC Form 253G Reg A Supplements API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 253G1 and 253G2 Regulation A offering circulars and supplements with CIK, issuer name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Regulation A supplement scope: 'ALL_253G' (both Form 253G1 and Form 253G2 filings), 'FORM_253G1' (Rule 253(g)(1) filings only), or 'FORM_253G2' (Rule 253(g)(2) filings only).",
          "enum": [
            "ALL_253G",
            "FORM_253G1",
            "FORM_253G2"
          ],
          "default": "ALL_253G"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Tier 2', 'Series', 'real estate', 'Series A', 'minimum investment'). Leave empty to stream all recent Form 253G filings.",
          "default": ""
        },
        "issuerFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Arrived', 'Masterworks', 'Bequest', 'Greene').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback Regulation A fileNumber if missing from EFTS metadata.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 253G records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_financing",
    "slug": "treasury-mts-financing",
    "title": "US Treasury MTS Table 6 Means of Financing API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement Table 6 (Means of Financing of Deficit or Disposition of Surplus) records across borrowing from the public, Treasury operating cash, SDR holdings, and debt financing via the official Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "excludeHeaderRows": {
          "type": "boolean",
          "description": "When enabled, skips section header rows where all three dollar columns (currentMonthNetUsd, fytdNetUsd, priorFytdNetUsd) are null ('null'). Disable to include section headers such as 'Liability Accounts:' and 'Borrowing from the Public:'.",
          "default": true
        },
        "categoryFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classificationDesc (e.g., 'Debt Held by the Public', 'Intragovernmental Holdings', 'Federal Reserve Account', 'Special Drawing Rights', 'Deposit Funds', 'Total'). Leave blank for all categories.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive lower bound on record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Leave blank for no lower date bound.",
          "default": ""
        },
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (-record_date,src_line_nbr), 'DATE_ASC' (record_date,src_line_nbr), or 'FYTD_DESC' (-fytd_net_txn_amt,-record_date,src_line_nbr).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "FYTD_DESC"
          ],
          "default": "DATE_DESC"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 6 Means of Financing records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_s3d_drip_plans",
    "slug": "sec-s3d-drip-plans",
    "title": "SEC Form S-3D & S-3DPOS DRIP Plans API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form S-3D and S-3DPOS dividend reinvestment and direct stock purchase plan filings with CIK, company name, primaryTicker, tickers, SIC, file number, co-filing entities, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form S-3D filing scope: 'ALL_S3D' (both Form S-3D and S-3DPOS filings), 'S_3D' (initial Form S-3D DRIP registrations only), or 'S_3DPOS' (Form S-3DPOS post-effective amendments only).",
          "enum": [
            "ALL_S3D",
            "S_3D",
            "S_3DPOS"
          ],
          "default": "ALL_S3D"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'dividend reinvestment', 'direct stock purchase', 'Computershare', or issuer name). Leave empty to stream all recent Form S-3D/S-3DPOS filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Energy Transfer', 'LXP', 'Carnival', 'Bank').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form S-3D/S-3DPOS records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_tax_deposits",
    "slug": "treasury-dts-tax-deposits",
    "title": "US Treasury DTS Federal Tax Deposits API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table IV) Federal Tax Deposits records across Withheld Income, Individual, Corporate, Excise, Railroad, and Cash deposits via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Sort order for returned tax deposit records: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), 'TODAY_DESC' (largest daily todayMilUsd first via Decimal), or 'FYTD_DESC' (largest fiscal-year-to-date fytdMilUsd first via Decimal).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TODAY_DESC",
            "FYTD_DESC"
          ],
          "default": "DATE_DESC"
        },
        "depositTypeFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against taxDepositType (tax_deposit_type) and taxDepositSubDesc (tax_deposit_type_desc), e.g., 'Withheld', 'Corporation', 'Individual', 'Railroad', 'Excise', or 'Through Depositaries'. Leave blank for all deposit types.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2023-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Federal Tax Deposits records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mspd_debt_held_public",
    "slug": "treasury-mspd-debt-held-public",
    "title": "US Treasury MSPD Debt Held by Public API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Statement of the Public Debt (MSPD Table 4 — Historical Comparison) data across Debt Held by the Public, Intragovernmental Holdings, and Total Public Debt Outstanding with YoY % change via Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'CURRENT_DESC' (largest curr_mth_mil_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CURRENT_DESC"
          ],
          "default": "DATE_DESC"
        },
        "securityClassFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Public', 'Debt Held by the Public', 'Intragovernmental', 'Total'). Leave blank for all classes.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2024-01-01'). Mapped server-side to record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized Treasury MSPD Table 4 records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_form5_annual_insiders",
    "slug": "sec-form5-annual-insiders",
    "title": "SEC Form 5 Annual Insider Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 5 and 5/A annual insider beneficial ownership filings with issuer ticker, reporting owner roles, officer title, transaction codes, derivative counts, total shares transacted, and raw XML URLs via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form 5 filing scope: 'ALL_FORM5' (both Form 5 and amended Form 5/A filings), 'INITIAL_5' (Form 5 filings only), or 'AMENDED_5A' (Form 5/A amendments only).",
          "enum": [
            "ALL_FORM5",
            "INITIAL_5",
            "AMENDED_5A"
          ],
          "default": "ALL_FORM5"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'gift', 'director', 'trust', 'officer', or 'stock'). Leave empty to stream all recent Form 5 filings.",
          "default": ""
        },
        "tickerOrCompany": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against issuerTicker, issuerName, and EFTS display_names (e.g., 'AMAT', 'Applied Materials', 'Cohen', or 'GLQ').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 5 insider records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_424b7_resale_prospectuses",
    "slug": "sec-424b7-resale-prospectuses",
    "title": "SEC Form 424B7 Resale Prospectuses API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 424B7 selling-stockholder resale prospectuses with CIK, ticker symbols, co-filing entities, SIC, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text SEC EFTS query (e.g., 'selling stockholders', 'common stock', 'warrants', 'secondary'). Leave empty to stream all recent Form 424B7 filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, tickers, coFilingEntities, and EFTS display_names.",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback cover fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 424B7 resale prospectus records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_debt_limit",
    "slug": "treasury-dts-debt-limit",
    "title": "US Treasury DTS Debt Subject to Limit API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table III-C) Debt Subject to Limit balances across Debt Held by the Public, Intragovernmental Holdings, Unamortized Discount, and Statutory Debt Limit via the official Fiscal Data API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'CLOSE_BAL_DESC' (largest close_today_bal first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CLOSE_BAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "categoryFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against debtCategory and debtCategoryDesc (e.g., 'Statutory Debt Limit', 'Debt Held by the Public', 'Intragovernmental', 'Unamortized Discount', 'Guaranteed Debt'). Leave blank for all categories.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2026-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Table III-C Debt Subject to Limit records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_cash_investments",
    "slug": "treasury-dts-cash-investments",
    "title": "US Treasury DTS Cash Investments API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table III-B — Short-Term Cash Investments) deposits, withdrawals, and depositary Type A/B/C balances via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'TOTAL_DESC' (largest total_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TOTAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "transactionFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against transactionType and transactionDesc (e.g., 'Deposits', 'Withdrawals', 'Opening Balance', 'Closing Balance', 'Transfers to Depositaries', 'Repo Investment', 'Taxes Received'). Leave blank for all transactions.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2022-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Short-Term Cash Investments records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_budget_results",
    "slug": "treasury-mts-budget-results",
    "title": "US Treasury MTS Budget Results API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 2 — Summary of Budget and Off-Budget Results) across Receipts, Outlays, Surplus/Deficit, and Means of Financing via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Surplus', 'Receipts', 'Outlays', 'On-Budget', 'Off-Budget', 'Borrowing'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 2 budget results records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_delam_ipo_delays",
    "slug": "sec-delam-ipo-delays",
    "title": "SEC Form DEL AM IPO Delays API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form DEL AM (Rule 473 Delaying Amendment) IPO & registration delay filings with CIK, SIC code, company name, co-filing entities, business location, file number, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Rule 473', 'delaying amendment', 'registration statement', 'Form S-1', or 'Form F-1'). Leave empty to stream all recent Form DEL AM filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Tidal', 'Victory', 'iPower', 'Fossil').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and enrich fileNumber if omitted in EFTS metadata.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form DEL AM records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_18k_sovereign_debt",
    "slug": "sec-18k-sovereign-debt",
    "title": "SEC Form 18-K Sovereign Debt Filings API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 18-K and 18-K/A foreign government & sovereign debt annual reports and amendments with CIK, sovereign issuer name, co-filing entities, file number, location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "formFilter": {
          "type": "string",
          "description": "Form 18-K filing scope: 'ALL_18K' (both initial 18-K annual reports and 18-K/A amendments), 'INITIAL_18K' (initial Form 18-K filings only), or 'AMENDED_18KA' (Form 18-K/A amendments only).",
          "enum": [
            "ALL_18K",
            "INITIAL_18K",
            "AMENDED_18KA"
          ],
          "default": "ALL_18K"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Republic', 'Ministry', 'Kingdom', 'Export-Import', 'Bonds'). Leave empty to stream all recent Form 18-K sovereign filings.",
          "default": ""
        },
        "sovereignFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Canada', 'Manitoba', 'Turkey', 'Uruguay', 'European Investment Bank').",
          "default": ""
        },
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "3y"
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 18-K records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_497ad_fund_ads",
    "slug": "sec-497ad-fund-ads",
    "title": "SEC Form 497AD Fund Advertisements API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 497AD Rule 482 investment company & ETF advertisement filings with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'ETF', 'Closed-End', 'Distribution', 'Yield'). Leave empty to stream all recent Form 497AD filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'BlackRock', 'Fundrise', 'Prospect', 'Pearl Diver').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber (handling PDF/binary filings gracefully).",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 497AD records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_receipts_outlays",
    "slug": "treasury-mts-receipts-outlays",
    "title": "US Treasury MTS Receipts & Outlays API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 3 — Summary of Receipts and Outlays) across federal revenue, defense & social security outlays, and surplus/deficit via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Individual Income', 'Defense', 'Social Security', 'Surplus', 'Medicare', 'Customs'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 3 receipts and outlays records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_425_merger_communications",
    "slug": "sec-425-merger-communications",
    "title": "SEC Form 425 M&A Merger Communications API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Rule 425 M&A merger and business combination communications with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('7d', '30d', or '90d').",
          "enum": [
            "7d",
            "30d",
            "90d"
          ],
          "default": "30d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'merger', 'synergies', 'acquisition', 'exchange ratio'). Leave empty to retrieve all recent Rule 425 communications.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Zscaler', 'NuCube', 'NextEra', 'D').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 425 M&A communication records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_monthly_flow",
    "slug": "treasury-mts-monthly-flow",
    "title": "US Treasury MTS Monthly Flow API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 7 — Receipts and Outlays of the US Government by Month) across Oct-Sep monthly cash flows, individual/corporate tax receipts, and agency outlays via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr) or 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Individual Income', 'Defense', 'Surplus', 'Social Security'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 7 monthly flow records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_savings_bonds_pcs",
    "slug": "treasury-savings-bonds-pcs",
    "title": "US Treasury Savings Bonds PCS API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Savings Bonds Issues, Redemptions, and Maturities by Series (Piece Information by Series — savings_bonds_pcs) across Series E, EE, I, H, HH, and legacy series via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'PIECES_DESC' (largest total_pcs_cnt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "PIECES_DESC"
          ],
          "default": "DATE_DESC"
        },
        "seriesFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against series_cd (e.g., 'EE', 'I', 'E', 'HH', 'H'). Leave blank for all bond series.",
          "default": ""
        },
        "typeFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against type_cd (e.g., 'Issued', 'Redeemed', 'Outstanding', 'Matured'). Leave blank for all transaction types.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury Savings Bonds PCS records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_posex_exhibit_amendments",
    "slug": "sec-posex-exhibit-amendments",
    "title": "SEC Form POS EX Exhibit Amendments API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form POS EX post-effective exhibit-only amendments (Rule 462(d)) with CIK, company name, co-filing entities, SIC, business location, file number, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to custom SEC EDGAR EFTS startdt and enddt bounds.",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query ('q' parameter), such as 'Rule 462(d)', 'opinion', 'exhibit', or 'underwriting'. Leave empty to stream all recent Form POS EX filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against registrant companyName, coFilingEntities, and EFTS display_names (including stock tickers).",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (<= 5 req/sec, Semaphore(3), multi-CIK 404 fallback) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form POS EX records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_aw_amendment_withdrawals",
    "slug": "sec-aw-amendment-withdrawals",
    "title": "SEC Form AW Amendment Withdrawals API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form AW registration & amendment withdrawal requests with CIK, SIC, company name, co-filing entities, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'withdrawal', 'Rule 477', 'post-effective', 'amendment', or registration type). Leave empty to stream all recent Form AW filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Invesco', 'Prudential', 'Trust', 'ETF').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form AW withdrawal records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_title_xii_advances",
    "slug": "treasury-title-xii-advances",
    "title": "US Treasury Title XII Advances API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Title XII Advances to State Unemployment Funds (outstanding advance balances, interest rates, draws, and interest accrued/paid) via the official Fiscal Data REST API v2. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first), 'DATE_ASC' (oldest record_date first), or 'BALANCE_DESC' (highest outstanding advance balance first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "BALANCE_DESC"
          ],
          "default": "DATE_DESC"
        },
        "stateFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against state_nm (e.g., 'California', 'New York', 'Connecticut', 'Texas'). Leave blank for all states and territories.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury Title XII state unemployment advance records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_497j_fund_certifications",
    "slug": "sec-497j-fund-certifications",
    "title": "SEC Form 497J Fund Certifications API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 497J definitive prospectus & SAI certifications of no change with CIK, company name, co-filing entities, file number, business location, filing URL, and streamed HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "7d",
            "30d",
            "90d"
          ],
          "default": "30d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Rule 497(j)', 'ETF', 'Trust', 'Series'). Leave empty to stream all recent Form 497J filings.",
          "default": ""
        },
        "trustFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Tidal Trust', 'Guggenheim', 'UBS', 'Fidelity').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 497J records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_40_24b2_fund_literature",
    "slug": "sec-40-24b2-fund-literature",
    "title": "SEC Form 40-24B2 Fund Literature API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 40-24B2 investment company sales literature filings with CIK, fund name, co-filing entities, file number, business location, filing URL, and optional HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped to SEC EFTS custom startdt and enddt bounds.",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Fund', 'Portfolio', 'Trust', 'Sales'). Leave empty to stream all recent Form 40-24B2 filings.",
          "default": ""
        },
        "fundFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, and EFTS display_names (e.g., 'Northeast', 'AFL CIO', 'Sit', 'Paradigm').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document (handling PDF/binary filings gracefully) to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 40-24B2 records to extract and push to the dataset (1 to 500).",
          "minimum": 1,
          "maximum": 500,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_slgs_muni_securities",
    "slug": "treasury-slgs-muni-securities",
    "title": "US Treasury SLGS Municipal Securities API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury State and Local Government Series (SLGS) municipal arbitrage & escrow securities statistics across Time and Demand Deposits, Certificates of Indebtedness, Notes, and Bonds via the official Fiscal Data REST API v2. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'PRINCIPAL_DESC' (largest principal_outstanding_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "PRINCIPAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "securityTypeFilter": {
          "type": "string",
          "description": "Optional case-insensitive filter matched against security_type and security_type_desc, including SLGS category aliases (e.g., 'Time', 'Time Deposit', 'Demand', 'Demand Deposit', 'SLG Note', 'SLG Bond', 'SLG C of I', '90 Day C of I'). Leave blank for all security types.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury SLGS security statistics records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_ncsrs_semiannual_reports",
    "slug": "sec-ncsrs-semiannual-reports",
    "title": "SEC Form N-CSRS Semi-Annual Reports API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form N-CSRS mutual fund and ETF certified semi-annual shareholder reports with CIK, fund tickers, entity name, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('30d', '90d', or '1y').",
          "enum": [
            "30d",
            "90d",
            "1y"
          ],
          "default": "90d"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'Vanguard', 'Fidelity', 'iShares', 'bond'). Leave empty to retrieve all recent Form N-CSRS shareholder reports.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Vanguard', 'BlackRock', 'Nuveen', 'QQQX').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form N-CSRS semi-annual shareholder report records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_1sa_rega_semiannuals",
    "slug": "sec-1sa-rega-semiannuals",
    "title": "SEC Form 1-SA Reg A Semiannual Reports API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form 1-SA & 1-SA/A Regulation A Tier 2 semiannual financial reports with CIK, stock tickers, company name, co-filing entities, SIC code, file number, business location, filing URL, and HTML cover summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'real estate', 'revenue', 'offering', 'fund'). Leave empty to retrieve all recent Form 1-SA filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Arrived', 'Connect Invest', 'Greenfield').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form 1-SA Reg A semiannual financial report records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_securities_redemptions",
    "slug": "treasury-securities-redemptions",
    "title": "US Treasury Securities Redemptions API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US TreasuryDirect Electronic Securities Redemptions (counts and USD amounts across Marketable Bills, Notes, Bonds, TIPS, and Savings Bonds E, EE, and I) via the official US Treasury Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'AMOUNT_DESC' (largest securities_redeemed_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "AMOUNT_DESC"
          ],
          "default": "DATE_DESC"
        },
        "securityTypeFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_type_desc (e.g., 'Marketable', 'Non-marketable', 'Savings'). Leave blank for all security types.",
          "default": ""
        },
        "securityClassFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Bill', 'Note', 'Bond', 'TIPS', 'EE', 'I'). Leave blank for all security classes.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury Securities Redemptions records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_car_regcf_annuals",
    "slug": "sec-car-regcf-annuals",
    "title": "SEC Form C-AR Reg CF Annual Reports API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form C-AR Regulation Crowdfunding startup annual financial reports with CIK, company name, co-filing entities, SIC code, file number, business location, filing URL, and financial XML/HTML summaries via official SEC EDGAR EFTS & Archives. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('90d', '1y', or '3y').",
          "enum": [
            "90d",
            "1y",
            "3y"
          ],
          "default": "1y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'revenue', 'software', 'AI', 'biotech'). Leave empty to retrieve all recent Form C-AR annual reports.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names.",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form C-AR Regulation Crowdfunding annual report records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "sec_ta1_transfer_agents",
    "slug": "sec-ta1-transfer-agents",
    "title": "SEC Form TA-1 Transfer Agent Registrations API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.003,
    "description": "Extract live US SEC Form TA-1 & TA-1/A transfer agent registrations and amendments via official SEC EDGAR EFTS and Archives: CIK, company name, file number, business location, filing URL, and XML/HTML cover summaries. ($3.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "dateRange": {
          "type": "string",
          "description": "Lookback window relative to today (UTC) mapped cleanly to SEC EFTS custom startdt and enddt bounds ('1y', '3y', or '5y').",
          "enum": [
            "1y",
            "3y",
            "5y"
          ],
          "default": "3y"
        },
        "searchQuery": {
          "type": "string",
          "description": "Optional full-text EFTS search query (e.g., 'trust', 'transfer', 'bank', 'securities'). Leave empty to retrieve all recent Form TA-1 filings.",
          "default": ""
        },
        "companyFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against companyName, coFilingEntities, tickers, and EFTS display_names (e.g., 'Computershare', 'Equiniti', 'Carta', 'Janus').",
          "default": ""
        },
        "includeHtmlSummary": {
          "type": "boolean",
          "description": "When enabled, streams up to 1.5 MB of each filing's primary SEC Archives XML/HTML document to extract summaryExcerpt (up to 450 chars) and fallback fileNumber.",
          "default": true
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of deduplicated SEC Form TA-1 transfer agent registration records to extract and push to the dataset (1 to 1,000).",
          "minimum": 1,
          "maximum": 1000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_securities_sales_term",
    "slug": "treasury-securities-sales-term",
    "title": "US Treasury Securities Sales by Term API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US TreasuryDirect Securities Sales by Term records (Bills, Notes, Bonds, TIPS, and Series EE & I savings bonds) with sold counts, dollar volumes, and certificate-of-indebtedness flags via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'AMOUNT_DESC' (largest securities_sold_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "AMOUNT_DESC"
          ],
          "default": "DATE_DESC"
        },
        "securityClassFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_class_desc (e.g., 'Bill', 'Note', 'Bond', 'TIPS', 'EE', 'I'). Leave blank for all security classes.",
          "default": ""
        },
        "termFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against security_term_nbr (e.g., '4', '13', '26', '52' for Bills in weeks; '2', '5', '10', '30' for Notes/Bonds/TIPS in years; or '4-Week', '13-Week', '10-Year' if matching labeled terms). Leave blank for all terms.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US TreasuryDirect Securities Sales by Term records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_dts_tax_transfers",
    "slug": "treasury-dts-tax-transfers",
    "title": "US Treasury DTS Tax Transfers API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Daily Treasury Statement (DTS Table IV — Inter-Agency Tax Transfers) daily, month-to-date, and fiscal-year-to-date federal tax transfer flows via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'TODAY_AMT_DESC' (largest daily today_amt transfer first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "TODAY_AMT_DESC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification (e.g., 'Withheld', 'Corporate Income', 'Railroad Retirement', 'Miscellaneous Excise'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury DTS Inter-Agency Tax Transfers records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_savings_bonds_mud",
    "slug": "treasury-savings-bonds-mud",
    "title": "US Treasury Savings Bonds MUD API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Savings Bonds Matured Unredeemed Debt (savings_bonds_mud) monthly issued and unredeemed bond counts across Series E, EE, H, HH, SN, and legacy series via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'OUTSTANDING_DESC' (largest bonds_out_cnt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "OUTSTANDING_DESC"
          ],
          "default": "DATE_DESC"
        },
        "seriesFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against series_cd (e.g., 'EE', 'E', 'H', 'HH', 'SN'). Leave blank for all bond series.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury Savings Bonds MUD records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_agency_borrowing",
    "slug": "treasury-mts-agency-borrowing",
    "title": "US Treasury MTS Agency Borrowing API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 6C — Federal Agency Borrowing Financed Through the Issue of Treasury Securities) net transactions and monthly account balances via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CLOSING_BAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Treasury', 'Housing', 'Agriculture', 'Education', 'Total'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 6C federal agency borrowing records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_trust_investments",
    "slug": "treasury-mts-trust-investments",
    "title": "US Treasury MTS Trust Investments API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 6D — Investments of Federal Government Accounts in Federal Securities) across trust fund balances, net transactions, and FYTD flows via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CLOSING_BAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Social Security', 'Medicare', 'Civil Service', 'Military', 'Total'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 6D trust investment records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_loan_financing",
    "slug": "treasury-mts-loan-financing",
    "title": "US Treasury MTS Loan Financing API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 6E — Guaranteed and Direct Loan Financing Accounts) net transactions and monthly account balances via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CLOSING_BAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Education', 'Housing', 'Small Business', 'Agriculture', 'Net Activity'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 6E guaranteed and direct loan financing records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
  {
    "toolName": "treasury_mts_trust_fund_impact",
    "slug": "treasury-mts-trust-fund-impact",
    "title": "US Treasury MTS Trust Fund Impact API",
    "category": "Financial & SEC Filings",
    "pricePerItemUsd": 0.002,
    "description": "Extract live US Treasury Monthly Treasury Statement (MTS Table 8 — Trust Fund Impact on Budget Results and Investment Holdings) monthly/FYTD receipts, outlays, and trust fund investment balances via the official Fiscal Data REST API v1. ($2.00 / 1,000 items).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "sortBy": {
          "type": "string",
          "description": "Server-side Fiscal Data sort order: 'DATE_DESC' (newest record_date first, ordered by src_line_nbr), 'DATE_ASC' (oldest record_date first, ordered by src_line_nbr), or 'CLOSING_BAL_DESC' (largest non-null close_month_acct_bal_amt first).",
          "enum": [
            "DATE_DESC",
            "DATE_ASC",
            "CLOSING_BAL_DESC"
          ],
          "default": "DATE_DESC"
        },
        "classificationFilter": {
          "type": "string",
          "description": "Optional case-insensitive substring filter matched against classification_desc (e.g., 'Old-Age', 'Hospital Insurance', 'Highways', 'Airport', 'Military Retirement', 'Total'). Leave blank for all classifications.",
          "default": ""
        },
        "startDate": {
          "type": "string",
          "description": "Optional inclusive minimum record_date in YYYY-MM-DD format (e.g., '2025-01-01'). Applied server-side as record_date:gte:<startDate>. Leave blank for no lower date bound.",
          "default": ""
        },
        "maxRecords": {
          "type": "integer",
          "description": "Maximum number of normalized US Treasury MTS Table 8 trust fund impact records to extract and push to the dataset (1 to 2,000).",
          "minimum": 1,
          "maximum": 2000,
          "default": 20
        }
      },
      "required": []
    }
  },
];

export const ACTOR_CATALOG = Object.freeze(
  rawActors.map((actor) =>
    Object.freeze({
      toolName: actor.toolName,
      slug: actor.slug,
      actorId: buildActorId(actor.slug),
      apiActorId: buildApiActorId(actor.slug),
      title: actor.title,
      category: actor.category,
      pricePerItemUsd: actor.pricePerItemUsd,
      pricePer1000Usd: Number((actor.pricePerItemUsd * 1000).toFixed(4)),
      description: actor.description,
      apifyStoreUrl: buildStoreUrl(actor.slug),
      inputSchema: actor.inputSchema,
    })
  )
);

export const META_TOOLS = Object.freeze([
  Object.freeze({
    name: 'list_b2b_lead_tools',
    description:
      'Discover available B2B lead generation, enrichment, hiring, compliance, and market intelligence Apify Actor tools. Filter optionally by category or keyword before running.',
    inputSchema: {
      type: 'object',
      properties: {
        category: {
          type: 'string',
          description:
            'Optional category filter (e.g. "Hiring & Jobs", "Ecommerce & Catalogs", "Startups & Funding", "B2B Enrichment & Security", "Compliance & GovTech", "Financial & SEC Filings", "Creators & Media", "App Store & Mobile", "Developer & Research", "Web3 & Social").',
        },
        query: {
          type: 'string',
          description: 'Optional case-insensitive keyword to search across tool names, slugs, and descriptions.',
        },
      },
      required: [],
    },
  }),
  Object.freeze({
    name: 'estimate_b2b_lead_cost',
    description:
      'Estimate the exact Pay-Per-Event USD cost for running any of the 308 murmuring_booth Apify Actors for a given number of items.',
    inputSchema: {
      type: 'object',
      properties: {
        toolName: {
          type: 'string',
          description: 'Tool name (e.g. "sec_form_d_startup_leads") or Apify Actor slug (e.g. "sec-form-d-startup-leads").',
        },
        itemCount: {
          type: 'integer',
          description: 'Expected number of output items to extract (default: 1000).',
          default: 1000,
          minimum: 1,
        },
      },
      required: ['toolName'],
    },
  }),
]);

const byToolName = new Map(ACTOR_CATALOG.map((a) => [a.toolName, a]));
const bySlug = new Map(ACTOR_CATALOG.map((a) => [a.slug, a]));
const byActorId = new Map(ACTOR_CATALOG.map((a) => [a.actorId, a]));

/**
 * Look up an Actor by MCP toolName, Apify slug, or full actorId (`murmuring_booth/<slug>`).
 */
export function getActor(identifier) {
  if (!identifier || typeof identifier !== 'string') return undefined;
  const key = identifier.trim();
  return byToolName.get(key) || bySlug.get(key) || byActorId.get(key);
}

export function getActorByToolName(toolName) {
  return byToolName.get(toolName);
}

export function getActorBySlug(slug) {
  return bySlug.get(slug);
}

export function listCategories() {
  return [...new Set(ACTOR_CATALOG.map((a) => a.category))];
}

export function filterActors({ category, query } = {}) {
  const catNorm = category ? String(category).trim().toLowerCase() : '';
  const qNorm = query ? String(query).trim().toLowerCase() : '';
  return ACTOR_CATALOG.filter((actor) => {
    if (catNorm && !actor.category.toLowerCase().includes(catNorm)) return false;
    if (qNorm) {
      const haystack = `${actor.toolName} ${actor.slug} ${actor.title} ${actor.category} ${actor.description}`.toLowerCase();
      if (!haystack.includes(qNorm)) return false;
    }
    return true;
  });
}

export function estimateCost(identifier, itemCount = 1000) {
  const actor = getActor(identifier);
  if (!actor) {
    return null;
  }
  const count = Number.isFinite(Number(itemCount)) && Number(itemCount) > 0 ? Math.floor(Number(itemCount)) : 1000;
  const estimatedUsd = Number((actor.pricePerItemUsd * count).toFixed(6));
  return {
    toolName: actor.toolName,
    actorId: actor.actorId,
    title: actor.title,
    itemCount: count,
    pricePerItemUsd: actor.pricePerItemUsd,
    pricePer1000Usd: actor.pricePer1000Usd,
    estimatedUsd,
    formattedEstimate: `$${estimatedUsd.toFixed(4)}`,
    apifyStoreUrl: actor.apifyStoreUrl,
  };
}

/**
 * Returns all 310 MCP tool definitions (2 helper meta-tools + 308 Apify Actor tools).
 */
export function getAllMcpTools() {
  const actorTools = ACTOR_CATALOG.map((actor) => ({
    name: actor.toolName,
    description: `${actor.description} [Apify Actor: ${actor.actorId} | ${actor.apifyStoreUrl}]`,
    inputSchema: actor.inputSchema,
  }));
  return [...META_TOOLS, ...actorTools];
}
