"""Contract checks for the standalone runner and current six-task manifest."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_checker import check_source

PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT") or os.environ.get("CROWDCODE_PLATFORM")
                or ROOT.parent / "crowdsource-code-platform")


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


if __name__ == "__main__":
    unittest.main()
