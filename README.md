# Apex Platform Genome Radar (`apex-platform-genome`)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-pjrpjr-apex-platform-genome-radar-61b0da78/badge.svg)](https://www.tensorblock.co/mcp/servers/github-pjrpjr-apex-platform-genome-radar-61b0da78)

> Pure external, zero-coupling intelligence across **Top 115+ revenue-proven Agent-Native platforms** and **YC25/26 standouts**: 2nd-order productized launches, live `sitemap`/`llms.txt`/`blog`/`changelog` diffs, pricing & unit economics, interactive playground telemetry, and X viral launch video persuasion anatomy.

- **Live Causal Bazaar Card (`$0.05` x402 Base Mainnet USDC · Creem/Stripe Card Wallet `$5+`)**: [https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live](https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live) · [Wallet Top-Up](https://bazaar.fastmesh.dev/wallet) · [50-Card x402 Catalog](https://bazaar.fastmesh.dev/x402/catalog)
- **Hosted Remote MCP (Streamable HTTP, 1-click Claude/Cursor)**: `https://bazaar.fastmesh.dev/x402/cards/apex_platform_genome_radar_live/mcp`
- **Public TG-008 Viral Leaderboard Portal**: [https://pjrpjr.github.io/apex-platform-genome-radar/](https://pjrpjr.github.io/apex-platform-genome-radar/)
- **Glama Server & Remote Connector**: [![pjrpjr/apex-platform-genome-radar MCP server](https://glama.ai/mcp/servers/pjrpjr/apex-platform-genome-radar/badges/score.svg)](https://glama.ai/mcp/servers/pjrpjr/apex-platform-genome-radar) [![Apex Platform Genome Radar MCP connector](https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar)
- **Zero Dependencies**: Pure Python 3.10+ standard library + SQLite WAL + SSRF-safe concurrent crawler.

## 5 Query Modes & MCP Tools (`leaderboard` | `launches` | `dissect` | `x_videos` | `diff_feed`)

1. `apex_radar_leaderboard` (`leaderboard`) — Ranked Top N platforms filterable by `category`, `yc_only`, `min_launches`.
2. `apex_radar_launches` (`launches`) — Latest & highest-signal 2nd-order productized launches (`REA_REVERSE`, `VIRAL_MEDIA_CLONE`, `GTM_ENRICH_POACH`, `LIVE_ARENA_BENCH`, `DAY0_NEWSJACK`, `WRITE_RAIL_INFRA`, `VERTICAL_AGENT`).
3. `apex_radar_dissect` (`dissect`) — Full 4-dimension platform genome (live probe on unseen public HTTPS targets, SSRF-blocked, `$0` billed on fake-200/unreachable, with Hypergraph sibling failover).
4. `apex_radar_x_videos` (`x_videos`) — X launch video & interactive showcase persuasion catalog (3s hook, live meter, format, CTA).
5. `apex_radar_diff_feed` (`diff_feed`) — Monotonic cursor (`since_cursor`) delta stream for zero-redundant-token consumption by autonomous agents.

## Quickstart (Remote Streamable HTTP MCP, Local Stdio Docker, or Dual-Rail x402 / Creem)

```bash
# 1. Connect Claude Code directly to the hosted Remote MCP endpoint (no install)
claude mcp add --transport http apex-platform-genome-radar https://bazaar.fastmesh.dev/x402/cards/apex_platform_genome_radar_live/mcp

# 2. Or invoke live 24x7 US-crawled x402 endpoint ($0.05 Base Mainnet USDC, 10% ArchiveCache, $0 on fake-200;
#    or fund via Creem/Stripe credit card at https://bazaar.fastmesh.dev/wallet)
curl -sS -X POST https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live \
  -H "Content-Type: application/json" \
  -d '{"mode":"diff_feed","since_cursor":0,"limit":20}'

# 3. Or run zero-dependency MCP stdio server via Docker OCI
docker run -i --rm ghcr.io/pjrpjr/apex-platform-genome-radar:1.5.3

# 4. Local CLI crawl, query & TG-008 portal build
PYTHONPATH=src python3 -m apex_genome.cli crawl --db ./genome.sqlite3 --export-dir ./docs
PYTHONPATH=src python3 -m apex_genome.cli query --db ./genome.sqlite3 --mode diff_feed --since-cursor 0
PYTHONPATH=src python3 -m apex_genome.cli serve-mcp
python3 -W error::ResourceWarning -m unittest discover -s tests -v
```

## Glama MCP Server, Connector & Inspector

Inspect tools, live schemas, quality score, and test interactively using [MCP Inspector](https://glama.ai/mcp/inspector):
- Server Listing: [https://glama.ai/mcp/servers/pjrpjr/apex-platform-genome-radar](https://glama.ai/mcp/servers/pjrpjr/apex-platform-genome-radar)
- Hosted Remote Connector: [https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar](https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar)

## License

MIT
