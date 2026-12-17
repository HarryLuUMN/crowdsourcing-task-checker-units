"""Contract checks for the standalone runner and current six-task manifest."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_checker import check_source

PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT") or os.environ.get("CROWDCODE_PLATFORM") or ROOT)


class RunnerTests(unittest.TestCase):
    def test_manifest_covers_exactly_the_current_six_tasks(self):
        tasks = json.loads((ROOT / "tasks.json").read_text())["tasks"]
        registry = json.loads((ROOT / "registry.json").read_text())
        self.assertEqual(len(tasks), 6)
        self.assertEqual({task["id"] for task in tasks}, set(registry))
        self.assertEqual({(task["dsl"], task["difficulty"]) for task in tasks}, {
            (dsl, difficulty) for dsl in ["idyll", "penrose", "vegalite"]
            for difficulty in ["easy", "hard"]
        })
        for relative in registry.values():
            self.assertTrue((ROOT / relative).is_file())

    def test_retired_task_id_is_not_silently_dispatched(self):
        with self.assertRaisesRegex(ValueError, "six current"):
            check_source("knitscript-plain-v1", "anything", PLATFORM)

    def test_missing_oversized_or_wrong_type_source_cannot_pass(self):
        for source in ["", " " * 100001, None]:
            with self.subTest(source_type=type(source).__name__):
                result = check_source("idyll-calculator-v2", source, PLATFORM)
                self.assertFalse(result["passed"])
                self.assertFalse(result["compiled"])
                self.assertEqual(result["passed_count"], 0)

    def test_compiler_errors_return_a_failed_unit_for_each_dsl(self):
        for task in ["vega-lite-bar-v1", "penrose-nested-v1", "idyll-calculator-v2"]:
            with self.subTest(task=task):
                result = check_source(task, "INVALID [ broken source", PLATFORM)
                self.assertFalse(result["passed"])
                self.assertFalse(result["compiled"])
                self.assertIsNotNone(result["error"])
                self.assertTrue(result["tests"][0]["message"])

    def test_cli_rejects_an_unknown_task_without_success_json(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "run_checker.py"), "--task-id", "unknown", "--source", "-",
             "--platform", str(PLATFORM)],
            input="test", text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("six current", result.stderr)

    def run_chart_summary(self, source):
        # Simulate opening a saved answer outside the repository in VS Code.
        with tempfile.TemporaryDirectory(prefix="My charts ") as folder:
            answer = Path(folder) / "Sales by category.json"
            if source is not None:
                answer.write_text(json.dumps(source), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "run_checker.py"), "--task-id", "vega-lite-bar-v1",
                 "--source", str(answer), "--summary"],
                cwd=folder, text=True, capture_output=True, timeout=45, check=False,
            )

    def test_summary_accepts_a_saved_chart_outside_the_repository(self):
        chart = json.loads((ROOT / "tests/fixtures/vegalite/easy.json").read_text())
        result = self.run_chart_summary(chart)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)
        self.assertIn("13/13", result.stdout)

    def test_summary_identifies_a_missing_chart_title(self):
        chart = json.loads((ROOT / "tests/fixtures/vegalite/easy.json").read_text())
        del chart["title"]
        result = self.run_chart_summary(chart)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL", result.stdout)
        self.assertIn("12/13", result.stdout)
        self.assertIn("chart-title", result.stdout)
        self.assertIn("Give your chart a title.", result.stdout)

    def test_summary_reports_a_missing_file_without_a_traceback(self):
        result = self.run_chart_summary(None)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("Sales by category.json", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
