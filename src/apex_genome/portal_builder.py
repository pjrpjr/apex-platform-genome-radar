"""Pure-stdlib TG-008 static viral leaderboard portal builder (<50KB, zero CDNs, zero emojis, py3.10+ clean)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def build_portal(snapshot: dict[str, Any], out_dir: str | Path) -> dict[str, Any]:
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    snap_path = out / "radar_snapshot.json"
    snap_path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")

    stats = snapshot.get("stats") or {}
    launches = list(snapshot.get("launches") or [])[:20]
    platforms = list(snapshot.get("platforms") or [])[:25]
    x_videos = list(snapshot.get("x_videos") or [])[:8]

    launch_cards_html = []
    for item in launches:
        arch = _esc(item.get("archetype") or "VERTICAL_AGENT")
        tier = _esc(item.get("ambition_tier") or "B")
        score = int(item.get("ambition_score") or 50)
        cost = _esc(item.get("legacy_cost_displaced") or item.get("published_cost_proof") or "Pay-per-outcome")
        play_badge = '<span class="badge play">Interactive Playground</span>' if item.get("interactive_playground") else ""
        launch_url = _esc(item.get("url"))
        launch_title = _esc(item.get("title"))
        launch_plat = _esc(item.get("platform_name"))
        launch_dt = _esc(item.get("launch_date") or "2026")
        launch_formula = _esc(item.get("causal_formula") or (item.get("description") or "")[:140])
        launch_status = _esc(item.get("verification_status"))
        tier_cls = "tier-s" if tier == "S" else ("tier-a" if tier == "A" else "")
        launch_cards_html.append(
            f'<article class="card" data-arch="{arch}" data-tier="{tier}">'
            f'<div class="card-top"><span class="badge {tier_cls}">{tier}-Tier ({score})</span><span class="badge arch">{arch}</span></div>'
            f'<h3><a href="{launch_url}" target="_blank" rel="noopener">{launch_title}</a></h3>'
            f'<p class="meta">{launch_plat} · {launch_dt} · <span class="cost">{cost}</span></p>'
            f'<p class="desc">{launch_formula}</p>'
            f'<div class="card-foot">{play_badge}<span class="status">{launch_status}</span></div>'
            f'</article>'
        )

    platform_rows_html = []
    for idx, p in enumerate(platforms, 1):
        yc = _esc(p.get("yc_batch") or "-")
        stars = str(p.get("github_stars")) if p.get("github_stars") is not None else "-"
        llms = "Yes" if p.get("has_llms_txt") else "No"
        cards_cnt = int(p.get("ambitious_card_count") or 0)
        score = p.get("signal_score") or 0
        home_href = _esc((p.get("urls") or {}).get("home") or ("https://" + str(p.get("domain"))))
        p_name = _esc(p.get("name"))
        p_dom = _esc(p.get("domain"))
        p_cat = _esc(p.get("category"))
        platform_rows_html.append(
            f"<tr>"
            f"<td>{idx}</td>"
            f'<td><a href="{home_href}" target="_blank" rel="noopener">{p_name}</a> <span class="muted">{p_dom}</span></td>'
            f"<td>{p_cat}</td>"
            f"<td>{yc}</td>"
            f'<td class="num">{cards_cnt}</td>'
            f'<td class="num">{_esc(stars)}</td>'
            f"<td>{llms}</td>"
            f'<td class="num strong">{score}</td>'
            f"</tr>"
        )

    video_rows_html = []
    for v in x_videos:
        v_plat = _esc(v.get("platform_name") or v.get("platform_slug"))
        v_url = _esc(v.get("post_url"))
        v_title = _esc(v.get("title"))
        v_hook = _esc((v.get("hook_3s") or "")[:120])
        v_proof = _esc((v.get("proof_mechanic") or "")[:100])
        v_fmt = _esc(v.get("visual_format") or "-")
        video_rows_html.append(
            f"<tr>"
            f"<td>{v_plat}</td>"
            f'<td><a href="{v_url}" target="_blank" rel="noopener">{v_title}</a></td>'
            f"<td>{v_hook}</td>"
            f"<td>{v_proof}</td>"
            f"<td>{v_fmt}</td>"
            f"</tr>"
        )

    gen_at = _esc(snapshot.get("generated_at"))
    p_tot = int(stats.get("platforms_total") or 0)
    p_live = int(stats.get("platforms_live_http") or 0)
    s_tot = int(stats.get("s_tier_launches") or 0)
    l_tot = int(stats.get("ambitious_launches_total") or 0)

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Apex Agent-Native Genome Radar | S-Tier Launches &amp; Top 115+ Platforms</title>
<meta name="description" content="Purified S/A/B reverse-engineering radar across Top 115+ revenue-proven Agent-Native platforms, 2nd-order outcome cards, and X launch video formulas.">
<style>
:root{{--bg:#FBFBF8;--surf:#F3F3EF;--ink:#10110F;--muted:#5E615B;--line:#E4E4DE;--acc:#118453;--acc-bg:#E7F4ED;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Inter","Segoe UI",sans-serif;line-height:1.5;font-size:15px}}
a{{color:var(--acc);text-decoration:none}}a:hover{{text-decoration:underline}}
.wrap{{max-width:1120px;margin:0 auto;padding:28px 20px 64px}}
header{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:28px}}
.brand{{font-weight:700;font-size:16px;letter-spacing:-.02em;color:var(--ink)}}
.nav{{display:flex;gap:14px;font-size:13px;color:var(--muted);flex-wrap:wrap}}
.hero{{background:var(--surf);border:1px solid var(--line);border-radius:12px;padding:28px;margin-bottom:28px}}
.kicker{{display:inline-block;background:var(--acc-bg);color:var(--acc);font-size:12px;font-weight:600;padding:3px 10px;border-radius:99px;margin-bottom:10px}}
h1{{margin:0 0 10px;font-size:32px;line-height:1.18;letter-spacing:-.03em}}
.sub{{color:var(--muted);max-width:740px;margin:0 0 18px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:18px 0}}
.stat{{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:12px 14px}}
.stat .v{{font-size:22px;font-weight:700;color:var(--ink)}}.stat .k{{font-size:12px;color:var(--muted)}}
.cta-row{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px;align-items:center}}
.btn{{display:inline-block;background:var(--acc);color:#fff;padding:10px 16px;border-radius:8px;font-weight:600;font-size:13px;border:none;cursor:pointer}}
.btn.sec{{background:var(--bg);color:var(--ink);border:1px solid var(--line)}}
pre.cmd{{background:#10110F;color:#FBFBF8;padding:12px 14px;border-radius:8px;font-size:12px;overflow-x:auto;margin:12px 0 0}}
section{{margin-top:36px}}
h2{{font-size:20px;margin:0 0 14px;letter-spacing:-.02em}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}}
.fbtn{{background:var(--surf);border:1px solid var(--line);color:var(--ink);padding:6px 12px;border-radius:99px;font-size:12px;cursor:pointer}}
.fbtn.active{{background:var(--acc);color:#fff;border-color:var(--acc)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}}
.card{{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:8px}}
.card-top{{display:flex;justify-content:space-between;align-items:center;font-size:11px;gap:6px}}
.badge{{padding:2px 8px;border-radius:4px;font-weight:600;background:var(--surf);color:var(--ink);border:1px solid var(--line)}}
.badge.tier-s{{background:#10110F;color:#FBFBF8;border-color:#10110F}}
.badge.tier-a{{background:var(--acc-bg);color:var(--acc);border-color:transparent}}
.badge.arch{{background:var(--acc-bg);color:var(--acc);border-color:transparent}}
.badge.play{{background:#EEF2FF;color:#3730A3;border-color:transparent}}
.cost{{font-family:ui-monospace,monospace;font-size:12px;color:var(--acc);font-weight:600}}
.card h3{{margin:0;font-size:16px;line-height:1.3}}.card .meta{{margin:0;font-size:12px;color:var(--muted)}}.card .desc{{margin:0;font-size:13px;color:var(--ink)}}
.card-foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:11px;color:var(--muted)}}
table{{width:100%;border-collapse:collapse;font-size:13px;background:var(--bg);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{background:var(--surf);font-weight:600;color:var(--muted);font-size:12px}}
td.num{{text-align:right;font-family:ui-monospace,monospace}}td.strong{{color:var(--acc);font-weight:700}}
.muted{{color:var(--muted);font-size:12px}}
footer{{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}}
@media(max-width:640px){{h1{{font-size:24px}}table{{display:block;overflow-x:auto}}}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">Apex Agent-Native Genome Radar v1.5</div>
    <nav class="nav">
      <a href="#launches">S-Tier Launches</a>
      <a href="#leaderboard">Top Platforms</a>
      <a href="#x-formula">X Launch Video Formula</a>
      <a href="https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live" target="_blank" rel="noopener">Live Bazaar API ($0.05)</a>
    </nav>
  </header>

  <section class="hero">
    <span class="kicker">Updated {gen_at} · v1.5 Purified S/A/B Ambition Scoring</span>
    <h1>Reverse-Engineer the Top Agent-Native Launches Before Everyone Else</h1>
    <p class="sub">Zero-noise daily tracking across {p_tot} revenue-proven Agent-Native platforms and YC25/26 winners: 2nd-order productized outcome blackboxes, legacy SaaS price displacement, interactive playgrounds, and monotonic cursor diff_feed.</p>
    <div class="stats">
      <div class="stat"><div class="v">{p_tot} ({p_live} live)</div><div class="k">Apex Platforms Verified</div></div>
      <div class="stat"><div class="v">{s_tot} S-Tier</div><div class="k">Out of {l_tot} Purified Launches</div></div>
      <div class="stat"><div class="v">$0.05 / call</div><div class="k">x402 Full JSON &amp; diff_feed (10% Cache)</div></div>
    </div>
    <div class="cta-row">
      <a class="btn" href="https://bazaar.fastmesh.dev/card/apex_platform_genome_radar_live" target="_blank" rel="noopener">Inspect Live Bazaar Card ($0.05)</a>
      <a class="btn" href="https://bazaar.fastmesh.dev/wallet" target="_blank" rel="noopener">Top Up Card / Creem / USDC ($5+)</a>
      <a class="btn sec" href="https://bazaar.fastmesh.dev/x402/catalog" target="_blank" rel="noopener">x402 Catalog</a>
      <a class="btn sec" href="https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar" target="_blank" rel="noopener">Glama Connector</a>
      <a class="btn sec" href="./radar_snapshot.json" target="_blank" rel="noopener">JSON Snapshot</a>
      <button class="btn sec" id="copyCmdBtn" type="button">Copy x402 API Call</button>
    </div>
    <pre class="cmd" id="cliSnippet">curl -sS -X POST https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live -H "Content-Type: application/json" -d '{{"mode":"launches","min_tier":"S","limit":25}}'</pre>
    <pre class="cmd" style="margin-top:8px">Remote MCP (Claude/Cursor): https://bazaar.fastmesh.dev/x402/cards/apex_platform_genome_radar_live/mcp</pre>
  </section>

  <section id="launches">
    <h2>Top 20 Purified S/A-Tier Ambitious Cards</h2>
    <div class="filters" id="archFilters">
      <button class="fbtn active" data-filter="ALL">All</button>
      <button class="fbtn" data-filter="TIER_S">S-Tier Only</button>
      <button class="fbtn" data-filter="REA_REVERSE">REA Reverse</button>
      <button class="fbtn" data-filter="VIRAL_MEDIA_CLONE">Media Clone</button>
      <button class="fbtn" data-filter="GTM_ENRICH_POACH">GTM &amp; Poach</button>
      <button class="fbtn" data-filter="LIVE_ARENA_BENCH">Live Arena</button>
      <button class="fbtn" data-filter="WRITE_RAIL_INFRA">Write Infra</button>
    </div>
    <div class="grid" id="launchGrid">
      {"".join(launch_cards_html)}
    </div>
  </section>

  <section id="leaderboard">
    <h2>Top 25 Platforms by Live Structural Signal</h2>
    <table>
      <thead>
        <tr><th>#</th><th>Platform</th><th>Category</th><th>YC</th><th style="text-align:right">Launches</th><th style="text-align:right">GH Stars</th><th>llms.txt</th><th style="text-align:right">Signal</th></tr>
      </thead>
      <tbody>
        {"".join(platform_rows_html)}
      </tbody>
    </table>
  </section>

  <section id="x-formula">
    <h2>Deduplicated Launch Video &amp; Showcase Anatomy</h2>
    <table>
      <thead>
        <tr><th>Platform</th><th>Launch Demo</th><th>0-3s Hook</th><th>Verifiable Cost / Proof</th><th>Visual Format</th></tr>
      </thead>
      <tbody>
        {"".join(video_rows_html)}
      </tbody>
    </table>
  </section>

  <footer>
    <span>MIT Open Source · Pure Python Stdlib · Zero Tracking Cookies</span>
    <span><a href="https://github.com/pjrpjr/apex-platform-genome-radar" target="_blank" rel="noopener">GitHub</a> · <a href="https://bazaar.fastmesh.dev/x402/use/apex_platform_genome_radar_live" target="_blank" rel="noopener">x402 API</a> · <a href="https://bazaar.fastmesh.dev/wallet" target="_blank" rel="noopener">Creem / Card Wallet</a> · <a href="https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar" target="_blank" rel="noopener">Glama Connector</a></span>
  </footer>
</div>
<script>
document.querySelectorAll('#archFilters .fbtn').forEach(btn=>{{
  btn.addEventListener('click',()=>{{
    document.querySelectorAll('#archFilters .fbtn').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    const f=btn.dataset.filter;
    document.querySelectorAll('#launchGrid .card').forEach(c=>{{
      const show=(f==='ALL')||(f==='TIER_S'&&c.dataset.tier==='S')||(c.dataset.arch===f);
      c.style.display=show?'flex':'none';
    }});
  }});
}});
document.getElementById('copyCmdBtn').addEventListener('click',()=>{{
  const txt=document.getElementById('cliSnippet').textContent;
  if(navigator.clipboard)navigator.clipboard.writeText(txt);
  document.getElementById('copyCmdBtn').textContent='Copied to Clipboard';
  setTimeout(()=>{{document.getElementById('copyCmdBtn').textContent='Copy S-Tier API Call';}},1800);
}});
</script>
</body>
</html>
"""
    index_path = out / "index.html"
    index_path.write_text(html_doc, encoding="utf-8")
    return {
        "ok": True,
        "index_path": str(index_path),
        "index_bytes": len(html_doc.encode("utf-8")),
        "snapshot_path": str(snap_path),
    }
