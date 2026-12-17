"""Individually selectable Python test entries for the native Idyll criterion cases."""

import os
from pathlib import Path
import re
import subprocess
import unittest

try:
    from .criteria_support import criterion_case
except ImportError:
    from criteria_support import criterion_case


ROOT = Path(__file__).resolve().parents[1]
EASY = "idyll-calculator-v2"
HARD = "idyll-scroll-story-v1"


class IdyllCriterionTests(unittest.TestCase):
    """Run one exact node:test case for each visible Python test method."""

    def run_node_criterion(self, case_name):
        platform = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT", ROOT.parent / "crowdsource-code-platform")).resolve()
        environment = dict(os.environ)
        environment["CROWDCODE_PLATFORM_ROOT"] = str(platform)
        environment["NODE_PATH"] = os.pathsep.join(filter(None, [str(platform / "node_modules"), environment.get("NODE_PATH")]))
        result = subprocess.run(
            [environment.get("NODE_BIN", "node"), "--test", "--test-reporter=tap",
             "--test-name-pattern", "^" + re.escape(case_name) + "$", "tests/idyll_criteria.cjs"],
            cwd=ROOT, env=environment, text=True, capture_output=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # A successful process with every case skipped must not count as a test.
        self.assertRegex(result.stdout, r"(?m)^ok \d+ - " + re.escape(case_name) + r"\s*$")

    @criterion_case(EASY, "program", "pass")
    def test_easy_program_pass(self):
        self.run_node_criterion("easy/program/pass")

    @criterion_case(EASY, "program", "fail")
    def test_easy_program_fail(self):
        self.run_node_criterion("easy/program/fail")

    @criterion_case(EASY, "controls", "pass")
    def test_easy_controls_pass(self):
        self.run_node_criterion("easy/controls/pass")

    @criterion_case(EASY, "controls", "fail")
    def test_easy_controls_fail(self):
        self.run_node_criterion("easy/controls/fail")

    @criterion_case(EASY, "quantity-value", "pass")
    def test_easy_quantity_value_pass(self):
        self.run_node_criterion("easy/quantity-value/pass")

    @criterion_case(EASY, "quantity-value", "fail")
    def test_easy_quantity_value_fail(self):
        self.run_node_criterion("easy/quantity-value/fail")

    @criterion_case(EASY, "quantity-min", "pass")
    def test_easy_quantity_min_pass(self):
        self.run_node_criterion("easy/quantity-min/pass")

    @criterion_case(EASY, "quantity-min", "fail")
    def test_easy_quantity_min_fail(self):
        self.run_node_criterion("easy/quantity-min/fail")

    @criterion_case(EASY, "quantity-max", "pass")
    def test_easy_quantity_max_pass(self):
        self.run_node_criterion("easy/quantity-max/pass")

    @criterion_case(EASY, "quantity-max", "fail")
    def test_easy_quantity_max_fail(self):
        self.run_node_criterion("easy/quantity-max/fail")

    @criterion_case(EASY, "quantity-step", "pass")
    def test_easy_quantity_step_pass(self):
        self.run_node_criterion("easy/quantity-step/pass")

    @criterion_case(EASY, "quantity-step", "fail")
    def test_easy_quantity_step_fail(self):
        self.run_node_criterion("easy/quantity-step/fail")

    @criterion_case(EASY, "price-placement", "pass")
    def test_easy_price_placement_pass(self):
        self.run_node_criterion("easy/price-placement/pass")

    @criterion_case(EASY, "price-placement", "fail")
    def test_easy_price_placement_fail(self):
        self.run_node_criterion("easy/price-placement/fail")

    @criterion_case(EASY, "price-value", "pass")
    def test_easy_price_value_pass(self):
        self.run_node_criterion("easy/price-value/pass")

    @criterion_case(EASY, "price-value", "fail")
    def test_easy_price_value_fail(self):
        self.run_node_criterion("easy/price-value/fail")

    @criterion_case(EASY, "price-min", "pass")
    def test_easy_price_min_pass(self):
        self.run_node_criterion("easy/price-min/pass")

    @criterion_case(EASY, "price-min", "fail")
    def test_easy_price_min_fail(self):
        self.run_node_criterion("easy/price-min/fail")

    @criterion_case(EASY, "price-max", "pass")
    def test_easy_price_max_pass(self):
        self.run_node_criterion("easy/price-max/pass")

    @criterion_case(EASY, "price-max", "fail")
    def test_easy_price_max_fail(self):
        self.run_node_criterion("easy/price-max/fail")

    @criterion_case(EASY, "price-step", "pass")
    def test_easy_price_step_pass(self):
        self.run_node_criterion("easy/price-step/pass")

    @criterion_case(EASY, "price-step", "fail")
    def test_easy_price_step_fail(self):
        self.run_node_criterion("easy/price-step/fail")

    @criterion_case(EASY, "independent-price", "pass")
    def test_easy_independent_price_pass(self):
        self.run_node_criterion("easy/independent-price/pass")

    @criterion_case(EASY, "independent-price", "fail")
    def test_easy_independent_price_fail(self):
        self.run_node_criterion("easy/independent-price/fail")

    @criterion_case(EASY, "independent-quantity", "pass")
    def test_easy_independent_quantity_pass(self):
        self.run_node_criterion("easy/independent-quantity/pass")

    @criterion_case(EASY, "independent-quantity", "fail")
    def test_easy_independent_quantity_fail(self):
        self.run_node_criterion("easy/independent-quantity/fail")

    @criterion_case(EASY, "display-quantity", "pass")
    def test_easy_display_quantity_pass(self):
        self.run_node_criterion("easy/display-quantity/pass")

    @criterion_case(EASY, "display-quantity", "fail")
    def test_easy_display_quantity_fail(self):
        self.run_node_criterion("easy/display-quantity/fail")

    @criterion_case(EASY, "display-price", "pass")
    def test_easy_display_price_pass(self):
        self.run_node_criterion("easy/display-price/pass")

    @criterion_case(EASY, "display-price", "fail")
    def test_easy_display_price_fail(self):
        self.run_node_criterion("easy/display-price/fail")

    @criterion_case(EASY, "reactive-results", "pass")
    def test_easy_reactive_results_pass(self):
        self.run_node_criterion("easy/reactive-results/pass")

    @criterion_case(EASY, "reactive-results", "fail")
    def test_easy_reactive_results_fail(self):
        self.run_node_criterion("easy/reactive-results/fail")

    @criterion_case(EASY, "zero-total", "pass")
    def test_easy_zero_total_pass(self):
        self.run_node_criterion("easy/zero-total/pass")

    @criterion_case(EASY, "zero-total", "fail")
    def test_easy_zero_total_fail(self):
        self.run_node_criterion("easy/zero-total/fail")

    @criterion_case(EASY, "quantity-updates-total", "pass")
    def test_easy_quantity_updates_total_pass(self):
        self.run_node_criterion("easy/quantity-updates-total/pass")

    @criterion_case(EASY, "quantity-updates-total", "fail")
    def test_easy_quantity_updates_total_fail(self):
        self.run_node_criterion("easy/quantity-updates-total/fail")

    @criterion_case(EASY, "price-updates-total", "pass")
    def test_easy_price_updates_total_pass(self):
        self.run_node_criterion("easy/price-updates-total/pass")

    @criterion_case(EASY, "price-updates-total", "fail")
    def test_easy_price_updates_total_fail(self):
        self.run_node_criterion("easy/price-updates-total/fail")

    @criterion_case(EASY, "placement", "pass")
    def test_easy_placement_pass(self):
        self.run_node_criterion("easy/placement/pass")

    @criterion_case(EASY, "placement", "fail")
    def test_easy_placement_fail(self):
        self.run_node_criterion("easy/placement/fail")

    @criterion_case(HARD, "program", "pass")
    def test_hard_program_pass(self):
        self.run_node_criterion("hard/program/pass")

    @criterion_case(HARD, "program", "fail")
    def test_hard_program_fail(self):
        self.run_node_criterion("hard/program/fail")

    @criterion_case(HARD, "layout", "pass")
    def test_hard_layout_pass(self):
        self.run_node_criterion("hard/layout/pass")

    @criterion_case(HARD, "layout", "fail")
    def test_hard_layout_fail(self):
        self.run_node_criterion("hard/layout/fail")

    @criterion_case(HARD, "pinned-chart", "pass")
    def test_hard_pinned_chart_pass(self):
        self.run_node_criterion("hard/pinned-chart/pass")

    @criterion_case(HARD, "pinned-chart", "fail")
    def test_hard_pinned_chart_fail(self):
        self.run_node_criterion("hard/pinned-chart/fail")

    @criterion_case(HARD, "controls", "pass")
    def test_hard_controls_pass(self):
        self.run_node_criterion("hard/controls/pass")

    @criterion_case(HARD, "controls", "fail")
    def test_hard_controls_fail(self):
        self.run_node_criterion("hard/controls/fail")

    @criterion_case(HARD, "monthly-sales", "pass")
    def test_hard_monthly_sales_pass(self):
        self.run_node_criterion("hard/monthly-sales/pass")

    @criterion_case(HARD, "monthly-sales", "fail")
    def test_hard_monthly_sales_fail(self):
        self.run_node_criterion("hard/monthly-sales/fail")

    @criterion_case(HARD, "colors", "pass")
    def test_hard_colors_pass(self):
        self.run_node_criterion("hard/colors/pass")

    @criterion_case(HARD, "colors", "fail")
    def test_hard_colors_fail(self):
        self.run_node_criterion("hard/colors/fail")

    @criterion_case(HARD, "stage-name", "pass")
    def test_hard_stage_name_pass(self):
        self.run_node_criterion("hard/stage-name/pass")

    @criterion_case(HARD, "stage-name", "fail")
    def test_hard_stage_name_fail(self):
        self.run_node_criterion("hard/stage-name/fail")

    @criterion_case(HARD, "categories", "pass")
    def test_hard_categories_pass(self):
        self.run_node_criterion("hard/categories/pass")

    @criterion_case(HARD, "categories", "fail")
    def test_hard_categories_fail(self):
        self.run_node_criterion("hard/categories/fail")

    @criterion_case(HARD, "default-category", "pass")
    def test_hard_default_category_pass(self):
        self.run_node_criterion("hard/default-category/pass")

    @criterion_case(HARD, "default-category", "fail")
    def test_hard_default_category_fail(self):
        self.run_node_criterion("hard/default-category/fail")

    @criterion_case(HARD, "keep-target", "pass")
    def test_hard_keep_target_pass(self):
        self.run_node_criterion("hard/keep-target/pass")

    @criterion_case(HARD, "keep-target", "fail")
    def test_hard_keep_target_fail(self):
        self.run_node_criterion("hard/keep-target/fail")

    @criterion_case(HARD, "default-target", "pass")
    def test_hard_default_target_pass(self):
        self.run_node_criterion("hard/default-target/pass")

    @criterion_case(HARD, "default-target", "fail")
    def test_hard_default_target_fail(self):
        self.run_node_criterion("hard/default-target/fail")

    @criterion_case(HARD, "min-target", "pass")
    def test_hard_min_target_pass(self):
        self.run_node_criterion("hard/min-target/pass")

    @criterion_case(HARD, "min-target", "fail")
    def test_hard_min_target_fail(self):
        self.run_node_criterion("hard/min-target/fail")

    @criterion_case(HARD, "max-target", "pass")
    def test_hard_max_target_pass(self):
        self.run_node_criterion("hard/max-target/pass")

    @criterion_case(HARD, "max-target", "fail")
    def test_hard_max_target_fail(self):
        self.run_node_criterion("hard/max-target/fail")

    @criterion_case(HARD, "target-step", "pass")
    def test_hard_target_step_pass(self):
        self.run_node_criterion("hard/target-step/pass")

    @criterion_case(HARD, "target-step", "fail")
    def test_hard_target_step_fail(self):
        self.run_node_criterion("hard/target-step/fail")

    @criterion_case(HARD, "keep-category", "pass")
    def test_hard_keep_category_pass(self):
        self.run_node_criterion("hard/keep-category/pass")

    @criterion_case(HARD, "keep-category", "fail")
    def test_hard_keep_category_fail(self):
        self.run_node_criterion("hard/keep-category/fail")

    @criterion_case(HARD, "overview-categories", "pass")
    def test_hard_overview_categories_pass(self):
        self.run_node_criterion("hard/overview-categories/pass")

    @criterion_case(HARD, "overview-categories", "fail")
    def test_hard_overview_categories_fail(self):
        self.run_node_criterion("hard/overview-categories/fail")

    @criterion_case(HARD, "overview-months", "pass")
    def test_hard_overview_months_pass(self):
        self.run_node_criterion("hard/overview-months/pass")

    @criterion_case(HARD, "overview-months", "fail")
    def test_hard_overview_months_fail(self):
        self.run_node_criterion("hard/overview-months/fail")

    @criterion_case(HARD, "overview-highlights", "pass")
    def test_hard_overview_highlights_pass(self):
        self.run_node_criterion("hard/overview-highlights/pass")

    @criterion_case(HARD, "overview-highlights", "fail")
    def test_hard_overview_highlights_fail(self):
        self.run_node_criterion("hard/overview-highlights/fail")

    @criterion_case(HARD, "focus-category", "pass")
    def test_hard_focus_category_pass(self):
        self.run_node_criterion("hard/focus-category/pass")

    @criterion_case(HARD, "focus-category", "fail")
    def test_hard_focus_category_fail(self):
        self.run_node_criterion("hard/focus-category/fail")

    @criterion_case(HARD, "focus-months", "pass")
    def test_hard_focus_months_pass(self):
        self.run_node_criterion("hard/focus-months/pass")

    @criterion_case(HARD, "focus-months", "fail")
    def test_hard_focus_months_fail(self):
        self.run_node_criterion("hard/focus-months/fail")

    @criterion_case(HARD, "focus-highlights", "pass")
    def test_hard_focus_highlights_pass(self):
        self.run_node_criterion("hard/focus-highlights/pass")

    @criterion_case(HARD, "focus-highlights", "fail")
    def test_hard_focus_highlights_fail(self):
        self.run_node_criterion("hard/focus-highlights/fail")

    @criterion_case(HARD, "threshold-category", "pass")
    def test_hard_threshold_category_pass(self):
        self.run_node_criterion("hard/threshold-category/pass")

    @criterion_case(HARD, "threshold-category", "fail")
    def test_hard_threshold_category_fail(self):
        self.run_node_criterion("hard/threshold-category/fail")

    @criterion_case(HARD, "threshold-months", "pass")
    def test_hard_threshold_months_pass(self):
        self.run_node_criterion("hard/threshold-months/pass")

    @criterion_case(HARD, "threshold-months", "fail")
    def test_hard_threshold_months_fail(self):
        self.run_node_criterion("hard/threshold-months/fail")

    @criterion_case(HARD, "above-target", "pass")
    def test_hard_above_target_pass(self):
        self.run_node_criterion("hard/above-target/pass")

    @criterion_case(HARD, "above-target", "fail")
    def test_hard_above_target_fail(self):
        self.run_node_criterion("hard/above-target/fail")

    @criterion_case(HARD, "chart-stages", "pass")
    def test_hard_chart_stages_pass(self):
        self.run_node_criterion("hard/chart-stages/pass")

    @criterion_case(HARD, "chart-stages", "fail")
    def test_hard_chart_stages_fail(self):
        self.run_node_criterion("hard/chart-stages/fail")

    @criterion_case(HARD, "below-target", "pass")
    def test_hard_below_target_pass(self):
        self.run_node_criterion("hard/below-target/pass")

    @criterion_case(HARD, "below-target", "fail")
    def test_hard_below_target_fail(self):
        self.run_node_criterion("hard/below-target/fail")

    @criterion_case(HARD, "highlight-count", "pass")
    def test_hard_highlight_count_pass(self):
        self.run_node_criterion("hard/highlight-count/pass")

    @criterion_case(HARD, "highlight-count", "fail")
    def test_hard_highlight_count_fail(self):
        self.run_node_criterion("hard/highlight-count/fail")

    @criterion_case(HARD, "highlight-summary", "pass")
    def test_hard_highlight_summary_pass(self):
        self.run_node_criterion("hard/highlight-summary/pass")

    @criterion_case(HARD, "highlight-summary", "fail")
    def test_hard_highlight_summary_fail(self):
        self.run_node_criterion("hard/highlight-summary/fail")

    @criterion_case(HARD, "zero-count", "pass")
    def test_hard_zero_count_pass(self):
        self.run_node_criterion("hard/zero-count/pass")

    @criterion_case(HARD, "zero-count", "fail")
    def test_hard_zero_count_fail(self):
        self.run_node_criterion("hard/zero-count/fail")

    @criterion_case(HARD, "zero-total", "pass")
    def test_hard_zero_total_pass(self):
        self.run_node_criterion("hard/zero-total/pass")

    @criterion_case(HARD, "zero-total", "fail")
    def test_hard_zero_total_fail(self):
        self.run_node_criterion("hard/zero-total/fail")

    @criterion_case(HARD, "empty-message", "pass")
    def test_hard_empty_message_pass(self):
        self.run_node_criterion("hard/empty-message/pass")

    @criterion_case(HARD, "empty-message", "fail")
    def test_hard_empty_message_fail(self):
        self.run_node_criterion("hard/empty-message/fail")

    @criterion_case(HARD, "hide-message", "pass")
    def test_hard_hide_message_pass(self):
        self.run_node_criterion("hard/hide-message/pass")

    @criterion_case(HARD, "hide-message", "fail")
    def test_hard_hide_message_fail(self):
        self.run_node_criterion("hard/hide-message/fail")

    @criterion_case(HARD, "threshold-count", "pass")
    def test_hard_threshold_count_pass(self):
        self.run_node_criterion("hard/threshold-count/pass")

    @criterion_case(HARD, "threshold-count", "fail")
    def test_hard_threshold_count_fail(self):
        self.run_node_criterion("hard/threshold-count/fail")

    @criterion_case(HARD, "threshold-total", "pass")
    def test_hard_threshold_total_pass(self):
        self.run_node_criterion("hard/threshold-total/pass")

    @criterion_case(HARD, "threshold-total", "fail")
    def test_hard_threshold_total_fail(self):
        self.run_node_criterion("hard/threshold-total/fail")

    @criterion_case(HARD, "threshold-message", "pass")
    def test_hard_threshold_message_pass(self):
        self.run_node_criterion("hard/threshold-message/pass")

    @criterion_case(HARD, "threshold-message", "fail")
    def test_hard_threshold_message_fail(self):
        self.run_node_criterion("hard/threshold-message/fail")

    @criterion_case(HARD, "scroll-forward", "pass")
    def test_hard_scroll_forward_pass(self):
        self.run_node_criterion("hard/scroll-forward/pass")

    @criterion_case(HARD, "scroll-forward", "fail")
    def test_hard_scroll_forward_fail(self):
        self.run_node_criterion("hard/scroll-forward/fail")

    @criterion_case(HARD, "scroll-back", "pass")
    def test_hard_scroll_back_pass(self):
        self.run_node_criterion("hard/scroll-back/pass")

    @criterion_case(HARD, "scroll-back", "fail")
    def test_hard_scroll_back_fail(self):
        self.run_node_criterion("hard/scroll-back/fail")

    @criterion_case(HARD, "scroll-category", "pass")
    def test_hard_scroll_category_pass(self):
        self.run_node_criterion("hard/scroll-category/pass")

    @criterion_case(HARD, "scroll-category", "fail")
    def test_hard_scroll_category_fail(self):
        self.run_node_criterion("hard/scroll-category/fail")

    @criterion_case(HARD, "scroll-target", "pass")
    def test_hard_scroll_target_pass(self):
        self.run_node_criterion("hard/scroll-target/pass")

    @criterion_case(HARD, "scroll-target", "fail")
    def test_hard_scroll_target_fail(self):
        self.run_node_criterion("hard/scroll-target/fail")

    @criterion_case(HARD, "change-category", "pass")
    def test_hard_change_category_pass(self):
        self.run_node_criterion("hard/change-category/pass")

    @criterion_case(HARD, "change-category", "fail")
    def test_hard_change_category_fail(self):
        self.run_node_criterion("hard/change-category/fail")

    @criterion_case(HARD, "change-target", "pass")
    def test_hard_change_target_pass(self):
        self.run_node_criterion("hard/change-target/pass")

    @criterion_case(HARD, "change-target", "fail")
    def test_hard_change_target_fail(self):
        self.run_node_criterion("hard/change-target/fail")


if __name__ == "__main__":
    unittest.main()
