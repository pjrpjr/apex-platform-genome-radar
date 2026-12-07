"""CLI entrypoint for crawl, query, snapshot export, portal generation, and MCP stdio server."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .crawler import DEFAULT_SEED_PATH, run_batch_crawl, seed_only_bootstrap
from .engine import query_genome
from .mcp_server import MCP_PROTOCOL_VERSION, TOOLS, serve_mcp_stdio
from .portal_builder import build_portal
from .store import GenomeStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apex Agent-Native Platform Genome Radar CLI & MCP")
    parser.add_argument("--list-tools", action="store_true", help="Print MCP tools discovery JSON and exit")
    sub = parser.add_subparsers(dest="cmd")

    p_crawl = sub.add_parser("crawl", help="Run live US-direct batch crawl into SQLite WAL")
    p_crawl.add_argument("--db", required=True)
    p_crawl.add_argument("--seed", default=str(DEFAULT_SEED_PATH))
    p_crawl.add_argument("--workers", type=int, default=12)
    p_crawl.add_argument("--limit", type=int, default=None)
    p_crawl.add_argument("--export-dir", default="")
    p_crawl.add_argument("--offline-seed-only", action="store_true")

    p_query = sub.add_parser("query", help="Execute 1 of 5 query modes against SQLite genome DB")
    p_query.add_argument("--db", required=True)
    p_query.add_argument("--mode", required=True, choices=["leaderboard", "launches", "dissect", "x_videos", "diff_feed"])
    p_query.add_argument("--target", default="")
    p_query.add_argument("--category", default="")
    p_query.add_argument("--archetype", default="")
    p_query.add_argument("--min-tier", default="")
    p_query.add_argument("--sort", default="ambition", choices=["ambition", "recent"])
    p_query.add_argument("--since-cursor", type=int, default=0)
    p_query.add_argument("--limit", type=int, default=20)
    p_query.add_argument("--yc-only", action="store_true")
    p_query.add_argument("--refresh", action="store_true")

    p_portal = sub.add_parser("portal", help="Rebuild TG-008 static portal from DB or snapshot JSON")
    p_portal.add_argument("--db", default="")
    p_portal.add_argument("--snapshot", default="")
    p_portal.add_argument("--out-dir", required=True)

    p_mcp = sub.add_parser("serve-mcp", help="Run zero-dependency JSON-RPC 2.0 stdio MCP server")
    p_mcp.add_argument("--db", default="")

    args = parser.parse_args(argv)
    if args.list_tools:
        print(json.dumps({"protocolVersion": MCP_PROTOCOL_VERSION, "tools": TOOLS}, indent=2))
        return 0
    if not args.cmd:
        parser.print_help()
        return 0

    if args.cmd == "serve-mcp":
        return serve_mcp_stdio(db_path=args.db or None)

    if args.cmd == "crawl":
        if args.offline_seed_only:
            res = {"ok": True, "stats": seed_only_bootstrap(args.db, args.seed)}
        else:
            res = run_batch_crawl(db_path=args.db, seed_path=args.seed, max_workers=args.workers, limit=args.limit)
        if args.export_dir:
            with GenomeStore(args.db) as store:
                snap = store.export_snapshot_dict()
            p_res = build_portal(snap, args.export_dir)
            res["portal"] = p_res
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "query":
        payload = {"mode": args.mode, "limit": args.limit}
        if args.target:
            payload["target"] = args.target
        if args.category:
            payload["category"] = args.category
        if args.archetype:
            payload["archetype"] = args.archetype
        if args.min_tier:
            payload["min_tier"] = args.min_tier
        if args.sort:
            payload["sort"] = args.sort
        if args.mode == "diff_feed":
            payload["since_cursor"] = args.since_cursor
        if args.yc_only:
            payload["yc_only"] = True
        if args.refresh:
            payload["refresh"] = True
        print(json.dumps(query_genome(payload, args.db), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "portal":
        if args.db:
            with GenomeStore(args.db) as store:
                snap = store.export_snapshot_dict()
        elif args.snapshot:
            snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
        else:
            raise SystemExit("Provide --db or --snapshot")
        print(json.dumps(build_portal(snap, args.out_dir), indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
