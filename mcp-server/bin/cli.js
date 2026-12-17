#!/usr/bin/env node

import {
  ACTOR_CATALOG,
  estimateCost,
  filterActors,
  getActor,
  listCategories,
} from '../src/catalog.mjs';
import { ApifyB2BClient } from '../src/client.mjs';
import { SERVER_INFO, startStdioServer } from '../src/mcp-server.mjs';

function printHelp() {
  const text = `${SERVER_INFO.name} v${SERVER_INFO.version}
Zero-dependency MCP Server & CLI for 102 commercial Apify B2B Lead Actors (murmuring_booth)

USAGE:
  b2b-leads-mcp [--mcp]                            Start MCP JSON-RPC 2.0 stdio server (default)
  b2b-leads-mcp list [--category <cat>] [--json]   List all 102 B2B lead Actors & pricing
  b2b-leads-mcp info <tool|slug> [--json]          Show Actor details, store URL & JSON input schema
  b2b-leads-mcp estimate <tool|slug> [count]       Estimate Pay-Per-Event USD cost
  b2b-leads-mcp run <tool|slug> --json '{...}'     Run an Actor directly via Apify API
  b2b-leads-mcp --help | --version

OPTIONS FOR 'run':
  --json '<json>'        JSON input payload matching the Actor schema
  --token <APIFY_TOKEN>  Override APIFY_TOKEN environment variable
  --timeout <ms>         HTTP timeout in milliseconds (default: 120000)

ENVIRONMENT:
  APIFY_TOKEN            Required for 'run' and Actor tool calls (https://console.apify.com/account/integrations)
`;
  process.stdout.write(text);
}

function getFlagValue(args, flag) {
  const idx = args.indexOf(flag);
  if (idx === -1) return undefined;
  return args[idx + 1];
}

function hasFlag(args, flag) {
  return args.includes(flag);
}

async function main() {
  const args = process.argv.slice(2);

  if (args.length === 0 || args[0] === '--mcp' || args[0] === 'mcp' || args[0] === 'serve') {
    startStdioServer();
    return;
  }

  const cmd = args[0];

  if (cmd === '--help' || cmd === '-h' || cmd === 'help') {
    printHelp();
    return;
  }

  if (cmd === '--version' || cmd === '-v' || cmd === 'version') {
    process.stdout.write(`${SERVER_INFO.version}\n`);
    return;
  }

  if (cmd === 'list') {
    const category = getFlagValue(args, '--category');
    const query = getFlagValue(args, '--query');
    const asJson = hasFlag(args, '--json');
    const actors = filterActors({ category, query });

    if (asJson) {
      process.stdout.write(
        `${JSON.stringify(
          {
            total: ACTOR_CATALOG.length,
            matched: actors.length,
            categories: listCategories(),
            actors: actors.map((a) => ({
              toolName: a.toolName,
              slug: a.slug,
              actorId: a.actorId,
              category: a.category,
              pricePerItemUsd: a.pricePerItemUsd,
              pricePer1000Usd: a.pricePer1000Usd,
              apifyStoreUrl: a.apifyStoreUrl,
              description: a.description,
            })),
          },
          null,
          2
        )}\n`
      );
      return;
    }

    process.stdout.write(`B2B Leads MCP — ${actors.length}/${ACTOR_CATALOG.length} Apify Actors (murmuring_booth)\n\n`);
    for (const actor of actors) {
      const price = `$${actor.pricePer1000Usd.toFixed(2)}/1k`;
      process.stdout.write(
        `  ${actor.toolName.padEnd(32)} ${price.padEnd(10)} [${actor.category}]\n` +
          `    ${actor.description}\n` +
          `    Store: ${actor.apifyStoreUrl}\n\n`
      );
    }
    return;
  }

  if (cmd === 'info') {
    const target = args[1];
    if (!target) {
      process.stderr.write('Error: Missing <tool|slug>. Example: b2b-leads-mcp info shopify_leads_catalog\n');
      process.exitCode = 1;
      return;
    }
    const actor = getActor(target);
    if (!actor) {
      process.stderr.write(`Error: Unknown tool or Actor slug "${target}". Run "b2b-leads-mcp list" to see all 102 tools.\n`);
      process.exitCode = 1;
      return;
    }
    if (hasFlag(args, '--json')) {
      process.stdout.write(`${JSON.stringify(actor, null, 2)}\n`);
      return;
    }

    process.stdout.write(
      `Tool Name:       ${actor.toolName}\n` +
        `Actor ID:        ${actor.actorId}\n` +
        `Title:           ${actor.title}\n` +
        `Category:        ${actor.category}\n` +
        `Pricing:         $${actor.pricePerItemUsd}/item ($${actor.pricePer1000Usd.toFixed(2)} / 1,000 items)\n` +
        `Apify Store URL: ${actor.apifyStoreUrl}\n` +
        `Description:     ${actor.description}\n\n` +
        `Input Schema:\n${JSON.stringify(actor.inputSchema, null, 2)}\n`
    );
    return;
  }

  if (cmd === 'estimate') {
    const target = args[1];
    const count = args[2] ? Number.parseInt(args[2], 10) : 1000;
    const est = estimateCost(target, count);
    if (!est) {
      process.stderr.write(`Error: Unknown tool or Actor slug "${target}".\n`);
      process.exitCode = 1;
      return;
    }
    process.stdout.write(`${JSON.stringify(est, null, 2)}\n`);
    return;
  }

  if (cmd === 'run') {
    const target = args[1];
    if (!target) {
      process.stderr.write('Error: Missing <tool|slug>. Example: b2b-leads-mcp run domain_whois_dns_security --json \'{"domains":["stripe.com"]}\'\n');
      process.exitCode = 1;
      return;
    }
    const rawJson = getFlagValue(args, '--json');
    let input = {};
    if (rawJson !== undefined) {
      try {
        input = JSON.parse(rawJson);
      } catch (err) {
        process.stderr.write(`Error: Invalid JSON passed to --json: ${err.message}\n`);
        process.exitCode = 1;
        return;
      }
    }

    const token = getFlagValue(args, '--token') || process.env.APIFY_TOKEN;
    const timeoutRaw = getFlagValue(args, '--timeout');
    const timeoutMs = timeoutRaw ? Number.parseInt(timeoutRaw, 10) : undefined;

    const client = new ApifyB2BClient({ token, timeoutMs });
    try {
      const result = await client.runActor(target, input);
      process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    } catch (err) {
      process.stderr.write(`Error (${err.code || 'RUN_FAILED'}): ${err.message}\n`);
      process.exitCode = 1;
    }
    return;
  }

  process.stderr.write(`Unknown command "${cmd}". Run "b2b-leads-mcp --help" for usage.\n`);
  process.exitCode = 1;
}

main().catch((err) => {
  process.stderr.write(`Fatal error: ${err?.message || String(err)}\n`);
  process.exitCode = 1;
});
