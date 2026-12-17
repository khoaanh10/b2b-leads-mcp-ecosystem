import { APIFY_USERNAME, getActor } from './catalog.mjs';

const DEFAULT_API_BASE_URL = 'https://api.apify.com/v2';
const DEFAULT_TIMEOUT_MS = 120_000;
const DEFAULT_MAX_RETRIES = 2;
const DEFAULT_RETRY_DELAY_MS = 500;
const RETRYABLE_STATUS_CODES = new Set([408, 429, 500, 502, 503, 504]);

export class ApifyClientError extends Error {
  constructor(message, { code = 'APIFY_ERROR', status = null, actorId = null, apifyStoreUrl = null, details = null } = {}) {
    super(message);
    this.name = 'ApifyClientError';
    this.code = code;
    this.status = status;
    this.actorId = actorId;
    this.apifyStoreUrl = apifyStoreUrl;
    this.details = details;
  }
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export class ApifyB2BClient {
  /**
   * @param {object} [options]
   * @param {string} [options.token] Apify API token (defaults to process.env.APIFY_TOKEN)
   * @param {string} [options.baseUrl] Apify API base URL (defaults to https://api.apify.com/v2)
   * @param {number} [options.timeoutMs] Per-request timeout in milliseconds (default 120000)
   * @param {number} [options.maxRetries] Max retry attempts on transient 429/5xx/network errors (default 2)
   * @param {number} [options.retryDelayMs] Base backoff delay in ms (default 500)
   * @param {typeof fetch} [options.fetchImpl] Optional custom fetch implementation (useful for tests)
   */
  constructor(options = {}) {
    this.token = options.token ?? process.env.APIFY_TOKEN ?? '';
    this.baseUrl = (options.baseUrl || DEFAULT_API_BASE_URL).replace(/\/+$/, '');
    this.timeoutMs = Number.isFinite(options.timeoutMs) ? options.timeoutMs : DEFAULT_TIMEOUT_MS;
    this.maxRetries = Number.isFinite(options.maxRetries) ? options.maxRetries : DEFAULT_MAX_RETRIES;
    this.retryDelayMs = Number.isFinite(options.retryDelayMs) ? options.retryDelayMs : DEFAULT_RETRY_DELAY_MS;
    this.fetchImpl = options.fetchImpl || globalThis.fetch;
  }

  /**
   * Build the exact synchronous dataset-items Apify endpoint URL for an Actor slug.
   * @param {string} slug
   * @param {object} [query]
   * @returns {string}
   */
  buildEndpointUrl(slug, query = {}) {
    const cleanSlug = String(slug).replace(/^murmuring_booth[~/]/, '');
    const url = new URL(`${this.baseUrl}/acts/${APIFY_USERNAME}~${cleanSlug}/run-sync-get-dataset-items`);
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined && value !== null && value !== '') {
        url.searchParams.set(key, String(value));
      }
    }
    return url.toString();
  }

  /**
   * Validate that an APIFY_TOKEN is configured before calling the Apify API.
   * @param {string} [overrideToken]
   * @returns {string}
   */
  resolveToken(overrideToken) {
    const token = (overrideToken ?? this.token ?? process.env.APIFY_TOKEN ?? '').trim();
    if (!token) {
      throw new ApifyClientError(
        'Missing APIFY_TOKEN. Set the APIFY_TOKEN environment variable or pass { token } to ApifyB2BClient. Get a free API token at https://console.apify.com/account/integrations',
        { code: 'MISSING_TOKEN' }
      );
    }
    return token;
  }

  /**
   * Validate required top-level fields from the Actor's JSON Schema.
   * @param {object} actor
   * @param {object} input
   */
  validateInput(actor, input) {
    if (input !== null && input !== undefined && (typeof input !== 'object' || Array.isArray(input))) {
      throw new ApifyClientError(`Input for ${actor.toolName} must be a JSON object.`, {
        code: 'INVALID_INPUT',
        actorId: actor.actorId,
        apifyStoreUrl: actor.apifyStoreUrl,
      });
    }
    const payload = input || {};
    const required = actor.inputSchema?.required || [];
    const missing = required.filter((field) => payload[field] === undefined || payload[field] === null);
    if (missing.length > 0) {
      throw new ApifyClientError(
        `Missing required input field(s) for ${actor.toolName}: ${missing.join(', ')}.`,
        {
          code: 'INVALID_INPUT',
          actorId: actor.actorId,
          apifyStoreUrl: actor.apifyStoreUrl,
          details: { missing },
        }
      );
    }
    return payload;
  }

  /**
   * Execute one of the 278 murmuring_booth Apify Actors synchronously and return its dataset items.
   *
   * @param {string} toolNameOrSlug Tool name (e.g. 'shopify_leads_catalog') or slug ('shopify-leads-catalog')
   * @param {object} [input] Actor input JSON payload
   * @param {object} [options]
   * @param {string} [options.token] Per-call token override
   * @param {number} [options.timeoutMs] Per-call timeout override
   * @param {number} [options.timeoutSecs] Optional Apify run timeout query param (seconds)
   * @param {number} [options.memoryMbytes] Optional Apify memory query param (MB)
   * @returns {Promise<{ actorId: string, toolName: string, slug: string, itemCount: number, estimatedCostUsd: number, apifyStoreUrl: string, items: any[] }>}
   */
  async runActor(toolNameOrSlug, input = {}, options = {}) {
    const actor = getActor(toolNameOrSlug);
    if (!actor) {
      throw new ApifyClientError(
        `Unknown Actor or tool "${toolNameOrSlug}". Call list_b2b_lead_tools to see all 278 available tools.`,
        { code: 'UNKNOWN_ACTOR' }
      );
    }

    const token = this.resolveToken(options.token);
    const payload = this.validateInput(actor, input);
    const query = {};
    if (options.timeoutSecs !== undefined) query.timeout = options.timeoutSecs;
    if (options.memoryMbytes !== undefined) query.memory = options.memoryMbytes;

    const url = this.buildEndpointUrl(actor.slug, query);
    const timeoutMs = Number.isFinite(options.timeoutMs) ? options.timeoutMs : this.timeoutMs;

    let lastError = null;
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);

      try {
        const response = await this.fetchImpl(url, {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
            Accept: 'application/json',
            'User-Agent': '@murmuring-booth/b2b-leads-mcp/1.0.0',
          },
          body: JSON.stringify(payload),
          signal: controller.signal,
        });

        clearTimeout(timer);

        if (response.ok) {
          const text = await response.text();
          let data;
          try {
            data = text ? JSON.parse(text) : [];
          } catch (parseErr) {
            throw new ApifyClientError(
              `Failed to parse JSON response from Apify Actor ${actor.actorId}: ${parseErr.message}`,
              {
                code: 'INVALID_RESPONSE',
                status: response.status,
                actorId: actor.actorId,
                apifyStoreUrl: actor.apifyStoreUrl,
              }
            );
          }

          const items = Array.isArray(data) ? data : [data];
          const estimatedCostUsd = Number((items.length * actor.pricePerItemUsd).toFixed(6));

          return {
            actorId: actor.actorId,
            toolName: actor.toolName,
            slug: actor.slug,
            itemCount: items.length,
            estimatedCostUsd,
            apifyStoreUrl: actor.apifyStoreUrl,
            items,
          };
        }

        const errorBody = await response.text().catch(() => '');
        let parsedMessage = errorBody;
        try {
          const parsed = JSON.parse(errorBody);
          parsedMessage = parsed?.error?.message || parsed?.message || errorBody;
        } catch {
          // Keep raw text body
        }

        const err = new ApifyClientError(
          `Apify API returned HTTP ${response.status} for ${actor.actorId}: ${parsedMessage || response.statusText}`,
          {
            code: response.status === 401 || response.status === 403 ? 'AUTH_ERROR' : 'HTTP_ERROR',
            status: response.status,
            actorId: actor.actorId,
            apifyStoreUrl: actor.apifyStoreUrl,
            details: parsedMessage,
          }
        );

        if (RETRYABLE_STATUS_CODES.has(response.status) && attempt < this.maxRetries) {
          lastError = err;
          await sleep(this.retryDelayMs * 2 ** attempt);
          continue;
        }
        throw err;
      } catch (err) {
        clearTimeout(timer);
        if (err instanceof ApifyClientError) {
          throw err;
        }
        const isAbort = err?.name === 'AbortError';
        const wrapped = new ApifyClientError(
          isAbort
            ? `Request to ${actor.actorId} timed out after ${timeoutMs}ms.`
            : `Network error calling ${actor.actorId}: ${err?.message || String(err)}`,
          {
            code: isAbort ? 'TIMEOUT' : 'NETWORK_ERROR',
            actorId: actor.actorId,
            apifyStoreUrl: actor.apifyStoreUrl,
          }
        );
        if (!isAbort && attempt < this.maxRetries) {
          lastError = wrapped;
          await sleep(this.retryDelayMs * 2 ** attempt);
          continue;
        }
        throw wrapped;
      }
    }

    throw lastError;
  }

  /**
   * Alias for runActor.
   */
  async run(toolNameOrSlug, input = {}, options = {}) {
    return this.runActor(toolNameOrSlug, input, options);
  }
}
