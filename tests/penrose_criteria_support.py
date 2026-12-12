"""Real Penrose baselines and small evidence mutations for criterion tests."""
import copy
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


REPO = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).with_name("fixtures") / "penrose"
PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT", REPO.parent / "crowdsource-code-platform")).resolve()
PACKAGE = "penrose_criterion_package"


def load_checker(filename):
    if PACKAGE not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            PACKAGE, REPO / "__init__.py", submodule_search_locations=[str(REPO)])
        package = importlib.util.module_from_spec(spec)
        sys.modules[PACKAGE] = package
        spec.loader.exec_module(package)
    return importlib.import_module(f"{PACKAGE}.penrose.{filename}")


class PenroseCriterionSupport:
    """Compile a real source fixture once, then isolate each case with a deepcopy."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.baseline_source = (FIXTURES / cls.fixture_name).read_text()
        child = subprocess.run(
            ["node", str(PLATFORM / "scripts/penrose_compile.mjs")],
            input=json.dumps({"source": cls.baseline_source}), cwd=PLATFORM,
            text=True, capture_output=True, timeout=30, check=False,
        )
        if child.returncode:
            raise RuntimeError(child.stderr or child.stdout)
        cls.baseline_result = json.loads(child.stdout)
        if cls.baseline_result.get("ok") is not True:
            raise RuntimeError(cls.baseline_result.get("error"))
        cls.checker = load_checker(cls.checker_module)

    def setUp(self):
        super().setUp()
        self.result = copy.deepcopy(self.baseline_result)
        self.source = self.baseline_source

    def assert_criterion(self, criterion, expected):
        checked = self.checker.check(
            self.result, self.task_id, source=self.source, platform=PLATFORM)
        units = {unit["id"]: unit for unit in checked["tests"]}
        self.assertIn(criterion, units, f"Missing criterion {criterion}: {checked}")
        self.assertIs(units[criterion]["passed"], expected, units[criterion]["message"])

    def assert_relation_case(self, relation, first, second, expected):
        # Keep the explicit predicate, but make its rendered circles violate the
        # named relationship. Every negative starts with genuine compiled data.
        if not expected:
            shapes = self.result["evidence"]["shapes"]
            a, b = shapes[first], shapes[second]
            if relation in {"Disjoint", "NotIn"}:
                a["center"] = list(b["center"])
            else:
                a["center"] = [b["center"][0] + a["radius"] + b["radius"] + 10,
                               b["center"][1]]
        self.assert_criterion(f"{relation}-{first}-{second}", expected)

    def replace_predicates_with_individual_statements(self):
        # This equivalent source still describes the same diagram, but contains
        # no indexed predicate rule. It isolates the indexed-relations criterion.
        facts = "\n".join(f'{p["name"]}({", ".join(p["args"])})'
                          for p in self.result["evidence"]["predicates"])
        self.source = "Set U, A, B, C\nPoint p_i for i in [0, 3]\n" + facts + "\nAutoLabel All\n"
