import {
  ACTOR_CATALOG,
  estimateCost,
  filterActors,
  getActor,
  getAllMcpTools,
  listCategories,
} from './catalog.mjs';
import { ApifyB2BClient } from './client.mjs';

export const SERVER_INFO = Object.freeze({
  name: '@murmuring-booth/b2b-leads-mcp',
  version: '1.0.0',
});

export const DEFAULT_PROTOCOL_VERSION = '2024-11-05';

function makeJsonRpcResult(id, result) {
  return { jsonrpc: '2.0', id, result };
}

function makeJsonRpcError(id, code, message, data) {
  const error = { code, message };
  if (data !== undefined) error.data = data;
  return { jsonrpc: '2.0', id: id ?? null, error };
}

export class B2BLeadsMcpServer {
  /**
   * @param {object} [options]
   * @param {ApifyB2BClient} [options.client]
   * @param {string} [options.token]
   * @param {typeof fetch} [options.fetchImpl]
   */
  constructor(options = {}) {
    this.client =
      options.client ||
      new ApifyB2BClient({
        token: options.token,
        fetchImpl: options.fetchImpl,
      });
    this.initialized = false;
  }

  /**
   * Process a single parsed JSON-RPC 2.0 request or notification object.
   * Returns a JSON-RPC response object, or `null` for notifications.
   *
   * @param {object} message
   * @returns {Promise<object | null>}
   */
  async handleMessage(message) {
    if (!message || typeof message !== 'object' || message.jsonrpc !== '2.0' || typeof message.method !== 'string') {
      return makeJsonRpcError(message?.id ?? null, -32600, 'Invalid Request');
    }

    const { id, method, params = {} } = message;
    const isNotification = id === undefined || id === null;

    if (method === 'notifications/initialized' || method.startsWith('notifications/')) {
      if (method === 'notifications/initialized') {
        this.initialized = true;
      }
      return null;
    }

    try {
      switch (method) {
        case 'initialize': {
          const requestedVersion =
            typeof params?.protocolVersion === 'string' && params.protocolVersion.trim()
              ? params.protocolVersion.trim()
              : DEFAULT_PROTOCOL_VERSION;
          return makeJsonRpcResult(id, {
            protocolVersion: requestedVersion,
            capabilities: {
              tools: {
                listChanged: false,
              },
            },
            serverInfo: SERVER_INFO,
          });
        }

        case 'ping': {
          return makeJsonRpcResult(id, {});
        }

        case 'tools/list': {
          return makeJsonRpcResult(id, {
            tools: getAllMcpTools(),
          });
        }

        case 'tools/call': {
          const result = await this.handleToolCall(params);
          return isNotification ? null : makeJsonRpcResult(id, result);
        }

        default: {
          if (isNotification) return null;
          return makeJsonRpcError(id, -32601, `Method not found: ${method}`);
        }
      }
    } catch (err) {
      if (isNotification) return null;
      return makeJsonRpcError(id, -32603, err?.message || 'Internal server error');
    }
  }

  /**
   * Execute an MCP `tools/call` invocation.
   * @param {object} params
   */
  async handleToolCall(params = {}) {
    const toolName = params?.name;
    const args = params?.arguments && typeof params.arguments === 'object' ? params.arguments : {};

    if (!toolName || typeof toolName !== 'string') {
      return {
        isError: true,
        content: [{ type: 'text', text: 'Missing required "name" parameter in tools/call.' }],
      };
    }

    if (toolName === 'list_b2b_lead_tools') {
      const matched = filterActors({
        category: args.category,
        query: args.query,
      });
      const payload = {
        totalAvailable: ACTOR_CATALOG.length,
        matchedCount: matched.length,
        categories: listCategories(),
        tools: matched.map((a) => ({
          toolName: a.toolName,
          actorId: a.actorId,
          title: a.title,
          category: a.category,
          pricePerItemUsd: a.pricePerItemUsd,
          pricePer1000Usd: a.pricePer1000Usd,
          apifyStoreUrl: a.apifyStoreUrl,
          description: a.description,
          requiredInputs: a.inputSchema.required || [],
        })),
      };
      return {
        isError: false,
        content: [{ type: 'text', text: JSON.stringify(payload, null, 2) }],
      };
    }

    if (toolName === 'estimate_b2b_lead_cost') {
      const target = args.toolName || args.actorSlug || args.actorId;
      const estimate = estimateCost(target, args.itemCount ?? 1000);
      if (!estimate) {
        return {
          isError: true,
          content: [
            {
              type: 'text',
              text: `Unknown tool "${target}". Use list_b2b_lead_tools to inspect all 174 available tools.`,
            },
          ],
        };
      }
      return {
        isError: false,
        content: [{ type: 'text', text: JSON.stringify(estimate, null, 2) }],
      };
    }

    const actor = getActor(toolName);
    if (!actor) {
      return {
        isError: true,
        content: [
          {
            type: 'text',
            text: `Unknown tool "${toolName}". Use list_b2b_lead_tools to see all 174 available B2B lead tools.`,
          },
        ],
      };
    }

    try {
      const runResult = await this.client.runActor(actor.toolName, args);
      return {
        isError: false,
        content: [
          {
            type: 'text',
            text: JSON.stringify(runResult, null, 2),
          },
        ],
      };
    } catch (err) {
      return {
        isError: true,
        content: [
          {
            type: 'text',
            text: JSON.stringify(
              {
                error: err?.message || String(err),
                code: err?.code || 'ACTOR_RUN_ERROR',
                status: err?.status ?? null,
                actorId: actor.actorId,
                apifyStoreUrl: actor.apifyStoreUrl,
              },
              null,
              2
            ),
          },
        ],
      };
    }
  }
}

/**
 * Dual-framing stdio transport parser supporting BOTH:
 * 1. Content-Length: <n>\r\n\r\n<json> (LSP / legacy MCP framing)
 * 2. Newline-delimited JSON-RPC (standard MCP stdio framing)
 */
export class StdioJsonRpcTransport {
  /**
   * @param {object} options
   * @param {NodeJS.ReadableStream} options.input
   * @param {NodeJS.WritableStream} options.output
   * @param {(msg: object) => Promise<object | null>} options.onMessage
   */
  constructor({ input = process.stdin, output = process.stdout, onMessage }) {
    this.input = input;
    this.output = output;
    this.onMessage = onMessage;
    this.buffer = Buffer.alloc(0);
    this.processing = Promise.resolve();
  }

  start() {
    this.input.on('data', (chunk) => {
      const buf = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk, 'utf8');
      this.buffer = Buffer.concat([this.buffer, buf]);
      this.drainBuffer();
    });
  }

  writeMessage(payload, framingMode = 'newline') {
    const json = JSON.stringify(payload);
    if (framingMode === 'content-length') {
      const byteLength = Buffer.byteLength(json, 'utf8');
      this.output.write(`Content-Length: ${byteLength}\r\n\r\n${json}`);
    } else {
      this.output.write(`${json}\n`);
    }
  }

  enqueueRaw(rawJson, framingMode) {
    this.processing = this.processing.then(async () => {
      let parsed;
      try {
        parsed = JSON.parse(rawJson);
      } catch (err) {
        this.writeMessage(makeJsonRpcError(null, -32700, `Parse error: ${err.message}`), framingMode);
        return;
      }

      const response = await this.onMessage(parsed);
      if (response !== null && response !== undefined) {
        this.writeMessage(response, framingMode);
      }
    });
  }

  drainBuffer() {
    while (this.buffer.length > 0) {
      // Skip leading CR/LF whitespace between messages
      let startIdx = 0;
      while (
        startIdx < this.buffer.length &&
        (this.buffer[startIdx] === 0x0a || this.buffer[startIdx] === 0x0d)
      ) {
        startIdx++;
      }
      if (startIdx > 0) {
        this.buffer = this.buffer.subarray(startIdx);
      }
      if (this.buffer.length === 0) return;

      // Detect Content-Length header framing
      const prefix = this.buffer.subarray(0, Math.min(32, this.buffer.length)).toString('ascii');
      if (/^Content-Length:/i.test(prefix)) {
        const headerEndCrlf = this.buffer.indexOf('\r\n\r\n');
        const headerEndLf = this.buffer.indexOf('\n\n');
        let headerEnd = -1;
        let sepLen = 4;
        if (headerEndCrlf !== -1 && (headerEndLf === -1 || headerEndCrlf < headerEndLf)) {
          headerEnd = headerEndCrlf;
          sepLen = 4;
        } else if (headerEndLf !== -1) {
          headerEnd = headerEndLf;
          sepLen = 2;
        }
        if (headerEnd === -1) return; // Wait for complete headers

        const headerText = this.buffer.subarray(0, headerEnd).toString('ascii');
        const match = headerText.match(/Content-Length:\s*(\d+)/i);
        if (!match) {
          this.buffer = this.buffer.subarray(headerEnd + sepLen);
          this.writeMessage(makeJsonRpcError(null, -32700, 'Invalid Content-Length header'), 'content-length');
          continue;
        }

        const contentLength = Number.parseInt(match[1], 10);
        const bodyStart = headerEnd + sepLen;
        if (this.buffer.length < bodyStart + contentLength) {
          return; // Wait for full body
        }

        const rawJson = this.buffer.subarray(bodyStart, bodyStart + contentLength).toString('utf8');
        this.buffer = this.buffer.subarray(bodyStart + contentLength);
        this.enqueueRaw(rawJson, 'content-length');
        continue;
      }

      // Otherwise, parse newline-delimited JSON-RPC
      const nlIdx = this.buffer.indexOf(0x0a);
      if (nlIdx === -1) return; // Wait for newline

      const line = this.buffer.subarray(0, nlIdx).toString('utf8').trim();
      this.buffer = this.buffer.subarray(nlIdx + 1);
      if (line.length > 0) {
        this.enqueueRaw(line, 'newline');
      }
    }
  }
}

export function startStdioServer(options = {}) {
  const server = new B2BLeadsMcpServer(options);
  const transport = new StdioJsonRpcTransport({
    input: options.input || process.stdin,
    output: options.output || process.stdout,
    onMessage: (msg) => server.handleMessage(msg),
  });
  transport.start();
  return { server, transport };
}
