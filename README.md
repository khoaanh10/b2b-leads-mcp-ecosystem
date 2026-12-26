# B2B Leads & Market Intelligence Ecosystem — 25 Pure-HTTP Apify Actors, MCP Server, Python SDK, n8n/Make/Clay & Google Sheets Add-on

[![Live 43-Page Portal & 15 GTM Playbooks](https://img.shields.io/badge/Live_Portal-43_Pages_%26_15_Playbooks-38bdf8?style=for-the-badge)](https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/)
[![Apify Store 25 Actors](https://img.shields.io/badge/Apify_Store-25_Pure--HTTP_Actors-22c55e?style=for-the-badge)](https://apify.com/murmuring_booth)
[![M8ven Score](https://m8ven.ai/badge/mcp/khoaanh10-b2b-leads-mcp-ecosystem-qh2fh6?v=e437877e6ada5f21077c267444cc7cc9)](https://m8ven.ai/mcp/khoaanh10-b2b-leads-mcp-ecosystem-qh2fh6?s=readme&mp=tqmqw0.ZdoJMxqilHkCbcZ1tOJRfo)

Open-source **MCP Server**, **Python SDK/CLI**, **20 n8n & Make.com Workflows**, **10 Clay.com HTTP Column Configs**, **Google Sheets Custom Menu Add-on (`Code.gs`)**, and **10 Free Live Sample Lead Packs** powered by 25 fast, pure-HTTP Apify Store Actors (`$0.80–$2.50` per 1,000 results — replacing `$200–$500/mo` B2B databases).

- **Live Interactive Portal, Live Sample Explorer & 15 Deep B2B Playbooks:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/
- **AI Search / LLM Context Files:** [`llms.txt`](https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/llms.txt) · [`llms-full.txt`](https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/llms-full.txt) (structured for ChatGPT Search, Perplexity, Claude & coding agents)
- **Interactive MCP Config Generator:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/mcp-config-generator.html
- **B2B Lead ROI & Margin Calculator:** https://khoaanh10.github.io/b2b-leads-mcp-ecosystem/roi-calculator.html
- **Full 25-Actor Apify Store Catalog:** https://apify.com/murmuring_booth

---

## What's Inside This Repository

| Folder | Description | Best For |
| :--- | :--- | :--- |
| [`mcp-server/`](./mcp-server/) | Zero-dependency Node.js/ESM MCP Server (`@murmuring-booth/b2b-leads-mcp`) exposing all 25 Actors + 2 discovery/cost tools + `smithery.yaml` & `glama.json` | Claude Desktop, Cursor, Windsurf, AI Agents |
| [`python-sdk/`](./python-sdk/) | Installable Python Sync/Async SDK, CLI (`b2b-leads`), CSV/JSONL exporter & OpenAI/LangChain/CrewAI tool generators | Python engineers & AI agent pipelines |
| [`automation-blueprints/n8n/`](./automation-blueprints/n8n/) | 12 ready-to-import n8n workflow JSONs for chained B2B outbound pipelines | n8n automation builders & RevOps |
| [`automation-blueprints/make/`](./automation-blueprints/make/) | 8 ready-to-import Make.com blueprint JSONs | Make.com agencies |
| [`automation-blueprints/clay/`](./automation-blueprints/clay/) | 10 Clay.com HTTP API enrichment column configs (`$1.50/1k` vs expensive Clay credits) | Clay outbound agencies |
| [`automation-blueprints/google-sheets/`](./automation-blueprints/google-sheets/) | 1-paste `Code.gs` Apps Script adding a **B2B Lead Suite** menu directly inside Google Sheets | Non-coder marketers, recruiters & founders |
| [`free-sample-packs/`](./free-sample-packs/) | 10 real, live-extracted CSV + JSON sample datasets (SEC Form D startups, Shopify/WooCommerce stores, Podcast host emails, DMARC audits, YC founders, Chrome extensions, Federal contracts, Clinical trials) | Immediate data inspection & testing |
| [`docs/`](./docs/) | 43-page static SEO Web Portal & 15 technical B2B playbooks hosted live on GitHub Pages | Self-hostable docs & playbooks |

---

## Quick Start (MCP Server for Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "b2b-leads-mcp": {
      "command": "node",
      "args": ["./mcp-server/bin/cli.js"],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN"
      }
    }
  }
}
```

Get your free Apify API token (includes `$5/mo` free usage to test all 25 Actors immediately) at [console.apify.com](https://console.apify.com) and explore the live catalog at [apify.com/murmuring_booth](https://apify.com/murmuring_booth).
