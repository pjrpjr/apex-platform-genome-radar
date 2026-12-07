"""Comprehensive pure-stdlib unit tests for apex_platform_genome."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sys

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

from apex_genome.crawler import DEFAULT_SEED_PATH, classify_archetype, load_seed, seed_only_bootstrap
from apex_genome.engine import query_genome
from apex_genome.portal_builder import build_portal
from apex_genome.security import SSRFBlockedError, detect_fake_200, validate_public_https_url
from apex_genome.store import GenomeStore


class TestApexGenome(unittest.TestCase):
    def test_seed_catalog_depth(self) -> None:
        platforms = load_seed(DEFAULT_SEED_PATH)
        self.assertGreaterEqual(len(platforms), 65)
        slugs = [p["slug"] for p in platforms]
        self.assertEqual(len(slugs), len(set(slugs)), "Duplicate slugs in seed catalog")
        treg = next(p for p in platforms if p["slug"] == "treg")
        self.assertGreaterEqual(len(treg["known_ambitious_cards"]), 20)

    def test_ssrf_and_fake200_protections(self) -> None:
        for bad in (
            "http://127.0.0.1/admin",
            "https://127.0.0.1:8080/secret",
            "https://169.254.169.254/latest/meta-data/",
            "https://10.0.0.1/internal",
            "https://192.168.1.50/",
            "https://localhost/test",
            "file:///etc/passwd",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(SSRFBlockedError):
                    validate_public_https_url(bad)

        self.assertEqual(validate_public_https_url("https://treg.to/rea-seo"), "https://treg.to/rea-seo")
        fake, reason = detect_fake_200(200, "<html><body>Just a moment... cf-browser-verification</body></html>")
        self.assertTrue(fake)
        self.assertIn("interstitial_challenge", reason)

    def test_five_query_modes_cache_and_void_billing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "genome.sqlite3"
            stats = seed_only_bootstrap(db_path)
            self.assertGreaterEqual(stats["platforms_total"], 65)
            self.assertGreaterEqual(stats["ambitious_launches_total"], 30)

            # 1. leaderboard (cold -> warm 10%)
            r1 = query_genome({"mode": "leaderboard", "limit": 10}, db_path)
            self.assertTrue(r1["ok"])
            self.assertEqual(r1["billing"]["charge_factor"], 1.0)
            self.assertFalse(r1["billing"]["cache_hit"])
            self.assertGreaterEqual(len(r1["data"]["platforms"]), 10)

            r1_warm = query_genome({"mode": "leaderboard", "limit": 10}, db_path)
            self.assertTrue(r1_warm["ok"])
            self.assertTrue(r1_warm["billing"]["cache_hit"])
            self.assertEqual(r1_warm["billing"]["charge_factor"], 0.1)
            self.assertEqual(r1_warm["billing"]["price_micros_effective"], 5000)

            # 2. launches
            r2 = query_genome({"mode": "launches", "archetype": "REA_REVERSE", "limit": 10}, db_path)
            self.assertTrue(r2["ok"])
            self.assertGreaterEqual(len(r2["data"]["launches"]), 3)
            self.assertTrue(all(x["archetype"] == "REA_REVERSE" for x in r2["data"]["launches"]))

            # 3. dissect indexed + unreachable SSRF $0 void
            r3 = query_genome({"mode": "dissect", "target": "treg"}, db_path)
            self.assertTrue(r3["ok"])
            self.assertEqual(r3["data"]["platform"]["domain"], "treg.to")

            r_ssrf = query_genome({"mode": "dissect", "target": "https://127.0.0.1/leak"}, db_path)
            self.assertFalse(r_ssrf["ok"])
            self.assertEqual(r_ssrf["billing"]["charge_factor"], 0.0)
            self.assertEqual(r_ssrf["billing"]["price_micros_effective"], 0)

            # Fake 200 live dissect yields $0
            with mock.patch("apex_genome.engine._http_fetch", return_value=(200, "Access Denied", "https://example.invalid")):
                r_fake = query_genome({"mode": "dissect", "target": "https://example.invalid/"}, db_path)
                self.assertFalse(r_fake["ok"])
                self.assertEqual(r_fake["billing"]["charge_factor"], 0.0)

            # 4. x_videos
            r4 = query_genome({"mode": "x_videos", "limit": 5}, db_path)
            self.assertTrue(r4["ok"])
            self.assertGreaterEqual(len(r4["data"]["x_videos"]), 2)

            # 5. diff_feed monotonic cursor pagination
            d1 = query_genome({"mode": "diff_feed", "since_cursor": 0, "limit": 5}, db_path)
            self.assertTrue(d1["ok"])
            self.assertEqual(len(d1["data"]["events"]), 5)
            c1 = d1["data"]["next_cursor"]
            d2 = query_genome({"mode": "diff_feed", "since_cursor": c1, "limit": 5}, db_path)
            self.assertTrue(d2["ok"])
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
            self.assertNotIn("tailwindcss", html_text.lower())
            # Zero raw emoji codepoints
            emoji_re = re.compile(r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF]")
            self.assertIsNone(emoji_re.search(html_text), "TG-008 forbids raw emojis in HTML")
            self.assertIn("#FBFBF8", html_text)
            self.assertIn("#118453", html_text)
            self.assertEqual(classify_archetype("https://monid.ai/hypit", "Clone viral", ""), "VIRAL_MEDIA_CLONE")
