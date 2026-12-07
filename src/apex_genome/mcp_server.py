"""Pure Python 3 stdlib stdio JSON-RPC 2.0 MCP server for Apex Platform Genome Radar."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

from . import __version__
from .crawler import DEFAULT_SEED_PATH, seed_only_bootstrap, snapshot_bootstrap
from .engine import LIST_PRICE_MICROS, query_genome

MCP_PROTOCOL_VERSION = "2024-11-05"
DEFAULT_SNAPSHOT_PATH = Path(__file__).resolve().parents[2] / "docs" / "radar_snapshot.json"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "apex_radar_leaderboard",
        "description": "Ranked leaderboard of Top 110+ revenue-proven Agent-Native platforms & YC25/26 standouts filterable by category, yc_only, and min_launches. Live 24x7 x402 API: https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Optional category substring filter"},
                "yc_only": {"type": "boolean", "default": False},
                "min_launches": {"type": "integer", "minimum": 0},
                "limit": {"type": "integer", "default": 20, "minimum": 1, "maximum": 100},
            },
        },
    },
    {
        "name": "apex_radar_launches",
        "description": "Query 2nd-order productized launches classified by viral archetype (REA_REVERSE, VIRAL_MEDIA_CLONE, GTM_ENRICH_POACH, LIVE_ARENA_BENCH, DAY0_NEWSJACK, WRITE_RAIL_INFRA, VERTICAL_AGENT).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "archetype": {"type": "string", "description": "Optional archetype filter"},
                "platform": {"type": "string", "description": "Optional platform slug or domain"},
                "min_tier": {"type": "string", "enum": ["S", "A", "B"], "description": "Minimum ambition tier (S|A|B)"},
                "sort": {"type": "string", "enum": ["ambition", "recent"], "default": "ambition"},
                "interactive_only": {"type": "boolean", "default": False},
                "limit": {"type": "integer", "default": 20, "minimum": 1, "maximum": 100},
            },
        },
    },
    {
        "name": "apex_radar_dissect",
        "description": "Deep 4-dimension genome dissection for an indexed platform slug/domain or any public HTTPS URL (SSRF-hardened, $0 on fake-200).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Platform slug (e.g. treg, firecrawl), domain, or https:// URL"},
                "refresh": {"type": "boolean", "default": False},
            },
            "required": ["target"],
        },
    },
    {
        "name": "apex_radar_x_videos",
        "description": "Catalog of X viral launch videos & product demo hooks (3s hook, proof mechanic, visual format, CTA URL).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string", "description": "Optional platform slug filter"},
                "limit": {"type": "integer", "default": 15, "minimum": 1, "maximum": 100},
            },
        },
    },
    {
        "name": "apex_radar_diff_feed",
        "description": "Monotonic cursor delta stream (since_cursor) emitting PLATFORM_INDEXED, NEW_AMBITIOUS_CARD, ENDPOINT_SURGE, PRICING_SHIFT, and X_VIRAL_LAUNCH events.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "since_cursor": {"type": "integer", "default": 0, "minimum": 0},
                "event_types": {"type": "array", "items": {"type": "string"}},
                "limit": {"type": "integer", "default": 20, "minimum": 1, "maximum": 100},
            },
        },
    },
]

_TOOL_MODE_MAP = {
    "apex_radar_leaderboard": "leaderboard",
    "apex_radar_launches": "launches",
    "apex_radar_dissect": "dissect",
    "apex_radar_x_videos": "x_videos",
    "apex_radar_diff_feed": "diff_feed",
}


def resolve_mcp_db_path(explicit_db: str | Path | None = None) -> Path:
    if explicit_db:
        p = Path(explicit_db).expanduser().resolve()
        if p.is_file():
            return p
    env_db = os.environ.get("APEX_GENOME_DB_PATH")
    if env_db:
        ep = Path(env_db).expanduser().resolve()
        if ep.is_file():
            return ep
    local_db = Path("genome.sqlite3").resolve()
    if local_db.is_file():
        return local_db

    cache_db = Path(tempfile.gettempdir()) / "apex_genome_mcp_snapshot.sqlite3"
    if not cache_db.is_file() or cache_db.stat().st_size == 0:
        if DEFAULT_SNAPSHOT_PATH.is_file():
            snapshot_bootstrap(cache_db, DEFAULT_SNAPSHOT_PATH)
        else:
            seed_only_bootstrap(cache_db, DEFAULT_SEED_PATH)
    return cache_db


def dispatch_tool(name: str, arguments: dict[str, Any] | None = None, *, db_path: str | Path | None = None) -> dict[str, Any]:
    mode = _TOOL_MODE_MAP.get(name)
    if not mode:
        raise ValueError(f"Unknown MCP tool: {name}")
    payload = dict(arguments or {})
    payload["mode"] = mode
    resolved = resolve_mcp_db_path(db_path)
    res = query_genome(payload, resolved, price_micros=LIST_PRICE_MICROS)
    res["live_x402_endpoint"] = "https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live"
    return res


def handle_jsonrpc_message(msg: dict[str, Any], *, db_path: str | Path | None = None) -> dict[str, Any] | None:
    req_id = msg.get("id")
    method = str(msg.get("method") or "")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "apex-platform-genome-radar", "version": __version__},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tname = str(params.get("name") or "")
        targs = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        try:
            res = dispatch_tool(tname, targs, db_path=db_path)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}],
                    "isError": not bool(res.get("ok", True)),
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)})}],
                    "isError": True,
                },
            }
    if req_id is None:
        return None
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve_mcp_stdio(*, db_path: str | Path | None = None) -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except Exception:
            continue
        if isinstance(msg, dict):
            resp = handle_jsonrpc_message(msg, db_path=db_path)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
    return 0


def main() -> int:
    return serve_mcp_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
