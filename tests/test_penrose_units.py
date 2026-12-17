"""Regression cases for the two current Penrose checker units."""
import copy
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


REPO = Path(__file__).resolve().parents[1]
PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT", REPO.parent / "crowdsource-code-platform")).resolve()
ANSWERS = Path(os.environ.get("EXAMPLE_ANSWERS_ROOT", REPO / "tests/fixtures")).resolve()
PACKAGE = "penrose_checker_test_package"
if PACKAGE not in sys.modules:
    spec = importlib.util.spec_from_file_location(PACKAGE, REPO / "__init__.py", submodule_search_locations=[str(REPO)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[PACKAGE] = module
    spec.loader.exec_module(module)
easy_checker = importlib.import_module(f"{PACKAGE}.penrose.task1_checker")
hard_checker = importlib.import_module(f"{PACKAGE}.penrose.task2_checker")


def compile_diagram(source):
    child = subprocess.run(
        ["node", str(PLATFORM / "scripts/penrose_compile.mjs")],
        input=json.dumps({"source": source}), cwd=PLATFORM, text=True,
        capture_output=True, timeout=30, check=False,
    )
    if child.returncode:
        raise AssertionError(child.stderr)
    result = json.loads(child.stdout)
    if not result.get("ok"):
        raise AssertionError(result.get("error"))
    return result


class PenroseChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.easy_source = (ANSWERS / "penrose/easy.substance").read_text()
        cls.hard_source = (ANSWERS / "penrose/hard.substance").read_text()
        cls.easy_result = compile_diagram(cls.easy_source)
        cls.hard_result = compile_diagram(cls.hard_source)

    def hard(self, result=None, source=None):
        return hard_checker.check(self.hard_result if result is None else result, "penrose-regions-v1",
                                  source=self.hard_source if source is None else source, platform=PLATFORM)

    def unit(self, result, name):
        return next(item["passed"] for item in result["tests"] if item["id"] == name)

    def test_reference_answers_pass_real_renderer(self):
        self.assertTrue(easy_checker.check(self.easy_result, "penrose-nested-v1")["passed"])
        self.assertTrue(self.hard()["passed"])
        self.assertEqual(len(self.hard_result["evidence"]["predicates"]), 22)

    def test_equivalent_index_variable_and_condition_pass(self):
        source = self.hard_source.replace("p_i", "p_j").replace("for i in", "for j in")
        source = source.replace("where i == 0 || i == 3", "where j != 1 && j != 2")
        self.assertTrue(self.hard(source=source)["passed"])

    def test_where_on_clubs_cannot_select_students(self):
        source = self.hard_source.replace(
            "NotIn(p_i, B) for i in [0, 3] where i == 0 || i == 3",
            "NotIn(p_0, B)\nNotIn(p_3, B)")
        source = source.replace("Intersecting(B, C)", "Intersecting(C, B) for i in [0, 1] where i == 0")
        result = copy.deepcopy(self.hard_result)
        for predicate in result["evidence"]["predicates"]:
            if predicate == {"name": "Intersecting", "args": ["B", "C"]}:
                predicate["args"].reverse()
        checked = self.hard(result=result, source=source)
        self.assertEqual([item["id"] for item in checked["tests"] if not item["passed"]], ["where"])

    def test_compilation_failure_and_missing_evidence_fail(self):
        for result in [{"ok": False}, {"ok": True}, {"ok": True, "evidence": {"predicates": None}}]:
            self.assertFalse(self.hard(result=result)["passed"])
            self.assertFalse(easy_checker.check(result, "penrose-nested-v1")["passed"])

    def test_reversed_subset_fails(self):
        result = copy.deepcopy(self.easy_result)
        result["evidence"]["predicates"][0]["args"].reverse()
        self.assertFalse(easy_checker.check(result, "penrose-nested-v1")["passed"])

    def test_missing_membership_fails(self):
        result = copy.deepcopy(self.hard_result)
        result["evidence"]["predicates"] = [
            item for item in result["evidence"]["predicates"]
            if not (item["name"] == "NotIn" and item["args"] == ["p_0", "B"])
        ]
        checked = self.hard(result=result)
        self.assertTrue(self.unit(checked, "NotIn-p_0-B"))
        self.assertFalse(self.unit(checked, "membership-out"))

    def test_missing_classroom_skips_only_dependent_checks(self):
        result = copy.deepcopy(self.easy_result)
        del result["evidence"]["shapes"]["A"]
        checked = easy_checker.check(result, "penrose-nested-v1")
        ids = {item["id"] for item in checked["tests"]}
        self.assertFalse(self.unit(checked, "circle-A"))
        self.assertNotIn("label-A", ids)
        self.assertNotIn("Subset-A-B", ids)
        self.assertTrue(self.unit(checked, "Subset-B-C"))

    def test_extra_classroom_is_rejected(self):
        result = copy.deepcopy(self.easy_result)
        result["evidence"]["objects"]["extra"] = "Set"
        checked = easy_checker.check(result, "penrose-nested-v1")
        self.assertFalse(self.unit(checked, "object-set"))

    def test_missing_or_null_labels_fail(self):
        for missing in ("", None):
            result = copy.deepcopy(self.hard_result)
            result["evidence"]["labels"]["p_3"] = missing
            self.assertFalse(self.hard(result=result)["passed"])

    def test_wrong_types_and_extra_objects_fail(self):
        for objects in ({"p_3": "Set"}, {"extra": "Point"}):
            result = copy.deepcopy(self.hard_result)
            result["evidence"]["objects"].update(objects)
            self.assertFalse(self.hard(result=result)["passed"])

    def test_corrupted_geometry_fails(self):
        result = copy.deepcopy(self.hard_result)
        result["evidence"]["shapes"]["p_0"]["center"] = [1000000, 1000000]
        self.assertFalse(self.hard(result=result)["passed"])

    def test_contradictory_extra_predicate_fails(self):
        result = copy.deepcopy(self.hard_result)
        result["evidence"]["predicates"].append({"name": "In", "args": ["p_0", "C"]})
        checked = self.hard(result=result)
        self.assertFalse(self.unit(checked, "consistent-relations"))
        self.assertFalse(checked["passed"])

    def test_extra_fact_cannot_contradict_easy_nesting(self):
        result = copy.deepcopy(self.easy_result)
        result["evidence"]["predicates"].append({"name": "Disjoint", "args": ["A", "C"]})
        checked = easy_checker.check(result, "penrose-nested-v1")
        self.assertFalse(self.unit(checked, "consistent-relations"))

    def test_source_is_required_for_index_evidence(self):
        checked = hard_checker.check(self.hard_result, "penrose-regions-v1", platform=PLATFORM)
        self.assertFalse(self.unit(checked, "source-evidence"))
        self.assertFalse(checked["passed"])

    def test_comment_cannot_satisfy_indexed_declaration(self):
        source = self.hard_source.replace("Point p_i for i in [0, 3]",
            "Point p_0, p_1, p_2, p_3\n-- Point p_i for i in [0, 3]")
        checked = self.hard(source=source)
        self.assertNotIn("source-evidence", [item["id"] for item in checked["tests"]])
        self.assertFalse(self.unit(checked, "indexed-points"))

    def test_commented_and_dead_where_do_not_count(self):
        indexed = "NotIn(p_i, B) for i in [0, 3] where i == 0 || i == 3"
        source = self.hard_source.replace(indexed,
            "NotIn(p_0, B)\nNotIn(p_3, B)\n-- " + indexed)
        source += "\nIn(p_i, U) for i in [3, 0] where true\n"
        checked = self.hard(source=source)
        self.assertNotIn("source-evidence", [item["id"] for item in checked["tests"]])
        self.assertFalse(self.unit(checked, "where"))

    def test_comments_cannot_satisfy_indexed_predicates(self):
        facts = "\n".join(f'{p["name"]}({", ".join(p["args"])})'
                          for p in self.hard_result["evidence"]["predicates"])
        source = "Set U, A, B, C\nPoint p_i for i in [0, 3]\n" + facts + "\nAutoLabel All"
        source += "\n-- In(p_i, U) for i in [0, 3] where true\n"
        checked = self.hard(source=source)
        self.assertNotIn("source-evidence", [item["id"] for item in checked["tests"]])
        self.assertFalse(self.unit(checked, "indexed-relations"))

    def test_unrelated_source_cannot_supply_index_proof(self):
        self.assertFalse(self.hard(source=self.easy_source)["passed"])


if __name__ == "__main__":
    unittest.main()
