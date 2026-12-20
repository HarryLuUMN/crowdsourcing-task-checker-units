"""One passing and one failing article example per Idyll criterion."""

import unittest

if __package__:
    from .criteria_support import criterion_case
    from .idyll_support import CALCULATOR, EASY, HARD, STORY, IdyllTestCase, check_source
else:
    from criteria_support import criterion_case
    from idyll_support import CALCULATOR, EASY, HARD, STORY, IdyllTestCase, check_source


class IdyllCriterionTests(IdyllTestCase):

    @criterion_case(EASY, "program", "pass")
    def test_easy_program_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "program", True)

    @criterion_case(EASY, "program", "fail")
    def test_easy_program_fail(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', 'quantity * missingPrice')
        report = check_source(EASY, article)
        self.assert_criterion(report, "program", False)

    @criterion_case(EASY, "controls", "pass")
    def test_easy_controls_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "controls", True)

    @criterion_case(EASY, "controls", "fail")
    def test_easy_controls_fail(self):
        article = self.change_text(CALCULATOR, '## Choose Your Quantity', '## Other Settings')
        report = check_source(EASY, article)
        self.assert_criterion(report, "controls", False)

    @criterion_case(EASY, "quantity-value", "pass")
    def test_easy_quantity_value_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "quantity-value", True)

    @criterion_case(EASY, "quantity-value", "fail")
    def test_easy_quantity_value_fail(self):
        article = self.change_text(
            CALCULATOR,
            'name:"quantity" value:0',
            'name:"quantity" value:1',
        )
        report = check_source(EASY, article)
        self.assert_criterion(report, "quantity-value", False)

    @criterion_case(EASY, "quantity-min", "pass")
    def test_easy_quantity_min_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "quantity-min", True)

    @criterion_case(EASY, "quantity-min", "fail")
    def test_easy_quantity_min_fail(self):
        article = self.change_text(CALCULATOR, 'min:0', 'min:1')
        report = check_source(EASY, article)
        self.assert_criterion(report, "quantity-min", False)

    @criterion_case(EASY, "quantity-max", "pass")
    def test_easy_quantity_max_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "quantity-max", True)

    @criterion_case(EASY, "quantity-max", "fail")
    def test_easy_quantity_max_fail(self):
        article = self.change_text(CALCULATOR, 'max:10', 'max:9')
        report = check_source(EASY, article)
        self.assert_criterion(report, "quantity-max", False)

    @criterion_case(EASY, "quantity-step", "pass")
    def test_easy_quantity_step_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "quantity-step", True)

    @criterion_case(EASY, "quantity-step", "fail")
    def test_easy_quantity_step_fail(self):
        article = self.change_text(CALCULATOR, 'max:10 step:1', 'max:10 step:2')
        report = check_source(EASY, article)
        self.assert_criterion(report, "quantity-step", False)

    @criterion_case(EASY, "price-placement", "pass")
    def test_easy_price_placement_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-placement", True)

    @criterion_case(EASY, "price-placement", "fail")
    def test_easy_price_placement_fail(self):
        article = self.change_text(CALCULATOR, '## Set the Unit Price', '## Other Settings')
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-placement", False)

    @criterion_case(EASY, "price-value", "pass")
    def test_easy_price_value_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-value", True)

    @criterion_case(EASY, "price-value", "fail")
    def test_easy_price_value_fail(self):
        article = self.change_text(
            CALCULATOR,
            'name:"unitPrice" value:5',
            'name:"unitPrice" value:6',
        )
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-value", False)

    @criterion_case(EASY, "price-min", "pass")
    def test_easy_price_min_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-min", True)

    @criterion_case(EASY, "price-min", "fail")
    def test_easy_price_min_fail(self):
        article = self.change_text(CALCULATOR, 'min:1', 'min:0')
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-min", False)

    @criterion_case(EASY, "price-max", "pass")
    def test_easy_price_max_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-max", True)

    @criterion_case(EASY, "price-max", "fail")
    def test_easy_price_max_fail(self):
        article = self.change_text(CALCULATOR, 'max:20', 'max:19')
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-max", False)

    @criterion_case(EASY, "price-step", "pass")
    def test_easy_price_step_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-step", True)

    @criterion_case(EASY, "price-step", "fail")
    def test_easy_price_step_fail(self):
        article = self.change_text(CALCULATOR, 'max:20 step:1', 'max:20 step:2')
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-step", False)

    @criterion_case(EASY, "independent-price", "pass")
    def test_easy_independent_price_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "independent-price", True)

    @criterion_case(EASY, "independent-price", "fail")
    def test_easy_independent_price_fail(self):
        article = self.change_text(CALCULATOR, 'Range value:unitPrice', 'Range value:quantity')
        report = check_source(EASY, article)
        self.assert_criterion(report, "independent-price", False)

    @criterion_case(EASY, "independent-quantity", "pass")
    def test_easy_independent_quantity_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "independent-quantity", True)

    @criterion_case(EASY, "independent-quantity", "fail")
    def test_easy_independent_quantity_fail(self):
        article = self.change_text(CALCULATOR, 'Range value:quantity', 'Range value:unitPrice')
        report = check_source(EASY, article)
        self.assert_criterion(report, "independent-quantity", False)

    @criterion_case(EASY, "display-quantity", "pass")
    def test_easy_display_quantity_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "display-quantity", True)

    @criterion_case(EASY, "display-quantity", "fail")
    def test_easy_display_quantity_fail(self):
        article = self.change_text(
            CALCULATOR,
            'role:"quantity" value:quantity',
            'role:"quantity" value:0',
        )
        report = check_source(EASY, article)
        self.assert_criterion(report, "display-quantity", False)

    @criterion_case(EASY, "display-price", "pass")
    def test_easy_display_price_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "display-price", True)

    @criterion_case(EASY, "display-price", "fail")
    def test_easy_display_price_fail(self):
        article = self.change_text(
            CALCULATOR,
            'role:"unit-price" value:unitPrice',
            'role:"unit-price" value:5',
        )
        report = check_source(EASY, article)
        self.assert_criterion(report, "display-price", False)

    @criterion_case(EASY, "reactive-results", "pass")
    def test_easy_reactive_results_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "reactive-results", True)

    @criterion_case(EASY, "reactive-results", "fail")
    def test_easy_reactive_results_fail(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', 'quantity * unitPrice * 2')
        report = check_source(EASY, article)
        self.assert_criterion(report, "reactive-results", False)

    @criterion_case(EASY, "zero-total", "pass")
    def test_easy_zero_total_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "zero-total", True)

    @criterion_case(EASY, "zero-total", "fail")
    def test_easy_zero_total_fail(self):
        article = self.change_text(
            CALCULATOR,
            'quantity * unitPrice',
            'quantity === 0 ? 1 : quantity * unitPrice',
        )
        report = check_source(EASY, article)
        self.assert_criterion(report, "zero-total", False)

    @criterion_case(EASY, "quantity-updates-total", "pass")
    def test_easy_quantity_updates_total_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "quantity-updates-total", True)

    @criterion_case(EASY, "quantity-updates-total", "fail")
    def test_easy_quantity_updates_total_fail(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', '2 * unitPrice')
        report = check_source(EASY, article)
        self.assert_criterion(report, "quantity-updates-total", False)

    @criterion_case(EASY, "price-updates-total", "pass")
    def test_easy_price_updates_total_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "price-updates-total", True)

    @criterion_case(EASY, "price-updates-total", "fail")
    def test_easy_price_updates_total_fail(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', 'quantity * 5')
        report = check_source(EASY, article)
        self.assert_criterion(report, "price-updates-total", False)

    @criterion_case(EASY, "placement", "pass")
    def test_easy_placement_pass(self):
        report = check_source(EASY, CALCULATOR)
        self.assert_criterion(report, "placement", True)

    @criterion_case(EASY, "placement", "fail")
    def test_easy_placement_fail(self):
        article = self.change_text(CALCULATOR, '## Review Your Total', '## Subtotal')
        report = check_source(EASY, article)
        self.assert_criterion(report, "placement", False)

    @criterion_case(HARD, "program", "pass")
    def test_hard_program_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "program", True)

    @criterion_case(HARD, "program", "fail")
    def test_hard_program_fail(self):
        article = self.change_text(STORY, 'source:"sales-data.json"', 'source:"missing.json"')
        # The compiler rejects a different filename before any grading is possible.
        rejected = check_source(HARD, article)
        self.assertFalse(rejected["compiled"])
        self.assertIn("sales-data.json", rejected["error"]["message"])

        # Omitting the data declaration lets the checker itself detect the missing data.
        article = self.change_text(STORY, '[data name:"sales" source:"sales-data.json" /]', "")
        report = check_source(HARD, article)
        self.assert_criterion(report, "program", False)

    @criterion_case(HARD, "layout", "pass")
    def test_hard_layout_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "layout", True)

    @criterion_case(HARD, "layout", "fail")
    def test_hard_layout_fail(self):
        article = self.change_text(STORY, '[Step index:2]', '[Step index:3]')
        report = check_source(HARD, article)
        self.assert_criterion(report, "layout", False)

    @criterion_case(HARD, "pinned-chart", "pass")
    def test_hard_pinned_chart_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "pinned-chart", True)

    @criterion_case(HARD, "pinned-chart", "fail")
    def test_hard_pinned_chart_fail(self):
        article = self.change_text(
            STORY,
            '[Chart data:chartData type:"line" x:"month" y:"sales" color:"category" '
            'highlight:highlighted /]',
            '',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "pinned-chart", False)

    @criterion_case(HARD, "controls", "pass")
    def test_hard_controls_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "controls", True)

    @criterion_case(HARD, "controls", "fail")
    def test_hard_controls_fail(self):
        article = self.change_text(
            STORY,
            'Select value:category',
            'Select disabled:true value:category',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "controls", False)

    @criterion_case(HARD, "monthly-sales", "pass")
    def test_hard_monthly_sales_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "monthly-sales", True)

    @criterion_case(HARD, "monthly-sales", "fail")
    def test_hard_monthly_sales_fail(self):
        article = self.change_text(STORY, 'type:"line"', 'type:"point"')
        report = check_source(HARD, article)
        self.assert_criterion(report, "monthly-sales", False)

    @criterion_case(HARD, "colors", "pass")
    def test_hard_colors_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "colors", True)

    @criterion_case(HARD, "colors", "fail")
    def test_hard_colors_fail(self):
        article = self.change_text(STORY, 'color:"category"', 'color:"category" focus:"Books"')
        report = check_source(HARD, article)
        self.assert_criterion(report, "colors", False)

    @criterion_case(HARD, "stage-name", "pass")
    def test_hard_stage_name_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "stage-name", True)

    @criterion_case(HARD, "stage-name", "fail")
    def test_hard_stage_name_fail(self):
        article = self.change_text(STORY, 'step === 1 ? "Focus"', 'step === 1 ? "Overview"')
        report = check_source(HARD, article)
        self.assert_criterion(report, "stage-name", False)

    @criterion_case(HARD, "categories", "pass")
    def test_hard_categories_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "categories", True)

    @criterion_case(HARD, "categories", "fail")
    def test_hard_categories_fail(self):
        article = self.change_text(STORY, '["Books", "Games", "Music"]', '["Books", "Games"]')
        report = check_source(HARD, article)
        self.assert_criterion(report, "categories", False)

    @criterion_case(HARD, "default-category", "pass")
    def test_hard_default_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "default-category", True)

    @criterion_case(HARD, "default-category", "fail")
    def test_hard_default_category_fail(self):
        article = self.change_text(
            STORY,
            'name:"category" value:"Books"',
            'name:"category" value:"Music"',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "default-category", False)

    @criterion_case(HARD, "keep-target", "pass")
    def test_hard_keep_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "keep-target", True)

    @criterion_case(HARD, "keep-target", "fail")
    def test_hard_keep_target_fail(self):
        article = self.change_text(
            STORY,
            '[Range value:threshold min:0 max:500 step:10 /]',
            '[Conditional if:`category === "Books"`]'
                '[Range value:threshold min:0 max:500 step:10 /]'
            '[/Conditional]'
            '[Conditional if:`category !== "Books"`]'
                '[Range value:150 min:0 max:500 step:10 /]'
            '[/Conditional]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "keep-target", False)

    @criterion_case(HARD, "default-target", "pass")
    def test_hard_default_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "default-target", True)

    @criterion_case(HARD, "default-target", "fail")
    def test_hard_default_target_fail(self):
        article = self.change_text(
            STORY,
            'name:"threshold" value:150',
            'name:"threshold" value:140',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "default-target", False)

    @criterion_case(HARD, "min-target", "pass")
    def test_hard_min_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "min-target", True)

    @criterion_case(HARD, "min-target", "fail")
    def test_hard_min_target_fail(self):
        article = self.change_text(STORY, 'min:0', 'min:10')
        report = check_source(HARD, article)
        self.assert_criterion(report, "min-target", False)

    @criterion_case(HARD, "max-target", "pass")
    def test_hard_max_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "max-target", True)

    @criterion_case(HARD, "max-target", "fail")
    def test_hard_max_target_fail(self):
        article = self.change_text(STORY, 'max:500', 'max:490')
        report = check_source(HARD, article)
        self.assert_criterion(report, "max-target", False)

    @criterion_case(HARD, "target-step", "pass")
    def test_hard_target_step_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "target-step", True)

    @criterion_case(HARD, "target-step", "fail")
    def test_hard_target_step_fail(self):
        article = self.change_text(STORY, 'step:10', 'step:5')
        report = check_source(HARD, article)
        self.assert_criterion(report, "target-step", False)

    @criterion_case(HARD, "keep-category", "pass")
    def test_hard_keep_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "keep-category", True)

    @criterion_case(HARD, "keep-category", "fail")
    def test_hard_keep_category_fail(self):
        article = self.change_text(
            STORY,
            '[Select value:category options:`["Books", "Games", "Music"]` /]',
            '[Conditional if:`threshold === 150`]'
                '[Select value:category options:`["Books", "Games", "Music"]` /]'
            '[/Conditional]'
            '[Conditional if:`threshold !== 150`]'
                '[Select value:"Books" options:`["Books", "Games", "Music"]` /]'
            '[/Conditional]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "keep-category", False)

    @criterion_case(HARD, "overview-categories", "pass")
    def test_hard_overview_categories_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "overview-categories", True)

    @criterion_case(HARD, "overview-categories", "fail")
    def test_hard_overview_categories_fail(self):
        article = self.change_text(
            STORY,
            'step === 0 ? sales : sales.filter(row => row.category === category)',
            'sales.filter(row => row.category === category)',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "overview-categories", False)

    @criterion_case(HARD, "overview-months", "pass")
    def test_hard_overview_months_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "overview-months", True)

    @criterion_case(HARD, "overview-months", "fail")
    def test_hard_overview_months_fail(self):
        article = self.change_text(
            STORY,
            'step === 0 ? sales : sales.filter(row => row.category === category)',
            'step === 0 ? sales.filter(row => row.month !== "2025-06-01") : '
            'sales.filter(row => row.category === category)',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "overview-months", False)

    @criterion_case(HARD, "overview-highlights", "pass")
    def test_hard_overview_highlights_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "overview-highlights", True)

    @criterion_case(HARD, "overview-highlights", "fail")
    def test_hard_overview_highlights_fail(self):
        article = self.change_text(
            STORY,
            'step === 2 ? chartData.filter',
            'step !== 1 ? chartData.filter',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "overview-highlights", False)

    @criterion_case(HARD, "focus-category", "pass")
    def test_hard_focus_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "focus-category", True)

    @criterion_case(HARD, "focus-category", "fail")
    def test_hard_focus_category_fail(self):
        article = self.change_text(STORY, 'step === 0 ? sales', 'step !== 2 ? sales')
        report = check_source(HARD, article)
        self.assert_criterion(report, "focus-category", False)

    @criterion_case(HARD, "focus-months", "pass")
    def test_hard_focus_months_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "focus-months", True)

    @criterion_case(HARD, "focus-months", "fail")
    def test_hard_focus_months_fail(self):
        article = self.change_text(
            STORY,
            'step === 0 ? sales : sales.filter(row => row.category === category)',
            'step === 1 ? sales.filter(row => row.category === category && row.month !== '
            '"2025-06-01") : step === 0 ? sales : sales.filter(row => row.category === '
            'category)',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "focus-months", False)

    @criterion_case(HARD, "focus-highlights", "pass")
    def test_hard_focus_highlights_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "focus-highlights", True)

    @criterion_case(HARD, "focus-highlights", "fail")
    def test_hard_focus_highlights_fail(self):
        article = self.change_text(
            STORY,
            'step === 2 ? chartData.filter',
            'step >= 1 ? chartData.filter',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "focus-highlights", False)

    @criterion_case(HARD, "threshold-category", "pass")
    def test_hard_threshold_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "threshold-category", True)

    @criterion_case(HARD, "threshold-category", "fail")
    def test_hard_threshold_category_fail(self):
        article = self.change_text(STORY, 'step === 0 ? sales', 'step !== 1 ? sales')
        report = check_source(HARD, article)
        self.assert_criterion(report, "threshold-category", False)

    @criterion_case(HARD, "threshold-months", "pass")
    def test_hard_threshold_months_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "threshold-months", True)

    @criterion_case(HARD, "threshold-months", "fail")
    def test_hard_threshold_months_fail(self):
        article = self.change_text(
            STORY,
            'step === 0 ? sales : sales.filter(row => row.category === category)',
            'step === 2 ? sales.filter(row => row.category === category && row.month !== '
            '"2025-06-01") : step === 0 ? sales : sales.filter(row => row.category === '
            'category)',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "threshold-months", False)

    @criterion_case(HARD, "above-target", "pass")
    def test_hard_above_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "above-target", True)

    @criterion_case(HARD, "above-target", "fail")
    def test_hard_above_target_fail(self):
        article = self.change_text(STORY, 'row.sales > threshold', 'row.sales > threshold + 10')
        report = check_source(HARD, article)
        self.assert_criterion(report, "above-target", False)

    @criterion_case(HARD, "chart-stages", "pass")
    def test_hard_chart_stages_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "chart-stages", True)

    @criterion_case(HARD, "chart-stages", "fail")
    def test_hard_chart_stages_fail(self):
        article = self.change_text(STORY, 'row.sales > threshold', 'row.sales >= threshold')
        report = check_source(HARD, article)
        self.assert_criterion(report, "chart-stages", False)

    @criterion_case(HARD, "below-target", "pass")
    def test_hard_below_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "below-target", True)

    @criterion_case(HARD, "below-target", "fail")
    def test_hard_below_target_fail(self):
        article = self.change_text(STORY, 'row.sales > threshold', 'row.sales !== threshold')
        report = check_source(HARD, article)
        self.assert_criterion(report, "below-target", False)

    @criterion_case(HARD, "highlight-count", "pass")
    def test_hard_highlight_count_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "highlight-count", True)

    @criterion_case(HARD, "highlight-count", "fail")
    def test_hard_highlight_count_fail(self):
        article = self.change_text(
            STORY,
            'value:`highlighted.length`',
            'value:`highlighted.length * 2`',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "highlight-count", False)

    @criterion_case(HARD, "highlight-summary", "pass")
    def test_hard_highlight_summary_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "highlight-summary", True)

    @criterion_case(HARD, "highlight-summary", "fail")
    def test_hard_highlight_summary_fail(self):
        article = self.change_text(STORY, 'sum + row.sales', 'sum + 1')
        report = check_source(HARD, article)
        self.assert_criterion(report, "highlight-summary", False)

    @criterion_case(HARD, "zero-count", "pass")
    def test_hard_zero_count_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "zero-count", True)

    @criterion_case(HARD, "zero-count", "fail")
    def test_hard_zero_count_fail(self):
        article = self.change_text(
            STORY,
            'value:`highlighted.length`',
            'value:`highlighted.length || ""`',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "zero-count", False)

    @criterion_case(HARD, "zero-total", "pass")
    def test_hard_zero_total_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "zero-total", True)

    @criterion_case(HARD, "zero-total", "fail")
    def test_hard_zero_total_fail(self):
        article = self.change_text(
            STORY,
            'value:highlightedTotal',
            'value:`highlightedTotal || ""`',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "zero-total", False)

    @criterion_case(HARD, "empty-message", "pass")
    def test_hard_empty_message_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "empty-message", True)

    @criterion_case(HARD, "empty-message", "fail")
    def test_hard_empty_message_fail(self):
        article = self.change_text(
            STORY,
            'No sales exceed the threshold.',
            'No sales exceed the threshold. No sales exceed the threshold.',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "empty-message", False)

    @criterion_case(HARD, "hide-message", "pass")
    def test_hard_hide_message_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "hide-message", True)

    @criterion_case(HARD, "hide-message", "fail")
    def test_hard_hide_message_fail(self):
        article = self.change_text(STORY, 'if:`highlighted.length === 0`', 'if:true')
        report = check_source(HARD, article)
        self.assert_criterion(report, "hide-message", False)

    @criterion_case(HARD, "threshold-count", "pass")
    def test_hard_threshold_count_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "threshold-count", True)

    @criterion_case(HARD, "threshold-count", "fail")
    def test_hard_threshold_count_fail(self):
        article = self.change_text(
            STORY,
            '[Conditional if:`step === 2`]\n'
            'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]',
            'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]\n'
            '[Conditional if:`step === 2`]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "threshold-count", False)

    @criterion_case(HARD, "threshold-total", "pass")
    def test_hard_threshold_total_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "threshold-total", True)

    @criterion_case(HARD, "threshold-total", "fail")
    def test_hard_threshold_total_fail(self):
        article = self.change_text(
            STORY,
            '[Conditional if:`step === 2`]\n'
            'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]\n'
            'Highlighted sales total: [Display value:highlightedTotal format:".0f" /]',
            'Highlighted sales total: [Display value:highlightedTotal format:".0f" /]\n'
            '[Conditional if:`step === 2`]\n'
            'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "threshold-total", False)

    @criterion_case(HARD, "threshold-message", "pass")
    def test_hard_threshold_message_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "threshold-message", True)

    @criterion_case(HARD, "threshold-message", "fail")
    def test_hard_threshold_message_fail(self):
        article = self.change_text(
            STORY,
            '[Conditional if:`step === 2`]',
            '[Conditional if:`step === 1`]No sales exceed the threshold.[/Conditional]\n'
            '[Conditional if:`step === 2`]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "threshold-message", False)

    @criterion_case(HARD, "scroll-forward", "pass")
    def test_hard_scroll_forward_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "scroll-forward", True)

    @criterion_case(HARD, "scroll-forward", "fail")
    def test_hard_scroll_forward_fail(self):
        article = self.change_text(STORY, 'step === 0 ? sales', 'step !== 2 ? sales')
        report = check_source(HARD, article)
        self.assert_criterion(report, "scroll-forward", False)

    @criterion_case(HARD, "scroll-back", "pass")
    def test_hard_scroll_back_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "scroll-back", True)

    @criterion_case(HARD, "scroll-back", "fail")
    def test_hard_scroll_back_fail(self):
        article = self.change_text(
            STORY,
            'step === 2 ? chartData.filter',
            'step >= 1 ? chartData.filter',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "scroll-back", False)

    @criterion_case(HARD, "scroll-category", "pass")
    def test_hard_scroll_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "scroll-category", True)

    @criterion_case(HARD, "scroll-category", "fail")
    def test_hard_scroll_category_fail(self):
        article = self.change_text(
            STORY,
            '[Select value:category options:`["Books", "Games", "Music"]` /]',
            '[Conditional if:`step === 0`]'
                '[Select value:category options:`["Books", "Games", "Music"]` /]'
            '[/Conditional]'
            '[Conditional if:`step !== 0`]'
                '[Select value:"Books" options:`["Books", "Games", "Music"]` /]'
            '[/Conditional]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "scroll-category", False)

    @criterion_case(HARD, "scroll-target", "pass")
    def test_hard_scroll_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "scroll-target", True)

    @criterion_case(HARD, "scroll-target", "fail")
    def test_hard_scroll_target_fail(self):
        article = self.change_text(
            STORY,
            '[Range value:threshold min:0 max:500 step:10 /]',
            '[Conditional if:`step === 0`]'
                '[Range value:threshold min:0 max:500 step:10 /]'
            '[/Conditional]'
            '[Conditional if:`step !== 0`]'
                '[Range value:150 min:0 max:500 step:10 /]'
            '[/Conditional]',
        )
        report = check_source(HARD, article)
        self.assert_criterion(report, "scroll-target", False)

    @criterion_case(HARD, "change-category", "pass")
    def test_hard_change_category_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "change-category", True)

    @criterion_case(HARD, "change-category", "fail")
    def test_hard_change_category_fail(self):
        article = self.change_text(STORY, 'row.category === category', 'row.category === "Books"')
        report = check_source(HARD, article)
        self.assert_criterion(report, "change-category", False)

    @criterion_case(HARD, "change-target", "pass")
    def test_hard_change_target_pass(self):
        report = check_source(HARD, STORY)
        self.assert_criterion(report, "change-target", True)

    @criterion_case(HARD, "change-target", "fail")
    def test_hard_change_target_fail(self):
        article = self.change_text(STORY, 'row.sales > threshold', 'row.sales > 150')
        report = check_source(HARD, article)
        self.assert_criterion(report, "change-target", False)


if __name__ == "__main__":
    unittest.main()
