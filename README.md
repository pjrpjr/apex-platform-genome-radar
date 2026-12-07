# Apex Platform Genome Radar (`apex-platform-genome`)

> Pure external, zero-coupling intelligence across **Top 70+ revenue-proven Agent-Native platforms** and **YC25/26 standouts**: 2nd-order productized launches, live `sitemap`/`llms.txt`/`blog`/`rankings` diffs, pricing & unit economics, and X viral launch video persuasion anatomy.

- **Live Bazaar Card (`x402` Base Mainnet USDC)**: `https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live`
- **Public Viral Radar Portal**: `https://pjrpjr.github.io/apex-platform-genome-radar/`
- **Zero Dependencies**: Pure Python 3.10+ standard library + SQLite WAL + SSRF-safe concurrent crawler.

## 5 Query Modes (`leaderboard` | `launches` | `dissect` | `x_videos` | `diff_feed`)

1. `leaderboard` — Ranked Top N platforms filterable by `category`, `yc_only`, `min_launches`.
2. `launches` — Latest & highest-signal 2nd-order productized launches (`REA_REVERSE`, `VIRAL_MEDIA_CLONE`, `GTM_ENRICH_POACH`, `LIVE_ARENA_BENCH`, `DAY0_NEWSJACK`, `WRITE_RAIL_INFRA`, `VERTICAL_AGENT`).
3. `dissect` — Full 4-dimension platform genome (live probe on unseen public HTTPS targets, SSRF-blocked, `$0` billed on fake-200/unreachable).
4. `x_videos` — X launch video & interactive showcase persuasion catalog (3s hook, live meter, format, CTA).
5. `diff_feed` — Monotonic cursor (`since_cursor`) delta stream for zero-redundant-token consumption by autonomous agents.

## Local CLI Usage

```bash
PYTHONPATH=src python3 -m apex_genome.cli crawl --db ./genome.sqlite3 --export-dir ./docs
PYTHONPATH=src python3 -m apex_genome.cli query --db ./genome.sqlite3 --mode diff_feed --since-cursor 0
PYTHONPATH=src python3 -m apex_genome.cli portal --snapshot ./docs/radar_snapshot.json --out-dir ./docs
python3 -W error::ResourceWarning -m unittest discover -s tests -v
```

## License

MIT
