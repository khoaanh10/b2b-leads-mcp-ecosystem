import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { PassThrough } from 'node:stream';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  ACTOR_CATALOG,
  APIFY_USERNAME,
  ApifyB2BClient,
  ApifyClientError,
  B2BLeadsMcpServer,
  META_TOOLS,
  StdioJsonRpcTransport,
  estimateCost,
  getActor,
  getAllMcpTools,
} from '../src/index.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CLI_PATH = path.resolve(__dirname, '..', 'bin', 'cli.js');

const EXPECTED_308_SLUGS = [
  'unified-ats-jobs-scraper',
  'shopify-leads-catalog',
  'appstore-aso-reviews',
  'google-play-reviews-intel',
  'substack-creator-leads',
  'sec-form-d-startup-leads',
  'yc-startup-founder-leads',
  'domain-contact-tech-leads',
  'chrome-webstore-intel',
  'clinical-trials-sponsor-leads',
  'podcast-host-email-leads',
  'woocommerce-leads-catalog',
  'google-news-pr-monitor',
  'remote-jobs-mega-feed',
  'domain-whois-dns-security',
  'hn-hiring-launch-leads',
  'us-federal-contract-leads',
  'youtube-video-intel-api',
  'openfda-recalls-intel',
  'devtools-maintainer-leads',
  'arxiv-openalex-researchers',
  'dexscreener-token-intel',
  'mastodon-fediverse-leads',
  'sitemap-jsonld-extractor',
  'devto-author-sponsor-leads',
  'sec-form4-insider-trading',
  'sec-13f-hedge-fund-holdings',
  'sec-8k-material-events',
  'worldbank-procurement-tenders',
  'eu-ted-public-tenders',
  'nvd-cisa-kev-vuln-intel',
  'crossref-grant-funded-labs',
  'wikidata-company-entity-graph',
  'apple-podcasts-episode-sponsors',
  'chrome-firefox-addon-cross-market',
  'nih-reporter-biotech-grants',
  'federal-register-reg-intel',
  'epa-echo-compliance-intel',
  'openfda-maude-device-events',
  'clinicaltrials-gov-biotech',
  'sec-xbrl-financial-facts',
  'usaspending-gov-contracts',
  'cms-open-payments-pharma',
  'fdic-bank-financials',
  'treasury-fiscal-debt',
  'openfda-fda-recalls-events',
  'nih-reporter-biomed-grants',
  'federal-register-regulations',
  'gleif-corporate-lei-graph',
  'propublica-nonprofit-990',
  'europepmc-biomed-publications',
  'sec-form-d-reg-d-offerings',
  'defillama-yields-tvl-intel',
  'cpsc-product-recalls',
  'arxiv-ai-research-preprints',
  'openfda-drugs-approvals-nda',
  'sec-s1-ipo-filings',
  'usgs-earthquakes-catastrophe',
  'huggingface-models-spaces-intel',
  'osv-supply-chain-vuln-intel',
  'openfda-faers-drug-events',
  'npm-registry-maintainer-leads',
  'sec-10k-10q-filings',
  'pubchem-pharma-compounds',
  'sec-13d-activist-holdings',
  'crates-io-rust-ecosystem',
  'ror-research-org-graph',
  'sec-def14a-proxy-comp',
  'dockerhub-container-intel',
  'nuget-dotnet-packages',
  'nhtsa-vehicle-recalls',
  'wikimedia-brand-attention',
  'rubygems-maintainer-leads',
  'pypistats-python-downloads',
  'defillama-protocols-tvl',
  'nasa-eonet-natural-hazards',
  'dexscreener-token-pools',
  'imf-weo-macro-forecasts',
  'hackernews-yc-hiring-launches',
  'sec-form-c-crowdfunding',
  'openfda-device-510k',
  'geckoterminal-dex-pools',
  'kraken-spot-markets',
  'orcid-research-scholars',
  'zenodo-open-research',
  'deps-dev-openssf-intel',
  'openfda-food-enforcement',
  'nws-active-weather-alerts',
  'coinbase-spot-market',
  'aviationweather-metar-ops',
  'sec-form-144-insider-sales',
  'frankfurter-ecb-fx-rates',
  'apple-podcasts-top-charts',
  'sec-reg-a-offerings',
  'nyfed-reference-rates',
  'kraken-futures-funding',
  'sec-nport-fund-holdings',
  'deribit-crypto-options-iv',
  'packagist-php-packages',
  'openfda-ndc-directory',
  'openfda-animal-vet-events',
  'homebrew-cli-analytics',
  'sec-n-cen-fund-census',
  'treasury-debt-auctions',
  'epa-tri-facilities',
  'fdic-bank-failures',
  'sec-nt-late-filings',
  'hex-elixir-packages',
  'polymarket-prediction-markets',
  'kalshi-prediction-markets',
  'sec-25-nse-delistings',
  'openfda-drug-enforcement',
  'treasury-tga-liquidity',
  'sec-s3-shelf-registrations',
  'openfda-device-recalls',
  'openfda-food-adverse-events',
  'sec-form-15-deregistrations',
  'nhtsa-safety-complaints',
  'uniprot-biotech-proteins',
  'sec-rw-withdrawn-offerings',
  'sec-tender-offers-mna',
  'openfda-drug-labels',
  'treasury-rates-of-exchange',
  'noaa-coops-marine-tides',
  'sec-ncsr-fund-reports',
  'openlibrary-books-catalog',
  'sec-f1-foreign-ipo',
  'sec-424b5-equity-offerings',
  'datacite-research-dois',
  'mempool-bitcoin-network',
  'sec-424b2-structured-notes',
  'ietf-rfc-standards',
  'sec-s4-merger-registrations',
  'defillama-stablecoins-liquidity',
  'treasury-avg-interest-rates',
  'sec-10-12b-corporate-spinoffs',
  'openfda-drug-shortages',
  'github-security-advisories',
  'sec-n-px-proxy-votes',
  'openfda-cosmetic-events',
  'worldbank-macro-indicators',
  'sec-n-mfp-money-market',
  'defillama-protocol-incidents',
  'openfda-tobacco-problems',
  'treasury-daily-yield-curve',
  'defillama-dex-volumes',
  'sec-abs-ee-securitizations',
  'sec-n-2-closed-end-funds',
  'noaa-space-weather-alerts',
  'cran-r-packages-analytics',
  'fed-h15-interest-rates',
  'sec-f6-adr-depositary-receipts',
  'reactome-biotech-diseases',
  'defillama-fees-revenue',
  'sec-497k-fund-prospectuses',
  'noaa-ndbc-marine-buoys',
  'usgs-water-streamflow',
  'treasury-mts-outlays',
  'defillama-options-volumes',
  'treasury-buybacks-operations',
  'sec-n8f-fund-liquidations',
  'sec-40f-canadian-filings',
  'sec-8a12b-exchange-listings',
  'sec-n14-fund-mergers',
  'treasury-historical-debt',
  'sec-s8-employee-equity-plans',
  'aviationweather-sigmet-hazards',
  'sec-11k-benefit-plan-reports',
  'openfda-device-classification',
  'sec-pre14a-proxy-contests',
  'sec-form3-initial-insiders',
  'treasury-mspd-debt-summary',
  'sec-sc14d9-takeover-defense',
  'treasury-debt-to-penny',
  'defillama-chains-tvl',
  'openfda-device-pma',
  'sec-sd-conflict-minerals',
  'sec-10ka-restatements',
  'openfda-device-udi',
  'treasury-interest-expense',
  'sec-424b3-merger-prospectuses',
  'sec-6k-foreign-current-reports',
  'sec-20f-foreign-annual-reports',
  'sec-posam-effective-amendments',
  'sec-424b4-final-prospectuses',
  'sec-fwp-deal-prospectuses',
  'defillama-stablecoin-chains',
  'sec-defm14a-merger-proxies',
  'sec-485bpos-etf-prospectuses',
  'treasury-mts-receipts',
  'sec-s11-reit-registrations',
  'sec-def14c-info-statements',
  'sec-f10-canadian-registrations',
  'sec-24f2nt-fund-sales',
  'sec-x17a5-broker-dealers',
  'sec-1k-rega-annuals',
  'sec-10d-abs-distributions',
  'treasury-tips-cpi',
  'openfda-substance-unii',
  'sec-1u-rega-events',
  'treasury-schedules-fed-debt',
  'defillama-stablecoin-prices',
  'sec-ma-municipal-advisors',
  'sec-1z-rega-exits',
  'sec-ta2-transfer-agents',
  'treasury-net-cost',
  'sec-497-fund-prospectuses',
  'sec-cb-crossborder-deals',
  'nyfed-soma-holdings',
  'nyfed-repo-operations',
  'sec-485apos-etf-launches',
  'nyfed-primary-dealers',
  'defillama-stablecoin-flows',
  'sec-f3-foreign-shelves',
  'defillama-tvl-history',
  'sec-s6-uit-trusts',
  'sec-n54a-bdc-elections',
  'hyperliquid-perps-funding',
  'defillama-dex-aggregators',
  'treasury-gold-reserves',
  'treasury-balance-sheets',
  'defillama-bridge-aggregators',
  'sec-n1a-fund-registrations',
  'sec-atsn-dark-pools',
  'okx-perps-open-interest',
  'sec-n8a-investment-companies',
  'dydx-perps-markets',
  'hyperliquid-spot-markets',
  'openfda-historical-notices',
  'gitlab-oss-projects',
  'okx-spot-markets',
  'treasury-sb-value',
  'sec-n4-variable-annuities',
  'fdic-branch-deposits',
  'fdic-bank-branches',
  'fdic-bank-mergers',
  'worldbank-development-projects',
  'sec-10qa-restatements',
  'sec-n6-variable-life',
  'nyfed-securities-lending',
  'sec-15f12b-foreign-exits',
  'treasury-mspd-cusips',
  'fdic-bank-demographics',
  'sec-posasr-shelf-amendments',
  'defillama-lsd-staking',
  'sec-abs15g-securitizations',
  'treasury-mspd-debt-limit',
  'sec-424b1-prospectuses',
  'sec-f8-f80-canadian-ma',
  'sec-13fnt-institutional-notices',
  'sec-sf1-sf3-securitizations',
  'sec-424b8-abs-prospectuses',
  'sec-485bxt-etf-delays',
  'treasury-mts-summary',
  'epa-ghg-emissions-facilities',
  'usgs-monitoring-locations',
  'sec-497vpi-annuity-prospectuses',
  'treasury-dts-cash-flows',
  'treasury-mspd-strips',
  'fdic-bank-industry-summary',
  'sec-n23c-interval-funds',
  'sec-40app-exemptive-relief',
  'treasury-dts-public-debt-ops',
  'bis-central-bank-fx',
  'sec-pos462b-upsize-offerings',
  'sec-40-17f2-custody-audits',
  'nyfed-treasury-operations',
  'ecb-euro-yield-curve',
  'ecb-estr-benchmark',
  'treasury-dts-tax-refunds',
  'sec-mai-muni-reps',
  'sec-n8b2-uit-registrations',
  'sec-t3-trust-indentures',
  'sec-253g-rega-supplements',
  'treasury-mts-financing',
  'sec-s3d-drip-plans',
  'treasury-dts-tax-deposits',
  'treasury-mspd-debt-held-public',
  'sec-form5-annual-insiders',
  'sec-424b7-resale-prospectuses',
  'treasury-dts-debt-limit',
  'treasury-dts-cash-investments',
  'treasury-mts-budget-results',
  'sec-delam-ipo-delays',
  'sec-18k-sovereign-debt',
  'sec-497ad-fund-ads',
  'treasury-mts-receipts-outlays',
  'sec-425-merger-communications',
  'treasury-mts-monthly-flow',
  'treasury-savings-bonds-pcs',
  'sec-posex-exhibit-amendments',
  'sec-aw-amendment-withdrawals',
  'treasury-title-xii-advances',
  'sec-497j-fund-certifications',
  'sec-40-24b2-fund-literature',
  'treasury-slgs-muni-securities',
  'sec-ncsrs-semiannual-reports',
  'sec-1sa-rega-semiannuals',
  'treasury-securities-redemptions',
  'sec-car-regcf-annuals',
  'sec-ta1-transfer-agents',
  'treasury-securities-sales-term',
  'treasury-dts-tax-transfers',
  'treasury-savings-bonds-mud',
  'treasury-mts-agency-borrowing',
  'treasury-mts-trust-investments',
  'treasury-mts-loan-financing',
  'treasury-mts-trust-fund-impact',
];

const EXPECTED_283_HARD_PROTOCOL_TOOLS = [
  { slug: 'sec-form4-insider-trading', toolName: 'sec_form4_insider_trading', pricePerItemUsd: 0.003 },
  { slug: 'sec-13f-hedge-fund-holdings', toolName: 'sec_13f_hedge_fund_holdings', pricePerItemUsd: 0.0035 },
  { slug: 'sec-8k-material-events', toolName: 'sec_8k_material_events', pricePerItemUsd: 0.003 },
  { slug: 'worldbank-procurement-tenders', toolName: 'worldbank_procurement_tenders', pricePerItemUsd: 0.002 },
  { slug: 'eu-ted-public-tenders', toolName: 'eu_ted_public_tenders', pricePerItemUsd: 0.0025 },
  { slug: 'nvd-cisa-kev-vuln-intel', toolName: 'nvd_cisa_kev_vuln_intel', pricePerItemUsd: 0.0025 },
  { slug: 'crossref-grant-funded-labs', toolName: 'crossref_grant_funded_labs', pricePerItemUsd: 0.0022 },
  { slug: 'wikidata-company-entity-graph', toolName: 'wikidata_company_entity_graph', pricePerItemUsd: 0.0025 },
  { slug: 'apple-podcasts-episode-sponsors', toolName: 'apple_podcasts_episode_sponsors', pricePerItemUsd: 0.0025 },
  { slug: 'chrome-firefox-addon-cross-market', toolName: 'chrome_firefox_addon_cross_market', pricePerItemUsd: 0.002 },
  { slug: 'nih-reporter-biotech-grants', toolName: 'nih_reporter_biotech_grants', pricePerItemUsd: 0.003 },
  { slug: 'federal-register-reg-intel', toolName: 'federal_register_reg_intel', pricePerItemUsd: 0.002 },
  { slug: 'epa-echo-compliance-intel', toolName: 'epa_echo_compliance_intel', pricePerItemUsd: 0.0025 },
  { slug: 'openfda-maude-device-events', toolName: 'openfda_maude_device_events', pricePerItemUsd: 0.0025 },
  { slug: 'clinicaltrials-gov-biotech', toolName: 'clinicaltrials_gov_biotech', pricePerItemUsd: 0.004 },
  { slug: 'sec-xbrl-financial-facts', toolName: 'sec_xbrl_financial_facts', pricePerItemUsd: 0.003 },
  { slug: 'usaspending-gov-contracts', toolName: 'usaspending_gov_contracts', pricePerItemUsd: 0.003 },
  { slug: 'cms-open-payments-pharma', toolName: 'cms_open_payments_pharma', pricePerItemUsd: 0.003 },
  { slug: 'fdic-bank-financials', toolName: 'fdic_bank_financials', pricePerItemUsd: 0.002 },
  { slug: 'treasury-fiscal-debt', toolName: 'treasury_fiscal_debt', pricePerItemUsd: 0.002 },
  { slug: 'openfda-fda-recalls-events', toolName: 'openfda_fda_recalls_events', pricePerItemUsd: 0.002 },
  { slug: 'nih-reporter-biomed-grants', toolName: 'nih_reporter_biomed_grants', pricePerItemUsd: 0.0025 },
  { slug: 'federal-register-regulations', toolName: 'federal_register_regulations', pricePerItemUsd: 0.002 },
  { slug: 'gleif-corporate-lei-graph', toolName: 'gleif_corporate_lei_graph', pricePerItemUsd: 0.002 },
  { slug: 'propublica-nonprofit-990', toolName: 'propublica_nonprofit_990', pricePerItemUsd: 0.002 },
  { slug: 'europepmc-biomed-publications', toolName: 'europepmc_biomed_publications', pricePerItemUsd: 0.002 },
  { slug: 'sec-form-d-reg-d-offerings', toolName: 'sec_form_d_reg_d_offerings', pricePerItemUsd: 0.002 },
  { slug: 'defillama-yields-tvl-intel', toolName: 'defillama_yields_tvl_intel', pricePerItemUsd: 0.002 },
  { slug: 'cpsc-product-recalls', toolName: 'cpsc_product_recalls', pricePerItemUsd: 0.002 },
  { slug: 'arxiv-ai-research-preprints', toolName: 'arxiv_ai_research_preprints', pricePerItemUsd: 0.002 },
  { slug: 'openfda-drugs-approvals-nda', toolName: 'openfda_drugs_approvals_nda', pricePerItemUsd: 0.002 },
  { slug: 'sec-s1-ipo-filings', toolName: 'sec_s1_ipo_filings', pricePerItemUsd: 0.002 },
  { slug: 'usgs-earthquakes-catastrophe', toolName: 'usgs_earthquakes_catastrophe', pricePerItemUsd: 0.002 },
  { slug: 'huggingface-models-spaces-intel', toolName: 'huggingface_models_spaces_intel', pricePerItemUsd: 0.002 },
  { slug: 'osv-supply-chain-vuln-intel', toolName: 'osv_supply_chain_vuln_intel', pricePerItemUsd: 0.002 },
  { slug: 'openfda-faers-drug-events', toolName: 'openfda_faers_drug_events', pricePerItemUsd: 0.002 },
  { slug: 'npm-registry-maintainer-leads', toolName: 'npm_registry_maintainer_leads', pricePerItemUsd: 0.002 },
  { slug: 'sec-10k-10q-filings', toolName: 'sec_10k_10q_filings', pricePerItemUsd: 0.002 },
  { slug: 'pubchem-pharma-compounds', toolName: 'pubchem_pharma_compounds', pricePerItemUsd: 0.002 },
  { slug: 'sec-13d-activist-holdings', toolName: 'sec_13d_activist_holdings', pricePerItemUsd: 0.003 },
  { slug: 'crates-io-rust-ecosystem', toolName: 'crates_io_rust_ecosystem', pricePerItemUsd: 0.002 },
  { slug: 'ror-research-org-graph', toolName: 'ror_research_org_graph', pricePerItemUsd: 0.002 },
  { slug: 'sec-def14a-proxy-comp', toolName: 'sec_def14a_proxy_comp', pricePerItemUsd: 0.002 },
  { slug: 'dockerhub-container-intel', toolName: 'dockerhub_container_intel', pricePerItemUsd: 0.002 },
  { slug: 'nuget-dotnet-packages', toolName: 'nuget_dotnet_packages', pricePerItemUsd: 0.002 },
  { slug: 'nhtsa-vehicle-recalls', toolName: 'nhtsa_vehicle_recalls', pricePerItemUsd: 0.002 },
  { slug: 'wikimedia-brand-attention', toolName: 'wikimedia_brand_attention', pricePerItemUsd: 0.002 },
  { slug: 'rubygems-maintainer-leads', toolName: 'rubygems_maintainer_leads', pricePerItemUsd: 0.002 },
  { slug: 'pypistats-python-downloads', toolName: 'pypistats_python_downloads', pricePerItemUsd: 0.002 },
  { slug: 'defillama-protocols-tvl', toolName: 'defillama_protocols_tvl', pricePerItemUsd: 0.002 },
  { slug: 'nasa-eonet-natural-hazards', toolName: 'nasa_eonet_natural_hazards', pricePerItemUsd: 0.002 },
  { slug: 'dexscreener-token-pools', toolName: 'dexscreener_token_pools', pricePerItemUsd: 0.002 },
  { slug: 'imf-weo-macro-forecasts', toolName: 'imf_weo_macro_forecasts', pricePerItemUsd: 0.002 },
  { slug: 'hackernews-yc-hiring-launches', toolName: 'hackernews_yc_hiring_launches', pricePerItemUsd: 0.002 },
  { slug: 'sec-form-c-crowdfunding', toolName: 'sec_form_c_crowdfunding', pricePerItemUsd: 0.0035 },
  { slug: 'openfda-device-510k', toolName: 'openfda_device_510k', pricePerItemUsd: 0.002 },
  { slug: 'geckoterminal-dex-pools', toolName: 'geckoterminal_dex_pools', pricePerItemUsd: 0.002 },
  { slug: 'kraken-spot-markets', toolName: 'kraken_spot_markets', pricePerItemUsd: 0.002 },
  { slug: 'orcid-research-scholars', toolName: 'orcid_research_scholars', pricePerItemUsd: 0.002 },
  { slug: 'zenodo-open-research', toolName: 'zenodo_open_research', pricePerItemUsd: 0.002 },
  { slug: 'deps-dev-openssf-intel', toolName: 'deps_dev_openssf_intel', pricePerItemUsd: 0.003 },
  { slug: 'openfda-food-enforcement', toolName: 'openfda_food_enforcement', pricePerItemUsd: 0.002 },
  { slug: 'nws-active-weather-alerts', toolName: 'nws_active_weather_alerts', pricePerItemUsd: 0.002 },
  { slug: 'coinbase-spot-market', toolName: 'coinbase_spot_market', pricePerItemUsd: 0.002 },
  { slug: 'aviationweather-metar-ops', toolName: 'aviationweather_metar_ops', pricePerItemUsd: 0.002 },
  { slug: 'sec-form-144-insider-sales', toolName: 'sec_form_144_insider_sales', pricePerItemUsd: 0.0035 },
  { slug: 'frankfurter-ecb-fx-rates', toolName: 'frankfurter_ecb_fx_rates', pricePerItemUsd: 0.002 },
  { slug: 'apple-podcasts-top-charts', toolName: 'apple_podcasts_top_charts', pricePerItemUsd: 0.002 },
  { slug: 'sec-reg-a-offerings', toolName: 'sec_reg_a_offerings', pricePerItemUsd: 0.0035 },
  { slug: 'nyfed-reference-rates', toolName: 'nyfed_reference_rates', pricePerItemUsd: 0.002 },
  { slug: 'kraken-futures-funding', toolName: 'kraken_futures_funding', pricePerItemUsd: 0.002 },
  { slug: 'sec-nport-fund-holdings', toolName: 'sec_nport_fund_holdings', pricePerItemUsd: 0.0035 },
  { slug: 'deribit-crypto-options-iv', toolName: 'deribit_crypto_options_iv', pricePerItemUsd: 0.002 },
  { slug: 'packagist-php-packages', toolName: 'packagist_php_packages', pricePerItemUsd: 0.002 },
  { slug: 'openfda-ndc-directory', toolName: 'openfda_ndc_directory', pricePerItemUsd: 0.002 },
  { slug: 'openfda-animal-vet-events', toolName: 'openfda_animal_vet_events', pricePerItemUsd: 0.002 },
  { slug: 'homebrew-cli-analytics', toolName: 'homebrew_cli_analytics', pricePerItemUsd: 0.002 },
  { slug: 'sec-n-cen-fund-census', toolName: 'sec_n_cen_fund_census', pricePerItemUsd: 0.0035 },
  { slug: 'treasury-debt-auctions', toolName: 'treasury_debt_auctions', pricePerItemUsd: 0.002 },
  { slug: 'epa-tri-facilities', toolName: 'epa_tri_facilities', pricePerItemUsd: 0.002 },
  { slug: 'fdic-bank-failures', toolName: 'fdic_bank_failures', pricePerItemUsd: 0.002 },
  { slug: 'sec-nt-late-filings', toolName: 'sec_nt_late_filings', pricePerItemUsd: 0.003 },
  { slug: 'hex-elixir-packages', toolName: 'hex_elixir_packages', pricePerItemUsd: 0.002 },
  { slug: 'polymarket-prediction-markets', toolName: 'polymarket_prediction_markets', pricePerItemUsd: 0.002 },
  { slug: 'kalshi-prediction-markets', toolName: 'kalshi_prediction_markets', pricePerItemUsd: 0.002 },
  { slug: 'sec-25-nse-delistings', toolName: 'sec_25_nse_delistings', pricePerItemUsd: 0.003 },
  { slug: 'openfda-drug-enforcement', toolName: 'openfda_drug_enforcement', pricePerItemUsd: 0.002 },
  { slug: 'treasury-tga-liquidity', toolName: 'treasury_tga_liquidity', pricePerItemUsd: 0.002 },
  { slug: 'sec-s3-shelf-registrations', toolName: 'sec_s3_shelf_registrations', pricePerItemUsd: 0.003 },
  { slug: 'openfda-device-recalls', toolName: 'openfda_device_recalls', pricePerItemUsd: 0.002 },
  { slug: 'openfda-food-adverse-events', toolName: 'openfda_food_adverse_events', pricePerItemUsd: 0.002 },
  { slug: 'sec-form-15-deregistrations', toolName: 'sec_form_15_deregistrations', pricePerItemUsd: 0.003 },
  { slug: 'nhtsa-safety-complaints', toolName: 'nhtsa_safety_complaints', pricePerItemUsd: 0.002 },
  { slug: 'uniprot-biotech-proteins', toolName: 'uniprot_biotech_proteins', pricePerItemUsd: 0.002 },
  { slug: 'sec-rw-withdrawn-offerings', toolName: 'sec_rw_withdrawn_offerings', pricePerItemUsd: 0.003 },
  { slug: 'sec-tender-offers-mna', toolName: 'sec_tender_offers_mna', pricePerItemUsd: 0.0035 },
  { slug: 'openfda-drug-labels', toolName: 'openfda_drug_labels', pricePerItemUsd: 0.002 },
  { slug: 'treasury-rates-of-exchange', toolName: 'treasury_rates_of_exchange', pricePerItemUsd: 0.002 },
  { slug: 'noaa-coops-marine-tides', toolName: 'noaa_coops_marine_tides', pricePerItemUsd: 0.002 },
  { slug: 'sec-ncsr-fund-reports', toolName: 'sec_ncsr_fund_reports', pricePerItemUsd: 0.003 },
  { slug: 'openlibrary-books-catalog', toolName: 'openlibrary_books_catalog', pricePerItemUsd: 0.002 },
  { slug: 'sec-f1-foreign-ipo', toolName: 'sec_f1_foreign_ipo', pricePerItemUsd: 0.003 },
  { slug: 'sec-424b5-equity-offerings', toolName: 'sec_424b5_equity_offerings', pricePerItemUsd: 0.003 },
  { slug: 'datacite-research-dois', toolName: 'datacite_research_dois', pricePerItemUsd: 0.002 },
  { slug: 'mempool-bitcoin-network', toolName: 'mempool_bitcoin_network', pricePerItemUsd: 0.002 },
  { slug: 'sec-424b2-structured-notes', toolName: 'sec_424b2_structured_notes', pricePerItemUsd: 0.003 },
  { slug: 'ietf-rfc-standards', toolName: 'ietf_rfc_standards', pricePerItemUsd: 0.002 },
  { slug: 'sec-s4-merger-registrations', toolName: 'sec_s4_merger_registrations', pricePerItemUsd: 0.003 },
  { slug: 'defillama-stablecoins-liquidity', toolName: 'defillama_stablecoins_liquidity', pricePerItemUsd: 0.002 },
  { slug: 'treasury-avg-interest-rates', toolName: 'treasury_avg_interest_rates', pricePerItemUsd: 0.002 },
  { slug: 'sec-10-12b-corporate-spinoffs', toolName: 'sec_10_12b_corporate_spinoffs', pricePerItemUsd: 0.003 },
  { slug: 'openfda-drug-shortages', toolName: 'openfda_drug_shortages', pricePerItemUsd: 0.002 },
  { slug: 'github-security-advisories', toolName: 'github_security_advisories', pricePerItemUsd: 0.002 },
  { slug: 'sec-n-px-proxy-votes', toolName: 'sec_n_px_proxy_votes', pricePerItemUsd: 0.003 },
  { slug: 'openfda-cosmetic-events', toolName: 'openfda_cosmetic_events', pricePerItemUsd: 0.002 },
  { slug: 'worldbank-macro-indicators', toolName: 'worldbank_macro_indicators', pricePerItemUsd: 0.002 },
  { slug: 'sec-n-mfp-money-market', toolName: 'sec_n_mfp_money_market', pricePerItemUsd: 0.0035 },
  { slug: 'defillama-protocol-incidents', toolName: 'defillama_protocol_incidents', pricePerItemUsd: 0.002 },
  { slug: 'openfda-tobacco-problems', toolName: 'openfda_tobacco_problems', pricePerItemUsd: 0.002 },
  { slug: 'treasury-daily-yield-curve', toolName: 'treasury_daily_yield_curve', pricePerItemUsd: 0.002 },
  { slug: 'defillama-dex-volumes', toolName: 'defillama_dex_volumes', pricePerItemUsd: 0.002 },
  { slug: 'sec-abs-ee-securitizations', toolName: 'sec_abs_ee_securitizations', pricePerItemUsd: 0.003 },
  { slug: 'sec-n-2-closed-end-funds', toolName: 'sec_n_2_closed_end_funds', pricePerItemUsd: 0.003 },
  { slug: 'noaa-space-weather-alerts', toolName: 'noaa_space_weather_alerts', pricePerItemUsd: 0.002 },
  { slug: 'cran-r-packages-analytics', toolName: 'cran_r_packages_analytics', pricePerItemUsd: 0.002 },
  { slug: 'fed-h15-interest-rates', toolName: 'fed_h15_interest_rates', pricePerItemUsd: 0.002 },
  { slug: 'sec-f6-adr-depositary-receipts', toolName: 'sec_f6_adr_depositary_receipts', pricePerItemUsd: 0.003 },
  { slug: 'reactome-biotech-diseases', toolName: 'reactome_biotech_diseases', pricePerItemUsd: 0.002 },
  { slug: 'defillama-fees-revenue', toolName: 'defillama_fees_revenue', pricePerItemUsd: 0.002 },
  { slug: 'sec-497k-fund-prospectuses', toolName: 'sec_497k_fund_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'noaa-ndbc-marine-buoys', toolName: 'noaa_ndbc_marine_buoys', pricePerItemUsd: 0.002 },
  { slug: 'usgs-water-streamflow', toolName: 'usgs_water_streamflow', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-outlays', toolName: 'treasury_mts_outlays', pricePerItemUsd: 0.002 },
  { slug: 'defillama-options-volumes', toolName: 'defillama_options_volumes', pricePerItemUsd: 0.002 },
  { slug: 'treasury-buybacks-operations', toolName: 'treasury_buybacks_operations', pricePerItemUsd: 0.002 },
  { slug: 'sec-n8f-fund-liquidations', toolName: 'sec_n8f_fund_liquidations', pricePerItemUsd: 0.003 },
  { slug: 'sec-40f-canadian-filings', toolName: 'sec_40f_canadian_filings', pricePerItemUsd: 0.003 },
  { slug: 'sec-8a12b-exchange-listings', toolName: 'sec_8a12b_exchange_listings', pricePerItemUsd: 0.003 },
  { slug: 'sec-n14-fund-mergers', toolName: 'sec_n14_fund_mergers', pricePerItemUsd: 0.003 },
  { slug: 'treasury-historical-debt', toolName: 'treasury_historical_debt', pricePerItemUsd: 0.002 },
  { slug: 'sec-s8-employee-equity-plans', toolName: 'sec_s8_employee_equity_plans', pricePerItemUsd: 0.003 },
  { slug: 'aviationweather-sigmet-hazards', toolName: 'aviationweather_sigmet_hazards', pricePerItemUsd: 0.002 },
  { slug: 'sec-11k-benefit-plan-reports', toolName: 'sec_11k_benefit_plan_reports', pricePerItemUsd: 0.003 },
  { slug: 'openfda-device-classification', toolName: 'openfda_device_classification', pricePerItemUsd: 0.002 },
  { slug: 'sec-pre14a-proxy-contests', toolName: 'sec_pre14a_proxy_contests', pricePerItemUsd: 0.003 },
  { slug: 'sec-form3-initial-insiders', toolName: 'sec_form3_initial_insiders', pricePerItemUsd: 0.0035 },
  { slug: 'treasury-mspd-debt-summary', toolName: 'treasury_mspd_debt_summary', pricePerItemUsd: 0.002 },
  { slug: 'sec-sc14d9-takeover-defense', toolName: 'sec_sc14d9_takeover_defense', pricePerItemUsd: 0.003 },
  { slug: 'treasury-debt-to-penny', toolName: 'treasury_debt_to_penny', pricePerItemUsd: 0.002 },
  { slug: 'defillama-chains-tvl', toolName: 'defillama_chains_tvl', pricePerItemUsd: 0.002 },
  { slug: 'openfda-device-pma', toolName: 'openfda_device_pma', pricePerItemUsd: 0.002 },
  { slug: 'sec-sd-conflict-minerals', toolName: 'sec_sd_conflict_minerals', pricePerItemUsd: 0.003 },
  { slug: 'sec-10ka-restatements', toolName: 'sec_10ka_restatements', pricePerItemUsd: 0.003 },
  { slug: 'openfda-device-udi', toolName: 'openfda_device_udi', pricePerItemUsd: 0.002 },
  { slug: 'treasury-interest-expense', toolName: 'treasury_interest_expense', pricePerItemUsd: 0.002 },
  { slug: 'sec-424b3-merger-prospectuses', toolName: 'sec_424b3_merger_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'sec-6k-foreign-current-reports', toolName: 'sec_6k_foreign_current_reports', pricePerItemUsd: 0.003 },
  { slug: 'sec-20f-foreign-annual-reports', toolName: 'sec_20f_foreign_annual_reports', pricePerItemUsd: 0.003 },
  { slug: 'sec-posam-effective-amendments', toolName: 'sec_posam_effective_amendments', pricePerItemUsd: 0.003 },
  { slug: 'sec-424b4-final-prospectuses', toolName: 'sec_424b4_final_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'sec-fwp-deal-prospectuses', toolName: 'sec_fwp_deal_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'defillama-stablecoin-chains', toolName: 'defillama_stablecoin_chains', pricePerItemUsd: 0.002 },
  { slug: 'sec-defm14a-merger-proxies', toolName: 'sec_defm14a_merger_proxies', pricePerItemUsd: 0.003 },
  { slug: 'sec-485bpos-etf-prospectuses', toolName: 'sec_485bpos_etf_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mts-receipts', toolName: 'treasury_mts_receipts', pricePerItemUsd: 0.002 },
  { slug: 'sec-s11-reit-registrations', toolName: 'sec_s11_reit_registrations', pricePerItemUsd: 0.003 },
  { slug: 'sec-def14c-info-statements', toolName: 'sec_def14c_info_statements', pricePerItemUsd: 0.003 },
  { slug: 'sec-f10-canadian-registrations', toolName: 'sec_f10_canadian_registrations', pricePerItemUsd: 0.003 },
  { slug: 'sec-24f2nt-fund-sales', toolName: 'sec_24f2nt_fund_sales', pricePerItemUsd: 0.003 },
  { slug: 'sec-x17a5-broker-dealers', toolName: 'sec_x17a5_broker_dealers', pricePerItemUsd: 0.003 },
  { slug: 'sec-1k-rega-annuals', toolName: 'sec_1k_rega_annuals', pricePerItemUsd: 0.003 },
  { slug: 'sec-10d-abs-distributions', toolName: 'sec_10d_abs_distributions', pricePerItemUsd: 0.003 },
  { slug: 'treasury-tips-cpi', toolName: 'treasury_tips_cpi', pricePerItemUsd: 0.002 },
  { slug: 'openfda-substance-unii', toolName: 'openfda_substance_unii', pricePerItemUsd: 0.002 },
  { slug: 'sec-1u-rega-events', toolName: 'sec_1u_rega_events', pricePerItemUsd: 0.003 },
  { slug: 'treasury-schedules-fed-debt', toolName: 'treasury_schedules_fed_debt', pricePerItemUsd: 0.002 },
  { slug: 'defillama-stablecoin-prices', toolName: 'defillama_stablecoin_prices', pricePerItemUsd: 0.002 },
  { slug: 'sec-ma-municipal-advisors', toolName: 'sec_ma_municipal_advisors', pricePerItemUsd: 0.003 },
  { slug: 'sec-1z-rega-exits', toolName: 'sec_1z_rega_exits', pricePerItemUsd: 0.003 },
  { slug: 'sec-ta2-transfer-agents', toolName: 'sec_ta2_transfer_agents', pricePerItemUsd: 0.003 },
  { slug: 'treasury-net-cost', toolName: 'treasury_net_cost', pricePerItemUsd: 0.002 },
  { slug: 'sec-497-fund-prospectuses', toolName: 'sec_497_fund_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'sec-cb-crossborder-deals', toolName: 'sec_cb_crossborder_deals', pricePerItemUsd: 0.003 },
  { slug: 'nyfed-soma-holdings', toolName: 'nyfed_soma_holdings', pricePerItemUsd: 0.002 },
  { slug: 'nyfed-repo-operations', toolName: 'nyfed_repo_operations', pricePerItemUsd: 0.002 },
  { slug: 'sec-485apos-etf-launches', toolName: 'sec_485apos_etf_launches', pricePerItemUsd: 0.003 },
  { slug: 'nyfed-primary-dealers', toolName: 'nyfed_primary_dealers', pricePerItemUsd: 0.002 },
  { slug: 'defillama-stablecoin-flows', toolName: 'defillama_stablecoin_flows', pricePerItemUsd: 0.002 },
  { slug: 'sec-f3-foreign-shelves', toolName: 'sec_f3_foreign_shelves', pricePerItemUsd: 0.003 },
  { slug: 'defillama-tvl-history', toolName: 'defillama_tvl_history', pricePerItemUsd: 0.002 },
  { slug: 'sec-s6-uit-trusts', toolName: 'sec_s6_uit_trusts', pricePerItemUsd: 0.003 },
  { slug: 'sec-n54a-bdc-elections', toolName: 'sec_n54a_bdc_elections', pricePerItemUsd: 0.003 },
  { slug: 'hyperliquid-perps-funding', toolName: 'hyperliquid_perps_funding', pricePerItemUsd: 0.002 },
  { slug: 'defillama-dex-aggregators', toolName: 'defillama_dex_aggregators', pricePerItemUsd: 0.002 },
  { slug: 'treasury-gold-reserves', toolName: 'treasury_gold_reserves', pricePerItemUsd: 0.002 },
  { slug: 'treasury-balance-sheets', toolName: 'treasury_balance_sheets', pricePerItemUsd: 0.002 },
  { slug: 'defillama-bridge-aggregators', toolName: 'defillama_bridge_aggregators', pricePerItemUsd: 0.002 },
  { slug: 'sec-n1a-fund-registrations', toolName: 'sec_n1a_fund_registrations', pricePerItemUsd: 0.003 },
  { slug: 'sec-atsn-dark-pools', toolName: 'sec_atsn_dark_pools', pricePerItemUsd: 0.003 },
  { slug: 'okx-perps-open-interest', toolName: 'okx_perps_open_interest', pricePerItemUsd: 0.002 },
  { slug: 'sec-n8a-investment-companies', toolName: 'sec_n8a_investment_companies', pricePerItemUsd: 0.003 },
  { slug: 'dydx-perps-markets', toolName: 'dydx_perps_markets', pricePerItemUsd: 0.002 },
  { slug: 'hyperliquid-spot-markets', toolName: 'hyperliquid_spot_markets', pricePerItemUsd: 0.002 },
  { slug: 'openfda-historical-notices', toolName: 'openfda_historical_notices', pricePerItemUsd: 0.002 },
  { slug: 'gitlab-oss-projects', toolName: 'gitlab_oss_projects', pricePerItemUsd: 0.002 },
  { slug: 'okx-spot-markets', toolName: 'okx_spot_markets', pricePerItemUsd: 0.002 },
  { slug: 'treasury-sb-value', toolName: 'treasury_sb_value', pricePerItemUsd: 0.002 },
  { slug: 'sec-n4-variable-annuities', toolName: 'sec_n4_variable_annuities', pricePerItemUsd: 0.003 },
  { slug: 'fdic-branch-deposits', toolName: 'fdic_branch_deposits', pricePerItemUsd: 0.002 },
  { slug: 'fdic-bank-branches', toolName: 'fdic_bank_branches', pricePerItemUsd: 0.002 },
  { slug: 'fdic-bank-mergers', toolName: 'fdic_bank_mergers', pricePerItemUsd: 0.002 },
  { slug: 'worldbank-development-projects', toolName: 'worldbank_development_projects', pricePerItemUsd: 0.002 },
  { slug: 'sec-10qa-restatements', toolName: 'sec_10qa_restatements', pricePerItemUsd: 0.003 },
  { slug: 'sec-n6-variable-life', toolName: 'sec_n6_variable_life', pricePerItemUsd: 0.003 },
  { slug: 'nyfed-securities-lending', toolName: 'nyfed_securities_lending', pricePerItemUsd: 0.002 },
  { slug: 'sec-15f12b-foreign-exits', toolName: 'sec_15f12b_foreign_exits', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mspd-cusips', toolName: 'treasury_mspd_cusips', pricePerItemUsd: 0.002 },
  { slug: 'fdic-bank-demographics', toolName: 'fdic_bank_demographics', pricePerItemUsd: 0.002 },
  { slug: 'sec-posasr-shelf-amendments', toolName: 'sec_posasr_shelf_amendments', pricePerItemUsd: 0.003 },
  { slug: 'defillama-lsd-staking', toolName: 'defillama_lsd_staking', pricePerItemUsd: 0.002 },
  { slug: 'sec-abs15g-securitizations', toolName: 'sec_abs15g_securitizations', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mspd-debt-limit', toolName: 'treasury_mspd_debt_limit', pricePerItemUsd: 0.002 },
  { slug: 'sec-424b1-prospectuses', toolName: 'sec_424b1_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'sec-f8-f80-canadian-ma', toolName: 'sec_f8_f80_canadian_ma', pricePerItemUsd: 0.003 },
  { slug: 'sec-13fnt-institutional-notices', toolName: 'sec_13fnt_institutional_notices', pricePerItemUsd: 0.003 },
  { slug: 'sec-sf1-sf3-securitizations', toolName: 'sec_sf1_sf3_securitizations', pricePerItemUsd: 0.003 },
  { slug: 'sec-424b8-abs-prospectuses', toolName: 'sec_424b8_abs_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'sec-485bxt-etf-delays', toolName: 'sec_485bxt_etf_delays', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mts-summary', toolName: 'treasury_mts_summary', pricePerItemUsd: 0.002 },
  { slug: 'epa-ghg-emissions-facilities', toolName: 'epa_ghg_emissions_facilities', pricePerItemUsd: 0.002 },
  { slug: 'usgs-monitoring-locations', toolName: 'usgs_monitoring_locations', pricePerItemUsd: 0.002 },
  { slug: 'sec-497vpi-annuity-prospectuses', toolName: 'sec_497vpi_annuity_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'treasury-dts-cash-flows', toolName: 'treasury_dts_cash_flows', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mspd-strips', toolName: 'treasury_mspd_strips', pricePerItemUsd: 0.002 },
  { slug: 'fdic-bank-industry-summary', toolName: 'fdic_bank_industry_summary', pricePerItemUsd: 0.002 },
  { slug: 'sec-n23c-interval-funds', toolName: 'sec_n23c_interval_funds', pricePerItemUsd: 0.003 },
  { slug: 'sec-40app-exemptive-relief', toolName: 'sec_40app_exemptive_relief', pricePerItemUsd: 0.003 },
  { slug: 'treasury-dts-public-debt-ops', toolName: 'treasury_dts_public_debt_ops', pricePerItemUsd: 0.002 },
  { slug: 'bis-central-bank-fx', toolName: 'bis_central_bank_fx', pricePerItemUsd: 0.002 },
  { slug: 'sec-pos462b-upsize-offerings', toolName: 'sec_pos462b_upsize_offerings', pricePerItemUsd: 0.003 },
  { slug: 'sec-40-17f2-custody-audits', toolName: 'sec_40_17f2_custody_audits', pricePerItemUsd: 0.003 },
  { slug: 'nyfed-treasury-operations', toolName: 'nyfed_treasury_operations', pricePerItemUsd: 0.002 },
  { slug: 'ecb-euro-yield-curve', toolName: 'ecb_euro_yield_curve', pricePerItemUsd: 0.002 },
  { slug: 'ecb-estr-benchmark', toolName: 'ecb_estr_benchmark', pricePerItemUsd: 0.002 },
  { slug: 'treasury-dts-tax-refunds', toolName: 'treasury_dts_tax_refunds', pricePerItemUsd: 0.002 },
  { slug: 'sec-mai-muni-reps', toolName: 'sec_mai_muni_reps', pricePerItemUsd: 0.003 },
  { slug: 'sec-n8b2-uit-registrations', toolName: 'sec_n8b2_uit_registrations', pricePerItemUsd: 0.003 },
  { slug: 'sec-t3-trust-indentures', toolName: 'sec_t3_trust_indentures', pricePerItemUsd: 0.003 },
  { slug: 'sec-253g-rega-supplements', toolName: 'sec_253g_rega_supplements', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mts-financing', toolName: 'treasury_mts_financing', pricePerItemUsd: 0.002 },
  { slug: 'sec-s3d-drip-plans', toolName: 'sec_s3d_drip_plans', pricePerItemUsd: 0.003 },
  { slug: 'treasury-dts-tax-deposits', toolName: 'treasury_dts_tax_deposits', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mspd-debt-held-public', toolName: 'treasury_mspd_debt_held_public', pricePerItemUsd: 0.002 },
  { slug: 'sec-form5-annual-insiders', toolName: 'sec_form5_annual_insiders', pricePerItemUsd: 0.003 },
  { slug: 'sec-424b7-resale-prospectuses', toolName: 'sec_424b7_resale_prospectuses', pricePerItemUsd: 0.003 },
  { slug: 'treasury-dts-debt-limit', toolName: 'treasury_dts_debt_limit', pricePerItemUsd: 0.002 },
  { slug: 'treasury-dts-cash-investments', toolName: 'treasury_dts_cash_investments', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-budget-results', toolName: 'treasury_mts_budget_results', pricePerItemUsd: 0.002 },
  { slug: 'sec-delam-ipo-delays', toolName: 'sec_delam_ipo_delays', pricePerItemUsd: 0.003 },
  { slug: 'sec-18k-sovereign-debt', toolName: 'sec_18k_sovereign_debt', pricePerItemUsd: 0.003 },
  { slug: 'sec-497ad-fund-ads', toolName: 'sec_497ad_fund_ads', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mts-receipts-outlays', toolName: 'treasury_mts_receipts_outlays', pricePerItemUsd: 0.002 },
  { slug: 'sec-425-merger-communications', toolName: 'sec_425_merger_communications', pricePerItemUsd: 0.003 },
  { slug: 'treasury-mts-monthly-flow', toolName: 'treasury_mts_monthly_flow', pricePerItemUsd: 0.002 },
  { slug: 'treasury-savings-bonds-pcs', toolName: 'treasury_savings_bonds_pcs', pricePerItemUsd: 0.002 },
  { slug: 'sec-posex-exhibit-amendments', toolName: 'sec_posex_exhibit_amendments', pricePerItemUsd: 0.003 },
  { slug: 'sec-aw-amendment-withdrawals', toolName: 'sec_aw_amendment_withdrawals', pricePerItemUsd: 0.003 },
  { slug: 'treasury-title-xii-advances', toolName: 'treasury_title_xii_advances', pricePerItemUsd: 0.002 },
  { slug: 'sec-497j-fund-certifications', toolName: 'sec_497j_fund_certifications', pricePerItemUsd: 0.003 },
  { slug: 'sec-40-24b2-fund-literature', toolName: 'sec_40_24b2_fund_literature', pricePerItemUsd: 0.003 },
  { slug: 'treasury-slgs-muni-securities', toolName: 'treasury_slgs_muni_securities', pricePerItemUsd: 0.002 },
  { slug: 'sec-ncsrs-semiannual-reports', toolName: 'sec_ncsrs_semiannual_reports', pricePerItemUsd: 0.003 },
  { slug: 'sec-1sa-rega-semiannuals', toolName: 'sec_1sa_rega_semiannuals', pricePerItemUsd: 0.003 },
  { slug: 'treasury-securities-redemptions', toolName: 'treasury_securities_redemptions', pricePerItemUsd: 0.002 },
  { slug: 'sec-car-regcf-annuals', toolName: 'sec_car_regcf_annuals', pricePerItemUsd: 0.003 },
  { slug: 'sec-ta1-transfer-agents', toolName: 'sec_ta1_transfer_agents', pricePerItemUsd: 0.003 },
  { slug: 'treasury-securities-sales-term', toolName: 'treasury_securities_sales_term', pricePerItemUsd: 0.002 },
  { slug: 'treasury-dts-tax-transfers', toolName: 'treasury_dts_tax_transfers', pricePerItemUsd: 0.002 },
  { slug: 'treasury-savings-bonds-mud', toolName: 'treasury_savings_bonds_mud', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-agency-borrowing', toolName: 'treasury_mts_agency_borrowing', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-trust-investments', toolName: 'treasury_mts_trust_investments', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-loan-financing', toolName: 'treasury_mts_loan_financing', pricePerItemUsd: 0.002 },
  { slug: 'treasury-mts-trust-fund-impact', toolName: 'treasury_mts_trust_fund_impact', pricePerItemUsd: 0.002 },
];

const APIFY_ONLY_SCHEMA_KEYS = ['editor', 'prefill', 'enumTitles', 'isSecret', 'schemaVersion', 'title'];

test('Catalog completeness: all 308 Actors present with unique tool names, valid JSON Schemas & store URLs', () => {
  assert.equal(ACTOR_CATALOG.length, 308, 'Expected exactly 308 Actors in catalog');
  assert.equal(META_TOOLS.length, 2, 'Expected exactly 2 helper meta-tools');
  assert.equal(getAllMcpTools().length, 310, 'Expected 310 total MCP tools');

  const slugs = ACTOR_CATALOG.map((a) => a.slug);
  assert.deepEqual(slugs, EXPECTED_308_SLUGS, 'Catalog slugs must match all 308 commercial Actors');

  const toolNames = new Set();
  for (const actor of ACTOR_CATALOG) {
    assert.ok(/^[a-z0-9_]+$/.test(actor.toolName), `Invalid toolName format: ${actor.toolName}`);
    assert.ok(!toolNames.has(actor.toolName), `Duplicate toolName: ${actor.toolName}`);
    toolNames.add(actor.toolName);

    assert.equal(actor.actorId, `${APIFY_USERNAME}/${actor.slug}`);
    assert.equal(actor.apiActorId, `${APIFY_USERNAME}~${actor.slug}`);
    assert.equal(actor.apifyStoreUrl, `https://apify.com/${APIFY_USERNAME}/${actor.slug}`);
    assert.ok(actor.pricePerItemUsd > 0 && actor.pricePerItemUsd < 0.01);
    assert.equal(actor.pricePer1000Usd, Number((actor.pricePerItemUsd * 1000).toFixed(4)));

    // Validate JSON Schema structure and ensure no Apify-only UI keys leak into MCP tool schemas
    assert.equal(actor.inputSchema.type, 'object');
    for (const forbidden of APIFY_ONLY_SCHEMA_KEYS) {
      assert.equal(
        Object.prototype.hasOwnProperty.call(actor.inputSchema, forbidden),
        false,
        `Top-level inputSchema of ${actor.toolName} must not contain Apify-only key "${forbidden}"`
      );
    }
    assert.equal(typeof actor.inputSchema.properties, 'object');
    assert.ok(Object.keys(actor.inputSchema.properties).length > 0);
    for (const [propName, propSchema] of Object.entries(actor.inputSchema.properties)) {
      assert.ok(typeof propSchema.type === 'string' && propSchema.type.length > 0, `Missing type on ${actor.toolName}.${propName}`);
      assert.ok(typeof propSchema.description === 'string' && propSchema.description.length > 0, `Missing description on ${actor.toolName}.${propName}`);
      for (const forbidden of APIFY_ONLY_SCHEMA_KEYS) {
        assert.equal(
          Object.prototype.hasOwnProperty.call(propSchema, forbidden),
          false,
          `Property ${actor.toolName}.${propName} must not contain Apify-only key "${forbidden}"`
        );
      }
      if (propSchema.type === 'array') {
        assert.equal(typeof propSchema.items, 'object', `Array property ${actor.toolName}.${propName} must define items`);
      }
      if (propSchema.enum !== undefined) {
        assert.equal(propSchema.type, 'string', `enum on ${actor.toolName}.${propName} should only be on string fields`);
        assert.ok(Array.isArray(propSchema.enum) && propSchema.enum.length > 0);
      }
    }
    assert.ok(Array.isArray(actor.inputSchema.required));
    for (const reqField of actor.inputSchema.required) {
      assert.ok(
        Object.prototype.hasOwnProperty.call(actor.inputSchema.properties, reqField),
        `Required field "${reqField}" missing from properties of ${actor.toolName}`
      );
    }

    // Lookup helpers work by toolName, slug, and actorId
    assert.equal(getActor(actor.toolName), actor);
    assert.equal(getActor(actor.slug), actor);
    assert.equal(getActor(actor.actorId), actor);
  }

  // Verify all 283 Hard-Protocol Actors specifically
  for (const expected of EXPECTED_283_HARD_PROTOCOL_TOOLS) {
    const actor = getActor(expected.slug);
    assert.ok(actor, `Missing Hard-Protocol Actor: ${expected.slug}`);
    assert.equal(actor.toolName, expected.toolName);
    assert.equal(actor.pricePerItemUsd, expected.pricePerItemUsd);
    assert.deepEqual(actor.inputSchema.required, []);
  }
});

test('MCP JSON-RPC protocol handshake: initialize, notifications/initialized, ping, tools/list (310 tools)', async () => {
  const server = new B2BLeadsMcpServer({ token: 'test_token_123' });

  const initRes = await server.handleMessage({
    jsonrpc: '2.0',
    id: 1,
    method: 'initialize',
    params: {
      protocolVersion: '2024-11-05',
      capabilities: {},
      clientInfo: { name: 'test-client', version: '1.0.0' },
    },
  });

  assert.equal(initRes.jsonrpc, '2.0');
  assert.equal(initRes.id, 1);
  assert.equal(initRes.result.protocolVersion, '2024-11-05');
  assert.equal(initRes.result.serverInfo.name, '@murmuring-booth/b2b-leads-mcp');
  assert.deepEqual(initRes.result.capabilities.tools, { listChanged: false });

  const notifRes = await server.handleMessage({
    jsonrpc: '2.0',
    method: 'notifications/initialized',
  });
  assert.equal(notifRes, null, 'Notifications must not return a JSON-RPC response');
  assert.equal(server.initialized, true);

  const pingRes = await server.handleMessage({
    jsonrpc: '2.0',
    id: 2,
    method: 'ping',
  });
  assert.deepEqual(pingRes, { jsonrpc: '2.0', id: 2, result: {} });

  const listRes = await server.handleMessage({
    jsonrpc: '2.0',
    id: 3,
    method: 'tools/list',
  });
  assert.equal(listRes.id, 3);
  assert.equal(listRes.result.tools.length, 310);
  const names = listRes.result.tools.map((t) => t.name);
  assert.ok(names.includes('list_b2b_lead_tools'));
  assert.ok(names.includes('estimate_b2b_lead_cost'));
  assert.ok(names.includes('sec_form_d_startup_leads'));
  assert.ok(names.includes('shopify_leads_catalog'));
  for (const expected of EXPECTED_283_HARD_PROTOCOL_TOOLS) {
    assert.ok(names.includes(expected.toolName), `tools/list missing ${expected.toolName}`);
  }
});

test('MCP meta-tools: list_b2b_lead_tools & estimate_b2b_lead_cost', async () => {
  const server = new B2BLeadsMcpServer({ token: 'test_token_123' });

  // 1. list_b2b_lead_tools filtered by query
  const listCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 10,
    method: 'tools/call',
    params: {
      name: 'list_b2b_lead_tools',
      arguments: { query: 'shopify' },
    },
  });
  assert.equal(listCall.result.isError, false);
  const listData = JSON.parse(listCall.result.content[0].text);
  assert.equal(listData.totalAvailable, 308);
  assert.equal(listData.matchedCount, 1);
  assert.equal(listData.tools[0].toolName, 'shopify_leads_catalog');

  // 2. estimate_b2b_lead_cost (existing + new Hard-Protocol tool)
  const estCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 11,
    method: 'tools/call',
    params: {
      name: 'estimate_b2b_lead_cost',
      arguments: { toolName: 'sec_form_d_startup_leads', itemCount: 2000 },
    },
  });
  assert.equal(estCall.result.isError, false);
  const estData = JSON.parse(estCall.result.content[0].text);
  assert.equal(estData.actorId, 'murmuring_booth/sec-form-d-startup-leads');
  assert.equal(estData.pricePerItemUsd, 0.0025);
  assert.equal(estData.pricePer1000Usd, 2.5);
  assert.equal(estData.estimatedUsd, 5);
  assert.equal(estData.formattedEstimate, '$5.0000');

  const estHardCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 12,
    method: 'tools/call',
    params: {
      name: 'estimate_b2b_lead_cost',
      arguments: { toolName: 'sec_13f_hedge_fund_holdings', itemCount: 1000 },
    },
  });
  assert.equal(estHardCall.result.isError, false);
  const estHardData = JSON.parse(estHardCall.result.content[0].text);
  assert.equal(estHardData.actorId, 'murmuring_booth/sec-13f-hedge-fund-holdings');
  assert.equal(estHardData.pricePerItemUsd, 0.0035);
  assert.equal(estHardData.pricePer1000Usd, 3.5);
  assert.equal(estHardData.estimatedUsd, 3.5);
  assert.equal(estHardData.formattedEstimate, '$3.5000');

  const estBiotechCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 13,
    method: 'tools/call',
    params: {
      name: 'estimate_b2b_lead_cost',
      arguments: { toolName: 'clinicaltrials_gov_biotech', itemCount: 1000 },
    },
  });
  assert.equal(estBiotechCall.result.isError, false);
  const estBiotechData = JSON.parse(estBiotechCall.result.content[0].text);
  assert.equal(estBiotechData.actorId, 'murmuring_booth/clinicaltrials-gov-biotech');
  assert.equal(estBiotechData.pricePerItemUsd, 0.004);
  assert.equal(estBiotechData.pricePer1000Usd, 4);
  assert.equal(estBiotechData.estimatedUsd, 4);
  assert.equal(estBiotechData.formattedEstimate, '$4.0000');

  const estNihBiomedCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 14,
    method: 'tools/call',
    params: {
      name: 'estimate_b2b_lead_cost',
      arguments: { toolName: 'nih_reporter_biomed_grants', itemCount: 1000 },
    },
  });
  assert.equal(estNihBiomedCall.result.isError, false);
  const estNihBiomedData = JSON.parse(estNihBiomedCall.result.content[0].text);
  assert.equal(estNihBiomedData.actorId, 'murmuring_booth/nih-reporter-biomed-grants');
  assert.equal(estNihBiomedData.pricePerItemUsd, 0.0025);
  assert.equal(estNihBiomedData.pricePer1000Usd, 2.5);
  assert.equal(estNihBiomedData.estimatedUsd, 2.5);
  assert.equal(estNihBiomedData.formattedEstimate, '$2.5000');

  const estGleifCall = await server.handleMessage({
    jsonrpc: '2.0',
    id: 15,
    method: 'tools/call',
    params: {
      name: 'estimate_b2b_lead_cost',
      arguments: { toolName: 'gleif_corporate_lei_graph', itemCount: 500 },
    },
  });
  assert.equal(estGleifCall.result.isError, false);
  const estGleifData = JSON.parse(estGleifCall.result.content[0].text);
  assert.equal(estGleifData.actorId, 'murmuring_booth/gleif-corporate-lei-graph');
  assert.equal(estGleifData.pricePerItemUsd, 0.002);
  assert.equal(estGleifData.pricePer1000Usd, 2);
  assert.equal(estGleifData.estimatedUsd, 1);
  assert.equal(estGleifData.formattedEstimate, '$1.0000');

  const wave4Tools = [
    ['openfda_drugs_approvals_nda', 'murmuring_booth/openfda-drugs-approvals-nda'],
    ['sec_s1_ipo_filings', 'murmuring_booth/sec-s1-ipo-filings'],
    ['usgs_earthquakes_catastrophe', 'murmuring_booth/usgs-earthquakes-catastrophe'],
    ['huggingface_models_spaces_intel', 'murmuring_booth/huggingface-models-spaces-intel'],
    ['osv_supply_chain_vuln_intel', 'murmuring_booth/osv-supply-chain-vuln-intel'],
    ['openfda_faers_drug_events', 'murmuring_booth/openfda-faers-drug-events'],
  ];
  for (const [idx, [toolName, actorId]] of wave4Tools.entries()) {
    const estWave4Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 16 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave4Call.result.isError, false);
    const estWave4Data = JSON.parse(estWave4Call.result.content[0].text);
    assert.equal(estWave4Data.actorId, actorId);
    assert.equal(estWave4Data.pricePerItemUsd, 0.002);
    assert.equal(estWave4Data.pricePer1000Usd, 2);
    assert.equal(estWave4Data.estimatedUsd, 2);
    assert.equal(estWave4Data.formattedEstimate, '$2.0000');
  }

  const wave6Tools = [
    ['npm_registry_maintainer_leads', 'murmuring_booth/npm-registry-maintainer-leads'],
    ['sec_10k_10q_filings', 'murmuring_booth/sec-10k-10q-filings'],
    ['pubchem_pharma_compounds', 'murmuring_booth/pubchem-pharma-compounds'],
  ];
  for (const [idx, [toolName, actorId]] of wave6Tools.entries()) {
    const estWave6Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 22 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave6Call.result.isError, false);
    const estWave6Data = JSON.parse(estWave6Call.result.content[0].text);
    assert.equal(estWave6Data.actorId, actorId);
    assert.equal(estWave6Data.pricePerItemUsd, 0.002);
    assert.equal(estWave6Data.pricePer1000Usd, 2);
    assert.equal(estWave6Data.estimatedUsd, 2);
    assert.equal(estWave6Data.formattedEstimate, '$2.0000');
  }

  const wave7Tools = [
    ['sec_13d_activist_holdings', 'murmuring_booth/sec-13d-activist-holdings', 0.003, 3, '$3.0000'],
    ['crates_io_rust_ecosystem', 'murmuring_booth/crates-io-rust-ecosystem', 0.002, 2, '$2.0000'],
    ['ror_research_org_graph', 'murmuring_booth/ror-research-org-graph', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave7Tools.entries()) {
    const estWave7Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 25 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave7Call.result.isError, false);
    const estWave7Data = JSON.parse(estWave7Call.result.content[0].text);
    assert.equal(estWave7Data.actorId, actorId);
    assert.equal(estWave7Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave7Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave7Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave7Data.formattedEstimate, formattedEstimate);
  }

  const wave8Tools = [
    ['sec_def14a_proxy_comp', 'murmuring_booth/sec-def14a-proxy-comp', 0.002, 2, '$2.0000'],
    ['dockerhub_container_intel', 'murmuring_booth/dockerhub-container-intel', 0.002, 2, '$2.0000'],
    ['nuget_dotnet_packages', 'murmuring_booth/nuget-dotnet-packages', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave8Tools.entries()) {
    const estWave8Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 28 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave8Call.result.isError, false);
    const estWave8Data = JSON.parse(estWave8Call.result.content[0].text);
    assert.equal(estWave8Data.actorId, actorId);
    assert.equal(estWave8Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave8Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave8Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave8Data.formattedEstimate, formattedEstimate);
  }

  const wave9Tools = [
    ['nhtsa_vehicle_recalls', 'murmuring_booth/nhtsa-vehicle-recalls', 0.002, 2, '$2.0000'],
    ['wikimedia_brand_attention', 'murmuring_booth/wikimedia-brand-attention', 0.002, 2, '$2.0000'],
    ['rubygems_maintainer_leads', 'murmuring_booth/rubygems-maintainer-leads', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave9Tools.entries()) {
    const estWave9Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 31 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave9Call.result.isError, false);
    const estWave9Data = JSON.parse(estWave9Call.result.content[0].text);
    assert.equal(estWave9Data.actorId, actorId);
    assert.equal(estWave9Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave9Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave9Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave9Data.formattedEstimate, formattedEstimate);
  }

  const wave10Tools = [
    ['pypistats_python_downloads', 'murmuring_booth/pypistats-python-downloads', 0.002, 2, '$2.0000'],
    ['defillama_protocols_tvl', 'murmuring_booth/defillama-protocols-tvl', 0.002, 2, '$2.0000'],
    ['nasa_eonet_natural_hazards', 'murmuring_booth/nasa-eonet-natural-hazards', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave10Tools.entries()) {
    const estWave10Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 34 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave10Call.result.isError, false);
    const estWave10Data = JSON.parse(estWave10Call.result.content[0].text);
    assert.equal(estWave10Data.actorId, actorId);
    assert.equal(estWave10Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave10Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave10Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave10Data.formattedEstimate, formattedEstimate);
  }

  const wave11Tools = [
    ['dexscreener_token_pools', 'murmuring_booth/dexscreener-token-pools', 0.002, 2, '$2.0000'],
    ['imf_weo_macro_forecasts', 'murmuring_booth/imf-weo-macro-forecasts', 0.002, 2, '$2.0000'],
    ['hackernews_yc_hiring_launches', 'murmuring_booth/hackernews-yc-hiring-launches', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave11Tools.entries()) {
    const estWave11Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 37 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave11Call.result.isError, false);
    const estWave11Data = JSON.parse(estWave11Call.result.content[0].text);
    assert.equal(estWave11Data.actorId, actorId);
    assert.equal(estWave11Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave11Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave11Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave11Data.formattedEstimate, formattedEstimate);
  }

  const wave12Tools = [
    ['sec_form_c_crowdfunding', 'murmuring_booth/sec-form-c-crowdfunding', 0.0035, 3.5, '$3.5000'],
    ['openfda_device_510k', 'murmuring_booth/openfda-device-510k', 0.002, 2, '$2.0000'],
    ['geckoterminal_dex_pools', 'murmuring_booth/geckoterminal-dex-pools', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave12Tools.entries()) {
    const estWave12Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 40 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave12Call.result.isError, false);
    const estWave12Data = JSON.parse(estWave12Call.result.content[0].text);
    assert.equal(estWave12Data.actorId, actorId);
    assert.equal(estWave12Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave12Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave12Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave12Data.formattedEstimate, formattedEstimate);
  }

  const wave13Tools = [
    ['kraken_spot_markets', 'murmuring_booth/kraken-spot-markets', 0.002, 2, '$2.0000'],
    ['orcid_research_scholars', 'murmuring_booth/orcid-research-scholars', 0.002, 2, '$2.0000'],
    ['zenodo_open_research', 'murmuring_booth/zenodo-open-research', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave13Tools.entries()) {
    const estWave13Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 43 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave13Call.result.isError, false);
    const estWave13Data = JSON.parse(estWave13Call.result.content[0].text);
    assert.equal(estWave13Data.actorId, actorId);
    assert.equal(estWave13Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave13Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave13Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave13Data.formattedEstimate, formattedEstimate);
  }

  const wave14Tools = [
    ['deps_dev_openssf_intel', 'murmuring_booth/deps-dev-openssf-intel', 0.003, 3, '$3.0000'],
    ['openfda_food_enforcement', 'murmuring_booth/openfda-food-enforcement', 0.002, 2, '$2.0000'],
    ['nws_active_weather_alerts', 'murmuring_booth/nws-active-weather-alerts', 0.002, 2, '$2.0000'],
    ['coinbase_spot_market', 'murmuring_booth/coinbase-spot-market', 0.002, 2, '$2.0000'],
    ['aviationweather_metar_ops', 'murmuring_booth/aviationweather-metar-ops', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave14Tools.entries()) {
    const estWave14Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 46 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave14Call.result.isError, false);
    const estWave14Data = JSON.parse(estWave14Call.result.content[0].text);
    assert.equal(estWave14Data.actorId, actorId);
    assert.equal(estWave14Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave14Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave14Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave14Data.formattedEstimate, formattedEstimate);
  }

  const wave15Tools = [
    ['sec_form_144_insider_sales', 'murmuring_booth/sec-form-144-insider-sales', 0.0035, 3.5, '$3.5000'],
    ['frankfurter_ecb_fx_rates', 'murmuring_booth/frankfurter-ecb-fx-rates', 0.002, 2, '$2.0000'],
    ['apple_podcasts_top_charts', 'murmuring_booth/apple-podcasts-top-charts', 0.002, 2, '$2.0000'],
    ['sec_reg_a_offerings', 'murmuring_booth/sec-reg-a-offerings', 0.0035, 3.5, '$3.5000'],
    ['nyfed_reference_rates', 'murmuring_booth/nyfed-reference-rates', 0.002, 2, '$2.0000'],
    ['kraken_futures_funding', 'murmuring_booth/kraken-futures-funding', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave15Tools.entries()) {
    const estWave15Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 51 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave15Call.result.isError, false);
    const estWave15Data = JSON.parse(estWave15Call.result.content[0].text);
    assert.equal(estWave15Data.actorId, actorId);
    assert.equal(estWave15Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave15Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave15Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave15Data.formattedEstimate, formattedEstimate);
  }

  const wave16Tools = [
    ['sec_nport_fund_holdings', 'murmuring_booth/sec-nport-fund-holdings', 0.0035, 3.5, '$3.5000'],
    ['deribit_crypto_options_iv', 'murmuring_booth/deribit-crypto-options-iv', 0.002, 2, '$2.0000'],
    ['packagist_php_packages', 'murmuring_booth/packagist-php-packages', 0.002, 2, '$2.0000'],
    ['openfda_ndc_directory', 'murmuring_booth/openfda-ndc-directory', 0.002, 2, '$2.0000'],
    ['openfda_animal_vet_events', 'murmuring_booth/openfda-animal-vet-events', 0.002, 2, '$2.0000'],
    ['homebrew_cli_analytics', 'murmuring_booth/homebrew-cli-analytics', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave16Tools.entries()) {
    const estWave16Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 57 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave16Call.result.isError, false);
    const estWave16Data = JSON.parse(estWave16Call.result.content[0].text);
    assert.equal(estWave16Data.actorId, actorId);
    assert.equal(estWave16Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave16Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave16Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave16Data.formattedEstimate, formattedEstimate);
  }

  const wave17Tools = [
    ['sec_n_cen_fund_census', 'murmuring_booth/sec-n-cen-fund-census', 0.0035, 3.5, '$3.5000'],
    ['treasury_debt_auctions', 'murmuring_booth/treasury-debt-auctions', 0.002, 2, '$2.0000'],
    ['epa_tri_facilities', 'murmuring_booth/epa-tri-facilities', 0.002, 2, '$2.0000'],
    ['fdic_bank_failures', 'murmuring_booth/fdic-bank-failures', 0.002, 2, '$2.0000'],
    ['sec_nt_late_filings', 'murmuring_booth/sec-nt-late-filings', 0.003, 3, '$3.0000'],
    ['hex_elixir_packages', 'murmuring_booth/hex-elixir-packages', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave17Tools.entries()) {
    const estWave17Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 63 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave17Call.result.isError, false);
    const estWave17Data = JSON.parse(estWave17Call.result.content[0].text);
    assert.equal(estWave17Data.actorId, actorId);
    assert.equal(estWave17Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave17Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave17Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave17Data.formattedEstimate, formattedEstimate);
  }

  const wave18Tools = [
    ['polymarket_prediction_markets', 'murmuring_booth/polymarket-prediction-markets', 0.002, 2, '$2.0000'],
    ['kalshi_prediction_markets', 'murmuring_booth/kalshi-prediction-markets', 0.002, 2, '$2.0000'],
    ['sec_25_nse_delistings', 'murmuring_booth/sec-25-nse-delistings', 0.003, 3, '$3.0000'],
    ['openfda_drug_enforcement', 'murmuring_booth/openfda-drug-enforcement', 0.002, 2, '$2.0000'],
    ['treasury_tga_liquidity', 'murmuring_booth/treasury-tga-liquidity', 0.002, 2, '$2.0000'],
    ['sec_s3_shelf_registrations', 'murmuring_booth/sec-s3-shelf-registrations', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave18Tools.entries()) {
    const estWave18Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 69 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave18Call.result.isError, false);
    const estWave18Data = JSON.parse(estWave18Call.result.content[0].text);
    assert.equal(estWave18Data.actorId, actorId);
    assert.equal(estWave18Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave18Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave18Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave18Data.formattedEstimate, formattedEstimate);
  }

  const wave19Tools = [
    ['openfda_device_recalls', 'murmuring_booth/openfda-device-recalls', 0.002, 2, '$2.0000'],
    ['openfda_food_adverse_events', 'murmuring_booth/openfda-food-adverse-events', 0.002, 2, '$2.0000'],
    ['sec_form_15_deregistrations', 'murmuring_booth/sec-form-15-deregistrations', 0.003, 3, '$3.0000'],
    ['nhtsa_safety_complaints', 'murmuring_booth/nhtsa-safety-complaints', 0.002, 2, '$2.0000'],
    ['uniprot_biotech_proteins', 'murmuring_booth/uniprot-biotech-proteins', 0.002, 2, '$2.0000'],
    ['sec_rw_withdrawn_offerings', 'murmuring_booth/sec-rw-withdrawn-offerings', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave19Tools.entries()) {
    const estWave19Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 75 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave19Call.result.isError, false);
    const estWave19Data = JSON.parse(estWave19Call.result.content[0].text);
    assert.equal(estWave19Data.actorId, actorId);
    assert.equal(estWave19Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave19Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave19Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave19Data.formattedEstimate, formattedEstimate);
  }

  const wave20Tools = [
    ['sec_tender_offers_mna', 'murmuring_booth/sec-tender-offers-mna', 0.0035, 3.5, '$3.5000'],
    ['openfda_drug_labels', 'murmuring_booth/openfda-drug-labels', 0.002, 2, '$2.0000'],
    ['treasury_rates_of_exchange', 'murmuring_booth/treasury-rates-of-exchange', 0.002, 2, '$2.0000'],
    ['noaa_coops_marine_tides', 'murmuring_booth/noaa-coops-marine-tides', 0.002, 2, '$2.0000'],
    ['sec_ncsr_fund_reports', 'murmuring_booth/sec-ncsr-fund-reports', 0.003, 3, '$3.0000'],
    ['openlibrary_books_catalog', 'murmuring_booth/openlibrary-books-catalog', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave20Tools.entries()) {
    const estWave20Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 81 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave20Call.result.isError, false);
    const estWave20Data = JSON.parse(estWave20Call.result.content[0].text);
    assert.equal(estWave20Data.actorId, actorId);
    assert.equal(estWave20Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave20Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave20Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave20Data.formattedEstimate, formattedEstimate);
  }

  const wave21Tools = [
    ['sec_f1_foreign_ipo', 'murmuring_booth/sec-f1-foreign-ipo', 0.003, 3, '$3.0000'],
    ['sec_424b5_equity_offerings', 'murmuring_booth/sec-424b5-equity-offerings', 0.003, 3, '$3.0000'],
    ['datacite_research_dois', 'murmuring_booth/datacite-research-dois', 0.002, 2, '$2.0000'],
    ['mempool_bitcoin_network', 'murmuring_booth/mempool-bitcoin-network', 0.002, 2, '$2.0000'],
    ['sec_424b2_structured_notes', 'murmuring_booth/sec-424b2-structured-notes', 0.003, 3, '$3.0000'],
    ['ietf_rfc_standards', 'murmuring_booth/ietf-rfc-standards', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave21Tools.entries()) {
    const estWave21Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 87 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave21Call.result.isError, false);
    const estWave21Data = JSON.parse(estWave21Call.result.content[0].text);
    assert.equal(estWave21Data.actorId, actorId);
    assert.equal(estWave21Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave21Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave21Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave21Data.formattedEstimate, formattedEstimate);
  }

  const wave22Tools = [
    ['sec_s4_merger_registrations', 'murmuring_booth/sec-s4-merger-registrations', 0.003, 3, '$3.0000'],
    ['defillama_stablecoins_liquidity', 'murmuring_booth/defillama-stablecoins-liquidity', 0.002, 2, '$2.0000'],
    ['treasury_avg_interest_rates', 'murmuring_booth/treasury-avg-interest-rates', 0.002, 2, '$2.0000'],
    ['sec_10_12b_corporate_spinoffs', 'murmuring_booth/sec-10-12b-corporate-spinoffs', 0.003, 3, '$3.0000'],
    ['openfda_drug_shortages', 'murmuring_booth/openfda-drug-shortages', 0.002, 2, '$2.0000'],
    ['github_security_advisories', 'murmuring_booth/github-security-advisories', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave22Tools.entries()) {
    const estWave22Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 93 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave22Call.result.isError, false);
    const estWave22Data = JSON.parse(estWave22Call.result.content[0].text);
    assert.equal(estWave22Data.actorId, actorId);
    assert.equal(estWave22Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave22Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave22Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave22Data.formattedEstimate, formattedEstimate);
  }

  const wave23Tools = [
    ['sec_n_px_proxy_votes', 'murmuring_booth/sec-n-px-proxy-votes', 0.003, 3, '$3.0000'],
    ['openfda_cosmetic_events', 'murmuring_booth/openfda-cosmetic-events', 0.002, 2, '$2.0000'],
    ['worldbank_macro_indicators', 'murmuring_booth/worldbank-macro-indicators', 0.002, 2, '$2.0000'],
    ['sec_n_mfp_money_market', 'murmuring_booth/sec-n-mfp-money-market', 0.0035, 3.5, '$3.5000'],
    ['defillama_protocol_incidents', 'murmuring_booth/defillama-protocol-incidents', 0.002, 2, '$2.0000'],
    ['openfda_tobacco_problems', 'murmuring_booth/openfda-tobacco-problems', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave23Tools.entries()) {
    const estWave23Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 99 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave23Call.result.isError, false);
    const estWave23Data = JSON.parse(estWave23Call.result.content[0].text);
    assert.equal(estWave23Data.actorId, actorId);
    assert.equal(estWave23Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave23Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave23Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave23Data.formattedEstimate, formattedEstimate);
  }

  const wave24Tools = [
    ['treasury_daily_yield_curve', 'murmuring_booth/treasury-daily-yield-curve', 0.002, 2, '$2.0000'],
    ['defillama_dex_volumes', 'murmuring_booth/defillama-dex-volumes', 0.002, 2, '$2.0000'],
    ['sec_abs_ee_securitizations', 'murmuring_booth/sec-abs-ee-securitizations', 0.003, 3, '$3.0000'],
    ['sec_n_2_closed_end_funds', 'murmuring_booth/sec-n-2-closed-end-funds', 0.003, 3, '$3.0000'],
    ['noaa_space_weather_alerts', 'murmuring_booth/noaa-space-weather-alerts', 0.002, 2, '$2.0000'],
    ['cran_r_packages_analytics', 'murmuring_booth/cran-r-packages-analytics', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave24Tools.entries()) {
    const estWave24Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 105 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave24Call.result.isError, false);
    const estWave24Data = JSON.parse(estWave24Call.result.content[0].text);
    assert.equal(estWave24Data.actorId, actorId);
    assert.equal(estWave24Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave24Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave24Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave24Data.formattedEstimate, formattedEstimate);
  }

  const wave25Tools = [
    ['fed_h15_interest_rates', 'murmuring_booth/fed-h15-interest-rates', 0.002, 2, '$2.0000'],
    ['sec_f6_adr_depositary_receipts', 'murmuring_booth/sec-f6-adr-depositary-receipts', 0.003, 3, '$3.0000'],
    ['reactome_biotech_diseases', 'murmuring_booth/reactome-biotech-diseases', 0.002, 2, '$2.0000'],
    ['defillama_fees_revenue', 'murmuring_booth/defillama-fees-revenue', 0.002, 2, '$2.0000'],
    ['sec_497k_fund_prospectuses', 'murmuring_booth/sec-497k-fund-prospectuses', 0.003, 3, '$3.0000'],
    ['noaa_ndbc_marine_buoys', 'murmuring_booth/noaa-ndbc-marine-buoys', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave25Tools.entries()) {
    const estWave25Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 111 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave25Call.result.isError, false);
    const estWave25Data = JSON.parse(estWave25Call.result.content[0].text);
    assert.equal(estWave25Data.actorId, actorId);
    assert.equal(estWave25Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave25Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave25Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave25Data.formattedEstimate, formattedEstimate);
  }

  const wave26Tools = [
    ['usgs_water_streamflow', 'murmuring_booth/usgs-water-streamflow', 0.002, 2, '$2.0000'],
    ['treasury_mts_outlays', 'murmuring_booth/treasury-mts-outlays', 0.002, 2, '$2.0000'],
    ['defillama_options_volumes', 'murmuring_booth/defillama-options-volumes', 0.002, 2, '$2.0000'],
    ['treasury_buybacks_operations', 'murmuring_booth/treasury-buybacks-operations', 0.002, 2, '$2.0000'],
    ['sec_n8f_fund_liquidations', 'murmuring_booth/sec-n8f-fund-liquidations', 0.003, 3, '$3.0000'],
    ['sec_40f_canadian_filings', 'murmuring_booth/sec-40f-canadian-filings', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave26Tools.entries()) {
    const estWave26Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 117 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave26Call.result.isError, false);
    const estWave26Data = JSON.parse(estWave26Call.result.content[0].text);
    assert.equal(estWave26Data.actorId, actorId);
    assert.equal(estWave26Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave26Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave26Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave26Data.formattedEstimate, formattedEstimate);
  }

  const wave27Tools = [
    ['sec_8a12b_exchange_listings', 'murmuring_booth/sec-8a12b-exchange-listings', 0.003, 3, '$3.0000'],
    ['sec_n14_fund_mergers', 'murmuring_booth/sec-n14-fund-mergers', 0.003, 3, '$3.0000'],
    ['treasury_historical_debt', 'murmuring_booth/treasury-historical-debt', 0.002, 2, '$2.0000'],
    ['sec_s8_employee_equity_plans', 'murmuring_booth/sec-s8-employee-equity-plans', 0.003, 3, '$3.0000'],
    ['aviationweather_sigmet_hazards', 'murmuring_booth/aviationweather-sigmet-hazards', 0.002, 2, '$2.0000'],
    ['sec_11k_benefit_plan_reports', 'murmuring_booth/sec-11k-benefit-plan-reports', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave27Tools.entries()) {
    const estWave27Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 123 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave27Call.result.isError, false);
    const estWave27Data = JSON.parse(estWave27Call.result.content[0].text);
    assert.equal(estWave27Data.actorId, actorId);
    assert.equal(estWave27Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave27Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave27Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave27Data.formattedEstimate, formattedEstimate);
  }

  const wave28Tools = [
    ['openfda_device_classification', 'murmuring_booth/openfda-device-classification', 0.002, 2, '$2.0000'],
    ['sec_pre14a_proxy_contests', 'murmuring_booth/sec-pre14a-proxy-contests', 0.003, 3, '$3.0000'],
    ['sec_form3_initial_insiders', 'murmuring_booth/sec-form3-initial-insiders', 0.0035, 3.5, '$3.5000'],
    ['treasury_mspd_debt_summary', 'murmuring_booth/treasury-mspd-debt-summary', 0.002, 2, '$2.0000'],
    ['sec_sc14d9_takeover_defense', 'murmuring_booth/sec-sc14d9-takeover-defense', 0.003, 3, '$3.0000'],
    ['treasury_debt_to_penny', 'murmuring_booth/treasury-debt-to-penny', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave28Tools.entries()) {
    const estWave28Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 129 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave28Call.result.isError, false);
    const estWave28Data = JSON.parse(estWave28Call.result.content[0].text);
    assert.equal(estWave28Data.actorId, actorId);
    assert.equal(estWave28Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave28Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave28Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave28Data.formattedEstimate, formattedEstimate);
  }

  const wave29Tools = [
    ['defillama_chains_tvl', 'murmuring_booth/defillama-chains-tvl', 0.002, 2, '$2.0000'],
    ['openfda_device_pma', 'murmuring_booth/openfda-device-pma', 0.002, 2, '$2.0000'],
    ['sec_sd_conflict_minerals', 'murmuring_booth/sec-sd-conflict-minerals', 0.003, 3, '$3.0000'],
    ['sec_10ka_restatements', 'murmuring_booth/sec-10ka-restatements', 0.003, 3, '$3.0000'],
    ['openfda_device_udi', 'murmuring_booth/openfda-device-udi', 0.002, 2, '$2.0000'],
    ['treasury_interest_expense', 'murmuring_booth/treasury-interest-expense', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave29Tools.entries()) {
    const estWave29Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 135 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave29Call.result.isError, false);
    const estWave29Data = JSON.parse(estWave29Call.result.content[0].text);
    assert.equal(estWave29Data.actorId, actorId);
    assert.equal(estWave29Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave29Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave29Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave29Data.formattedEstimate, formattedEstimate);
  }

  const wave30Tools = [
    ['sec_424b3_merger_prospectuses', 'murmuring_booth/sec-424b3-merger-prospectuses', 0.003, 3, '$3.0000'],
    ['sec_6k_foreign_current_reports', 'murmuring_booth/sec-6k-foreign-current-reports', 0.003, 3, '$3.0000'],
    ['sec_20f_foreign_annual_reports', 'murmuring_booth/sec-20f-foreign-annual-reports', 0.003, 3, '$3.0000'],
    ['sec_posam_effective_amendments', 'murmuring_booth/sec-posam-effective-amendments', 0.003, 3, '$3.0000'],
    ['sec_424b4_final_prospectuses', 'murmuring_booth/sec-424b4-final-prospectuses', 0.003, 3, '$3.0000'],
    ['sec_fwp_deal_prospectuses', 'murmuring_booth/sec-fwp-deal-prospectuses', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave30Tools.entries()) {
    const estWave30Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 141 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave30Call.result.isError, false);
    const estWave30Data = JSON.parse(estWave30Call.result.content[0].text);
    assert.equal(estWave30Data.actorId, actorId);
    assert.equal(estWave30Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave30Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave30Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave30Data.formattedEstimate, formattedEstimate);
  }

  const wave31Tools = [
    ['defillama_stablecoin_chains', 'murmuring_booth/defillama-stablecoin-chains', 0.002, 2, '$2.0000'],
    ['sec_defm14a_merger_proxies', 'murmuring_booth/sec-defm14a-merger-proxies', 0.003, 3, '$3.0000'],
    ['sec_485bpos_etf_prospectuses', 'murmuring_booth/sec-485bpos-etf-prospectuses', 0.003, 3, '$3.0000'],
    ['treasury_mts_receipts', 'murmuring_booth/treasury-mts-receipts', 0.002, 2, '$2.0000'],
    ['sec_s11_reit_registrations', 'murmuring_booth/sec-s11-reit-registrations', 0.003, 3, '$3.0000'],
    ['sec_def14c_info_statements', 'murmuring_booth/sec-def14c-info-statements', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave31Tools.entries()) {
    const estWave31Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 147 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave31Call.result.isError, false);
    const estWave31Data = JSON.parse(estWave31Call.result.content[0].text);
    assert.equal(estWave31Data.actorId, actorId);
    assert.equal(estWave31Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave31Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave31Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave31Data.formattedEstimate, formattedEstimate);
  }

  const wave32Tools = [
    ['sec_f10_canadian_registrations', 'murmuring_booth/sec-f10-canadian-registrations', 0.003, 3, '$3.0000'],
    ['sec_24f2nt_fund_sales', 'murmuring_booth/sec-24f2nt-fund-sales', 0.003, 3, '$3.0000'],
    ['sec_x17a5_broker_dealers', 'murmuring_booth/sec-x17a5-broker-dealers', 0.003, 3, '$3.0000'],
    ['sec_1k_rega_annuals', 'murmuring_booth/sec-1k-rega-annuals', 0.003, 3, '$3.0000'],
    ['sec_10d_abs_distributions', 'murmuring_booth/sec-10d-abs-distributions', 0.003, 3, '$3.0000'],
    ['treasury_tips_cpi', 'murmuring_booth/treasury-tips-cpi', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave32Tools.entries()) {
    const estWave32Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 153 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave32Call.result.isError, false);
    const estWave32Data = JSON.parse(estWave32Call.result.content[0].text);
    assert.equal(estWave32Data.actorId, actorId);
    assert.equal(estWave32Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave32Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave32Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave32Data.formattedEstimate, formattedEstimate);
  }

  const wave33Tools = [
    ['openfda_substance_unii', 'murmuring_booth/openfda-substance-unii', 0.002, 2, '$2.0000'],
    ['sec_1u_rega_events', 'murmuring_booth/sec-1u-rega-events', 0.003, 3, '$3.0000'],
    ['treasury_schedules_fed_debt', 'murmuring_booth/treasury-schedules-fed-debt', 0.002, 2, '$2.0000'],
    ['defillama_stablecoin_prices', 'murmuring_booth/defillama-stablecoin-prices', 0.002, 2, '$2.0000'],
    ['sec_ma_municipal_advisors', 'murmuring_booth/sec-ma-municipal-advisors', 0.003, 3, '$3.0000'],
    ['sec_1z_rega_exits', 'murmuring_booth/sec-1z-rega-exits', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave33Tools.entries()) {
    const estWave33Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 159 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave33Call.result.isError, false);
    const estWave33Data = JSON.parse(estWave33Call.result.content[0].text);
    assert.equal(estWave33Data.actorId, actorId);
    assert.equal(estWave33Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave33Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave33Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave33Data.formattedEstimate, formattedEstimate);
  }

  const wave34Tools = [
    ['sec_ta2_transfer_agents', 'murmuring_booth/sec-ta2-transfer-agents', 0.003, 3, '$3.0000'],
    ['treasury_net_cost', 'murmuring_booth/treasury-net-cost', 0.002, 2, '$2.0000'],
    ['sec_497_fund_prospectuses', 'murmuring_booth/sec-497-fund-prospectuses', 0.003, 3, '$3.0000'],
    ['sec_cb_crossborder_deals', 'murmuring_booth/sec-cb-crossborder-deals', 0.003, 3, '$3.0000'],
    ['nyfed_soma_holdings', 'murmuring_booth/nyfed-soma-holdings', 0.002, 2, '$2.0000'],
    ['nyfed_repo_operations', 'murmuring_booth/nyfed-repo-operations', 0.002, 2, '$2.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave34Tools.entries()) {
    const estWave34Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 165 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave34Call.result.isError, false);
    const estWave34Data = JSON.parse(estWave34Call.result.content[0].text);
    assert.equal(estWave34Data.actorId, actorId);
    assert.equal(estWave34Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave34Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave34Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave34Data.formattedEstimate, formattedEstimate);
  }

  const wave35Tools = [
    ['sec_485apos_etf_launches', 'murmuring_booth/sec-485apos-etf-launches', 0.003, 3, '$3.0000'],
    ['nyfed_primary_dealers', 'murmuring_booth/nyfed-primary-dealers', 0.002, 2, '$2.0000'],
    ['defillama_stablecoin_flows', 'murmuring_booth/defillama-stablecoin-flows', 0.002, 2, '$2.0000'],
    ['sec_f3_foreign_shelves', 'murmuring_booth/sec-f3-foreign-shelves', 0.003, 3, '$3.0000'],
    ['defillama_tvl_history', 'murmuring_booth/defillama-tvl-history', 0.002, 2, '$2.0000'],
    ['sec_s6_uit_trusts', 'murmuring_booth/sec-s6-uit-trusts', 0.003, 3, '$3.0000'],
  ];
  for (const [idx, [toolName, actorId, pricePerItemUsd, pricePer1000Usd, formattedEstimate]] of wave35Tools.entries()) {
    const estWave35Call = await server.handleMessage({
      jsonrpc: '2.0',
      id: 171 + idx,
      method: 'tools/call',
      params: {
        name: 'estimate_b2b_lead_cost',
        arguments: { toolName, itemCount: 1000 },
      },
    });
    assert.equal(estWave35Call.result.isError, false);
    const estWave35Data = JSON.parse(estWave35Call.result.content[0].text);
    assert.equal(estWave35Data.actorId, actorId);
    assert.equal(estWave35Data.pricePerItemUsd, pricePerItemUsd);
    assert.equal(estWave35Data.pricePer1000Usd, pricePer1000Usd);
    assert.equal(estWave35Data.estimatedUsd, pricePer1000Usd);
    assert.equal(estWave35Data.formattedEstimate, formattedEstimate);
  }

  // Direct helper check
  assert.equal(estimateCost('nonexistent_tool', 100), null);
});

test('MCP tools/call on real Actor with mocked fetch verifies exact Apify API URL, Authorization header & formatted JSON', async () => {
  const capturedCalls = [];
  const mockItems = [
    { domain: 'stripe.com', emails: ['sales@stripe.com'], techStack: ['Cloudflare', 'Stripe'] },
    { domain: 'linear.app', emails: ['hello@linear.app'], techStack: ['Vercel', 'Next.js'] },
  ];

  const mockFetch = async (url, init) => {
    capturedCalls.push({ url, init });
    return new Response(JSON.stringify(mockItems), {
      status: 200,
      headers: { 'content-type': 'application/json' },
    });
  };

  const server = new B2BLeadsMcpServer({
    token: 'apify_api_secret_token_xyz',
    fetchImpl: mockFetch,
  });

  const callRes = await server.handleMessage({
    jsonrpc: '2.0',
    id: 42,
    method: 'tools/call',
    params: {
      name: 'domain_contact_tech_leads',
      arguments: {
        domains: ['stripe.com', 'linear.app'],
        crawlContactPages: true,
      },
    },
  });

  assert.equal(capturedCalls.length, 1);
  assert.equal(
    capturedCalls[0].url,
    'https://api.apify.com/v2/acts/murmuring_booth~domain-contact-tech-leads/run-sync-get-dataset-items'
  );
  assert.equal(capturedCalls[0].init.method, 'POST');
  assert.equal(capturedCalls[0].init.headers.Authorization, 'Bearer apify_api_secret_token_xyz');
  assert.equal(capturedCalls[0].init.headers['Content-Type'], 'application/json');
  assert.deepEqual(JSON.parse(capturedCalls[0].init.body), {
    domains: ['stripe.com', 'linear.app'],
    crawlContactPages: true,
  });

  assert.equal(callRes.result.isError, false);
  const parsedOutput = JSON.parse(callRes.result.content[0].text);
  assert.equal(parsedOutput.actorId, 'murmuring_booth/domain-contact-tech-leads');
  assert.equal(parsedOutput.toolName, 'domain_contact_tech_leads');
  assert.equal(parsedOutput.itemCount, 2);
  assert.equal(parsedOutput.estimatedCostUsd, 0.003);
  assert.equal(parsedOutput.apifyStoreUrl, 'https://apify.com/murmuring_booth/domain-contact-tech-leads');
  assert.deepEqual(parsedOutput.items, mockItems);
});

test('MCP tools/call on all 283 Hard-Protocol Actors with mocked fetch verifies exact URLs, auth & cost', async () => {
  const samplePayloads = {
    sec_form4_insider_trading: { tickers: ['NVDA'], maxTransactions: 5 },
    sec_13f_hedge_fund_holdings: { managerCiks: ['0001067983'], maxHoldingsPerFiling: 10 },
    sec_8k_material_events: { tickers: ['MSFT'], itemFilter: ['1.05'], maxFilings: 5 },
    worldbank_procurement_tenders: { searchQuery: 'software', maxNotices: 5 },
    eu_ted_public_tenders: { searchQuery: 'software', countryCode: 'DEU', maxNotices: 5 },
    nvd_cisa_kev_vuln_intel: { onlyCisaKev: true, minCvssScore: 7.0, maxResults: 5 },
    crossref_grant_funded_labs: { searchQuery: 'CRISPR', maxWorks: 5 },
    wikidata_company_entity_graph: { tickers: ['AAPL'], maxCompanies: 5 },
    apple_podcasts_episode_sponsors: { searchTerms: ['My First Million'], maxEpisodesPerPodcast: 5 },
    chrome_firefox_addon_cross_market: { searchQueries: ['productivity'], maxAddonsPerQuery: 5 },
    nih_reporter_biotech_grants: { searchQuery: 'CRISPR', fiscalYears: [2025, 2026], maxProjects: 5 },
    federal_register_reg_intel: { searchQuery: 'artificial intelligence', maxDocuments: 5 },
    epa_echo_compliance_intel: { states: ['CA'], onlyWithViolations: true, maxFacilities: 5 },
    openfda_maude_device_events: { searchQuery: 'insulin pump', maxEvents: 5 },
    clinicaltrials_gov_biotech: { searchTerm: 'GLP-1', overallStatus: 'RECRUITING', maxStudies: 5 },
    sec_xbrl_financial_facts: { tickers: ['AAPL', 'NVDA'], minFiscalYear: 2024, maxFacts: 5 },
    usaspending_gov_contracts: { daysBack: 365, minAwardAmountUsd: 100000, maxAwards: 5 },
    cms_open_payments_pharma: { programYear: 2025, payerName: 'PFIZER', maxRecords: 5 },
    fdic_bank_financials: { dataset: 'institutions', activeOnly: true, maxRecords: 5 },
    treasury_fiscal_debt: { dataset: 'debt_to_penny', maxRecords: 5 },
    openfda_fda_recalls_events: { dataset: 'drug_enforcement', classification: 'Class I', maxRecords: 5 },
    nih_reporter_biomed_grants: { searchText: 'CRISPR', minAwardAmount: 100000, maxRecords: 5 },
    federal_register_regulations: { documentType: 'RULE', searchTerm: 'artificial intelligence', maxRecords: 5 },
    gleif_corporate_lei_graph: { entityName: 'Stripe', resolveParents: true, maxRecords: 5 },
    propublica_nonprofit_990: { query: 'research foundation', fetchLatestFiling: true, maxRecords: 5 },
    europepmc_biomed_publications: { searchQuery: 'CRISPR', openAccessOnly: true, maxRecords: 5 },
    sec_form_d_reg_d_offerings: { dateRange: '30d', includeAmendments: true, maxRecords: 5 },
    defillama_yields_tvl_intel: { dataset: 'protocols', minTvlUsd: 1000000, maxRecords: 5 },
    cpsc_product_recalls: { searchQuery: 'battery', maxRecords: 5 },
    arxiv_ai_research_preprints: { category: 'cs.AI', sortBy: 'submittedDate', maxRecords: 5 },
    openfda_drugs_approvals_nda: { applicationType: 'NDA', brandName: 'OZEMPIC', maxRecords: 5 },
    sec_s1_ipo_filings: { formFilter: 'S-1', dateRange: '90d', maxRecords: 5 },
    usgs_earthquakes_catastrophe: { lookbackDays: 30, minMagnitude: 4.5, maxRecords: 5 },
    huggingface_models_spaces_intel: { resourceType: 'models', sortBy: 'trendingScore', maxRecords: 5 },
    osv_supply_chain_vuln_intel: { packages: ['urllib3'], ecosystem: 'PyPI', maxRecords: 5 },
    openfda_faers_drug_events: { drugName: 'OZEMPIC', seriousOnly: true, maxRecords: 5 },
    npm_registry_maintainer_leads: { searchQuery: 'mcp', minMonthlyDownloads: 1000, maxRecords: 5 },
    sec_10k_10q_filings: { formFilter: '10-K', dateRange: '30d', maxRecords: 5 },
    pubchem_pharma_compounds: { compoundNames: ['semaglutide', 'atorvastatin'], maxRecords: 5 },
    sec_13d_activist_holdings: { formFilter: 'SCHEDULE_13D', dateRange: '30d', maxRecords: 5 },
    crates_io_rust_ecosystem: { searchQuery: 'mcp', minDownloads: 1000, maxRecords: 5 },
    ror_research_org_graph: { orgType: 'company', countryCode: 'US', maxRecords: 5 },
    sec_def14a_proxy_comp: { formFilter: 'DEF_14A', dateRange: '90d', maxRecords: 5 },
    dockerhub_container_intel: { searchQuery: 'vllm', minPullCount: 100, maxRecords: 5 },
    nuget_dotnet_packages: { searchQuery: 'mcp', minDownloads: 100, maxRecords: 5 },
    nhtsa_vehicle_recalls: { dataType: 'RECALLS', makes: ['TESLA'], modelYears: [2024], maxRecords: 5 },
    wikimedia_brand_attention: { mode: 'WATCHLIST', articles: ['Nvidia', 'OpenAI'], lookbackDays: 14, maxRecords: 5 },
    rubygems_maintainer_leads: { searchQuery: 'stripe', minDownloads: 1000, maxRecords: 5 },
    pypistats_python_downloads: { packages: ['fastapi', 'pydantic'], minMonthlyDownloads: 0, maxRecords: 5 },
    defillama_protocols_tvl: { sortBy: 'TVL_DESC', minTvlUsd: 1000000, maxRecords: 5 },
    nasa_eonet_natural_hazards: { status: 'open', category: 'ALL', days: 180, maxRecords: 5 },
    dexscreener_token_pools: { mode: 'SEARCH', searchQuery: 'SOL USDC', minLiquidityUsd: 1000, maxRecords: 5 },
    imf_weo_macro_forecasts: { indicatorCode: 'NGDP_RPCH', countryCodes: ['USA', 'DEU'], startYear: 2024, endYear: 2029, maxRecords: 5 },
    hackernews_yc_hiring_launches: { mode: 'WHO_IS_HIRING', searchQuery: 'Python', remoteOnly: false, maxRecords: 5 },
    sec_form_c_crowdfunding: { formFilter: 'ALL_CROWDFUNDING', dateRange: '90d', parseXmlDetails: true, maxRecords: 5 },
    openfda_device_510k: { searchQuery: 'surgical', countryCode: 'US', maxRecords: 5 },
    geckoterminal_dex_pools: { mode: 'TRENDING', network: 'ALL', minLiquidityUsd: 1000, maxRecords: 5 },
    kraken_spot_markets: { quoteCurrency: 'USD', onlineOnly: true, sortBy: 'TRADES_24H_DESC', maxRecords: 5 },
    orcid_research_scholars: { searchQuery: 'crispr', requireAffiliation: false, maxRecords: 5 },
    zenodo_open_research: { searchQuery: 'llm benchmark', resourceType: 'ALL', accessRight: 'open', maxRecords: 5 },
    deps_dev_openssf_intel: { ecosystem: 'PYPI', packages: ['fastapi', 'pydantic'], includeDependencies: true, maxRecords: 5 },
    openfda_food_enforcement: { classification: 'Class I', status: 'Ongoing', searchQuery: 'listeria', maxRecords: 5 },
    nws_active_weather_alerts: { severity: 'ALL', certainty: 'ALL', stateCode: 'CA', maxRecords: 5 },
    coinbase_spot_market: { quoteCurrency: 'USD', activeOnly: true, minVolume30dUsd: 10000000, maxRecords: 5 },
    aviationweather_metar_ops: { airportCodes: ['KJFK', 'KLAX'], flightCategoryFilter: 'ALL', hoursBack: 3, maxRecords: 5 },
    sec_form_144_insider_sales: { formFilter: 'ALL_144', dateRange: '30d', parseXmlDetails: true, maxRecords: 5 },
    frankfurter_ecb_fx_rates: { baseCurrency: 'USD', targetCurrencies: ['EUR', 'GBP', 'JPY'], lookbackDays: 30, sortBy: 'CODE_ASC', maxRecords: 5 },
    apple_podcasts_top_charts: { country: 'us', enrichFeeds: true, maxRecords: 5 },
    sec_reg_a_offerings: { dateRange: '90d', tierFilter: 'ALL', includeAmendments: true, maxRecords: 5 },
    nyfed_reference_rates: { rateType: 'ALL', lookbackDays: 30, maxRecords: 5 },
    kraken_futures_funding: { contractTag: 'PERPETUAL', quoteFilter: 'USD', excludeSuspended: true, sortBy: 'VOLUME_QUOTE_DESC', maxRecords: 5 },
    sec_nport_fund_holdings: { dateRange: '30d', searchQuery: 'Vanguard', maxHoldingsPerFund: 10, maxRecords: 5 },
    deribit_crypto_options_iv: { currency: 'BTC', optionType: 'ALL', minOpenInterest: 10, sortBy: 'OPEN_INTEREST_DESC', maxRecords: 5 },
    packagist_php_packages: { searchQuery: 'laravel', minDownloads: 1000, includeDetails: true, excludeAbandoned: true, maxRecords: 5 },
    openfda_ndc_directory: { productType: 'ALL', finishedOnly: true, sortBy: 'DEFAULT', maxRecords: 5 },
    openfda_animal_vet_events: { species: 'Dog', seriousOnly: false, dateRange: '5y', maxRecords: 5 },
    homebrew_cli_analytics: { packageKind: 'FORMULA_ON_REQUEST', window: '30d', minInstalls: 1000, includeMetadata: true, maxRecords: 5 },
    sec_n_cen_fund_census: { dateRange: '90d', searchQuery: 'Vanguard', includeAmendments: true, maxSeriesPerFiling: 10, maxRecords: 5 },
    treasury_debt_auctions: { securityType: 'ALL', lookbackDays: 365, minBidToCover: 0, maxRecords: 5 },
    epa_tri_facilities: { stateAbbr: 'CA', searchQuery: 'BAXTER', excludeClosed: false, maxRecords: 5 },
    fdic_bank_failures: { minFailYear: 2000, state: 'CA', searchQuery: '', maxRecords: 5 },
    sec_nt_late_filings: { formFilter: 'ALL_NT', dateRange: '90d', includeNarrative: true, maxRecords: 5 },
    hex_elixir_packages: { sortBy: 'RECENT_DOWNLOADS', searchQuery: 'phoenix', minTotalDownloads: 0, excludeRetired: true, maxRecords: 5 },
    polymarket_prediction_markets: { marketStatus: 'ACTIVE', sortBy: 'VOLUME_24H_DESC', searchQuery: '', minVolumeUsd: 0, maxRecords: 5 },
    kalshi_prediction_markets: { status: 'open', searchQuery: '', excludeParlays: true, minVolumeContracts: 0, maxRecords: 5 },
    sec_25_nse_delistings: { formFilter: 'ALL_25', exchangeFilter: 'ALL', dateRange: '30d', maxRecords: 5 },
    openfda_drug_enforcement: { classification: 'ALL', status: 'ALL', sortBy: 'REPORT_DATE_DESC', maxRecords: 5 },
    treasury_tga_liquidity: { accountFilter: 'ALL', lookbackDays: 60, maxRecords: 5 },
    sec_s3_shelf_registrations: { formFilter: 'ALL_S3', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    openfda_device_recalls: { recallStatus: 'ALL', searchQuery: '', productCode: 'DQX', maxRecords: 5 },
    openfda_food_adverse_events: { outcomeFilter: 'ALL', searchQuery: 'Citracal', dateRange: '5y', maxRecords: 5 },
    sec_form_15_deregistrations: { formFilter: 'ALL_15', dateRange: '90d', excludeAbsTrusts: false, includeHtmlSummary: true, maxRecords: 5 },
    nhtsa_safety_complaints: { make: 'TESLA', model: 'MODEL 3', modelYear: 2023, crashOnly: false, maxRecords: 5 },
    uniprot_biotech_proteins: { organismId: 9606, searchQuery: 'TP53', reviewedOnly: true, maxRecords: 5 },
    sec_rw_withdrawn_offerings: { formFilter: 'ALL_RW_AW', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_tender_offers_mna: { formFilter: 'ALL_TENDER_MNA', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    openfda_drug_labels: { sortBy: 'EFFECTIVE_TIME_DESC', searchQuery: 'ozempic', boxedWarningOnly: false, maxRecords: 5 },
    treasury_rates_of_exchange: { lookbackDays: 365, country: 'Japan', maxRecords: 5 },
    noaa_coops_marine_tides: { includeLatestWaterLevel: true, state: 'HI', greatLakesOnly: false, maxRecords: 5 },
    sec_ncsr_fund_reports: { formFilter: 'ALL_NCSR', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    openlibrary_books_catalog: { searchQuery: 'artificial intelligence', sortBy: 'RELEVANCE', minEditions: 0, maxRecords: 5 },
    sec_f1_foreign_ipo: { formFilter: 'F1_IPO_ONLY', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_424b5_equity_offerings: { formFilter: '424B5_ONLY', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    datacite_research_dois: { resourceType: 'ALL', sortBy: 'CREATED_DESC', hasFundersOnly: false, maxRecords: 5 },
    mempool_bitcoin_network: { datasetMode: 'LIGHTNING_NODES', poolWindow: '1w', maxRecords: 5 },
    sec_424b2_structured_notes: { dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    ietf_rfc_standards: { searchQuery: 'HTTP', minPages: 0, maxRecords: 5 },
    sec_s4_merger_registrations: { formFilter: 'ALL_MA', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    defillama_stablecoins_liquidity: { pegType: 'peggedUSD', pegMechanism: 'ALL', minCirculatingSupply: 0, maxRecords: 5 },
    treasury_avg_interest_rates: { securityTypeFilter: 'Marketable', sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_10_12b_corporate_spinoffs: { formFilter: 'ALL_FORM10', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    openfda_drug_shortages: { statusFilter: 'Current', updateTypeFilter: 'ALL', maxRecords: 5 },
    github_security_advisories: { advisoryType: 'reviewed', severity: 'ALL', ecosystem: 'ALL', minEpssScore: 0, maxRecords: 5 },
    sec_n_px_proxy_votes: { formFilter: 'ALL_NPX', dateRange: '1y', includeDocumentSummary: true, maxRecords: 5 },
    openfda_cosmetic_events: { outcomeFilter: 'ALL', productRoleFilter: 'Suspect', dateRange: 'all', maxRecords: 5 },
    worldbank_macro_indicators: { indicatorPreset: 'GDP_USD', countryCodes: 'USA;CHN;DEU', startYear: 2020, endYear: 2025, dropNullValues: true, maxRecords: 5 },
    sec_n_mfp_money_market: { formFilter: 'ALL_NMFP', dateRange: '90d', parseXmlSummary: true, maxRecords: 5 },
    defillama_protocol_incidents: { sortBy: 'DATE_DESC', bridgeOnly: false, minLossUsd: 0, maxRecords: 5 },
    openfda_tobacco_problems: { nonuserAffectedFilter: 'ALL', minHealthProblems: 0, maxRecords: 5 },
    treasury_daily_yield_curve: { year: 0, sortBy: 'DATE_DESC', maxRecords: 5 },
    defillama_dex_volumes: { sortBy: 'VOLUME_24H_DESC', minVolume24h: 0, maxRecords: 5 },
    sec_abs_ee_securitizations: { formFilter: 'ALL_ABSEE', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    sec_n_2_closed_end_funds: { formFilter: 'ALL_N2', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    noaa_space_weather_alerts: { alertKindFilter: 'ALL', scaleCategory: 'ALL', maxRecords: 5 },
    cran_r_packages_analytics: { period: 'last-week', minDownloads: 0, maxRecords: 5 },
    fed_h15_interest_rates: { sortBy: 'DATE_DESC', skipHolidayRows: true, maxRecords: 5 },
    sec_f6_adr_depositary_receipts: { formFilter: 'ALL_F6', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    reactome_biotech_diseases: { datasetMode: 'DISEASES', requireDefinition: false, maxRecords: 5 },
    defillama_fees_revenue: { sortBy: 'FEES_24H_DESC', minFees24h: 0, maxRecords: 5 },
    sec_497k_fund_prospectuses: { dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    noaa_ndbc_marine_buoys: { sortBy: 'WAVE_HEIGHT_DESC', minWaveHeightMeters: 0, maxRecords: 5 },
    usgs_water_streamflow: { stateCode: 'CA', parameterType: 'DISCHARGE_CFS', minValue: 0, sortBy: 'VALUE_DESC', maxRecords: 5 },
    treasury_mts_outlays: { dataTypeFilter: 'ALL', sortBy: 'DATE_DESC', maxRecords: 5 },
    defillama_options_volumes: { sortBy: 'VOLUME_30D_DESC', minVolume30d: 0, maxRecords: 5 },
    treasury_buybacks_operations: { operationTypeFilter: 'ALL', securityTypeFilter: 'ALL', sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_n8f_fund_liquidations: { formFilter: 'ALL_N8F', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_40f_canadian_filings: { formFilter: 'ALL_40F', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_8a12b_exchange_listings: { formFilter: 'ALL_8A12B', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    sec_n14_fund_mergers: { formFilter: 'ALL_N14', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    treasury_historical_debt: { startYear: 2000, endYear: 2026, sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_s8_employee_equity_plans: { formFilter: 'ALL_S8', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    aviationweather_sigmet_hazards: { feedMode: 'ALL_HAZARDS', maxRecords: 5 },
    sec_11k_benefit_plan_reports: { formFilter: 'ALL_11K', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    openfda_device_classification: { deviceClassFilter: 'ALL', implantOnly: false, maxRecords: 5 },
    sec_pre14a_proxy_contests: { formFilter: 'ALL_PRE14A', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_form3_initial_insiders: { formFilter: 'ALL_FORM3', roleFilter: 'ALL', dateRange: '7d', maxRecords: 5 },
    treasury_mspd_debt_summary: { securityTypeFilter: 'ALL', sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_sc14d9_takeover_defense: { formFilter: 'ALL_14D9', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    treasury_debt_to_penny: { sortBy: 'DATE_DESC', minTotalTrillions: 0, maxRecords: 5 },
    defillama_chains_tvl: { sortBy: 'TVL_DESC', minTvlUsd: 0, evmOnly: false, maxRecords: 5 },
    openfda_device_pma: { decisionCodeFilter: 'ALL', expeditedOnly: false, dateRange: '3y', maxRecords: 5 },
    sec_sd_conflict_minerals: { formFilter: 'ALL_SD', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_10ka_restatements: { dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    openfda_device_udi: { mriSafetyFilter: 'ALL', commercialStatusFilter: 'ALL', rxOnly: false, maxRecords: 5 },
    treasury_interest_expense: { expenseGroupFilter: 'ALL', sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_424b3_merger_prospectuses: { dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    sec_6k_foreign_current_reports: { formFilter: 'ALL_6K', dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    sec_20f_foreign_annual_reports: { formFilter: 'ALL_20F', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_posam_effective_amendments: { dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_424b4_final_prospectuses: { dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    sec_fwp_deal_prospectuses: { dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    defillama_stablecoin_chains: { sortBy: 'SUPPLY_DESC', minCirculatingUsd: 0, maxRecords: 5 },
    sec_defm14a_merger_proxies: { dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_485bpos_etf_prospectuses: { dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    treasury_mts_receipts: { detailOnly: true, sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_s11_reit_registrations: { formFilter: 'ALL_S11', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_def14c_info_statements: { dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_f10_canadian_registrations: { formFilter: 'ALL_F10', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    sec_24f2nt_fund_sales: { formFilter: 'ALL_24F2NT', dateRange: '90d', minNetSalesUsd: 0, maxRecords: 5 },
    sec_x17a5_broker_dealers: { formFilter: 'ALL_X17A5', dateRange: '1y', onlyMaterialWeakness: false, maxRecords: 5 },
    sec_1k_rega_annuals: { formFilter: 'ALL_1K', dateRange: '1y', maxRecords: 5 },
    sec_10d_abs_distributions: { formFilter: 'ALL_10D', dateRange: '30d', includeHtmlSummary: true, maxRecords: 5 },
    treasury_tips_cpi: { securityTerm: 'ALL', minInterestRatePct: 0, includeMatured: true, sortBy: 'AUCTION_DESC', maxRecords: 5 },
    openfda_substance_unii: { substanceClass: 'ALL', searchQuery: 'caffeine', requireFormula: false, maxRecords: 5 },
    sec_1u_rega_events: { formFilter: 'ALL_1U', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    treasury_schedules_fed_debt: { debtHolderType: 'ALL', lookbackMonths: 24, minPrincipalMil: 0, maxRecords: 5 },
    defillama_stablecoin_prices: { sortBy: 'DEVIATION_DESC', usdPegRangeOnly: true, minDeviationBps: 0, maxRecords: 5 },
    sec_ma_municipal_advisors: { formFilter: 'ALL_MA', dateRange: '1y', maxRecords: 5 },
    sec_1z_rega_exits: { formFilter: 'ALL_1Z', dateRange: '3y', minNetProceedsUsd: 0, maxRecords: 5 },
    sec_ta2_transfer_agents: { formFilter: 'ALL_TA2', dateRange: '1y', minAccounts: 0, maxRecords: 5 },
    treasury_net_cost: { sortBy: 'DATE_DESC', minNetCostBilUsd: 0, excludeRestated: false, maxRecords: 5 },
    sec_497_fund_prospectuses: { formFilter: 'ALL_497', dateRange: '7d', includeHtmlSummary: true, maxRecords: 5 },
    sec_cb_crossborder_deals: { formFilter: 'ALL_CB', dateRange: '3y', includeHtmlSummary: true, maxRecords: 5 },
    nyfed_soma_holdings: { securityType: 'ALL', minParValueBil: 0, sortBy: 'PAR_DESC', maxRecords: 5 },
    nyfed_repo_operations: { operationType: 'ALL', minAcceptedBilUsd: 0, onlyPositiveVolume: false, maxRecords: 5 },
    sec_485apos_etf_launches: { dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    nyfed_primary_dealers: { category: 'ALL', minAbsValueMil: 0, sortBy: 'ABS_VALUE_DESC', maxRecords: 5 },
    defillama_stablecoin_flows: { chain: 'ALL', lookbackDays: 90, sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_f3_foreign_shelves: { formFilter: 'ALL_F3', dateRange: '1y', includeHtmlSummary: true, maxRecords: 5 },
    defillama_tvl_history: { chain: 'ALL', lookbackDays: 90, sortBy: 'DATE_DESC', maxRecords: 5 },
    sec_s6_uit_trusts: { formFilter: 'ALL_S6', dateRange: '90d', includeHtmlSummary: true, maxRecords: 5 },
    sec_n54a_bdc_elections: {"formFilter": "ALL_BDC", "searchQuery": "", "fundFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    hyperliquid_perps_funding: {"sortBy": "OPEN_INTEREST_USD_DESC", "searchQuery": "", "minOpenInterestUsd": 0, "minLeverage": 1, "excludeDelisted": true, "maxRecords": 5},
    defillama_dex_aggregators: {"sortBy": "VOLUME_24H_DESC", "searchQuery": "", "chainFilter": "", "minVolume24hUsd": 0, "maxRecords": 5},
    treasury_gold_reserves: {"facilityFilter": "ALL", "locationFilter": "", "minTroyOunces": 0, "sortBy": "DATE_DESC", "maxRecords": 5},
    treasury_balance_sheets: {"accountType": "ALL", "fiscalYear": "", "searchQuery": "", "excludeRestated": false, "sortBy": "DATE_DESC", "maxRecords": 5},
    defillama_bridge_aggregators: {"sortBy": "VOLUME_24H_DESC", "searchQuery": "", "chainFilter": "", "minVolume24hUsd": 0, "maxRecords": 5},
    sec_n1a_fund_registrations: {"formFilter": "ALL_N1A", "searchQuery": "", "trustFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_atsn_dark_pools: {"formFilter": "ALL_ATSN", "searchQuery": "", "venueFilter": "", "dateRange": "3y", "maxRecords": 5},
    okx_perps_open_interest: {"quoteFilter": "ALL", "searchQuery": "", "minOpenInterestUsd": 0, "sortBy": "OI_USD_DESC", "maxRecords": 5},
    sec_n8a_investment_companies: {"formFilter": "ALL_N8A", "searchQuery": "", "fundFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    dydx_perps_markets: {"statusFilter": "ACTIVE", "searchQuery": "", "minVolume24hUsd": 0, "sortBy": "VOLUME_24H_DESC", "maxRecords": 5},
    hyperliquid_spot_markets: {"sortBy": "VOLUME_24H_DESC", "searchQuery": "", "minVolume24hUsd": 0, "canonicalOnly": false, "maxRecords": 5},
    openfda_historical_notices: {"maxRecords": 5, "searchQuery": "", "year": "", "docType": ""},
    gitlab_oss_projects: {"orderBy": "star_count", "searchQuery": "", "topicFilter": "", "minStars": 10, "excludeArchived": true, "maxRecords": 5},
    okx_spot_markets: {"quoteFilter": "ALL", "searchQuery": "", "minVolQuote24h": 0, "sortBy": "VOL_CCY_24H_DESC", "maxRecords": 5},
    treasury_sb_value: {"seriesFilter": "ALL", "issueYear": "", "redemptionPeriod": "", "maxRecords": 5},
    sec_n4_variable_annuities: {"formFilter": "ALL_N4", "searchQuery": "", "insurerFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    fdic_branch_deposits: {"year": "2026", "stateFilter": "", "bankFilter": "", "minBranchDepositsMilUsd": 0, "sortBy": "DEPOSITS_DESC", "maxRecords": 5},
    fdic_bank_branches: {"maxRecords": 5, "stateFilter": "", "bankFilter": "", "cityFilter": "", "mainOfficeOnly": false},
    fdic_bank_mergers: {"minYear": 2020, "stateFilter": "", "institutionFilter": "", "changeKeyword": "", "maxRecords": 5},
    worldbank_development_projects: {"statusFilter": "ALL", "searchQuery": "", "countryCode": "", "minCommitmentUsd": 0, "maxRecords": 5},
    sec_10qa_restatements: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_n6_variable_life: {"formFilter": "ALL_N6", "searchQuery": "", "insurerFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    nyfed_securities_lending: {"numOperations": 5, "cusipFilter": "", "acceptedOnly": false, "sortBy": "OP_DATE_DESC", "maxRecords": 5},
    sec_15f12b_foreign_exits: {"formFilter": "ALL_15F", "searchQuery": "", "companyFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mspd_cusips: {"securityClass": "ALL", "cusipFilter": "", "minOutstandingMil": 0, "sortBy": "DATE_DESC", "maxRecords": 5},
    fdic_bank_demographics: {"reportDate": "20250630", "territoryFilter": "", "cbsaSearch": "", "minOffices": 0, "sortBy": "OFFICES_DESC", "maxRecords": 5},
    sec_posasr_shelf_amendments: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    defillama_lsd_staking: {"mechanismType": "ALL", "searchQuery": "", "maxAbsPegPct": 100, "sortBy": "PEG_CLOSEST", "maxRecords": 5},
    sec_abs15g_securitizations: {"dateRange": "90d", "searchQuery": "", "issuerFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mspd_debt_limit: {"sortBy": "DATE_DESC", "categoryFilter": "", "startDate": "", "maxRecords": 5},
    sec_424b1_prospectuses: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_f8_f80_canadian_ma: {"formFilter": "ALL_CANADIAN_MJDS", "searchQuery": "", "companyFilter": "", "dateRange": "5y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_13fnt_institutional_notices: {"dateRange": "90d", "searchQuery": "", "managerFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_sf1_sf3_securitizations: {"formFilter": "ALL_SF", "searchQuery": "", "issuerFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_424b8_abs_prospectuses: {"formFilter": "ALL_424B8_424H", "searchQuery": "", "issuerFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_485bxt_etf_delays: {"dateRange": "90d", "searchQuery": "", "fundFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mts_summary: {"excludeHeaderRows": true, "categoryFilter": "", "startDate": "", "sortBy": "DATE_DESC", "maxRecords": 5},
    epa_ghg_emissions_facilities: {"year": 2023, "state": "", "searchQuery": "", "naicsPrefix": "", "maxRecords": 5},
    usgs_monitoring_locations: {"siteTypeCode": "ALL", "stateName": "", "searchQuery": "", "maxRecords": 5},
    sec_497vpi_annuity_prospectuses: {"formFilter": "ALL_VPI_VPU", "searchQuery": "", "insurerFilter": "", "dateRange": "90d", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_dts_cash_flows: {"transactionType": "ALL", "categoryFilter": "", "startDate": "", "sortBy": "DATE_DESC", "maxRecords": 5},
    treasury_mspd_strips: {"sortBy": "DATE_DESC", "securityClassFilter": "", "cusipFilter": "", "minStrippedAmt": 0, "maxRecords": 5},
    fdic_bank_industry_summary: {"yearFilter": 2025, "charterType": "ALL", "stateCode": "", "stateNameQuery": "", "sortBy": "YEAR_DESC", "maxRecords": 5},
    sec_n23c_interval_funds: {"formFilter": "ALL_N23C", "searchQuery": "", "fundFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_40app_exemptive_relief: {"formFilter": "ALL_40APP", "searchQuery": "", "applicantFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_dts_public_debt_ops: {"transactionType": "ALL", "securityMarket": "ALL", "securityTypeFilter": "", "startDate": "", "sortBy": "DATE_DESC", "maxRecords": 5},
    bis_central_bank_fx: {"frequency": "D", "currencyFilter": "", "countryCode": "", "lastNObservations": 2, "sortBy": "DATE_DESC", "maxRecords": 5},
    sec_pos462b_upsize_offerings: {"formFilter": "ALL_462B", "searchQuery": "", "companyFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_40_17f2_custody_audits: {"formFilter": "ALL_CUSTODY_BOND", "searchQuery": "", "fundFilter": "", "dateRange": "90d", "includeHtmlSummary": true, "maxRecords": 5},
    nyfed_treasury_operations: {"numAuctions": 5, "cusipFilter": "", "acceptedOnly": false, "sortBy": "OP_DATE_DESC", "maxRecords": 5},
    ecb_euro_yield_curve: {"maturity": "ALL", "lastNObservations": 5, "sortBy": "DATE_DESC", "maxRecords": 5},
    ecb_estr_benchmark: {"lastNObservations": 30, "minRatePct": -10, "sortBy": "DATE_DESC", "maxRecords": 5},
    treasury_dts_tax_refunds: {"sortBy": "DATE_DESC", "refundTypeFilter": "", "startDate": "", "maxRecords": 5},
    sec_mai_muni_reps: {"formFilter": "ALL_MAI", "searchQuery": "", "firmFilter": "", "dateRange": "90d", "includeHtmlSummary": true, "maxRecords": 5},
    sec_n8b2_uit_registrations: {"dateRange": "5y", "searchQuery": "", "sponsorFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_t3_trust_indentures: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_253g_rega_supplements: {"formFilter": "ALL_253G", "searchQuery": "", "issuerFilter": "", "dateRange": "1y", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mts_financing: {"excludeHeaderRows": true, "categoryFilter": "", "startDate": "", "sortBy": "DATE_DESC", "maxRecords": 5},
    sec_s3d_drip_plans: {"formFilter": "ALL_S3D", "searchQuery": "", "companyFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_dts_tax_deposits: {"sortBy": "DATE_DESC", "depositTypeFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mspd_debt_held_public: {"sortBy": "DATE_DESC", "securityClassFilter": "", "startDate": "", "maxRecords": 5},
    sec_form5_annual_insiders: {"formFilter": "ALL_FORM5", "searchQuery": "", "tickerOrCompany": "", "dateRange": "90d", "maxRecords": 5},
    sec_424b7_resale_prospectuses: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_dts_debt_limit: {"sortBy": "DATE_DESC", "categoryFilter": "", "startDate": "", "maxRecords": 5},
    treasury_dts_cash_investments: {"sortBy": "DATE_DESC", "transactionFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mts_budget_results: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    sec_delam_ipo_delays: {"dateRange": "3y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_18k_sovereign_debt: {"formFilter": "ALL_18K", "searchQuery": "", "sovereignFilter": "", "dateRange": "3y", "includeHtmlSummary": true, "maxRecords": 5},
    sec_497ad_fund_ads: {"dateRange": "1y", "searchQuery": "", "fundFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mts_receipts_outlays: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    sec_425_merger_communications: {"dateRange": "30d", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_mts_monthly_flow: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    treasury_savings_bonds_pcs: {"sortBy": "DATE_DESC", "seriesFilter": "", "typeFilter": "", "startDate": "", "maxRecords": 5},
    sec_posex_exhibit_amendments: {"dateRange": "90d", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_aw_amendment_withdrawals: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_title_xii_advances: {"sortBy": "DATE_DESC", "stateFilter": "", "startDate": "", "maxRecords": 5},
    sec_497j_fund_certifications: {"dateRange": "30d", "searchQuery": "", "trustFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_40_24b2_fund_literature: {"dateRange": "3y", "searchQuery": "", "fundFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_slgs_muni_securities: {"sortBy": "DATE_DESC", "securityTypeFilter": "", "startDate": "", "maxRecords": 5},
    sec_ncsrs_semiannual_reports: {"dateRange": "90d", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_1sa_rega_semiannuals: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_securities_redemptions: {"sortBy": "DATE_DESC", "securityTypeFilter": "", "securityClassFilter": "", "startDate": "", "maxRecords": 5},
    sec_car_regcf_annuals: {"dateRange": "1y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    sec_ta1_transfer_agents: {"dateRange": "3y", "searchQuery": "", "companyFilter": "", "includeHtmlSummary": true, "maxRecords": 5},
    treasury_securities_sales_term: {"sortBy": "DATE_DESC", "securityClassFilter": "", "termFilter": "", "startDate": "", "maxRecords": 5},
    treasury_dts_tax_transfers: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    treasury_savings_bonds_mud: {"sortBy": "DATE_DESC", "seriesFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mts_agency_borrowing: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mts_trust_investments: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mts_loan_financing: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
    treasury_mts_trust_fund_impact: {"sortBy": "DATE_DESC", "classificationFilter": "", "startDate": "", "maxRecords": 5},
  };

  for (const expected of EXPECTED_283_HARD_PROTOCOL_TOOLS) {
    const capturedCalls = [];
    const mockItems = [{ id: 1, source: expected.slug }, { id: 2, source: expected.slug }];
    const mockFetch = async (url, init) => {
      capturedCalls.push({ url, init });
      return new Response(JSON.stringify(mockItems), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      });
    };

    const server = new B2BLeadsMcpServer({
      token: 'apify_api_hard_protocol_test',
      fetchImpl: mockFetch,
    });

    const args = samplePayloads[expected.toolName];
    const callRes = await server.handleMessage({
      jsonrpc: '2.0',
      id: 200,
      method: 'tools/call',
      params: {
        name: expected.toolName,
        arguments: args,
      },
    });

    assert.equal(capturedCalls.length, 1, `Expected 1 fetch call for ${expected.toolName}`);
    assert.equal(
      capturedCalls[0].url,
      `https://api.apify.com/v2/acts/murmuring_booth~${expected.slug}/run-sync-get-dataset-items`
    );
    assert.equal(capturedCalls[0].init.method, 'POST');
    assert.equal(capturedCalls[0].init.headers.Authorization, 'Bearer apify_api_hard_protocol_test');
    assert.deepEqual(JSON.parse(capturedCalls[0].init.body), args);

    assert.equal(callRes.result.isError, false);
    const parsedOutput = JSON.parse(callRes.result.content[0].text);
    assert.equal(parsedOutput.actorId, `murmuring_booth/${expected.slug}`);
    assert.equal(parsedOutput.toolName, expected.toolName);
    assert.equal(parsedOutput.itemCount, 2);
    assert.equal(parsedOutput.estimatedCostUsd, Number((2 * expected.pricePerItemUsd).toFixed(6)));
    assert.equal(parsedOutput.apifyStoreUrl, `https://apify.com/murmuring_booth/${expected.slug}`);
    assert.deepEqual(parsedOutput.items, mockItems);
  }
});

test('ApifyB2BClient retries transient 503 and validates missing APIFY_TOKEN', async () => {
  // Missing token test
  const prevToken = process.env.APIFY_TOKEN;
  delete process.env.APIFY_TOKEN;
  try {
    const noTokenClient = new ApifyB2BClient({ token: '' });
    await assert.rejects(
      () => noTokenClient.runActor('sec_form_d_startup_leads', { searchQuery: 'AI' }),
      (err) => err instanceof ApifyClientError && err.code === 'MISSING_TOKEN'
    );
  } finally {
    if (prevToken !== undefined) process.env.APIFY_TOKEN = prevToken;
  }

  // Transient 503 retry test
  let attempts = 0;
  const flakyFetch = async () => {
    attempts++;
    if (attempts === 1) {
      return new Response(JSON.stringify({ error: { message: 'Temporary overload' } }), { status: 503 });
    }
    return new Response(JSON.stringify([{ company: 'Acme AI', amountSold: 1500000 }]), { status: 200 });
  };

  const client = new ApifyB2BClient({
    token: 'apify_api_retry_test',
    fetchImpl: flakyFetch,
    maxRetries: 2,
    retryDelayMs: 5,
  });

  const res = await client.runActor('sec-form-d-startup-leads', { searchQuery: 'AI' });
  assert.equal(attempts, 2);
  assert.equal(res.itemCount, 1);
  assert.equal(res.items[0].company, 'Acme AI');
});

test('StdioJsonRpcTransport handles both newline-delimited AND Content-Length framed JSON-RPC messages', async () => {
  const input = new PassThrough();
  const output = new PassThrough();
  const chunks = [];
  output.on('data', (c) => chunks.push(c.toString('utf8')));

  const server = new B2BLeadsMcpServer({ token: 'test_token' });
  const transport = new StdioJsonRpcTransport({
    input,
    output,
    onMessage: (msg) => server.handleMessage(msg),
  });
  transport.start();

  // 1. Send newline-delimited ping
  input.write(`${JSON.stringify({ jsonrpc: '2.0', id: 101, method: 'ping' })}\n`);

  // 2. Send Content-Length framed ping
  const framedBody = JSON.stringify({ jsonrpc: '2.0', id: 102, method: 'ping' });
  input.write(`Content-Length: ${Buffer.byteLength(framedBody, 'utf8')}\r\n\r\n${framedBody}`);

  // 3. Send newline-delimited tools/list to verify 310-tool catalog over transport
  input.write(`${JSON.stringify({ jsonrpc: '2.0', id: 103, method: 'tools/list' })}\n`);

  await transport.processing;

  const combined = chunks.join('');
  assert.ok(combined.includes('{"jsonrpc":"2.0","id":101,"result":{}}\n'), 'Expected newline-delimited response for id 101');
  const expectedFramedResponse = '{"jsonrpc":"2.0","id":102,"result":{}}';
  assert.ok(
    combined.includes(`Content-Length: ${Buffer.byteLength(expectedFramedResponse, 'utf8')}\r\n\r\n${expectedFramedResponse}`),
    'Expected Content-Length framed response for id 102'
  );
  const idx103 = combined.indexOf('{"jsonrpc":"2.0","id":103,');
  assert.ok(idx103 !== -1, 'Expected newline-delimited tools/list response for id 103');
  const toolsListRes = JSON.parse(combined.slice(idx103).trim());
  assert.equal(toolsListRes.result.tools.length, 310);
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'arxiv_ai_research_preprints'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_faers_drug_events'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'npm_registry_maintainer_leads'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_10k_10q_filings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'pubchem_pharma_compounds'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_13d_activist_holdings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'crates_io_rust_ecosystem'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'ror_research_org_graph'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_def14a_proxy_comp'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'dockerhub_container_intel'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nuget_dotnet_packages'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nhtsa_vehicle_recalls'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'wikimedia_brand_attention'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'rubygems_maintainer_leads'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'pypistats_python_downloads'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_protocols_tvl'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nasa_eonet_natural_hazards'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'dexscreener_token_pools'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'imf_weo_macro_forecasts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'hackernews_yc_hiring_launches'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_form_c_crowdfunding'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_device_510k'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'geckoterminal_dex_pools'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'kraken_spot_markets'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'orcid_research_scholars'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'zenodo_open_research'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'deps_dev_openssf_intel'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_food_enforcement'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nws_active_weather_alerts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'coinbase_spot_market'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'aviationweather_metar_ops'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_form_144_insider_sales'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'frankfurter_ecb_fx_rates'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'apple_podcasts_top_charts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_reg_a_offerings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nyfed_reference_rates'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'kraken_futures_funding'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_nport_fund_holdings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'deribit_crypto_options_iv'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'packagist_php_packages'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_ndc_directory'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_animal_vet_events'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'homebrew_cli_analytics'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n_cen_fund_census'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_debt_auctions'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'epa_tri_facilities'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'fdic_bank_failures'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_nt_late_filings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'hex_elixir_packages'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'polymarket_prediction_markets'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'kalshi_prediction_markets'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_25_nse_delistings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_drug_enforcement'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_tga_liquidity'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_s3_shelf_registrations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_device_recalls'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_food_adverse_events'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_form_15_deregistrations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nhtsa_safety_complaints'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'uniprot_biotech_proteins'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_rw_withdrawn_offerings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_tender_offers_mna'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_drug_labels'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_rates_of_exchange'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'noaa_coops_marine_tides'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_ncsr_fund_reports'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openlibrary_books_catalog'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_f1_foreign_ipo'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_424b5_equity_offerings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'datacite_research_dois'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'mempool_bitcoin_network'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_424b2_structured_notes'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'ietf_rfc_standards'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_s4_merger_registrations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_stablecoins_liquidity'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_avg_interest_rates'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_10_12b_corporate_spinoffs'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_drug_shortages'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'github_security_advisories'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n_px_proxy_votes'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_cosmetic_events'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'worldbank_macro_indicators'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n_mfp_money_market'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_protocol_incidents'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_tobacco_problems'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_daily_yield_curve'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_dex_volumes'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_abs_ee_securitizations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n_2_closed_end_funds'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'noaa_space_weather_alerts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'cran_r_packages_analytics'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'fed_h15_interest_rates'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_f6_adr_depositary_receipts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'reactome_biotech_diseases'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_fees_revenue'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_497k_fund_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'noaa_ndbc_marine_buoys'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'usgs_water_streamflow'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_mts_outlays'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_options_volumes'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_buybacks_operations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n8f_fund_liquidations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_40f_canadian_filings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_8a12b_exchange_listings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_n14_fund_mergers'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_historical_debt'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_s8_employee_equity_plans'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'aviationweather_sigmet_hazards'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_11k_benefit_plan_reports'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_device_classification'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_pre14a_proxy_contests'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_form3_initial_insiders'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_mspd_debt_summary'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_sc14d9_takeover_defense'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_debt_to_penny'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_chains_tvl'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_device_pma'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_sd_conflict_minerals'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_10ka_restatements'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_device_udi'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_interest_expense'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_424b3_merger_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_6k_foreign_current_reports'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_20f_foreign_annual_reports'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_posam_effective_amendments'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_424b4_final_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_fwp_deal_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_stablecoin_chains'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_defm14a_merger_proxies'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_485bpos_etf_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_mts_receipts'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_s11_reit_registrations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_def14c_info_statements'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_f10_canadian_registrations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_24f2nt_fund_sales'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_x17a5_broker_dealers'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_1k_rega_annuals'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_10d_abs_distributions'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_tips_cpi'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'openfda_substance_unii'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_1u_rega_events'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_schedules_fed_debt'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_stablecoin_prices'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_ma_municipal_advisors'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_1z_rega_exits'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_ta2_transfer_agents'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'treasury_net_cost'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_497_fund_prospectuses'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_cb_crossborder_deals'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nyfed_soma_holdings'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nyfed_repo_operations'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_485apos_etf_launches'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'nyfed_primary_dealers'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_stablecoin_flows'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_f3_foreign_shelves'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'defillama_tvl_history'));
  assert.ok(toolsListRes.result.tools.some((t) => t.name === 'sec_s6_uit_trusts'));
});

test('CLI list and info commands execute cleanly', () => {
  const listJsonOut = execFileSync(process.execPath, [CLI_PATH, 'list', '--json'], { encoding: 'utf8' });
  const listParsed = JSON.parse(listJsonOut);
  assert.equal(listParsed.total, 308);
  assert.equal(listParsed.matched, 308);

  const infoJsonOut = execFileSync(process.execPath, [CLI_PATH, 'info', 'podcast-host-email-leads', '--json'], {
    encoding: 'utf8',
  });
  const infoParsed = JSON.parse(infoJsonOut);
  assert.equal(infoParsed.toolName, 'podcast_host_email_leads');
  assert.equal(infoParsed.actorId, 'murmuring_booth/podcast-host-email-leads');
  assert.equal(infoParsed.apifyStoreUrl, 'https://apify.com/murmuring_booth/podcast-host-email-leads');
  assert.deepEqual(infoParsed.inputSchema.required, ['searchTerms']);

  const hardInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', 'sec-form4-insider-trading', '--json'], {
    encoding: 'utf8',
  });
  const hardInfoParsed = JSON.parse(hardInfoOut);
  assert.equal(hardInfoParsed.toolName, 'sec_form4_insider_trading');
  assert.equal(hardInfoParsed.actorId, 'murmuring_booth/sec-form4-insider-trading');
  assert.equal(hardInfoParsed.pricePerItemUsd, 0.003);
  assert.deepEqual(hardInfoParsed.inputSchema.required, []);

  const newHardInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', 'clinicaltrials-gov-biotech', '--json'], {
    encoding: 'utf8',
  });
  const newHardInfoParsed = JSON.parse(newHardInfoOut);
  assert.equal(newHardInfoParsed.toolName, 'clinicaltrials_gov_biotech');
  assert.equal(newHardInfoParsed.actorId, 'murmuring_booth/clinicaltrials-gov-biotech');
  assert.equal(newHardInfoParsed.pricePerItemUsd, 0.004);
  assert.deepEqual(newHardInfoParsed.inputSchema.required, []);

  const wave3InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', 'nih-reporter-biomed-grants', '--json'], {
    encoding: 'utf8',
  });
  const wave3InfoParsed = JSON.parse(wave3InfoOut);
  assert.equal(wave3InfoParsed.toolName, 'nih_reporter_biomed_grants');
  assert.equal(wave3InfoParsed.actorId, 'murmuring_booth/nih-reporter-biomed-grants');
  assert.equal(wave3InfoParsed.pricePerItemUsd, 0.0025);
  assert.deepEqual(wave3InfoParsed.inputSchema.required, []);

  const wave4InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', 'openfda-drugs-approvals-nda', '--json'], {
    encoding: 'utf8',
  });
  const wave4InfoParsed = JSON.parse(wave4InfoOut);
  assert.equal(wave4InfoParsed.toolName, 'openfda_drugs_approvals_nda');
  assert.equal(wave4InfoParsed.actorId, 'murmuring_booth/openfda-drugs-approvals-nda');
  assert.equal(wave4InfoParsed.pricePerItemUsd, 0.002);
  assert.deepEqual(wave4InfoParsed.inputSchema.required, []);

  for (const [slug, toolName] of [
    ['npm-registry-maintainer-leads', 'npm_registry_maintainer_leads'],
    ['sec-10k-10q-filings', 'sec_10k_10q_filings'],
    ['pubchem-pharma-compounds', 'pubchem_pharma_compounds'],
  ]) {
    const wave6InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave6InfoParsed = JSON.parse(wave6InfoOut);
    assert.equal(wave6InfoParsed.toolName, toolName);
    assert.equal(wave6InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave6InfoParsed.pricePerItemUsd, 0.002);
    assert.deepEqual(wave6InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-13d-activist-holdings', 'sec_13d_activist_holdings', 0.003],
    ['crates-io-rust-ecosystem', 'crates_io_rust_ecosystem', 0.002],
    ['ror-research-org-graph', 'ror_research_org_graph', 0.002],
  ]) {
    const wave7InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave7InfoParsed = JSON.parse(wave7InfoOut);
    assert.equal(wave7InfoParsed.toolName, toolName);
    assert.equal(wave7InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave7InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave7InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-def14a-proxy-comp', 'sec_def14a_proxy_comp', 0.002],
    ['dockerhub-container-intel', 'dockerhub_container_intel', 0.002],
    ['nuget-dotnet-packages', 'nuget_dotnet_packages', 0.002],
  ]) {
    const wave8InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave8InfoParsed = JSON.parse(wave8InfoOut);
    assert.equal(wave8InfoParsed.toolName, toolName);
    assert.equal(wave8InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave8InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave8InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['nhtsa-vehicle-recalls', 'nhtsa_vehicle_recalls', 0.002],
    ['wikimedia-brand-attention', 'wikimedia_brand_attention', 0.002],
    ['rubygems-maintainer-leads', 'rubygems_maintainer_leads', 0.002],
  ]) {
    const wave9InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave9InfoParsed = JSON.parse(wave9InfoOut);
    assert.equal(wave9InfoParsed.toolName, toolName);
    assert.equal(wave9InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave9InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave9InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['pypistats-python-downloads', 'pypistats_python_downloads', 0.002],
    ['defillama-protocols-tvl', 'defillama_protocols_tvl', 0.002],
    ['nasa-eonet-natural-hazards', 'nasa_eonet_natural_hazards', 0.002],
  ]) {
    const wave10InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave10InfoParsed = JSON.parse(wave10InfoOut);
    assert.equal(wave10InfoParsed.toolName, toolName);
    assert.equal(wave10InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave10InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave10InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['dexscreener-token-pools', 'dexscreener_token_pools', 0.002],
    ['imf-weo-macro-forecasts', 'imf_weo_macro_forecasts', 0.002],
    ['hackernews-yc-hiring-launches', 'hackernews_yc_hiring_launches', 0.002],
  ]) {
    const wave11InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave11InfoParsed = JSON.parse(wave11InfoOut);
    assert.equal(wave11InfoParsed.toolName, toolName);
    assert.equal(wave11InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave11InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave11InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-form-c-crowdfunding', 'sec_form_c_crowdfunding', 0.0035],
    ['openfda-device-510k', 'openfda_device_510k', 0.002],
    ['geckoterminal-dex-pools', 'geckoterminal_dex_pools', 0.002],
  ]) {
    const wave12InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave12InfoParsed = JSON.parse(wave12InfoOut);
    assert.equal(wave12InfoParsed.toolName, toolName);
    assert.equal(wave12InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave12InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave12InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['kraken-spot-markets', 'kraken_spot_markets', 0.002],
    ['orcid-research-scholars', 'orcid_research_scholars', 0.002],
    ['zenodo-open-research', 'zenodo_open_research', 0.002],
  ]) {
    const wave13InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave13InfoParsed = JSON.parse(wave13InfoOut);
    assert.equal(wave13InfoParsed.toolName, toolName);
    assert.equal(wave13InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave13InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave13InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['deps-dev-openssf-intel', 'deps_dev_openssf_intel', 0.003],
    ['openfda-food-enforcement', 'openfda_food_enforcement', 0.002],
    ['nws-active-weather-alerts', 'nws_active_weather_alerts', 0.002],
    ['coinbase-spot-market', 'coinbase_spot_market', 0.002],
    ['aviationweather-metar-ops', 'aviationweather_metar_ops', 0.002],
  ]) {
    const wave14InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave14InfoParsed = JSON.parse(wave14InfoOut);
    assert.equal(wave14InfoParsed.toolName, toolName);
    assert.equal(wave14InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave14InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave14InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-form-144-insider-sales', 'sec_form_144_insider_sales', 0.0035],
    ['frankfurter-ecb-fx-rates', 'frankfurter_ecb_fx_rates', 0.002],
    ['apple-podcasts-top-charts', 'apple_podcasts_top_charts', 0.002],
    ['sec-reg-a-offerings', 'sec_reg_a_offerings', 0.0035],
    ['nyfed-reference-rates', 'nyfed_reference_rates', 0.002],
    ['kraken-futures-funding', 'kraken_futures_funding', 0.002],
  ]) {
    const wave15InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave15InfoParsed = JSON.parse(wave15InfoOut);
    assert.equal(wave15InfoParsed.toolName, toolName);
    assert.equal(wave15InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave15InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave15InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-nport-fund-holdings', 'sec_nport_fund_holdings', 0.0035],
    ['deribit-crypto-options-iv', 'deribit_crypto_options_iv', 0.002],
    ['packagist-php-packages', 'packagist_php_packages', 0.002],
    ['openfda-ndc-directory', 'openfda_ndc_directory', 0.002],
    ['openfda-animal-vet-events', 'openfda_animal_vet_events', 0.002],
    ['homebrew-cli-analytics', 'homebrew_cli_analytics', 0.002],
  ]) {
    const wave16InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave16InfoParsed = JSON.parse(wave16InfoOut);
    assert.equal(wave16InfoParsed.toolName, toolName);
    assert.equal(wave16InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave16InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave16InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-n-cen-fund-census', 'sec_n_cen_fund_census', 0.0035],
    ['treasury-debt-auctions', 'treasury_debt_auctions', 0.002],
    ['epa-tri-facilities', 'epa_tri_facilities', 0.002],
    ['fdic-bank-failures', 'fdic_bank_failures', 0.002],
    ['sec-nt-late-filings', 'sec_nt_late_filings', 0.003],
    ['hex-elixir-packages', 'hex_elixir_packages', 0.002],
  ]) {
    const wave17InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave17InfoParsed = JSON.parse(wave17InfoOut);
    assert.equal(wave17InfoParsed.toolName, toolName);
    assert.equal(wave17InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave17InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave17InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['polymarket-prediction-markets', 'polymarket_prediction_markets', 0.002],
    ['kalshi-prediction-markets', 'kalshi_prediction_markets', 0.002],
    ['sec-25-nse-delistings', 'sec_25_nse_delistings', 0.003],
    ['openfda-drug-enforcement', 'openfda_drug_enforcement', 0.002],
    ['treasury-tga-liquidity', 'treasury_tga_liquidity', 0.002],
    ['sec-s3-shelf-registrations', 'sec_s3_shelf_registrations', 0.003],
  ]) {
    const wave18InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave18InfoParsed = JSON.parse(wave18InfoOut);
    assert.equal(wave18InfoParsed.toolName, toolName);
    assert.equal(wave18InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave18InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave18InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['openfda-device-recalls', 'openfda_device_recalls', 0.002],
    ['openfda-food-adverse-events', 'openfda_food_adverse_events', 0.002],
    ['sec-form-15-deregistrations', 'sec_form_15_deregistrations', 0.003],
    ['nhtsa-safety-complaints', 'nhtsa_safety_complaints', 0.002],
    ['uniprot-biotech-proteins', 'uniprot_biotech_proteins', 0.002],
    ['sec-rw-withdrawn-offerings', 'sec_rw_withdrawn_offerings', 0.003],
  ]) {
    const wave19InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave19InfoParsed = JSON.parse(wave19InfoOut);
    assert.equal(wave19InfoParsed.toolName, toolName);
    assert.equal(wave19InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave19InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave19InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-tender-offers-mna', 'sec_tender_offers_mna', 0.0035],
    ['openfda-drug-labels', 'openfda_drug_labels', 0.002],
    ['treasury-rates-of-exchange', 'treasury_rates_of_exchange', 0.002],
    ['noaa-coops-marine-tides', 'noaa_coops_marine_tides', 0.002],
    ['sec-ncsr-fund-reports', 'sec_ncsr_fund_reports', 0.003],
    ['openlibrary-books-catalog', 'openlibrary_books_catalog', 0.002],
  ]) {
    const wave20InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave20InfoParsed = JSON.parse(wave20InfoOut);
    assert.equal(wave20InfoParsed.toolName, toolName);
    assert.equal(wave20InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave20InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave20InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-f1-foreign-ipo', 'sec_f1_foreign_ipo', 0.003],
    ['sec-424b5-equity-offerings', 'sec_424b5_equity_offerings', 0.003],
    ['datacite-research-dois', 'datacite_research_dois', 0.002],
    ['mempool-bitcoin-network', 'mempool_bitcoin_network', 0.002],
    ['sec-424b2-structured-notes', 'sec_424b2_structured_notes', 0.003],
    ['ietf-rfc-standards', 'ietf_rfc_standards', 0.002],
  ]) {
    const wave21InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave21InfoParsed = JSON.parse(wave21InfoOut);
    assert.equal(wave21InfoParsed.toolName, toolName);
    assert.equal(wave21InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave21InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave21InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-s4-merger-registrations', 'sec_s4_merger_registrations', 0.003],
    ['defillama-stablecoins-liquidity', 'defillama_stablecoins_liquidity', 0.002],
    ['treasury-avg-interest-rates', 'treasury_avg_interest_rates', 0.002],
    ['sec-10-12b-corporate-spinoffs', 'sec_10_12b_corporate_spinoffs', 0.003],
    ['openfda-drug-shortages', 'openfda_drug_shortages', 0.002],
    ['github-security-advisories', 'github_security_advisories', 0.002],
  ]) {
    const wave22InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave22InfoParsed = JSON.parse(wave22InfoOut);
    assert.equal(wave22InfoParsed.toolName, toolName);
    assert.equal(wave22InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave22InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave22InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-n-px-proxy-votes', 'sec_n_px_proxy_votes', 0.003],
    ['openfda-cosmetic-events', 'openfda_cosmetic_events', 0.002],
    ['worldbank-macro-indicators', 'worldbank_macro_indicators', 0.002],
    ['sec-n-mfp-money-market', 'sec_n_mfp_money_market', 0.0035],
    ['defillama-protocol-incidents', 'defillama_protocol_incidents', 0.002],
    ['openfda-tobacco-problems', 'openfda_tobacco_problems', 0.002],
  ]) {
    const wave23InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave23InfoParsed = JSON.parse(wave23InfoOut);
    assert.equal(wave23InfoParsed.toolName, toolName);
    assert.equal(wave23InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave23InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave23InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['treasury-daily-yield-curve', 'treasury_daily_yield_curve', 0.002],
    ['defillama-dex-volumes', 'defillama_dex_volumes', 0.002],
    ['sec-abs-ee-securitizations', 'sec_abs_ee_securitizations', 0.003],
    ['sec-n-2-closed-end-funds', 'sec_n_2_closed_end_funds', 0.003],
    ['noaa-space-weather-alerts', 'noaa_space_weather_alerts', 0.002],
    ['cran-r-packages-analytics', 'cran_r_packages_analytics', 0.002],
  ]) {
    const wave24InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave24InfoParsed = JSON.parse(wave24InfoOut);
    assert.equal(wave24InfoParsed.toolName, toolName);
    assert.equal(wave24InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave24InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave24InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['fed-h15-interest-rates', 'fed_h15_interest_rates', 0.002],
    ['sec-f6-adr-depositary-receipts', 'sec_f6_adr_depositary_receipts', 0.003],
    ['reactome-biotech-diseases', 'reactome_biotech_diseases', 0.002],
    ['defillama-fees-revenue', 'defillama_fees_revenue', 0.002],
    ['sec-497k-fund-prospectuses', 'sec_497k_fund_prospectuses', 0.003],
    ['noaa-ndbc-marine-buoys', 'noaa_ndbc_marine_buoys', 0.002],
  ]) {
    const wave25InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave25InfoParsed = JSON.parse(wave25InfoOut);
    assert.equal(wave25InfoParsed.toolName, toolName);
    assert.equal(wave25InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave25InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave25InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['usgs-water-streamflow', 'usgs_water_streamflow', 0.002],
    ['treasury-mts-outlays', 'treasury_mts_outlays', 0.002],
    ['defillama-options-volumes', 'defillama_options_volumes', 0.002],
    ['treasury-buybacks-operations', 'treasury_buybacks_operations', 0.002],
    ['sec-n8f-fund-liquidations', 'sec_n8f_fund_liquidations', 0.003],
    ['sec-40f-canadian-filings', 'sec_40f_canadian_filings', 0.003],
  ]) {
    const wave26InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave26InfoParsed = JSON.parse(wave26InfoOut);
    assert.equal(wave26InfoParsed.toolName, toolName);
    assert.equal(wave26InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave26InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave26InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-8a12b-exchange-listings', 'sec_8a12b_exchange_listings', 0.003],
    ['sec-n14-fund-mergers', 'sec_n14_fund_mergers', 0.003],
    ['treasury-historical-debt', 'treasury_historical_debt', 0.002],
    ['sec-s8-employee-equity-plans', 'sec_s8_employee_equity_plans', 0.003],
    ['aviationweather-sigmet-hazards', 'aviationweather_sigmet_hazards', 0.002],
    ['sec-11k-benefit-plan-reports', 'sec_11k_benefit_plan_reports', 0.003],
  ]) {
    const wave27InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave27InfoParsed = JSON.parse(wave27InfoOut);
    assert.equal(wave27InfoParsed.toolName, toolName);
    assert.equal(wave27InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave27InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave27InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['openfda-device-classification', 'openfda_device_classification', 0.002],
    ['sec-pre14a-proxy-contests', 'sec_pre14a_proxy_contests', 0.003],
    ['sec-form3-initial-insiders', 'sec_form3_initial_insiders', 0.0035],
    ['treasury-mspd-debt-summary', 'treasury_mspd_debt_summary', 0.002],
    ['sec-sc14d9-takeover-defense', 'sec_sc14d9_takeover_defense', 0.003],
    ['treasury-debt-to-penny', 'treasury_debt_to_penny', 0.002],
  ]) {
    const wave28InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave28InfoParsed = JSON.parse(wave28InfoOut);
    assert.equal(wave28InfoParsed.toolName, toolName);
    assert.equal(wave28InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave28InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave28InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['defillama-chains-tvl', 'defillama_chains_tvl', 0.002],
    ['openfda-device-pma', 'openfda_device_pma', 0.002],
    ['sec-sd-conflict-minerals', 'sec_sd_conflict_minerals', 0.003],
    ['sec-10ka-restatements', 'sec_10ka_restatements', 0.003],
    ['openfda-device-udi', 'openfda_device_udi', 0.002],
    ['treasury-interest-expense', 'treasury_interest_expense', 0.002],
  ]) {
    const wave29InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave29InfoParsed = JSON.parse(wave29InfoOut);
    assert.equal(wave29InfoParsed.toolName, toolName);
    assert.equal(wave29InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave29InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave29InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-424b3-merger-prospectuses', 'sec_424b3_merger_prospectuses', 0.003],
    ['sec-6k-foreign-current-reports', 'sec_6k_foreign_current_reports', 0.003],
    ['sec-20f-foreign-annual-reports', 'sec_20f_foreign_annual_reports', 0.003],
    ['sec-posam-effective-amendments', 'sec_posam_effective_amendments', 0.003],
    ['sec-424b4-final-prospectuses', 'sec_424b4_final_prospectuses', 0.003],
    ['sec-fwp-deal-prospectuses', 'sec_fwp_deal_prospectuses', 0.003],
  ]) {
    const wave30InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave30InfoParsed = JSON.parse(wave30InfoOut);
    assert.equal(wave30InfoParsed.toolName, toolName);
    assert.equal(wave30InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave30InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave30InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['defillama-stablecoin-chains', 'defillama_stablecoin_chains', 0.002],
    ['sec-defm14a-merger-proxies', 'sec_defm14a_merger_proxies', 0.003],
    ['sec-485bpos-etf-prospectuses', 'sec_485bpos_etf_prospectuses', 0.003],
    ['treasury-mts-receipts', 'treasury_mts_receipts', 0.002],
    ['sec-s11-reit-registrations', 'sec_s11_reit_registrations', 0.003],
    ['sec-def14c-info-statements', 'sec_def14c_info_statements', 0.003],
  ]) {
    const wave31InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave31InfoParsed = JSON.parse(wave31InfoOut);
    assert.equal(wave31InfoParsed.toolName, toolName);
    assert.equal(wave31InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave31InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave31InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-f10-canadian-registrations', 'sec_f10_canadian_registrations', 0.003],
    ['sec-24f2nt-fund-sales', 'sec_24f2nt_fund_sales', 0.003],
    ['sec-x17a5-broker-dealers', 'sec_x17a5_broker_dealers', 0.003],
    ['sec-1k-rega-annuals', 'sec_1k_rega_annuals', 0.003],
    ['sec-10d-abs-distributions', 'sec_10d_abs_distributions', 0.003],
    ['treasury-tips-cpi', 'treasury_tips_cpi', 0.002],
  ]) {
    const wave32InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave32InfoParsed = JSON.parse(wave32InfoOut);
    assert.equal(wave32InfoParsed.toolName, toolName);
    assert.equal(wave32InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave32InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave32InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['openfda-substance-unii', 'openfda_substance_unii', 0.002],
    ['sec-1u-rega-events', 'sec_1u_rega_events', 0.003],
    ['treasury-schedules-fed-debt', 'treasury_schedules_fed_debt', 0.002],
    ['defillama-stablecoin-prices', 'defillama_stablecoin_prices', 0.002],
    ['sec-ma-municipal-advisors', 'sec_ma_municipal_advisors', 0.003],
    ['sec-1z-rega-exits', 'sec_1z_rega_exits', 0.003],
  ]) {
    const wave33InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave33InfoParsed = JSON.parse(wave33InfoOut);
    assert.equal(wave33InfoParsed.toolName, toolName);
    assert.equal(wave33InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave33InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave33InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-ta2-transfer-agents', 'sec_ta2_transfer_agents', 0.003],
    ['treasury-net-cost', 'treasury_net_cost', 0.002],
    ['sec-497-fund-prospectuses', 'sec_497_fund_prospectuses', 0.003],
    ['sec-cb-crossborder-deals', 'sec_cb_crossborder_deals', 0.003],
    ['nyfed-soma-holdings', 'nyfed_soma_holdings', 0.002],
    ['nyfed-repo-operations', 'nyfed_repo_operations', 0.002],
  ]) {
    const wave34InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave34InfoParsed = JSON.parse(wave34InfoOut);
    assert.equal(wave34InfoParsed.toolName, toolName);
    assert.equal(wave34InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave34InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave34InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-485apos-etf-launches', 'sec_485apos_etf_launches', 0.003],
    ['nyfed-primary-dealers', 'nyfed_primary_dealers', 0.002],
    ['defillama-stablecoin-flows', 'defillama_stablecoin_flows', 0.002],
    ['sec-f3-foreign-shelves', 'sec_f3_foreign_shelves', 0.003],
    ['defillama-tvl-history', 'defillama_tvl_history', 0.002],
    ['sec-s6-uit-trusts', 'sec_s6_uit_trusts', 0.003],
  ]) {
    const wave35InfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const wave35InfoParsed = JSON.parse(wave35InfoOut);
    assert.equal(wave35InfoParsed.toolName, toolName);
    assert.equal(wave35InfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(wave35InfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(wave35InfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-n54a-bdc-elections', 'sec_n54a_bdc_elections', 0.003],
    ['hyperliquid-perps-funding', 'hyperliquid_perps_funding', 0.002],
    ['defillama-dex-aggregators', 'defillama_dex_aggregators', 0.002],
    ['treasury-gold-reserves', 'treasury_gold_reserves', 0.002],
    ['treasury-balance-sheets', 'treasury_balance_sheets', 0.002],
    ['defillama-bridge-aggregators', 'defillama_bridge_aggregators', 0.002],
    ['sec-n1a-fund-registrations', 'sec_n1a_fund_registrations', 0.003],
    ['sec-atsn-dark-pools', 'sec_atsn_dark_pools', 0.003],
    ['okx-perps-open-interest', 'okx_perps_open_interest', 0.002],
    ['sec-n8a-investment-companies', 'sec_n8a_investment_companies', 0.003],
    ['dydx-perps-markets', 'dydx_perps_markets', 0.002],
    ['hyperliquid-spot-markets', 'hyperliquid_spot_markets', 0.002],
    ['openfda-historical-notices', 'openfda_historical_notices', 0.002],
    ['gitlab-oss-projects', 'gitlab_oss_projects', 0.002],
    ['okx-spot-markets', 'okx_spot_markets', 0.002],
    ['treasury-sb-value', 'treasury_sb_value', 0.002],
    ['sec-n4-variable-annuities', 'sec_n4_variable_annuities', 0.003],
    ['fdic-branch-deposits', 'fdic_branch_deposits', 0.002],
    ['fdic-bank-branches', 'fdic_bank_branches', 0.002],
    ['fdic-bank-mergers', 'fdic_bank_mergers', 0.002],
    ['worldbank-development-projects', 'worldbank_development_projects', 0.002],
    ['sec-10qa-restatements', 'sec_10qa_restatements', 0.003],
    ['sec-n6-variable-life', 'sec_n6_variable_life', 0.003],
    ['nyfed-securities-lending', 'nyfed_securities_lending', 0.002],
    ['sec-15f12b-foreign-exits', 'sec_15f12b_foreign_exits', 0.003],
    ['treasury-mspd-cusips', 'treasury_mspd_cusips', 0.002],
    ['fdic-bank-demographics', 'fdic_bank_demographics', 0.002],
    ['sec-posasr-shelf-amendments', 'sec_posasr_shelf_amendments', 0.003],
    ['defillama-lsd-staking', 'defillama_lsd_staking', 0.002],
    ['sec-abs15g-securitizations', 'sec_abs15g_securitizations', 0.003],
    ['treasury-mspd-debt-limit', 'treasury_mspd_debt_limit', 0.002],
    ['sec-424b1-prospectuses', 'sec_424b1_prospectuses', 0.003],
    ['sec-f8-f80-canadian-ma', 'sec_f8_f80_canadian_ma', 0.003],
    ['sec-13fnt-institutional-notices', 'sec_13fnt_institutional_notices', 0.003],
    ['sec-sf1-sf3-securitizations', 'sec_sf1_sf3_securitizations', 0.003],
    ['sec-424b8-abs-prospectuses', 'sec_424b8_abs_prospectuses', 0.003],
    ['sec-485bxt-etf-delays', 'sec_485bxt_etf_delays', 0.003],
    ['treasury-mts-summary', 'treasury_mts_summary', 0.002],
    ['epa-ghg-emissions-facilities', 'epa_ghg_emissions_facilities', 0.002],
    ['usgs-monitoring-locations', 'usgs_monitoring_locations', 0.002],
    ['sec-497vpi-annuity-prospectuses', 'sec_497vpi_annuity_prospectuses', 0.003],
    ['treasury-dts-cash-flows', 'treasury_dts_cash_flows', 0.002],
    ['treasury-mspd-strips', 'treasury_mspd_strips', 0.002],
    ['fdic-bank-industry-summary', 'fdic_bank_industry_summary', 0.002],
    ['sec-n23c-interval-funds', 'sec_n23c_interval_funds', 0.003],
    ['sec-40app-exemptive-relief', 'sec_40app_exemptive_relief', 0.003],
    ['treasury-dts-public-debt-ops', 'treasury_dts_public_debt_ops', 0.002],
    ['bis-central-bank-fx', 'bis_central_bank_fx', 0.002],
    ['sec-pos462b-upsize-offerings', 'sec_pos462b_upsize_offerings', 0.003],
    ['sec-40-17f2-custody-audits', 'sec_40_17f2_custody_audits', 0.003],
    ['nyfed-treasury-operations', 'nyfed_treasury_operations', 0.002],
    ['ecb-euro-yield-curve', 'ecb_euro_yield_curve', 0.002],
    ['ecb-estr-benchmark', 'ecb_estr_benchmark', 0.002],
  ]) {
    const syncInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const syncInfoParsed = JSON.parse(syncInfoOut);
    assert.equal(syncInfoParsed.toolName, toolName);
    assert.equal(syncInfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(syncInfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(syncInfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['treasury-dts-tax-refunds', 'treasury_dts_tax_refunds', 0.002],
    ['sec-mai-muni-reps', 'sec_mai_muni_reps', 0.003],
    ['sec-n8b2-uit-registrations', 'sec_n8b2_uit_registrations', 0.003],
    ['sec-t3-trust-indentures', 'sec_t3_trust_indentures', 0.003],
    ['sec-253g-rega-supplements', 'sec_253g_rega_supplements', 0.003],
    ['treasury-mts-financing', 'treasury_mts_financing', 0.002],
    ['sec-s3d-drip-plans', 'sec_s3d_drip_plans', 0.003],
    ['treasury-dts-tax-deposits', 'treasury_dts_tax_deposits', 0.002],
    ['treasury-mspd-debt-held-public', 'treasury_mspd_debt_held_public', 0.002],
  ]) {
    const syncInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const syncInfoParsed = JSON.parse(syncInfoOut);
    assert.equal(syncInfoParsed.toolName, toolName);
    assert.equal(syncInfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(syncInfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(syncInfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-form5-annual-insiders', 'sec_form5_annual_insiders', 0.003],
    ['sec-424b7-resale-prospectuses', 'sec_424b7_resale_prospectuses', 0.003],
    ['treasury-dts-debt-limit', 'treasury_dts_debt_limit', 0.002],
    ['treasury-dts-cash-investments', 'treasury_dts_cash_investments', 0.002],
    ['treasury-mts-budget-results', 'treasury_mts_budget_results', 0.002],
    ['sec-delam-ipo-delays', 'sec_delam_ipo_delays', 0.003],
    ['sec-18k-sovereign-debt', 'sec_18k_sovereign_debt', 0.003],
    ['sec-497ad-fund-ads', 'sec_497ad_fund_ads', 0.003],
    ['treasury-mts-receipts-outlays', 'treasury_mts_receipts_outlays', 0.002],
  ]) {
    const syncInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const syncInfoParsed = JSON.parse(syncInfoOut);
    assert.equal(syncInfoParsed.toolName, toolName);
    assert.equal(syncInfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(syncInfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(syncInfoParsed.inputSchema.required, []);
  }

  for (const [slug, toolName, expectedPrice] of [
    ['sec-425-merger-communications', 'sec_425_merger_communications', 0.003],
    ['treasury-mts-monthly-flow', 'treasury_mts_monthly_flow', 0.002],
    ['treasury-savings-bonds-pcs', 'treasury_savings_bonds_pcs', 0.002],
    ['sec-posex-exhibit-amendments', 'sec_posex_exhibit_amendments', 0.003],
    ['sec-aw-amendment-withdrawals', 'sec_aw_amendment_withdrawals', 0.003],
    ['treasury-title-xii-advances', 'treasury_title_xii_advances', 0.002],
    ['sec-497j-fund-certifications', 'sec_497j_fund_certifications', 0.003],
    ['sec-40-24b2-fund-literature', 'sec_40_24b2_fund_literature', 0.003],
    ['treasury-slgs-muni-securities', 'treasury_slgs_muni_securities', 0.002],
    ['sec-ncsrs-semiannual-reports', 'sec_ncsrs_semiannual_reports', 0.003],
    ['sec-1sa-rega-semiannuals', 'sec_1sa_rega_semiannuals', 0.003],
    ['treasury-securities-redemptions', 'treasury_securities_redemptions', 0.002],
    ['sec-car-regcf-annuals', 'sec_car_regcf_annuals', 0.003],
    ['sec-ta1-transfer-agents', 'sec_ta1_transfer_agents', 0.003],
    ['treasury-securities-sales-term', 'treasury_securities_sales_term', 0.002],
    ['treasury-dts-tax-transfers', 'treasury_dts_tax_transfers', 0.002],
    ['treasury-savings-bonds-mud', 'treasury_savings_bonds_mud', 0.002],
    ['treasury-mts-agency-borrowing', 'treasury_mts_agency_borrowing', 0.002],
    ['treasury-mts-trust-investments', 'treasury_mts_trust_investments', 0.002],
    ['treasury-mts-loan-financing', 'treasury_mts_loan_financing', 0.002],
    ['treasury-mts-trust-fund-impact', 'treasury_mts_trust_fund_impact', 0.002],
  ]) {
    const syncInfoOut = execFileSync(process.execPath, [CLI_PATH, 'info', slug, '--json'], {
      encoding: 'utf8',
    });
    const syncInfoParsed = JSON.parse(syncInfoOut);
    assert.equal(syncInfoParsed.toolName, toolName);
    assert.equal(syncInfoParsed.actorId, `murmuring_booth/${slug}`);
    assert.equal(syncInfoParsed.pricePerItemUsd, expectedPrice);
    assert.deepEqual(syncInfoParsed.inputSchema.required, []);
  }
});
