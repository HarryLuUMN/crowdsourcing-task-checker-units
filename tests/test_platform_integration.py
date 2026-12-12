"""Exercise the public adapter with the real platform compilers and local answers.

No running server, task-catalog edit, or example-answer checkout is required.
CROWDCODE_PLATFORM selects an existing checkout with its Node dependencies.
"""

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT")
                or os.environ.get("CROWDCODE_PLATFORM")
                or ROOT.parent / "crowdsource-code-platform").resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PLATFORM))
from dsl_runtime import evaluate_runtime
from vega_task import evaluate_vega_runtime
from run_checker import check_source

# Load the hyphenated checkout exactly as a host can load a vendored package.
PACKAGE = "platform_integration_checker_units"
spec = importlib.util.spec_from_file_location(
    PACKAGE, ROOT / "__init__.py", submodule_search_locations=[str(ROOT)],
)
package = importlib.util.module_from_spec(spec)
sys.modules[PACKAGE] = package
spec.loader.exec_module(package)
check_task = package.check_task
TASKS = json.loads((ROOT / "tasks.json").read_text())["tasks"]


def compile_source(task, source):
    if task["dsl"] == "vegalite":
        return evaluate_vega_runtime(source)
    # These are the same bounded public compiler functions called by server.py.
    status, result = evaluate_runtime(source, task["dsl"] + "-playground-v1")
    if int(status) != 200:
        raise AssertionError(result)
    return result


class PlatformIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {}
        cls.compiled = {}
        cls.checked = {}
        extensions = {"idyll": "idyll", "penrose": "substance", "vegalite": "json"}
        for task in TASKS:
            task_id = task["id"]
            fixture = ROOT / "tests" / "fixtures" / task["dsl"] / (task["difficulty"] + "." + extensions[task["dsl"]])
            source = fixture.read_text()
            cls.sources[task_id] = source
            cls.compiled[task_id] = compile_source(task, source)
            cls.checked[task_id] = check_task(task_id, cls.compiled[task_id], source=source, platform=PLATFORM)

    def assert_frontend_contract(self, task_id, checked):
        self.assertTrue({"task_id", "passed", "passed_count", "total_count", "tests"} <= checked.keys())
        self.assertEqual(checked["task_id"], task_id)
        self.assertIs(type(checked["passed"]), bool)
        self.assertIs(type(checked["passed_count"]), int)
        self.assertIs(type(checked["total_count"]), int)
        self.assertGreater(checked["total_count"], 0)
        self.assertEqual(checked["total_count"], len(checked["tests"]))
        for test in checked["tests"]:
            self.assertTrue({"id", "label", "passed", "message"} <= test.keys())
            self.assertIs(type(test["passed"]), bool)
            for field in ("id", "label", "message"):
                self.assertIsInstance(test[field], str)
                self.assertTrue(test[field])
        self.assertEqual(checked["passed_count"], sum(test["passed"] for test in checked["tests"]))
        self.assertEqual(checked["passed"], checked["passed_count"] == checked["total_count"])
        self.assertEqual(len({test["id"] for test in checked["tests"]}), checked["total_count"])

    def assert_answer_passes(self, task_id):
        self.assertIs(self.compiled[task_id]["ok"], True)
        checked = self.checked[task_id]
        self.assert_frontend_contract(task_id, checked)
        self.assertTrue(checked["passed"], checked)
        self.assertIsNone(checked["error"])

    def test_real_idyll_easy_compilation_and_dispatch(self):
        self.assert_answer_passes("idyll-calculator-v2")

    def test_real_idyll_hard_compilation_and_dispatch(self):
        self.assert_answer_passes("idyll-scroll-story-v1")

    def test_real_penrose_easy_compilation_and_dispatch(self):
        self.assert_answer_passes("penrose-nested-v1")

    def test_real_penrose_hard_compilation_and_dispatch(self):
        self.assert_answer_passes("penrose-regions-v1")

    def test_real_vegalite_easy_compilation_and_dispatch(self):
        self.assert_answer_passes("vega-lite-bar-v1")

    def test_real_vegalite_hard_compilation_and_dispatch(self):
        self.assert_answer_passes("vega-lite-linked-sales-v1")

    def test_live_vega_interaction_count_is_preserved(self):
        checked = self.checked["vega-lite-linked-sales-v1"]
        self.assertIs(type(checked["runtime_cases"]), int)
        self.assertGreater(checked["runtime_cases"], 0)

    def test_real_results_match_every_inventoried_criterion(self):
        inventory = json.loads((ROOT / "criteria.json").read_text())["tasks"]
        self.assertEqual({task["task_id"] for task in inventory}, set(self.checked))
        for task in inventory:
            with self.subTest(task_id=task["task_id"]):
                expected = {criterion["id"] for criterion in task["criteria"]}
                actual = {test["id"] for test in self.checked[task["task_id"]]["tests"]}
                self.assertEqual(actual, expected)

    def assert_compilation_failure(self, dsl):
        task = next(task for task in TASKS if task["dsl"] == dsl)
        compiled = compile_source(task, "INVALID [ broken source")
        self.assertIs(compiled["ok"], False)
        checked = check_task(task["id"], compiled, platform=PLATFORM)
        self.assert_frontend_contract(task["id"], checked)
        self.assertFalse(checked["passed"])
        self.assertIn(compiled["error"]["message"], checked["tests"][0]["message"])

    def test_real_idyll_compiler_failure_is_a_failed_check(self):
        self.assert_compilation_failure("idyll")

    def test_real_penrose_compiler_failure_is_a_failed_check(self):
        self.assert_compilation_failure("penrose")

    def test_real_vegalite_compiler_failure_is_a_failed_check(self):
        self.assert_compilation_failure("vegalite")

    def test_compiled_result_can_retain_source_for_the_two_argument_api(self):
        for task_id in ("vega-lite-bar-v1", "vega-lite-linked-sales-v1", "penrose-regions-v1"):
            with self.subTest(task_id=task_id):
                compiled = copy.deepcopy(self.compiled[task_id])
                compiled["source"] = self.sources[task_id]
                checked = check_task(task_id, compiled, platform=PLATFORM)
                self.assert_frontend_contract(task_id, checked)
                self.assertTrue(checked["passed"], checked)

    def test_missing_source_cannot_silently_bypass_provenance_checks(self):
        for task_id in ("vega-lite-bar-v1", "vega-lite-linked-sales-v1", "penrose-regions-v1"):
            with self.subTest(task_id=task_id):
                checked = check_task(task_id, self.compiled[task_id], platform=PLATFORM)
                self.assert_frontend_contract(task_id, checked)
                self.assertFalse(checked["passed"])
                self.assertIn("source=source", checked["tests"][0]["message"])

    def test_explicit_source_takes_precedence_over_retained_source(self):
        task_id = "penrose-regions-v1"
        compiled = copy.deepcopy(self.compiled[task_id])
        compiled["source"] = self.sources["penrose-nested-v1"]
        checked = check_task(task_id, compiled, source=self.sources[task_id], platform=PLATFORM)
        self.assertTrue(checked["passed"], checked)

    def test_idyll_and_penrose_easy_work_without_source(self):
        for task_id in ("idyll-calculator-v2", "idyll-scroll-story-v1", "penrose-nested-v1"):
            with self.subTest(task_id=task_id):
                checked = check_task(task_id, self.compiled[task_id], platform=PLATFORM)
                self.assertTrue(checked["passed"], checked)

    def test_malformed_results_return_frontend_failures_instead_of_raising(self):
        malformed = (None, [], {}, {"ok": 1}, {"ok": False}, {"ok": False, "error": "compiler stopped"},
                     {"ok": True}, {"ok": True, "evidence": {}}, {"ok": True, "ast": [], "evidence": []},
                     {"ok": True, "ast": {}, "evidence": {"marks": [None]}})
        for task in TASKS:
            for result in malformed:
                with self.subTest(task_id=task["id"], result=result):
                    checked = check_task(task["id"], result, source=self.sources[task["id"]], platform=PLATFORM)
                    self.assert_frontend_contract(task["id"], checked)
                    self.assertFalse(checked["passed"], checked)

    def test_unknown_task_requires_an_explicit_catalog_update(self):
        with self.assertRaisesRegex(ValueError, "six current"):
            check_task("retired-task", {"ok": True}, platform=PLATFORM)

    def test_package_import_does_not_require_platform_modules(self):
        script = """
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location('vendored_checkers', root / '__init__.py', submodule_search_locations=[str(root)])
package = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = package
spec.loader.exec_module(package)
assert callable(package.check_task)
assert 'vega_task' not in sys.modules
"""
        child = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT)],
                               text=True, capture_output=True, check=False)
        self.assertEqual(child.returncode, 0, child.stderr)

    def test_runner_preserves_metadata_and_uses_the_same_native_checks(self):
        task_id = "idyll-calculator-v2"
        source = self.sources[task_id]
        checked = check_source(task_id, source, PLATFORM)
        self.assertEqual(checked["tests"], self.checked[task_id]["tests"])
        self.assertTrue(checked["compiled"])
        self.assertEqual(checked["source_sha256"], hashlib.sha256(source.encode()).hexdigest())
        self.assertEqual(checked["checker_sha256"], hashlib.sha256((ROOT / checked["checker_file"]).read_bytes()).hexdigest())
        self.assertEqual((checked["dsl"], checked["difficulty"]), ("idyll", "easy"))

    def test_successful_cli_prints_valid_json_and_exit_zero(self):
        child = subprocess.run(
            [sys.executable, str(ROOT / "run_checker.py"), "--task-id", "idyll-calculator-v2",
             "--source", str(ROOT / "tests/fixtures/idyll/easy.idyll"), "--platform", str(PLATFORM)],
            text=True, capture_output=True, timeout=45, check=False,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assert_frontend_contract("idyll-calculator-v2", json.loads(child.stdout))


if __name__ == "__main__":
    unittest.main()
