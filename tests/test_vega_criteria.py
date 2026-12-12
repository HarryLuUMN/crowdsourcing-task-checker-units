"""One readable passing and failing test for every individual Vega criterion."""
import unittest

from criteria_support import criterion_case
from vega_criteria_support import brush_transition, evaluate, fixture

EASY = "vega-lite-bar-v1"
HARD = "vega-lite-linked-sales-v1"


class CriterionAssertions:
    def assert_criterion(self, report, criterion_id, expected):
        matches = [test for test in report["tests"] if test["id"] == criterion_id]
        self.assertEqual(len(matches), 1, f"Expected exactly one {criterion_id!r} unit: {report}")
        self.assertIs(matches[0]["passed"], expected, matches[0])


class EasyVegaCriteria(CriterionAssertions, unittest.TestCase):
    @criterion_case(EASY, "compiles", "pass")
    def test_compiles_pass_valid_bar_program(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "compiles", True)

    @criterion_case(EASY, "compiles", "fail")
    def test_compiles_fail_unknown_mark(self):
        source = fixture("easy")
        source["mark"] = "not-a-real-mark"
        self.assert_criterion(evaluate(source, "easy"), "compiles", False)

    @criterion_case(EASY, "supplied-data", "pass")
    def test_supplied_data_pass_sales_file(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "supplied-data", True)

    @criterion_case(EASY, "supplied-data", "fail")
    def test_supplied_data_fail_precomputed_totals(self):
        source = fixture("easy")
        source["data"] = {"values": [{"category": "Books", "sales": 950},
                                    {"category": "Games", "sales": 855},
                                    {"category": "Music", "sales": 700}]}
        self.assert_criterion(evaluate(source, "easy"), "supplied-data", False)

    @criterion_case(EASY, "mark", "pass")
    def test_mark_pass_bar_chart(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "mark", True)

    @criterion_case(EASY, "mark", "fail")
    def test_mark_fail_points_instead_of_bars(self):
        source = fixture("easy")
        source["mark"] = "point"
        self.assert_criterion(evaluate(source, "easy"), "mark", False)

    @criterion_case(EASY, "data", "pass")
    def test_data_pass_totals_950_855_700(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "data", True)

    @criterion_case(EASY, "data", "fail")
    def test_data_fail_mean_instead_of_total(self):
        source = fixture("easy")
        source["encoding"]["y"]["aggregate"] = "mean"
        self.assert_criterion(evaluate(source, "easy"), "data", False)

    @criterion_case(EASY, "titles", "pass")
    def test_titles_pass_chart_and_two_axis_titles(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "titles", True)

    @criterion_case(EASY, "titles", "fail")
    def test_titles_fail_missing_chart_title(self):
        source = fixture("easy")
        source["title"] = ""
        self.assert_criterion(evaluate(source, "easy"), "titles", False)

    @criterion_case(EASY, "visible-bars", "pass")
    def test_visible_bars_pass_painted_rectangles(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "visible-bars", True)

    @criterion_case(EASY, "visible-bars", "fail")
    def test_visible_bars_fail_transparent_rectangles(self):
        source = fixture("easy")
        source["mark"] = {"type": "bar", "fillOpacity": 0}
        self.assert_criterion(evaluate(source, "easy"), "visible-bars", False)


class HardVegaCriteria(CriterionAssertions, unittest.TestCase):
    @criterion_case(HARD, "supplied-data", "pass")
    def test_supplied_data_pass_sales_file(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "supplied-data", True)

    @criterion_case(HARD, "supplied-data", "fail")
    def test_supplied_data_fail_inline_rows(self):
        source = fixture("hard")
        source["data"] = {"values": []}
        self.assert_criterion(evaluate(source, "hard"), "supplied-data", False)

    @criterion_case(HARD, "views", "pass")
    def test_views_pass_scatterplot_and_bars(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "views", True)

    @criterion_case(HARD, "views", "fail")
    def test_views_fail_missing_bar_chart(self):
        source = fixture("hard")
        source["vconcat"].pop(1)
        self.assert_criterion(evaluate(source, "hard"), "views", False)

    @criterion_case(HARD, "controls", "pass")
    def test_controls_pass_threshold_120_and_month_brush(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "controls", True)

    @criterion_case(HARD, "controls", "fail")
    def test_controls_fail_wrong_slider_default(self):
        source = fixture("hard")
        source["params"][0]["value"] = 0
        self.assert_criterion(evaluate(source, "hard"), "controls", False)

    @criterion_case(HARD, "titles", "pass")
    def test_titles_pass_each_chart_has_its_own_title(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "titles", True)

    @criterion_case(HARD, "titles", "fail")
    def test_titles_fail_global_title_cannot_replace_bar_title(self):
        source = fixture("hard")
        del source["vconcat"][1]["title"]
        self.assert_criterion(evaluate(source, "hard"), "titles", False)

    @criterion_case(HARD, "brush-target", "pass")
    def test_brush_target_pass_brush_on_scatterplot(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "brush-target", True)

    @criterion_case(HARD, "brush-target", "fail")
    def test_brush_target_fail_brush_on_category_bars(self):
        source = fixture("hard")
        source["vconcat"][1]["params"] = source["vconcat"][0].pop("params")
        self.assert_criterion(evaluate(source, "hard"), "brush-target", False)

    @criterion_case(HARD, "records", "pass")
    def test_records_pass_month_numbers_and_threshold_filter(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "records", True)

    @criterion_case(HARD, "records", "fail")
    def test_records_fail_zero_based_months(self):
        source = fixture("hard")
        source["transform"][0]["calculate"] = "utcmonth(toDate(datum.month))"
        self.assert_criterion(evaluate(source, "hard"), "records", False)

    @criterion_case(HARD, "category-colors", "pass")
    def test_category_colors_pass_distinct_category_colors(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "category-colors", True)

    @criterion_case(HARD, "category-colors", "fail")
    def test_category_colors_fail_every_category_is_blue(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["color"] = {"value": "steelblue"}
        self.assert_criterion(evaluate(source, "hard"), "category-colors", False)

    @criterion_case(HARD, "context", "pass")
    def test_context_pass_months_2_to_4_keep_other_points_faded(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "context", True)

    @criterion_case(HARD, "context", "fail")
    def test_context_fail_every_point_has_equal_emphasis(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["opacity"] = {"value": 1}
        self.assert_criterion(evaluate(source, "hard"), "context", False)

    @criterion_case(HARD, "totals", "pass")
    def test_totals_pass_sum_after_threshold_and_month_selection(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "totals", True)

    @criterion_case(HARD, "totals", "fail")
    def test_totals_fail_average_height_instead_of_sum(self):
        source = fixture("hard")
        source["vconcat"][1]["encoding"]["y"]["aggregate"] = "mean"
        self.assert_criterion(evaluate(source, "hard"), "totals", False)

    @criterion_case(HARD, "tooltip", "pass")
    def test_tooltip_pass_current_total_is_displayed(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "tooltip", True)

    @criterion_case(HARD, "tooltip", "fail")
    def test_tooltip_fail_only_category_name_is_displayed(self):
        source = fixture("hard")
        source["vconcat"][1]["encoding"]["tooltip"] = [{"field": "category"}]
        self.assert_criterion(evaluate(source, "hard"), "tooltip", False)

    @criterion_case(HARD, "persistence", "pass")
    def test_persistence_pass_chosen_months_survive_threshold_250(self):
        report = brush_transition(reset_on_change=False)
        self.assertEqual(report["evidence"]["before"][0]["values"][0], [2, 4])
        self.assertEqual(report["evidence"]["threshold"], 250)
        self.assert_criterion(report, "persistence", True)

    @criterion_case(HARD, "persistence", "fail")
    def test_persistence_fail_threshold_change_clears_chosen_months(self):
        report = brush_transition(reset_on_change=True)
        self.assertEqual(report["evidence"]["before"][0]["values"][0], [2, 4])
        self.assertEqual(report["evidence"]["after"], [])
        self.assert_criterion(report, "persistence", False)


if __name__ == "__main__":
    unittest.main()
