"""Comprehensive pure-stdlib unit tests for apex_platform_genome v1.5.0."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sys

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

from apex_genome.crawler import (
    DEFAULT_SEED_PATH,
    classify_archetype,
    is_noise_launch,
    load_seed,
    score_ambitious_launch,
    seed_only_bootstrap,
)
from apex_genome.engine import query_genome
from apex_genome.portal_builder import build_portal
from apex_genome.security import SSRFBlockedError, detect_fake_200, validate_public_https_url
from apex_genome.store import GenomeStore


class TestApexGenome(unittest.TestCase):
    def test_seed_catalog_depth(self) -> None:
        platforms = load_seed(DEFAULT_SEED_PATH)
        self.assertGreaterEqual(len(platforms), 110)
        slugs = [p["slug"] for p in platforms]
        self.assertEqual(len(slugs), len(set(slugs)), "Duplicate slugs in seed catalog")
        treg = next(p for p in platforms if p["slug"] == "treg")
        self.assertGreaterEqual(len(treg["known_ambitious_cards"]), 20)

    def test_html_metadata_and_sibling_failover(self) -> None:
        from apex_genome.crawler import extract_html_metadata
        sample = (
            '<html><head><title>Acme Sandbox</title>'
            '<meta property="og:video" content="https://cdn.example.com/demo.mp4">'
            '</head><body><a href="/playground">Try it live</a>'
            '<a href="https://x.com/acme_ai/status/1234567890">Launch</a></body></html>'
        )
        meta = extract_html_metadata(sample, base_url="https://acme.example/")
        self.assertTrue(meta["interactive_playground"])
        self.assertIn("https://x.com/acme_ai/status/1234567890", meta["media_x_links"])
        self.assertIn("https://cdn.example.com/demo.mp4", meta["media_x_links"])

        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "genome.sqlite3"
            seed_only_bootstrap(db_path)

            def _mock_sib(card_id: str, inputs: dict) -> dict:
                if card_id == "us_zero_ram_web_markdown_fetch_live":
                    self.assertLessEqual(set(inputs.keys()), {"url", "max_chars", "timeout"})
                    return {
                        "ok": True, "http_status": 200, "final_url": inputs["url"],
                        "title": "CF Protected Site", "meta_description": "Live playground without signup.",
                        "markdown": "Try our live playground with no signup required.",
                    }
                return {"ok": True, "signals": [{"source": "hn", "title": "Trending"}]}

            with mock.patch("apex_genome.engine._http_fetch", return_value=(403, "Forbidden", "https://cf.example/")):
                res = query_genome(
                    {"mode": "dissect", "target": "https://cf.example/", "include_social_pain": True},
                    db_path,
                    sibling_invoker=_mock_sib,
                )
                self.assertTrue(res["ok"])
                self.assertIn("us_zero_ram_web_markdown_fetch_live", res["data"]["recursive_nodes_used"])
                self.assertIn("bazaar_intel_ad_social_waterfall_live", res["data"]["recursive_nodes_used"])

    def test_noise_filter_and_ambition_scoring(self) -> None:
        for bad_url, bad_title, bad_desc in (
            ("https://groq.com/blog/recruitment-fraud", "Recruitment Fraud Awareness | Groq", "Beware of job scams"),
            ("https://cursor.com/terms/grok-bot", "Cursor · Grok Bot Terms", "Terms of service"),
            ("https://lindy.ai/blog/grok-bot-explained", "Grok Bot Explained: Pricing, Plans, and How It Works", ""),
            ("https://posthog.com/api", "Api", ""),
            ("https://firecrawl.dev/blog", "Firecrawl Blog | AI Agents", ""),
        ):
            with self.subTest(bad_title=bad_title):
                self.assertTrue(is_noise_launch(bad_url, bad_title, bad_desc))

        self.assertFalse(is_noise_launch("https://treg.to/rea-seo", "REA for SEO", "Reverse engineer any company SEO"))

        s_hypit, t_hypit, f_hypit, leg_hypit = score_ambitious_launch({
            "url": "https://monid.ai/hypit",
            "title": "Hypit x Monid Viral Video Cloner",
            "description": "Clone a viral video shot-by-shot for $0.14",
            "archetype": "VIRAL_MEDIA_CLONE",
            "published_cost_proof": "$0.14/4s 480p",
            "interactive_playground": False,
            "media_x_links": ["https://monid.ai/hypit.mp4"],
            "verification_status": "live_http_200",
        })
        self.assertGreaterEqual(s_hypit, 80)
        self.assertEqual(t_hypit, "S")
        self.assertIn("->", f_hypit)
        self.assertIsNotNone(leg_hypit)

        s_minor, t_minor, _, _ = score_ambitious_launch({
            "url": "https://example.com/blog/introducing-cli",
            "title": "Minor CLI Patch",
            "description": "Added flag",
            "archetype": "VERTICAL_AGENT",
            "published_cost_proof": None,
            "interactive_playground": False,
            "media_x_links": [],
            "verification_status": "seeded",
        })
        self.assertEqual(t_minor, "B")
        self.assertLess(s_minor, 65)

    def test_ssrf_and_fake200_protections(self) -> None:
        for bad in (
            "http://127.0.0.1/admin",
            "https://127.0.0.1:8080/secret",
            "https://169.254.169.254/latest/meta-data/",
            "https://10.0.0.1/internal",
            "https://localhost/test",
            "file:///etc/passwd",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(SSRFBlockedError):
                    validate_public_https_url(bad)

        fake, reason = detect_fake_200(200, "<html><body>Just a moment... cf-browser-verification</body></html>")
        self.assertTrue(fake)
        self.assertIn("interstitial_challenge", reason)

    def test_five_query_modes_tier_filter_and_video_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "genome.sqlite3"
            stats = seed_only_bootstrap(db_path)
            self.assertGreaterEqual(stats["platforms_total"], 65)
            self.assertGreaterEqual(stats["s_tier_launches"], 3)

            # Verify launches min_tier="S" returns strictly S-tier sorted by ambition_score DESC
            r_s = query_genome({"mode": "launches", "min_tier": "S", "limit": 20}, db_path)
            self.assertTrue(r_s["ok"])
            s_list = r_s["data"]["launches"]
            self.assertGreaterEqual(len(s_list), 3)
            self.assertTrue(all(x["ambition_tier"] == "S" for x in s_list))
            scores = [x["ambition_score"] for x in s_list]
            self.assertEqual(scores, sorted(scores, reverse=True))

            # ArchiveCache warm hit (10%)
            r_s_warm = query_genome({"mode": "launches", "min_tier": "S", "limit": 20}, db_path)
            self.assertTrue(r_s_warm["billing"]["cache_hit"])
            self.assertEqual(r_s_warm["billing"]["charge_factor"], 0.1)

            # x_videos deduplicates by (platform_slug, cta_url)
            with GenomeStore(db_path) as st:
                st.upsert_x_video(
                    platform_slug="baseten", post_url="https://stream.mux.com/1.mp4",
                    title="Voice Stack", hook_3s="h1", proof_mechanic="p1", visual_format="mp4",
                    cta_url="https://baseten.co/blog/voice",
                )
                st.upsert_x_video(
                    platform_slug="baseten", post_url="https://stream.mux.com/2.mp4",
                    title="Voice Stack", hook_3s="h2", proof_mechanic="p2", visual_format="mp4",
                    cta_url="https://baseten.co/blog/voice",
                )
            r_v = query_genome({"mode": "x_videos", "platform": "baseten", "limit": 10}, db_path)
            self.assertEqual(len(r_v["data"]["x_videos"]), 1)

            # SSRF $0 void
            r_ssrf = query_genome({"mode": "dissect", "target": "https://127.0.0.1/leak"}, db_path)
            self.assertFalse(r_ssrf["ok"])
            self.assertEqual(r_ssrf["billing"]["price_micros_effective"], 0)

            with mock.patch("apex_genome.engine._http_fetch", return_value=(200, "Access Denied", "https://example.invalid")):
                r_fake = query_genome({"mode": "dissect", "target": "https://example.invalid/"}, db_path)
                self.assertFalse(r_fake["ok"])
                self.assertEqual(r_fake["billing"]["charge_factor"], 0.0)

            # diff_feed cursor pagination
            d1 = query_genome({"mode": "diff_feed", "since_cursor": 0, "limit": 5}, db_path)
            c1 = d1["data"]["next_cursor"]
            d2 = query_genome({"mode": "diff_feed", "since_cursor": c1, "limit": 5}, db_path)
            self.assertGreater(d2["data"]["next_cursor"], c1)

    def test_portal_tg008_regression_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "genome.sqlite3"
            out_dir = Path(tmp) / "docs"
            seed_only_bootstrap(db_path)
            with GenomeStore(db_path) as store:
                snap = store.export_snapshot_dict()
            res = build_portal(snap, out_dir)
            self.assertTrue(res["ok"])
            self.assertLess(res["index_bytes"], 50 * 1024, "TG-008 requires portal < 50KB")

            html_text = Path(res["index_path"]).read_text(encoding="utf-8")
            self.assertNotIn("<script src=", html_text.lower())
            self.assertNotIn("https://cdn.", html_text.lower())
            emoji_re = re.compile(r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF]")
            self.assertIsNone(emoji_re.search(html_text), "TG-008 forbids raw emojis in HTML")
            self.assertIn("S-Tier", html_text)
            self.assertIn("https://bazaar.fastmesh.dev/wallet", html_text)
            self.assertIn("https://glama.ai/mcp/connectors/io.github.pjrpjr/apex-platform-genome-radar", html_text)
            self.assertIn("https://bazaar.fastmesh.dev/x402/cards/apex_platform_genome_radar_live/mcp", html_text)
            self.assertEqual(classify_archetype("https://monid.ai/hypit", "Clone viral", ""), "VIRAL_MEDIA_CLONE")

    def test_mcp_server_dispatch_and_snapshot_bootstrap(self) -> None:
        from apex_genome.crawler import snapshot_bootstrap
        from apex_genome.mcp_server import handle_jsonrpc_message

        with tempfile.TemporaryDirectory() as tmp:
            db1 = Path(tmp) / "src.sqlite3"
            seed_only_bootstrap(db1)
            with GenomeStore(db1) as st:
                snap = st.export_snapshot_dict()
            snap_file = Path(tmp) / "snap.json"
            build_portal(snap, tmp)
            (Path(tmp) / "radar_snapshot.json").rename(snap_file)

            db2 = Path(tmp) / "mcp.sqlite3"
            snapshot_bootstrap(db2, snap_file)
            resp = handle_jsonrpc_message(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "apex_radar_launches", "arguments": {"min_tier": "S", "limit": 5}},
                },
                db_path=db2,
            )
            self.assertIsNotNone(resp)
            self.assertFalse(resp["result"]["isError"])
