"""Semantic positive and mutation cases for the six-task Vega checkers."""
import copy
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_checker import check_source

PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT") or os.environ.get("CROWDCODE_PLATFORM")
                or ROOT.parent / "crowdsource-code-platform")
ANSWERS = ROOT / "tests/fixtures/vegalite"


class VegaUnitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.easy = json.loads((ANSWERS / "easy.json").read_text())
        cls.hard = json.loads((ANSWERS / "hard.json").read_text())

    def check(self, spec, hard=False):
        return check_source("vega-lite-linked-sales-v1" if hard else "vega-lite-bar-v1", json.dumps(spec), PLATFORM)

    def assert_rejected(self, spec, hard=False, unit=None):
        report = self.check(spec, hard)
        self.assertFalse(report["passed"], report)
        if unit is not None:
            self.assertTrue(any(test["id"] == unit and not test["passed"] for test in report["tests"]), report)

    def test_reference_answers(self):
        self.assertTrue(self.check(self.easy)["passed"])
        self.assertTrue(self.check(self.hard, True)["passed"])

    def test_easy_accepts_horizontal_bars_and_aggregate_alias(self):
        spec = copy.deepcopy(self.easy)
        spec["encoding"]["x"], spec["encoding"]["y"] = spec["encoding"]["y"], spec["encoding"]["x"]
        self.assertTrue(self.check(spec)["passed"])
        spec = copy.deepcopy(self.easy)
        spec["transform"] = [{"aggregate": [{"op": "sum", "field": "sales", "as": "revenue"}], "groupby": ["category"]}]
        spec["encoding"]["y"] = {"field": "revenue", "type": "quantitative", "title": "Total sales"}
        self.assertTrue(self.check(spec)["passed"])

    def test_easy_rejects_wrong_totals_titles_and_inline_answers(self):
        spec = copy.deepcopy(self.easy)
        spec["encoding"]["y"]["aggregate"] = "mean"
        self.assert_rejected(spec, unit="total-books")
        spec = copy.deepcopy(self.easy)
        spec["title"] = ""
        self.assert_rejected(spec, unit="chart-title")
        spec = copy.deepcopy(self.easy)
        spec["data"] = {"values": [{"category": "Books", "sales": 950}, {"category": "Games", "sales": 855}, {"category": "Music", "sales": 700}]}
        self.assert_rejected(spec, unit="supplied-data")

    def test_easy_rejects_invisible_bars(self):
        for mark in [{"type": "bar", "opacity": 0}, {"type": "bar", "fillOpacity": 0}, {"type": "bar", "fill": "transparent"}, {"type": "bar", "fill": "hsla(0,100%,50%,0)"}, {"type": "bar", "fill": "#0000"}]:
            with self.subTest(mark=mark):
                spec = copy.deepcopy(self.easy)
                spec["mark"] = mark
                self.assert_rejected(spec)

    def test_hard_accepts_renamed_parameters_units_and_horizontal_bars(self):
        encoded = json.dumps(self.hard).replace("threshold", "salesFloor").replace("months", "monthWindow").replace("month_number", "periodIndex").replace("sales_scatter", "observations").replace("category_totals", "summaries")
        spec = json.loads(encoded)
        bar = spec["vconcat"][1]
        bar["encoding"]["x"], bar["encoding"]["y"] = bar["encoding"]["y"], bar["encoding"]["x"]
        spec["hconcat"] = list(reversed(spec.pop("vconcat")))
        self.assertTrue(self.check(spec, True)["passed"])
        spec = copy.deepcopy(self.hard)
        del spec["vconcat"][0]["name"]
        del spec["vconcat"][1]["name"]
        self.assertTrue(self.check(spec, True)["passed"])

    def test_brush_must_target_months_in_the_scatterplot(self):
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][1]["params"] = spec["vconcat"][0].pop("params")
        self.assert_rejected(spec, True, "brush-target")
        # A parameter scoped above the charts is valid when its views target
        # explicitly names the scatterplot; ownership need not be literal.
        spec = copy.deepcopy(self.hard)
        selection = spec["vconcat"][0].pop("params")[0]
        selection["views"] = [spec["vconcat"][0]["name"]]
        spec["params"].append(selection)
        self.assertTrue(self.check(spec, True)["passed"])

    def test_category_brush_does_not_run_month_scenarios(self):
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][0]["encoding"]["x"] = {"field": "category", "type": "nominal"}
        report = self.check(spec, True)
        self.assertEqual(report["runtime_cases"], 0)
        self.assertEqual([test["id"] for test in report["tests"] if not test["passed"]], ["brush-target"])

    def test_each_chart_needs_its_own_title_and_axes(self):
        for panel in [0, 1]:
            with self.subTest(panel=panel):
                spec = copy.deepcopy(self.hard)
                del spec["vconcat"][panel]["title"]
                self.assertTrue(spec["title"])
                self.assert_rejected(spec, True, ["scatter-title", "bar-title"][panel])
        for panel in [0, 1]:
            for channel in ["x", "y"]:
                with self.subTest(panel=panel, channel=channel):
                    spec = copy.deepcopy(self.hard)
                    spec["vconcat"][panel]["encoding"][channel]["title"] = None
                    self.assert_rejected(spec, True, ["scatter-axes", "bar-axes"][panel])

    def test_hard_rejects_selection_and_boundary_failures(self):
        mutations = [
            ("two_dimensional", lambda s: s["vconcat"][0]["params"][0]["select"].update(encodings=["x", "y"]), "brush-target"),
            ("no_clear", lambda s: s["vconcat"][0]["params"][0]["select"].update(clear=False), "clear"),
            ("missing_default", lambda s: s["params"][0].pop("value"), "slider-default"),
            ("null_default", lambda s: s["params"][0].update(value=None), "slider-default"),
            ("string_default", lambda s: s["params"][0].update(value="120"), "slider-default"),
            ("wrong_default", lambda s: s["params"][0].update(value=0), "slider-default"),
            ("wrong_slider_step", lambda s: s["params"][0]["bind"].update(step=20), "slider-step"),
            ("strict_threshold", lambda s: s["transform"][1].update(filter="datum.sales > threshold"), "point-filter"),
            ("fixed_threshold", lambda s: s["transform"][1].update(filter="datum.sales >= 120"), "point-filter"),
            ("wrong_month", lambda s: s["transform"][0].update(calculate="utcmonth(toDate(datum.month))"), "month"),
            ("empty_means_none", lambda s: s["vconcat"][1]["transform"][0]["filter"].update(empty=False), "bar-filter"),
            ("context_deleted", lambda s: s["vconcat"][0].update(transform=[{"filter": {"param": "months"}}]), "context"),
        ]
        for name, mutate, unit in mutations:
            with self.subTest(name=name):
                spec = copy.deepcopy(self.hard)
                mutate(spec)
                self.assert_rejected(spec, True, unit)

    def test_aggregate_dropping_the_original_date_reports_month_and_records(self):
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][0]["encoding"]["y"]["aggregate"] = "sum"
        failed = {test["id"] for test in self.check(spec, True)["tests"] if not test["passed"]}
        self.assertEqual(failed, {"month", "point-filter"})

    def test_hard_rejects_inline_sales(self):
        spec = copy.deepcopy(self.hard)
        spec["data"] = {"values": []}
        self.assert_rejected(spec, True, "supplied-data")

    def test_hard_rejects_wrong_summary_or_tooltip(self):
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][1]["encoding"]["y"]["aggregate"] = "mean"
        spec["vconcat"][1]["encoding"]["tooltip"][1]["aggregate"] = "mean"
        self.assert_rejected(spec, True, "totals")
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][1]["transform"] = []
        self.assert_rejected(spec, True, "totals")
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][1]["encoding"]["tooltip"] = [{"field": "category"}]
        self.assert_rejected(spec, True, "tooltip")
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][1]["transform"] = [
            {"aggregate": [{"op": "sum", "field": "sales", "as": "summed"}], "groupby": ["category"]},
            {"filter": {"param": "months"}},
        ]
        spec["vconcat"][1]["encoding"]["y"] = {"field": "summed", "type": "quantitative", "title": "Total sales"}
        self.assert_rejected(spec, True, "totals")

    def test_hard_rejects_invisible_marks_and_missing_emphasis(self):
        for field in ["opacity", "fillOpacity"]:
            with self.subTest(bar=field):
                spec = copy.deepcopy(self.hard)
                spec["vconcat"][1]["mark"] = {"type": "bar", field: 0}
                self.assert_rejected(spec, True, "bars")
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][0]["encoding"]["opacity"] = {"value": 1}
        self.assert_rejected(spec, True, "context")
        spec = copy.deepcopy(self.hard)
        spec["vconcat"][0]["mark"].update(fillOpacity=0)
        self.assert_rejected(spec, True, "context")

    def test_compiler_failure_cannot_pass(self):
        for task in ["vega-lite-bar-v1", "vega-lite-linked-sales-v1"]:
            with self.subTest(task=task):
                self.assertFalse(check_source(task, "{invalid", PLATFORM)["passed"])


if __name__ == "__main__":
    unittest.main()
