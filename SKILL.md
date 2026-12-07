# Apex Platform Genome Radar (`apex_platform_genome_radar_live`)

Query the live Top 115+ revenue-proven Agent-Native platforms & YC25/26 standouts on Causal Bazaar (`$0.05` per cold query, `10%` ArchiveCache repeat, `$0` on unreachable/fake-200).

## Causal Bazaar Endpoint

- Card: `https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live`
- x402 Base USDC: `https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live`
- Public Leaderboard: `https://pjrpjr.github.io/apex-platform-genome-radar/`
- Stdio MCP Command: `docker run -i --rm ghcr.io/pjrpjr/apex-platform-genome-radar:1.5.0`

## Supported Inputs (`mode`)

- `{"mode": "leaderboard", "category": "Marketplaces", "yc_only": false, "limit": 20}`
- `{"mode": "launches", "archetype": "REA_REVERSE", "limit": 20}`
- `{"mode": "dissect", "target": "treg", "refresh": false, "include_social_pain": false}`
- `{"mode": "x_videos", "limit": 10}`
- `{"mode": "diff_feed", "since_cursor": 0, "limit": 20}`
