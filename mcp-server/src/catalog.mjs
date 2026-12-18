/**
 * Complete registry of all 25 commercial Pay-Per-Event Apify Actors by murmuring_booth,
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
            'Optional category filter (e.g. "Hiring & Jobs", "Ecommerce & Catalogs", "Startups & Funding", "B2B Enrichment & Security", "Compliance & GovTech", "Creators & Media", "App Store & Mobile", "Developer & Research", "Web3 & Social").',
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
      'Estimate the exact Pay-Per-Event USD cost for running any of the 25 murmuring_booth Apify Actors for a given number of items.',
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
 * Returns all 27 MCP tool definitions (2 helper meta-tools + 25 Apify Actor tools).
 */
export function getAllMcpTools() {
  const actorTools = ACTOR_CATALOG.map((actor) => ({
    name: actor.toolName,
    description: `${actor.description} [Apify Actor: ${actor.actorId} | ${actor.apifyStoreUrl}]`,
    inputSchema: actor.inputSchema,
  }));
  return [...META_TOOLS, ...actorTools];
}
