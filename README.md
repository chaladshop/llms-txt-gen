# llms-txt-gen


## 30-Second Live Demo

[![llms-txt-gen 30s Demo](https://www.chaladshop.store/demos/media/demo-storefront-hero.gif)](https://www.chaladshop.store/demos/media/demo-storefront-hero.mp4)

- **Watch HD MP4 (1280x720):** https://www.chaladshop.store/demos/media/demo-storefront-hero.mp4
- **Live Endpoint / Catalog:** https://www.chaladshop.store/mcp/llms-txt
- **Optional Pro Pack ($39 Bundle, use `LAUNCH20` for 20% off):** https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02
- **US Sales & Technical Concierge (SMS/Call):** `+1 (915) 335-7114` (Text `DEMO` or `LAUNCH20`)

**One-Command llms.txt & AEO (AI Search Optimization) Generator, Validator & stdio MCP Server**

Make your docs and SaaS discoverable by ChatGPT, Perplexity, and Claude Search. Generate spec-compliant llms.txt from local Markdown/HTML docs, validate syntax, and compute a live 0-100 AEO readiness score.

<!-- LIVE-MCP-START -->
## Try Live MCP (Zero Install)

Test the hosted Chaladshop MCP server directly in Claude Code, Cursor, or any Streamable HTTP MCP client — **no local install required** (listed in the [Official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=chaladshop) as `store.chaladshop.www/ai-tools`):

```bash
claude mcp add --transport http chaladshop https://www.chaladshop.store/mcp
```

Or add to your Cursor / MCP client config (`https://www.chaladshop.store/mcp`, Streamable HTTP):

```json
{
  "mcpServers": {
    "chaladshop": {
      "type": "http",
      "url": "https://www.chaladshop.store/mcp"
    }
  }
}
```

Hosted tools: `estimate_context_tokens`, `audit_skill_markdown`, `calculate_storefront_fees`, `list_chaladshop_mit_tools`.
<!-- LIVE-MCP-END -->

## Install Agent Skill (Claude Code / Cursor / Hermes / OpenClaw)
```bash
npx skills add chaladshop/llms-txt-gen --skill llms-txt-gen
```

## Quick Start (Zero External Python Dependencies)
```bash
python3 llms_txt_gen.py aeo-score https://www.chaladshop.store
python3 llms_txt_gen.py generate ./docs --site-name MyDocs --base-url https://docs.example.com --output llms.txt
```

## Run as stdio MCP Server
```bash
python3 llms_txt_gen.py mcp
```

## Pro Pack & Suite
- 🚀 Launch Special: use code **`LAUNCH20`** at Stripe Checkout for **20% OFF**!
- **llms-txt-gen Pro AEO Pack ($19 one-time):** https://buy.stripe.com/aFa14m56Z4XKgD06GkcjS07
- **All-Access Suite Bundle ($39 — all 6 Pro Packs):** https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02
- **Chaladshop AI Tools Hub:** https://www.chaladshop.store

<!-- CHALADSHOP-10-SUITE -->
---

## Part of the Chaladshop 11-Tool Local-First AI Agent Suite

Explore all **11 MIT open-core CLI tools & stdio MCP servers** plus our hosted Streamable HTTP MCP endpoint (`https://www.chaladshop.store/mcp`, Official MCP Registry: `store.chaladshop.www/ai-tools`):
- **GitHub Studio & All 11 Repos:** [github.com/chaladshop](https://github.com/chaladshop)
- **Full Directory & Live CLI Specimen:** [www.chaladshop.store](https://www.chaladshop.store)
- **All-Access Pro Suite Bundle ($39 one-time — use `LAUNCH20` for 20% off → $31.20):** [Unlock All-Access Suite](https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02)
- **Free AI Agent Cheat Sheet:** [Get Free Kit](https://www.chaladshop.store/#free-kit)

If this saves you time or fees, a star helps other developers find it.
