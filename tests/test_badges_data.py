#!/usr/bin/env python3
"""
Unit tests for GitHub Profile Achievements Registry & CLI.
"""

import json
import os
import unittest

class TestAchievementsRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.data_path = os.path.join(base_dir, "data", "badges.json")
        with open(cls.data_path, "r", encoding="utf-8") as f:
            cls.registry = json.load(f)

    def test_registry_structure(self):
        self.assertIn("badges", self.registry)
        self.assertGreaterEqual(len(self.registry["badges"]), 7)

    def test_badge_fields(self):
        required_fields = ["id", "name", "category", "description", "tiers", "api", "rules"]
        for badge in self.registry["badges"]:
            for field in required_fields:
                self.assertIn(field, badge, f"Badge {badge.get('id')} missing {field}")

    def test_tier_ordering(self):
        for badge in self.registry["badges"]:
            tiers = badge["tiers"]
            thresholds = [t["threshold"] for t in tiers]
            self.assertEqual(thresholds, sorted(thresholds), f"Tiers in {badge['id']} must be ordered by threshold")

    def test_asset_names(self):
        for badge in self.registry["badges"]:
            for t in badge["tiers"]:
                self.assertTrue(t["asset"].endswith(".png"), f"Asset {t['asset']} must be PNG")

if __name__ == "__main__":
    unittest.main()
