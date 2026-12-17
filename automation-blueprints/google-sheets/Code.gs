/**
 * B2B Lead Suite (Apify) — Google Sheets Custom Menu Add-On
 * Wired to murmuring_booth's commercial Pay-Per-Event Apify Store Actors
 * Store: https://apify.com/murmuring_booth
 */

var APIFY_USERNAME = 'murmuring_booth';
var TOKEN_PROP_KEY = 'APIFY_API_TOKEN';

/**
 * Adds the custom "B2B Lead Suite (Apify)" menu when the Google Sheet opens.
 */
function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu('B2B Lead Suite (Apify)')
    .addItem('Set Apify API Token...', 'promptSetApifyToken')
    .addSeparator()
    .addItem('1. Enrich Selected Domains -> Emails & Tech Stack', 'enrichSelectedDomains')
    .addItem('2. Audit Selected Domains -> DMARC/SPF/MX', 'auditSelectedDomainsSecurity')
    .addSeparator()
    .addItem('3. Pull Newly Funded SEC Form D Startups', 'pullSecFormDStartups')
    .addItem('4. Pull YC Startups & Founders', 'pullYcStartupsFounders')
    .addItem('5. Find Podcast Host Emails', 'findPodcastHostEmails')
    .addItem('6. Pull Shopify Store Leads', 'pullShopifyStoreLeads')
    .addItem('7. Pull Unified ATS Jobs', 'pullUnifiedAtsJobs')
    .addItem('8. Pull US Federal Contract Winners', 'pullFederalContractWinners')
    .addItem('9. Pull ClinicalTrials Biotech Leads', 'pullClinicalTrialsLeads')
    .addItem('10. Find Stale Chrome Extensions', 'findStaleChromeExtensions')
    .addItem('11. Pull HN Who-Is-Hiring Leads', 'pullHnWhoIsHiringLeads')
    .addItem('12. Pull Google News PR Alerts', 'pullGoogleNewsPrAlerts')
    .addToUi();
}

/**
 * Stores the user's Apify API token securely in UserProperties.
 */
function promptSetApifyToken() {
  var ui = SpreadsheetApp.getUi();
  var response = ui.prompt(
    'Configure Apify API Token',
    'Paste your Apify API token (from https://console.apify.com/account/integrations):',
    ui.ButtonSet.OK_CANCEL
  );
  if (response.getSelectedButton() === ui.Button.OK) {
    var token = response.getResponseText().trim();
    if (!token) {
      ui.alert('Token cannot be empty.');
      return;
    }
    PropertiesService.getUserProperties().setProperty(TOKEN_PROP_KEY, token);
    ui.alert('Saved! Your Apify API token is stored securely in your Google account UserProperties.');
  }
}

/**
 * Retrieves the saved Apify API token or prompts the user to configure it.
 * @return {string|null}
 */
function getApifyToken_() {
  var token = PropertiesService.getUserProperties().getProperty(TOKEN_PROP_KEY);
  if (!token) {
    SpreadsheetApp.getUi().alert(
      'Apify API Token Missing',
      'Please click "B2B Lead Suite (Apify)" -> "Set Apify API Token..." first.',
      SpreadsheetApp.getUi().ButtonSet.OK
    );
    return null;
  }
  return token;
}

/**
 * Calls a murmuring_booth Apify Actor synchronously and returns the parsed dataset items.
 * @param {string} actorSlug
 * @param {Object} payload
 * @return {Array<Object>|null}
 */
function runApifyActor_(actorSlug, payload) {
  var token = getApifyToken_();
  if (!token) return null;

  var url =
    'https://api.apify.com/v2/acts/' +
    APIFY_USERNAME +
    '~' +
    actorSlug +
    '/run-sync-get-dataset-items?token=' +
    encodeURIComponent(token);

  var options = {
    method: 'post',
    contentType: 'application/json',
    headers: { Accept: 'application/json' },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  };

  var response = UrlFetchApp.fetch(url, options);
  var status = response.getResponseCode();
  var body = response.getContentText();

  if (status < 200 || status >= 300) {
    throw new Error('Apify API error (' + status + '): ' + body.slice(0, 400));
  }

  var parsed = JSON.parse(body);
  return Array.isArray(parsed) ? parsed : [parsed];
}

/**
 * Flattens a cell value for clean Google Sheets output.
 * @param {*} value
 * @return {string|number|boolean}
 */
function formatCellValue_(value) {
  if (value === null || value === undefined) return '';
  if (Array.isArray(value)) {
    return value
      .map(function (v) {
        return typeof v === 'object' && v !== null ? JSON.stringify(v) : String(v);
      })
      .join(', ');
  }
  if (typeof value === 'object') {
    return JSON.stringify(value);
  }
  return value;
}

/**
 * Writes an array of JSON records to a target sheet tab (creating it if needed).
 * @param {string} sheetName
 * @param {Array<Object>} records
 */
function writeRecordsToSheet(sheetName, records) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(sheetName);
  if (!sheet) {
    sheet = ss.insertSheet(sheetName);
  } else {
    sheet.clearContents();
  }

  if (!records || records.length === 0) {
    sheet.getRange(1, 1).setValue('No records returned for this query.');
    ss.setActiveSheet(sheet);
    return;
  }

  var headerSet = {};
  var headers = [];
  for (var i = 0; i < records.length; i++) {
    var rec = records[i];
    if (rec && typeof rec === 'object') {
      var keys = Object.keys(rec);
      for (var k = 0; k < keys.length; k++) {
        if (!headerSet[keys[k]]) {
          headerSet[keys[k]] = true;
          headers.push(keys[k]);
        }
      }
    }
  }

  var rows = [headers];
  for (var r = 0; r < records.length; r++) {
    var row = [];
    for (var c = 0; c < headers.length; c++) {
      row.push(formatCellValue_(records[r][headers[c]]));
    }
    rows.push(row);
  }

  sheet.getRange(1, 1, rows.length, headers.length).setValues(rows);
  sheet.setFrozenRows(1);
  sheet.getRange(1, 1, 1, headers.length).setFontWeight('bold');
  ss.setActiveSheet(sheet);
}

/**
 * Reads non-empty strings from the currently selected range in Google Sheets.
 * @return {Array<string>}
 */
function getSelectedValues_() {
  var range = SpreadsheetApp.getActiveRange();
  if (!range) return [];
  var values = range.getValues();
  var out = [];
  for (var r = 0; r < values.length; r++) {
    for (var c = 0; c < values[r].length; c++) {
      var val = String(values[r][c] || '').trim();
      if (val) out.push(val);
    }
  }
  return out;
}

/**
 * Helper to prompt for a single text input with a default value.
 * @param {string} title
 * @param {string} message
 * @param {string} defaultVal
 * @return {string|null}
 */
function promptText_(title, message, defaultVal) {
  var ui = SpreadsheetApp.getUi();
  var res = ui.prompt(title, message + ' (default: ' + defaultVal + ')', ui.ButtonSet.OK_CANCEL);
  if (res.getSelectedButton() !== ui.Button.OK) return null;
  var txt = res.getResponseText().trim();
  return txt || defaultVal;
}

/* ============================================================================
 * 12 TURNKEY B2B ACTOR MENU ACTIONS
 * ============================================================================ */

function enrichSelectedDomains() {
  var domains = getSelectedValues_();
  if (domains.length === 0) {
    SpreadsheetApp.getUi().alert('Select one or more cells containing domains (e.g. stripe.com) first.');
    return;
  }
  var items = runApifyActor_('domain-contact-tech-leads', {
    domains: domains,
    crawlContactPages: true,
    maxConcurrency: 6
  });
  if (items) writeRecordsToSheet('Domain_Emails_TechStack', items);
}

function auditSelectedDomainsSecurity() {
  var domains = getSelectedValues_();
  if (domains.length === 0) {
    SpreadsheetApp.getUi().alert('Select one or more cells containing domains (e.g. acme.com) first.');
    return;
  }
  var items = runApifyActor_('domain-whois-dns-security', {
    domains: domains,
    maxConcurrency: 6,
    includeHttpsProbe: true
  });
  if (items) writeRecordsToSheet('MSP_DMARC_SPF_Audit', items);
}

function pullSecFormDStartups() {
  var query = promptText_('SEC Form D Funded Startups', 'Enter industry/keyword to search', 'software');
  if (query === null) return;
  var items = runApifyActor_('sec-form-d-startup-leads', {
    searchQuery: query,
    daysBack: 30,
    maxFilings: 20,
    minAmountSoldUsd: 500000,
    includeAmendments: true,
    expandDateRangeIfSparse: true,
    maxConcurrency: 4
  });
  if (items) writeRecordsToSheet('SEC_FormD_Startups', items);
}

function pullYcStartupsFounders() {
  var batchInput = promptText_('YC Startups & Founders', 'Comma-separated batches', 'W25,F24,S24');
  if (batchInput === null) return;
  var batches = batchInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('yc-startup-founder-leads', {
    batches: batches,
    industryFilter: '',
    hiringOnly: false,
    maxCompanies: 20,
    enrichFounders: true,
    maxConcurrency: 8
  });
  if (items) writeRecordsToSheet('YC_Founders_Leads', items);
}

function findPodcastHostEmails() {
  var termsInput = promptText_('Podcast Host Emails', 'Comma-separated niche keywords', 'saas,b2b marketing');
  if (termsInput === null) return;
  var terms = termsInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('podcast-host-email-leads', {
    searchTerms: terms,
    country: 'us',
    maxPodcasts: 20,
    requireEmail: true
  });
  if (items) writeRecordsToSheet('Podcast_Host_Emails', items);
}

function pullShopifyStoreLeads() {
  var selected = getSelectedValues_();
  var urls = selected.length > 0 ? selected : ['https://www.allbirds.com', 'https://www.tentree.com'];
  var items = runApifyActor_('shopify-leads-catalog', {
    storeUrls: urls,
    maxProductsPerStore: 10,
    enrichStoreContacts: true,
    inStockOnly: false,
    includeCollections: true,
    maxConcurrency: 3
  });
  if (items) writeRecordsToSheet('Shopify_Store_Leads', items);
}

function pullUnifiedAtsJobs() {
  var targetsInput = promptText_(
    'Unified ATS Jobs',
    'Comma-separated ATS boards (provider:slug)',
    'greenhouse:stripe,lever:palantir,ashby:linear'
  );
  if (targetsInput === null) return;
  var targets = targetsInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('unified-ats-jobs-scraper', {
    targets: targets,
    keywordFilter: '',
    remoteOnly: false,
    maxJobsPerBoard: 15
  });
  if (items) writeRecordsToSheet('Unified_ATS_Jobs', items);
}

function pullFederalContractWinners() {
  var kwInput = promptText_('US Federal Contract Winners', 'Comma-separated keywords', 'software,cybersecurity');
  if (kwInput === null) return;
  var keywords = kwInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('us-federal-contract-leads', {
    keywords: keywords,
    startDate: '2026-01-01',
    endDate: '',
    minAwardAmountUsd: 100000,
    maxAwards: 25,
    awardingAgency: '',
    placeOfPerformanceState: '',
    sortBy: 'Award Amount',
    sortOrder: 'desc'
  });
  if (items) writeRecordsToSheet('US_Federal_Contracts', items);
}

function pullClinicalTrialsLeads() {
  var term = promptText_('ClinicalTrials.gov Biotech Leads', 'Search term / therapeutic area', 'oncology');
  if (term === null) return;
  var items = runApifyActor_('clinical-trials-sponsor-leads', {
    searchTerm: term,
    condition: '',
    sponsor: '',
    statuses: ['RECRUITING'],
    industrySponsorsOnly: true,
    maxStudies: 20
  });
  if (items) writeRecordsToSheet('ClinicalTrials_Biotech', items);
}

function findStaleChromeExtensions() {
  var qInput = promptText_('Stale Chrome Extensions (Micro-PE)', 'Comma-separated search queries', 'productivity,seo');
  if (qInput === null) return;
  var queries = qInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('chrome-webstore-intel', {
    searchQueries: queries,
    extensionIds: [],
    maxExtensionsPerQuery: 12,
    minUsers: 10000,
    staleOnly: true,
    staleMinUsers: 10000,
    staleDaysThreshold: 180,
    language: 'en',
    maxConcurrency: 6
  });
  if (items) writeRecordsToSheet('Stale_Chrome_Extensions', items);
}

function pullHnWhoIsHiringLeads() {
  var kw = promptText_('HN Who-Is-Hiring Leads', 'Optional keyword filter (or leave blank)', 'ai');
  if (kw === null) return;
  var items = runApifyActor_('hn-hiring-launch-leads', {
    mode: 'who_is_hiring',
    keywordFilter: kw,
    remoteOnly: false,
    maxItems: 25,
    storyId: ''
  });
  if (items) writeRecordsToSheet('HN_WhoIsHiring_Leads', items);
}

function pullGoogleNewsPrAlerts() {
  var qInput = promptText_('Google News PR Alerts', 'Comma-separated brand/topic queries', 'artificial intelligence funding,cybersecurity breach');
  if (qInput === null) return;
  var queries = qInput.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var items = runApifyActor_('google-news-pr-monitor', {
    queries: queries,
    country: 'US',
    language: 'en',
    timeWindow: '7d',
    maxArticlesPerQuery: 15
  });
  if (items) writeRecordsToSheet('Google_News_PR_Alerts', items);
}
