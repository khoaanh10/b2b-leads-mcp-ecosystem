"""Comprehensive test suite for apify-b2b-leads SDK, Exporters, Agent Tools & CLI."""

from __future__ import annotations

import asyncio
import csv
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from apify_b2b_leads import (
    ACTORS,
    ACTORS_BY_SLUG,
    APIFY_STORE_PROFILE_URL,
    APIFY_USERNAME,
    ApifyAPIError,
    ApifyAuthError,
    ApifyRateLimitError,
    AsyncB2BLeadsClient,
    B2BLeadsClient,
    build_agent_tools,
    build_crewai_tools,
    build_langchain_tools,
    dispatch_tool_call,
    estimate_actor_cost,
    export_csv,
    export_jsonl,
    flatten_record,
    get_actor,
    get_anthropic_tools,
    get_openai_tools,
    list_actors,
    register_fastmcp_tools,
)
from apify_b2b_leads.cli import main as cli_main

EXPECTED_SLUGS = {
    "unified-ats-jobs-scraper",
    "shopify-leads-catalog",
    "appstore-aso-reviews",
    "google-play-reviews-intel",
    "substack-creator-leads",
    "sec-form-d-startup-leads",
    "yc-startup-founder-leads",
    "domain-contact-tech-leads",
    "chrome-webstore-intel",
    "clinical-trials-sponsor-leads",
    "podcast-host-email-leads",
    "woocommerce-leads-catalog",
    "google-news-pr-monitor",
    "remote-jobs-mega-feed",
    "domain-whois-dns-security",
    "hn-hiring-launch-leads",
    "us-federal-contract-leads",
    "youtube-video-intel-api",
    "openfda-recalls-intel",
    "devtools-maintainer-leads",
    "arxiv-openalex-researchers",
    "dexscreener-token-intel",
    "mastodon-fediverse-leads",
    "sitemap-jsonld-extractor",
    "devto-author-sponsor-leads",
    "sec-form4-insider-trading",
    "sec-13f-hedge-fund-holdings",
    "sec-8k-material-events",
    "worldbank-procurement-tenders",
    "eu-ted-public-tenders",
    "nvd-cisa-kev-vuln-intel",
    "crossref-grant-funded-labs",
    "wikidata-company-entity-graph",
    "apple-podcasts-episode-sponsors",
    "chrome-firefox-addon-cross-market",
    "nih-reporter-biotech-grants",
    "federal-register-reg-intel",
    "epa-echo-compliance-intel",
    "openfda-maude-device-events",
    "clinicaltrials-gov-biotech",
    "sec-xbrl-financial-facts",
    "usaspending-gov-contracts",
    "cms-open-payments-pharma",
    "fdic-bank-financials",
    "treasury-fiscal-debt",
    "openfda-fda-recalls-events",
    "nih-reporter-biomed-grants",
    "federal-register-regulations",
    "gleif-corporate-lei-graph",
    "propublica-nonprofit-990",
    "europepmc-biomed-publications",
    "sec-form-d-reg-d-offerings",
    "defillama-yields-tvl-intel",
    "cpsc-product-recalls",
    "arxiv-ai-research-preprints",
    "openfda-drugs-approvals-nda",
    "sec-s1-ipo-filings",
    "usgs-earthquakes-catastrophe",
    "huggingface-models-spaces-intel",
    "osv-supply-chain-vuln-intel",
    "openfda-faers-drug-events",
    "npm-registry-maintainer-leads",
    "sec-10k-10q-filings",
    "pubchem-pharma-compounds",
    "sec-13d-activist-holdings",
    "crates-io-rust-ecosystem",
    "ror-research-org-graph",
    "sec-def14a-proxy-comp",
    "dockerhub-container-intel",
    "nuget-dotnet-packages",
    "nhtsa-vehicle-recalls",
    "wikimedia-brand-attention",
    "rubygems-maintainer-leads",
    "pypistats-python-downloads",
    "defillama-protocols-tvl",
    "nasa-eonet-natural-hazards",
    "dexscreener-token-pools",
    "imf-weo-macro-forecasts",
    "hackernews-yc-hiring-launches",
    "sec-form-c-crowdfunding",
    "openfda-device-510k",
    "geckoterminal-dex-pools",
    "kraken-spot-markets",
    "orcid-research-scholars",
    "zenodo-open-research",
    "deps-dev-openssf-intel",
    "openfda-food-enforcement",
    "nws-active-weather-alerts",
    "coinbase-spot-market",
    "aviationweather-metar-ops",
    "sec-form-144-insider-sales",
    "frankfurter-ecb-fx-rates",
    "apple-podcasts-top-charts",
    "sec-reg-a-offerings",
    "nyfed-reference-rates",
    "kraken-futures-funding",
    "sec-nport-fund-holdings",
    "deribit-crypto-options-iv",
    "packagist-php-packages",
    "openfda-ndc-directory",
    "openfda-animal-vet-events",
    "homebrew-cli-analytics",
    "sec-n-cen-fund-census",
    "treasury-debt-auctions",
    "epa-tri-facilities",
    "fdic-bank-failures",
    "sec-nt-late-filings",
    "hex-elixir-packages",
    "polymarket-prediction-markets",
    "kalshi-prediction-markets",
    "sec-25-nse-delistings",
    "openfda-drug-enforcement",
    "treasury-tga-liquidity",
    "sec-s3-shelf-registrations",
    "openfda-device-recalls",
    "openfda-food-adverse-events",
    "sec-form-15-deregistrations",
    "nhtsa-safety-complaints",
    "uniprot-biotech-proteins",
    "sec-rw-withdrawn-offerings",
    "sec-tender-offers-mna",
    "openfda-drug-labels",
    "treasury-rates-of-exchange",
    "noaa-coops-marine-tides",
    "sec-ncsr-fund-reports",
    "openlibrary-books-catalog",
    "sec-f1-foreign-ipo",
    "sec-424b5-equity-offerings",
    "datacite-research-dois",
    "mempool-bitcoin-network",
    "sec-424b2-structured-notes",
    "ietf-rfc-standards",
    "sec-s4-merger-registrations",
    "defillama-stablecoins-liquidity",
    "treasury-avg-interest-rates",
    "sec-10-12b-corporate-spinoffs",
    "openfda-drug-shortages",
    "github-security-advisories",
    "sec-n-px-proxy-votes",
    "openfda-cosmetic-events",
    "worldbank-macro-indicators",
    "sec-n-mfp-money-market",
    "defillama-protocol-incidents",
    "openfda-tobacco-problems",
    "treasury-daily-yield-curve",
    "defillama-dex-volumes",
    "sec-abs-ee-securitizations",
    "sec-n-2-closed-end-funds",
    "noaa-space-weather-alerts",
    "cran-r-packages-analytics",
    "fed-h15-interest-rates",
    "sec-f6-adr-depositary-receipts",
    "reactome-biotech-diseases",
    "defillama-fees-revenue",
    "sec-497k-fund-prospectuses",
    "noaa-ndbc-marine-buoys",
    "usgs-water-streamflow",
    "treasury-mts-outlays",
    "defillama-options-volumes",
    "treasury-buybacks-operations",
    "sec-n8f-fund-liquidations",
    "sec-40f-canadian-filings",
    "sec-8a12b-exchange-listings",
    "sec-n14-fund-mergers",
    "treasury-historical-debt",
    "sec-s8-employee-equity-plans",
    "aviationweather-sigmet-hazards",
    "sec-11k-benefit-plan-reports",
    "openfda-device-classification",
    "sec-pre14a-proxy-contests",
    "sec-form3-initial-insiders",
    "treasury-mspd-debt-summary",
    "sec-sc14d9-takeover-defense",
    "treasury-debt-to-penny",
    "defillama-chains-tvl",
    "openfda-device-pma",
    "sec-sd-conflict-minerals",
    "sec-10ka-restatements",
    "openfda-device-udi",
    "treasury-interest-expense",
    "sec-424b3-merger-prospectuses",
    "sec-6k-foreign-current-reports",
    "sec-20f-foreign-annual-reports",
    "sec-posam-effective-amendments",
    "sec-424b4-final-prospectuses",
    "sec-fwp-deal-prospectuses",
    "defillama-stablecoin-chains",
    "sec-defm14a-merger-proxies",
    "sec-485bpos-etf-prospectuses",
    "treasury-mts-receipts",
    "sec-s11-reit-registrations",
    "sec-def14c-info-statements",
    "sec-f10-canadian-registrations",
    "sec-24f2nt-fund-sales",
    "sec-x17a5-broker-dealers",
    "sec-1k-rega-annuals",
    "sec-10d-abs-distributions",
    "treasury-tips-cpi",
    "openfda-substance-unii",
    "sec-1u-rega-events",
    "treasury-schedules-fed-debt",
    "defillama-stablecoin-prices",
    "sec-ma-municipal-advisors",
    "sec-1z-rega-exits",
    "sec-ta2-transfer-agents",
    "treasury-net-cost",
    "sec-497-fund-prospectuses",
    "sec-cb-crossborder-deals",
    "nyfed-soma-holdings",
    "nyfed-repo-operations",
    "sec-485apos-etf-launches",
    "nyfed-primary-dealers",
    "defillama-stablecoin-flows",
    "sec-f3-foreign-shelves",
    "defillama-tvl-history",
    "sec-s6-uit-trusts",
    "sec-n54a-bdc-elections",
    "hyperliquid-perps-funding",
    "defillama-dex-aggregators",
    "treasury-gold-reserves",
    "treasury-balance-sheets",
    "defillama-bridge-aggregators",
    "sec-n1a-fund-registrations",
    "sec-atsn-dark-pools",
    "okx-perps-open-interest",
    "sec-n8a-investment-companies",
    "dydx-perps-markets",
    "hyperliquid-spot-markets",
    "openfda-historical-notices",
    "gitlab-oss-projects",
    "okx-spot-markets",
    "treasury-sb-value",
    "sec-n4-variable-annuities",
    "fdic-branch-deposits",
    "fdic-bank-branches",
    "fdic-bank-mergers",
    "worldbank-development-projects",
    "sec-10qa-restatements",
    "sec-n6-variable-life",
    "nyfed-securities-lending",
    "sec-15f12b-foreign-exits",
    "treasury-mspd-cusips",
    "fdic-bank-demographics",
    "sec-posasr-shelf-amendments",
    "defillama-lsd-staking",
    "sec-abs15g-securitizations",
    "treasury-mspd-debt-limit",
    "sec-424b1-prospectuses",
    "sec-f8-f80-canadian-ma",
    "sec-13fnt-institutional-notices",
    "sec-sf1-sf3-securitizations",
    "sec-424b8-abs-prospectuses",
    "sec-485bxt-etf-delays",
    "treasury-mts-summary",
    "epa-ghg-emissions-facilities",
    "usgs-monitoring-locations",
    "sec-497vpi-annuity-prospectuses",
    "treasury-dts-cash-flows",
    "treasury-mspd-strips",
    "fdic-bank-industry-summary",
    "sec-n23c-interval-funds",
    "sec-40app-exemptive-relief",
    "treasury-dts-public-debt-ops",
    "bis-central-bank-fx",
    "sec-pos462b-upsize-offerings",
    "sec-40-17f2-custody-audits",
    "nyfed-treasury-operations",
    "ecb-euro-yield-curve",
    "ecb-estr-benchmark",
    "treasury-dts-tax-refunds",
    "sec-mai-muni-reps",
    "sec-n8b2-uit-registrations",
    "sec-t3-trust-indentures",
    "sec-253g-rega-supplements",
    "treasury-mts-financing",
    "sec-s3d-drip-plans",
    "treasury-dts-tax-deposits",
    "treasury-mspd-debt-held-public",
    "sec-form5-annual-insiders",
    "sec-424b7-resale-prospectuses",
    "treasury-dts-debt-limit",
    "treasury-dts-cash-investments",
    "treasury-mts-budget-results",
    "sec-delam-ipo-delays",
    "sec-18k-sovereign-debt",
    "sec-497ad-fund-ads",
    "treasury-mts-receipts-outlays",
    "sec-425-merger-communications",
    "treasury-mts-monthly-flow",
    "treasury-savings-bonds-pcs",
    "sec-posex-exhibit-amendments",
    "sec-aw-amendment-withdrawals",
    "treasury-title-xii-advances",
    "sec-497j-fund-certifications",
    "sec-40-24b2-fund-literature",
    "treasury-slgs-muni-securities",
    "sec-ncsrs-semiannual-reports",
    "sec-1sa-rega-semiannuals",
    "treasury-securities-redemptions",
    "sec-car-regcf-annuals",
    "sec-ta1-transfer-agents",
    "treasury-securities-sales-term",
    "treasury-dts-tax-transfers",
    "treasury-savings-bonds-mud",
    "treasury-mts-agency-borrowing",
    "treasury-mts-trust-investments",
    "treasury-mts-loan-financing",
    "treasury-mts-trust-fund-impact",
}

HARD_PROTOCOL_PRICES = {
    "sec-form4-insider-trading": 0.003,
    "sec-13f-hedge-fund-holdings": 0.0035,
    "sec-8k-material-events": 0.003,
    "worldbank-procurement-tenders": 0.002,
    "eu-ted-public-tenders": 0.0025,
    "nvd-cisa-kev-vuln-intel": 0.0025,
    "crossref-grant-funded-labs": 0.0022,
    "wikidata-company-entity-graph": 0.0025,
    "apple-podcasts-episode-sponsors": 0.0025,
    "chrome-firefox-addon-cross-market": 0.002,
    "nih-reporter-biotech-grants": 0.003,
    "federal-register-reg-intel": 0.002,
    "epa-echo-compliance-intel": 0.0025,
    "openfda-maude-device-events": 0.0025,
    "clinicaltrials-gov-biotech": 0.004,
    "sec-xbrl-financial-facts": 0.003,
    "usaspending-gov-contracts": 0.003,
    "cms-open-payments-pharma": 0.003,
    "fdic-bank-financials": 0.002,
    "treasury-fiscal-debt": 0.002,
    "openfda-fda-recalls-events": 0.002,
    "nih-reporter-biomed-grants": 0.0025,
    "federal-register-regulations": 0.002,
    "gleif-corporate-lei-graph": 0.002,
    "propublica-nonprofit-990": 0.002,
    "europepmc-biomed-publications": 0.002,
    "sec-form-d-reg-d-offerings": 0.002,
    "defillama-yields-tvl-intel": 0.002,
    "cpsc-product-recalls": 0.002,
    "arxiv-ai-research-preprints": 0.002,
    "openfda-drugs-approvals-nda": 0.002,
    "sec-s1-ipo-filings": 0.002,
    "usgs-earthquakes-catastrophe": 0.002,
    "huggingface-models-spaces-intel": 0.002,
    "osv-supply-chain-vuln-intel": 0.002,
    "openfda-faers-drug-events": 0.002,
    "npm-registry-maintainer-leads": 0.002,
    "sec-10k-10q-filings": 0.002,
    "pubchem-pharma-compounds": 0.002,
    "sec-13d-activist-holdings": 0.003,
    "crates-io-rust-ecosystem": 0.002,
    "ror-research-org-graph": 0.002,
    "sec-def14a-proxy-comp": 0.002,
    "dockerhub-container-intel": 0.002,
    "nuget-dotnet-packages": 0.002,
    "nhtsa-vehicle-recalls": 0.002,
    "wikimedia-brand-attention": 0.002,
    "rubygems-maintainer-leads": 0.002,
    "pypistats-python-downloads": 0.002,
    "defillama-protocols-tvl": 0.002,
    "nasa-eonet-natural-hazards": 0.002,
    "dexscreener-token-pools": 0.002,
    "imf-weo-macro-forecasts": 0.002,
    "hackernews-yc-hiring-launches": 0.002,
    "sec-form-c-crowdfunding": 0.0035,
    "openfda-device-510k": 0.002,
    "geckoterminal-dex-pools": 0.002,
    "kraken-spot-markets": 0.002,
    "orcid-research-scholars": 0.002,
    "zenodo-open-research": 0.002,
    "deps-dev-openssf-intel": 0.003,
    "openfda-food-enforcement": 0.002,
    "nws-active-weather-alerts": 0.002,
    "coinbase-spot-market": 0.002,
    "aviationweather-metar-ops": 0.002,
    "sec-form-144-insider-sales": 0.0035,
    "frankfurter-ecb-fx-rates": 0.002,
    "apple-podcasts-top-charts": 0.002,
    "sec-reg-a-offerings": 0.0035,
    "nyfed-reference-rates": 0.002,
    "kraken-futures-funding": 0.002,
    "sec-nport-fund-holdings": 0.0035,
    "deribit-crypto-options-iv": 0.002,
    "packagist-php-packages": 0.002,
    "openfda-ndc-directory": 0.002,
    "openfda-animal-vet-events": 0.002,
    "homebrew-cli-analytics": 0.002,
    "sec-n-cen-fund-census": 0.0035,
    "treasury-debt-auctions": 0.002,
    "epa-tri-facilities": 0.002,
    "fdic-bank-failures": 0.002,
    "sec-nt-late-filings": 0.003,
    "hex-elixir-packages": 0.002,
    "polymarket-prediction-markets": 0.002,
    "kalshi-prediction-markets": 0.002,
    "sec-25-nse-delistings": 0.003,
    "openfda-drug-enforcement": 0.002,
    "treasury-tga-liquidity": 0.002,
    "sec-s3-shelf-registrations": 0.003,
    "openfda-device-recalls": 0.002,
    "openfda-food-adverse-events": 0.002,
    "sec-form-15-deregistrations": 0.003,
    "nhtsa-safety-complaints": 0.002,
    "uniprot-biotech-proteins": 0.002,
    "sec-rw-withdrawn-offerings": 0.003,
    "sec-tender-offers-mna": 0.0035,
    "openfda-drug-labels": 0.002,
    "treasury-rates-of-exchange": 0.002,
    "noaa-coops-marine-tides": 0.002,
    "sec-ncsr-fund-reports": 0.003,
    "openlibrary-books-catalog": 0.002,
    "sec-f1-foreign-ipo": 0.003,
    "sec-424b5-equity-offerings": 0.003,
    "datacite-research-dois": 0.002,
    "mempool-bitcoin-network": 0.002,
    "sec-424b2-structured-notes": 0.003,
    "ietf-rfc-standards": 0.002,
    "sec-s4-merger-registrations": 0.003,
    "defillama-stablecoins-liquidity": 0.002,
    "treasury-avg-interest-rates": 0.002,
    "sec-10-12b-corporate-spinoffs": 0.003,
    "openfda-drug-shortages": 0.002,
    "github-security-advisories": 0.002,
    "sec-n-px-proxy-votes": 0.003,
    "openfda-cosmetic-events": 0.002,
    "worldbank-macro-indicators": 0.002,
    "sec-n-mfp-money-market": 0.0035,
    "defillama-protocol-incidents": 0.002,
    "openfda-tobacco-problems": 0.002,
    "treasury-daily-yield-curve": 0.002,
    "defillama-dex-volumes": 0.002,
    "sec-abs-ee-securitizations": 0.003,
    "sec-n-2-closed-end-funds": 0.003,
    "noaa-space-weather-alerts": 0.002,
    "cran-r-packages-analytics": 0.002,
    "fed-h15-interest-rates": 0.002,
    "sec-f6-adr-depositary-receipts": 0.003,
    "reactome-biotech-diseases": 0.002,
    "defillama-fees-revenue": 0.002,
    "sec-497k-fund-prospectuses": 0.003,
    "noaa-ndbc-marine-buoys": 0.002,
    "usgs-water-streamflow": 0.002,
    "treasury-mts-outlays": 0.002,
    "defillama-options-volumes": 0.002,
    "treasury-buybacks-operations": 0.002,
    "sec-n8f-fund-liquidations": 0.003,
    "sec-40f-canadian-filings": 0.003,
    "sec-8a12b-exchange-listings": 0.003,
    "sec-n14-fund-mergers": 0.003,
    "treasury-historical-debt": 0.002,
    "sec-s8-employee-equity-plans": 0.003,
    "aviationweather-sigmet-hazards": 0.002,
    "sec-11k-benefit-plan-reports": 0.003,
    "openfda-device-classification": 0.002,
    "sec-pre14a-proxy-contests": 0.003,
    "sec-form3-initial-insiders": 0.0035,
    "treasury-mspd-debt-summary": 0.002,
    "sec-sc14d9-takeover-defense": 0.003,
    "treasury-debt-to-penny": 0.002,
    "defillama-chains-tvl": 0.002,
    "openfda-device-pma": 0.002,
    "sec-sd-conflict-minerals": 0.003,
    "sec-10ka-restatements": 0.003,
    "openfda-device-udi": 0.002,
    "treasury-interest-expense": 0.002,
    "sec-424b3-merger-prospectuses": 0.003,
    "sec-6k-foreign-current-reports": 0.003,
    "sec-20f-foreign-annual-reports": 0.003,
    "sec-posam-effective-amendments": 0.003,
    "sec-424b4-final-prospectuses": 0.003,
    "sec-fwp-deal-prospectuses": 0.003,
    "defillama-stablecoin-chains": 0.002,
    "sec-defm14a-merger-proxies": 0.003,
    "sec-485bpos-etf-prospectuses": 0.003,
    "treasury-mts-receipts": 0.002,
    "sec-s11-reit-registrations": 0.003,
    "sec-def14c-info-statements": 0.003,
    "sec-f10-canadian-registrations": 0.003,
    "sec-24f2nt-fund-sales": 0.003,
    "sec-x17a5-broker-dealers": 0.003,
    "sec-1k-rega-annuals": 0.003,
    "sec-10d-abs-distributions": 0.003,
    "treasury-tips-cpi": 0.002,
    "openfda-substance-unii": 0.002,
    "sec-1u-rega-events": 0.003,
    "treasury-schedules-fed-debt": 0.002,
    "defillama-stablecoin-prices": 0.002,
    "sec-ma-municipal-advisors": 0.003,
    "sec-1z-rega-exits": 0.003,
    "sec-ta2-transfer-agents": 0.003,
    "treasury-net-cost": 0.002,
    "sec-497-fund-prospectuses": 0.003,
    "sec-cb-crossborder-deals": 0.003,
    "nyfed-soma-holdings": 0.002,
    "nyfed-repo-operations": 0.002,
    "sec-485apos-etf-launches": 0.003,
    "nyfed-primary-dealers": 0.002,
    "defillama-stablecoin-flows": 0.002,
    "sec-f3-foreign-shelves": 0.003,
    "defillama-tvl-history": 0.002,
    "sec-s6-uit-trusts": 0.003,
    "sec-n54a-bdc-elections": 0.003,
    "hyperliquid-perps-funding": 0.002,
    "defillama-dex-aggregators": 0.002,
    "treasury-gold-reserves": 0.002,
    "treasury-balance-sheets": 0.002,
    "defillama-bridge-aggregators": 0.002,
    "sec-n1a-fund-registrations": 0.003,
    "sec-atsn-dark-pools": 0.003,
    "okx-perps-open-interest": 0.002,
    "sec-n8a-investment-companies": 0.003,
    "dydx-perps-markets": 0.002,
    "hyperliquid-spot-markets": 0.002,
    "openfda-historical-notices": 0.002,
    "gitlab-oss-projects": 0.002,
    "okx-spot-markets": 0.002,
    "treasury-sb-value": 0.002,
    "sec-n4-variable-annuities": 0.003,
    "fdic-branch-deposits": 0.002,
    "fdic-bank-branches": 0.002,
    "fdic-bank-mergers": 0.002,
    "worldbank-development-projects": 0.002,
    "sec-10qa-restatements": 0.003,
    "sec-n6-variable-life": 0.003,
    "nyfed-securities-lending": 0.002,
    "sec-15f12b-foreign-exits": 0.003,
    "treasury-mspd-cusips": 0.002,
    "fdic-bank-demographics": 0.002,
    "sec-posasr-shelf-amendments": 0.003,
    "defillama-lsd-staking": 0.002,
    "sec-abs15g-securitizations": 0.003,
    "treasury-mspd-debt-limit": 0.002,
    "sec-424b1-prospectuses": 0.003,
    "sec-f8-f80-canadian-ma": 0.003,
    "sec-13fnt-institutional-notices": 0.003,
    "sec-sf1-sf3-securitizations": 0.003,
    "sec-424b8-abs-prospectuses": 0.003,
    "sec-485bxt-etf-delays": 0.003,
    "treasury-mts-summary": 0.002,
    "epa-ghg-emissions-facilities": 0.002,
    "usgs-monitoring-locations": 0.002,
    "sec-497vpi-annuity-prospectuses": 0.003,
    "treasury-dts-cash-flows": 0.002,
    "treasury-mspd-strips": 0.002,
    "fdic-bank-industry-summary": 0.002,
    "sec-n23c-interval-funds": 0.003,
    "sec-40app-exemptive-relief": 0.003,
    "treasury-dts-public-debt-ops": 0.002,
    "bis-central-bank-fx": 0.002,
    "sec-pos462b-upsize-offerings": 0.003,
    "sec-40-17f2-custody-audits": 0.003,
    "nyfed-treasury-operations": 0.002,
    "ecb-euro-yield-curve": 0.002,
    "ecb-estr-benchmark": 0.002,
    "treasury-dts-tax-refunds": 0.002,
    "sec-mai-muni-reps": 0.003,
    "sec-n8b2-uit-registrations": 0.003,
    "sec-t3-trust-indentures": 0.003,
    "sec-253g-rega-supplements": 0.003,
    "treasury-mts-financing": 0.002,
    "sec-s3d-drip-plans": 0.003,
    "treasury-dts-tax-deposits": 0.002,
    "treasury-mspd-debt-held-public": 0.002,
    "sec-form5-annual-insiders": 0.003,
    "sec-424b7-resale-prospectuses": 0.003,
    "treasury-dts-debt-limit": 0.002,
    "treasury-dts-cash-investments": 0.002,
    "treasury-mts-budget-results": 0.002,
    "sec-delam-ipo-delays": 0.003,
    "sec-18k-sovereign-debt": 0.003,
    "sec-497ad-fund-ads": 0.003,
    "treasury-mts-receipts-outlays": 0.002,
    "sec-425-merger-communications": 0.003,
    "treasury-mts-monthly-flow": 0.002,
    "treasury-savings-bonds-pcs": 0.002,
    "sec-posex-exhibit-amendments": 0.003,
    "sec-aw-amendment-withdrawals": 0.003,
    "treasury-title-xii-advances": 0.002,
    "sec-497j-fund-certifications": 0.003,
    "sec-40-24b2-fund-literature": 0.003,
    "treasury-slgs-muni-securities": 0.002,
    "sec-ncsrs-semiannual-reports": 0.003,
    "sec-1sa-rega-semiannuals": 0.003,
    "treasury-securities-redemptions": 0.002,
    "sec-car-regcf-annuals": 0.003,
    "sec-ta1-transfer-agents": 0.003,
    "treasury-securities-sales-term": 0.002,
    "treasury-dts-tax-transfers": 0.002,
    "treasury-savings-bonds-mud": 0.002,
    "treasury-mts-agency-borrowing": 0.002,
    "treasury-mts-trust-investments": 0.002,
    "treasury-mts-loan-financing": 0.002,
    "treasury-mts-trust-fund-impact": 0.002,
}


# ---------------------------------------------------------------------------
# 1. Catalog & Client Method Coverage (All 308 Actors)
# ---------------------------------------------------------------------------


def test_catalog_contains_all_308_actors() -> None:
    assert len(ACTORS) == 308
    assert set(ACTORS_BY_SLUG.keys()) == EXPECTED_SLUGS
    assert len({a.method_name for a in ACTORS}) == 308
    assert len(EXPECTED_SLUGS) == 308
    assert len(HARD_PROTOCOL_PRICES) == 283
    for actor in ACTORS:
        assert actor.actor_id == f"{APIFY_USERNAME}~{actor.slug}"
        assert actor.store_url == f"https://apify.com/{APIFY_USERNAME}/{actor.slug}"
        assert actor.run_sync_url == (
            f"https://api.apify.com/v2/acts/{APIFY_USERNAME}~{actor.slug}/run-sync-get-dataset-items"
        )
        assert actor.price_per_item_usd > 0
        assert actor.input_schema.get("type") == "object"


def test_all_308_typed_methods_exist_on_sync_and_async_clients() -> None:
    import inspect

    for actor in ACTORS:
        sync_fn = getattr(B2BLeadsClient, actor.method_name, None)
        async_fn = getattr(AsyncB2BLeadsClient, actor.method_name, None)
        assert callable(sync_fn), f"Missing sync method {actor.method_name}"
        assert callable(async_fn), f"Missing async method {actor.method_name}"
        assert asyncio.iscoroutinefunction(async_fn), f"{actor.method_name} must be async"
        if actor.slug in HARD_PROTOCOL_PRICES:
            assert sync_fn.__doc__ and actor.slug in sync_fn.__doc__
            assert async_fn.__doc__ and actor.slug in async_fn.__doc__
            sync_params = [
                p for p in inspect.signature(sync_fn).parameters if p not in ("self", "extra_input")
            ]
            async_params = [
                p for p in inspect.signature(async_fn).parameters if p not in ("self", "extra_input")
            ]
            assert sync_params == async_params
            schema_props = set(actor.input_schema.get("properties", {}).keys())
            camel_params = {
                p.split("_")[0] + "".join(part.capitalize() for part in p.split("_")[1:])
                for p in sync_params
            }
            assert camel_params == schema_props


def test_catalog_lookup_and_cost_estimation() -> None:
    spec = get_actor("sec-form-d-startup-leads")
    assert get_actor("murmuring_booth~sec-form-d-startup-leads") == spec
    assert get_actor("find_sec_form_d_startups") == spec

    est = estimate_actor_cost("sec-form-d-startup-leads", 1000)
    assert est.estimated_cost_usd == pytest.approx(2.5)
    assert est.store_url == "https://apify.com/murmuring_booth/sec-form-d-startup-leads"

    assert len(list_actors(search="dmarc")) >= 1
    assert len(list_actors(category="Startups")) == 6
    assert len(list_actors(category="Financial")) == 172
    assert len(list_actors(category="Healthcare")) == 24
    assert len(list_actors(category="Government")) == 46
    assert len(list_actors(category="B2B Enrichment")) == 13
    assert len(list_actors(category="Web & Crypto")) == 30
    assert len(list_actors(category="Creator")) == 8
    assert len(list_actors(category="Jobs & Recruiting")) == 3

    for slug, expected_price in HARD_PROTOCOL_PRICES.items():
        hard_spec = get_actor(slug)
        assert get_actor(f"{APIFY_USERNAME}~{slug}") == hard_spec
        assert get_actor(hard_spec.method_name) == hard_spec
        assert hard_spec.price_per_item_usd == pytest.approx(expected_price)
        hard_est = estimate_actor_cost(slug, 1000)
        assert hard_est.estimated_cost_usd == pytest.approx(expected_price * 1000)
        assert hard_est.store_url == f"https://apify.com/{APIFY_USERNAME}/{slug}"


# ---------------------------------------------------------------------------
# 2. Sync Client Tests with httpx.MockTransport
# ---------------------------------------------------------------------------


def test_sync_client_request_url_bearer_auth_and_payload() -> None:
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(
            200,
            json=[
                {"companyName": "Acme AI", "amountRaised": 4500000, "state": "CA"},
                {"companyName": "Beta Bio", "amountRaised": 12000000, "state": "NY"},
            ],
        )

    transport = httpx.MockTransport(handler)
    with B2BLeadsClient(token="apify_test_token_123", transport=transport) as client:
        results = client.find_sec_form_d_startups(days_back=14, min_amount_raised=1_000_000, states=["CA"])

    assert len(results) == 2
    assert results[0]["companyName"] == "Acme AI"
    assert len(captured) == 1

    req = captured[0]
    assert req.method == "POST"
    assert str(req.url) == (
        "https://api.apify.com/v2/acts/murmuring_booth~sec-form-d-startup-leads/run-sync-get-dataset-items"
    )
    assert req.headers["Authorization"] == "Bearer apify_test_token_123"
    body = json.loads(req.content.decode("utf-8"))
    assert body["daysBack"] == 14
    assert body["minAmountRaised"] == 1_000_000
    assert body["states"] == ["CA"]
    assert body["maxItems"] == 100  # merged from default_input


def test_sync_client_typed_methods_hit_exact_actor_endpoints() -> None:
    seen_urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_urls.append(str(request.url))
        return httpx.Response(200, json=[{"ok": True}])

    transport = httpx.MockTransport(handler)
    with B2BLeadsClient(token="tok_sync", transport=transport) as client:
        client.scrape_unified_ats_jobs(["stripe"], remote_only=True)
        client.enrich_domain_contacts(["stripe.com"])
        client.find_podcast_host_emails(["b2b saas"], require_email=True)
        client.audit_domain_dmarc_security(["example.com"])

    assert seen_urls == [
        "https://api.apify.com/v2/acts/murmuring_booth~unified-ats-jobs-scraper/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~domain-contact-tech-leads/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~podcast-host-email-leads/run-sync-get-dataset-items",
        "https://api.apify.com/v2/acts/murmuring_booth~domain-whois-dns-security/run-sync-get-dataset-items",
    ]


def test_sync_client_all_283_hard_protocol_methods_mock_transport() -> None:
    requests_log: list[tuple[str, dict[str, Any], str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests_log.append(
            (
                str(request.url),
                json.loads(request.content.decode("utf-8")),
                request.headers.get("Authorization", ""),
            )
        )
        return httpx.Response(200, json=[{"verified": True}])

    transport = httpx.MockTransport(handler)
    with B2BLeadsClient(token="tok_hard_protocol", transport=transport) as client:
        client.fetch_sec_form4_insider_trades(tickers=["NVDA"], min_transaction_value_usd=100000)
        client.fetch_sec_13f_holdings(manager_ciks=["0001067983"], issuer_filter="APPLE", max_filings=1)
        client.fetch_sec_8k_material_events(tickers=[], search_query="cybersecurity", item_filter=["1.05"])
        client.find_worldbank_tenders(search_query="cybersecurity", country_filter="Rwanda", max_notices=10)
        client.find_eu_ted_tenders(country_code="DEU", cpv_codes=["48000000"], active_only=True)
        client.fetch_nvd_cisa_kev_vulns(keyword_search="cisco", min_cvss_score=9.0, cvss_v3_severity="CRITICAL")
        client.find_crossref_grant_labs(search_query="CRISPR", require_affiliation=True, max_works=15)
        client.resolve_wikidata_entities(tickers=["AAPL"], company_names=["Stripe"], require_lei_and_cik=True)
        client.extract_podcast_episode_sponsors(search_terms=["My First Million"], only_sponsored_episodes=True)
        client.scrape_firefox_cross_market_addons(search_queries=["seo"], check_chrome_store=True, stale_only=True)
        client.find_nih_biotech_grants(search_query="CAR-T", fiscal_years=[2026], small_business_only=True)
        client.monitor_federal_register(search_query="semiconductor", significant_only=True, open_comments_only=True)
        client.fetch_epa_echo_compliance(states=["CA"], facility_name_filter="REFINERY", sort_by="totalPenalties")
        client.monitor_openfda_maude_events(search_query="insulin pump", event_type="Injury", product_code="QFG")
        client.scrape_clinicaltrials_biotech(
            search_term="tirzepatide",
            condition="Obesity",
            sponsor="Eli Lilly",
            phases=["PHASE3"],
            max_studies=10,
        )
        client.fetch_sec_xbrl_facts(
            tickers=["NVDA"],
            concepts=["Revenues", "NetIncomeLoss"],
            forms=["10-K"],
            min_fiscal_year=2025,
            max_facts=15,
        )
        client.search_usaspending_contracts(
            days_back=180,
            search_query="cybersecurity",
            min_award_amount_usd=500000,
            naics_codes=["541512"],
            max_awards=10,
        )
        client.scrape_cms_open_payments(
            program_year=2025,
            payer_name="PFIZER",
            recipient_state="NY",
            specialty="Cardiology",
            min_amount_usd=250.0,
            max_records=10,
        )
        client.fetch_fdic_bank_financials(
            dataset="failures",
            state_code="CA",
            cert_number="24735",
            active_only=False,
            min_asset_usd=0,
            max_records=10,
        )
        client.fetch_treasury_fiscal_data(
            dataset="auctions_query",
            start_date="2026-01-01",
            security_filter="Treasury Bills",
            max_records=15,
        )
        client.scrape_openfda_recalls_events(
            dataset="device_enforcement",
            classification="Class I",
            status="Ongoing",
            state_code="CA",
            max_records=10,
        )
        client.search_nih_biomed_grants(
            search_text="CRISPR",
            fiscal_year=2026,
            org_state="MA",
            min_award_amount=100000,
            active_only=True,
            max_records=10,
        )
        client.fetch_federal_register_rules(
            document_type="PRORULE",
            search_term="artificial intelligence",
            agency_slug="securities-and-exchange-commission",
            published_since="2026-01-01",
            significant_only=True,
            sort_order="newest",
            max_records=10,
        )
        client.fetch_gleif_lei_records(
            entity_name="Stripe",
            country="US",
            registration_status="ISSUED",
            entity_status="ACTIVE",
            resolve_parents=True,
            max_records=10,
        )
        client.search_propublica_990_orgs(
            query="research foundation",
            state_code="NY",
            ntee_group=4,
            subsection_code=3,
            fetch_latest_filing=True,
            max_records=10,
        )
        client.search_europepmc_publications(
            search_query="mRNA vaccine",
            pub_year=2025,
            open_access_only=True,
            has_grant_only=True,
            max_records=10,
        )
        client.fetch_sec_form_d_offerings(
            date_range="7d",
            search_query="biotech",
            state_filter="CA",
            include_amendments=False,
            min_offering_usd=1_000_000,
            max_records=10,
        )
        client.fetch_defillama_tvl_yields(
            dataset="yield_pools",
            chain_filter="Ethereum",
            category_or_project="aave-v3",
            stablecoin_only=True,
            min_tvl_usd=5_000_000,
            min_apy_pct=4.5,
            sort_by="apy",
            max_records=15,
        )
        client.search_cpsc_recalls(
            recall_date_start="2025-01-01",
            search_query="lithium-ion",
            product_name="battery",
            max_records=10,
        )
        client.search_arxiv_preprints(
            category="cs.LG",
            search_query="transformer",
            sort_by="relevance",
            sort_order="descending",
            max_records=10,
        )
        client.search_openfda_drug_approvals(
            application_type="NDA",
            sponsor_name="ABBVIE",
            brand_name="VENCLEXTA",
            max_records=10,
        )
        client.fetch_sec_s1_ipo_filings(
            form_filter="S-1",
            date_range="30d",
            search_query="biotech",
            state_filter="CA",
            max_records=10,
        )
        client.fetch_usgs_seismic_events(
            lookback_days=60,
            min_magnitude=5.0,
            max_magnitude=8.5,
            alert_level="yellow",
            tsunami_only=True,
            order_by="magnitude",
            max_records=15,
        )
        client.search_huggingface_hub(
            resource_type="models",
            search_query="deepseek",
            author_filter="deepseek-ai",
            pipeline_tag="text-generation",
            sort_by="downloads",
            min_likes=100,
            max_records=10,
        )
        client.audit_osv_package_vulns(
            packages=["urllib3", "npm:lodash"],
            ecosystem="PyPI",
            severity_filter="HIGH",
            max_records=10,
        )
        client.scrape_openfda_faers_events(
            drug_name="OZEMPIC",
            reaction_term="Nausea",
            country_code="US",
            serious_only=True,
            max_records=10,
        )
        client.scrape_npm_maintainer_leads(
            search_query="mcp",
            keyword_filter="typescript",
            author_filter="pavelfeldman",
            maintainer_filter="pavelfeldman",
            min_monthly_downloads=5000,
            require_email=True,
            require_repository=True,
            max_records=10,
        )
        client.search_sec_10k_10q_filings(
            form_filter="10-K",
            date_range="30d",
            search_query="artificial intelligence",
            state_filter="CA",
            max_records=10,
        )
        client.fetch_pubchem_compounds(
            compound_names=["semaglutide", "aspirin"],
            formula_query="",
            max_records=10,
        )
        client.scrape_sec_13d_activist_holdings(
            form_filter="SCHEDULE_13D",
            search_query="Icahn",
            date_range="90d",
            state_filter="NY",
            min_percent_ownership=5.0,
            parse_xml_details=True,
            max_records=10,
        )
        client.scrape_crates_io_rust(
            search_query="tokio",
            sort_by="downloads",
            min_downloads=10000,
            exclude_yanked=True,
            include_owners=True,
            max_records=10,
        )
        client.search_ror_organizations(
            org_type="company",
            country_code="US",
            search_query="biotech",
            status_filter="active",
            max_records=10,
        )
        client.search_sec_def14a_proxies(
            form_filter="DEF_14A",
            date_range="30d",
            search_query="say on pay",
            state_filter="CA",
            max_records=10,
        )
        client.search_dockerhub_containers(
            search_query="vllm",
            min_pull_count=1000,
            official_only=False,
            automated_only=False,
            enrich_details=True,
            max_records=10,
        )
        client.search_nuget_packages(
            search_query="mcp",
            package_type="McpServer",
            include_prerelease=True,
            min_downloads=500,
            verified_only=True,
            vulnerable_only=False,
            max_records=10,
        )
        client.fetch_nhtsa_vehicle_recalls(
            data_type="RECALLS",
            makes=["TESLA"],
            models=["MODEL 3"],
            model_years=[2024],
            max_records=10,
        )
        client.fetch_wikimedia_brand_attention(
            mode="WATCHLIST",
            articles=["Nvidia", "OpenAI"],
            project="en.wikipedia",
            lookback_days=14,
            max_records=10,
        )
        client.scrape_rubygems_maintainers(
            search_query="rails",
            min_downloads=10000,
            include_owners=True,
            require_source_repo=True,
            max_records=10,
        )
        client.scrape_pypi_package_stats(
            packages=["fastapi", "pydantic"],
            min_monthly_downloads=1000000,
            max_records=10,
        )
        client.fetch_defillama_protocols(
            sort_by="TVL_DESC",
            search_query="lido",
            category="Liquid Staking",
            chain="Ethereum",
            min_tvl_usd=10000000,
            max_records=10,
        )
        client.fetch_nasa_eonet_hazards(
            status="open",
            category="severeStorms",
            days=90,
            search_query="Cyclone",
            max_records=10,
        )
        client.search_dexscreener_pools(
            mode="SEARCH",
            search_query="SOL USDC",
            chain_filter="base",
            min_liquidity_usd=1000,
            min_volume_24h_usd=50000,
            max_records=10,
        )
        client.fetch_imf_weo_forecasts(
            indicator_code="NGDP_RPCH",
            country_codes=["USA", "VNM"],
            start_year=2024,
            end_year=2029,
            include_aggregates=False,
            max_records=10,
        )
        client.scrape_hackernews_hiring_launches(
            mode="WHO_IS_HIRING",
            search_query="Python",
            remote_only=True,
            min_points=0,
            max_records=10,
        )
        client.scrape_sec_form_c_crowdfunding(
            form_filter="FORM_C_INITIAL",
            date_range="30d",
            search_query="Wefunder",
            state_filter="CA",
            parse_xml_details=True,
            max_records=10,
        )
        client.search_openfda_device_510k(
            search_query="surgical",
            advisory_committee="CV",
            country_code="US",
            max_records=10,
        )
        client.fetch_geckoterminal_dex_pools(
            mode="TOP_POOLS",
            network="solana",
            min_liquidity_usd=50000,
            min_volume_24h_usd=10000,
            max_records=10,
        )
        client.fetch_kraken_spot_markets(
            quote_currency="USD",
            search_query="XBT",
            online_only=True,
            sort_by="TRADES_24H_DESC",
            max_records=10,
        )
        client.search_orcid_scholars(
            search_query="crispr",
            affiliation_filter="Stanford",
            require_affiliation=True,
            max_records=10,
        )
        client.search_zenodo_research(
            search_query="llm benchmark",
            resource_type="dataset",
            access_right="open",
            sort_by="bestmatch",
            min_downloads=50,
            max_records=10,
        )
        client.inspect_deps_dev_openssf(
            ecosystem="PYPI",
            packages=["fastapi", "pydantic"],
            include_dependencies=True,
            max_records=10,
        )
        client.search_openfda_food_recalls(
            classification="Class I",
            status="Ongoing",
            search_query="listeria",
            state_filter="AZ",
            max_records=10,
        )
        client.fetch_nws_weather_alerts(
            severity="Severe",
            certainty="Likely",
            state_code="WA",
            event_filter="Winter Storm Warning",
            max_records=10,
        )
        client.fetch_coinbase_spot_markets(
            quote_currency="USD",
            search_query="BTC",
            active_only=True,
            min_volume_30d_usd=1000000.0,
            max_records=10,
        )
        client.fetch_aviation_metar_weather(
            airport_codes=["KJFK", "KORD"],
            bbox="",
            flight_category_filter="ALL",
            hours_back=3,
            max_records=10,
        )
        client.scrape_sec_form_144_sales(
            form_filter="ALL_144",
            search_query="Morgan Stanley",
            date_range="30d",
            state_filter="CA",
            min_market_value_usd=100000.0,
            parse_xml_details=True,
            max_records=10,
        )
        client.fetch_frankfurter_ecb_fx(
            base_currency="USD",
            target_currencies=["EUR", "GBP", "JPY"],
            lookback_days=30,
            sort_by="VOLATILITY_DESC",
            max_records=10,
        )
        client.fetch_apple_podcasts_charts(
            country="us",
            genre_filter="Business",
            enrich_feeds=True,
            max_records=10,
        )
        client.scrape_sec_reg_a_offerings(
            date_range="90d",
            search_query="real estate",
            include_amendments=True,
            tier_filter="Tier2",
            min_aggregate_offering_usd=5000000.0,
            max_records=10,
        )
        client.fetch_nyfed_reference_rates(
            rate_type="SOFR",
            lookback_days=30,
            max_records=10,
        )
        client.fetch_kraken_futures_funding(
            contract_tag="PERPETUAL",
            quote_filter="USD",
            exclude_suspended=True,
            min_volume_quote_usd=1000000.0,
            sort_by="VOLUME_QUOTE_DESC",
            max_records=10,
        )
        client.scrape_sec_nport_holdings(
            date_range="30d",
            search_query="Vanguard",
            include_amendments=True,
            max_holdings_per_fund=25,
            min_holding_value_usd=1000000.0,
            asset_category_filter="EC",
            max_records=10,
        )
        client.fetch_deribit_options_iv(
            currency="BTC",
            option_type="CALL",
            min_open_interest=50.0,
            sort_by="OPEN_INTEREST_DESC",
            max_records=10,
        )
        client.search_packagist_packages(
            search_query="laravel",
            package_type="library",
            min_downloads=100000,
            include_details=True,
            exclude_abandoned=True,
            max_records=10,
        )
        client.search_openfda_ndc_directory(
            product_type="HUMAN PRESCRIPTION DRUG",
            search_query="Depakote",
            labeler_name="AbbVie Inc.",
            finished_only=True,
            sort_by="MARKETING_START_DESC",
            max_records=10,
        )
        client.search_openfda_animal_vet_events(
            species="Dog",
            search_query="Ivermectin",
            serious_only=True,
            date_range="1y",
            max_records=10,
        )
        client.fetch_homebrew_cli_analytics(
            package_kind="FORMULA_ON_REQUEST",
            window="30d",
            search_query="python",
            min_installs=5000,
            include_metadata=True,
            max_records=10,
        )
        client.scrape_sec_ncen_fund_census(
            date_range="90d",
            search_query="Vanguard",
            include_amendments=True,
            max_series_per_filing=10,
            min_total_series=5,
            max_records=10,
        )
        client.fetch_treasury_debt_auctions(
            security_type="Bill",
            cusip="912797WF0",
            lookback_days=365,
            min_bid_to_cover=2.0,
            max_records=10,
        )
        client.search_epa_tri_facilities(
            state_abbr="PR",
            search_query="BAXTER",
            exclude_closed=True,
            max_records=10,
        )
        client.search_fdic_bank_failures(
            min_fail_year=2020,
            state="CA",
            search_query="NANO",
            max_records=10,
        )
        client.scrape_sec_nt_late_filings(
            form_filter="NT_10Q",
            search_query="INNSUITES",
            date_range="30d",
            include_narrative=True,
            max_records=10,
        )
        client.search_hex_elixir_packages(
            sort_by="RECENT_DOWNLOADS",
            search_query="phoenix",
            min_total_downloads=100000,
            exclude_retired=True,
            max_records=10,
        )
        client.fetch_polymarket_prediction_markets(
            market_status="ACTIVE",
            sort_by="VOLUME_24H_DESC",
            search_query="Fed",
            min_volume_usd=100000.0,
            max_records=10,
        )
        client.fetch_kalshi_prediction_markets(
            status="open",
            search_query="gold",
            event_ticker="KXGOLDH-26DEC1714",
            exclude_parlays=True,
            min_volume_contracts=50.0,
            max_records=10,
        )
        client.scrape_sec_25_nse_delistings(
            form_filter="25_NSE_ONLY",
            exchange_filter="NASDAQ",
            search_query="Iridium",
            date_range="30d",
            max_records=10,
        )
        client.search_openfda_drug_enforcement(
            classification="Class II",
            status="Ongoing",
            search_query="pantoprazole",
            state="NY",
            sort_by="REPORT_DATE_DESC",
            max_records=10,
        )
        client.fetch_treasury_tga_liquidity(
            account_filter="TGA_CLOSING_ONLY",
            lookback_days=60,
            max_records=10,
        )
        client.scrape_sec_s3_shelf_registrations(
            form_filter="ALL_S3",
            search_query="Avere",
            sic_code="2834",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openfda_device_recalls(
            recall_status="Open",
            search_query="Heraeus",
            product_code="DQX",
            state="MN",
            sort_by="POSTED_DATE_DESC",
            max_records=10,
        )
        client.search_openfda_food_adverse_events(
            outcome_filter="Hospitalization",
            search_query="SALAD",
            industry_name="Prep Salad Prod",
            date_range="1y",
            sort_by="DATE_CREATED_DESC",
            max_records=10,
        )
        client.scrape_sec_form_15_deregistrations(
            form_filter="15_12G",
            search_query="Premier Air",
            date_range="90d",
            exclude_abs_trusts=True,
            include_html_summary=True,
            max_records=10,
        )
        client.search_nhtsa_safety_complaints(
            make="TESLA",
            model="MODEL 3",
            model_year=2023,
            component_filter="STEERING",
            crash_only=True,
            fire_only=False,
            min_injuries=0,
            max_records=10,
        )
        client.search_uniprot_biotech_proteins(
            organism_id=9606,
            search_query="TP53",
            reviewed_only=True,
            min_annotation_score=4.0,
            max_records=10,
        )
        client.scrape_sec_rw_withdrawn_offerings(
            form_filter="RW_ONLY",
            search_query="SVRN",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_tender_offers_mna(
            form_filter="THIRD_PARTY_TO_T",
            search_query="AYTU",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openfda_drug_labels(
            sort_by="EFFECTIVE_TIME_DESC",
            search_query="Vueway",
            boxed_warning_only=True,
            route="INTRAVENOUS",
            max_records=10,
        )
        client.fetch_treasury_rates_of_exchange(
            lookback_days=365,
            country="Australia",
            currency="Dollar",
            max_records=10,
        )
        client.fetch_noaa_coops_marine_tides(
            include_latest_water_level=True,
            state="HI",
            search_query="Honolulu",
            great_lakes_only=False,
            max_records=10,
        )
        client.scrape_sec_ncsr_fund_reports(
            form_filter="ANNUAL_NCSR",
            search_query="GreenFi",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openlibrary_books_catalog(
            search_query="artificial intelligence",
            sort_by="EDITIONS_DESC",
            language="eng",
            min_editions=5,
            max_records=10,
        )
        client.scrape_sec_f1_foreign_ipo(
            form_filter="F1_IPO_ONLY",
            search_query="Cayman Islands",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_424b5_equity_offerings(
            form_filter="424B5_ONLY",
            search_query="pre-funded warrants",
            sic_code="3674",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.search_datacite_research_dois(
            resource_type="dataset",
            search_query="climate change",
            sort_by="CREATED_DESC",
            has_funders_only=True,
            max_records=10,
        )
        client.fetch_mempool_bitcoin_network(
            dataset_mode="LIGHTNING_NODES",
            pool_window="1w",
            search_query="ACINQ",
            max_records=10,
        )
        client.scrape_sec_424b2_structured_notes(
            date_range="7d",
            search_query="Autocallable",
            issuer_filter="BARCLAYS",
            include_html_summary=True,
            max_records=10,
        )
        client.search_ietf_rfc_standards(
            max_records=10,
            search_query="QUIC",
            min_pages=10,
        )
        client.scrape_sec_s4_merger_registrations(
            form_filter="ALL_MA",
            search_query="merger",
            company_filter="SUNation",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_defillama_stablecoins_liquidity(
            peg_type="peggedUSD",
            peg_mechanism="fiat-backed",
            search_query="Tether",
            min_circulating_supply=1_000_000.0,
            max_records=10,
        )
        client.fetch_treasury_avg_interest_rates(
            security_type_filter="Marketable",
            security_desc_filter="Treasury Bills",
            start_date="2024-01-01",
            end_date="2026-11-30",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_10_12b_corporate_spinoffs(
            form_filter="SPINOFF_10_12B",
            search_query="spin-off",
            company_filter="Motion",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openfda_drug_shortages(
            status_filter="Current",
            update_type_filter="ALL",
            search_query="amphetamine",
            therapeutic_category="Psychiatry",
            max_records=10,
        )
        client.search_github_security_advisories(
            advisory_type="reviewed",
            severity="critical",
            ecosystem="pip",
            search_query="monailabel",
            min_epss_score=0.1,
            max_records=10,
        )
        client.scrape_sec_npx_proxy_votes(
            form_filter="INITIAL_N_PX",
            search_query="BlackRock",
            manager_filter="Aubrey",
            date_range="1y",
            include_document_summary=True,
            max_records=10,
        )
        client.search_openfda_cosmetic_events(
            outcome_filter="Hospitalization",
            search_query="Baby Powder",
            product_role_filter="Suspect",
            date_range="5y",
            max_records=10,
        )
        client.fetch_worldbank_macro_indicators(
            indicator_preset="GDP_USD",
            custom_indicator_code="",
            country_codes="USA;CHN;DEU",
            start_year=2020,
            end_year=2025,
            drop_null_values=True,
            max_records=10,
        )
        client.scrape_sec_nmfp_money_market(
            form_filter="N_MFP3",
            search_query="Treasury",
            series_filter="MFS",
            date_range="90d",
            parse_xml_summary=True,
            max_records=10,
        )
        client.fetch_defillama_protocol_incidents(
            sort_by="DATE_DESC",
            search_query="Initia",
            classification_filter="Access Control",
            chain_filter="Ethereum",
            bridge_only=False,
            min_loss_usd=100_000.0,
            max_records=10,
        )
        client.search_openfda_tobacco_problems(
            nonuser_affected_filter="No",
            search_query="vaping",
            product_keyword="Electronic cigarette",
            min_health_problems=1,
            max_records=10,
        )
        client.fetch_treasury_daily_yield_curve(
            year=2026,
            start_date="2026-12-01",
            end_date="2026-12-16",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.fetch_defillama_dex_volumes(
            sort_by="VOLUME_24H_DESC",
            search_query="Uniswap",
            chain_filter="Ethereum",
            category_filter="Dexs",
            min_volume_24h=1_000_000.0,
            max_records=10,
        )
        client.scrape_sec_absee_securitizations(
            form_filter="INITIAL_ABS_EE",
            search_query="Auto",
            trust_filter="Ally",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_n2_closed_end_funds(
            form_filter="ALL_N2",
            search_query="interval",
            fund_filter="Madara",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_noaa_space_weather_alerts(
            alert_kind_filter="WATCH",
            scale_category="GEOMAGNETIC_G",
            search_query="Geomagnetic",
            max_records=10,
        )
        client.search_cran_r_packages_analytics(
            period="last-week",
            search_query="ggplot2",
            min_downloads=10_000,
            max_records=10,
        )
        client.fetch_fed_h15_interest_rates(
            sort_by="DATE_DESC",
            skip_holiday_rows=True,
            start_date="2026-12-01",
            end_date="2026-12-15",
            max_records=10,
        )
        client.scrape_sec_f6_adr_depositary_receipts(
            form_filter="ALL_F6",
            search_query="Japan",
            bank_or_issuer_filter="BANK OF NEW YORK",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.search_reactome_biotech_diseases(
            dataset_mode="DISEASES",
            search_query="deficiency",
            require_definition=True,
            species_id="9606",
            max_records=10,
        )
        client.fetch_defillama_fees_revenue(
            sort_by="FEES_24H_DESC",
            search_query="Tether",
            chain_filter="Ethereum",
            category_filter="Stablecoin Issuer",
            min_fees_24h=1_000_000.0,
            max_records=10,
        )
        client.scrape_sec_497k_fund_prospectuses(
            date_range="7d",
            search_query="ETF",
            trust_filter="WisdomTree",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_noaa_ndbc_marine_buoys(
            sort_by="WAVE_HEIGHT_DESC",
            station_filter="441",
            min_wave_height_meters=5.0,
            min_wind_speed_mps=10.0,
            max_records=10,
        )
        client.fetch_usgs_water_streamflow(
            state_code="CA",
            parameter_type="DISCHARGE_CFS",
            search_query="SACRAMENTO",
            min_value=100.0,
            sort_by="VALUE_DESC",
            max_records=10,
        )
        client.fetch_treasury_mts_outlays(
            data_type_filter="DETAIL_D",
            classification_filter="Senate",
            start_date="2026-01-01",
            end_date="2026-11-30",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.fetch_defillama_options_volumes(
            sort_by="VOLUME_30D_DESC",
            search_query="Derive",
            chain_filter="Ethereum",
            min_volume_30d=100_000.0,
            max_records=10,
        )
        client.fetch_treasury_buybacks_operations(
            operation_type_filter="Cash Management",
            security_type_filter="Nominal Coupons",
            maturity_filter="1Mo to 2Y",
            start_date="2026-01-01",
            end_date="2026-12-31",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_n8f_fund_liquidations(
            form_filter="ALL_N8F",
            search_query="liquidation",
            fund_filter="Lord Abbett",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_40f_canadian_filings(
            form_filter="ALL_40F",
            search_query="Royal Bank",
            company_filter="ORGANIGRAM",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_8a12b_exchange_listings(
            form_filter="ALL_8A12B",
            search_query="Nasdaq",
            company_filter="Victory Capital",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_n14_fund_mergers(
            form_filter="ALL_N14",
            search_query="reorganization",
            trust_filter="NORTHERN FUNDS",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_treasury_historical_debt(
            start_year=2000,
            end_year=2026,
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_s8_employee_equity_plans(
            form_filter="ALL_S8",
            search_query="Equity Incentive",
            company_filter="GOWell",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_aviationweather_sigmet_hazards(
            feed_mode="ALL_HAZARDS",
            hazard_filter="VA",
            icao_filter="MHTG",
            max_records=10,
        )
        client.scrape_sec_11k_benefit_plan_reports(
            form_filter="ALL_11K",
            search_query="401(k)",
            company_filter="PROCTER",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openfda_device_classification(
            device_class_filter="2",
            search_query="Cardiopulmonary",
            implant_only=False,
            medical_specialty="CV",
            max_records=10,
        )
        client.scrape_sec_pre14a_proxy_contests(
            form_filter="ALL_PRE14A",
            search_query="merger",
            company_filter="Nine Energy",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_form3_initial_insiders(
            form_filter="ALL_FORM3",
            search_query="Director",
            company_filter="CHEGG",
            role_filter="DIRECTOR",
            date_range="7d",
            max_records=10,
        )
        client.fetch_treasury_mspd_debt_summary(
            security_type_filter="MARKETABLE",
            search_query="Bills",
            start_date="2026-01-01",
            end_date="2026-11-30",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_sc14d9_takeover_defense(
            form_filter="ALL_14D9",
            search_query="tender offer",
            company_filter="AYTU",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_treasury_debt_to_penny(
            sort_by="DATE_DESC",
            start_date="2026-12-01",
            end_date="2026-12-15",
            min_total_trillions=40.0,
            max_records=10,
        )
        client.fetch_defillama_chains_tvl(
            sort_by="TVL_DESC",
            search_query="Ethereum",
            min_tvl_usd=1_000_000.0,
            evm_only=True,
            max_records=10,
        )
        client.search_openfda_device_pma(
            decision_code_filter="APPR",
            search_query="paclitaxel",
            expedited_only=False,
            date_range="3y",
            max_records=10,
        )
        client.scrape_sec_sd_conflict_minerals(
            form_filter="ALL_SD",
            search_query="conflict minerals",
            company_filter="HARMONY",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_10ka_restatements(
            date_range="90d",
            search_query="restatement",
            company_filter="BioRestorative",
            include_html_summary=True,
            max_records=10,
        )
        client.search_openfda_device_udi(
            mri_safety_filter="MR_CONDITIONAL",
            search_query="VBR-11",
            commercial_status_filter="IN_COMMERCIAL_DISTRIBUTION",
            rx_only=True,
            max_records=10,
        )
        client.fetch_treasury_interest_expense(
            expense_group_filter="MARKETABLE",
            search_query="Treasury Notes",
            start_date="2026-01-01",
            end_date="2026-11-30",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_424b3_merger_prospectuses(
            date_range="30d",
            search_query="selling stockholders",
            company_filter="GLOH",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_6k_foreign_current_reports(
            form_filter="ALL_6K",
            search_query="earnings",
            company_filter="HSBC",
            date_range="7d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_20f_foreign_annual_reports(
            form_filter="ALL_20F",
            search_query="IFRS",
            company_filter="ARQQ",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_posam_effective_amendments(
            date_range="90d",
            search_query="Form S-3",
            company_filter="AYTU",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_424b4_final_prospectuses(
            date_range="30d",
            search_query="initial public offering",
            company_filter="LIS",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_fwp_deal_prospectuses(
            date_range="7d",
            search_query="Citigroup",
            company_filter="CITIGROUP",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_defillama_stablecoin_chains(
            sort_by="SUPPLY_DESC",
            search_query="Ethereum",
            min_circulating_usd=1_000_000_000,
            max_records=10,
        )
        client.scrape_sec_defm14a_merger_proxies(
            date_range="1y",
            search_query="merger",
            company_filter="BRN",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_485bpos_etf_prospectuses(
            date_range="7d",
            search_query="Active ETF",
            company_filter="Tidal",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_treasury_mts_receipts(
            detail_only=True,
            search_query="Income Taxes",
            start_date="2025-01-01",
            end_date="2026-11-30",
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_s11_reit_registrations(
            form_filter="ALL_S11",
            search_query="REIT",
            company_filter="WHLR",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_def14c_info_statements(
            date_range="90d",
            search_query="written consent",
            company_filter="SRTM",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_f10_canadian_registrations(
            form_filter="ALL_F10",
            search_query="base shelf prospectus",
            company_filter="TCPA",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_24f2nt_fund_sales(
            form_filter="ALL_24F2NT",
            search_query="ETF",
            issuer_filter="Allspring",
            date_range="90d",
            min_net_sales_usd=1_000_000,
            max_records=10,
        )
        client.scrape_sec_x17a5_broker_dealers(
            form_filter="ALL_X17A5",
            search_query="Securities",
            broker_filter="CIBC",
            date_range="1y",
            only_material_weakness=False,
            max_records=10,
        )
        client.scrape_sec_1k_rega_annuals(
            form_filter="ALL_1K",
            search_query="Series",
            issuer_filter="Masterworks",
            date_range="1y",
            max_records=10,
        )
        client.scrape_sec_10d_abs_distributions(
            form_filter="ALL_10D",
            search_query="Auto",
            trust_filter="Ford Credit",
            date_range="30d",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_treasury_tips_cpi(
            security_term="10-Year",
            cusip_filter="91282CRE3",
            min_interest_rate_pct=1.25,
            include_matured=False,
            sort_by="AUCTION_DESC",
            max_records=10,
        )
        client.search_openfda_substance_unii(
            substance_class="chemical",
            search_query="caffeine",
            require_formula=True,
            max_records=10,
        )
        client.scrape_sec_1u_rega_events(
            form_filter="ALL_1U",
            search_query="distribution",
            issuer_filter="RSE",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_treasury_schedules_fed_debt(
            debt_holder_type="Debt Held by the Public",
            search_query="Borrowings",
            lookback_months=24,
            min_principal_mil=1000,
            max_records=10,
        )
        client.fetch_defillama_stablecoin_prices(
            sort_by="DEVIATION_DESC",
            search_query="usd",
            usd_peg_range_only=True,
            min_deviation_bps=50,
            max_records=10,
        )
        client.scrape_sec_ma_municipal_advisors(
            form_filter="ALL_MA",
            search_query="Securities",
            state_filter="NY",
            date_range="1y",
            max_records=10,
        )
        client.scrape_sec_1z_rega_exits(
            form_filter="ALL_1Z",
            search_query="Real Estate",
            date_range="3y",
            min_net_proceeds_usd=100000,
            max_records=10,
        )
        client.scrape_sec_ta2_transfer_agents(
            form_filter="ALL_TA2",
            search_query="Transfer",
            date_range="1y",
            min_accounts=100,
            max_records=10,
        )
        client.fetch_treasury_net_cost(
            sort_by="NET_COST_DESC",
            fiscal_year="2025",
            agency_filter="Health",
            min_net_cost_bil_usd=100,
            exclude_restated=True,
            max_records=10,
        )
        client.scrape_sec_497_fund_prospectuses(
            form_filter="ALL_497",
            search_query="ETF",
            trust_filter="Tidal",
            date_range="7d",
            include_html_summary=True,
            max_records=10,
        )
        client.scrape_sec_cb_crossborder_deals(
            form_filter="ALL_CB",
            search_query="exchange offer",
            company_filter="Banco",
            date_range="3y",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_nyfed_soma_holdings(
            security_type="NotesBonds",
            cusip_filter="912828",
            min_par_value_bil=10,
            sort_by="PAR_DESC",
            max_records=10,
        )
        client.fetch_nyfed_repo_operations(
            operation_type="Reverse Repo",
            min_accepted_bil_usd=1.0,
            only_positive_volume=True,
            max_records=10,
        )
        client.scrape_sec_485apos_etf_launches(
            date_range="90d",
            search_query="ETF",
            trust_filter="WisdomTree",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_nyfed_primary_dealers(
            category="ALL",
            search_query="MBS",
            min_abs_value_mil=1000,
            sort_by="ABS_VALUE_DESC",
            max_records=10,
        )
        client.fetch_defillama_stablecoin_flows(
            chain="ALL",
            lookback_days=30,
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_f3_foreign_shelves(
            form_filter="ALL_F3",
            search_query="ordinary shares",
            company_filter="Coincheck",
            date_range="1y",
            include_html_summary=True,
            max_records=10,
        )
        client.fetch_defillama_tvl_history(
            chain="ALL",
            lookback_days=30,
            sort_by="DATE_DESC",
            max_records=10,
        )
        client.scrape_sec_s6_uit_trusts(
            form_filter="ALL_S6",
            search_query="First Trust",
            trust_filter="FT",
            date_range="90d",
            include_html_summary=True,
            max_records=10,
        )

        client.scrape_sec_n54a_bdc_elections(form_filter='ALL_BDC', search_query='', fund_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_hyperliquid_perps_funding(sort_by='OPEN_INTEREST_USD_DESC', search_query='', min_open_interest_usd=0, min_leverage=1, exclude_delisted=True, max_records=5)
        client.fetch_defillama_dex_aggregators(sort_by='VOLUME_24H_DESC', search_query='', chain_filter='', min_volume24h_usd=0, max_records=5)
        client.fetch_treasury_gold_reserves(facility_filter='ALL', location_filter='', min_troy_ounces=0, sort_by='DATE_DESC', max_records=5)
        client.fetch_treasury_balance_sheets(account_type='ALL', fiscal_year='', search_query='', exclude_restated=False, sort_by='DATE_DESC', max_records=5)
        client.fetch_defillama_bridge_aggregators(sort_by='VOLUME_24H_DESC', search_query='', chain_filter='', min_volume24h_usd=0, max_records=5)
        client.scrape_sec_n1a_fund_registrations(form_filter='ALL_N1A', search_query='', trust_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.scrape_sec_atsn_dark_pools(form_filter='ALL_ATSN', search_query='', venue_filter='', date_range='3y', max_records=5)
        client.fetch_okx_perps_open_interest(quote_filter='ALL', search_query='', min_open_interest_usd=0, sort_by='OI_USD_DESC', max_records=5)
        client.scrape_sec_n8a_investment_companies(form_filter='ALL_N8A', search_query='', fund_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_dydx_perps_markets(status_filter='ACTIVE', search_query='', min_volume24h_usd=0, sort_by='VOLUME_24H_DESC', max_records=5)
        client.fetch_hyperliquid_spot_markets(sort_by='VOLUME_24H_DESC', search_query='', min_volume24h_usd=0, canonical_only=False, max_records=5)
        client.fetch_openfda_historical_notices(max_records=5, search_query='', year='', doc_type='')
        client.scrape_gitlab_oss_projects(order_by='star_count', search_query='', topic_filter='', min_stars=10, exclude_archived=True, max_records=5)
        client.fetch_okx_spot_markets(quote_filter='ALL', search_query='', min_vol_quote24h=0, sort_by='VOL_CCY_24H_DESC', max_records=5)
        client.fetch_treasury_sb_value(series_filter='ALL', issue_year='', redemption_period='', max_records=5)
        client.scrape_sec_n4_variable_annuities(form_filter='ALL_N4', search_query='', insurer_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_fdic_branch_deposits(year='2026', state_filter='', bank_filter='', min_branch_deposits_mil_usd=0, sort_by='DEPOSITS_DESC', max_records=5)
        client.fetch_fdic_bank_branches(max_records=5, state_filter='', bank_filter='', city_filter='', main_office_only=False)
        client.fetch_fdic_bank_mergers(min_year=2020, state_filter='', institution_filter='', change_keyword='', max_records=5)
        client.fetch_worldbank_development_projects(status_filter='ALL', search_query='', country_code='', min_commitment_usd=0, max_records=5)
        client.scrape_sec_10qa_restatements(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_n6_variable_life(form_filter='ALL_N6', search_query='', insurer_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_nyfed_securities_lending(num_operations=5, cusip_filter='', accepted_only=False, sort_by='OP_DATE_DESC', max_records=5)
        client.scrape_sec_15f12b_foreign_exits(form_filter='ALL_15F', search_query='', company_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_treasury_mspd_cusips(security_class='ALL', cusip_filter='', min_outstanding_mil=0, sort_by='DATE_DESC', max_records=5)
        client.fetch_fdic_bank_demographics(report_date='20250630', territory_filter='', cbsa_search='', min_offices=0, sort_by='OFFICES_DESC', max_records=5)
        client.scrape_sec_posasr_shelf_amendments(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_defillama_lsd_staking(mechanism_type='ALL', search_query='', max_abs_peg_pct=100, sort_by='PEG_CLOSEST', max_records=5)
        client.scrape_sec_abs15g_securitizations(date_range='90d', search_query='', issuer_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_mspd_debt_limit(sort_by='DATE_DESC', category_filter='', start_date='', max_records=5)
        client.scrape_sec_424b1_prospectuses(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_f8_f80_canadian_ma(form_filter='ALL_CANADIAN_MJDS', search_query='', company_filter='', date_range='5y', include_html_summary=True, max_records=5)
        client.scrape_sec_13fnt_institutional_notices(date_range='90d', search_query='', manager_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_sf1_sf3_securitizations(form_filter='ALL_SF', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.scrape_sec_424b8_abs_prospectuses(form_filter='ALL_424B8_424H', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.scrape_sec_485bxt_etf_delays(date_range='90d', search_query='', fund_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_mts_summary(exclude_header_rows=True, category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
        client.fetch_epa_ghg_emissions_facilities(year=2023, state='', search_query='', naics_prefix='', max_records=5)
        client.fetch_usgs_monitoring_locations(site_type_code='ALL', state_name='', search_query='', max_records=5)
        client.scrape_sec_497vpi_annuity_prospectuses(form_filter='ALL_VPI_VPU', search_query='', insurer_filter='', date_range='90d', include_html_summary=True, max_records=5)
        client.fetch_treasury_dts_cash_flows(transaction_type='ALL', category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
        client.fetch_treasury_mspd_strips(sort_by='DATE_DESC', security_class_filter='', cusip_filter='', min_stripped_amt=0, max_records=5)
        client.fetch_fdic_bank_industry_summary(year_filter=2025, charter_type='ALL', state_code='', state_name_query='', sort_by='YEAR_DESC', max_records=5)
        client.scrape_sec_n23c_interval_funds(form_filter='ALL_N23C', search_query='', fund_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.scrape_sec_40app_exemptive_relief(form_filter='ALL_40APP', search_query='', applicant_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.fetch_treasury_dts_public_debt_ops(transaction_type='ALL', security_market='ALL', security_type_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
        client.fetch_bis_central_bank_fx(frequency='D', currency_filter='', country_code='', last_n_observations=2, sort_by='DATE_DESC', max_records=5)
        client.scrape_sec_pos462b_upsize_offerings(form_filter='ALL_462B', search_query='', company_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.scrape_sec_40_17f2_custody_audits(form_filter='ALL_CUSTODY_BOND', search_query='', fund_filter='', date_range='90d', include_html_summary=True, max_records=5)
        client.fetch_nyfed_treasury_operations(num_auctions=5, cusip_filter='', accepted_only=False, sort_by='OP_DATE_DESC', max_records=5)
        client.fetch_ecb_euro_yield_curve(maturity='ALL', last_n_observations=5, sort_by='DATE_DESC', max_records=5)
        client.fetch_ecb_estr_benchmark(last_n_observations=30, min_rate_pct=-10, sort_by='DATE_DESC', max_records=5)

        client.fetch_treasury_dts_tax_refunds(sort_by='DATE_DESC', refund_type_filter='', start_date='', max_records=5)
        client.scrape_sec_mai_muni_reps(form_filter='ALL_MAI', search_query='', firm_filter='', date_range='90d', include_html_summary=True, max_records=5)
        client.scrape_sec_n8b2_uit_registrations(date_range='5y', search_query='', sponsor_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_t3_trust_indentures(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_253g_rega_supplements(form_filter='ALL_253G', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
        client.fetch_treasury_mts_financing(exclude_header_rows=True, category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
        client.scrape_sec_s3d_drip_plans(form_filter='ALL_S3D', search_query='', company_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.fetch_treasury_dts_tax_deposits(sort_by='DATE_DESC', deposit_type_filter='', start_date='', max_records=5)
        client.fetch_treasury_mspd_debt_held_public(sort_by='DATE_DESC', security_class_filter='', start_date='', max_records=5)

        client.scrape_sec_form5_annual_insiders(form_filter='ALL_FORM5', search_query='', ticker_or_company='', date_range='90d', max_records=5)
        client.scrape_sec_424b7_resale_prospectuses(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_dts_debt_limit(sort_by='DATE_DESC', category_filter='', start_date='', max_records=5)
        client.fetch_treasury_dts_cash_investments(sort_by='DATE_DESC', transaction_filter='', start_date='', max_records=5)
        client.fetch_treasury_mts_budget_results(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.scrape_sec_delam_ipo_delays(date_range='3y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_18k_sovereign_debt(form_filter='ALL_18K', search_query='', sovereign_filter='', date_range='3y', include_html_summary=True, max_records=5)
        client.scrape_sec_497ad_fund_ads(date_range='1y', search_query='', fund_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_mts_receipts_outlays(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)

        client.scrape_sec_425_merger_communications(date_range='30d', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_mts_monthly_flow(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.fetch_treasury_savings_bonds_pcs(sort_by='DATE_DESC', series_filter='', type_filter='', start_date='', max_records=5)
        client.scrape_sec_posex_exhibit_amendments(date_range='90d', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_aw_amendment_withdrawals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_title_xii_advances(sort_by='DATE_DESC', state_filter='', start_date='', max_records=5)
        client.scrape_sec_497j_fund_certifications(date_range='30d', search_query='', trust_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_40_24b2_fund_literature(date_range='3y', search_query='', fund_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_slgs_muni_securities(sort_by='DATE_DESC', security_type_filter='', start_date='', max_records=5)
        client.scrape_sec_ncsrs_semiannual_reports(date_range='90d', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_1sa_rega_semiannuals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_securities_redemptions(sort_by='DATE_DESC', security_type_filter='', security_class_filter='', start_date='', max_records=5)
        client.scrape_sec_car_regcf_annuals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.scrape_sec_ta1_transfer_agents(date_range='3y', search_query='', company_filter='', include_html_summary=True, max_records=5)
        client.fetch_treasury_securities_sales_term(sort_by='DATE_DESC', security_class_filter='', term_filter='', start_date='', max_records=5)
        client.fetch_treasury_dts_tax_transfers(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.fetch_treasury_savings_bonds_mud(sort_by='DATE_DESC', series_filter='', start_date='', max_records=5)
        client.fetch_treasury_mts_agency_borrowing(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.fetch_treasury_mts_trust_investments(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.fetch_treasury_mts_loan_financing(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
        client.fetch_treasury_mts_trust_fund_impact(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)

    assert len(requests_log) == 283
    expected_calls = [
        ("sec-form4-insider-trading", {"tickers": ["NVDA"], "minTransactionValueUsd": 100000, "daysBack": 45}),
        ("sec-13f-hedge-fund-holdings", {"managerCiks": ["0001067983"], "issuerFilter": "APPLE", "maxFilings": 1}),
        ("sec-8k-material-events", {"tickers": [], "searchQuery": "cybersecurity", "itemFilter": ["1.05"]}),
        ("worldbank-procurement-tenders", {"searchQuery": "cybersecurity", "countryFilter": "Rwanda", "maxNotices": 10}),
        ("eu-ted-public-tenders", {"countryCode": "DEU", "cpvCodes": ["48000000"], "activeOnly": True}),
        ("nvd-cisa-kev-vuln-intel", {"keywordSearch": "cisco", "minCvssScore": 9.0, "cvssV3Severity": "CRITICAL"}),
        ("crossref-grant-funded-labs", {"searchQuery": "CRISPR", "requireAffiliation": True, "maxWorks": 15}),
        ("wikidata-company-entity-graph", {"tickers": ["AAPL"], "companyNames": ["Stripe"], "requireLeiAndCik": True}),
        ("apple-podcasts-episode-sponsors", {"searchTerms": ["My First Million"], "onlySponsoredEpisodes": True}),
        ("chrome-firefox-addon-cross-market", {"searchQueries": ["seo"], "checkChromeStore": True, "staleOnly": True}),
        ("nih-reporter-biotech-grants", {"searchQuery": "CAR-T", "fiscalYears": [2026], "smallBusinessOnly": True}),
        ("federal-register-reg-intel", {"searchQuery": "semiconductor", "significantOnly": True, "openCommentsOnly": True}),
        ("epa-echo-compliance-intel", {"states": ["CA"], "facilityNameFilter": "REFINERY", "sortBy": "totalPenalties"}),
        ("openfda-maude-device-events", {"searchQuery": "insulin pump", "eventType": "Injury", "productCode": "QFG"}),
        (
            "clinicaltrials-gov-biotech",
            {
                "searchTerm": "tirzepatide",
                "condition": "Obesity",
                "sponsor": "Eli Lilly",
                "phases": ["PHASE3"],
                "maxStudies": 10,
                "overallStatus": "RECRUITING",
            },
        ),
        (
            "sec-xbrl-financial-facts",
            {
                "tickers": ["NVDA"],
                "concepts": ["Revenues", "NetIncomeLoss"],
                "forms": ["10-K"],
                "minFiscalYear": 2025,
                "maxFacts": 15,
            },
        ),
        (
            "usaspending-gov-contracts",
            {
                "daysBack": 180,
                "searchQuery": "cybersecurity",
                "minAwardAmountUsd": 500000,
                "naicsCodes": ["541512"],
                "maxAwards": 10,
                "awardTypeCodes": ["A", "B", "C", "D"],
            },
        ),
        (
            "cms-open-payments-pharma",
            {
                "programYear": 2025,
                "payerName": "PFIZER",
                "recipientState": "NY",
                "specialty": "Cardiology",
                "minAmountUsd": 250.0,
                "maxRecords": 10,
            },
        ),
        (
            "fdic-bank-financials",
            {
                "dataset": "failures",
                "stateCode": "CA",
                "certNumber": "24735",
                "activeOnly": False,
                "minAssetUsd": 0,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-fiscal-debt",
            {
                "dataset": "auctions_query",
                "startDate": "2026-01-01",
                "securityFilter": "Treasury Bills",
                "maxRecords": 15,
            },
        ),
        (
            "openfda-fda-recalls-events",
            {
                "dataset": "device_enforcement",
                "classification": "Class I",
                "status": "Ongoing",
                "stateCode": "CA",
                "maxRecords": 10,
            },
        ),
        (
            "nih-reporter-biomed-grants",
            {
                "searchText": "CRISPR",
                "fiscalYear": 2026,
                "orgState": "MA",
                "minAwardAmount": 100000,
                "activeOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "federal-register-regulations",
            {
                "documentType": "PRORULE",
                "searchTerm": "artificial intelligence",
                "agencySlug": "securities-and-exchange-commission",
                "publishedSince": "2026-01-01",
                "significantOnly": True,
                "sortOrder": "newest",
                "maxRecords": 10,
            },
        ),
        (
            "gleif-corporate-lei-graph",
            {
                "entityName": "Stripe",
                "country": "US",
                "registrationStatus": "ISSUED",
                "entityStatus": "ACTIVE",
                "resolveParents": True,
                "maxRecords": 10,
            },
        ),
        (
            "propublica-nonprofit-990",
            {
                "query": "research foundation",
                "stateCode": "NY",
                "nteeGroup": 4,
                "subsectionCode": 3,
                "fetchLatestFiling": True,
                "maxRecords": 10,
            },
        ),
        (
            "europepmc-biomed-publications",
            {
                "searchQuery": "mRNA vaccine",
                "pubYear": 2025,
                "openAccessOnly": True,
                "hasGrantOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-form-d-reg-d-offerings",
            {
                "dateRange": "7d",
                "searchQuery": "biotech",
                "stateFilter": "CA",
                "includeAmendments": False,
                "minOfferingUsd": 1_000_000,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-yields-tvl-intel",
            {
                "dataset": "yield_pools",
                "chainFilter": "Ethereum",
                "categoryOrProject": "aave-v3",
                "stablecoinOnly": True,
                "minTvlUsd": 5_000_000,
                "minApyPct": 4.5,
                "sortBy": "apy",
                "maxRecords": 15,
            },
        ),
        (
            "cpsc-product-recalls",
            {
                "recallDateStart": "2025-01-01",
                "searchQuery": "lithium-ion",
                "productName": "battery",
                "maxRecords": 10,
            },
        ),
        (
            "arxiv-ai-research-preprints",
            {
                "category": "cs.LG",
                "searchQuery": "transformer",
                "sortBy": "relevance",
                "sortOrder": "descending",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-drugs-approvals-nda",
            {
                "applicationType": "NDA",
                "sponsorName": "ABBVIE",
                "brandName": "VENCLEXTA",
                "maxRecords": 10,
            },
        ),
        (
            "sec-s1-ipo-filings",
            {
                "formFilter": "S-1",
                "dateRange": "30d",
                "searchQuery": "biotech",
                "stateFilter": "CA",
                "maxRecords": 10,
            },
        ),
        (
            "usgs-earthquakes-catastrophe",
            {
                "lookbackDays": 60,
                "minMagnitude": 5.0,
                "maxMagnitude": 8.5,
                "alertLevel": "yellow",
                "tsunamiOnly": True,
                "orderBy": "magnitude",
                "maxRecords": 15,
            },
        ),
        (
            "huggingface-models-spaces-intel",
            {
                "resourceType": "models",
                "searchQuery": "deepseek",
                "authorFilter": "deepseek-ai",
                "pipelineTag": "text-generation",
                "sortBy": "downloads",
                "minLikes": 100,
                "maxRecords": 10,
            },
        ),
        (
            "osv-supply-chain-vuln-intel",
            {
                "packages": ["urllib3", "npm:lodash"],
                "ecosystem": "PyPI",
                "severityFilter": "HIGH",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-faers-drug-events",
            {
                "drugName": "OZEMPIC",
                "reactionTerm": "Nausea",
                "countryCode": "US",
                "seriousOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "npm-registry-maintainer-leads",
            {
                "searchQuery": "mcp",
                "keywordFilter": "typescript",
                "authorFilter": "pavelfeldman",
                "maintainerFilter": "pavelfeldman",
                "minMonthlyDownloads": 5000,
                "requireEmail": True,
                "requireRepository": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-10k-10q-filings",
            {
                "formFilter": "10-K",
                "dateRange": "30d",
                "searchQuery": "artificial intelligence",
                "stateFilter": "CA",
                "maxRecords": 10,
            },
        ),
        (
            "pubchem-pharma-compounds",
            {
                "compoundNames": ["semaglutide", "aspirin"],
                "formulaQuery": "",
                "maxRecords": 10,
            },
        ),
        (
            "sec-13d-activist-holdings",
            {
                "formFilter": "SCHEDULE_13D",
                "searchQuery": "Icahn",
                "dateRange": "90d",
                "stateFilter": "NY",
                "minPercentOwnership": 5.0,
                "parseXmlDetails": True,
                "maxRecords": 10,
            },
        ),
        (
            "crates-io-rust-ecosystem",
            {
                "searchQuery": "tokio",
                "sortBy": "downloads",
                "minDownloads": 10000,
                "excludeYanked": True,
                "includeOwners": True,
                "maxRecords": 10,
            },
        ),
        (
            "ror-research-org-graph",
            {
                "orgType": "company",
                "countryCode": "US",
                "searchQuery": "biotech",
                "statusFilter": "active",
                "maxRecords": 10,
            },
        ),
        (
            "sec-def14a-proxy-comp",
            {
                "formFilter": "DEF_14A",
                "dateRange": "30d",
                "searchQuery": "say on pay",
                "stateFilter": "CA",
                "maxRecords": 10,
            },
        ),
        (
            "dockerhub-container-intel",
            {
                "searchQuery": "vllm",
                "minPullCount": 1000,
                "officialOnly": False,
                "automatedOnly": False,
                "enrichDetails": True,
                "maxRecords": 10,
            },
        ),
        (
            "nuget-dotnet-packages",
            {
                "searchQuery": "mcp",
                "packageType": "McpServer",
                "includePrerelease": True,
                "minDownloads": 500,
                "verifiedOnly": True,
                "vulnerableOnly": False,
                "maxRecords": 10,
            },
        ),
        (
            "nhtsa-vehicle-recalls",
            {
                "dataType": "RECALLS",
                "makes": ["TESLA"],
                "models": ["MODEL 3"],
                "modelYears": [2024],
                "maxRecords": 10,
            },
        ),
        (
            "wikimedia-brand-attention",
            {
                "mode": "WATCHLIST",
                "articles": ["Nvidia", "OpenAI"],
                "project": "en.wikipedia",
                "lookbackDays": 14,
                "maxRecords": 10,
            },
        ),
        (
            "rubygems-maintainer-leads",
            {
                "searchQuery": "rails",
                "minDownloads": 10000,
                "includeOwners": True,
                "requireSourceRepo": True,
                "maxRecords": 10,
            },
        ),
        (
            "pypistats-python-downloads",
            {
                "packages": ["fastapi", "pydantic"],
                "minMonthlyDownloads": 1000000,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-protocols-tvl",
            {
                "sortBy": "TVL_DESC",
                "searchQuery": "lido",
                "category": "Liquid Staking",
                "chain": "Ethereum",
                "minTvlUsd": 10000000,
                "maxRecords": 10,
            },
        ),
        (
            "nasa-eonet-natural-hazards",
            {
                "status": "open",
                "category": "severeStorms",
                "days": 90,
                "searchQuery": "Cyclone",
                "maxRecords": 10,
            },
        ),
        (
            "dexscreener-token-pools",
            {
                "mode": "SEARCH",
                "searchQuery": "SOL USDC",
                "chainFilter": "base",
                "minLiquidityUsd": 1000,
                "minVolume24hUsd": 50000,
                "maxRecords": 10,
            },
        ),
        (
            "imf-weo-macro-forecasts",
            {
                "indicatorCode": "NGDP_RPCH",
                "countryCodes": ["USA", "VNM"],
                "startYear": 2024,
                "endYear": 2029,
                "includeAggregates": False,
                "maxRecords": 10,
            },
        ),
        (
            "hackernews-yc-hiring-launches",
            {
                "mode": "WHO_IS_HIRING",
                "searchQuery": "Python",
                "remoteOnly": True,
                "minPoints": 0,
                "maxRecords": 10,
            },
        ),
        (
            "sec-form-c-crowdfunding",
            {
                "formFilter": "FORM_C_INITIAL",
                "dateRange": "30d",
                "searchQuery": "Wefunder",
                "stateFilter": "CA",
                "parseXmlDetails": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-device-510k",
            {
                "searchQuery": "surgical",
                "advisoryCommittee": "CV",
                "countryCode": "US",
                "maxRecords": 10,
            },
        ),
        (
            "geckoterminal-dex-pools",
            {
                "mode": "TOP_POOLS",
                "network": "solana",
                "minLiquidityUsd": 50000,
                "minVolume24hUsd": 10000,
                "maxRecords": 10,
            },
        ),
        (
            "kraken-spot-markets",
            {
                "quoteCurrency": "USD",
                "searchQuery": "XBT",
                "onlineOnly": True,
                "sortBy": "TRADES_24H_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "orcid-research-scholars",
            {
                "searchQuery": "crispr",
                "affiliationFilter": "Stanford",
                "requireAffiliation": True,
                "maxRecords": 10,
            },
        ),
        (
            "zenodo-open-research",
            {
                "searchQuery": "llm benchmark",
                "resourceType": "dataset",
                "accessRight": "open",
                "sortBy": "bestmatch",
                "minDownloads": 50,
                "maxRecords": 10,
            },
        ),
        (
            "deps-dev-openssf-intel",
            {
                "ecosystem": "PYPI",
                "packages": ["fastapi", "pydantic"],
                "includeDependencies": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-food-enforcement",
            {
                "classification": "Class I",
                "status": "Ongoing",
                "searchQuery": "listeria",
                "stateFilter": "AZ",
                "maxRecords": 10,
            },
        ),
        (
            "nws-active-weather-alerts",
            {
                "severity": "Severe",
                "certainty": "Likely",
                "stateCode": "WA",
                "eventFilter": "Winter Storm Warning",
                "maxRecords": 10,
            },
        ),
        (
            "coinbase-spot-market",
            {
                "quoteCurrency": "USD",
                "searchQuery": "BTC",
                "activeOnly": True,
                "minVolume30dUsd": 1000000.0,
                "maxRecords": 10,
            },
        ),
        (
            "aviationweather-metar-ops",
            {
                "airportCodes": ["KJFK", "KORD"],
                "bbox": "",
                "flightCategoryFilter": "ALL",
                "hoursBack": 3,
                "maxRecords": 10,
            },
        ),
        (
            "sec-form-144-insider-sales",
            {
                "formFilter": "ALL_144",
                "searchQuery": "Morgan Stanley",
                "dateRange": "30d",
                "stateFilter": "CA",
                "minMarketValueUsd": 100000.0,
                "parseXmlDetails": True,
                "maxRecords": 10,
            },
        ),
        (
            "frankfurter-ecb-fx-rates",
            {
                "baseCurrency": "USD",
                "targetCurrencies": ["EUR", "GBP", "JPY"],
                "lookbackDays": 30,
                "sortBy": "VOLATILITY_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "apple-podcasts-top-charts",
            {
                "country": "us",
                "genreFilter": "Business",
                "enrichFeeds": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-reg-a-offerings",
            {
                "dateRange": "90d",
                "searchQuery": "real estate",
                "includeAmendments": True,
                "tierFilter": "Tier2",
                "minAggregateOfferingUsd": 5000000.0,
                "maxRecords": 10,
            },
        ),
        (
            "nyfed-reference-rates",
            {
                "rateType": "SOFR",
                "lookbackDays": 30,
                "maxRecords": 10,
            },
        ),
        (
            "kraken-futures-funding",
            {
                "contractTag": "PERPETUAL",
                "quoteFilter": "USD",
                "excludeSuspended": True,
                "minVolumeQuoteUsd": 1000000.0,
                "sortBy": "VOLUME_QUOTE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-nport-fund-holdings",
            {
                "dateRange": "30d",
                "searchQuery": "Vanguard",
                "includeAmendments": True,
                "maxHoldingsPerFund": 25,
                "minHoldingValueUsd": 1000000.0,
                "assetCategoryFilter": "EC",
                "maxRecords": 10,
            },
        ),
        (
            "deribit-crypto-options-iv",
            {
                "currency": "BTC",
                "optionType": "CALL",
                "minOpenInterest": 50.0,
                "sortBy": "OPEN_INTEREST_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "packagist-php-packages",
            {
                "searchQuery": "laravel",
                "packageType": "library",
                "minDownloads": 100000,
                "includeDetails": True,
                "excludeAbandoned": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-ndc-directory",
            {
                "productType": "HUMAN PRESCRIPTION DRUG",
                "searchQuery": "Depakote",
                "labelerName": "AbbVie Inc.",
                "finishedOnly": True,
                "sortBy": "MARKETING_START_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-animal-vet-events",
            {
                "species": "Dog",
                "searchQuery": "Ivermectin",
                "seriousOnly": True,
                "dateRange": "1y",
                "maxRecords": 10,
            },
        ),
        (
            "homebrew-cli-analytics",
            {
                "packageKind": "FORMULA_ON_REQUEST",
                "window": "30d",
                "searchQuery": "python",
                "minInstalls": 5000,
                "includeMetadata": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-n-cen-fund-census",
            {
                "dateRange": "90d",
                "searchQuery": "Vanguard",
                "includeAmendments": True,
                "maxSeriesPerFiling": 10,
                "minTotalSeries": 5,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-debt-auctions",
            {
                "securityType": "Bill",
                "cusip": "912797WF0",
                "lookbackDays": 365,
                "minBidToCover": 2.0,
                "maxRecords": 10,
            },
        ),
        (
            "epa-tri-facilities",
            {
                "stateAbbr": "PR",
                "searchQuery": "BAXTER",
                "excludeClosed": True,
                "maxRecords": 10,
            },
        ),
        (
            "fdic-bank-failures",
            {
                "minFailYear": 2020,
                "state": "CA",
                "searchQuery": "NANO",
                "maxRecords": 10,
            },
        ),
        (
            "sec-nt-late-filings",
            {
                "formFilter": "NT_10Q",
                "searchQuery": "INNSUITES",
                "dateRange": "30d",
                "includeNarrative": True,
                "maxRecords": 10,
            },
        ),
        (
            "hex-elixir-packages",
            {
                "sortBy": "RECENT_DOWNLOADS",
                "searchQuery": "phoenix",
                "minTotalDownloads": 100000,
                "excludeRetired": True,
                "maxRecords": 10,
            },
        ),
        (
            "polymarket-prediction-markets",
            {
                "marketStatus": "ACTIVE",
                "sortBy": "VOLUME_24H_DESC",
                "searchQuery": "Fed",
                "minVolumeUsd": 100000.0,
                "maxRecords": 10,
            },
        ),
        (
            "kalshi-prediction-markets",
            {
                "status": "open",
                "searchQuery": "gold",
                "eventTicker": "KXGOLDH-26DEC1714",
                "excludeParlays": True,
                "minVolumeContracts": 50.0,
                "maxRecords": 10,
            },
        ),
        (
            "sec-25-nse-delistings",
            {
                "formFilter": "25_NSE_ONLY",
                "exchangeFilter": "NASDAQ",
                "searchQuery": "Iridium",
                "dateRange": "30d",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-drug-enforcement",
            {
                "classification": "Class II",
                "status": "Ongoing",
                "searchQuery": "pantoprazole",
                "state": "NY",
                "sortBy": "REPORT_DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "treasury-tga-liquidity",
            {
                "accountFilter": "TGA_CLOSING_ONLY",
                "lookbackDays": 60,
                "maxRecords": 10,
            },
        ),
        (
            "sec-s3-shelf-registrations",
            {
                "formFilter": "ALL_S3",
                "searchQuery": "Avere",
                "sicCode": "2834",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-device-recalls",
            {
                "recallStatus": "Open",
                "searchQuery": "Heraeus",
                "productCode": "DQX",
                "state": "MN",
                "sortBy": "POSTED_DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-food-adverse-events",
            {
                "outcomeFilter": "Hospitalization",
                "searchQuery": "SALAD",
                "industryName": "Prep Salad Prod",
                "dateRange": "1y",
                "sortBy": "DATE_CREATED_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-form-15-deregistrations",
            {
                "formFilter": "15_12G",
                "searchQuery": "Premier Air",
                "dateRange": "90d",
                "excludeAbsTrusts": True,
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "nhtsa-safety-complaints",
            {
                "make": "TESLA",
                "model": "MODEL 3",
                "modelYear": 2023,
                "componentFilter": "STEERING",
                "crashOnly": True,
                "fireOnly": False,
                "minInjuries": 0,
                "maxRecords": 10,
            },
        ),
        (
            "uniprot-biotech-proteins",
            {
                "organismId": 9606,
                "searchQuery": "TP53",
                "reviewedOnly": True,
                "minAnnotationScore": 4.0,
                "maxRecords": 10,
            },
        ),
        (
            "sec-rw-withdrawn-offerings",
            {
                "formFilter": "RW_ONLY",
                "searchQuery": "SVRN",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-tender-offers-mna",
            {
                "formFilter": "THIRD_PARTY_TO_T",
                "searchQuery": "AYTU",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-drug-labels",
            {
                "sortBy": "EFFECTIVE_TIME_DESC",
                "searchQuery": "Vueway",
                "boxedWarningOnly": True,
                "route": "INTRAVENOUS",
                "maxRecords": 10,
            },
        ),
        (
            "treasury-rates-of-exchange",
            {
                "lookbackDays": 365,
                "country": "Australia",
                "currency": "Dollar",
                "maxRecords": 10,
            },
        ),
        (
            "noaa-coops-marine-tides",
            {
                "includeLatestWaterLevel": True,
                "state": "HI",
                "searchQuery": "Honolulu",
                "greatLakesOnly": False,
                "maxRecords": 10,
            },
        ),
        (
            "sec-ncsr-fund-reports",
            {
                "formFilter": "ANNUAL_NCSR",
                "searchQuery": "GreenFi",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openlibrary-books-catalog",
            {
                "searchQuery": "artificial intelligence",
                "sortBy": "EDITIONS_DESC",
                "language": "eng",
                "minEditions": 5,
                "maxRecords": 10,
            },
        ),
        (
            "sec-f1-foreign-ipo",
            {
                "formFilter": "F1_IPO_ONLY",
                "searchQuery": "Cayman Islands",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-424b5-equity-offerings",
            {
                "formFilter": "424B5_ONLY",
                "searchQuery": "pre-funded warrants",
                "sicCode": "3674",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "datacite-research-dois",
            {
                "resourceType": "dataset",
                "searchQuery": "climate change",
                "sortBy": "CREATED_DESC",
                "hasFundersOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "mempool-bitcoin-network",
            {
                "datasetMode": "LIGHTNING_NODES",
                "poolWindow": "1w",
                "searchQuery": "ACINQ",
                "maxRecords": 10,
            },
        ),
        (
            "sec-424b2-structured-notes",
            {
                "dateRange": "7d",
                "searchQuery": "Autocallable",
                "issuerFilter": "BARCLAYS",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "ietf-rfc-standards",
            {
                "maxRecords": 10,
                "searchQuery": "QUIC",
                "minPages": 10,
            },
        ),
        (
            "sec-s4-merger-registrations",
            {
                "formFilter": "ALL_MA",
                "searchQuery": "merger",
                "companyFilter": "SUNation",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-stablecoins-liquidity",
            {
                "pegType": "peggedUSD",
                "pegMechanism": "fiat-backed",
                "searchQuery": "Tether",
                "minCirculatingSupply": 1_000_000.0,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-avg-interest-rates",
            {
                "securityTypeFilter": "Marketable",
                "securityDescFilter": "Treasury Bills",
                "startDate": "2024-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-10-12b-corporate-spinoffs",
            {
                "formFilter": "SPINOFF_10_12B",
                "searchQuery": "spin-off",
                "companyFilter": "Motion",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-drug-shortages",
            {
                "statusFilter": "Current",
                "updateTypeFilter": "ALL",
                "searchQuery": "amphetamine",
                "therapeuticCategory": "Psychiatry",
                "maxRecords": 10,
            },
        ),
        (
            "github-security-advisories",
            {
                "advisoryType": "reviewed",
                "severity": "critical",
                "ecosystem": "pip",
                "searchQuery": "monailabel",
                "minEpssScore": 0.1,
                "maxRecords": 10,
            },
        ),
        (
            "sec-n-px-proxy-votes",
            {
                "formFilter": "INITIAL_N_PX",
                "searchQuery": "BlackRock",
                "managerFilter": "Aubrey",
                "dateRange": "1y",
                "includeDocumentSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-cosmetic-events",
            {
                "outcomeFilter": "Hospitalization",
                "searchQuery": "Baby Powder",
                "productRoleFilter": "Suspect",
                "dateRange": "5y",
                "maxRecords": 10,
            },
        ),
        (
            "worldbank-macro-indicators",
            {
                "indicatorPreset": "GDP_USD",
                "customIndicatorCode": "",
                "countryCodes": "USA;CHN;DEU",
                "startYear": 2020,
                "endYear": 2025,
                "dropNullValues": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-n-mfp-money-market",
            {
                "formFilter": "N_MFP3",
                "searchQuery": "Treasury",
                "seriesFilter": "MFS",
                "dateRange": "90d",
                "parseXmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-protocol-incidents",
            {
                "sortBy": "DATE_DESC",
                "searchQuery": "Initia",
                "classificationFilter": "Access Control",
                "chainFilter": "Ethereum",
                "bridgeOnly": False,
                "minLossUsd": 100_000.0,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-tobacco-problems",
            {
                "nonuserAffectedFilter": "No",
                "searchQuery": "vaping",
                "productKeyword": "Electronic cigarette",
                "minHealthProblems": 1,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-daily-yield-curve",
            {
                "year": 2026,
                "startDate": "2026-12-01",
                "endDate": "2026-12-16",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "defillama-dex-volumes",
            {
                "sortBy": "VOLUME_24H_DESC",
                "searchQuery": "Uniswap",
                "chainFilter": "Ethereum",
                "categoryFilter": "Dexs",
                "minVolume24h": 1_000_000.0,
                "maxRecords": 10,
            },
        ),
        (
            "sec-abs-ee-securitizations",
            {
                "formFilter": "INITIAL_ABS_EE",
                "searchQuery": "Auto",
                "trustFilter": "Ally",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-n-2-closed-end-funds",
            {
                "formFilter": "ALL_N2",
                "searchQuery": "interval",
                "fundFilter": "Madara",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "noaa-space-weather-alerts",
            {
                "alertKindFilter": "WATCH",
                "scaleCategory": "GEOMAGNETIC_G",
                "searchQuery": "Geomagnetic",
                "maxRecords": 10,
            },
        ),
        (
            "cran-r-packages-analytics",
            {
                "period": "last-week",
                "searchQuery": "ggplot2",
                "minDownloads": 10_000,
                "maxRecords": 10,
            },
        ),
        (
            "fed-h15-interest-rates",
            {
                "sortBy": "DATE_DESC",
                "skipHolidayRows": True,
                "startDate": "2026-12-01",
                "endDate": "2026-12-15",
                "maxRecords": 10,
            },
        ),
        (
            "sec-f6-adr-depositary-receipts",
            {
                "formFilter": "ALL_F6",
                "searchQuery": "Japan",
                "bankOrIssuerFilter": "BANK OF NEW YORK",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "reactome-biotech-diseases",
            {
                "datasetMode": "DISEASES",
                "searchQuery": "deficiency",
                "requireDefinition": True,
                "speciesId": "9606",
                "maxRecords": 10,
            },
        ),
        (
            "defillama-fees-revenue",
            {
                "sortBy": "FEES_24H_DESC",
                "searchQuery": "Tether",
                "chainFilter": "Ethereum",
                "categoryFilter": "Stablecoin Issuer",
                "minFees24h": 1_000_000.0,
                "maxRecords": 10,
            },
        ),
        (
            "sec-497k-fund-prospectuses",
            {
                "dateRange": "7d",
                "searchQuery": "ETF",
                "trustFilter": "WisdomTree",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "noaa-ndbc-marine-buoys",
            {
                "sortBy": "WAVE_HEIGHT_DESC",
                "stationFilter": "441",
                "minWaveHeightMeters": 5.0,
                "minWindSpeedMps": 10.0,
                "maxRecords": 10,
            },
        ),
        (
            "usgs-water-streamflow",
            {
                "stateCode": "CA",
                "parameterType": "DISCHARGE_CFS",
                "searchQuery": "SACRAMENTO",
                "minValue": 100.0,
                "sortBy": "VALUE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "treasury-mts-outlays",
            {
                "dataTypeFilter": "DETAIL_D",
                "classificationFilter": "Senate",
                "startDate": "2026-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "defillama-options-volumes",
            {
                "sortBy": "VOLUME_30D_DESC",
                "searchQuery": "Derive",
                "chainFilter": "Ethereum",
                "minVolume30d": 100_000.0,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-buybacks-operations",
            {
                "operationTypeFilter": "Cash Management",
                "securityTypeFilter": "Nominal Coupons",
                "maturityFilter": "1Mo to 2Y",
                "startDate": "2026-01-01",
                "endDate": "2026-12-31",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-n8f-fund-liquidations",
            {
                "formFilter": "ALL_N8F",
                "searchQuery": "liquidation",
                "fundFilter": "Lord Abbett",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-40f-canadian-filings",
            {
                "formFilter": "ALL_40F",
                "searchQuery": "Royal Bank",
                "companyFilter": "ORGANIGRAM",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-8a12b-exchange-listings",
            {
                "formFilter": "ALL_8A12B",
                "searchQuery": "Nasdaq",
                "companyFilter": "Victory Capital",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-n14-fund-mergers",
            {
                "formFilter": "ALL_N14",
                "searchQuery": "reorganization",
                "trustFilter": "NORTHERN FUNDS",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-historical-debt",
            {
                "startYear": 2000,
                "endYear": 2026,
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-s8-employee-equity-plans",
            {
                "formFilter": "ALL_S8",
                "searchQuery": "Equity Incentive",
                "companyFilter": "GOWell",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "aviationweather-sigmet-hazards",
            {
                "feedMode": "ALL_HAZARDS",
                "hazardFilter": "VA",
                "icaoFilter": "MHTG",
                "maxRecords": 10,
            },
        ),
        (
            "sec-11k-benefit-plan-reports",
            {
                "formFilter": "ALL_11K",
                "searchQuery": "401(k)",
                "companyFilter": "PROCTER",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-device-classification",
            {
                "deviceClassFilter": "2",
                "searchQuery": "Cardiopulmonary",
                "implantOnly": False,
                "medicalSpecialty": "CV",
                "maxRecords": 10,
            },
        ),
        (
            "sec-pre14a-proxy-contests",
            {
                "formFilter": "ALL_PRE14A",
                "searchQuery": "merger",
                "companyFilter": "Nine Energy",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-form3-initial-insiders",
            {
                "formFilter": "ALL_FORM3",
                "searchQuery": "Director",
                "companyFilter": "CHEGG",
                "roleFilter": "DIRECTOR",
                "dateRange": "7d",
                "maxRecords": 10,
            },
        ),
        (
            "treasury-mspd-debt-summary",
            {
                "securityTypeFilter": "MARKETABLE",
                "searchQuery": "Bills",
                "startDate": "2026-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-sc14d9-takeover-defense",
            {
                "formFilter": "ALL_14D9",
                "searchQuery": "tender offer",
                "companyFilter": "AYTU",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-debt-to-penny",
            {
                "sortBy": "DATE_DESC",
                "startDate": "2026-12-01",
                "endDate": "2026-12-15",
                "minTotalTrillions": 40.0,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-chains-tvl",
            {
                "sortBy": "TVL_DESC",
                "searchQuery": "Ethereum",
                "minTvlUsd": 1_000_000.0,
                "evmOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-device-pma",
            {
                "decisionCodeFilter": "APPR",
                "searchQuery": "paclitaxel",
                "expeditedOnly": False,
                "dateRange": "3y",
                "maxRecords": 10,
            },
        ),
        (
            "sec-sd-conflict-minerals",
            {
                "formFilter": "ALL_SD",
                "searchQuery": "conflict minerals",
                "companyFilter": "HARMONY",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-10ka-restatements",
            {
                "dateRange": "90d",
                "searchQuery": "restatement",
                "companyFilter": "BioRestorative",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "openfda-device-udi",
            {
                "mriSafetyFilter": "MR_CONDITIONAL",
                "searchQuery": "VBR-11",
                "commercialStatusFilter": "IN_COMMERCIAL_DISTRIBUTION",
                "rxOnly": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-interest-expense",
            {
                "expenseGroupFilter": "MARKETABLE",
                "searchQuery": "Treasury Notes",
                "startDate": "2026-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-424b3-merger-prospectuses",
            {
                "dateRange": "30d",
                "searchQuery": "selling stockholders",
                "companyFilter": "GLOH",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-6k-foreign-current-reports",
            {
                "formFilter": "ALL_6K",
                "searchQuery": "earnings",
                "companyFilter": "HSBC",
                "dateRange": "7d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-20f-foreign-annual-reports",
            {
                "formFilter": "ALL_20F",
                "searchQuery": "IFRS",
                "companyFilter": "ARQQ",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-posam-effective-amendments",
            {
                "dateRange": "90d",
                "searchQuery": "Form S-3",
                "companyFilter": "AYTU",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-424b4-final-prospectuses",
            {
                "dateRange": "30d",
                "searchQuery": "initial public offering",
                "companyFilter": "LIS",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-fwp-deal-prospectuses",
            {
                "dateRange": "7d",
                "searchQuery": "Citigroup",
                "companyFilter": "CITIGROUP",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-stablecoin-chains",
            {
                "sortBy": "SUPPLY_DESC",
                "searchQuery": "Ethereum",
                "minCirculatingUsd": 1_000_000_000,
                "maxRecords": 10,
            },
        ),
        (
            "sec-defm14a-merger-proxies",
            {
                "dateRange": "1y",
                "searchQuery": "merger",
                "companyFilter": "BRN",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-485bpos-etf-prospectuses",
            {
                "dateRange": "7d",
                "searchQuery": "Active ETF",
                "companyFilter": "Tidal",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-mts-receipts",
            {
                "detailOnly": True,
                "searchQuery": "Income Taxes",
                "startDate": "2025-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-s11-reit-registrations",
            {
                "formFilter": "ALL_S11",
                "searchQuery": "REIT",
                "companyFilter": "WHLR",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-def14c-info-statements",
            {
                "dateRange": "90d",
                "searchQuery": "written consent",
                "companyFilter": "SRTM",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-f10-canadian-registrations",
            {
                "formFilter": "ALL_F10",
                "searchQuery": "base shelf prospectus",
                "companyFilter": "TCPA",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-24f2nt-fund-sales",
            {
                "formFilter": "ALL_24F2NT",
                "searchQuery": "ETF",
                "issuerFilter": "Allspring",
                "dateRange": "90d",
                "minNetSalesUsd": 1_000_000,
                "maxRecords": 10,
            },
        ),
        (
            "sec-x17a5-broker-dealers",
            {
                "formFilter": "ALL_X17A5",
                "searchQuery": "Securities",
                "brokerFilter": "CIBC",
                "dateRange": "1y",
                "onlyMaterialWeakness": False,
                "maxRecords": 10,
            },
        ),
        (
            "sec-1k-rega-annuals",
            {
                "formFilter": "ALL_1K",
                "searchQuery": "Series",
                "issuerFilter": "Masterworks",
                "dateRange": "1y",
                "maxRecords": 10,
            },
        ),
        (
            "sec-10d-abs-distributions",
            {
                "formFilter": "ALL_10D",
                "searchQuery": "Auto",
                "trustFilter": "Ford Credit",
                "dateRange": "30d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-tips-cpi",
            {
                "securityTerm": "10-Year",
                "cusipFilter": "91282CRE3",
                "minInterestRatePct": 1.25,
                "includeMatured": False,
                "sortBy": "AUCTION_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "openfda-substance-unii",
            {
                "substanceClass": "chemical",
                "searchQuery": "caffeine",
                "requireFormula": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-1u-rega-events",
            {
                "formFilter": "ALL_1U",
                "searchQuery": "distribution",
                "issuerFilter": "RSE",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-schedules-fed-debt",
            {
                "debtHolderType": "Debt Held by the Public",
                "searchQuery": "Borrowings",
                "lookbackMonths": 24,
                "minPrincipalMil": 1000,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-stablecoin-prices",
            {
                "sortBy": "DEVIATION_DESC",
                "searchQuery": "usd",
                "usdPegRangeOnly": True,
                "minDeviationBps": 50,
                "maxRecords": 10,
            },
        ),
        (
            "sec-ma-municipal-advisors",
            {
                "formFilter": "ALL_MA",
                "searchQuery": "Securities",
                "stateFilter": "NY",
                "dateRange": "1y",
                "maxRecords": 10,
            },
        ),
        (
            "sec-1z-rega-exits",
            {
                "formFilter": "ALL_1Z",
                "searchQuery": "Real Estate",
                "dateRange": "3y",
                "minNetProceedsUsd": 100000,
                "maxRecords": 10,
            },
        ),
        (
            "sec-ta2-transfer-agents",
            {
                "formFilter": "ALL_TA2",
                "searchQuery": "Transfer",
                "dateRange": "1y",
                "minAccounts": 100,
                "maxRecords": 10,
            },
        ),
        (
            "treasury-net-cost",
            {
                "sortBy": "NET_COST_DESC",
                "fiscalYear": "2025",
                "agencyFilter": "Health",
                "minNetCostBilUsd": 100,
                "excludeRestated": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-497-fund-prospectuses",
            {
                "formFilter": "ALL_497",
                "searchQuery": "ETF",
                "trustFilter": "Tidal",
                "dateRange": "7d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-cb-crossborder-deals",
            {
                "formFilter": "ALL_CB",
                "searchQuery": "exchange offer",
                "companyFilter": "Banco",
                "dateRange": "3y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "nyfed-soma-holdings",
            {
                "securityType": "NotesBonds",
                "cusipFilter": "912828",
                "minParValueBil": 10,
                "sortBy": "PAR_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "nyfed-repo-operations",
            {
                "operationType": "Reverse Repo",
                "minAcceptedBilUsd": 1.0,
                "onlyPositiveVolume": True,
                "maxRecords": 10,
            },
        ),
        (
            "sec-485apos-etf-launches",
            {
                "dateRange": "90d",
                "searchQuery": "ETF",
                "trustFilter": "WisdomTree",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "nyfed-primary-dealers",
            {
                "category": "ALL",
                "searchQuery": "MBS",
                "minAbsValueMil": 1000,
                "sortBy": "ABS_VALUE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "defillama-stablecoin-flows",
            {
                "chain": "ALL",
                "lookbackDays": 30,
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-f3-foreign-shelves",
            {
                "formFilter": "ALL_F3",
                "searchQuery": "ordinary shares",
                "companyFilter": "Coincheck",
                "dateRange": "1y",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        (
            "defillama-tvl-history",
            {
                "chain": "ALL",
                "lookbackDays": 30,
                "sortBy": "DATE_DESC",
                "maxRecords": 10,
            },
        ),
        (
            "sec-s6-uit-trusts",
            {
                "formFilter": "ALL_S6",
                "searchQuery": "First Trust",
                "trustFilter": "FT",
                "dateRange": "90d",
                "includeHtmlSummary": True,
                "maxRecords": 10,
            },
        ),
        ('sec-n54a-bdc-elections', {'formFilter': 'ALL_BDC', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('hyperliquid-perps-funding', {'sortBy': 'OPEN_INTEREST_USD_DESC', 'searchQuery': '', 'minOpenInterestUsd': 0, 'minLeverage': 1, 'excludeDelisted': True, 'maxRecords': 5}),
        ('defillama-dex-aggregators', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 5}),
        ('treasury-gold-reserves', {'facilityFilter': 'ALL', 'locationFilter': '', 'minTroyOunces': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-balance-sheets', {'accountType': 'ALL', 'fiscalYear': '', 'searchQuery': '', 'excludeRestated': False, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('defillama-bridge-aggregators', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 5}),
        ('sec-n1a-fund-registrations', {'formFilter': 'ALL_N1A', 'searchQuery': '', 'trustFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-atsn-dark-pools', {'formFilter': 'ALL_ATSN', 'searchQuery': '', 'venueFilter': '', 'dateRange': '3y', 'maxRecords': 5}),
        ('okx-perps-open-interest', {'quoteFilter': 'ALL', 'searchQuery': '', 'minOpenInterestUsd': 0, 'sortBy': 'OI_USD_DESC', 'maxRecords': 5}),
        ('sec-n8a-investment-companies', {'formFilter': 'ALL_N8A', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('dydx-perps-markets', {'statusFilter': 'ACTIVE', 'searchQuery': '', 'minVolume24hUsd': 0, 'sortBy': 'VOLUME_24H_DESC', 'maxRecords': 5}),
        ('hyperliquid-spot-markets', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'minVolume24hUsd': 0, 'canonicalOnly': False, 'maxRecords': 5}),
        ('openfda-historical-notices', {'maxRecords': 5, 'searchQuery': '', 'year': '', 'docType': ''}),
        ('gitlab-oss-projects', {'orderBy': 'star_count', 'searchQuery': '', 'topicFilter': '', 'minStars': 10, 'excludeArchived': True, 'maxRecords': 5}),
        ('okx-spot-markets', {'quoteFilter': 'ALL', 'searchQuery': '', 'minVolQuote24h': 0, 'sortBy': 'VOL_CCY_24H_DESC', 'maxRecords': 5}),
        ('treasury-sb-value', {'seriesFilter': 'ALL', 'issueYear': '', 'redemptionPeriod': '', 'maxRecords': 5}),
        ('sec-n4-variable-annuities', {'formFilter': 'ALL_N4', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('fdic-branch-deposits', {'year': '2026', 'stateFilter': '', 'bankFilter': '', 'minBranchDepositsMilUsd': 0, 'sortBy': 'DEPOSITS_DESC', 'maxRecords': 5}),
        ('fdic-bank-branches', {'maxRecords': 5, 'stateFilter': '', 'bankFilter': '', 'cityFilter': '', 'mainOfficeOnly': False}),
        ('fdic-bank-mergers', {'minYear': 2020, 'stateFilter': '', 'institutionFilter': '', 'changeKeyword': '', 'maxRecords': 5}),
        ('worldbank-development-projects', {'statusFilter': 'ALL', 'searchQuery': '', 'countryCode': '', 'minCommitmentUsd': 0, 'maxRecords': 5}),
        ('sec-10qa-restatements', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-n6-variable-life', {'formFilter': 'ALL_N6', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('nyfed-securities-lending', {'numOperations': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 5}),
        ('sec-15f12b-foreign-exits', {'formFilter': 'ALL_15F', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mspd-cusips', {'securityClass': 'ALL', 'cusipFilter': '', 'minOutstandingMil': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('fdic-bank-demographics', {'reportDate': '20250630', 'territoryFilter': '', 'cbsaSearch': '', 'minOffices': 0, 'sortBy': 'OFFICES_DESC', 'maxRecords': 5}),
        ('sec-posasr-shelf-amendments', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('defillama-lsd-staking', {'mechanismType': 'ALL', 'searchQuery': '', 'maxAbsPegPct': 100, 'sortBy': 'PEG_CLOSEST', 'maxRecords': 5}),
        ('sec-abs15g-securitizations', {'dateRange': '90d', 'searchQuery': '', 'issuerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mspd-debt-limit', {'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-424b1-prospectuses', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-f8-f80-canadian-ma', {'formFilter': 'ALL_CANADIAN_MJDS', 'searchQuery': '', 'companyFilter': '', 'dateRange': '5y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-13fnt-institutional-notices', {'dateRange': '90d', 'searchQuery': '', 'managerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-sf1-sf3-securitizations', {'formFilter': 'ALL_SF', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-424b8-abs-prospectuses', {'formFilter': 'ALL_424B8_424H', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-485bxt-etf-delays', {'dateRange': '90d', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-summary', {'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('epa-ghg-emissions-facilities', {'year': 2023, 'state': '', 'searchQuery': '', 'naicsPrefix': '', 'maxRecords': 5}),
        ('usgs-monitoring-locations', {'siteTypeCode': 'ALL', 'stateName': '', 'searchQuery': '', 'maxRecords': 5}),
        ('sec-497vpi-annuity-prospectuses', {'formFilter': 'ALL_VPI_VPU', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-cash-flows', {'transactionType': 'ALL', 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-mspd-strips', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'cusipFilter': '', 'minStrippedAmt': 0, 'maxRecords': 5}),
        ('fdic-bank-industry-summary', {'yearFilter': 2025, 'charterType': 'ALL', 'stateCode': '', 'stateNameQuery': '', 'sortBy': 'YEAR_DESC', 'maxRecords': 5}),
        ('sec-n23c-interval-funds', {'formFilter': 'ALL_N23C', 'searchQuery': '', 'fundFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40app-exemptive-relief', {'formFilter': 'ALL_40APP', 'searchQuery': '', 'applicantFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-public-debt-ops', {'transactionType': 'ALL', 'securityMarket': 'ALL', 'securityTypeFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('bis-central-bank-fx', {'frequency': 'D', 'currencyFilter': '', 'countryCode': '', 'lastNObservations': 2, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('sec-pos462b-upsize-offerings', {'formFilter': 'ALL_462B', 'searchQuery': '', 'companyFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40-17f2-custody-audits', {'formFilter': 'ALL_CUSTODY_BOND', 'searchQuery': '', 'fundFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('nyfed-treasury-operations', {'numAuctions': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 5}),
        ('ecb-euro-yield-curve', {'maturity': 'ALL', 'lastNObservations': 5, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('ecb-estr-benchmark', {'lastNObservations': 30, 'minRatePct': -10, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-dts-tax-refunds', {'sortBy': 'DATE_DESC', 'refundTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-mai-muni-reps', {'formFilter': 'ALL_MAI', 'searchQuery': '', 'firmFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-n8b2-uit-registrations', {'dateRange': '5y', 'searchQuery': '', 'sponsorFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-t3-trust-indentures', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-253g-rega-supplements', {'formFilter': 'ALL_253G', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-financing', {'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('sec-s3d-drip-plans', {'formFilter': 'ALL_S3D', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-tax-deposits', {'sortBy': 'DATE_DESC', 'depositTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mspd-debt-held-public', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-form5-annual-insiders', {'formFilter': 'ALL_FORM5', 'searchQuery': '', 'tickerOrCompany': '', 'dateRange': '90d', 'maxRecords': 5}),
        ('sec-424b7-resale-prospectuses', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-debt-limit', {'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-dts-cash-investments', {'sortBy': 'DATE_DESC', 'transactionFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-budget-results', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-delam-ipo-delays', {'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-18k-sovereign-debt', {'formFilter': 'ALL_18K', 'searchQuery': '', 'sovereignFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-497ad-fund-ads', {'dateRange': '1y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-receipts-outlays', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-425-merger-communications', {'dateRange': '30d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-monthly-flow', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-savings-bonds-pcs', {'sortBy': 'DATE_DESC', 'seriesFilter': '', 'typeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-posex-exhibit-amendments', {'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-aw-amendment-withdrawals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-title-xii-advances', {'sortBy': 'DATE_DESC', 'stateFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-497j-fund-certifications', {'dateRange': '30d', 'searchQuery': '', 'trustFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40-24b2-fund-literature', {'dateRange': '3y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-slgs-muni-securities', {'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-ncsrs-semiannual-reports', {'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-1sa-rega-semiannuals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-securities-redemptions', {'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-car-regcf-annuals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-ta1-transfer-agents', {'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-securities-sales-term', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'termFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-dts-tax-transfers', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-savings-bonds-mud', {'sortBy': 'DATE_DESC', 'seriesFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-agency-borrowing', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-trust-investments', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-loan-financing', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-trust-fund-impact', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
    ]
    for (url, payload, auth), (slug, expected_subset) in zip(requests_log, expected_calls):
        assert url == f"https://api.apify.com/v2/acts/murmuring_booth~{slug}/run-sync-get-dataset-items"
        assert auth == "Bearer tok_hard_protocol"
        for key, val in expected_subset.items():
            assert payload[key] == val


def test_sync_client_error_handling_and_retries(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APIFY_TOKEN", raising=False)
    with pytest.raises(ApifyAuthError):
        B2BLeadsClient(token=None)

    # 401 -> immediate ApifyAuthError (no retries)
    calls_401 = 0

    def handler_401(request: httpx.Request) -> httpx.Response:
        nonlocal calls_401
        calls_401 += 1
        return httpx.Response(401, text="Invalid token")

    with B2BLeadsClient(
        token="bad",
        transport=httpx.MockTransport(handler_401),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyAuthError):
            client.run_actor("yc-startup-founder-leads")
    assert calls_401 == 1

    # 503 then 200 -> succeeds via retry
    calls_503 = 0

    def handler_503_then_ok(request: httpx.Request) -> httpx.Response:
        nonlocal calls_503
        calls_503 += 1
        if calls_503 == 1:
            return httpx.Response(503, text="Service unavailable")
        return httpx.Response(200, json=[{"recovered": True}])

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_503_then_ok),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        items = client.run_actor("yc-startup-founder-leads")
    assert calls_503 == 2
    assert items == [{"recovered": True}]

    # Persistent 429 -> ApifyRateLimitError after retries
    calls_429 = 0

    def handler_429(request: httpx.Request) -> httpx.Response:
        nonlocal calls_429
        calls_429 += 1
        return httpx.Response(429, text="Too many requests")

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_429),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyRateLimitError):
            client.run_actor("yc-startup-founder-leads")
    assert calls_429 == 3

    # 400 -> ApifyAPIError immediately
    def handler_400(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, text="Bad input")

    with B2BLeadsClient(
        token="tok",
        transport=httpx.MockTransport(handler_400),
        max_retries=2,
        backoff_factor=0.0,
    ) as client:
        with pytest.raises(ApifyAPIError) as exc_info:
            client.run_actor("yc-startup-founder-leads")
    assert exc_info.value.status_code == 400


# ---------------------------------------------------------------------------
# 3. Async Client Tests with httpx.MockTransport
# ---------------------------------------------------------------------------


def test_async_client_request_bearer_auth_and_retry() -> None:
    captured: list[httpx.Request] = []
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        captured.append(request)
        if attempts == 1:
            return httpx.Response(502, text="Bad gateway")
        return httpx.Response(
            200,
            json=[{"domain": "stripe.com", "dmarcPolicy": "reject", "riskScore": 0}],
        )

    async def _run() -> list[dict[str, Any]]:
        transport = httpx.MockTransport(handler)
        async with AsyncB2BLeadsClient(
            token="apify_async_token",
            transport=transport,
            max_retries=2,
            backoff_factor=0.0,
        ) as client:
            return await client.audit_domain_dmarc_security(["stripe.com"], include_whois=True)

    results = asyncio.run(_run())
    assert attempts == 2
    assert results[0]["domain"] == "stripe.com"
    req = captured[-1]
    assert req.method == "POST"
    assert str(req.url) == (
        "https://api.apify.com/v2/acts/murmuring_booth~domain-whois-dns-security/run-sync-get-dataset-items"
    )
    assert req.headers["Authorization"] == "Bearer apify_async_token"
    body = json.loads(req.content.decode("utf-8"))
    assert body["domains"] == ["stripe.com"]
    assert body["includeWhois"] is True


def test_async_client_hard_protocol_methods_mock_transport() -> None:
    captured: list[tuple[str, dict[str, Any], str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(
            (
                str(request.url),
                json.loads(request.content.decode("utf-8")),
                request.headers.get("Authorization", ""),
            )
        )
        return httpx.Response(200, json=[{"ok": True}])

    async def _run() -> None:
        transport = httpx.MockTransport(handler)
        async with AsyncB2BLeadsClient(token="apify_async_hard", transport=transport) as client:
            await client.fetch_sec_form4_insider_trades(search_query="10b5-1", max_transactions=10)
            await client.find_eu_ted_tenders(country_code="FRA", days_back=30)
            await client.fetch_nvd_cisa_kev_vulns(cve_id="CVE-2026-131524", include_epss=True)
            await client.find_nih_biotech_grants(search_query="mRNA", small_business_only=True)
            await client.monitor_openfda_maude_events(manufacturer_name="Tandem Diabetes Care", max_events=5)
            await client.scrape_clinicaltrials_biotech(search_term="", condition="Obesity", max_studies=5)
            await client.fetch_sec_xbrl_facts(tickers=["AAPL"], concepts=[], forms=["10-K"], max_facts=5)
            await client.search_usaspending_contracts(search_query="aerospace", min_award_amount_usd=1_000_000, max_awards=5)
            await client.scrape_cms_open_payments(payer_name="", drug_or_device_name="ELIQUIS", max_records=5)
            await client.fetch_fdic_bank_financials(dataset="institutions", bank_name="JPMorgan Chase", max_records=5)
            await client.fetch_treasury_fiscal_data(dataset="avg_interest_rates", security_filter="Treasury Bills", max_records=5)
            await client.scrape_openfda_recalls_events(dataset="device_events", search_query="pacemaker", max_records=5)
            await client.search_nih_biomed_grants(search_text="mRNA", org_state="CA", max_records=5)
            await client.fetch_federal_register_rules(document_type="", search_term="PFAS", max_records=5)
            await client.fetch_gleif_lei_records(fulltext_query="Alphabet", resolve_parents=False, max_records=5)
            await client.search_propublica_990_orgs(query="climate", state_code="DC", max_records=5)
            await client.search_europepmc_publications(search_query="CRISPR", pub_year=2025, max_records=5)
            await client.fetch_sec_form_d_offerings(date_range="30d", state_filter="NY", min_offering_usd=500000, max_records=5)
            await client.fetch_defillama_tvl_yields(dataset="protocols", search_query="lido", min_tvl_usd=0, max_records=5)
            await client.search_cpsc_recalls(recall_date_end="2026-12-31", manufacturer="Samsung", max_records=5)
            await client.search_arxiv_preprints(category="", search_query="diffusion", max_records=5)
            await client.search_openfda_drug_approvals(
                application_type="BLA",
                search_query='products.active_ingredients.name:"SEMAGLUTIDE"',
                max_records=5,
            )
            await client.fetch_sec_s1_ipo_filings(
                form_filter="424B4",
                date_range="90d",
                state_filter="NY",
                max_records=5,
            )
            await client.fetch_usgs_seismic_events(
                lookback_days=14,
                min_magnitude=6.0,
                alert_level="",
                tsunami_only=False,
                order_by="time",
                max_records=5,
            )
            await client.search_huggingface_hub(
                resource_type="spaces",
                search_query="rag",
                pipeline_tag="gradio",
                sort_by="trendingScore",
                min_likes=50,
                max_records=5,
            )
            await client.audit_osv_package_vulns(
                packages=["requests"],
                ecosystem="PyPI",
                severity_filter="CRITICAL",
                max_records=5,
            )
            await client.scrape_openfda_faers_events(
                search_query='patient.drug.medicinalproduct:"HUMIRA"',
                country_code="GB",
                serious_only=False,
                max_records=5,
            )
            await client.scrape_npm_maintainer_leads(
                search_query="playwright",
                min_monthly_downloads=1000,
                require_email=True,
                require_repository=False,
                max_records=5,
            )
            await client.search_sec_10k_10q_filings(
                form_filter="10-Q",
                date_range="90d",
                state_filter="NY",
                max_records=5,
            )
            await client.fetch_pubchem_compounds(
                compound_names=[],
                formula_query="C9H8O4",
                max_records=5,
            )
            await client.scrape_sec_13d_activist_holdings(
                form_filter="ACTIVIST_INITIAL_ONLY",
                date_range="30d",
                min_percent_ownership=5.0,
                parse_xml_details=False,
                max_records=5,
            )
            await client.scrape_crates_io_rust(
                search_query="serde",
                sort_by="recent-downloads",
                min_downloads=1000,
                exclude_yanked=False,
                include_owners=False,
                max_records=5,
            )
            await client.search_ror_organizations(
                org_type="education",
                country_code="GB",
                search_query="oxford",
                status_filter="ALL",
                max_records=5,
            )
            await client.search_sec_def14a_proxies(
                form_filter="DEFM14A_MERGER",
                date_range="1y",
                search_query="merger",
                state_filter="NY",
                max_records=5,
            )
            await client.search_dockerhub_containers(
                search_query="redis",
                min_pull_count=0,
                official_only=True,
                automated_only=False,
                enrich_details=False,
                max_records=5,
            )
            await client.search_nuget_packages(
                search_query="Newtonsoft.Json",
                package_type="Dependency",
                include_prerelease=False,
                min_downloads=10000,
                verified_only=True,
                vulnerable_only=False,
                max_records=5,
            )
            await client.fetch_nhtsa_vehicle_recalls(
                data_type="BOTH",
                makes=["FORD"],
                models=[],
                model_years=[2023],
                max_records=5,
            )
            await client.fetch_wikimedia_brand_attention(
                mode="TOP_TRENDING",
                articles=[],
                project="en.wikipedia",
                lookback_days=7,
                max_records=5,
            )
            await client.scrape_rubygems_maintainers(
                search_query="stripe",
                min_downloads=1000,
                include_owners=False,
                require_source_repo=False,
                max_records=5,
            )
            await client.scrape_pypi_package_stats(
                packages=["httpx"],
                min_monthly_downloads=0,
                max_records=5,
            )
            await client.fetch_defillama_protocols(
                sort_by="CHANGE_7D_DESC",
                category="CEX",
                chain="Bitcoin",
                min_tvl_usd=1000000,
                max_records=5,
            )
            await client.fetch_nasa_eonet_hazards(
                status="open",
                category="wildfires",
                days=30,
                search_query="Wildfire",
                max_records=5,
            )
            await client.search_dexscreener_pools(
                mode="BOOSTED_TOP",
                chain_filter="solana",
                min_liquidity_usd=5000,
                min_volume_24h_usd=10000,
                max_records=5,
            )
            await client.fetch_imf_weo_forecasts(
                indicator_code="PCPIPCH",
                country_codes=["DEU", "JPN"],
                start_year=2025,
                end_year=2028,
                include_aggregates=True,
                max_records=5,
            )
            await client.scrape_hackernews_hiring_launches(
                mode="SHOW_HN",
                search_query="AI",
                remote_only=False,
                min_points=10,
                max_records=5,
            )
            await client.scrape_sec_form_c_crowdfunding(
                form_filter="ALL_CROWDFUNDING",
                date_range="90d",
                search_query="robotics",
                state_filter="NY",
                parse_xml_details=False,
                max_records=5,
            )
            await client.search_openfda_device_510k(
                search_query='device_name:"MRI" AND decision_code:SESE',
                advisory_committee="RA",
                country_code="CN",
                max_records=5,
            )
            await client.fetch_geckoterminal_dex_pools(
                mode="NEW_POOLS",
                network="eth",
                min_liquidity_usd=1000,
                min_volume_24h_usd=0,
                max_records=5,
            )
            await client.fetch_kraken_spot_markets(
                quote_currency="EUR",
                search_query="ETH",
                online_only=False,
                sort_by="VOLUME_24H_DESC",
                max_records=5,
            )
            await client.search_orcid_scholars(
                search_query="protein folding",
                affiliation_filter="Oxford",
                require_affiliation=False,
                max_records=5,
            )
            await client.search_zenodo_research(
                search_query="genomics dataset",
                resource_type="software",
                access_right="ALL",
                sort_by="mostrecent",
                min_downloads=10,
                max_records=5,
            )
            await client.inspect_deps_dev_openssf(
                ecosystem="NPM",
                packages=["@actions/core"],
                include_dependencies=False,
                max_records=5,
            )
            await client.search_openfda_food_recalls(
                classification="Class II",
                status="Completed",
                search_query="salmonella",
                state_filter="NY",
                max_records=5,
            )
            await client.fetch_nws_weather_alerts(
                severity="ALL",
                certainty="Observed",
                state_code="TX",
                event_filter="Flood",
                max_records=5,
            )
            await client.fetch_coinbase_spot_markets(
                quote_currency="USDC",
                search_query="ETH",
                active_only=False,
                min_volume_30d_usd=0.0,
                max_records=5,
            )
            await client.fetch_aviation_metar_weather(
                airport_codes=[],
                bbox="24,-125,50,-66",
                flight_category_filter="IFR_OR_WORSE",
                hours_back=6,
                max_records=5,
            )
            await client.scrape_sec_form_144_sales(
                form_filter="INITIAL_144_ONLY",
                search_query="TATT",
                date_range="7d",
                state_filter="NY",
                min_market_value_usd=0.0,
                parse_xml_details=False,
                max_records=5,
            )
            await client.fetch_frankfurter_ecb_fx(
                base_currency="EUR",
                target_currencies=[],
                lookback_days=90,
                sort_by="CHANGE_ABS_DESC",
                max_records=5,
            )
            await client.fetch_apple_podcasts_charts(
                country="gb",
                genre_filter="Technology",
                enrich_feeds=False,
                max_records=5,
            )
            await client.scrape_sec_reg_a_offerings(
                date_range="30d",
                search_query="software",
                include_amendments=False,
                tier_filter="Tier1",
                min_aggregate_offering_usd=0.0,
                max_records=5,
            )
            await client.fetch_nyfed_reference_rates(
                rate_type="ALL",
                lookback_days=7,
                max_records=5,
            )
            await client.fetch_kraken_futures_funding(
                contract_tag="ALL",
                quote_filter="",
                exclude_suspended=False,
                min_volume_quote_usd=0.0,
                sort_by="ABS_FUNDING_DESC",
                max_records=5,
            )
            await client.scrape_sec_nport_holdings(
                date_range="90d",
                search_query="BlackRock",
                include_amendments=False,
                max_holdings_per_fund=10,
                min_holding_value_usd=0.0,
                asset_category_filter="DBT",
                max_records=5,
            )
            await client.fetch_deribit_options_iv(
                currency="ETH",
                option_type="PUT",
                min_open_interest=0.0,
                sort_by="MARK_IV_DESC",
                max_records=5,
            )
            await client.search_packagist_packages(
                search_query="symfony",
                package_type="symfony-bundle",
                min_downloads=1000,
                include_details=False,
                exclude_abandoned=False,
                max_records=5,
            )
            await client.search_openfda_ndc_directory(
                product_type="HUMAN OTC DRUG",
                search_query="Ibuprofen",
                labeler_name="",
                finished_only=False,
                sort_by="DEFAULT",
                max_records=5,
            )
            await client.search_openfda_animal_vet_events(
                species="Cat",
                search_query="Vomiting",
                serious_only=False,
                date_range="5y",
                max_records=5,
            )
            await client.fetch_homebrew_cli_analytics(
                package_kind="CASK_INSTALL",
                window="90d",
                search_query="docker",
                min_installs=1000,
                include_metadata=False,
                max_records=5,
            )
            await client.scrape_sec_ncen_fund_census(
                date_range="30d",
                search_query="Fidelity",
                include_amendments=False,
                max_series_per_filing=5,
                min_total_series=0,
                max_records=5,
            )
            await client.fetch_treasury_debt_auctions(
                security_type="Note",
                cusip="",
                lookback_days=90,
                min_bid_to_cover=0.0,
                max_records=5,
            )
            await client.search_epa_tri_facilities(
                state_abbr="ALL",
                search_query="SHELL",
                exclude_closed=False,
                max_records=5,
            )
            await client.search_fdic_bank_failures(
                min_fail_year=2000,
                state="IN",
                search_query="UNITED FIDELITY",
                max_records=5,
            )
            await client.scrape_sec_nt_late_filings(
                form_filter="ALL_NT",
                search_query="going concern",
                date_range="90d",
                include_narrative=False,
                max_records=5,
            )
            await client.search_hex_elixir_packages(
                sort_by="TOTAL_DOWNLOADS",
                search_query="jason",
                min_total_downloads=0,
                exclude_retired=False,
                max_records=5,
            )
            await client.fetch_polymarket_prediction_markets(
                market_status="ALL",
                sort_by="LIQUIDITY_DESC",
                search_query="Bitcoin",
                min_volume_usd=0.0,
                max_records=5,
            )
            await client.fetch_kalshi_prediction_markets(
                status="ALL",
                search_query="",
                event_ticker="",
                exclude_parlays=False,
                min_volume_contracts=0.0,
                max_records=5,
            )
            await client.scrape_sec_25_nse_delistings(
                form_filter="ALL_25",
                exchange_filter="NYSE",
                search_query="UBS",
                date_range="90d",
                max_records=5,
            )
            await client.search_openfda_drug_enforcement(
                classification="Class I",
                status="ALL",
                search_query="sildenafil",
                state="FL",
                sort_by="INITIATION_DATE_DESC",
                max_records=5,
            )
            await client.fetch_treasury_tga_liquidity(
                account_filter="DEPOSITS_WITHDRAWALS",
                lookback_days=30,
                max_records=5,
            )
            await client.scrape_sec_s3_shelf_registrations(
                form_filter="S3ASR_WKSI_ONLY",
                search_query="Therapeutics",
                sic_code="283",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openfda_device_recalls(
                recall_status="Ongoing",
                search_query="GE Healthcare",
                product_code="LLZ",
                state="IL",
                sort_by="INITIATED_DATE_DESC",
                max_records=5,
            )
            await client.search_openfda_food_adverse_events(
                outcome_filter="Death",
                search_query="PRESERVISION",
                industry_name="Vit/Min/Prot/Unconv Diet(Human/Animal)",
                date_range="5y",
                sort_by="DEFAULT",
                max_records=5,
            )
            await client.scrape_sec_form_15_deregistrations(
                form_filter="ALL_15",
                search_query="AES CORP",
                date_range="30d",
                exclude_abs_trusts=False,
                include_html_summary=False,
                max_records=5,
            )
            await client.search_nhtsa_safety_complaints(
                make="FORD",
                model="F-150",
                model_year=2022,
                component_filter="BRAKES",
                crash_only=False,
                fire_only=True,
                min_injuries=1,
                max_records=5,
            )
            await client.search_uniprot_biotech_proteins(
                organism_id=10090,
                search_query="kinase",
                reviewed_only=False,
                min_annotation_score=0.0,
                max_records=5,
            )
            await client.scrape_sec_rw_withdrawn_offerings(
                form_filter="AW_ONLY",
                search_query="Direxion",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_tender_offers_mna(
                form_filter="GOING_PRIVATE_13E3",
                search_query="IHS",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openfda_drug_labels(
                sort_by="DEFAULT",
                search_query="AGGRASTAT",
                boxed_warning_only=False,
                route="ORAL",
                max_records=5,
            )
            await client.fetch_treasury_rates_of_exchange(
                lookback_days=180,
                country="Japan",
                currency="Yen",
                max_records=5,
            )
            await client.fetch_noaa_coops_marine_tides(
                include_latest_water_level=False,
                state="NY",
                search_query="8518750",
                great_lakes_only=True,
                max_records=5,
            )
            await client.scrape_sec_ncsr_fund_reports(
                form_filter="SEMIANNUAL_NCSRS",
                search_query="Vanguard",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openlibrary_books_catalog(
                search_query="machine learning",
                sort_by="NEWEST",
                language="ger",
                min_editions=1,
                max_records=5,
            )
            await client.scrape_sec_f1_foreign_ipo(
                form_filter="ALL_F1_F3",
                search_query="Biodexa",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_424b5_equity_offerings(
                form_filter="424B5_424B3",
                search_query="SEALSQ",
                sic_code="2834",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_datacite_research_dois(
                resource_type="software",
                search_query="LLM benchmark",
                sort_by="RELEVANCE",
                has_funders_only=False,
                max_records=5,
            )
            await client.fetch_mempool_bitcoin_network(
                dataset_mode="MINING_POOLS",
                pool_window="3m",
                search_query="Foundry",
                max_records=5,
            )
            await client.scrape_sec_424b2_structured_notes(
                date_range="30d",
                search_query="JPMorgan",
                issuer_filter="JPMORGAN",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_ietf_rfc_standards(
                max_records=5,
                search_query="9110",
                min_pages=0,
            )
            await client.scrape_sec_s4_merger_registrations(
                form_filter="FOREIGN_F4",
                search_query="business combination",
                company_filter="",
                date_range="1y",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_defillama_stablecoins_liquidity(
                peg_type="peggedEUR",
                peg_mechanism="ALL",
                search_query="EURC",
                min_circulating_supply=0.0,
                max_records=5,
            )
            await client.fetch_treasury_avg_interest_rates(
                security_type_filter="ALL",
                security_desc_filter="TIPS",
                start_date="2025-01-01",
                end_date="2026-11-30",
                sort_by="RATE_DESC",
                max_records=5,
            )
            await client.scrape_sec_10_12b_corporate_spinoffs(
                form_filter="ALL_FORM10",
                search_query="separation",
                company_filter="Axiom",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openfda_drug_shortages(
                status_filter="Discontinued",
                update_type_filter="Revised",
                search_query="Sanofi",
                therapeutic_category="Oncology",
                max_records=5,
            )
            await client.search_github_security_advisories(
                advisory_type="malware",
                severity="high",
                ecosystem="npm",
                search_query="vite",
                min_epss_score=0.0,
                max_records=5,
            )
            await client.scrape_sec_npx_proxy_votes(
                form_filter="AMENDED_N_PX_A",
                search_query="Vanguard",
                manager_filter="CenterStar",
                date_range="90d",
                include_document_summary=False,
                max_records=5,
            )
            await client.search_openfda_cosmetic_events(
                outcome_filter="Death",
                search_query="Shampoo",
                product_role_filter="ALL",
                date_range="1y",
                max_records=5,
            )
            await client.fetch_worldbank_macro_indicators(
                indicator_preset="CUSTOM",
                custom_indicator_code="SP.POP.TOTL",
                country_codes="USA;JPN",
                start_year=2022,
                end_year=2025,
                drop_null_values=False,
                max_records=5,
            )
            await client.scrape_sec_nmfp_money_market(
                form_filter="ALL_NMFP",
                search_query="Fidelity",
                series_filter="Franklin",
                date_range="30d",
                parse_xml_summary=False,
                max_records=5,
            )
            await client.fetch_defillama_protocol_incidents(
                sort_by="LOSS_DESC",
                search_query="Bridge",
                classification_filter="Bridge",
                chain_filter="Solana",
                bridge_only=True,
                min_loss_usd=0.0,
                max_records=5,
            )
            await client.search_openfda_tobacco_problems(
                nonuser_affected_filter="Yes",
                search_query="burn",
                product_keyword="Cigarette",
                min_health_problems=0,
                max_records=5,
            )
            await client.fetch_treasury_daily_yield_curve(
                year=0,
                start_date="2026-12-10",
                end_date="2026-12-16",
                sort_by="DATE_ASC",
                max_records=5,
            )
            await client.fetch_defillama_dex_volumes(
                sort_by="VOLUME_7D_DESC",
                search_query="Aero",
                chain_filter="Base",
                category_filter="",
                min_volume_24h=0.0,
                max_records=5,
            )
            await client.scrape_sec_absee_securitizations(
                form_filter="AMENDED_ABS_EE_A",
                search_query="Ford",
                trust_filter="Ford",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_n2_closed_end_funds(
                form_filter="INITIAL_N2",
                search_query="private credit",
                fund_filter="UNIC",
                date_range="1y",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_noaa_space_weather_alerts(
                alert_kind_filter="ALERT",
                scale_category="ALL",
                search_query="K-index",
                max_records=5,
            )
            await client.search_cran_r_packages_analytics(
                period="last-month",
                search_query="rlang, jsonlite",
                min_downloads=0,
                max_records=5,
            )
            await client.fetch_fed_h15_interest_rates(
                sort_by="DATE_ASC",
                skip_holiday_rows=False,
                start_date="2026-11-17",
                end_date="2026-12-15",
                max_records=5,
            )
            await client.scrape_sec_f6_adr_depositary_receipts(
                form_filter="F6EF_IMMEDIATE",
                search_query="ADR",
                bank_or_issuer_filter="Citibank",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_reactome_biotech_diseases(
                dataset_mode="HUMAN_TOP_PATHWAYS",
                search_query="Autophagy",
                require_definition=False,
                species_id="9606",
                max_records=5,
            )
            await client.fetch_defillama_fees_revenue(
                sort_by="REVENUE_30D_DESC",
                search_query="Uniswap",
                chain_filter="Base",
                category_filter="Dexs",
                min_fees_24h=0.0,
                max_records=5,
            )
            await client.scrape_sec_497k_fund_prospectuses(
                date_range="30d",
                search_query="BlackRock",
                trust_filter="MFS",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_noaa_ndbc_marine_buoys(
                sort_by="STATION_ASC",
                station_filter="460",
                min_wave_height_meters=0.0,
                min_wind_speed_mps=0.0,
                max_records=5,
            )
            await client.fetch_usgs_water_streamflow(
                state_code="TX",
                parameter_type="GAGE_HEIGHT_FT",
                search_query="1142",
                min_value=0.0,
                sort_by="SITE_ASC",
                max_records=5,
            )
            await client.fetch_treasury_mts_outlays(
                data_type_filter="TOTAL_T",
                classification_filter="Defense",
                start_date="2025-01-01",
                end_date="2026-11-30",
                sort_by="DATE_ASC",
                max_records=5,
            )
            await client.fetch_defillama_options_volumes(
                sort_by="VOLUME_24H_DESC",
                search_query="Paradex",
                chain_filter="Base",
                min_volume_30d=0.0,
                max_records=5,
            )
            await client.fetch_treasury_buybacks_operations(
                operation_type_filter="Liquidity Support",
                security_type_filter="TIPS",
                maturity_filter="5Y to 7Y",
                start_date="2024-05-01",
                end_date="2026-12-31",
                sort_by="DATE_ASC",
                max_records=5,
            )
            await client.scrape_sec_n8f_fund_liquidations(
                form_filter="INITIAL_N_8F",
                search_query="Merger",
                fund_filter="Trust",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_40f_canadian_filings(
                form_filter="AMENDED_40F_A",
                search_query="mining",
                company_filter="BANK OF NOVA SCOTIA",
                date_range="3y",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_8a12b_exchange_listings(
                form_filter="INITIAL_8A12B",
                search_query="Cboe",
                company_filter="Tidal",
                date_range="7d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_n14_fund_mergers(
                form_filter="INITIAL_N14",
                search_query="ETF",
                trust_filter="Touchstone",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_treasury_historical_debt(
                start_year=1990,
                end_year=2025,
                sort_by="DATE_ASC",
                max_records=5,
            )
            await client.scrape_sec_s8_employee_equity_plans(
                form_filter="POST_EFF_POS",
                search_query="Omnibus",
                company_filter="AYTU",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_aviationweather_sigmet_hazards(
                feed_mode="INTERNATIONAL_SIGMET",
                hazard_filter="TURB",
                icao_filter="EGRR",
                max_records=5,
            )
            await client.scrape_sec_11k_benefit_plan_reports(
                form_filter="INITIAL_11K",
                search_query="Savings Plan",
                company_filter="NIKE",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openfda_device_classification(
                device_class_filter="1",
                search_query="Dressing",
                implant_only=True,
                medical_specialty="SU",
                max_records=5,
            )
            await client.scrape_sec_pre14a_proxy_contests(
                form_filter="CONTESTED_PREC14A",
                search_query="activist",
                company_filter="PURE CYCLE",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_form3_initial_insiders(
                form_filter="INITIAL_3",
                search_query="Chief Executive Officer",
                company_filter="SIMMONS",
                role_filter="OFFICER",
                date_range="1d",
                max_records=5,
            )
            await client.fetch_treasury_mspd_debt_summary(
                security_type_filter="TOTAL",
                search_query="Total Marketable",
                start_date="2026-10-01",
                end_date="2026-11-30",
                sort_by="TOTAL_DESC",
                max_records=5,
            )
            await client.scrape_sec_sc14d9_takeover_defense(
                form_filter="AMENDED_14D9A",
                search_query="recommend",
                company_filter="DoubleDown",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_treasury_debt_to_penny(
                sort_by="TOTAL_DESC",
                start_date="2026-01-01",
                end_date="2026-12-15",
                min_total_trillions=35.5,
                max_records=5,
            )
            await client.fetch_defillama_chains_tvl(
                sort_by="NAME_ASC",
                search_query="Solana",
                min_tvl_usd=0.0,
                evm_only=False,
                max_records=5,
            )
            await client.search_openfda_device_pma(
                decision_code_filter="ALL",
                search_query="Medtronic",
                expedited_only=True,
                date_range="all",
                max_records=5,
            )
            await client.scrape_sec_sd_conflict_minerals(
                form_filter="INITIAL_SD",
                search_query="Rule 13p-1",
                company_filter="NEWP",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_10ka_restatements(
                date_range="30d",
                search_query="material weakness",
                company_filter="WSTN",
                include_html_summary=False,
                max_records=5,
            )
            await client.search_openfda_device_udi(
                mri_safety_filter="ALL",
                search_query="Zimmer",
                commercial_status_filter="ALL",
                rx_only=False,
                max_records=5,
            )
            await client.fetch_treasury_interest_expense(
                expense_group_filter="NONMARKETABLE",
                search_query="Savings Bonds",
                start_date="2025-01-01",
                end_date="2026-11-30",
                sort_by="EXPENSE_DESC",
                max_records=5,
            )
            await client.scrape_sec_424b3_merger_prospectuses(
                date_range="90d",
                search_query="merger",
                company_filter="SCNLF",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_6k_foreign_current_reports(
                form_filter="INITIAL_6K",
                search_query="dividend",
                company_filter="RACE",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_20f_foreign_annual_reports(
                form_filter="AMENDED_20FA",
                search_query="ADR",
                company_filter="MHUAF",
                date_range="3y",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_posam_effective_amendments(
                date_range="1y",
                search_query="warrants",
                company_filter="AYTU",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_424b4_final_prospectuses(
                date_range="90d",
                search_query="Nasdaq",
                company_filter="NXL",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_fwp_deal_prospectuses(
                date_range="30d",
                search_query="senior notes",
                company_filter="JPM",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_defillama_stablecoin_chains(
                sort_by="NAME_ASC",
                search_query="Tron",
                min_circulating_usd=0,
                max_records=5,
            )
            await client.scrape_sec_defm14a_merger_proxies(
                date_range="90d",
                search_query="fairness opinion",
                company_filter="CBNK",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_485bpos_etf_prospectuses(
                date_range="30d",
                search_query="iShares",
                company_filter="Invesco",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_treasury_mts_receipts(
                detail_only=False,
                search_query="Customs",
                start_date="2026-01-01",
                end_date="2026-11-30",
                sort_by="NET_RECEIPT_DESC",
                max_records=5,
            )
            await client.scrape_sec_s11_reit_registrations(
                form_filter="INITIAL_S11",
                search_query="mortgage",
                company_filter="JAN",
                date_range="3y",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_def14c_info_statements(
                date_range="1y",
                search_query="reverse stock split",
                company_filter="MEDS",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_f10_canadian_registrations(
                form_filter="INITIAL_F10",
                search_query="Toronto",
                company_filter="Torex",
                date_range="3y",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_24f2nt_fund_sales(
                form_filter="INITIAL_24F2NT",
                search_query="Treasury",
                issuer_filter="Capitol",
                date_range="1y",
                min_net_sales_usd=0,
                max_records=5,
            )
            await client.scrape_sec_x17a5_broker_dealers(
                form_filter="INITIAL_X17A5",
                search_query="Broker-dealer",
                broker_filter="ARC GROUP",
                date_range="90d",
                only_material_weakness=True,
                max_records=5,
            )
            await client.scrape_sec_1k_rega_annuals(
                form_filter="INITIAL_1K",
                search_query="real estate",
                issuer_filter="Circle of Wealth",
                date_range="3y",
                max_records=5,
            )
            await client.scrape_sec_10d_abs_distributions(
                form_filter="INITIAL_10D",
                search_query="Delinquency",
                trust_filter="Ally Auto",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_treasury_tips_cpi(
                security_term="5-Year",
                cusip_filter="91282CQP9",
                min_interest_rate_pct=0,
                include_matured=True,
                sort_by="REF_CPI_DESC",
                max_records=5,
            )
            await client.search_openfda_substance_unii(
                substance_class="ALL",
                search_query="3G6A5W338E",
                require_formula=False,
                max_records=5,
            )
            await client.scrape_sec_1u_rega_events(
                form_filter="INITIAL_1U",
                search_query="dividend",
                issuer_filter="1st stREIT",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_treasury_schedules_fed_debt(
                debt_holder_type="Intragovernmental Debt Holdings",
                search_query="Accrued Interest",
                lookback_months=12,
                min_principal_mil=0,
                max_records=5,
            )
            await client.fetch_defillama_stablecoin_prices(
                sort_by="VOLATILITY_DESC",
                search_query="tether",
                usd_peg_range_only=False,
                min_deviation_bps=0,
                max_records=5,
            )
            await client.scrape_sec_ma_municipal_advisors(
                form_filter="AMENDED_MAA",
                search_query="Public Finance",
                state_filter="TN",
                date_range="90d",
                max_records=5,
            )
            await client.scrape_sec_1z_rega_exits(
                form_filter="INITIAL_1Z",
                search_query="LLC",
                date_range="1y",
                min_net_proceeds_usd=0,
                max_records=5,
            )
            await client.scrape_sec_ta2_transfer_agents(
                form_filter="AMENDED_TA2A",
                search_query="Bancorp",
                date_range="3y",
                min_accounts=0,
                max_records=5,
            )
            await client.fetch_treasury_net_cost(
                sort_by="DATE_DESC",
                fiscal_year="2025",
                agency_filter="Defense",
                min_net_cost_bil_usd=0,
                exclude_restated=False,
                max_records=5,
            )
            await client.scrape_sec_497_fund_prospectuses(
                form_filter="FORM_497J",
                search_query="Treasury",
                trust_filter="Miller",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_cb_crossborder_deals(
                form_filter="INITIAL_CB",
                search_query="tender offer",
                company_filter="EHIME",
                date_range="1y",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_nyfed_soma_holdings(
                security_type="TIPS",
                cusip_filter="912810",
                min_par_value_bil=0,
                sort_by="MATURITY_ASC",
                max_records=5,
            )
            await client.fetch_nyfed_repo_operations(
                operation_type="Repo",
                min_accepted_bil_usd=0,
                only_positive_volume=False,
                max_records=5,
            )
            await client.scrape_sec_485apos_etf_launches(
                date_range="30d",
                search_query="Bitcoin",
                trust_filter="iShares",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_nyfed_primary_dealers(
                category="POSITIONING",
                search_query="TIPS",
                min_abs_value_mil=0,
                sort_by="VALUE_DESC",
                max_records=5,
            )
            await client.fetch_defillama_stablecoin_flows(
                chain="Ethereum",
                lookback_days=60,
                sort_by="ABS_FLOW_1D_DESC",
                max_records=5,
            )
            await client.scrape_sec_f3_foreign_shelves(
                form_filter="F3ASR_WKSI_ONLY",
                search_query="ADS",
                company_filter="WeShop",
                date_range="90d",
                include_html_summary=False,
                max_records=5,
            )
            await client.fetch_defillama_tvl_history(
                chain="Ethereum",
                lookback_days=60,
                sort_by="TVL_DESC",
                max_records=5,
            )
            await client.scrape_sec_s6_uit_trusts(
                form_filter="INITIAL_S6",
                search_query="Guggenheim",
                trust_filter="FT 135",
                date_range="30d",
                include_html_summary=False,
                max_records=5,
            )
            await client.scrape_sec_n54a_bdc_elections(form_filter='ALL_BDC', search_query='', fund_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_hyperliquid_perps_funding(sort_by='OPEN_INTEREST_USD_DESC', search_query='', min_open_interest_usd=0, min_leverage=1, exclude_delisted=True, max_records=5)
            await client.fetch_defillama_dex_aggregators(sort_by='VOLUME_24H_DESC', search_query='', chain_filter='', min_volume24h_usd=0, max_records=5)
            await client.fetch_treasury_gold_reserves(facility_filter='ALL', location_filter='', min_troy_ounces=0, sort_by='DATE_DESC', max_records=5)
            await client.fetch_treasury_balance_sheets(account_type='ALL', fiscal_year='', search_query='', exclude_restated=False, sort_by='DATE_DESC', max_records=5)
            await client.fetch_defillama_bridge_aggregators(sort_by='VOLUME_24H_DESC', search_query='', chain_filter='', min_volume24h_usd=0, max_records=5)
            await client.scrape_sec_n1a_fund_registrations(form_filter='ALL_N1A', search_query='', trust_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.scrape_sec_atsn_dark_pools(form_filter='ALL_ATSN', search_query='', venue_filter='', date_range='3y', max_records=5)
            await client.fetch_okx_perps_open_interest(quote_filter='ALL', search_query='', min_open_interest_usd=0, sort_by='OI_USD_DESC', max_records=5)
            await client.scrape_sec_n8a_investment_companies(form_filter='ALL_N8A', search_query='', fund_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_dydx_perps_markets(status_filter='ACTIVE', search_query='', min_volume24h_usd=0, sort_by='VOLUME_24H_DESC', max_records=5)
            await client.fetch_hyperliquid_spot_markets(sort_by='VOLUME_24H_DESC', search_query='', min_volume24h_usd=0, canonical_only=False, max_records=5)
            await client.fetch_openfda_historical_notices(max_records=5, search_query='', year='', doc_type='')
            await client.scrape_gitlab_oss_projects(order_by='star_count', search_query='', topic_filter='', min_stars=10, exclude_archived=True, max_records=5)
            await client.fetch_okx_spot_markets(quote_filter='ALL', search_query='', min_vol_quote24h=0, sort_by='VOL_CCY_24H_DESC', max_records=5)
            await client.fetch_treasury_sb_value(series_filter='ALL', issue_year='', redemption_period='', max_records=5)
            await client.scrape_sec_n4_variable_annuities(form_filter='ALL_N4', search_query='', insurer_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_fdic_branch_deposits(year='2026', state_filter='', bank_filter='', min_branch_deposits_mil_usd=0, sort_by='DEPOSITS_DESC', max_records=5)
            await client.fetch_fdic_bank_branches(max_records=5, state_filter='', bank_filter='', city_filter='', main_office_only=False)
            await client.fetch_fdic_bank_mergers(min_year=2020, state_filter='', institution_filter='', change_keyword='', max_records=5)
            await client.fetch_worldbank_development_projects(status_filter='ALL', search_query='', country_code='', min_commitment_usd=0, max_records=5)
            await client.scrape_sec_10qa_restatements(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_n6_variable_life(form_filter='ALL_N6', search_query='', insurer_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_nyfed_securities_lending(num_operations=5, cusip_filter='', accepted_only=False, sort_by='OP_DATE_DESC', max_records=5)
            await client.scrape_sec_15f12b_foreign_exits(form_filter='ALL_15F', search_query='', company_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mspd_cusips(security_class='ALL', cusip_filter='', min_outstanding_mil=0, sort_by='DATE_DESC', max_records=5)
            await client.fetch_fdic_bank_demographics(report_date='20250630', territory_filter='', cbsa_search='', min_offices=0, sort_by='OFFICES_DESC', max_records=5)
            await client.scrape_sec_posasr_shelf_amendments(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_defillama_lsd_staking(mechanism_type='ALL', search_query='', max_abs_peg_pct=100, sort_by='PEG_CLOSEST', max_records=5)
            await client.scrape_sec_abs15g_securitizations(date_range='90d', search_query='', issuer_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mspd_debt_limit(sort_by='DATE_DESC', category_filter='', start_date='', max_records=5)
            await client.scrape_sec_424b1_prospectuses(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_f8_f80_canadian_ma(form_filter='ALL_CANADIAN_MJDS', search_query='', company_filter='', date_range='5y', include_html_summary=True, max_records=5)
            await client.scrape_sec_13fnt_institutional_notices(date_range='90d', search_query='', manager_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_sf1_sf3_securitizations(form_filter='ALL_SF', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.scrape_sec_424b8_abs_prospectuses(form_filter='ALL_424B8_424H', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.scrape_sec_485bxt_etf_delays(date_range='90d', search_query='', fund_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mts_summary(exclude_header_rows=True, category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
            await client.fetch_epa_ghg_emissions_facilities(year=2023, state='', search_query='', naics_prefix='', max_records=5)
            await client.fetch_usgs_monitoring_locations(site_type_code='ALL', state_name='', search_query='', max_records=5)
            await client.scrape_sec_497vpi_annuity_prospectuses(form_filter='ALL_VPI_VPU', search_query='', insurer_filter='', date_range='90d', include_html_summary=True, max_records=5)
            await client.fetch_treasury_dts_cash_flows(transaction_type='ALL', category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
            await client.fetch_treasury_mspd_strips(sort_by='DATE_DESC', security_class_filter='', cusip_filter='', min_stripped_amt=0, max_records=5)
            await client.fetch_fdic_bank_industry_summary(year_filter=2025, charter_type='ALL', state_code='', state_name_query='', sort_by='YEAR_DESC', max_records=5)
            await client.scrape_sec_n23c_interval_funds(form_filter='ALL_N23C', search_query='', fund_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.scrape_sec_40app_exemptive_relief(form_filter='ALL_40APP', search_query='', applicant_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.fetch_treasury_dts_public_debt_ops(transaction_type='ALL', security_market='ALL', security_type_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
            await client.fetch_bis_central_bank_fx(frequency='D', currency_filter='', country_code='', last_n_observations=2, sort_by='DATE_DESC', max_records=5)
            await client.scrape_sec_pos462b_upsize_offerings(form_filter='ALL_462B', search_query='', company_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.scrape_sec_40_17f2_custody_audits(form_filter='ALL_CUSTODY_BOND', search_query='', fund_filter='', date_range='90d', include_html_summary=True, max_records=5)
            await client.fetch_nyfed_treasury_operations(num_auctions=5, cusip_filter='', accepted_only=False, sort_by='OP_DATE_DESC', max_records=5)
            await client.fetch_ecb_euro_yield_curve(maturity='ALL', last_n_observations=5, sort_by='DATE_DESC', max_records=5)
            await client.fetch_ecb_estr_benchmark(last_n_observations=30, min_rate_pct=-10, sort_by='DATE_DESC', max_records=5)
            await client.fetch_treasury_dts_tax_refunds(sort_by='DATE_DESC', refund_type_filter='', start_date='', max_records=5)
            await client.scrape_sec_mai_muni_reps(form_filter='ALL_MAI', search_query='', firm_filter='', date_range='90d', include_html_summary=True, max_records=5)
            await client.scrape_sec_n8b2_uit_registrations(date_range='5y', search_query='', sponsor_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_t3_trust_indentures(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_253g_rega_supplements(form_filter='ALL_253G', search_query='', issuer_filter='', date_range='1y', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mts_financing(exclude_header_rows=True, category_filter='', start_date='', sort_by='DATE_DESC', max_records=5)
            await client.scrape_sec_s3d_drip_plans(form_filter='ALL_S3D', search_query='', company_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.fetch_treasury_dts_tax_deposits(sort_by='DATE_DESC', deposit_type_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mspd_debt_held_public(sort_by='DATE_DESC', security_class_filter='', start_date='', max_records=5)
            await client.scrape_sec_form5_annual_insiders(form_filter='ALL_FORM5', search_query='', ticker_or_company='', date_range='90d', max_records=5)
            await client.scrape_sec_424b7_resale_prospectuses(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_dts_debt_limit(sort_by='DATE_DESC', category_filter='', start_date='', max_records=5)
            await client.fetch_treasury_dts_cash_investments(sort_by='DATE_DESC', transaction_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mts_budget_results(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.scrape_sec_delam_ipo_delays(date_range='3y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_18k_sovereign_debt(form_filter='ALL_18K', search_query='', sovereign_filter='', date_range='3y', include_html_summary=True, max_records=5)
            await client.scrape_sec_497ad_fund_ads(date_range='1y', search_query='', fund_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mts_receipts_outlays(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.scrape_sec_425_merger_communications(date_range='30d', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_mts_monthly_flow(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.fetch_treasury_savings_bonds_pcs(sort_by='DATE_DESC', series_filter='', type_filter='', start_date='', max_records=5)
            await client.scrape_sec_posex_exhibit_amendments(date_range='90d', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_aw_amendment_withdrawals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_title_xii_advances(sort_by='DATE_DESC', state_filter='', start_date='', max_records=5)
            await client.scrape_sec_497j_fund_certifications(date_range='30d', search_query='', trust_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_40_24b2_fund_literature(date_range='3y', search_query='', fund_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_slgs_muni_securities(sort_by='DATE_DESC', security_type_filter='', start_date='', max_records=5)
            await client.scrape_sec_ncsrs_semiannual_reports(date_range='90d', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_1sa_rega_semiannuals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_securities_redemptions(sort_by='DATE_DESC', security_type_filter='', security_class_filter='', start_date='', max_records=5)
            await client.scrape_sec_car_regcf_annuals(date_range='1y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.scrape_sec_ta1_transfer_agents(date_range='3y', search_query='', company_filter='', include_html_summary=True, max_records=5)
            await client.fetch_treasury_securities_sales_term(sort_by='DATE_DESC', security_class_filter='', term_filter='', start_date='', max_records=5)
            await client.fetch_treasury_dts_tax_transfers(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.fetch_treasury_savings_bonds_mud(sort_by='DATE_DESC', series_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mts_agency_borrowing(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mts_trust_investments(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mts_loan_financing(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)
            await client.fetch_treasury_mts_trust_fund_impact(sort_by='DATE_DESC', classification_filter='', start_date='', max_records=5)





    asyncio.run(_run())
    assert len(captured) == 274
    expected = [
        ("sec-form4-insider-trading", {"searchQuery": "10b5-1", "maxTransactions": 10}),
        ("eu-ted-public-tenders", {"countryCode": "FRA", "daysBack": 30}),
        ("nvd-cisa-kev-vuln-intel", {"cveId": "CVE-2026-131524", "includeEpss": True}),
        ("nih-reporter-biotech-grants", {"searchQuery": "mRNA", "smallBusinessOnly": True}),
        ("openfda-maude-device-events", {"manufacturerName": "Tandem Diabetes Care", "maxEvents": 5}),
        ("clinicaltrials-gov-biotech", {"searchTerm": "", "condition": "Obesity", "maxStudies": 5}),
        ("sec-xbrl-financial-facts", {"tickers": ["AAPL"], "concepts": [], "forms": ["10-K"], "maxFacts": 5}),
        ("usaspending-gov-contracts", {"searchQuery": "aerospace", "minAwardAmountUsd": 1_000_000, "maxAwards": 5}),
        ("cms-open-payments-pharma", {"payerName": "", "drugOrDeviceName": "ELIQUIS", "maxRecords": 5}),
        ("fdic-bank-financials", {"dataset": "institutions", "bankName": "JPMorgan Chase", "maxRecords": 5}),
        ("treasury-fiscal-debt", {"dataset": "avg_interest_rates", "securityFilter": "Treasury Bills", "maxRecords": 5}),
        ("openfda-fda-recalls-events", {"dataset": "device_events", "searchQuery": "pacemaker", "maxRecords": 5}),
        ("nih-reporter-biomed-grants", {"searchText": "mRNA", "orgState": "CA", "maxRecords": 5}),
        ("federal-register-regulations", {"documentType": "", "searchTerm": "PFAS", "maxRecords": 5}),
        ("gleif-corporate-lei-graph", {"fulltextQuery": "Alphabet", "resolveParents": False, "maxRecords": 5}),
        ("propublica-nonprofit-990", {"query": "climate", "stateCode": "DC", "maxRecords": 5}),
        ("europepmc-biomed-publications", {"searchQuery": "CRISPR", "pubYear": 2025, "maxRecords": 5}),
        ("sec-form-d-reg-d-offerings", {"dateRange": "30d", "stateFilter": "NY", "minOfferingUsd": 500000, "maxRecords": 5}),
        ("defillama-yields-tvl-intel", {"dataset": "protocols", "searchQuery": "lido", "minTvlUsd": 0, "maxRecords": 5}),
        ("cpsc-product-recalls", {"recallDateEnd": "2026-12-31", "manufacturer": "Samsung", "maxRecords": 5}),
        ("arxiv-ai-research-preprints", {"category": "", "searchQuery": "diffusion", "maxRecords": 5}),
        (
            "openfda-drugs-approvals-nda",
            {
                "applicationType": "BLA",
                "searchQuery": 'products.active_ingredients.name:"SEMAGLUTIDE"',
                "maxRecords": 5,
            },
        ),
        (
            "sec-s1-ipo-filings",
            {"formFilter": "424B4", "dateRange": "90d", "stateFilter": "NY", "maxRecords": 5},
        ),
        (
            "usgs-earthquakes-catastrophe",
            {
                "lookbackDays": 14,
                "minMagnitude": 6.0,
                "alertLevel": "",
                "tsunamiOnly": False,
                "orderBy": "time",
                "maxRecords": 5,
            },
        ),
        (
            "huggingface-models-spaces-intel",
            {
                "resourceType": "spaces",
                "searchQuery": "rag",
                "pipelineTag": "gradio",
                "sortBy": "trendingScore",
                "minLikes": 50,
                "maxRecords": 5,
            },
        ),
        (
            "osv-supply-chain-vuln-intel",
            {
                "packages": ["requests"],
                "ecosystem": "PyPI",
                "severityFilter": "CRITICAL",
                "maxRecords": 5,
            },
        ),
        (
            "openfda-faers-drug-events",
            {
                "searchQuery": 'patient.drug.medicinalproduct:"HUMIRA"',
                "countryCode": "GB",
                "seriousOnly": False,
                "maxRecords": 5,
            },
        ),
        (
            "npm-registry-maintainer-leads",
            {
                "searchQuery": "playwright",
                "minMonthlyDownloads": 1000,
                "requireEmail": True,
                "requireRepository": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-10k-10q-filings",
            {
                "formFilter": "10-Q",
                "dateRange": "90d",
                "stateFilter": "NY",
                "maxRecords": 5,
            },
        ),
        (
            "pubchem-pharma-compounds",
            {
                "compoundNames": [],
                "formulaQuery": "C9H8O4",
                "maxRecords": 5,
            },
        ),
        (
            "sec-13d-activist-holdings",
            {
                "formFilter": "ACTIVIST_INITIAL_ONLY",
                "dateRange": "30d",
                "minPercentOwnership": 5.0,
                "parseXmlDetails": False,
                "maxRecords": 5,
            },
        ),
        (
            "crates-io-rust-ecosystem",
            {
                "searchQuery": "serde",
                "sortBy": "recent-downloads",
                "minDownloads": 1000,
                "excludeYanked": False,
                "includeOwners": False,
                "maxRecords": 5,
            },
        ),
        (
            "ror-research-org-graph",
            {
                "orgType": "education",
                "countryCode": "GB",
                "searchQuery": "oxford",
                "statusFilter": "ALL",
                "maxRecords": 5,
            },
        ),
        (
            "sec-def14a-proxy-comp",
            {
                "formFilter": "DEFM14A_MERGER",
                "dateRange": "1y",
                "searchQuery": "merger",
                "stateFilter": "NY",
                "maxRecords": 5,
            },
        ),
        (
            "dockerhub-container-intel",
            {
                "searchQuery": "redis",
                "minPullCount": 0,
                "officialOnly": True,
                "automatedOnly": False,
                "enrichDetails": False,
                "maxRecords": 5,
            },
        ),
        (
            "nuget-dotnet-packages",
            {
                "searchQuery": "Newtonsoft.Json",
                "packageType": "Dependency",
                "includePrerelease": False,
                "minDownloads": 10000,
                "verifiedOnly": True,
                "vulnerableOnly": False,
                "maxRecords": 5,
            },
        ),
        (
            "nhtsa-vehicle-recalls",
            {
                "dataType": "BOTH",
                "makes": ["FORD"],
                "models": [],
                "modelYears": [2023],
                "maxRecords": 5,
            },
        ),
        (
            "wikimedia-brand-attention",
            {
                "mode": "TOP_TRENDING",
                "articles": [],
                "project": "en.wikipedia",
                "lookbackDays": 7,
                "maxRecords": 5,
            },
        ),
        (
            "rubygems-maintainer-leads",
            {
                "searchQuery": "stripe",
                "minDownloads": 1000,
                "includeOwners": False,
                "requireSourceRepo": False,
                "maxRecords": 5,
            },
        ),
        (
            "pypistats-python-downloads",
            {
                "packages": ["httpx"],
                "minMonthlyDownloads": 0,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-protocols-tvl",
            {
                "sortBy": "CHANGE_7D_DESC",
                "category": "CEX",
                "chain": "Bitcoin",
                "minTvlUsd": 1000000,
                "maxRecords": 5,
            },
        ),
        (
            "nasa-eonet-natural-hazards",
            {
                "status": "open",
                "category": "wildfires",
                "days": 30,
                "searchQuery": "Wildfire",
                "maxRecords": 5,
            },
        ),
        (
            "dexscreener-token-pools",
            {
                "mode": "BOOSTED_TOP",
                "chainFilter": "solana",
                "minLiquidityUsd": 5000,
                "minVolume24hUsd": 10000,
                "maxRecords": 5,
            },
        ),
        (
            "imf-weo-macro-forecasts",
            {
                "indicatorCode": "PCPIPCH",
                "countryCodes": ["DEU", "JPN"],
                "startYear": 2025,
                "endYear": 2028,
                "includeAggregates": True,
                "maxRecords": 5,
            },
        ),
        (
            "hackernews-yc-hiring-launches",
            {
                "mode": "SHOW_HN",
                "searchQuery": "AI",
                "remoteOnly": False,
                "minPoints": 10,
                "maxRecords": 5,
            },
        ),
        (
            "sec-form-c-crowdfunding",
            {
                "formFilter": "ALL_CROWDFUNDING",
                "dateRange": "90d",
                "searchQuery": "robotics",
                "stateFilter": "NY",
                "parseXmlDetails": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-device-510k",
            {
                "searchQuery": 'device_name:"MRI" AND decision_code:SESE',
                "advisoryCommittee": "RA",
                "countryCode": "CN",
                "maxRecords": 5,
            },
        ),
        (
            "geckoterminal-dex-pools",
            {
                "mode": "NEW_POOLS",
                "network": "eth",
                "minLiquidityUsd": 1000,
                "minVolume24hUsd": 0,
                "maxRecords": 5,
            },
        ),
        (
            "kraken-spot-markets",
            {
                "quoteCurrency": "EUR",
                "searchQuery": "ETH",
                "onlineOnly": False,
                "sortBy": "VOLUME_24H_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "orcid-research-scholars",
            {
                "searchQuery": "protein folding",
                "affiliationFilter": "Oxford",
                "requireAffiliation": False,
                "maxRecords": 5,
            },
        ),
        (
            "zenodo-open-research",
            {
                "searchQuery": "genomics dataset",
                "resourceType": "software",
                "accessRight": "ALL",
                "sortBy": "mostrecent",
                "minDownloads": 10,
                "maxRecords": 5,
            },
        ),
        (
            "deps-dev-openssf-intel",
            {
                "ecosystem": "NPM",
                "packages": ["@actions/core"],
                "includeDependencies": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-food-enforcement",
            {
                "classification": "Class II",
                "status": "Completed",
                "searchQuery": "salmonella",
                "stateFilter": "NY",
                "maxRecords": 5,
            },
        ),
        (
            "nws-active-weather-alerts",
            {
                "severity": "ALL",
                "certainty": "Observed",
                "stateCode": "TX",
                "eventFilter": "Flood",
                "maxRecords": 5,
            },
        ),
        (
            "coinbase-spot-market",
            {
                "quoteCurrency": "USDC",
                "searchQuery": "ETH",
                "activeOnly": False,
                "minVolume30dUsd": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "aviationweather-metar-ops",
            {
                "airportCodes": [],
                "bbox": "24,-125,50,-66",
                "flightCategoryFilter": "IFR_OR_WORSE",
                "hoursBack": 6,
                "maxRecords": 5,
            },
        ),
        (
            "sec-form-144-insider-sales",
            {
                "formFilter": "INITIAL_144_ONLY",
                "searchQuery": "TATT",
                "dateRange": "7d",
                "stateFilter": "NY",
                "minMarketValueUsd": 0.0,
                "parseXmlDetails": False,
                "maxRecords": 5,
            },
        ),
        (
            "frankfurter-ecb-fx-rates",
            {
                "baseCurrency": "EUR",
                "targetCurrencies": [],
                "lookbackDays": 90,
                "sortBy": "CHANGE_ABS_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "apple-podcasts-top-charts",
            {
                "country": "gb",
                "genreFilter": "Technology",
                "enrichFeeds": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-reg-a-offerings",
            {
                "dateRange": "30d",
                "searchQuery": "software",
                "includeAmendments": False,
                "tierFilter": "Tier1",
                "minAggregateOfferingUsd": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "nyfed-reference-rates",
            {
                "rateType": "ALL",
                "lookbackDays": 7,
                "maxRecords": 5,
            },
        ),
        (
            "kraken-futures-funding",
            {
                "contractTag": "ALL",
                "quoteFilter": "",
                "excludeSuspended": False,
                "minVolumeQuoteUsd": 0.0,
                "sortBy": "ABS_FUNDING_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-nport-fund-holdings",
            {
                "dateRange": "90d",
                "searchQuery": "BlackRock",
                "includeAmendments": False,
                "maxHoldingsPerFund": 10,
                "minHoldingValueUsd": 0.0,
                "assetCategoryFilter": "DBT",
                "maxRecords": 5,
            },
        ),
        (
            "deribit-crypto-options-iv",
            {
                "currency": "ETH",
                "optionType": "PUT",
                "minOpenInterest": 0.0,
                "sortBy": "MARK_IV_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "packagist-php-packages",
            {
                "searchQuery": "symfony",
                "packageType": "symfony-bundle",
                "minDownloads": 1000,
                "includeDetails": False,
                "excludeAbandoned": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-ndc-directory",
            {
                "productType": "HUMAN OTC DRUG",
                "searchQuery": "Ibuprofen",
                "labelerName": "",
                "finishedOnly": False,
                "sortBy": "DEFAULT",
                "maxRecords": 5,
            },
        ),
        (
            "openfda-animal-vet-events",
            {
                "species": "Cat",
                "searchQuery": "Vomiting",
                "seriousOnly": False,
                "dateRange": "5y",
                "maxRecords": 5,
            },
        ),
        (
            "homebrew-cli-analytics",
            {
                "packageKind": "CASK_INSTALL",
                "window": "90d",
                "searchQuery": "docker",
                "minInstalls": 1000,
                "includeMetadata": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-n-cen-fund-census",
            {
                "dateRange": "30d",
                "searchQuery": "Fidelity",
                "includeAmendments": False,
                "maxSeriesPerFiling": 5,
                "minTotalSeries": 0,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-debt-auctions",
            {
                "securityType": "Note",
                "cusip": "",
                "lookbackDays": 90,
                "minBidToCover": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "epa-tri-facilities",
            {
                "stateAbbr": "ALL",
                "searchQuery": "SHELL",
                "excludeClosed": False,
                "maxRecords": 5,
            },
        ),
        (
            "fdic-bank-failures",
            {
                "minFailYear": 2000,
                "state": "IN",
                "searchQuery": "UNITED FIDELITY",
                "maxRecords": 5,
            },
        ),
        (
            "sec-nt-late-filings",
            {
                "formFilter": "ALL_NT",
                "searchQuery": "going concern",
                "dateRange": "90d",
                "includeNarrative": False,
                "maxRecords": 5,
            },
        ),
        (
            "hex-elixir-packages",
            {
                "sortBy": "TOTAL_DOWNLOADS",
                "searchQuery": "jason",
                "minTotalDownloads": 0,
                "excludeRetired": False,
                "maxRecords": 5,
            },
        ),
        (
            "polymarket-prediction-markets",
            {
                "marketStatus": "ALL",
                "sortBy": "LIQUIDITY_DESC",
                "searchQuery": "Bitcoin",
                "minVolumeUsd": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "kalshi-prediction-markets",
            {
                "status": "ALL",
                "searchQuery": "",
                "eventTicker": "",
                "excludeParlays": False,
                "minVolumeContracts": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-25-nse-delistings",
            {
                "formFilter": "ALL_25",
                "exchangeFilter": "NYSE",
                "searchQuery": "UBS",
                "dateRange": "90d",
                "maxRecords": 5,
            },
        ),
        (
            "openfda-drug-enforcement",
            {
                "classification": "Class I",
                "status": "ALL",
                "searchQuery": "sildenafil",
                "state": "FL",
                "sortBy": "INITIATION_DATE_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "treasury-tga-liquidity",
            {
                "accountFilter": "DEPOSITS_WITHDRAWALS",
                "lookbackDays": 30,
                "maxRecords": 5,
            },
        ),
        (
            "sec-s3-shelf-registrations",
            {
                "formFilter": "S3ASR_WKSI_ONLY",
                "searchQuery": "Therapeutics",
                "sicCode": "283",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-device-recalls",
            {
                "recallStatus": "Ongoing",
                "searchQuery": "GE Healthcare",
                "productCode": "LLZ",
                "state": "IL",
                "sortBy": "INITIATED_DATE_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "openfda-food-adverse-events",
            {
                "outcomeFilter": "Death",
                "searchQuery": "PRESERVISION",
                "industryName": "Vit/Min/Prot/Unconv Diet(Human/Animal)",
                "dateRange": "5y",
                "sortBy": "DEFAULT",
                "maxRecords": 5,
            },
        ),
        (
            "sec-form-15-deregistrations",
            {
                "formFilter": "ALL_15",
                "searchQuery": "AES CORP",
                "dateRange": "30d",
                "excludeAbsTrusts": False,
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "nhtsa-safety-complaints",
            {
                "make": "FORD",
                "model": "F-150",
                "modelYear": 2022,
                "componentFilter": "BRAKES",
                "crashOnly": False,
                "fireOnly": True,
                "minInjuries": 1,
                "maxRecords": 5,
            },
        ),
        (
            "uniprot-biotech-proteins",
            {
                "organismId": 10090,
                "searchQuery": "kinase",
                "reviewedOnly": False,
                "minAnnotationScore": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-rw-withdrawn-offerings",
            {
                "formFilter": "AW_ONLY",
                "searchQuery": "Direxion",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-tender-offers-mna",
            {
                "formFilter": "GOING_PRIVATE_13E3",
                "searchQuery": "IHS",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-drug-labels",
            {
                "sortBy": "DEFAULT",
                "searchQuery": "AGGRASTAT",
                "boxedWarningOnly": False,
                "route": "ORAL",
                "maxRecords": 5,
            },
        ),
        (
            "treasury-rates-of-exchange",
            {
                "lookbackDays": 180,
                "country": "Japan",
                "currency": "Yen",
                "maxRecords": 5,
            },
        ),
        (
            "noaa-coops-marine-tides",
            {
                "includeLatestWaterLevel": False,
                "state": "NY",
                "searchQuery": "8518750",
                "greatLakesOnly": True,
                "maxRecords": 5,
            },
        ),
        (
            "sec-ncsr-fund-reports",
            {
                "formFilter": "SEMIANNUAL_NCSRS",
                "searchQuery": "Vanguard",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openlibrary-books-catalog",
            {
                "searchQuery": "machine learning",
                "sortBy": "NEWEST",
                "language": "ger",
                "minEditions": 1,
                "maxRecords": 5,
            },
        ),
        (
            "sec-f1-foreign-ipo",
            {
                "formFilter": "ALL_F1_F3",
                "searchQuery": "Biodexa",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-424b5-equity-offerings",
            {
                "formFilter": "424B5_424B3",
                "searchQuery": "SEALSQ",
                "sicCode": "2834",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "datacite-research-dois",
            {
                "resourceType": "software",
                "searchQuery": "LLM benchmark",
                "sortBy": "RELEVANCE",
                "hasFundersOnly": False,
                "maxRecords": 5,
            },
        ),
        (
            "mempool-bitcoin-network",
            {
                "datasetMode": "MINING_POOLS",
                "poolWindow": "3m",
                "searchQuery": "Foundry",
                "maxRecords": 5,
            },
        ),
        (
            "sec-424b2-structured-notes",
            {
                "dateRange": "30d",
                "searchQuery": "JPMorgan",
                "issuerFilter": "JPMORGAN",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "ietf-rfc-standards",
            {
                "maxRecords": 5,
                "searchQuery": "9110",
                "minPages": 0,
            },
        ),
        (
            "sec-s4-merger-registrations",
            {
                "formFilter": "FOREIGN_F4",
                "searchQuery": "business combination",
                "companyFilter": "",
                "dateRange": "1y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-stablecoins-liquidity",
            {
                "pegType": "peggedEUR",
                "pegMechanism": "ALL",
                "searchQuery": "EURC",
                "minCirculatingSupply": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-avg-interest-rates",
            {
                "securityTypeFilter": "ALL",
                "securityDescFilter": "TIPS",
                "startDate": "2025-01-01",
                "endDate": "2026-11-30",
                "sortBy": "RATE_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-10-12b-corporate-spinoffs",
            {
                "formFilter": "ALL_FORM10",
                "searchQuery": "separation",
                "companyFilter": "Axiom",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-drug-shortages",
            {
                "statusFilter": "Discontinued",
                "updateTypeFilter": "Revised",
                "searchQuery": "Sanofi",
                "therapeuticCategory": "Oncology",
                "maxRecords": 5,
            },
        ),
        (
            "github-security-advisories",
            {
                "advisoryType": "malware",
                "severity": "high",
                "ecosystem": "npm",
                "searchQuery": "vite",
                "minEpssScore": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-n-px-proxy-votes",
            {
                "formFilter": "AMENDED_N_PX_A",
                "searchQuery": "Vanguard",
                "managerFilter": "CenterStar",
                "dateRange": "90d",
                "includeDocumentSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-cosmetic-events",
            {
                "outcomeFilter": "Death",
                "searchQuery": "Shampoo",
                "productRoleFilter": "ALL",
                "dateRange": "1y",
                "maxRecords": 5,
            },
        ),
        (
            "worldbank-macro-indicators",
            {
                "indicatorPreset": "CUSTOM",
                "customIndicatorCode": "SP.POP.TOTL",
                "countryCodes": "USA;JPN",
                "startYear": 2022,
                "endYear": 2025,
                "dropNullValues": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-n-mfp-money-market",
            {
                "formFilter": "ALL_NMFP",
                "searchQuery": "Fidelity",
                "seriesFilter": "Franklin",
                "dateRange": "30d",
                "parseXmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-protocol-incidents",
            {
                "sortBy": "LOSS_DESC",
                "searchQuery": "Bridge",
                "classificationFilter": "Bridge",
                "chainFilter": "Solana",
                "bridgeOnly": True,
                "minLossUsd": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-tobacco-problems",
            {
                "nonuserAffectedFilter": "Yes",
                "searchQuery": "burn",
                "productKeyword": "Cigarette",
                "minHealthProblems": 0,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-daily-yield-curve",
            {
                "year": 0,
                "startDate": "2026-12-10",
                "endDate": "2026-12-16",
                "sortBy": "DATE_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "defillama-dex-volumes",
            {
                "sortBy": "VOLUME_7D_DESC",
                "searchQuery": "Aero",
                "chainFilter": "Base",
                "categoryFilter": "",
                "minVolume24h": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-abs-ee-securitizations",
            {
                "formFilter": "AMENDED_ABS_EE_A",
                "searchQuery": "Ford",
                "trustFilter": "Ford",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-n-2-closed-end-funds",
            {
                "formFilter": "INITIAL_N2",
                "searchQuery": "private credit",
                "fundFilter": "UNIC",
                "dateRange": "1y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "noaa-space-weather-alerts",
            {
                "alertKindFilter": "ALERT",
                "scaleCategory": "ALL",
                "searchQuery": "K-index",
                "maxRecords": 5,
            },
        ),
        (
            "cran-r-packages-analytics",
            {
                "period": "last-month",
                "searchQuery": "rlang, jsonlite",
                "minDownloads": 0,
                "maxRecords": 5,
            },
        ),
        (
            "fed-h15-interest-rates",
            {
                "sortBy": "DATE_ASC",
                "skipHolidayRows": False,
                "startDate": "2026-11-17",
                "endDate": "2026-12-15",
                "maxRecords": 5,
            },
        ),
        (
            "sec-f6-adr-depositary-receipts",
            {
                "formFilter": "F6EF_IMMEDIATE",
                "searchQuery": "ADR",
                "bankOrIssuerFilter": "Citibank",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "reactome-biotech-diseases",
            {
                "datasetMode": "HUMAN_TOP_PATHWAYS",
                "searchQuery": "Autophagy",
                "requireDefinition": False,
                "speciesId": "9606",
                "maxRecords": 5,
            },
        ),
        (
            "defillama-fees-revenue",
            {
                "sortBy": "REVENUE_30D_DESC",
                "searchQuery": "Uniswap",
                "chainFilter": "Base",
                "categoryFilter": "Dexs",
                "minFees24h": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-497k-fund-prospectuses",
            {
                "dateRange": "30d",
                "searchQuery": "BlackRock",
                "trustFilter": "MFS",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "noaa-ndbc-marine-buoys",
            {
                "sortBy": "STATION_ASC",
                "stationFilter": "460",
                "minWaveHeightMeters": 0.0,
                "minWindSpeedMps": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "usgs-water-streamflow",
            {
                "stateCode": "TX",
                "parameterType": "GAGE_HEIGHT_FT",
                "searchQuery": "1142",
                "minValue": 0.0,
                "sortBy": "SITE_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "treasury-mts-outlays",
            {
                "dataTypeFilter": "TOTAL_T",
                "classificationFilter": "Defense",
                "startDate": "2025-01-01",
                "endDate": "2026-11-30",
                "sortBy": "DATE_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "defillama-options-volumes",
            {
                "sortBy": "VOLUME_24H_DESC",
                "searchQuery": "Paradex",
                "chainFilter": "Base",
                "minVolume30d": 0.0,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-buybacks-operations",
            {
                "operationTypeFilter": "Liquidity Support",
                "securityTypeFilter": "TIPS",
                "maturityFilter": "5Y to 7Y",
                "startDate": "2024-05-01",
                "endDate": "2026-12-31",
                "sortBy": "DATE_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-n8f-fund-liquidations",
            {
                "formFilter": "INITIAL_N_8F",
                "searchQuery": "Merger",
                "fundFilter": "Trust",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-40f-canadian-filings",
            {
                "formFilter": "AMENDED_40F_A",
                "searchQuery": "mining",
                "companyFilter": "BANK OF NOVA SCOTIA",
                "dateRange": "3y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-8a12b-exchange-listings",
            {
                "formFilter": "INITIAL_8A12B",
                "searchQuery": "Cboe",
                "companyFilter": "Tidal",
                "dateRange": "7d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-n14-fund-mergers",
            {
                "formFilter": "INITIAL_N14",
                "searchQuery": "ETF",
                "trustFilter": "Touchstone",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-historical-debt",
            {
                "startYear": 1990,
                "endYear": 2025,
                "sortBy": "DATE_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-s8-employee-equity-plans",
            {
                "formFilter": "POST_EFF_POS",
                "searchQuery": "Omnibus",
                "companyFilter": "AYTU",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "aviationweather-sigmet-hazards",
            {
                "feedMode": "INTERNATIONAL_SIGMET",
                "hazardFilter": "TURB",
                "icaoFilter": "EGRR",
                "maxRecords": 5,
            },
        ),
        (
            "sec-11k-benefit-plan-reports",
            {
                "formFilter": "INITIAL_11K",
                "searchQuery": "Savings Plan",
                "companyFilter": "NIKE",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-device-classification",
            {
                "deviceClassFilter": "1",
                "searchQuery": "Dressing",
                "implantOnly": True,
                "medicalSpecialty": "SU",
                "maxRecords": 5,
            },
        ),
        (
            "sec-pre14a-proxy-contests",
            {
                "formFilter": "CONTESTED_PREC14A",
                "searchQuery": "activist",
                "companyFilter": "PURE CYCLE",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-form3-initial-insiders",
            {
                "formFilter": "INITIAL_3",
                "searchQuery": "Chief Executive Officer",
                "companyFilter": "SIMMONS",
                "roleFilter": "OFFICER",
                "dateRange": "1d",
                "maxRecords": 5,
            },
        ),
        (
            "treasury-mspd-debt-summary",
            {
                "securityTypeFilter": "TOTAL",
                "searchQuery": "Total Marketable",
                "startDate": "2026-10-01",
                "endDate": "2026-11-30",
                "sortBy": "TOTAL_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-sc14d9-takeover-defense",
            {
                "formFilter": "AMENDED_14D9A",
                "searchQuery": "recommend",
                "companyFilter": "DoubleDown",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-debt-to-penny",
            {
                "sortBy": "TOTAL_DESC",
                "startDate": "2026-01-01",
                "endDate": "2026-12-15",
                "minTotalTrillions": 35.5,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-chains-tvl",
            {
                "sortBy": "NAME_ASC",
                "searchQuery": "Solana",
                "minTvlUsd": 0.0,
                "evmOnly": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-device-pma",
            {
                "decisionCodeFilter": "ALL",
                "searchQuery": "Medtronic",
                "expeditedOnly": True,
                "dateRange": "all",
                "maxRecords": 5,
            },
        ),
        (
            "sec-sd-conflict-minerals",
            {
                "formFilter": "INITIAL_SD",
                "searchQuery": "Rule 13p-1",
                "companyFilter": "NEWP",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-10ka-restatements",
            {
                "dateRange": "30d",
                "searchQuery": "material weakness",
                "companyFilter": "WSTN",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "openfda-device-udi",
            {
                "mriSafetyFilter": "ALL",
                "searchQuery": "Zimmer",
                "commercialStatusFilter": "ALL",
                "rxOnly": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-interest-expense",
            {
                "expenseGroupFilter": "NONMARKETABLE",
                "searchQuery": "Savings Bonds",
                "startDate": "2025-01-01",
                "endDate": "2026-11-30",
                "sortBy": "EXPENSE_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-424b3-merger-prospectuses",
            {
                "dateRange": "90d",
                "searchQuery": "merger",
                "companyFilter": "SCNLF",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-6k-foreign-current-reports",
            {
                "formFilter": "INITIAL_6K",
                "searchQuery": "dividend",
                "companyFilter": "RACE",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-20f-foreign-annual-reports",
            {
                "formFilter": "AMENDED_20FA",
                "searchQuery": "ADR",
                "companyFilter": "MHUAF",
                "dateRange": "3y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-posam-effective-amendments",
            {
                "dateRange": "1y",
                "searchQuery": "warrants",
                "companyFilter": "AYTU",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-424b4-final-prospectuses",
            {
                "dateRange": "90d",
                "searchQuery": "Nasdaq",
                "companyFilter": "NXL",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-fwp-deal-prospectuses",
            {
                "dateRange": "30d",
                "searchQuery": "senior notes",
                "companyFilter": "JPM",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-stablecoin-chains",
            {
                "sortBy": "NAME_ASC",
                "searchQuery": "Tron",
                "minCirculatingUsd": 0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-defm14a-merger-proxies",
            {
                "dateRange": "90d",
                "searchQuery": "fairness opinion",
                "companyFilter": "CBNK",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-485bpos-etf-prospectuses",
            {
                "dateRange": "30d",
                "searchQuery": "iShares",
                "companyFilter": "Invesco",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-mts-receipts",
            {
                "detailOnly": False,
                "searchQuery": "Customs",
                "startDate": "2026-01-01",
                "endDate": "2026-11-30",
                "sortBy": "NET_RECEIPT_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-s11-reit-registrations",
            {
                "formFilter": "INITIAL_S11",
                "searchQuery": "mortgage",
                "companyFilter": "JAN",
                "dateRange": "3y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-def14c-info-statements",
            {
                "dateRange": "1y",
                "searchQuery": "reverse stock split",
                "companyFilter": "MEDS",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-f10-canadian-registrations",
            {
                "formFilter": "INITIAL_F10",
                "searchQuery": "Toronto",
                "companyFilter": "Torex",
                "dateRange": "3y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-24f2nt-fund-sales",
            {
                "formFilter": "INITIAL_24F2NT",
                "searchQuery": "Treasury",
                "issuerFilter": "Capitol",
                "dateRange": "1y",
                "minNetSalesUsd": 0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-x17a5-broker-dealers",
            {
                "formFilter": "INITIAL_X17A5",
                "searchQuery": "Broker-dealer",
                "brokerFilter": "ARC GROUP",
                "dateRange": "90d",
                "onlyMaterialWeakness": True,
                "maxRecords": 5,
            },
        ),
        (
            "sec-1k-rega-annuals",
            {
                "formFilter": "INITIAL_1K",
                "searchQuery": "real estate",
                "issuerFilter": "Circle of Wealth",
                "dateRange": "3y",
                "maxRecords": 5,
            },
        ),
        (
            "sec-10d-abs-distributions",
            {
                "formFilter": "INITIAL_10D",
                "searchQuery": "Delinquency",
                "trustFilter": "Ally Auto",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-tips-cpi",
            {
                "securityTerm": "5-Year",
                "cusipFilter": "91282CQP9",
                "minInterestRatePct": 0,
                "includeMatured": True,
                "sortBy": "REF_CPI_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "openfda-substance-unii",
            {
                "substanceClass": "ALL",
                "searchQuery": "3G6A5W338E",
                "requireFormula": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-1u-rega-events",
            {
                "formFilter": "INITIAL_1U",
                "searchQuery": "dividend",
                "issuerFilter": "1st stREIT",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-schedules-fed-debt",
            {
                "debtHolderType": "Intragovernmental Debt Holdings",
                "searchQuery": "Accrued Interest",
                "lookbackMonths": 12,
                "minPrincipalMil": 0,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-stablecoin-prices",
            {
                "sortBy": "VOLATILITY_DESC",
                "searchQuery": "tether",
                "usdPegRangeOnly": False,
                "minDeviationBps": 0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-ma-municipal-advisors",
            {
                "formFilter": "AMENDED_MAA",
                "searchQuery": "Public Finance",
                "stateFilter": "TN",
                "dateRange": "90d",
                "maxRecords": 5,
            },
        ),
        (
            "sec-1z-rega-exits",
            {
                "formFilter": "INITIAL_1Z",
                "searchQuery": "LLC",
                "dateRange": "1y",
                "minNetProceedsUsd": 0,
                "maxRecords": 5,
            },
        ),
        (
            "sec-ta2-transfer-agents",
            {
                "formFilter": "AMENDED_TA2A",
                "searchQuery": "Bancorp",
                "dateRange": "3y",
                "minAccounts": 0,
                "maxRecords": 5,
            },
        ),
        (
            "treasury-net-cost",
            {
                "sortBy": "DATE_DESC",
                "fiscalYear": "2025",
                "agencyFilter": "Defense",
                "minNetCostBilUsd": 0,
                "excludeRestated": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-497-fund-prospectuses",
            {
                "formFilter": "FORM_497J",
                "searchQuery": "Treasury",
                "trustFilter": "Miller",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-cb-crossborder-deals",
            {
                "formFilter": "INITIAL_CB",
                "searchQuery": "tender offer",
                "companyFilter": "EHIME",
                "dateRange": "1y",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "nyfed-soma-holdings",
            {
                "securityType": "TIPS",
                "cusipFilter": "912810",
                "minParValueBil": 0,
                "sortBy": "MATURITY_ASC",
                "maxRecords": 5,
            },
        ),
        (
            "nyfed-repo-operations",
            {
                "operationType": "Repo",
                "minAcceptedBilUsd": 0,
                "onlyPositiveVolume": False,
                "maxRecords": 5,
            },
        ),
        (
            "sec-485apos-etf-launches",
            {
                "dateRange": "30d",
                "searchQuery": "Bitcoin",
                "trustFilter": "iShares",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "nyfed-primary-dealers",
            {
                "category": "POSITIONING",
                "searchQuery": "TIPS",
                "minAbsValueMil": 0,
                "sortBy": "VALUE_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "defillama-stablecoin-flows",
            {
                "chain": "Ethereum",
                "lookbackDays": 60,
                "sortBy": "ABS_FLOW_1D_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-f3-foreign-shelves",
            {
                "formFilter": "F3ASR_WKSI_ONLY",
                "searchQuery": "ADS",
                "companyFilter": "WeShop",
                "dateRange": "90d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        (
            "defillama-tvl-history",
            {
                "chain": "Ethereum",
                "lookbackDays": 60,
                "sortBy": "TVL_DESC",
                "maxRecords": 5,
            },
        ),
        (
            "sec-s6-uit-trusts",
            {
                "formFilter": "INITIAL_S6",
                "searchQuery": "Guggenheim",
                "trustFilter": "FT 135",
                "dateRange": "30d",
                "includeHtmlSummary": False,
                "maxRecords": 5,
            },
        ),
        ('sec-n54a-bdc-elections', {'formFilter': 'ALL_BDC', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('hyperliquid-perps-funding', {'sortBy': 'OPEN_INTEREST_USD_DESC', 'searchQuery': '', 'minOpenInterestUsd': 0, 'minLeverage': 1, 'excludeDelisted': True, 'maxRecords': 5}),
        ('defillama-dex-aggregators', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 5}),
        ('treasury-gold-reserves', {'facilityFilter': 'ALL', 'locationFilter': '', 'minTroyOunces': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-balance-sheets', {'accountType': 'ALL', 'fiscalYear': '', 'searchQuery': '', 'excludeRestated': False, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('defillama-bridge-aggregators', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'chainFilter': '', 'minVolume24hUsd': 0, 'maxRecords': 5}),
        ('sec-n1a-fund-registrations', {'formFilter': 'ALL_N1A', 'searchQuery': '', 'trustFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-atsn-dark-pools', {'formFilter': 'ALL_ATSN', 'searchQuery': '', 'venueFilter': '', 'dateRange': '3y', 'maxRecords': 5}),
        ('okx-perps-open-interest', {'quoteFilter': 'ALL', 'searchQuery': '', 'minOpenInterestUsd': 0, 'sortBy': 'OI_USD_DESC', 'maxRecords': 5}),
        ('sec-n8a-investment-companies', {'formFilter': 'ALL_N8A', 'searchQuery': '', 'fundFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('dydx-perps-markets', {'statusFilter': 'ACTIVE', 'searchQuery': '', 'minVolume24hUsd': 0, 'sortBy': 'VOLUME_24H_DESC', 'maxRecords': 5}),
        ('hyperliquid-spot-markets', {'sortBy': 'VOLUME_24H_DESC', 'searchQuery': '', 'minVolume24hUsd': 0, 'canonicalOnly': False, 'maxRecords': 5}),
        ('openfda-historical-notices', {'maxRecords': 5, 'searchQuery': '', 'year': '', 'docType': ''}),
        ('gitlab-oss-projects', {'orderBy': 'star_count', 'searchQuery': '', 'topicFilter': '', 'minStars': 10, 'excludeArchived': True, 'maxRecords': 5}),
        ('okx-spot-markets', {'quoteFilter': 'ALL', 'searchQuery': '', 'minVolQuote24h': 0, 'sortBy': 'VOL_CCY_24H_DESC', 'maxRecords': 5}),
        ('treasury-sb-value', {'seriesFilter': 'ALL', 'issueYear': '', 'redemptionPeriod': '', 'maxRecords': 5}),
        ('sec-n4-variable-annuities', {'formFilter': 'ALL_N4', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('fdic-branch-deposits', {'year': '2026', 'stateFilter': '', 'bankFilter': '', 'minBranchDepositsMilUsd': 0, 'sortBy': 'DEPOSITS_DESC', 'maxRecords': 5}),
        ('fdic-bank-branches', {'maxRecords': 5, 'stateFilter': '', 'bankFilter': '', 'cityFilter': '', 'mainOfficeOnly': False}),
        ('fdic-bank-mergers', {'minYear': 2020, 'stateFilter': '', 'institutionFilter': '', 'changeKeyword': '', 'maxRecords': 5}),
        ('worldbank-development-projects', {'statusFilter': 'ALL', 'searchQuery': '', 'countryCode': '', 'minCommitmentUsd': 0, 'maxRecords': 5}),
        ('sec-10qa-restatements', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-n6-variable-life', {'formFilter': 'ALL_N6', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('nyfed-securities-lending', {'numOperations': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 5}),
        ('sec-15f12b-foreign-exits', {'formFilter': 'ALL_15F', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mspd-cusips', {'securityClass': 'ALL', 'cusipFilter': '', 'minOutstandingMil': 0, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('fdic-bank-demographics', {'reportDate': '20250630', 'territoryFilter': '', 'cbsaSearch': '', 'minOffices': 0, 'sortBy': 'OFFICES_DESC', 'maxRecords': 5}),
        ('sec-posasr-shelf-amendments', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('defillama-lsd-staking', {'mechanismType': 'ALL', 'searchQuery': '', 'maxAbsPegPct': 100, 'sortBy': 'PEG_CLOSEST', 'maxRecords': 5}),
        ('sec-abs15g-securitizations', {'dateRange': '90d', 'searchQuery': '', 'issuerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mspd-debt-limit', {'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-424b1-prospectuses', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-f8-f80-canadian-ma', {'formFilter': 'ALL_CANADIAN_MJDS', 'searchQuery': '', 'companyFilter': '', 'dateRange': '5y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-13fnt-institutional-notices', {'dateRange': '90d', 'searchQuery': '', 'managerFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-sf1-sf3-securitizations', {'formFilter': 'ALL_SF', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-424b8-abs-prospectuses', {'formFilter': 'ALL_424B8_424H', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-485bxt-etf-delays', {'dateRange': '90d', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-summary', {'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('epa-ghg-emissions-facilities', {'year': 2023, 'state': '', 'searchQuery': '', 'naicsPrefix': '', 'maxRecords': 5}),
        ('usgs-monitoring-locations', {'siteTypeCode': 'ALL', 'stateName': '', 'searchQuery': '', 'maxRecords': 5}),
        ('sec-497vpi-annuity-prospectuses', {'formFilter': 'ALL_VPI_VPU', 'searchQuery': '', 'insurerFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-cash-flows', {'transactionType': 'ALL', 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-mspd-strips', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'cusipFilter': '', 'minStrippedAmt': 0, 'maxRecords': 5}),
        ('fdic-bank-industry-summary', {'yearFilter': 2025, 'charterType': 'ALL', 'stateCode': '', 'stateNameQuery': '', 'sortBy': 'YEAR_DESC', 'maxRecords': 5}),
        ('sec-n23c-interval-funds', {'formFilter': 'ALL_N23C', 'searchQuery': '', 'fundFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40app-exemptive-relief', {'formFilter': 'ALL_40APP', 'searchQuery': '', 'applicantFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-public-debt-ops', {'transactionType': 'ALL', 'securityMarket': 'ALL', 'securityTypeFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('bis-central-bank-fx', {'frequency': 'D', 'currencyFilter': '', 'countryCode': '', 'lastNObservations': 2, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('sec-pos462b-upsize-offerings', {'formFilter': 'ALL_462B', 'searchQuery': '', 'companyFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40-17f2-custody-audits', {'formFilter': 'ALL_CUSTODY_BOND', 'searchQuery': '', 'fundFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('nyfed-treasury-operations', {'numAuctions': 5, 'cusipFilter': '', 'acceptedOnly': False, 'sortBy': 'OP_DATE_DESC', 'maxRecords': 5}),
        ('ecb-euro-yield-curve', {'maturity': 'ALL', 'lastNObservations': 5, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('ecb-estr-benchmark', {'lastNObservations': 30, 'minRatePct': -10, 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('treasury-dts-tax-refunds', {'sortBy': 'DATE_DESC', 'refundTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-mai-muni-reps', {'formFilter': 'ALL_MAI', 'searchQuery': '', 'firmFilter': '', 'dateRange': '90d', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-n8b2-uit-registrations', {'dateRange': '5y', 'searchQuery': '', 'sponsorFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-t3-trust-indentures', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-253g-rega-supplements', {'formFilter': 'ALL_253G', 'searchQuery': '', 'issuerFilter': '', 'dateRange': '1y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-financing', {'excludeHeaderRows': True, 'categoryFilter': '', 'startDate': '', 'sortBy': 'DATE_DESC', 'maxRecords': 5}),
        ('sec-s3d-drip-plans', {'formFilter': 'ALL_S3D', 'searchQuery': '', 'companyFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-tax-deposits', {'sortBy': 'DATE_DESC', 'depositTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mspd-debt-held-public', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-form5-annual-insiders', {'formFilter': 'ALL_FORM5', 'searchQuery': '', 'tickerOrCompany': '', 'dateRange': '90d', 'maxRecords': 5}),
        ('sec-424b7-resale-prospectuses', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-dts-debt-limit', {'sortBy': 'DATE_DESC', 'categoryFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-dts-cash-investments', {'sortBy': 'DATE_DESC', 'transactionFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-budget-results', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-delam-ipo-delays', {'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-18k-sovereign-debt', {'formFilter': 'ALL_18K', 'searchQuery': '', 'sovereignFilter': '', 'dateRange': '3y', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-497ad-fund-ads', {'dateRange': '1y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-receipts-outlays', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-425-merger-communications', {'dateRange': '30d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-mts-monthly-flow', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-savings-bonds-pcs', {'sortBy': 'DATE_DESC', 'seriesFilter': '', 'typeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-posex-exhibit-amendments', {'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-aw-amendment-withdrawals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-title-xii-advances', {'sortBy': 'DATE_DESC', 'stateFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-497j-fund-certifications', {'dateRange': '30d', 'searchQuery': '', 'trustFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-40-24b2-fund-literature', {'dateRange': '3y', 'searchQuery': '', 'fundFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-slgs-muni-securities', {'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-ncsrs-semiannual-reports', {'dateRange': '90d', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-1sa-rega-semiannuals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-securities-redemptions', {'sortBy': 'DATE_DESC', 'securityTypeFilter': '', 'securityClassFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('sec-car-regcf-annuals', {'dateRange': '1y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('sec-ta1-transfer-agents', {'dateRange': '3y', 'searchQuery': '', 'companyFilter': '', 'includeHtmlSummary': True, 'maxRecords': 5}),
        ('treasury-securities-sales-term', {'sortBy': 'DATE_DESC', 'securityClassFilter': '', 'termFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-dts-tax-transfers', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-savings-bonds-mud', {'sortBy': 'DATE_DESC', 'seriesFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-agency-borrowing', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-trust-investments', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-loan-financing', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
        ('treasury-mts-trust-fund-impact', {'sortBy': 'DATE_DESC', 'classificationFilter': '', 'startDate': '', 'maxRecords': 5}),
    ]
    for (url, payload, auth), (slug, expected_subset) in zip(captured, expected):
        assert url == f"https://api.apify.com/v2/acts/murmuring_booth~{slug}/run-sync-get-dataset-items"
        assert auth == "Bearer apify_async_hard"
        for key, val in expected_subset.items():
            assert payload[key] == val


# ---------------------------------------------------------------------------
# 4. CSV & JSONL Exporters (Nested Dicts & Lists Flattening)
# ---------------------------------------------------------------------------


def test_exporters_flatten_csv_and_jsonl(tmp_path: Path) -> None:
    records = [
        {
            "domain": "acme.io",
            "emails": ["ceo@acme.io", "sales@acme.io"],
            "company": {"name": "Acme Inc", "hq": {"city": "Austin", "state": "TX"}},
            "founders": [{"name": "Jane Doe", "role": "CEO"}],
            "verified": True,
        },
        {
            "domain": "beta.dev",
            "emails": [],
            "company": {"name": "Beta Dev"},
            "extra_field": 42,
        },
    ]

    flat = flatten_record(records[0])
    assert flat["emails"] == "ceo@acme.io; sales@acme.io"
    assert flat["company.hq.city"] == "Austin"
    assert json.loads(flat["founders"]) == [{"name": "Jane Doe", "role": "CEO"}]

    csv_path = export_csv(records, tmp_path / "leads.csv")
    assert csv_path.exists()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["domain"] == "acme.io"
    assert rows[0]["emails"] == "ceo@acme.io; sales@acme.io"
    assert rows[0]["company.hq.city"] == "Austin"
    assert rows[1]["extra_field"] == "42"
    assert rows[1]["company.hq.city"] == ""

    jsonl_path = export_jsonl(records, tmp_path / "leads.jsonl")
    lines = jsonl_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["company"]["name"] == "Acme Inc"
    assert json.loads(lines[1])["extra_field"] == 42


# ---------------------------------------------------------------------------
# 5. AI Agent Tools (OpenAI, Anthropic, LangChain, CrewAI, FastMCP)
# ---------------------------------------------------------------------------


def test_agent_tool_schemas_and_dispatch() -> None:
    openai_tools = get_openai_tools()
    assert len(openai_tools) == 308
    for tool in openai_tools:
        assert tool["type"] == "function"
        fn = tool["function"]
        assert fn["name"]
        assert "apify.com/murmuring_booth/" in fn["description"]
        assert fn["parameters"]["type"] == "object"

    anthropic_tools = get_anthropic_tools()
    assert len(anthropic_tools) == 308
    assert all("input_schema" in t for t in anthropic_tools)

    dispatched_urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        dispatched_urls.append(str(request.url))
        if "sec-form4-insider-trading" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "NVDA", "transactionCode": "S"}])
        if "nvd-cisa-kev-vuln-intel" in str(request.url):
            return httpx.Response(200, json=[{"cveId": "CVE-2026-131524", "isCisaKev": True}])
        if "sec-xbrl-financial-facts" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "NVDA", "concept": "Revenues"}])
        if "gleif-corporate-lei-graph" in str(request.url):
            return httpx.Response(200, json=[{"lei": "894500EDC64T52PGFL08", "legalName": "STRIPE"}])
        if "sec-13d-activist-holdings" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "RAKR", "isActivist13D": True}])
        if "sec-def14a-proxy-comp" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "BDX", "formType": "DEF 14A"}])
        if "dockerhub-container-intel" in str(request.url):
            return httpx.Response(200, json=[{"repoName": "vllm/vllm-openai", "pullCount": 49769795}])
        if "nuget-dotnet-packages" in str(request.url):
            return httpx.Response(200, json=[{"packageId": "ModelContextProtocol.Core", "verified": True}])
        if "nhtsa-vehicle-recalls" in str(request.url):
            return httpx.Response(200, json=[{"campaignOrOdiNumber": "24V284000", "make": "TESLA"}])
        if "wikimedia-brand-attention" in str(request.url):
            return httpx.Response(200, json=[{"canonicalTitle": "Nvidia", "wikidataQid": "Q182477"}])
        if "rubygems-maintainer-leads" in str(request.url):
            return httpx.Response(200, json=[{"gemName": "rails", "mfaRequired": True}])
        if "pypistats-python-downloads" in str(request.url):
            return httpx.Response(200, json=[{"packageName": "fastapi", "downloadsLastMonth": 582409258}])
        if "defillama-protocols-tvl" in str(request.url):
            return httpx.Response(200, json=[{"slug": "binance-cex", "tvlUsd": 95883992427.2}])
        if "nasa-eonet-natural-hazards" in str(request.url):
            return httpx.Response(200, json=[{"eventId": "EONET_27088", "title": "Tropical Cyclone Yani"}])
        if "dexscreener-token-pools" in str(request.url):
            return httpx.Response(200, json=[{"chainId": "base", "baseSymbol": "SOL", "liquidityUsd": 237231.47}])
        if "imf-weo-macro-forecasts" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "NGDP_RPCH:SDN", "countryCode": "SDN", "latestValue": 8.0}])
        if "hackernews-yc-hiring-launches" in str(request.url):
            return httpx.Response(200, json=[{"objectId": "50916734", "companyName": "Osean Labs K.K.", "isRemote": True}])
        if "sec-form-c-crowdfunding" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0002143343-26-000003", "issuerName": "Sherpa Healthy Inc.", "offeringAmountUsd": 75000}])
        if "openfda-device-510k" in str(request.url):
            return httpx.Response(200, json=[{"kNumber": "K260821", "deviceName": "IGNIS Coagulation Forceps", "countryCode": "CN"}])
        if "geckoterminal-dex-pools" in str(request.url):
            return httpx.Response(200, json=[{"poolId": "eth_0xeb6019a6dcc0d38e0e0ad8b92912f6e132e689184a2a0624219448ce13ccf4e2", "baseSymbol": "BROK", "liquidityUsd": 308225.2425}])
        if "kraken-spot-markets" in str(request.url):
            return httpx.Response(200, json=[{"pairKey": "XXBTZUSD", "wsname": "XBT/USD", "spreadBps": 2.38, "trades24h": 180855}])
        if "orcid-research-scholars" in str(request.url):
            return httpx.Response(200, json=[{"orcidId": "0000-0002-8925-1337", "fullName": "Kevin Davies", "institutionCount": 8}])
        if "zenodo-open-research" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "24547484", "doi": "10.5281/zenodo.24547484", "resourceType": "dataset", "downloadsCount": 298}])
        if "deps-dev-openssf-intel" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "PYPI:pydantic@2.14.4", "packageName": "pydantic", "scorecardOverall": 6.8, "ossFuzzTracked": True}])
        if "openfda-food-enforcement" in str(request.url):
            return httpx.Response(200, json=[{"recallNumber": "H-0247-2027", "classification": "Class I", "recallingFirm": "SK Food Group", "state": "AZ"}])
        if "nws-active-weather-alerts" in str(request.url):
            return httpx.Response(200, json=[{"event": "Winter Storm Warning", "severity": "Severe", "certainty": "Likely", "senderName": "NWS Seattle WA"}])
        if "coinbase-spot-market" in str(request.url):
            return httpx.Response(200, json=[{"productId": "BTC-USD", "baseCurrency": "BTC", "lastPrice": 46210.62, "volume24hUsd": 786357716.06}])
        if "aviationweather-metar-ops" in str(request.url):
            return httpx.Response(200, json=[{"icaoId": "KJFK", "flightCategory": "VFR", "windSpeedKt": 3, "altimeterHpa": 1025.1}])
        if "sec-form-144-insider-sales" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "TATT", "sellerName": "Jason Lewandowski", "sharesToBeSold": 6250.0, "aggregateMarketValueUsd": 258125.0}])
        if "frankfurter-ecb-fx-rates" in str(request.url):
            return httpx.Response(200, json=[{"pairCode": "USD/AUD", "latestRate": 1.5527, "rangeVolatilityPct": 5.2196}])
        if "apple-podcasts-top-charts" in str(request.url):
            return httpx.Response(200, json=[{"podcastId": "1200361736", "chartRank": 1, "podcastName": "The Daily", "feedUrl": "https://feeds.simplecast.com/Sl5CSM3S"}])
        if "sec-reg-a-offerings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0000944130-26-000034", "tier": "Tier2", "totalAggregateOfferingUsd": 75000000}])
        if "nyfed-reference-rates" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-12-16:SOFR", "rateType": "SOFR", "percentRate": 4.18, "volumeInBillions": 3297}])
        if "kraken-futures-funding" in str(request.url):
            return httpx.Response(200, json=[{"symbol": "PF_XBTUSD", "pair": "XBT:USD", "fundingRate": -0.00764882948475, "markIndexBasisBps": 0.5622}])
        if "sec-nport-fund-holdings" in str(request.url):
            return httpx.Response(200, json=[{"holdingId": "0001410368-26-132791:14:3133XGAY0", "cusip": "3133XGAY0", "assetCategory": "DBT", "valueUsd": 15873155.33}])
        if "deribit-crypto-options-iv" in str(request.url):
            return httpx.Response(200, json=[{"instrumentName": "BTC-25DEC26-40000-P", "underlyingAsset": "BTC", "markIvPct": 87.36, "openInterest": 8461.6}])
        if "packagist-php-packages" in str(request.url):
            return httpx.Response(200, json=[{"packageName": "laravel/framework", "packageType": "library", "totalDownloads": 658198174, "githubStars": 35424}])
        if "openfda-ndc-directory" in str(request.url):
            return httpx.Response(200, json=[{"productNdc": "0074-7401", "brandName": "Depakote ER", "labelerName": "AbbVie Inc.", "marketingCategory": "NDA"}])
        if "openfda-animal-vet-events" in str(request.url):
            return httpx.Response(200, json=[{"reportId": "USA-USFDACVM-2026-US-035715", "species": "Dog", "seriousAe": True, "activeIngredients": ["Ivermectin", "Pyrantel"]}])
        if "homebrew-cli-analytics" in str(request.url):
            return httpx.Response(200, json=[{"rank": 1, "packageName": "gh", "packageKind": "FORMULA_ON_REQUEST", "installsCount": 381644}])
        if "sec-n-cen-fund-census" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "0000857490-26-000927:1", "formType": "N-CEN/A", "registrantName": "VANGUARD VARIABLE INSURANCE FUNDS", "seriesId": "S000004390"}])
        if "treasury-debt-auctions" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "912797WF0:2026-10-20:2026-10-15", "cusip": "912797WF0", "securityType": "Bill", "bidToCoverRatio": 2.26}])
        if "epa-tri-facilities" in str(request.url):
            return httpx.Response(200, json=[{"triFacilityId": "00602BXTRF111CO", "facilityName": "BAXTER HEALTHCARE CORP, FENWAL DIV", "stateAbbr": "PR", "facilityClosed": True}])
        if "fdic-bank-failures" in str(request.url):
            return httpx.Response(200, json=[{"failureId": "4120", "cert": 29566, "bankName": "UNITED FIDELITY BANK FSB", "state": "IN"}])
        if "sec-nt-late-filings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001493152-26-057078", "formType": "NT 10-Q", "companyName": "INNSUITES HOSPITALITY TRUST", "ticker": "IHT"}])
        if "hex-elixir-packages" in str(request.url):
            return httpx.Response(200, json=[{"packageName": "jason", "latestStableVersion": "1.4.5", "totalDownloads": 222004702, "retired": False}])
        if "polymarket-prediction-markets" in str(request.url):
            return httpx.Response(200, json=[{"marketId": "3215013", "eventTitle": "Fed Decision in January?", "impliedYesProbPct": 82.5, "volume24hUsd": 686549.87}])
        if "kalshi-prediction-markets" in str(request.url):
            return httpx.Response(200, json=[{"ticker": "KXGOLDH-26DEC1714-T3715.99", "eventTicker": "KXGOLDH-26DEC1714", "impliedMidProbPct": 47.5, "volumeContracts": 101.55}])
        if "sec-25-nse-delistings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001354457-26-001208", "formType": "25-NSE", "exchangeName": "Nasdaq Stock Market LLC", "issuerName": "Iridium Communications Inc."}])
        if "openfda-drug-enforcement" in str(request.url):
            return httpx.Response(200, json=[{"recallNumber": "D-0197-2027", "classification": "Class II", "recallingFirm": "Evaric Pharmaceuticals Inc.", "state": "NY"}])
        if "treasury-tga-liquidity" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-12-15:4:Treasury General Account (TGA) Closing Balance", "recordDate": "2026-12-15", "openTodayMillionsUsd": 935705}])
        if "sec-s3-shelf-registrations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001193125-26-500444", "formType": "S-3ASR", "companyName": "Avere Therapeutics, Inc.", "ticker": "AVRX"}])
        if "openfda-device-recalls" in str(request.url):
            return httpx.Response(200, json=[{"resEventNumber": "100301", "productResNumber": "Z-0651-2027", "recallingFirm": "Heraeus Medical Components LLC", "productCode": "DQX"}])
        if "openfda-food-adverse-events" in str(request.url):
            return httpx.Response(200, json=[{"reportNumber": "2026-CFS-010420", "suspectBrands": ["CITRACAL MAXIMUM BAYER"], "reactions": ["ABDOMINAL PAIN UPPER", "CHOKING"]}])
        if "sec-form-15-deregistrations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001683168-26-009550", "formType": "15-12G", "companyName": "Premier Air Charter Holdings Inc.", "ticker": "PREM"}])
        if "nhtsa-safety-complaints" in str(request.url):
            return httpx.Response(200, json=[{"odiNumber": "11784862", "make": "TESLA", "model": "MODEL 3", "modelYear": 2023, "components": "ELECTRICAL SYSTEM"}])
        if "uniprot-biotech-proteins" in str(request.url):
            return httpx.Response(200, json=[{"primaryAccession": "A0A0C5B5G6", "uniProtkbId": "MOTSC_HUMAN", "geneNames": ["MT-RNR1"], "taxonId": 9606}])
        if "sec-rw-withdrawn-offerings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0000919574-26-008472", "formType": "RW", "companyName": "SVRN, Inc.", "ticker": "SVRN", "mentionsRule477": True}])
        if "sec-tender-offers-mna" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001104659-26-137980", "formType": "SC TO-T/A", "subjectCompany": "AYTU BIOPHARMA, INC", "ticker": "AYTU", "detectedOfferPriceText": "$2.70 per Share"}])
        if "openfda-drug-labels" in str(request.url):
            return httpx.Response(200, json=[{"labelId": "e443003e-fff7-4fc3-927d-f929570fc37b", "brandNames": ["Vueway"], "genericNames": ["GADOPICLENOL"], "hasBoxedWarning": True}])
        if "treasury-rates-of-exchange" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-09-30:8:Australia-Dollar", "country": "Australia", "currency": "Dollar", "exchangeRate": 1.435}])
        if "noaa-coops-marine-tides" in str(request.url):
            return httpx.Response(200, json=[{"stationId": "1612340", "stationName": "Honolulu", "state": "HI", "latestWaterLevelM": 0.41}])
        if "sec-ncsr-fund-reports" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001716951-26-000069", "formType": "N-CSR", "fundTrustName": "OFS Credit Company, Inc.", "ticker": "OCCI"}])
        if "openlibrary-books-catalog" in str(request.url):
            return httpx.Response(200, json=[{"workKey": "/works/OL2896994W", "title": "Artificial Intelligence", "editionCount": 39, "hasFulltext": True}])
        if "sec-f1-foreign-ipo" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001493152-26-057175", "formType": "F-1", "companyName": "Mobile-health Network Solutions", "ticker": "MNDR", "isAdrOffering": False, "detectedOfferingAmountText": "$30 million"}])
        if "sec-424b5-equity-offerings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-130325", "formType": "424B5", "companyName": "SEALSQ Corp", "ticker": "LAES", "mentionsWarrants": True, "detectedOfferPriceText": "$3.00 per Ordinary Share"}])
        if "datacite-research-dois" in str(request.url):
            return httpx.Response(200, json=[{"doi": "10.5281/zenodo.25338221", "resourceType": "Dataset", "publisher": "Zenodo", "publicationYear": 2026}])
        if "mempool-bitcoin-network" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "LIGHTNING_NODES:03864ef025fde8fb587d989186ce6a4a186895ee44a926bfc370e2c366597a3f8f", "datasetMode": "LIGHTNING_NODES", "entityName": "ACINQ", "channels": 1518, "capacityBtc": 258.2904}])
        if "sec-424b2-structured-notes" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001918704-26-039531", "formType": "424B2", "issuerBankName": "BARCLAYS BANK PLC", "primaryTicker": "DJP", "detectedCusip": "06749TGQ6"}])
        if "ietf-rfc-standards" in str(request.url):
            return httpx.Response(200, json=[{"rfcNumber": 10101, "docName": "rfc10101", "stdLevel": "EXP", "pages": 30}])
        if "sec-s4-merger-registrations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001140361-26-048492", "formType": "S-4", "companyName": "SUNation Energy, Inc.", "primaryTicker": "SUNE", "mentionsMergerOrExchange": True}])
        if "defillama-stablecoins-liquidity" in str(request.url):
            return httpx.Response(200, json=[{"stablecoinId": "1", "name": "Tether", "symbol": "USDT", "pegType": "peggedUSD", "circulatingSupply": 171299662110.81}])
        if "treasury-avg-interest-rates" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:Marketable:Treasury Bills:1", "recordDate": "2026-11-30", "securityDesc": "Treasury Bills", "avgInterestRatePct": 4.101}])
        if "sec-10-12b-corporate-spinoffs" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001628280-26-076908", "formType": "10-12B", "companyName": "Motion Holding Company, Inc.", "mentionsSpinoffOrDistribution": True}])
        if "openfda-drug-shortages" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "shortage-0406-8891-01_2026-12-16", "packageNdc": "0406-8891-01", "companyName": "SpecGx LLC", "status": "Current"}])
        if "github-security-advisories" in str(request.url):
            return httpx.Response(200, json=[{"ghsaId": "GHSA-qc22-rmgc-vg94", "cveId": "CVE-2026-133968", "severity": "critical", "cvssScore": 9.3, "epssScore": 0.78206}])
        if "sec-n-px-proxy-votes" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001730754-26-000011", "formType": "N-PX", "managerName": "Aubrey Capital Management Ltd", "reportType": "INSTITUTIONAL MANAGER VOTING REPORT"}])
        if "openfda-cosmetic-events" in str(request.url):
            return httpx.Response(200, json=[{"reportNumber": "25739956", "reportType": "Expedited (15-Day)", "outcomes": ["Hospitalization"], "suspectProducts": ["J And J Baby Powder"]}])
        if "worldbank-macro-indicators" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "NY.GDP.MKTP.CD:USA:2025", "indicatorId": "NY.GDP.MKTP.CD", "countryIso3Code": "USA", "year": 2025, "value": 30769700000000}])
        if "sec-n-mfp-money-market" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001410368-26-133038", "formType": "N-MFP3/A", "seriesName": "MFS U.S. Government Money Market Fund", "fundCategory": "Government", "totalNetAssetsUsd": 341042495.33}])
        if "defillama-protocol-incidents" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "initia-20261216-f997129b", "protocolName": "Initia", "incidentDate": "2026-12-16", "classification": "Access Control", "lossUsd": 3500000}])
        if "openfda-tobacco-problems" in str(request.url):
            return httpx.Response(200, json=[{"reportId": "2203777", "dateSubmitted": "2026-06-21", "nonuserAffected": "No", "numberTobaccoProducts": 1, "numberHealthProblems": 0}])
        if "treasury-daily-yield-curve" in str(request.url):
            return httpx.Response(200, json=[{"recordDate": "2026-12-16", "rate10Yr": 4.9, "spread10Y2YBps": 19.0, "spread10Y3MBps": 51.0}])
        if "defillama-dex-volumes" in str(request.url):
            return httpx.Response(200, json=[{"protocolSlug": "aero-slipstream", "name": "Aero Slipstream", "category": "Dexs", "volume24hUsd": 903505180.0}])
        if "sec-abs-ee-securitizations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0002111835-26-000049", "formType": "ABS-EE", "entityName": "Ally Auto Receivables Trust 2026-1", "detectedAssetClass": "Auto Loans/Leases"}])
        if "sec-n-2-closed-end-funds" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0002160391-26-000008", "formType": "N-2/A", "fundName": "Madara AI & Frontier Technologies Fund", "mentionsIntervalOrBdc": True}])
        if "noaa-space-weather-alerts" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "A20F:1143", "messageCode": "WATA20", "alertKind": "WATCH", "severityScale": "G1", "headline": "Geomagnetic Storm Category G1 Predicted"}])
        if "cran-r-packages-analytics" in str(request.url):
            return httpx.Response(200, json=[{"packageName": "rlang", "version": "1.3.0", "downloads": 489935, "maintainerEmail": "lionel@posit.co"}])
        if "fed-h15-interest-rates" in str(request.url):
            return httpx.Response(200, json=[{"recordDate": "2026-12-15", "rate10Yr": 4.84, "rate2Yr": 4.67, "spread10Y2YBps": 17.0}])
        if "sec-f6-adr-depositary-receipts" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001019155-26-000548", "formType": "F-6 POS", "issuerName": "Horiba, Ltd./ADR (HRBAY, HRIBF)", "depositaryBank": "BANK OF NEW YORK / ADR DIVISION"}])
        if "reactome-biotech-diseases" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "disease-9908651", "databaseName": "DOID", "identifier": "0080579", "displayName": "3-Methylcrotonyl-CoA carboxylase 1 deficiency"}])
        if "defillama-fees-revenue" in str(request.url):
            return httpx.Response(200, json=[{"protocolSlug": "tether", "name": "Tether", "fees24hUsd": 16937352.0, "revenue24hUsd": 16937352.0}])
        if "sec-497k-fund-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001214659-26-015552", "formType": "497K", "fundTrustName": "WisdomTree Trust", "detectedExpenseHint": "0.68%"}])
        if "noaa-ndbc-marine-buoys" in str(request.url):
            return httpx.Response(200, json=[{"stationId": "44137", "observationTimeUtc": "2026-12-17T18:00:00Z", "waveHeightMeters": 8.5, "windSpeedMps": 13.0}])
        if "usgs-water-streamflow" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "usgs-11425500-00060", "siteCode": "11425500", "siteName": "SACRAMENTO R A VERONA CA", "latestValue": 7460.0}])
        if "treasury-mts-outlays" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:59899401:1.1", "recordDate": "2026-11-30", "classificationDesc": "Senate", "currentMonthNetOutlayUsd": 110447551.67}])
        if "defillama-options-volumes" in str(request.url):
            return httpx.Response(200, json=[{"protocolSlug": "derive-v3-options", "name": "Derive V3 Options", "volume24hUsd": 2124751.0, "volume30dUsd": 145364993.0}])
        if "treasury-buybacks-operations" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-12-16:Nominal Coupons:1Mo to 2Y:Cash Management", "operationDate": "2026-12-16", "operationType": "Cash Management", "bidToAcceptRatio": 2.3084}])
        if "sec-n8f-fund-liquidations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0000930413-26-003638", "formType": "N-8F", "fundName": "LORD ABBETT GLOBAL FUND INC", "detectedDeregReason": "Liquidation"}])
        if "sec-40f-canadian-filings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001628280-26-079885", "formType": "40-F", "companyName": "ORGANIGRAM GLOBAL INC.", "primaryTicker": "OGI", "detectedExchangeHint": "Nasdaq"}])
        if "sec-8a12b-exchange-listings" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001999371-26-027819", "formType": "8-A12B", "companyName": "Tidal Trust II", "detectedExchange": "Cboe BZX"}])
        if "sec-n14-fund-mergers" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001193125-26-497879", "formType": "N-14/A", "fundTrustName": "NORTHERN FUNDS", "mentionsReorgOrConversion": True}])
        if "treasury-historical-debt" in str(request.url):
            return httpx.Response(200, json=[{"recordDate": "2026-09-30", "fiscalYear": 2026, "debtTrillionsUsd": 40.171825, "yoyDebtGrowthPct": 6.7334}])
        if "sec-s8-employee-equity-plans" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-130239", "formType": "S-8", "companyName": "GOWell Energy Technology", "primaryTicker": "GOW", "mentionsIncentiveOrEspp": True}])
        if "aviationweather-sigmet-hazards" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "SIGMET:MHTG:4F:VA", "feedType": "SIGMET", "icaoId": "MHTG", "hazard": "VA", "qualifier": "FUEGO"}])
        if "sec-11k-benefit-plan-reports" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0000080424-26-000284", "formType": "11-K", "companyName": "PROCTER & GAMBLE Co", "primaryTicker": "PG", "mentions401kOrSavingsPlan": True}])
        if "openfda-device-classification" in str(request.url):
            return httpx.Response(200, json=[{"productCode": "NAC", "deviceName": "Dressing, Wound, Hydrophilic", "deviceClass": "1", "medicalSpecialty": "SU", "regulationNumber": "878.4018"}])
        if "sec-pre14a-proxy-contests" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-130143", "formType": "PREM14A", "companyName": "Nine Energy Service, Inc.", "primaryTicker": "NINE", "isContestedOrMerger": True}])
        if "sec-form3-initial-insiders" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001437749-26-040126", "formType": "3", "issuerName": "CHEGG, INC", "issuerTicker": "CHGG", "totalNonDerivativeShares": 19347.0}])
        if "treasury-mspd-debt-summary" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:1:Marketable:Bills", "recordDate": "2026-11-30", "securityTypeDesc": "Marketable", "securityClassDesc": "Bills", "totalMil": 7608574.8413}])
        if "sec-sc14d9-takeover-defense" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001437749-26-040075", "formType": "SC 14D9/A", "companyName": "AYTU BIOPHARMA, INC", "primaryTicker": "AYTU", "boardRecommendation": "AMENDMENT"}])
        if "treasury-debt-to-penny" in str(request.url):
            return httpx.Response(200, json=[{"recordDate": "2026-12-15", "totalPublicDebtUsd": 40888775757971.03, "totalPublicDebtTrillions": 40.8888, "publicSharePct": 80.93}])
        if "defillama-chains-tvl" in str(request.url):
            return httpx.Response(200, json=[{"chainName": "Ethereum", "tvlRank": 1, "tvlUsd": 32236762224.93, "tvlBillionsUsd": 32.2368, "isEvmChain": True}])
        if "openfda-device-pma" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "P180040:S006", "pmaNumber": "P180040", "applicant": "Fidia Farmaceutici S.P.A.", "decisionCode": "APPR"}])
        if "sec-sd-conflict-minerals" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001628280-26-077845", "formType": "SD", "primaryTicker": "HMY", "mentionsConflictMinerals": True}])
        if "sec-10ka-restatements" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001493152-26-056935", "formType": "10-K/A", "primaryTicker": "WSTN", "mentionsRestatementOrWeakness": True}])
        if "openfda-device-udi" in str(request.url):
            return httpx.Response(200, json=[{"recordKey": "3daaecad-5d00-448d-bd24-36083b19fd73", "brandName": "VBR-11 Device", "mriSafety": "MR Conditional", "isRx": True}])
        if "treasury-interest-expense" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:1:Treasury Notes", "expenseTypeDesc": "Treasury Notes", "monthExpenseBillionsUsd": 45.006, "fiscalPeriod": "FY2027 Q1"}])
        if "sec-424b3-merger-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001683168-26-009610", "formType": "424B3", "companyName": "Glow Holdings, Inc.", "primaryTicker": "GLOH", "prospectusCategory": "PROSPECTUS_SUPPLEMENT"}])
        if "sec-6k-foreign-current-reports" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001654954-26-010630", "formType": "6-K", "companyName": "HSBC HOLDINGS PLC", "primaryTicker": "HSBC", "mentionsFinancialResults": True}])
        if "sec-20f-foreign-annual-reports" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001104659-26-138101", "formType": "20-F", "companyName": "Arqit Quantum Inc.", "primaryTicker": "ARQQ", "accountingStandard": "IFRS"}])
        if "sec-posam-effective-amendments" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001104659-26-138252", "formType": "POS AM", "companyName": "AYTU BIOPHARMA, INC", "primaryTicker": "AYTU", "underlyingFormHint": "FORM_S3"}])
        if "sec-424b4-final-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001829126-26-013539", "formType": "424B4", "companyName": "Nexalin Technology, Inc.", "primaryTicker": "NXL", "isIpoProspectus": True}])
        if "sec-fwp-deal-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001918704-26-039501", "formType": "FWP", "companyName": "CITIGROUP INC", "primaryTicker": "C", "dealCategory": "STRUCTURED_NOTE"}])
        if "defillama-stablecoin-chains" in str(request.url):
            return httpx.Response(200, json=[{"chainName": "Ethereum", "chainRank": 1, "peggedUsd": 129097734012.98, "circulatingBillionsUsd": 129.0977, "dominanceSharePct": 46.4464}])
        if "sec-defm14a-merger-proxies" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001140361-26-048185", "formType": "DEFM14A", "companyName": "BARNWELL INDUSTRIES INC", "primaryTicker": "BRN", "considerationSignal": "ALL_CASH"}])
        if "sec-485bpos-etf-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001999371-26-027779", "formType": "485BPOS", "fundTrustName": "Tidal Trust II", "isEtfFiling": True}])
        if "treasury-mts-receipts" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:41:59899557:Estate and Gift Taxes", "classificationDesc": "Estate and Gift Taxes", "currentMonthNetUsd": 2339468808.73, "fiscalPeriod": "FY2027 Q1"}])
        if "sec-s11-reit-registrations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-118073", "formType": "S-11", "companyName": "Wheeler Real Estate Investment Trust, Inc.", "primaryTicker": "WHLR", "reitStrategyHint": "COMMERCIAL_OR_NET_LEASE"}])
        if "sec-def14c-info-statements" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001437749-26-039889", "formType": "DEF 14C", "companyName": "Stratum Holdings Corp.", "primaryTicker": "SRTM", "actionCategory": "REVERSE_SPLIT_OR_REORG"}])
        if "sec-f10-canadian-registrations" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001193125-26-498091", "formType": "F-10", "companyName": "TRANSCANADA PIPELINES LTD", "primaryTicker": "TCPA", "isShelfProspectus": True}])
        if "sec-24f2nt-fund-sales" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001580642-26-008427", "formType": "24F-2NT", "companyName": "Capitol Series Trust", "netSalesUsd": 1804882327, "seriesCount": 8}])
        if "sec-x17a5-broker-dealers" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001293168-26-000008", "formType": "X-17A-5", "brokerDealerName": "ARC GROUP SECURITIES LLC", "materialWeakness": False}])
        if "sec-1k-rega-annuals" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001493152-26-055024", "formType": "1-K", "companyName": "Masterworks Vault 6, LLC", "jurisdiction": "DE"}])
        if "sec-10d-abs-distributions" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0002163490-26-000006", "formType": "10-D", "companyName": "Ford Credit Auto Lease Trust 2026-C", "hasPoolPerformanceData": True}])
        if "treasury-tips-cpi" in str(request.url):
            return httpx.Response(200, json=[{"cusip": "91282CRE3", "series": "D-2036", "securityTerm": "10-Year", "interestRatePct": 2.375, "refCpiOnDatedDate": 333.96974}])
        if "openfda-substance-unii" in str(request.url):
            return httpx.Response(200, json=[{"unii": "Q2S3LRG4YH", "substanceClass": "chemical", "molecularFormula": "C11H10N2O2", "molecularWeight": 202.2097}])
        if "sec-1u-rega-events" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001104659-26-138306", "formType": "1-U", "companyName": "1st stREIT Office Inc.", "eventTopic": "FUNDAMENTAL_CHANGE"}])
        if "treasury-schedules-fed-debt" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2026-11-30:1:Held by the Public", "debtHolderType": "Held by the Public", "principalMilAmt": 32738422.0}])
        if "defillama-stablecoin-prices" in str(request.url):
            return httpx.Response(200, json=[{"stablecoinId": "frontier-stable-token", "latestPriceUsd": 0.752607, "absDeviationFrom1UsdBps": 2473.93, "isDepeggedFrom1Usd": True}])
        if "sec-ma-municipal-advisors" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0000081909-26-000004", "formType": "MA-A", "firmName": "SAMUEL A. RAMIREZ & COMPANY, INC.", "firmCrdNumber": "6963", "principalState": "NY"}])
        if "sec-1z-rega-exits" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-130204", "formType": "1-Z", "issuerName": "Central RoRo, LLC", "issuerNetProceedsUsd": 0}])
        if "sec-ta2-transfer-agents" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0002083132-26-000001", "formType": "TA-2", "entityName": "Kimber Transfer Agency LLC", "fileNumber": "084-07011"}])
        if "treasury-net-cost" in str(request.url):
            return httpx.Response(200, json=[{"recordId": "2025-09-30:2025:1:N", "fiscalYear": 2025, "agencyName": "Department of Health and Human Services", "netCostBilUsd": 1886.3}])
        if "sec-497-fund-prospectuses" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001999371-26-027831", "formType": "497", "companyName": "Tidal Trust II", "mentionsEtfOrExpense": True}])
        if "sec-cb-crossborder-deals" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001104659-26-137750", "formType": "CB/A", "companyName": "Banco de Credito e Inversiones", "dealTypeHint": "EXCHANGE_OFFER"}])
        if "nyfed-soma-holdings" in str(request.url):
            return httpx.Response(200, json=[{"asOfDate": "2026-12-09", "cusip": "912828YS3", "securityType": "NotesBonds", "parValueBilUsd": 54.4976}])
        if "nyfed-repo-operations" in str(request.url):
            return httpx.Response(200, json=[{"operationId": "RP 121726 3", "operationType": "Reverse Repo", "totalAmtAcceptedBilUsd": 19.502, "offeringOrAwardRatePct": 4.0}])
        if "sec-485apos-etf-launches" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001214659-26-015554", "formType": "485APOS", "companyName": "WisdomTree Trust", "mentionsEtfOrTickers": True}])
        if "nyfed-primary-dealers" in str(request.url):
            return httpx.Response(200, json=[{"asOfDate": "2026-10-30", "keyId": "PDMEFNMAFHLMC-OUTT", "seriesBreak": "SBN2024", "valueBilUsd": 3287.248}])
        if "defillama-stablecoin-flows" in str(request.url):
            return httpx.Response(200, json=[{"chain": "ALL", "date": "2026-12-17", "totalAllPegsBilUsd": 282.1478, "change1dUsd": -133154420.29}])
        if "sec-f3-foreign-shelves" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001213900-26-130268", "formType": "F-3/A", "companyName": "Coincheck Group N.V.", "primaryTicker": "CNCK", "isWksiShelf": False}])
        if "defillama-tvl-history" in str(request.url):
            return httpx.Response(200, json=[{"chain": "ALL", "date": "2026-12-17", "tvlBilUsd": 59.459, "drawdownFromAthPct": -66.4635}])
        if "sec-s6-uit-trusts" in str(request.url):
            return httpx.Response(200, json=[{"accessionNumber": "0001445546-26-009502", "formType": "S-6", "companyName": "FT 13549", "sponsorHint": "FIRST_TRUST"}])
        return httpx.Response(200, json=[{"podcast": "SaaS Weekly", "email": "host@saasweekly.fm"}])

    with B2BLeadsClient(token="tok_agent", transport=httpx.MockTransport(handler)) as client:
        agent_tools = build_agent_tools(client)
        assert len(agent_tools) == 308
        assert len(build_langchain_tools(client)) == 308
        assert len(build_crewai_tools(client)) == 308

        # Dispatch from JSON string arguments (like OpenAI tool_calls)
        res = dispatch_tool_call(
            client,
            "find_podcast_host_emails",
            json.dumps({"queries": ["b2b saas"], "requireEmail": True}),
        )
        assert res[0]["email"] == "host@saasweekly.fm"

        # Dispatch Hard-Protocol tools
        res_sec = dispatch_tool_call(
            client,
            "fetch_sec_form4_insider_trades",
            json.dumps({"tickers": ["NVDA"], "maxTransactions": 5}),
        )
        assert res_sec[0]["ticker"] == "NVDA"

        res_nvd = dispatch_tool_call(
            client,
            "fetch_nvd_cisa_kev_vulns",
            {"onlyCisaKev": True, "minCvssScore": 9.0},
        )
        assert res_nvd[0]["isCisaKev"] is True

        res_gleif = dispatch_tool_call(
            client,
            "fetch_gleif_lei_records",
            json.dumps({"entityName": "Stripe", "maxRecords": 5}),
        )
        assert res_gleif[0]["lei"] == "894500EDC64T52PGFL08"

        # FastMCP mock registration
        registered_map: dict[str, Any] = {}

        class MockFastMCP:
            def tool(self, *, name: str, description: str) -> Any:
                def decorator(fn: Any) -> Any:
                    registered_map[name] = (description, fn)
                    return fn

                return decorator

        names = register_fastmcp_tools(MockFastMCP(), client=client)
        assert len(names) == 308
        assert len(registered_map) == 308
        _, mcp_fn = registered_map["find_podcast_host_emails"]
        assert mcp_fn({"queries": ["founders"]})[0]["podcast"] == "SaaS Weekly"
        _, mcp_sec = registered_map["fetch_sec_form4_insider_trades"]
        assert mcp_sec({"tickers": ["NVDA"]})[0]["transactionCode"] == "S"
        _, mcp_xbrl = registered_map["fetch_sec_xbrl_facts"]
        assert mcp_xbrl({"tickers": ["NVDA"]})[0]["concept"] == "Revenues"
        _, mcp_gleif = registered_map["fetch_gleif_lei_records"]
        assert mcp_gleif({"entityName": "Stripe"})[0]["legalName"] == "STRIPE"
        _, mcp_13d = registered_map["scrape_sec_13d_activist_holdings"]
        assert mcp_13d({"formFilter": "SCHEDULE_13D"})[0]["isActivist13D"] is True
        _, mcp_def14a = registered_map["search_sec_def14a_proxies"]
        assert mcp_def14a({"formFilter": "DEF_14A"})[0]["ticker"] == "BDX"
        _, mcp_docker = registered_map["search_dockerhub_containers"]
        assert mcp_docker({"searchQuery": "vllm"})[0]["repoName"] == "vllm/vllm-openai"
        _, mcp_nuget = registered_map["search_nuget_packages"]
        assert mcp_nuget({"searchQuery": "mcp"})[0]["verified"] is True
        _, mcp_nhtsa = registered_map["fetch_nhtsa_vehicle_recalls"]
        assert mcp_nhtsa({"makes": ["TESLA"]})[0]["campaignOrOdiNumber"] == "24V284000"
        _, mcp_wiki = registered_map["fetch_wikimedia_brand_attention"]
        assert mcp_wiki({"articles": ["Nvidia"]})[0]["wikidataQid"] == "Q182477"
        _, mcp_ruby = registered_map["scrape_rubygems_maintainers"]
        assert mcp_ruby({"searchQuery": "rails"})[0]["mfaRequired"] is True
        _, mcp_pypi = registered_map["scrape_pypi_package_stats"]
        assert mcp_pypi({"packages": ["fastapi"]})[0]["downloadsLastMonth"] == 582409258
        _, mcp_llama = registered_map["fetch_defillama_protocols"]
        assert mcp_llama({"chain": "Ethereum"})[0]["slug"] == "binance-cex"
        _, mcp_eonet = registered_map["fetch_nasa_eonet_hazards"]
        assert mcp_eonet({"status": "open"})[0]["eventId"] == "EONET_27088"
        _, mcp_dex = registered_map["search_dexscreener_pools"]
        assert mcp_dex({"searchQuery": "SOL USDC"})[0]["baseSymbol"] == "SOL"
        _, mcp_imf = registered_map["fetch_imf_weo_forecasts"]
        assert mcp_imf({"indicatorCode": "NGDP_RPCH"})[0]["countryCode"] == "SDN"
        _, mcp_hn = registered_map["scrape_hackernews_hiring_launches"]
        assert mcp_hn({"mode": "WHO_IS_HIRING"})[0]["companyName"] == "Osean Labs K.K."
        _, mcp_formc = registered_map["scrape_sec_form_c_crowdfunding"]
        assert mcp_formc({"formFilter": "ALL_CROWDFUNDING"})[0]["issuerName"] == "Sherpa Healthy Inc."
        _, mcp_510k = registered_map["search_openfda_device_510k"]
        assert mcp_510k({"countryCode": "CN"})[0]["kNumber"] == "K260821"
        _, mcp_gecko = registered_map["fetch_geckoterminal_dex_pools"]
        assert mcp_gecko({"mode": "TRENDING"})[0]["baseSymbol"] == "BROK"
        _, mcp_kraken = registered_map["fetch_kraken_spot_markets"]
        assert mcp_kraken({"quoteCurrency": "USD"})[0]["wsname"] == "XBT/USD"
        _, mcp_orcid = registered_map["search_orcid_scholars"]
        assert mcp_orcid({"searchQuery": "crispr"})[0]["fullName"] == "Kevin Davies"
        _, mcp_zenodo = registered_map["search_zenodo_research"]
        assert mcp_zenodo({"searchQuery": "llm benchmark"})[0]["doi"] == "10.5281/zenodo.24547484"
        _, mcp_depsdev = registered_map["inspect_deps_dev_openssf"]
        assert mcp_depsdev({"ecosystem": "PYPI", "packages": ["pydantic"]})[0]["scorecardOverall"] == 6.8
        _, mcp_food = registered_map["search_openfda_food_recalls"]
        assert mcp_food({"classification": "Class I"})[0]["recallNumber"] == "H-0247-2027"
        _, mcp_nws = registered_map["fetch_nws_weather_alerts"]
        assert mcp_nws({"severity": "Severe"})[0]["event"] == "Winter Storm Warning"
        _, mcp_coinbase = registered_map["fetch_coinbase_spot_markets"]
        assert mcp_coinbase({"quoteCurrency": "USD"})[0]["productId"] == "BTC-USD"
        _, mcp_metar = registered_map["fetch_aviation_metar_weather"]
        assert mcp_metar({"airportCodes": ["KJFK"]})[0]["flightCategory"] == "VFR"
        _, mcp_form144 = registered_map["scrape_sec_form_144_sales"]
        assert mcp_form144({"formFilter": "ALL_144"})[0]["ticker"] == "TATT"
        _, mcp_ecb = registered_map["fetch_frankfurter_ecb_fx"]
        assert mcp_ecb({"baseCurrency": "USD"})[0]["pairCode"] == "USD/AUD"
        _, mcp_podcasts = registered_map["fetch_apple_podcasts_charts"]
        assert mcp_podcasts({"country": "us"})[0]["podcastName"] == "The Daily"
        _, mcp_rega = registered_map["scrape_sec_reg_a_offerings"]
        assert mcp_rega({"tierFilter": "Tier2"})[0]["totalAggregateOfferingUsd"] == 75000000
        _, mcp_nyfed = registered_map["fetch_nyfed_reference_rates"]
        assert mcp_nyfed({"rateType": "SOFR"})[0]["percentRate"] == 4.18
        _, mcp_kf = registered_map["fetch_kraken_futures_funding"]
        assert mcp_kf({"contractTag": "PERPETUAL"})[0]["symbol"] == "PF_XBTUSD"
        _, mcp_nport = registered_map["scrape_sec_nport_holdings"]
        assert mcp_nport({"dateRange": "30d"})[0]["cusip"] == "3133XGAY0"
        _, mcp_deribit = registered_map["fetch_deribit_options_iv"]
        assert mcp_deribit({"currency": "BTC"})[0]["instrumentName"] == "BTC-25DEC26-40000-P"
        _, mcp_packagist = registered_map["search_packagist_packages"]
        assert mcp_packagist({"searchQuery": "laravel"})[0]["packageName"] == "laravel/framework"
        _, mcp_ndc = registered_map["search_openfda_ndc_directory"]
        assert mcp_ndc({"productType": "ALL"})[0]["productNdc"] == "0074-7401"
        _, mcp_vet = registered_map["search_openfda_animal_vet_events"]
        assert mcp_vet({"species": "Dog"})[0]["reportId"] == "USA-USFDACVM-2026-US-035715"
        _, mcp_brew = registered_map["fetch_homebrew_cli_analytics"]
        assert mcp_brew({"packageKind": "FORMULA_ON_REQUEST"})[0]["packageName"] == "gh"
        _, mcp_ncen = registered_map["scrape_sec_ncen_fund_census"]
        assert mcp_ncen({"dateRange": "90d"})[0]["seriesId"] == "S000004390"
        _, mcp_treas = registered_map["fetch_treasury_debt_auctions"]
        assert mcp_treas({"securityType": "Bill"})[0]["cusip"] == "912797WF0"
        _, mcp_tri = registered_map["search_epa_tri_facilities"]
        assert mcp_tri({"stateAbbr": "PR"})[0]["triFacilityId"] == "00602BXTRF111CO"
        _, mcp_fdic_fail = registered_map["search_fdic_bank_failures"]
        assert mcp_fdic_fail({"minFailYear": 2000})[0]["bankName"] == "UNITED FIDELITY BANK FSB"
        _, mcp_nt = registered_map["scrape_sec_nt_late_filings"]
        assert mcp_nt({"formFilter": "ALL_NT"})[0]["ticker"] == "IHT"
        _, mcp_hex = registered_map["search_hex_elixir_packages"]
        assert mcp_hex({"sortBy": "RECENT_DOWNLOADS"})[0]["packageName"] == "jason"
        _, mcp_poly = registered_map["fetch_polymarket_prediction_markets"]
        assert mcp_poly({"marketStatus": "ACTIVE"})[0]["impliedYesProbPct"] == 82.5
        _, mcp_kalshi = registered_map["fetch_kalshi_prediction_markets"]
        assert mcp_kalshi({"status": "open"})[0]["ticker"] == "KXGOLDH-26DEC1714-T3715.99"
        _, mcp_25nse = registered_map["scrape_sec_25_nse_delistings"]
        assert mcp_25nse({"formFilter": "ALL_25"})[0]["issuerName"] == "Iridium Communications Inc."
        _, mcp_fda_drug = registered_map["search_openfda_drug_enforcement"]
        assert mcp_fda_drug({"classification": "Class II"})[0]["recallNumber"] == "D-0197-2027"
        _, mcp_tga = registered_map["fetch_treasury_tga_liquidity"]
        assert mcp_tga({"accountFilter": "TGA_CLOSING_ONLY"})[0]["openTodayMillionsUsd"] == 935705
        _, mcp_s3 = registered_map["scrape_sec_s3_shelf_registrations"]
        assert mcp_s3({"formFilter": "ALL_S3"})[0]["ticker"] == "AVRX"
        _, mcp_dev_rec = registered_map["search_openfda_device_recalls"]
        assert mcp_dev_rec({"recallStatus": "ALL"})[0]["productCode"] == "DQX"
        _, mcp_food_ae = registered_map["search_openfda_food_adverse_events"]
        assert mcp_food_ae({"outcomeFilter": "ALL"})[0]["reportNumber"] == "2026-CFS-010420"
        _, mcp_form15 = registered_map["scrape_sec_form_15_deregistrations"]
        assert mcp_form15({"formFilter": "ALL_15"})[0]["ticker"] == "PREM"
        _, mcp_nhtsa_cmp = registered_map["search_nhtsa_safety_complaints"]
        assert mcp_nhtsa_cmp({"make": "TESLA"})[0]["odiNumber"] == "11784862"
        _, mcp_uniprot = registered_map["search_uniprot_biotech_proteins"]
        assert mcp_uniprot({"organismId": 9606})[0]["primaryAccession"] == "A0A0C5B5G6"
        _, mcp_rw = registered_map["scrape_sec_rw_withdrawn_offerings"]
        assert mcp_rw({"formFilter": "ALL_RW_AW"})[0]["mentionsRule477"] is True
        _, mcp_tender = registered_map["scrape_sec_tender_offers_mna"]
        assert mcp_tender({"formFilter": "ALL_TENDER_MNA"})[0]["detectedOfferPriceText"] == "$2.70 per Share"
        _, mcp_labels = registered_map["search_openfda_drug_labels"]
        assert mcp_labels({"boxedWarningOnly": True})[0]["hasBoxedWarning"] is True
        _, mcp_fx = registered_map["fetch_treasury_rates_of_exchange"]
        assert mcp_fx({"country": "Australia"})[0]["exchangeRate"] == 1.435
        _, mcp_tides = registered_map["fetch_noaa_coops_marine_tides"]
        assert mcp_tides({"state": "HI"})[0]["stationName"] == "Honolulu"
        _, mcp_ncsr = registered_map["scrape_sec_ncsr_fund_reports"]
        assert mcp_ncsr({"formFilter": "ALL_NCSR"})[0]["ticker"] == "OCCI"
        _, mcp_openlib = registered_map["search_openlibrary_books_catalog"]
        assert mcp_openlib({"searchQuery": "artificial intelligence"})[0]["editionCount"] == 39
        _, mcp_f1 = registered_map["scrape_sec_f1_foreign_ipo"]
        assert mcp_f1({"formFilter": "F1_IPO_ONLY"})[0]["ticker"] == "MNDR"
        _, mcp_424b5 = registered_map["scrape_sec_424b5_equity_offerings"]
        assert mcp_424b5({"formFilter": "424B5_ONLY"})[0]["ticker"] == "LAES"
        _, mcp_datacite = registered_map["search_datacite_research_dois"]
        assert mcp_datacite({"resourceType": "dataset"})[0]["doi"] == "10.5281/zenodo.25338221"
        _, mcp_mempool = registered_map["fetch_mempool_bitcoin_network"]
        assert mcp_mempool({"datasetMode": "LIGHTNING_NODES"})[0]["entityName"] == "ACINQ"
        _, mcp_424b2 = registered_map["scrape_sec_424b2_structured_notes"]
        assert mcp_424b2({"dateRange": "7d"})[0]["detectedCusip"] == "06749TGQ6"
        _, mcp_rfc = registered_map["search_ietf_rfc_standards"]
        assert mcp_rfc({"searchQuery": "VPN"})[0]["rfcNumber"] == 10101
        _, mcp_s4 = registered_map["scrape_sec_s4_merger_registrations"]
        assert mcp_s4({"formFilter": "ALL_MA"})[0]["primaryTicker"] == "SUNE"
        _, mcp_stables = registered_map["fetch_defillama_stablecoins_liquidity"]
        assert mcp_stables({"pegType": "peggedUSD"})[0]["symbol"] == "USDT"
        _, mcp_avg_rates = registered_map["fetch_treasury_avg_interest_rates"]
        assert mcp_avg_rates({"securityTypeFilter": "Marketable"})[0]["avgInterestRatePct"] == 4.101
        _, mcp_spinoff = registered_map["scrape_sec_10_12b_corporate_spinoffs"]
        assert mcp_spinoff({"formFilter": "SPINOFF_10_12B"})[0]["mentionsSpinoffOrDistribution"] is True
        _, mcp_shortages = registered_map["search_openfda_drug_shortages"]
        assert mcp_shortages({"statusFilter": "Current"})[0]["packageNdc"] == "0406-8891-01"
        _, mcp_ghsa = registered_map["search_github_security_advisories"]
        assert mcp_ghsa({"severity": "critical"})[0]["ghsaId"] == "GHSA-qc22-rmgc-vg94"
        _, mcp_npx = registered_map["scrape_sec_npx_proxy_votes"]
        assert mcp_npx({"formFilter": "ALL_NPX"})[0]["managerName"] == "Aubrey Capital Management Ltd"
        _, mcp_cosmetic = registered_map["search_openfda_cosmetic_events"]
        assert mcp_cosmetic({"outcomeFilter": "Hospitalization"})[0]["reportNumber"] == "25739956"
        _, mcp_wb = registered_map["fetch_worldbank_macro_indicators"]
        assert mcp_wb({"indicatorPreset": "GDP_USD"})[0]["countryIso3Code"] == "USA"
        _, mcp_nmfp = registered_map["scrape_sec_nmfp_money_market"]
        assert mcp_nmfp({"formFilter": "ALL_NMFP"})[0]["fundCategory"] == "Government"
        _, mcp_incidents = registered_map["fetch_defillama_protocol_incidents"]
        assert mcp_incidents({"sortBy": "DATE_DESC"})[0]["protocolName"] == "Initia"
        _, mcp_tobacco = registered_map["search_openfda_tobacco_problems"]
        assert mcp_tobacco({"nonuserAffectedFilter": "No"})[0]["reportId"] == "2203777"
        _, mcp_yield_curve = registered_map["fetch_treasury_daily_yield_curve"]
        assert mcp_yield_curve({"sortBy": "DATE_DESC"})[0]["spread10Y2YBps"] == 19.0
        _, mcp_dex_vol = registered_map["fetch_defillama_dex_volumes"]
        assert mcp_dex_vol({"sortBy": "VOLUME_24H_DESC"})[0]["protocolSlug"] == "aero-slipstream"
        _, mcp_absee = registered_map["scrape_sec_absee_securitizations"]
        assert mcp_absee({"formFilter": "ALL_ABSEE"})[0]["detectedAssetClass"] == "Auto Loans/Leases"
        _, mcp_n2 = registered_map["scrape_sec_n2_closed_end_funds"]
        assert mcp_n2({"formFilter": "ALL_N2"})[0]["mentionsIntervalOrBdc"] is True
        _, mcp_swpc = registered_map["fetch_noaa_space_weather_alerts"]
        assert mcp_swpc({"alertKindFilter": "ALL"})[0]["severityScale"] == "G1"
        _, mcp_cran = registered_map["search_cran_r_packages_analytics"]
        assert mcp_cran({"period": "last-week"})[0]["packageName"] == "rlang"
        _, mcp_h15 = registered_map["fetch_fed_h15_interest_rates"]
        assert mcp_h15({"sortBy": "DATE_DESC"})[0]["spread10Y2YBps"] == 17.0
        _, mcp_f6 = registered_map["scrape_sec_f6_adr_depositary_receipts"]
        assert mcp_f6({"formFilter": "ALL_F6"})[0]["formType"] == "F-6 POS"
        _, mcp_reactome = registered_map["search_reactome_biotech_diseases"]
        assert mcp_reactome({"datasetMode": "DISEASES"})[0]["databaseName"] == "DOID"
        _, mcp_fees = registered_map["fetch_defillama_fees_revenue"]
        assert mcp_fees({"sortBy": "FEES_24H_DESC"})[0]["protocolSlug"] == "tether"
        _, mcp_497k = registered_map["scrape_sec_497k_fund_prospectuses"]
        assert mcp_497k({"dateRange": "7d"})[0]["detectedExpenseHint"] == "0.68%"
        _, mcp_buoys = registered_map["fetch_noaa_ndbc_marine_buoys"]
        assert mcp_buoys({"sortBy": "WAVE_HEIGHT_DESC"})[0]["waveHeightMeters"] == 8.5
        _, mcp_usgs_water = registered_map["fetch_usgs_water_streamflow"]
        assert mcp_usgs_water({"stateCode": "CA"})[0]["siteCode"] == "11425500"
        _, mcp_mts = registered_map["fetch_treasury_mts_outlays"]
        assert mcp_mts({"dataTypeFilter": "ALL"})[0]["classificationDesc"] == "Senate"
        _, mcp_opt = registered_map["fetch_defillama_options_volumes"]
        assert mcp_opt({"sortBy": "VOLUME_30D_DESC"})[0]["protocolSlug"] == "derive-v3-options"
        _, mcp_buybacks = registered_map["fetch_treasury_buybacks_operations"]
        assert mcp_buybacks({"operationTypeFilter": "ALL"})[0]["bidToAcceptRatio"] == pytest.approx(2.3084)
        _, mcp_n8f = registered_map["scrape_sec_n8f_fund_liquidations"]
        assert mcp_n8f({"formFilter": "ALL_N8F"})[0]["detectedDeregReason"] == "Liquidation"
        _, mcp_40f = registered_map["scrape_sec_40f_canadian_filings"]
        assert mcp_40f({"formFilter": "ALL_40F"})[0]["primaryTicker"] == "OGI"
        _, mcp_8a12b = registered_map["scrape_sec_8a12b_exchange_listings"]
        assert mcp_8a12b({"formFilter": "ALL_8A12B"})[0]["detectedExchange"] == "Cboe BZX"
        _, mcp_n14 = registered_map["scrape_sec_n14_fund_mergers"]
        assert mcp_n14({"formFilter": "ALL_N14"})[0]["mentionsReorgOrConversion"] is True
        _, mcp_hist_debt = registered_map["fetch_treasury_historical_debt"]
        assert mcp_hist_debt({"sortBy": "DATE_DESC"})[0]["fiscalYear"] == 2026
        _, mcp_s8 = registered_map["scrape_sec_s8_employee_equity_plans"]
        assert mcp_s8({"formFilter": "ALL_S8"})[0]["primaryTicker"] == "GOW"
        _, mcp_sigmet = registered_map["fetch_aviationweather_sigmet_hazards"]
        assert mcp_sigmet({"feedMode": "ALL_HAZARDS"})[0]["hazard"] == "VA"
        _, mcp_11k = registered_map["scrape_sec_11k_benefit_plan_reports"]
        assert mcp_11k({"formFilter": "ALL_11K"})[0]["mentions401kOrSavingsPlan"] is True
        _, mcp_dev_cls = registered_map["search_openfda_device_classification"]
        assert mcp_dev_cls({"deviceClassFilter": "1"})[0]["productCode"] == "NAC"
        _, mcp_pre14a = registered_map["scrape_sec_pre14a_proxy_contests"]
        assert mcp_pre14a({"formFilter": "ALL_PRE14A"})[0]["primaryTicker"] == "NINE"
        _, mcp_form3 = registered_map["scrape_sec_form3_initial_insiders"]
        assert mcp_form3({"formFilter": "ALL_FORM3"})[0]["issuerTicker"] == "CHGG"
        _, mcp_mspd = registered_map["fetch_treasury_mspd_debt_summary"]
        assert mcp_mspd({"securityTypeFilter": "ALL"})[0]["securityClassDesc"] == "Bills"
        _, mcp_sc14d9 = registered_map["scrape_sec_sc14d9_takeover_defense"]
        assert mcp_sc14d9({"formFilter": "ALL_14D9"})[0]["boardRecommendation"] == "AMENDMENT"
        _, mcp_penny = registered_map["fetch_treasury_debt_to_penny"]
        assert mcp_penny({"sortBy": "DATE_DESC"})[0]["totalPublicDebtTrillions"] == pytest.approx(40.8888)
        _, mcp_chains = registered_map["fetch_defillama_chains_tvl"]
        assert mcp_chains({"sortBy": "TVL_DESC"})[0]["tvlBillionsUsd"] == pytest.approx(32.2368)
        _, mcp_pma = registered_map["search_openfda_device_pma"]
        assert mcp_pma({"decisionCodeFilter": "APPR"})[0]["pmaNumber"] == "P180040"
        _, mcp_sd = registered_map["scrape_sec_sd_conflict_minerals"]
        assert mcp_sd({"formFilter": "ALL_SD"})[0]["mentionsConflictMinerals"] is True
        _, mcp_10ka = registered_map["scrape_sec_10ka_restatements"]
        assert mcp_10ka({"dateRange": "90d"})[0]["mentionsRestatementOrWeakness"] is True
        _, mcp_udi = registered_map["search_openfda_device_udi"]
        assert mcp_udi({"mriSafetyFilter": "MR_CONDITIONAL"})[0]["mriSafety"] == "MR Conditional"
        _, mcp_int = registered_map["fetch_treasury_interest_expense"]
        assert mcp_int({"expenseGroupFilter": "ALL"})[0]["monthExpenseBillionsUsd"] == pytest.approx(45.006)
        _, mcp_424b3 = registered_map["scrape_sec_424b3_merger_prospectuses"]
        assert mcp_424b3({"dateRange": "30d"})[0]["prospectusCategory"] == "PROSPECTUS_SUPPLEMENT"
        _, mcp_6k = registered_map["scrape_sec_6k_foreign_current_reports"]
        assert mcp_6k({"formFilter": "ALL_6K"})[0]["mentionsFinancialResults"] is True
        _, mcp_20f = registered_map["scrape_sec_20f_foreign_annual_reports"]
        assert mcp_20f({"formFilter": "ALL_20F"})[0]["accountingStandard"] == "IFRS"
        _, mcp_posam = registered_map["scrape_sec_posam_effective_amendments"]
        assert mcp_posam({"dateRange": "90d"})[0]["underlyingFormHint"] == "FORM_S3"
        _, mcp_424b4 = registered_map["scrape_sec_424b4_final_prospectuses"]
        assert mcp_424b4({"dateRange": "30d"})[0]["isIpoProspectus"] is True
        _, mcp_fwp = registered_map["scrape_sec_fwp_deal_prospectuses"]
        assert mcp_fwp({"dateRange": "7d"})[0]["dealCategory"] == "STRUCTURED_NOTE"
        _, mcp_stable_chains = registered_map["fetch_defillama_stablecoin_chains"]
        assert mcp_stable_chains({"sortBy": "SUPPLY_DESC"})[0]["dominanceSharePct"] == pytest.approx(46.4464)
        _, mcp_defm14a = registered_map["scrape_sec_defm14a_merger_proxies"]
        assert mcp_defm14a({"dateRange": "1y"})[0]["considerationSignal"] == "ALL_CASH"
        _, mcp_485bpos = registered_map["scrape_sec_485bpos_etf_prospectuses"]
        assert mcp_485bpos({"dateRange": "7d"})[0]["isEtfFiling"] is True
        _, mcp_mts_rcpt = registered_map["fetch_treasury_mts_receipts"]
        assert mcp_mts_rcpt({"detailOnly": True})[0]["classificationDesc"] == "Estate and Gift Taxes"
        _, mcp_s11 = registered_map["scrape_sec_s11_reit_registrations"]
        assert mcp_s11({"formFilter": "ALL_S11"})[0]["reitStrategyHint"] == "COMMERCIAL_OR_NET_LEASE"
        _, mcp_def14c = registered_map["scrape_sec_def14c_info_statements"]
        assert mcp_def14c({"dateRange": "90d"})[0]["actionCategory"] == "REVERSE_SPLIT_OR_REORG"
        _, mcp_f10 = registered_map["scrape_sec_f10_canadian_registrations"]
        assert mcp_f10({"formFilter": "ALL_F10"})[0]["isShelfProspectus"] is True
        _, mcp_24f2nt = registered_map["scrape_sec_24f2nt_fund_sales"]
        assert mcp_24f2nt({"formFilter": "ALL_24F2NT"})[0]["netSalesUsd"] == 1804882327
        _, mcp_x17a5 = registered_map["scrape_sec_x17a5_broker_dealers"]
        assert mcp_x17a5({"formFilter": "ALL_X17A5"})[0]["brokerDealerName"] == "ARC GROUP SECURITIES LLC"
        _, mcp_1k = registered_map["scrape_sec_1k_rega_annuals"]
        assert mcp_1k({"formFilter": "ALL_1K"})[0]["jurisdiction"] == "DE"
        _, mcp_10d = registered_map["scrape_sec_10d_abs_distributions"]
        assert mcp_10d({"formFilter": "ALL_10D"})[0]["hasPoolPerformanceData"] is True
        _, mcp_tips = registered_map["fetch_treasury_tips_cpi"]
        assert mcp_tips({"securityTerm": "10-Year"})[0]["cusip"] == "91282CRE3"
        _, mcp_unii = registered_map["search_openfda_substance_unii"]
        assert mcp_unii({"substanceClass": "chemical"})[0]["unii"] == "Q2S3LRG4YH"
        _, mcp_1u = registered_map["scrape_sec_1u_rega_events"]
        assert mcp_1u({"formFilter": "ALL_1U"})[0]["eventTopic"] == "FUNDAMENTAL_CHANGE"
        _, mcp_sched_debt = registered_map["fetch_treasury_schedules_fed_debt"]
        assert mcp_sched_debt({"debtHolderType": "ALL"})[0]["principalMilAmt"] == pytest.approx(32738422.0)
        _, mcp_stable_prices = registered_map["fetch_defillama_stablecoin_prices"]
        assert mcp_stable_prices({"sortBy": "DEVIATION_DESC"})[0]["isDepeggedFrom1Usd"] is True
        _, mcp_ma = registered_map["scrape_sec_ma_municipal_advisors"]
        assert mcp_ma({"formFilter": "ALL_MA"})[0]["firmCrdNumber"] == "6963"
        _, mcp_1z = registered_map["scrape_sec_1z_rega_exits"]
        assert mcp_1z({"formFilter": "ALL_1Z"})[0]["issuerName"] == "Central RoRo, LLC"
        _, mcp_ta2 = registered_map["scrape_sec_ta2_transfer_agents"]
        assert mcp_ta2({"formFilter": "ALL_TA2"})[0]["entityName"] == "Kimber Transfer Agency LLC"
        _, mcp_net_cost = registered_map["fetch_treasury_net_cost"]
        assert mcp_net_cost({"sortBy": "DATE_DESC"})[0]["netCostBilUsd"] == pytest.approx(1886.3)
        _, mcp_497 = registered_map["scrape_sec_497_fund_prospectuses"]
        assert mcp_497({"formFilter": "ALL_497"})[0]["mentionsEtfOrExpense"] is True
        _, mcp_cb = registered_map["scrape_sec_cb_crossborder_deals"]
        assert mcp_cb({"formFilter": "ALL_CB"})[0]["dealTypeHint"] == "EXCHANGE_OFFER"
        _, mcp_soma = registered_map["fetch_nyfed_soma_holdings"]
        assert mcp_soma({"securityType": "ALL"})[0]["cusip"] == "912828YS3"
        _, mcp_repo = registered_map["fetch_nyfed_repo_operations"]
        assert mcp_repo({"operationType": "ALL"})[0]["totalAmtAcceptedBilUsd"] == pytest.approx(19.502)
        _, mcp_485apos = registered_map["scrape_sec_485apos_etf_launches"]
        assert mcp_485apos({"dateRange": "90d"})[0]["mentionsEtfOrTickers"] is True
        _, mcp_dealers = registered_map["fetch_nyfed_primary_dealers"]
        assert mcp_dealers({"category": "ALL"})[0]["valueBilUsd"] == pytest.approx(3287.248)
        _, mcp_stable_flows = registered_map["fetch_defillama_stablecoin_flows"]
        assert mcp_stable_flows({"chain": "ALL"})[0]["totalAllPegsBilUsd"] == pytest.approx(282.1478)
        _, mcp_f3 = registered_map["scrape_sec_f3_foreign_shelves"]
        assert mcp_f3({"formFilter": "ALL_F3"})[0]["primaryTicker"] == "CNCK"
        _, mcp_tvl_hist = registered_map["fetch_defillama_tvl_history"]
        assert mcp_tvl_hist({"chain": "ALL"})[0]["tvlBilUsd"] == pytest.approx(59.459)
        _, mcp_s6 = registered_map["scrape_sec_s6_uit_trusts"]
        assert mcp_s6({"formFilter": "ALL_S6"})[0]["sponsorHint"] == "FIRST_TRUST"


# ---------------------------------------------------------------------------
# 6. CLI Tests (list, info, cost, export-csv)
# ---------------------------------------------------------------------------


def test_cli_list_info_cost_and_export_csv(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    # list (table)
    rc = cli_main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert APIFY_STORE_PROFILE_URL in out
    assert "sec-form-d-startup-leads" in out
    assert "devto-author-sponsor-leads" in out
    assert "sec-form4-insider-trading" in out
    assert "openfda-maude-device-events" in out
    assert "clinicaltrials-gov-biotech" in out
    assert "treasury-fiscal-debt" in out
    assert "openfda-fda-recalls-events" in out
    assert "gleif-corporate-lei-graph" in out
    assert "arxiv-ai-research-preprints" in out
    assert "openfda-drugs-approvals-nda" in out
    assert "sec-s1-ipo-filings" in out
    assert "usgs-earthquakes-catastrophe" in out
    assert "huggingface-models-spaces-intel" in out
    assert "osv-supply-chain-vuln-intel" in out
    assert "openfda-faers-drug-events" in out
    assert "npm-registry-maintainer-leads" in out
    assert "sec-10k-10q-filings" in out
    assert "pubchem-pharma-compounds" in out
    assert "sec-13d-activist-holdings" in out
    assert "crates-io-rust-ecosystem" in out
    assert "ror-research-org-graph" in out
    assert "sec-def14a-proxy-comp" in out
    assert "dockerhub-container-intel" in out
    assert "nuget-dotnet-packages" in out
    assert "nhtsa-vehicle-recalls" in out
    assert "wikimedia-brand-attention" in out
    assert "rubygems-maintainer-leads" in out
    assert "pypistats-python-downloads" in out
    assert "defillama-protocols-tvl" in out
    assert "nasa-eonet-natural-hazards" in out
    assert "dexscreener-token-pools" in out
    assert "imf-weo-macro-forecasts" in out
    assert "hackernews-yc-hiring-launches" in out
    assert "sec-form-c-crowdfunding" in out
    assert "openfda-device-510k" in out
    assert "geckoterminal-dex-pools" in out
    assert "kraken-spot-markets" in out
    assert "orcid-research-scholars" in out
    assert "zenodo-open-research" in out
    assert "deps-dev-openssf-intel" in out
    assert "openfda-food-enforcement" in out
    assert "nws-active-weather-alerts" in out
    assert "coinbase-spot-market" in out
    assert "aviationweather-metar-ops" in out
    assert "sec-form-144-insider-sales" in out
    assert "frankfurter-ecb-fx-rates" in out
    assert "apple-podcasts-top-charts" in out
    assert "sec-reg-a-offerings" in out
    assert "nyfed-reference-rates" in out
    assert "kraken-futures-funding" in out
    assert "sec-nport-fund-holdings" in out
    assert "deribit-crypto-options-iv" in out
    assert "packagist-php-packages" in out
    assert "openfda-ndc-directory" in out
    assert "openfda-animal-vet-events" in out
    assert "homebrew-cli-analytics" in out
    assert "sec-n-cen-fund-census" in out
    assert "treasury-debt-auctions" in out
    assert "epa-tri-facilities" in out
    assert "fdic-bank-failures" in out
    assert "sec-nt-late-filings" in out
    assert "hex-elixir-packages" in out
    assert "polymarket-prediction-markets" in out
    assert "kalshi-prediction-markets" in out
    assert "sec-25-nse-delistings" in out
    assert "openfda-drug-enforcement" in out
    assert "treasury-tga-liquidity" in out
    assert "sec-s3-shelf-registrations" in out
    assert "openfda-device-recalls" in out
    assert "openfda-food-adverse-events" in out
    assert "sec-form-15-deregistrations" in out
    assert "nhtsa-safety-complaints" in out
    assert "uniprot-biotech-proteins" in out
    assert "sec-rw-withdrawn-offerings" in out
    assert "sec-tender-offers-mna" in out
    assert "openfda-drug-labels" in out
    assert "treasury-rates-of-exchange" in out
    assert "noaa-coops-marine-tides" in out
    assert "sec-ncsr-fund-reports" in out
    assert "openlibrary-books-catalog" in out
    assert "sec-f1-foreign-ipo" in out
    assert "sec-424b5-equity-offerings" in out
    assert "datacite-research-dois" in out
    assert "mempool-bitcoin-network" in out
    assert "sec-424b2-structured-notes" in out
    assert "ietf-rfc-standards" in out
    assert "sec-s4-merger-registrations" in out
    assert "defillama-stablecoins-liquidity" in out
    assert "treasury-avg-interest-rates" in out
    assert "sec-10-12b-corporate-spinoffs" in out
    assert "openfda-drug-shortages" in out
    assert "github-security-advisories" in out
    assert "sec-n-px-proxy-votes" in out
    assert "openfda-cosmetic-events" in out
    assert "worldbank-macro-indicators" in out
    assert "sec-n-mfp-money-market" in out
    assert "defillama-protocol-incidents" in out
    assert "openfda-tobacco-problems" in out
    assert "treasury-daily-yield-curve" in out
    assert "defillama-dex-volumes" in out
    assert "sec-abs-ee-securitizations" in out
    assert "sec-n-2-closed-end-funds" in out
    assert "noaa-space-weather-alerts" in out
    assert "cran-r-packages-analytics" in out
    assert "fed-h15-interest-rates" in out
    assert "sec-f6-adr-depositary-receipts" in out
    assert "reactome-biotech-diseases" in out
    assert "defillama-fees-revenue" in out
    assert "sec-497k-fund-prospectuses" in out
    assert "noaa-ndbc-marine-buoys" in out
    assert "usgs-water-streamflow" in out
    assert "treasury-mts-outlays" in out
    assert "defillama-options-volumes" in out
    assert "treasury-buybacks-operations" in out
    assert "sec-n8f-fund-liquidations" in out
    assert "sec-40f-canadian-filings" in out
    assert "sec-8a12b-exchange-listings" in out
    assert "sec-n14-fund-mergers" in out
    assert "treasury-historical-debt" in out
    assert "sec-s8-employee-equity-plans" in out
    assert "aviationweather-sigmet-hazards" in out
    assert "sec-11k-benefit-plan-reports" in out
    assert "openfda-device-classification" in out
    assert "sec-pre14a-proxy-contests" in out
    assert "sec-form3-initial-insiders" in out
    assert "treasury-mspd-debt-summary" in out
    assert "sec-sc14d9-takeover-defense" in out
    assert "treasury-debt-to-penny" in out
    assert "defillama-chains-tvl" in out
    assert "openfda-device-pma" in out
    assert "sec-sd-conflict-minerals" in out
    assert "sec-10ka-restatements" in out
    assert "openfda-device-udi" in out
    assert "treasury-interest-expense" in out
    assert "sec-424b3-merger-prospectuses" in out
    assert "sec-6k-foreign-current-reports" in out
    assert "sec-20f-foreign-annual-reports" in out
    assert "sec-posam-effective-amendments" in out
    assert "sec-424b4-final-prospectuses" in out
    assert "sec-fwp-deal-prospectuses" in out
    assert "defillama-stablecoin-chains" in out
    assert "sec-defm14a-merger-proxies" in out
    assert "sec-485bpos-etf-prospectuses" in out
    assert "treasury-mts-receipts" in out
    assert "sec-s11-reit-registrations" in out
    assert "sec-def14c-info-statements" in out
    assert "sec-f10-canadian-registrations" in out
    assert "sec-24f2nt-fund-sales" in out
    assert "sec-x17a5-broker-dealers" in out
    assert "sec-1k-rega-annuals" in out
    assert "sec-10d-abs-distributions" in out
    assert "treasury-tips-cpi" in out
    assert "openfda-substance-unii" in out
    assert "sec-1u-rega-events" in out
    assert "treasury-schedules-fed-debt" in out
    assert "defillama-stablecoin-prices" in out
    assert "sec-ma-municipal-advisors" in out
    assert "sec-1z-rega-exits" in out
    assert "sec-ta2-transfer-agents" in out
    assert "treasury-net-cost" in out
    assert "sec-497-fund-prospectuses" in out
    assert "sec-cb-crossborder-deals" in out
    assert "nyfed-soma-holdings" in out
    assert "nyfed-repo-operations" in out
    assert "sec-485apos-etf-launches" in out
    assert "nyfed-primary-dealers" in out
    assert "defillama-stablecoin-flows" in out
    assert "sec-f3-foreign-shelves" in out
    assert "defillama-tvl-history" in out
    assert "sec-s6-uit-trusts" in out

    # list (--json)
    rc = cli_main(["list", "--json"])
    assert rc == 0
    catalog_json = json.loads(capsys.readouterr().out)
    assert len(catalog_json) == 308

    # info
    rc = cli_main(["info", "sec-form-d-startup-leads"])
    assert rc == 0
    info_out = capsys.readouterr().out
    assert "murmuring_booth~sec-form-d-startup-leads" in info_out
    assert "find_sec_form_d_startups" in info_out

    # cost
    rc = cli_main(["cost", "sec-form-d-startup-leads", "--items", "2000", "--json"])
    assert rc == 0
    cost_json = json.loads(capsys.readouterr().out)
    assert cost_json["estimated_cost_usd"] == pytest.approx(5.0)

    rc = cli_main(["cost", "sec-13f-hedge-fund-holdings", "--items", "1000", "--json"])
    assert rc == 0
    hard_cost_json = json.loads(capsys.readouterr().out)
    assert hard_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "clinicaltrials-gov-biotech", "--items", "1000", "--json"])
    assert rc == 0
    ct_cost_json = json.loads(capsys.readouterr().out)
    assert ct_cost_json["estimated_cost_usd"] == pytest.approx(4.0)

    rc = cli_main(["cost", "nih-reporter-biomed-grants", "--items", "1000", "--json"])
    assert rc == 0
    nih_cost_json = json.loads(capsys.readouterr().out)
    assert nih_cost_json["estimated_cost_usd"] == pytest.approx(2.5)

    rc = cli_main(["cost", "sec-13d-activist-holdings", "--items", "1000", "--json"])
    assert rc == 0
    sec_13d_cost_json = json.loads(capsys.readouterr().out)
    assert sec_13d_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-def14a-proxy-comp", "--items", "1000", "--json"])
    assert rc == 0
    sec_def14a_cost_json = json.loads(capsys.readouterr().out)
    assert sec_def14a_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "nhtsa-vehicle-recalls", "--items", "1000", "--json"])
    assert rc == 0
    nhtsa_cost_json = json.loads(capsys.readouterr().out)
    assert nhtsa_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "pypistats-python-downloads", "--items", "1000", "--json"])
    assert rc == 0
    pypi_cost_json = json.loads(capsys.readouterr().out)
    assert pypi_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "dexscreener-token-pools", "--items", "1000", "--json"])
    assert rc == 0
    dex_cost_json = json.loads(capsys.readouterr().out)
    assert dex_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "imf-weo-macro-forecasts", "--items", "1000", "--json"])
    assert rc == 0
    imf_cost_json = json.loads(capsys.readouterr().out)
    assert imf_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "hackernews-yc-hiring-launches", "--items", "1000", "--json"])
    assert rc == 0
    hn_cost_json = json.loads(capsys.readouterr().out)
    assert hn_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-form-c-crowdfunding", "--items", "1000", "--json"])
    assert rc == 0
    formc_cost_json = json.loads(capsys.readouterr().out)
    assert formc_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "openfda-device-510k", "--items", "1000", "--json"])
    assert rc == 0
    fda510k_cost_json = json.loads(capsys.readouterr().out)
    assert fda510k_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "geckoterminal-dex-pools", "--items", "1000", "--json"])
    assert rc == 0
    gecko_cost_json = json.loads(capsys.readouterr().out)
    assert gecko_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "kraken-spot-markets", "--items", "1000", "--json"])
    assert rc == 0
    kraken_cost_json = json.loads(capsys.readouterr().out)
    assert kraken_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "orcid-research-scholars", "--items", "1000", "--json"])
    assert rc == 0
    orcid_cost_json = json.loads(capsys.readouterr().out)
    assert orcid_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "zenodo-open-research", "--items", "1000", "--json"])
    assert rc == 0
    zenodo_cost_json = json.loads(capsys.readouterr().out)
    assert zenodo_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "deps-dev-openssf-intel", "--items", "1000", "--json"])
    assert rc == 0
    depsdev_cost_json = json.loads(capsys.readouterr().out)
    assert depsdev_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-food-enforcement", "--items", "1000", "--json"])
    assert rc == 0
    food_cost_json = json.loads(capsys.readouterr().out)
    assert food_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "nws-active-weather-alerts", "--items", "1000", "--json"])
    assert rc == 0
    nws_cost_json = json.loads(capsys.readouterr().out)
    assert nws_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "coinbase-spot-market", "--items", "1000", "--json"])
    assert rc == 0
    coinbase_cost_json = json.loads(capsys.readouterr().out)
    assert coinbase_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "aviationweather-metar-ops", "--items", "1000", "--json"])
    assert rc == 0
    metar_cost_json = json.loads(capsys.readouterr().out)
    assert metar_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-form-144-insider-sales", "--items", "1000", "--json"])
    assert rc == 0
    form144_cost_json = json.loads(capsys.readouterr().out)
    assert form144_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "frankfurter-ecb-fx-rates", "--items", "1000", "--json"])
    assert rc == 0
    fx_cost_json = json.loads(capsys.readouterr().out)
    assert fx_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "apple-podcasts-top-charts", "--items", "1000", "--json"])
    assert rc == 0
    podcasts_cost_json = json.loads(capsys.readouterr().out)
    assert podcasts_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-reg-a-offerings", "--items", "1000", "--json"])
    assert rc == 0
    rega_cost_json = json.loads(capsys.readouterr().out)
    assert rega_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "nyfed-reference-rates", "--items", "1000", "--json"])
    assert rc == 0
    nyfed_cost_json = json.loads(capsys.readouterr().out)
    assert nyfed_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "kraken-futures-funding", "--items", "1000", "--json"])
    assert rc == 0
    kf_cost_json = json.loads(capsys.readouterr().out)
    assert kf_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-nport-fund-holdings", "--items", "1000", "--json"])
    assert rc == 0
    nport_cost_json = json.loads(capsys.readouterr().out)
    assert nport_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "deribit-crypto-options-iv", "--items", "1000", "--json"])
    assert rc == 0
    deribit_cost_json = json.loads(capsys.readouterr().out)
    assert deribit_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "packagist-php-packages", "--items", "1000", "--json"])
    assert rc == 0
    packagist_cost_json = json.loads(capsys.readouterr().out)
    assert packagist_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-ndc-directory", "--items", "1000", "--json"])
    assert rc == 0
    ndc_cost_json = json.loads(capsys.readouterr().out)
    assert ndc_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-animal-vet-events", "--items", "1000", "--json"])
    assert rc == 0
    vet_cost_json = json.loads(capsys.readouterr().out)
    assert vet_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "homebrew-cli-analytics", "--items", "1000", "--json"])
    assert rc == 0
    brew_cost_json = json.loads(capsys.readouterr().out)
    assert brew_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-n-cen-fund-census", "--items", "1000", "--json"])
    assert rc == 0
    ncen_cost_json = json.loads(capsys.readouterr().out)
    assert ncen_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "treasury-debt-auctions", "--items", "1000", "--json"])
    assert rc == 0
    treasury_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "epa-tri-facilities", "--items", "1000", "--json"])
    assert rc == 0
    tri_cost_json = json.loads(capsys.readouterr().out)
    assert tri_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "fdic-bank-failures", "--items", "1000", "--json"])
    assert rc == 0
    fdic_fail_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_fail_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-nt-late-filings", "--items", "1000", "--json"])
    assert rc == 0
    nt_cost_json = json.loads(capsys.readouterr().out)
    assert nt_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "hex-elixir-packages", "--items", "1000", "--json"])
    assert rc == 0
    hex_cost_json = json.loads(capsys.readouterr().out)
    assert hex_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "polymarket-prediction-markets", "--items", "1000", "--json"])
    assert rc == 0
    poly_cost_json = json.loads(capsys.readouterr().out)
    assert poly_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "kalshi-prediction-markets", "--items", "1000", "--json"])
    assert rc == 0
    kalshi_cost_json = json.loads(capsys.readouterr().out)
    assert kalshi_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-25-nse-delistings", "--items", "1000", "--json"])
    assert rc == 0
    nse25_cost_json = json.loads(capsys.readouterr().out)
    assert nse25_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-drug-enforcement", "--items", "1000", "--json"])
    assert rc == 0
    fda_drug_cost_json = json.loads(capsys.readouterr().out)
    assert fda_drug_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-tga-liquidity", "--items", "1000", "--json"])
    assert rc == 0
    tga_cost_json = json.loads(capsys.readouterr().out)
    assert tga_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-s3-shelf-registrations", "--items", "1000", "--json"])
    assert rc == 0
    s3_cost_json = json.loads(capsys.readouterr().out)
    assert s3_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-device-recalls", "--items", "1000", "--json"])
    assert rc == 0
    dev_rec_cost_json = json.loads(capsys.readouterr().out)
    assert dev_rec_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-food-adverse-events", "--items", "1000", "--json"])
    assert rc == 0
    food_ae_cost_json = json.loads(capsys.readouterr().out)
    assert food_ae_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-form-15-deregistrations", "--items", "1000", "--json"])
    assert rc == 0
    form15_cost_json = json.loads(capsys.readouterr().out)
    assert form15_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "nhtsa-safety-complaints", "--items", "1000", "--json"])
    assert rc == 0
    nhtsa_cmp_cost_json = json.loads(capsys.readouterr().out)
    assert nhtsa_cmp_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "uniprot-biotech-proteins", "--items", "1000", "--json"])
    assert rc == 0
    uniprot_cost_json = json.loads(capsys.readouterr().out)
    assert uniprot_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-rw-withdrawn-offerings", "--items", "1000", "--json"])
    assert rc == 0
    rw_cost_json = json.loads(capsys.readouterr().out)
    assert rw_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-tender-offers-mna", "--items", "1000", "--json"])
    assert rc == 0
    tender_cost_json = json.loads(capsys.readouterr().out)
    assert tender_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "openfda-drug-labels", "--items", "1000", "--json"])
    assert rc == 0
    drug_labels_cost_json = json.loads(capsys.readouterr().out)
    assert drug_labels_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-rates-of-exchange", "--items", "1000", "--json"])
    assert rc == 0
    fx_rates_cost_json = json.loads(capsys.readouterr().out)
    assert fx_rates_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "noaa-coops-marine-tides", "--items", "1000", "--json"])
    assert rc == 0
    tides_cost_json = json.loads(capsys.readouterr().out)
    assert tides_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-ncsr-fund-reports", "--items", "1000", "--json"])
    assert rc == 0
    ncsr_cost_json = json.loads(capsys.readouterr().out)
    assert ncsr_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openlibrary-books-catalog", "--items", "1000", "--json"])
    assert rc == 0
    openlib_cost_json = json.loads(capsys.readouterr().out)
    assert openlib_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-f1-foreign-ipo", "--items", "1000", "--json"])
    assert rc == 0
    f1_cost_json = json.loads(capsys.readouterr().out)
    assert f1_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-424b5-equity-offerings", "--items", "1000", "--json"])
    assert rc == 0
    b5_cost_json = json.loads(capsys.readouterr().out)
    assert b5_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "datacite-research-dois", "--items", "1000", "--json"])
    assert rc == 0
    datacite_cost_json = json.loads(capsys.readouterr().out)
    assert datacite_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "mempool-bitcoin-network", "--items", "1000", "--json"])
    assert rc == 0
    mempool_cost_json = json.loads(capsys.readouterr().out)
    assert mempool_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-424b2-structured-notes", "--items", "1000", "--json"])
    assert rc == 0
    b2_cost_json = json.loads(capsys.readouterr().out)
    assert b2_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "ietf-rfc-standards", "--items", "1000", "--json"])
    assert rc == 0
    rfc_cost_json = json.loads(capsys.readouterr().out)
    assert rfc_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-s4-merger-registrations", "--items", "1000", "--json"])
    assert rc == 0
    s4_cost_json = json.loads(capsys.readouterr().out)
    assert s4_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "defillama-stablecoins-liquidity", "--items", "1000", "--json"])
    assert rc == 0
    stables_cost_json = json.loads(capsys.readouterr().out)
    assert stables_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-avg-interest-rates", "--items", "1000", "--json"])
    assert rc == 0
    avg_rates_cost_json = json.loads(capsys.readouterr().out)
    assert avg_rates_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-10-12b-corporate-spinoffs", "--items", "1000", "--json"])
    assert rc == 0
    spinoff_cost_json = json.loads(capsys.readouterr().out)
    assert spinoff_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-drug-shortages", "--items", "1000", "--json"])
    assert rc == 0
    shortages_cost_json = json.loads(capsys.readouterr().out)
    assert shortages_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "github-security-advisories", "--items", "1000", "--json"])
    assert rc == 0
    ghsa_cost_json = json.loads(capsys.readouterr().out)
    assert ghsa_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-n-px-proxy-votes", "--items", "1000", "--json"])
    assert rc == 0
    npx_cost_json = json.loads(capsys.readouterr().out)
    assert npx_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-cosmetic-events", "--items", "1000", "--json"])
    assert rc == 0
    cosmetic_cost_json = json.loads(capsys.readouterr().out)
    assert cosmetic_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "worldbank-macro-indicators", "--items", "1000", "--json"])
    assert rc == 0
    wb_cost_json = json.loads(capsys.readouterr().out)
    assert wb_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-n-mfp-money-market", "--items", "1000", "--json"])
    assert rc == 0
    nmfp_cost_json = json.loads(capsys.readouterr().out)
    assert nmfp_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "defillama-protocol-incidents", "--items", "1000", "--json"])
    assert rc == 0
    incidents_cost_json = json.loads(capsys.readouterr().out)
    assert incidents_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-tobacco-problems", "--items", "1000", "--json"])
    assert rc == 0
    tobacco_cost_json = json.loads(capsys.readouterr().out)
    assert tobacco_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-daily-yield-curve", "--items", "1000", "--json"])
    assert rc == 0
    yc_cost_json = json.loads(capsys.readouterr().out)
    assert yc_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-dex-volumes", "--items", "1000", "--json"])
    assert rc == 0
    dex_vol_cost_json = json.loads(capsys.readouterr().out)
    assert dex_vol_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-abs-ee-securitizations", "--items", "1000", "--json"])
    assert rc == 0
    absee_cost_json = json.loads(capsys.readouterr().out)
    assert absee_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-n-2-closed-end-funds", "--items", "1000", "--json"])
    assert rc == 0
    n2_cost_json = json.loads(capsys.readouterr().out)
    assert n2_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "noaa-space-weather-alerts", "--items", "1000", "--json"])
    assert rc == 0
    swpc_cost_json = json.loads(capsys.readouterr().out)
    assert swpc_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "cran-r-packages-analytics", "--items", "1000", "--json"])
    assert rc == 0
    cran_cost_json = json.loads(capsys.readouterr().out)
    assert cran_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "fed-h15-interest-rates", "--items", "1000", "--json"])
    assert rc == 0
    h15_cost_json = json.loads(capsys.readouterr().out)
    assert h15_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-f6-adr-depositary-receipts", "--items", "1000", "--json"])
    assert rc == 0
    f6_cost_json = json.loads(capsys.readouterr().out)
    assert f6_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "reactome-biotech-diseases", "--items", "1000", "--json"])
    assert rc == 0
    reactome_cost_json = json.loads(capsys.readouterr().out)
    assert reactome_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-fees-revenue", "--items", "1000", "--json"])
    assert rc == 0
    fees_cost_json = json.loads(capsys.readouterr().out)
    assert fees_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-497k-fund-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    p497k_cost_json = json.loads(capsys.readouterr().out)
    assert p497k_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "noaa-ndbc-marine-buoys", "--items", "1000", "--json"])
    assert rc == 0
    buoys_cost_json = json.loads(capsys.readouterr().out)
    assert buoys_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "usgs-water-streamflow", "--items", "1000", "--json"])
    assert rc == 0
    usgs_water_cost_json = json.loads(capsys.readouterr().out)
    assert usgs_water_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-mts-outlays", "--items", "1000", "--json"])
    assert rc == 0
    mts_cost_json = json.loads(capsys.readouterr().out)
    assert mts_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-options-volumes", "--items", "1000", "--json"])
    assert rc == 0
    options_cost_json = json.loads(capsys.readouterr().out)
    assert options_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-buybacks-operations", "--items", "1000", "--json"])
    assert rc == 0
    buybacks_cost_json = json.loads(capsys.readouterr().out)
    assert buybacks_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-n8f-fund-liquidations", "--items", "1000", "--json"])
    assert rc == 0
    n8f_cost_json = json.loads(capsys.readouterr().out)
    assert n8f_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-40f-canadian-filings", "--items", "1000", "--json"])
    assert rc == 0
    f40_cost_json = json.loads(capsys.readouterr().out)
    assert f40_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-8a12b-exchange-listings", "--items", "1000", "--json"])
    assert rc == 0
    f8a12b_cost_json = json.loads(capsys.readouterr().out)
    assert f8a12b_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-n14-fund-mergers", "--items", "1000", "--json"])
    assert rc == 0
    n14_cost_json = json.loads(capsys.readouterr().out)
    assert n14_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-historical-debt", "--items", "1000", "--json"])
    assert rc == 0
    hist_debt_cost_json = json.loads(capsys.readouterr().out)
    assert hist_debt_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-s8-employee-equity-plans", "--items", "1000", "--json"])
    assert rc == 0
    s8_cost_json = json.loads(capsys.readouterr().out)
    assert s8_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "aviationweather-sigmet-hazards", "--items", "1000", "--json"])
    assert rc == 0
    sigmet_cost_json = json.loads(capsys.readouterr().out)
    assert sigmet_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-11k-benefit-plan-reports", "--items", "1000", "--json"])
    assert rc == 0
    f11k_cost_json = json.loads(capsys.readouterr().out)
    assert f11k_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-device-classification", "--items", "1000", "--json"])
    assert rc == 0
    dev_cls_cost_json = json.loads(capsys.readouterr().out)
    assert dev_cls_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-pre14a-proxy-contests", "--items", "1000", "--json"])
    assert rc == 0
    pre14a_cost_json = json.loads(capsys.readouterr().out)
    assert pre14a_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-form3-initial-insiders", "--items", "1000", "--json"])
    assert rc == 0
    form3_cost_json = json.loads(capsys.readouterr().out)
    assert form3_cost_json["estimated_cost_usd"] == pytest.approx(3.5)

    rc = cli_main(["cost", "treasury-mspd-debt-summary", "--items", "1000", "--json"])
    assert rc == 0
    mspd_cost_json = json.loads(capsys.readouterr().out)
    assert mspd_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-sc14d9-takeover-defense", "--items", "1000", "--json"])
    assert rc == 0
    sc14d9_cost_json = json.loads(capsys.readouterr().out)
    assert sc14d9_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-debt-to-penny", "--items", "1000", "--json"])
    assert rc == 0
    penny_cost_json = json.loads(capsys.readouterr().out)
    assert penny_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-chains-tvl", "--items", "1000", "--json"])
    assert rc == 0
    chains_cost_json = json.loads(capsys.readouterr().out)
    assert chains_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-device-pma", "--items", "1000", "--json"])
    assert rc == 0
    pma_cost_json = json.loads(capsys.readouterr().out)
    assert pma_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-sd-conflict-minerals", "--items", "1000", "--json"])
    assert rc == 0
    sd_cost_json = json.loads(capsys.readouterr().out)
    assert sd_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-10ka-restatements", "--items", "1000", "--json"])
    assert rc == 0
    k10a_cost_json = json.loads(capsys.readouterr().out)
    assert k10a_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "openfda-device-udi", "--items", "1000", "--json"])
    assert rc == 0
    udi_cost_json = json.loads(capsys.readouterr().out)
    assert udi_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "treasury-interest-expense", "--items", "1000", "--json"])
    assert rc == 0
    int_cost_json = json.loads(capsys.readouterr().out)
    assert int_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-424b3-merger-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    b3_cost_json = json.loads(capsys.readouterr().out)
    assert b3_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-6k-foreign-current-reports", "--items", "1000", "--json"])
    assert rc == 0
    k6_cost_json = json.loads(capsys.readouterr().out)
    assert k6_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-20f-foreign-annual-reports", "--items", "1000", "--json"])
    assert rc == 0
    f20_cost_json = json.loads(capsys.readouterr().out)
    assert f20_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-posam-effective-amendments", "--items", "1000", "--json"])
    assert rc == 0
    posam_cost_json = json.loads(capsys.readouterr().out)
    assert posam_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-424b4-final-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    b4_cost_json = json.loads(capsys.readouterr().out)
    assert b4_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-fwp-deal-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    fwp_cost_json = json.loads(capsys.readouterr().out)
    assert fwp_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "defillama-stablecoin-chains", "--items", "1000", "--json"])
    assert rc == 0
    stable_chains_cost_json = json.loads(capsys.readouterr().out)
    assert stable_chains_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-defm14a-merger-proxies", "--items", "1000", "--json"])
    assert rc == 0
    defm14a_cost_json = json.loads(capsys.readouterr().out)
    assert defm14a_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-485bpos-etf-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    bpos_cost_json = json.loads(capsys.readouterr().out)
    assert bpos_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-mts-receipts", "--items", "1000", "--json"])
    assert rc == 0
    mts_rcpt_cost_json = json.loads(capsys.readouterr().out)
    assert mts_rcpt_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-s11-reit-registrations", "--items", "1000", "--json"])
    assert rc == 0
    s11_cost_json = json.loads(capsys.readouterr().out)
    assert s11_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-def14c-info-statements", "--items", "1000", "--json"])
    assert rc == 0
    def14c_cost_json = json.loads(capsys.readouterr().out)
    assert def14c_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-f10-canadian-registrations", "--items", "1000", "--json"])
    assert rc == 0
    f10_cost_json = json.loads(capsys.readouterr().out)
    assert f10_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-24f2nt-fund-sales", "--items", "1000", "--json"])
    assert rc == 0
    f24f2nt_cost_json = json.loads(capsys.readouterr().out)
    assert f24f2nt_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-x17a5-broker-dealers", "--items", "1000", "--json"])
    assert rc == 0
    x17a5_cost_json = json.loads(capsys.readouterr().out)
    assert x17a5_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-1k-rega-annuals", "--items", "1000", "--json"])
    assert rc == 0
    k1_cost_json = json.loads(capsys.readouterr().out)
    assert k1_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-10d-abs-distributions", "--items", "1000", "--json"])
    assert rc == 0
    d10_cost_json = json.loads(capsys.readouterr().out)
    assert d10_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-tips-cpi", "--items", "1000", "--json"])
    assert rc == 0
    tips_cost_json = json.loads(capsys.readouterr().out)
    assert tips_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "openfda-substance-unii", "--items", "1000", "--json"])
    assert rc == 0
    unii_cost_json = json.loads(capsys.readouterr().out)
    assert unii_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-1u-rega-events", "--items", "1000", "--json"])
    assert rc == 0
    u1_cost_json = json.loads(capsys.readouterr().out)
    assert u1_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-schedules-fed-debt", "--items", "1000", "--json"])
    assert rc == 0
    sched_debt_cost_json = json.loads(capsys.readouterr().out)
    assert sched_debt_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-stablecoin-prices", "--items", "1000", "--json"])
    assert rc == 0
    stable_prices_cost_json = json.loads(capsys.readouterr().out)
    assert stable_prices_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-ma-municipal-advisors", "--items", "1000", "--json"])
    assert rc == 0
    ma_cost_json = json.loads(capsys.readouterr().out)
    assert ma_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-1z-rega-exits", "--items", "1000", "--json"])
    assert rc == 0
    z1_cost_json = json.loads(capsys.readouterr().out)
    assert z1_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-ta2-transfer-agents", "--items", "1000", "--json"])
    assert rc == 0
    ta2_cost_json = json.loads(capsys.readouterr().out)
    assert ta2_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "treasury-net-cost", "--items", "1000", "--json"])
    assert rc == 0
    net_cost_json = json.loads(capsys.readouterr().out)
    assert net_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-497-fund-prospectuses", "--items", "1000", "--json"])
    assert rc == 0
    p497_cost_json = json.loads(capsys.readouterr().out)
    assert p497_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "sec-cb-crossborder-deals", "--items", "1000", "--json"])
    assert rc == 0
    cb_cost_json = json.loads(capsys.readouterr().out)
    assert cb_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "nyfed-soma-holdings", "--items", "1000", "--json"])
    assert rc == 0
    soma_cost_json = json.loads(capsys.readouterr().out)
    assert soma_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "nyfed-repo-operations", "--items", "1000", "--json"])
    assert rc == 0
    repo_cost_json = json.loads(capsys.readouterr().out)
    assert repo_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-485apos-etf-launches", "--items", "1000", "--json"])
    assert rc == 0
    p485a_cost_json = json.loads(capsys.readouterr().out)
    assert p485a_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "nyfed-primary-dealers", "--items", "1000", "--json"])
    assert rc == 0
    dealers_cost_json = json.loads(capsys.readouterr().out)
    assert dealers_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "defillama-stablecoin-flows", "--items", "1000", "--json"])
    assert rc == 0
    stable_flows_cost_json = json.loads(capsys.readouterr().out)
    assert stable_flows_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-f3-foreign-shelves", "--items", "1000", "--json"])
    assert rc == 0
    f3_cost_json = json.loads(capsys.readouterr().out)
    assert f3_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", "defillama-tvl-history", "--items", "1000", "--json"])
    assert rc == 0
    tvl_hist_cost_json = json.loads(capsys.readouterr().out)
    assert tvl_hist_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", "sec-s6-uit-trusts", "--items", "1000", "--json"])
    assert rc == 0
    s6_cost_json = json.loads(capsys.readouterr().out)
    assert s6_cost_json["estimated_cost_usd"] == pytest.approx(3.0)


    rc = cli_main(["cost", 'sec-n54a-bdc-elections', "--items", "1000", "--json"])
    assert rc == 0
    sec_n54a_bdc_elections_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n54a_bdc_elections_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'hyperliquid-perps-funding', "--items", "1000", "--json"])
    assert rc == 0
    hyperliquid_perps_funding_cost_json = json.loads(capsys.readouterr().out)
    assert hyperliquid_perps_funding_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'defillama-dex-aggregators', "--items", "1000", "--json"])
    assert rc == 0
    defillama_dex_aggregators_cost_json = json.loads(capsys.readouterr().out)
    assert defillama_dex_aggregators_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-gold-reserves', "--items", "1000", "--json"])
    assert rc == 0
    treasury_gold_reserves_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_gold_reserves_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-balance-sheets', "--items", "1000", "--json"])
    assert rc == 0
    treasury_balance_sheets_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_balance_sheets_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'defillama-bridge-aggregators', "--items", "1000", "--json"])
    assert rc == 0
    defillama_bridge_aggregators_cost_json = json.loads(capsys.readouterr().out)
    assert defillama_bridge_aggregators_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-n1a-fund-registrations', "--items", "1000", "--json"])
    assert rc == 0
    sec_n1a_fund_registrations_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n1a_fund_registrations_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-atsn-dark-pools', "--items", "1000", "--json"])
    assert rc == 0
    sec_atsn_dark_pools_cost_json = json.loads(capsys.readouterr().out)
    assert sec_atsn_dark_pools_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'okx-perps-open-interest', "--items", "1000", "--json"])
    assert rc == 0
    okx_perps_open_interest_cost_json = json.loads(capsys.readouterr().out)
    assert okx_perps_open_interest_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-n8a-investment-companies', "--items", "1000", "--json"])
    assert rc == 0
    sec_n8a_investment_companies_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n8a_investment_companies_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'dydx-perps-markets', "--items", "1000", "--json"])
    assert rc == 0
    dydx_perps_markets_cost_json = json.loads(capsys.readouterr().out)
    assert dydx_perps_markets_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'hyperliquid-spot-markets', "--items", "1000", "--json"])
    assert rc == 0
    hyperliquid_spot_markets_cost_json = json.loads(capsys.readouterr().out)
    assert hyperliquid_spot_markets_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'openfda-historical-notices', "--items", "1000", "--json"])
    assert rc == 0
    openfda_historical_notices_cost_json = json.loads(capsys.readouterr().out)
    assert openfda_historical_notices_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'gitlab-oss-projects', "--items", "1000", "--json"])
    assert rc == 0
    gitlab_oss_projects_cost_json = json.loads(capsys.readouterr().out)
    assert gitlab_oss_projects_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'okx-spot-markets', "--items", "1000", "--json"])
    assert rc == 0
    okx_spot_markets_cost_json = json.loads(capsys.readouterr().out)
    assert okx_spot_markets_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-sb-value', "--items", "1000", "--json"])
    assert rc == 0
    treasury_sb_value_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_sb_value_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-n4-variable-annuities', "--items", "1000", "--json"])
    assert rc == 0
    sec_n4_variable_annuities_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n4_variable_annuities_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'fdic-branch-deposits', "--items", "1000", "--json"])
    assert rc == 0
    fdic_branch_deposits_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_branch_deposits_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'fdic-bank-branches', "--items", "1000", "--json"])
    assert rc == 0
    fdic_bank_branches_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_bank_branches_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'fdic-bank-mergers', "--items", "1000", "--json"])
    assert rc == 0
    fdic_bank_mergers_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_bank_mergers_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'worldbank-development-projects', "--items", "1000", "--json"])
    assert rc == 0
    worldbank_development_projects_cost_json = json.loads(capsys.readouterr().out)
    assert worldbank_development_projects_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-10qa-restatements', "--items", "1000", "--json"])
    assert rc == 0
    sec_10qa_restatements_cost_json = json.loads(capsys.readouterr().out)
    assert sec_10qa_restatements_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-n6-variable-life', "--items", "1000", "--json"])
    assert rc == 0
    sec_n6_variable_life_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n6_variable_life_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'nyfed-securities-lending', "--items", "1000", "--json"])
    assert rc == 0
    nyfed_securities_lending_cost_json = json.loads(capsys.readouterr().out)
    assert nyfed_securities_lending_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-15f12b-foreign-exits', "--items", "1000", "--json"])
    assert rc == 0
    sec_15f12b_foreign_exits_cost_json = json.loads(capsys.readouterr().out)
    assert sec_15f12b_foreign_exits_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mspd-cusips', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mspd_cusips_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mspd_cusips_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'fdic-bank-demographics', "--items", "1000", "--json"])
    assert rc == 0
    fdic_bank_demographics_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_bank_demographics_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-posasr-shelf-amendments', "--items", "1000", "--json"])
    assert rc == 0
    sec_posasr_shelf_amendments_cost_json = json.loads(capsys.readouterr().out)
    assert sec_posasr_shelf_amendments_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'defillama-lsd-staking', "--items", "1000", "--json"])
    assert rc == 0
    defillama_lsd_staking_cost_json = json.loads(capsys.readouterr().out)
    assert defillama_lsd_staking_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-abs15g-securitizations', "--items", "1000", "--json"])
    assert rc == 0
    sec_abs15g_securitizations_cost_json = json.loads(capsys.readouterr().out)
    assert sec_abs15g_securitizations_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mspd-debt-limit', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mspd_debt_limit_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mspd_debt_limit_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-424b1-prospectuses', "--items", "1000", "--json"])
    assert rc == 0
    sec_424b1_prospectuses_cost_json = json.loads(capsys.readouterr().out)
    assert sec_424b1_prospectuses_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-f8-f80-canadian-ma', "--items", "1000", "--json"])
    assert rc == 0
    sec_f8_f80_canadian_ma_cost_json = json.loads(capsys.readouterr().out)
    assert sec_f8_f80_canadian_ma_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-13fnt-institutional-notices', "--items", "1000", "--json"])
    assert rc == 0
    sec_13fnt_institutional_notices_cost_json = json.loads(capsys.readouterr().out)
    assert sec_13fnt_institutional_notices_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-sf1-sf3-securitizations', "--items", "1000", "--json"])
    assert rc == 0
    sec_sf1_sf3_securitizations_cost_json = json.loads(capsys.readouterr().out)
    assert sec_sf1_sf3_securitizations_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-424b8-abs-prospectuses', "--items", "1000", "--json"])
    assert rc == 0
    sec_424b8_abs_prospectuses_cost_json = json.loads(capsys.readouterr().out)
    assert sec_424b8_abs_prospectuses_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-485bxt-etf-delays', "--items", "1000", "--json"])
    assert rc == 0
    sec_485bxt_etf_delays_cost_json = json.loads(capsys.readouterr().out)
    assert sec_485bxt_etf_delays_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mts-summary', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_summary_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_summary_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'epa-ghg-emissions-facilities', "--items", "1000", "--json"])
    assert rc == 0
    epa_ghg_emissions_facilities_cost_json = json.loads(capsys.readouterr().out)
    assert epa_ghg_emissions_facilities_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'usgs-monitoring-locations', "--items", "1000", "--json"])
    assert rc == 0
    usgs_monitoring_locations_cost_json = json.loads(capsys.readouterr().out)
    assert usgs_monitoring_locations_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-497vpi-annuity-prospectuses', "--items", "1000", "--json"])
    assert rc == 0
    sec_497vpi_annuity_prospectuses_cost_json = json.loads(capsys.readouterr().out)
    assert sec_497vpi_annuity_prospectuses_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-dts-cash-flows', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_cash_flows_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_cash_flows_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mspd-strips', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mspd_strips_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mspd_strips_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'fdic-bank-industry-summary', "--items", "1000", "--json"])
    assert rc == 0
    fdic_bank_industry_summary_cost_json = json.loads(capsys.readouterr().out)
    assert fdic_bank_industry_summary_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-n23c-interval-funds', "--items", "1000", "--json"])
    assert rc == 0
    sec_n23c_interval_funds_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n23c_interval_funds_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-40app-exemptive-relief', "--items", "1000", "--json"])
    assert rc == 0
    sec_40app_exemptive_relief_cost_json = json.loads(capsys.readouterr().out)
    assert sec_40app_exemptive_relief_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-dts-public-debt-ops', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_public_debt_ops_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_public_debt_ops_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'bis-central-bank-fx', "--items", "1000", "--json"])
    assert rc == 0
    bis_central_bank_fx_cost_json = json.loads(capsys.readouterr().out)
    assert bis_central_bank_fx_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-pos462b-upsize-offerings', "--items", "1000", "--json"])
    assert rc == 0
    sec_pos462b_upsize_offerings_cost_json = json.loads(capsys.readouterr().out)
    assert sec_pos462b_upsize_offerings_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-40-17f2-custody-audits', "--items", "1000", "--json"])
    assert rc == 0
    sec_40_17f2_custody_audits_cost_json = json.loads(capsys.readouterr().out)
    assert sec_40_17f2_custody_audits_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'nyfed-treasury-operations', "--items", "1000", "--json"])
    assert rc == 0
    nyfed_treasury_operations_cost_json = json.loads(capsys.readouterr().out)
    assert nyfed_treasury_operations_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'ecb-euro-yield-curve', "--items", "1000", "--json"])
    assert rc == 0
    ecb_euro_yield_curve_cost_json = json.loads(capsys.readouterr().out)
    assert ecb_euro_yield_curve_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'ecb-estr-benchmark', "--items", "1000", "--json"])
    assert rc == 0
    ecb_estr_benchmark_cost_json = json.loads(capsys.readouterr().out)
    assert ecb_estr_benchmark_cost_json["estimated_cost_usd"] == pytest.approx(2.0)


    rc = cli_main(["cost", 'treasury-dts-tax-refunds', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_tax_refunds_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_tax_refunds_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-mai-muni-reps', "--items", "1000", "--json"])
    assert rc == 0
    sec_mai_muni_reps_cost_json = json.loads(capsys.readouterr().out)
    assert sec_mai_muni_reps_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-n8b2-uit-registrations', "--items", "1000", "--json"])
    assert rc == 0
    sec_n8b2_uit_registrations_cost_json = json.loads(capsys.readouterr().out)
    assert sec_n8b2_uit_registrations_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-t3-trust-indentures', "--items", "1000", "--json"])
    assert rc == 0
    sec_t3_trust_indentures_cost_json = json.loads(capsys.readouterr().out)
    assert sec_t3_trust_indentures_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-253g-rega-supplements', "--items", "1000", "--json"])
    assert rc == 0
    sec_253g_rega_supplements_cost_json = json.loads(capsys.readouterr().out)
    assert sec_253g_rega_supplements_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mts-financing', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_financing_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_financing_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-s3d-drip-plans', "--items", "1000", "--json"])
    assert rc == 0
    sec_s3d_drip_plans_cost_json = json.loads(capsys.readouterr().out)
    assert sec_s3d_drip_plans_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-dts-tax-deposits', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_tax_deposits_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_tax_deposits_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mspd-debt-held-public', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mspd_debt_held_public_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mspd_debt_held_public_cost_json["estimated_cost_usd"] == pytest.approx(2.0)


    rc = cli_main(["cost", 'sec-form5-annual-insiders', "--items", "1000", "--json"])
    assert rc == 0
    sec_form5_annual_insiders_cost_json = json.loads(capsys.readouterr().out)
    assert sec_form5_annual_insiders_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-424b7-resale-prospectuses', "--items", "1000", "--json"])
    assert rc == 0
    sec_424b7_resale_prospectuses_cost_json = json.loads(capsys.readouterr().out)
    assert sec_424b7_resale_prospectuses_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-dts-debt-limit', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_debt_limit_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_debt_limit_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-dts-cash-investments', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_cash_investments_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_cash_investments_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mts-budget-results', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_budget_results_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_budget_results_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-delam-ipo-delays', "--items", "1000", "--json"])
    assert rc == 0
    sec_delam_ipo_delays_cost_json = json.loads(capsys.readouterr().out)
    assert sec_delam_ipo_delays_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-18k-sovereign-debt', "--items", "1000", "--json"])
    assert rc == 0
    sec_18k_sovereign_debt_cost_json = json.loads(capsys.readouterr().out)
    assert sec_18k_sovereign_debt_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-497ad-fund-ads', "--items", "1000", "--json"])
    assert rc == 0
    sec_497ad_fund_ads_cost_json = json.loads(capsys.readouterr().out)
    assert sec_497ad_fund_ads_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mts-receipts-outlays', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_receipts_outlays_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_receipts_outlays_cost_json["estimated_cost_usd"] == pytest.approx(2.0)


    rc = cli_main(["cost", 'sec-425-merger-communications', "--items", "1000", "--json"])
    assert rc == 0
    sec_425_merger_communications_cost_json = json.loads(capsys.readouterr().out)
    assert sec_425_merger_communications_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-mts-monthly-flow', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_monthly_flow_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_monthly_flow_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-savings-bonds-pcs', "--items", "1000", "--json"])
    assert rc == 0
    treasury_savings_bonds_pcs_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_savings_bonds_pcs_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-posex-exhibit-amendments', "--items", "1000", "--json"])
    assert rc == 0
    sec_posex_exhibit_amendments_cost_json = json.loads(capsys.readouterr().out)
    assert sec_posex_exhibit_amendments_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-aw-amendment-withdrawals', "--items", "1000", "--json"])
    assert rc == 0
    sec_aw_amendment_withdrawals_cost_json = json.loads(capsys.readouterr().out)
    assert sec_aw_amendment_withdrawals_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-title-xii-advances', "--items", "1000", "--json"])
    assert rc == 0
    treasury_title_xii_advances_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_title_xii_advances_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-497j-fund-certifications', "--items", "1000", "--json"])
    assert rc == 0
    sec_497j_fund_certifications_cost_json = json.loads(capsys.readouterr().out)
    assert sec_497j_fund_certifications_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-40-24b2-fund-literature', "--items", "1000", "--json"])
    assert rc == 0
    sec_40_24b2_fund_literature_cost_json = json.loads(capsys.readouterr().out)
    assert sec_40_24b2_fund_literature_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-slgs-muni-securities', "--items", "1000", "--json"])
    assert rc == 0
    treasury_slgs_muni_securities_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_slgs_muni_securities_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-ncsrs-semiannual-reports', "--items", "1000", "--json"])
    assert rc == 0
    sec_ncsrs_semiannual_reports_cost_json = json.loads(capsys.readouterr().out)
    assert sec_ncsrs_semiannual_reports_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-1sa-rega-semiannuals', "--items", "1000", "--json"])
    assert rc == 0
    sec_1sa_rega_semiannuals_cost_json = json.loads(capsys.readouterr().out)
    assert sec_1sa_rega_semiannuals_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-securities-redemptions', "--items", "1000", "--json"])
    assert rc == 0
    treasury_securities_redemptions_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_securities_redemptions_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'sec-car-regcf-annuals', "--items", "1000", "--json"])
    assert rc == 0
    sec_car_regcf_annuals_cost_json = json.loads(capsys.readouterr().out)
    assert sec_car_regcf_annuals_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'sec-ta1-transfer-agents', "--items", "1000", "--json"])
    assert rc == 0
    sec_ta1_transfer_agents_cost_json = json.loads(capsys.readouterr().out)
    assert sec_ta1_transfer_agents_cost_json["estimated_cost_usd"] == pytest.approx(3.0)

    rc = cli_main(["cost", 'treasury-securities-sales-term', "--items", "1000", "--json"])
    assert rc == 0
    treasury_securities_sales_term_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_securities_sales_term_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-dts-tax-transfers', "--items", "1000", "--json"])
    assert rc == 0
    treasury_dts_tax_transfers_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_dts_tax_transfers_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-savings-bonds-mud', "--items", "1000", "--json"])
    assert rc == 0
    treasury_savings_bonds_mud_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_savings_bonds_mud_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mts-agency-borrowing', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_agency_borrowing_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_agency_borrowing_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mts-trust-investments', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_trust_investments_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_trust_investments_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mts-loan-financing', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_loan_financing_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_loan_financing_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    rc = cli_main(["cost", 'treasury-mts-trust-fund-impact', "--items", "1000", "--json"])
    assert rc == 0
    treasury_mts_trust_fund_impact_cost_json = json.loads(capsys.readouterr().out)
    assert treasury_mts_trust_fund_impact_cost_json["estimated_cost_usd"] == pytest.approx(2.0)

    # export-csv from local JSON file
    src_json = tmp_path / "raw.json"
    src_json.write_text(
        json.dumps([{"name": "Alpha", "tags": ["ai", "saas"], "meta": {"rank": 1}}]),
        encoding="utf-8",
    )
    dest_csv = tmp_path / "flat.csv"
    rc = cli_main(["export-csv", str(src_json), "-o", str(dest_csv)])
    assert rc == 0
    assert dest_csv.exists()
    with dest_csv.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows == [{"name": "Alpha", "tags": "ai; saas", "meta.rank": "1"}]
