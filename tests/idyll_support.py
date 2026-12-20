"""Shared sample articles and assertions for testing individual Idyll answers."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_checker import check_source


EASY = "idyll-calculator-v2"
HARD = "idyll-scroll-story-v1"
FIXTURES = ROOT / "tests" / "fixtures" / "idyll"
CALCULATOR = (FIXTURES / "easy.idyll").read_text(encoding="utf-8")
STORY = (FIXTURES / "hard.idyll").read_text(encoding="utf-8")


class IdyllTestCase(unittest.TestCase):
    def change_text(self, article, original, replacement):
        """Change exactly one part of an example, even if the fixture changes later."""
        self.assertEqual(article.count(original), 1, f"Expected one occurrence of {original!r}")
        self.assertNotEqual(original, replacement)
        changed_article = article.replace(original, replacement, 1)
        return changed_article

    def assert_criterion(self, report, criterion_id, expected):
        """Check the named result, since one edit can affect several criteria."""
        self.assertTrue(report["compiled"], report["error"])
        self.assertIsNone(report["error"])
        matches = []
        for check in report["tests"]:
            if check["id"] == criterion_id:
                matches.append(check)
        self.assertEqual(len(matches), 1, f"Expected one {criterion_id!r} check in {report}")
        self.assertIs(matches[0]["passed"], expected, matches[0])
