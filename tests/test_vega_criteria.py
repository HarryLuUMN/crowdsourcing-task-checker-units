"""One readable passing and failing test for every individual Vega criterion."""
import unittest

from criteria_support import criterion_case
from vega_criteria_support import evaluate, fixture, linked_states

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

    @criterion_case(EASY, "mark", "pass")
    def test_mark_pass_bar_chart(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "mark", True)

    @criterion_case(EASY, "mark", "fail")
    def test_mark_fail_points_instead_of_bars(self):
        source = fixture("easy")
        source["mark"] = "point"
        self.assert_criterion(evaluate(source, "easy"), "mark", False)

    @criterion_case(EASY, "bar-books", "pass")
    def test_bar_books_pass_one_bar(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "bar-books", True)

    @criterion_case(EASY, "bar-books", "fail")
    def test_bar_books_fail_category_missing(self):
        source = fixture("easy")
        source["transform"] = [{"filter": "datum.category != 'Books'"}]
        self.assert_criterion(evaluate(source, "easy"), "bar-books", False)

    @criterion_case(EASY, "bar-games", "pass")
    def test_bar_games_pass_one_bar(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "bar-games", True)

    @criterion_case(EASY, "bar-games", "fail")
    def test_bar_games_fail_category_missing(self):
        source = fixture("easy")
        source["transform"] = [{"filter": "datum.category != 'Games'"}]
        self.assert_criterion(evaluate(source, "easy"), "bar-games", False)

    @criterion_case(EASY, "bar-music", "pass")
    def test_bar_music_pass_one_bar(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "bar-music", True)

    @criterion_case(EASY, "bar-music", "fail")
    def test_bar_music_fail_category_missing(self):
        source = fixture("easy")
        source["transform"] = [{"filter": "datum.category != 'Music'"}]
        self.assert_criterion(evaluate(source, "easy"), "bar-music", False)

    @criterion_case(EASY, "total-books", "pass")
    def test_total_books_pass_six_months_sum_to_950(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "total-books", True)

    @criterion_case(EASY, "total-books", "fail")
    def test_total_books_fail_price_off_by_one(self):
        source = fixture("easy")
        source["transform"] = [{"calculate": "datum.category === 'Books' ? datum.sales + 1 : datum.sales", "as": "sales"}]
        self.assert_criterion(evaluate(source, "easy"), "total-books", False)

    @criterion_case(EASY, "total-games", "pass")
    def test_total_games_pass_six_months_sum_to_855(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "total-games", True)

    @criterion_case(EASY, "total-games", "fail")
    def test_total_games_fail_price_off_by_one(self):
        source = fixture("easy")
        source["transform"] = [{"calculate": "datum.category === 'Games' ? datum.sales + 1 : datum.sales", "as": "sales"}]
        self.assert_criterion(evaluate(source, "easy"), "total-games", False)

    @criterion_case(EASY, "total-music", "pass")
    def test_total_music_pass_six_months_sum_to_700(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "total-music", True)

    @criterion_case(EASY, "total-music", "fail")
    def test_total_music_fail_price_off_by_one(self):
        source = fixture("easy")
        source["transform"] = [{"calculate": "datum.category === 'Music' ? datum.sales + 1 : datum.sales", "as": "sales"}]
        self.assert_criterion(evaluate(source, "easy"), "total-music", False)

    @criterion_case(EASY, "visible-bars", "pass")
    def test_visible_bars_pass_painted_rectangles(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "visible-bars", True)

    @criterion_case(EASY, "visible-bars", "fail")
    def test_visible_bars_fail_transparent_rectangles(self):
        source = fixture("easy")
        source["mark"] = {"type": "bar", "fillOpacity": 0}
        self.assert_criterion(evaluate(source, "easy"), "visible-bars", False)

    @criterion_case(EASY, "separate-bars", "pass")
    def test_separate_bars_pass_side_by_side(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "separate-bars", True)

    @criterion_case(EASY, "separate-bars", "fail")
    def test_separate_bars_fail_overlapping_wide_rectangles(self):
        source = fixture("easy")
        source["mark"] = {"type": "bar", "size": 60}
        self.assert_criterion(evaluate(source, "easy"), "separate-bars", False)

    @criterion_case(EASY, "chart-title", "pass")
    def test_chart_title_pass_sales_by_category(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "chart-title", True)

    @criterion_case(EASY, "chart-title", "fail")
    def test_chart_title_fail_missing_chart_title(self):
        source = fixture("easy")
        del source["title"]
        self.assert_criterion(evaluate(source, "easy"), "chart-title", False)

    @criterion_case(EASY, "x-title", "pass")
    def test_x_title_pass_category(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "x-title", True)

    @criterion_case(EASY, "x-title", "fail")
    def test_x_title_fail_hidden_horizontal_label(self):
        source = fixture("easy")
        source["encoding"]["x"]["title"] = None
        self.assert_criterion(evaluate(source, "easy"), "x-title", False)

    @criterion_case(EASY, "y-title", "pass")
    def test_y_title_pass_total_sales(self):
        self.assert_criterion(evaluate(fixture("easy"), "easy"), "y-title", True)

    @criterion_case(EASY, "y-title", "fail")
    def test_y_title_fail_hidden_vertical_label(self):
        source = fixture("easy")
        source["encoding"]["y"]["title"] = None
        self.assert_criterion(evaluate(source, "easy"), "y-title", False)

class HardVegaCriteria(CriterionAssertions, unittest.TestCase):
    @criterion_case(HARD, "compiles", "pass")
    def test_compiles_pass_valid_pair(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "compiles", True)

    @criterion_case(HARD, "compiles", "fail")
    def test_compiles_fail_invalid_mark(self):
        source = fixture("hard")
        source["vconcat"][0]["mark"] = "unknown"
        self.assert_criterion(evaluate(source, "hard"), "compiles", False)

    @criterion_case(HARD, "scatterplot", "pass")
    def test_scatterplot_pass_point_marks(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "scatterplot", True)

    @criterion_case(HARD, "scatterplot", "fail")
    def test_scatterplot_fail_line_chart(self):
        source = fixture("hard")
        source["vconcat"][0]["mark"] = "line"
        self.assert_criterion(evaluate(source, "hard"), "scatterplot", False)

    @criterion_case(HARD, "bars", "pass")
    def test_bars_pass_visible_bars(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "bars", True)

    @criterion_case(HARD, "bars", "fail")
    def test_bars_fail_missing_bar_chart(self):
        source = fixture("hard")
        source["vconcat"].pop(1)
        self.assert_criterion(evaluate(source, "hard"), "bars", False)

    @criterion_case(HARD, "scatter-title", "pass")
    def test_scatter_title_pass_monthly_title(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "scatter-title", True)

    @criterion_case(HARD, "scatter-title", "fail")
    def test_scatter_title_fail_global_title_only(self):
        source = fixture("hard")
        del source["vconcat"][0]["title"]
        self.assert_criterion(evaluate(source, "hard"), "scatter-title", False)

    @criterion_case(HARD, "bar-title", "pass")
    def test_bar_title_pass_totals_title(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "bar-title", True)

    @criterion_case(HARD, "bar-title", "fail")
    def test_bar_title_fail_global_title_only(self):
        source = fixture("hard")
        del source["vconcat"][1]["title"]
        self.assert_criterion(evaluate(source, "hard"), "bar-title", False)

    @criterion_case(HARD, "scatter-axes", "pass")
    def test_scatter_axes_pass_month_and_price(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "scatter-axes", True)

    @criterion_case(HARD, "scatter-axes", "fail")
    def test_scatter_axes_fail_missing_month_title(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["x"]["title"] = None
        self.assert_criterion(evaluate(source, "hard"), "scatter-axes", False)

    @criterion_case(HARD, "bar-axes", "pass")
    def test_bar_axes_pass_category_and_total(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "bar-axes", True)

    @criterion_case(HARD, "bar-axes", "fail")
    def test_bar_axes_fail_missing_total_title(self):
        source = fixture("hard")
        source["vconcat"][1]["encoding"]["y"]["title"] = None
        self.assert_criterion(evaluate(source, "hard"), "bar-axes", False)

    @criterion_case(HARD, "slider-default", "pass")
    def test_slider_default_pass_starts_at_120(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "slider-default", True)

    @criterion_case(HARD, "slider-default", "fail")
    def test_slider_default_fail_starts_at_110(self):
        source = fixture("hard")
        source["params"][0]["value"] = 110
        self.assert_criterion(evaluate(source, "hard"), "slider-default", False)

    @criterion_case(HARD, "slider-min", "pass")
    def test_slider_min_pass_starts_at_zero(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "slider-min", True)

    @criterion_case(HARD, "slider-min", "fail")
    def test_slider_min_fail_minimum_ten(self):
        source = fixture("hard")
        source["params"][0]["bind"]["min"] = 10
        self.assert_criterion(evaluate(source, "hard"), "slider-min", False)

    @criterion_case(HARD, "slider-max", "pass")
    def test_slider_max_pass_reaches_250(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "slider-max", True)

    @criterion_case(HARD, "slider-max", "fail")
    def test_slider_max_fail_stops_at_200(self):
        source = fixture("hard")
        source["params"][0]["bind"]["max"] = 200
        self.assert_criterion(evaluate(source, "hard"), "slider-max", False)

    @criterion_case(HARD, "slider-step", "pass")
    def test_slider_step_pass_increments_of_ten(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "slider-step", True)

    @criterion_case(HARD, "slider-step", "fail")
    def test_slider_step_fail_increments_of_five(self):
        source = fixture("hard")
        source["params"][0]["bind"]["step"] = 5
        self.assert_criterion(evaluate(source, "hard"), "slider-step", False)

    @criterion_case(HARD, "month", "pass")
    def test_month_pass_january_is_one(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "month", True)

    @criterion_case(HARD, "month", "fail")
    def test_month_fail_zero_based_months(self):
        source = fixture("hard")
        source["transform"][0]["calculate"] = "utcmonth(toDate(datum.month))"
        self.assert_criterion(evaluate(source, "hard"), "month", False)

    @criterion_case(HARD, "price", "pass")
    def test_price_pass_item_sales(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "price", True)

    @criterion_case(HARD, "price", "fail")
    def test_price_fail_month_plotted_as_price(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["y"]["field"] = "month_number"
        self.assert_criterion(evaluate(source, "hard"), "price", False)

    @criterion_case(HARD, "category-colors", "pass")
    def test_category_colors_pass_distinct_colors(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "category-colors", True)

    @criterion_case(HARD, "category-colors", "fail")
    def test_category_colors_fail_all_blue(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["color"] = {"value": "steelblue"}
        self.assert_criterion(evaluate(source, "hard"), "category-colors", False)

    @criterion_case(HARD, "point-filter", "pass")
    def test_point_filter_pass_includes_books_at_120(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "point-filter", True)

    @criterion_case(HARD, "point-filter", "fail")
    def test_point_filter_fail_excludes_equal_prices(self):
        source = fixture("hard")
        source["transform"][1]["filter"] = "datum.sales > threshold"
        self.assert_criterion(evaluate(source, "hard"), "point-filter", False)

    @criterion_case(HARD, "bar-filter", "pass")
    def test_bar_filter_pass_includes_books_at_120(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "bar-filter", True)

    @criterion_case(HARD, "bar-filter", "fail")
    def test_bar_filter_fail_excludes_equal_prices(self):
        source = fixture("hard")
        source["vconcat"][1]["transform"].append({"filter": "datum.sales > threshold"})
        self.assert_criterion(evaluate(source, "hard"), "bar-filter", False)

    @criterion_case(HARD, "brush-target", "pass")
    def test_brush_target_pass_months_on_scatterplot(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "brush-target", True)

    @criterion_case(HARD, "brush-target", "fail")
    def test_brush_target_fail_category_on_bars(self):
        source = fixture("hard")
        source["vconcat"][1]["params"] = source["vconcat"][0].pop("params")
        self.assert_criterion(evaluate(source, "hard"), "brush-target", False)

    @criterion_case(HARD, "context", "pass")
    def test_context_pass_other_months_faded(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "context", True)

    @criterion_case(HARD, "context", "fail")
    def test_context_fail_equal_emphasis(self):
        source = fixture("hard")
        source["vconcat"][0]["encoding"]["opacity"] = {"value": 1}
        self.assert_criterion(evaluate(source, "hard"), "context", False)

    @criterion_case(HARD, "totals", "pass")
    def test_totals_pass_sum_selected_months(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "totals", True)

    @criterion_case(HARD, "totals", "fail")
    def test_totals_fail_average_instead_of_total(self):
        source = fixture("hard")
        source["vconcat"][1]["encoding"]["y"]["aggregate"] = "mean"
        self.assert_criterion(evaluate(source, "hard"), "totals", False)

    @criterion_case(HARD, "tooltip", "pass")
    def test_tooltip_pass_current_total(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "tooltip", True)

    @criterion_case(HARD, "tooltip", "fail")
    def test_tooltip_fail_only_category_name(self):
        source = fixture("hard")
        source["vconcat"][1]["encoding"]["tooltip"] = [{"field": "category"}]
        self.assert_criterion(evaluate(source, "hard"), "tooltip", False)

    @criterion_case(HARD, "initial-totals", "pass")
    def test_initial_totals_pass_all_months(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "initial-totals", True)

    @criterion_case(HARD, "initial-totals", "fail")
    def test_initial_totals_fail_preselected_months(self):
        source = fixture("hard")
        source["vconcat"][0]["params"][0]["value"] = {"x": [2, 4]}
        self.assert_criterion(evaluate(source, "hard"), "initial-totals", False)

    @criterion_case(HARD, "clear", "pass")
    def test_clear_pass_double_click(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "clear", True)

    @criterion_case(HARD, "clear", "fail")
    def test_clear_fail_disabled(self):
        source = fixture("hard")
        source["vconcat"][0]["params"][0]["select"]["clear"] = False
        self.assert_criterion(evaluate(source, "hard"), "clear", False)

    @criterion_case(HARD, "cleared-totals", "pass")
    def test_cleared_totals_pass_all_eligible_months(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "cleared-totals", True)

    @criterion_case(HARD, "cleared-totals", "fail")
    def test_cleared_totals_fail_bars_stuck_on_months_two_to_four(self):
        checker, states = linked_states()
        cleared = next(state for state in states if state["phase"] == "cleared")
        selected = next(state for state in states if state["range"] == [2, 4] and state["threshold"] == cleared["threshold"])
        cleared["bars"] = selected["bars"]
        self.assertFalse(checker.check_cleared_totals(states))

    @criterion_case(HARD, "update-points", "pass")
    def test_update_points_pass_changing_prices(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "update-points", True)

    @criterion_case(HARD, "update-points", "fail")
    def test_update_points_fail_fixed_price(self):
        source = fixture("hard")
        source["transform"][1]["filter"] = "datum.sales >= 120"
        self.assert_criterion(evaluate(source, "hard"), "update-points", False)

    @criterion_case(HARD, "update-bars", "pass")
    def test_update_bars_pass_changing_totals(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "update-bars", True)

    @criterion_case(HARD, "update-bars", "fail")
    def test_update_bars_fail_fixed_price(self):
        source = fixture("hard")
        source["transform"][1]["filter"] = "datum.sales >= 120"
        self.assert_criterion(evaluate(source, "hard"), "update-bars", False)

    @criterion_case(HARD, "persistence", "pass")
    def test_persistence_pass_selection_retained_at_250(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "persistence", True)

    @criterion_case(HARD, "persistence", "fail")
    def test_persistence_fail_selection_reset_at_250(self):
        checker, states = linked_states()
        expensive = next(state for state in states if state["range"] == [2, 4] and state["threshold"] == 250)
        self.assertEqual(expensive["store"][0]["values"][0], [2, 4])
        expensive["store"] = []
        self.assertFalse(checker.check_persistence(states))

    @criterion_case(HARD, "empty-bars", "pass")
    def test_empty_bars_pass_interval_between_months(self):
        self.assert_criterion(evaluate(fixture("hard"), "hard"), "empty-bars", True)

    @criterion_case(HARD, "empty-bars", "fail")
    def test_empty_bars_fail_unfiltered_bars_remain(self):
        source = fixture("hard")
        source["vconcat"][1]["transform"] = []
        self.assert_criterion(evaluate(source, "hard"), "empty-bars", False)


if __name__ == "__main__":
    unittest.main()
