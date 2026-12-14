"""Unit tests for Layer 0 Sovereign Ecosystem Bar & Radial Map SSOT.

Verifies iyou_link promotion to ACTIVE core status, canonical protocol
ordering (idp / link / wun / ...), Radial Map layout data, and the strict
zero-CamelCase brand invariant.

Run with:
    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import generate_templates as gt  # noqa: E402


BANNED_BRAND_FORM = "i" + "You"


class Layer0EcosystemBarAndMapTests(unittest.TestCase):
    def test_link_is_active_violet_core_second_in_catalog(self) -> None:
        slugs = [app.slug for app in gt.ECOSYSTEM_CATALOG]
        self.assertEqual(len(slugs), 30)
        self.assertEqual(slugs[:5], ["idp", "link", "wun", "chat", "meet"])
        self.assertIn("noti", slugs)
        self.assertIn("file", slugs)

        file_app = next(app for app in gt.ECOSYSTEM_CATALOG if app.slug == "file")
        self.assertEqual(file_app.name, "iyou_file")
        self.assertEqual(file_app.url, "https://file.iyou.me")
        self.assertEqual(file_app.color, "cyan")
        self.assertEqual(file_app.descriptor, "Sovereign File Vault")
        self.assertEqual(file_app.status, gt.STATUS_ACTIVE)
        self.assertTrue(file_app.show_in_topbar)

        link_app = gt.ECOSYSTEM_CATALOG[1]
        self.assertEqual(link_app.slug, "link")
        self.assertEqual(link_app.name, "iyou_link")
        self.assertEqual(link_app.url, "https://link.iyou.me")
        self.assertEqual(link_app.status, gt.STATUS_ACTIVE)
        self.assertEqual(link_app.color, "violet")
        self.assertEqual(link_app.ring, "core")
        self.assertTrue(link_app.show_in_topbar)

        self.assertEqual(gt.APP_STATUS["link"], gt.STATUS_ACTIVE)
        self.assertEqual(gt.APP_COLORS["link"], "violet")
        self.assertEqual(gt.MAP_CORE_SLUG, "link")
        self.assertNotIn("link", gt.get_map_ring_3_slugs())
        self.assertEqual(len(gt.get_map_ring_3_slugs()), 18)
        self.assertIn("noti", gt.get_map_ring_3_slugs())
        self.assertIn("file", gt.get_map_ring_3_slugs())

    def test_ecosystem_bar_renders_link_as_live_anchor_after_idp(self) -> None:
        bar_html = gt.generate_ecosystem_bar("wun", "violet")

        # Must render as a direct <a href="https://link.iyou.me"> anchor, never an intercept button
        self.assertIn(
            '<a href="https://link.iyou.me" data-app-slug="link" '
            'class="text-violet-400 hover:text-violet-300 dark:text-violet-700 dark:hover:text-violet-600">link</a>',
            bar_html,
        )
        self.assertNotIn("openEcosystemModal('link'", bar_html)

        # Verify topbar link ordering: idp -> link -> wun
        topbar_slugs = re.findall(r'data-app-slug="([a-z0-9]+)"', bar_html)
        self.assertEqual(topbar_slugs[:5], ["idp", "link", "wun", "chat", "meet"])

        # When viewing iyou_link itself, the link anchor is bold + underlined
        link_bar_html = gt.generate_ecosystem_bar("link", "violet")
        self.assertIn(
            '<a href="https://link.iyou.me" data-app-slug="link" '
            'class="text-violet-400 hover:text-violet-300 dark:text-violet-700 dark:hover:text-violet-600 font-bold underline">link</a>',
            link_bar_html,
        )

    def test_radial_map_payload_exposes_link_as_active_core(self) -> None:
        bar_html = gt.generate_ecosystem_bar("wun", "violet")

        reg_match = re.search(
            r'<script type="application/json" id="iyou-ecosystem-registry-data">(.*?)</script>',
            bar_html,
            re.DOTALL,
        )
        self.assertIsNotNone(reg_match, "Embedded ecosystem registry JSON not found")
        registry = json.loads(reg_match.group(1))
        self.assertEqual(registry["link"]["status"], "ACTIVE")
        self.assertEqual(registry["link"]["url"], "https://link.iyou.me")
        self.assertEqual(registry["link"]["color"], "violet")

        layout_match = re.search(
            r'<script type="application/json" id="iyou-map-layout-data">(.*?)</script>',
            bar_html,
            re.DOTALL,
        )
        self.assertIsNotNone(layout_match, "Embedded map layout JSON not found")
        layout = json.loads(layout_match.group(1))
        self.assertEqual(layout["core"], "link")
        self.assertEqual(layout["nucleus"], ["wun", "chat", "meet"])
        self.assertEqual(layout["ring1"], ["poly", "name", "hive"])
        self.assertNotIn("link", layout["ring3"])

    def test_disk_templates_and_roster_match_generator_and_brand_invariant(self) -> None:
        canonical_bar = (REPO_ROOT / "templates" / "includes" / "_ecosystem_bar.html").read_text(encoding="utf-8")
        generated_bar = gt.generate_ecosystem_bar("wun", "violet")
        self.assertEqual(canonical_bar, generated_bar)
        self.assertNotIn(BANNED_BRAND_FORM, canonical_bar)

        roster_md = (REPO_ROOT / "docs" / "ECOSYSTEM_CANONICAL_ROSTER.md").read_text(encoding="utf-8")
        self.assertIn("| 2 | link | iyou_link | https://link.iyou.me | core | ACTIVE | violet |", roster_md)
        self.assertNotIn(BANNED_BRAND_FORM, roster_md)


if __name__ == "__main__":
    unittest.main()
