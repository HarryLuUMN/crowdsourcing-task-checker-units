"""Check complete articles, including alternate solutions and misleading output."""

import json
import re
import unittest

if __package__:
    from .idyll_support import CALCULATOR, EASY, FIXTURES, HARD, STORY, IdyllTestCase, check_source
else:
    from idyll_support import CALCULATOR, EASY, FIXTURES, HARD, STORY, IdyllTestCase, check_source


class ArticleTests(IdyllTestCase):
    def assert_answer(self, task, source, expected):
        report = check_source(task, source)
        # A crash in the runner must never count as a correctly rejected answer.
        self.assertTrue(report["compiled"], report["error"])
        self.assertIsNone(report["error"])
        self.assertGreater(report["total_count"], 0)
        failures = []
        for result in report["tests"]:
            for field in ("id", "label", "passed", "message"):
                self.assertIn(field, result)
            if not result["passed"]:
                failures.append(result)
        self.assertIs(report["passed"], expected, failures)


class CalculatorTests(ArticleTests):
    def test_original_answer(self):
        self.assert_answer(EASY, CALCULATOR, True)

    def test_renamed_variables_without_role_attributes(self):
        article = CALCULATOR.replace("quantity", "amount")
        article = article.replace("unitPrice", "costEach")
        article = article.replace("total", "bill")
        article = re.sub(r' role:"[^"]+"', "", article)
        self.assert_answer(EASY, article, True)

    def test_reordered_displays(self):
        original = (
            'Quantity: [Display role:"quantity" value:quantity format:".0f" /]\n'
            'Unit price: [Display role:"unit-price" value:unitPrice format:"$.2f" /]\n'
            'Total cost: [Display role:"total" value:total format:"$.2f" /]'
        )
        reordered = (
            'Total cost: [Display value:total /]\n'
            'Unit price: [Display value:unitPrice /]\n'
            'Quantity: [Display value:quantity /]'
        )
        article = self.change_text(CALCULATOR, original, reordered)
        self.assert_answer(EASY, article, True)

    def test_extra_display_of_quantity(self):
        article = self.change_text(
            CALCULATOR,
            '## Set the Unit Price',
            'Chosen quantity: [Display value:quantity /]\n\n## Set the Unit Price',
        )
        self.assert_answer(EASY, article, True)

    def test_formula_inside_the_display(self):
        article = self.change_text(CALCULATOR, '[derived name:"total" value:`quantity * unitPrice` /]', '')
        article = self.change_text(
            article,
            'role:"total" value:total',
            'role:"total" value:`quantity * unitPrice`',
        )
        self.assert_answer(EASY, article, True)

    def test_separate_displays_for_empty_and_nonempty_baskets(self):
        article = self.change_text(
            CALCULATOR,
            '[Display role:"quantity" value:quantity format:".0f" /]',
            '[Conditional if:`quantity === 0`][Display value:0 /][/Conditional]'
            '[Conditional if:`quantity > 0`][Display value:quantity /][/Conditional]',
        )
        article = self.change_text(
            article,
            '[Display role:"total" value:total format:"$.2f" /]',
            '[Conditional if:`quantity === 0`][Display value:0 /][/Conditional]'
            '[Conditional if:`quantity > 0`][Display value:total /][/Conditional]',
        )
        self.assert_answer(EASY, article, True)

    def test_nonreactive_total_initializer(self):
        article = self.change_text(CALCULATOR, '[derived name:"total"', '[var name:"total"')
        self.assert_answer(EASY, article, False)

    def test_fixed_total(self):
        article = self.change_text(CALCULATOR, 'value:`quantity * unitPrice`', 'value:0')
        self.assert_answer(EASY, article, False)

    def test_wrong_arithmetic(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', 'quantity + unitPrice')
        self.assert_answer(EASY, article, False)

    def test_one_input_total(self):
        article = self.change_text(CALCULATOR, 'quantity * unitPrice', 'quantity * 5')
        self.assert_answer(EASY, article, False)

    def test_wrong_quantity_default(self):
        article = self.change_text(
            CALCULATOR,
            'name:"quantity" value:0',
            'name:"quantity" value:1',
        )
        self.assert_answer(EASY, article, False)

    def test_wrong_price_default(self):
        article = self.change_text(
            CALCULATOR,
            'name:"unitPrice" value:5',
            'name:"unitPrice" value:6',
        )
        self.assert_answer(EASY, article, False)

    def test_aliased_controls(self):
        article = self.change_text(CALCULATOR, 'Range value:unitPrice', 'Range value:quantity')
        self.assert_answer(EASY, article, False)

    def test_disabled_price(self):
        article = self.change_text(
            CALCULATOR,
            'Range value:unitPrice',
            'Range disabled:true value:unitPrice',
        )
        self.assert_answer(EASY, article, False)

    def test_wrong_quantity_step(self):
        article = self.change_text(CALCULATOR, 'min:0 max:10 step:1', 'min:0 max:10 step:2')
        self.assert_answer(EASY, article, False)

    def test_misplaced_control(self):
        article = self.change_text(CALCULATOR, '## Choose Your Quantity', '## Choose Your Price')
        self.assert_answer(EASY, article, False)

    def test_hidden_output(self):
        article = self.change_text(
            CALCULATOR,
            'Display role:"total"',
            'Display hidden:true role:"total"',
        )
        self.assert_answer(EASY, article, False)

    def test_fixed_readout(self):
        article = self.change_text(
            CALCULATOR,
            'role:"unit-price" value:unitPrice',
            'role:"unit-price" value:5',
        )
        self.assert_answer(EASY, article, False)

    def test_blank_zero_total(self):
        article = self.change_text(
            CALCULATOR,
            'role:"total" value:total',
            'role:"total" value:`total || ""`',
        )
        self.assert_answer(EASY, article, False)

    def test_currency_only_zero_total(self):
        article = self.change_text(
            CALCULATOR,
            'role:"total" value:total',
            'role:"total" value:`total || "$"`',
        )
        self.assert_answer(EASY, article, False)

    def test_showing_every_possible_total_is_not_a_calculator(self):
        # A fixed list includes the right number by coincidence for every basket.
        totals = set()
        for quantity in range(11):
            for price in range(1, 21):
                totals.add(quantity * price)
        lines = ['[Conditional if:`quantity >= 0 && unitPrice >= 1`]']
        for total in sorted(totals):
            lines.append(f"[Display value:{total} /]")
        lines.append("[/Conditional]")
        article = self.change_text(
            CALCULATOR,
            '[Display role:"total" value:total format:"$.2f" /]',
            "\n".join(lines),
        )
        self.assert_answer(EASY, article, False)


CHART_DATA = 'step === 0 ? sales : sales.filter(row => row.category === category)'
STAGE_LABEL = '[Display value:stageName /]'
STAGE_BRANCHES = (
    '[Conditional if:`step === 0`][Display value:"Overview" /][/Conditional]\n'
    '[Conditional if:`step === 1`][Display value:"Focus" /][/Conditional]\n'
    '[Conditional if:`step === 2`][Display value:"Threshold" /][/Conditional]'
)
SUMMARY = (
    'Highlighted observations: [Display value:`highlighted.length` format:".0f" /]\n'
    'Highlighted sales total: [Display value:highlightedTotal format:".0f" /]'
)
SUMMARY_BRANCHES = (
    '[Conditional if:`highlighted.length === 0`]\n'
    'Highlighted observations: [Display value:0 /]\n'
    'Highlighted sales total: [Display value:0 /]\n'
    '[/Conditional]\n'
    '[Conditional if:`highlighted.length > 0`]\n'
    + SUMMARY + '\n[/Conditional]'
)


class StoryTests(ArticleTests):
    def test_original_answer_without_role_attributes(self):
        self.assert_answer(HARD, STORY, True)

    def test_renamed_variables(self):
        # Keep the component property names, data fields and required message intact.
        article = re.sub(r'\bstep\b(?!:)', 'chapter', STORY)
        article = re.sub(r'\bcategory\b', 'categoryChoice', article)
        article = article.replace('row.categoryChoice', 'row.category')
        article = article.replace('color:"categoryChoice"', 'color:"category"')
        article = re.sub(r'\bthreshold\b', 'cutoff', article)
        article = article.replace('No sales exceed the cutoff.', 'No sales exceed the threshold.')
        self.assert_answer(HARD, article, True)

    def test_category_options_with_labels(self):
        article = self.change_text(
            STORY,
            '["Books", "Games", "Music"]',
            '[{value:"Music",label:"Music"},{value:"Books",label:"Books"},{value:"Games",label:"Games"}]',
        )
        self.assert_answer(HARD, article, True)

    def test_one_conditional_display_per_stage(self):
        article = self.change_text(STORY, STAGE_LABEL, STAGE_BRANCHES)
        self.assert_answer(HARD, article, True)

    def test_separate_summaries_for_zero_and_nonzero_sales(self):
        article = self.change_text(STORY, SUMMARY, SUMMARY_BRANCHES)
        self.assert_answer(HARD, article, True)

    def test_separate_displays_for_stages_and_summaries(self):
        article = self.change_text(STORY, STAGE_LABEL, STAGE_BRANCHES)
        article = self.change_text(article, SUMMARY, SUMMARY_BRANCHES)
        self.assert_answer(HARD, article, True)

    def test_showing_every_possible_summary_value_is_not_a_live_summary(self):
        sales = json.loads((FIXTURES / "sales-data.json").read_text(encoding="utf-8"))
        # There are six months, so the count can range from zero through six.
        numbers = set(range(7))
        for category in ("Books", "Games", "Music"):
            for target in range(0, 501, 10):
                total = 0
                for row in sales:
                    if row["category"] == category and row["sales"] > target:
                        total += row["sales"]
                numbers.add(total)
        lines = ['[Conditional if:`sales.length > 0`]']
        for value in sorted(numbers):
            lines.append(f"[Display value:{value} /]")
        lines.append("[/Conditional]")
        article = self.change_text(STORY, SUMMARY, "\n".join(lines))
        self.assert_answer(HARD, article, False)

    def test_nonreactive_chart_initializer(self):
        article = self.change_text(STORY, '[derived name:"chartData"', '[var name:"chartData"')
        self.assert_answer(HARD, article, False)

    def test_inclusive_highlight_boundary(self):
        article = self.change_text(STORY, 'row.sales > threshold', 'row.sales >= threshold')
        self.assert_answer(HARD, article, False)

    def test_deletes_context(self):
        article = self.change_text(
            STORY,
            'data:chartData type:"line"',
            'data:highlighted type:"line"',
        )
        self.assert_answer(HARD, article, False)

    def test_all_categories_always(self):
        article = self.change_text(
            STORY,
            'step === 0 ? sales : sales.filter(row => row.category === category)',
            'sales',
        )
        self.assert_answer(HARD, article, False)

    def test_highlights_leak_to_focus(self):
        article = self.change_text(
            STORY,
            'step === 2 ? chartData.filter',
            'step >= 1 ? chartData.filter',
        )
        self.assert_answer(HARD, article, False)

    def test_wrong_stage_label(self):
        article = self.change_text(STORY, 'step === 1 ? "Focus"', 'step === 1 ? "Overview"')
        self.assert_answer(HARD, article, False)

    def test_wrong_total(self):
        article = self.change_text(STORY, 'sum + row.sales', 'sum + 1')
        self.assert_answer(HARD, article, False)

    def test_empty_message_always(self):
        article = self.change_text(STORY, 'if:`highlighted.length === 0`', 'if:true')
        self.assert_answer(HARD, article, False)

    def test_empty_message_hidden(self):
        article = self.change_text(STORY, 'if:`highlighted.length === 0`', 'if:false')
        self.assert_answer(HARD, article, False)

    def test_summary_leaks_to_every_stage(self):
        article = self.change_text(STORY, 'if:`step === 2`', 'if:true')
        self.assert_answer(HARD, article, False)

    def test_wrong_category_default(self):
        article = self.change_text(
            STORY,
            'name:"category" value:"Books"',
            'name:"category" value:"Games"',
        )
        self.assert_answer(HARD, article, False)

    def test_wrong_threshold_default(self):
        article = self.change_text(
            STORY,
            'name:"threshold" value:150',
            'name:"threshold" value:140',
        )
        self.assert_answer(HARD, article, False)

    def test_wrong_step_initial(self):
        article = self.change_text(STORY, 'name:"step" value:0', 'name:"step" value:1')
        self.assert_answer(HARD, article, False)

    def test_disabled_selector(self):
        article = self.change_text(
            STORY,
            'Select value:category',
            'Select disabled:true value:category',
        )
        self.assert_answer(HARD, article, False)

    def test_wrong_step_index(self):
        article = self.change_text(STORY, '[Step index:2]', '[Step index:3]')
        self.assert_answer(HARD, article, False)

    def test_hidden_chart(self):
        article = self.change_text(STORY, '[Chart data:', '[Chart hidden:true data:')
        self.assert_answer(HARD, article, False)

    def test_frozen_input(self):
        article = self.change_text(STORY, '[Range value:threshold', '[Range value:150')
        self.assert_answer(HARD, article, False)

    def test_blank_count_at_zero(self):
        article = self.change_text(
            STORY,
            'value:`highlighted.length`',
            'value:`highlighted.length || ""`',
        )
        self.assert_answer(HARD, article, False)

    def test_blank_total_at_zero(self):
        article = self.change_text(
            STORY,
            'value:highlightedTotal',
            'value:`highlightedTotal || ""`',
        )
        self.assert_answer(HARD, article, False)

    def test_currency_only_count_at_zero(self):
        article = self.change_text(
            STORY,
            'value:`highlighted.length`',
            'value:`highlighted.length || "$"`',
        )
        self.assert_answer(HARD, article, False)

    def test_currency_only_total_at_zero(self):
        article = self.change_text(
            STORY,
            'value:highlightedTotal',
            'value:`highlightedTotal || "$"`',
        )
        self.assert_answer(HARD, article, False)

    def test_both_summaries_blank_at_zero(self):
        article = self.change_text(
            STORY, 'value:`highlighted.length`', 'value:`highlighted.length || ""`'
        )
        article = self.change_text(
            article, 'value:highlightedTotal', 'value:`highlightedTotal || ""`'
        )
        self.assert_answer(HARD, article, False)

    def test_all_section_names_visible_together(self):
        labels = '[Display value:"Overview" /] [Display value:"Focus" /] [Display value:"Threshold" /]'
        article = self.change_text(STORY, STAGE_LABEL, labels)
        self.assert_answer(HARD, article, False)

    def test_middle_section_disappears(self):
        article = self.change_text(
            STORY, '[Step index:1]', '[Conditional if:`step === 1`]\n[Step index:1]'
        )
        article = self.change_text(
            article, '[/Step]\n[Step index:2]', '[/Step]\n[/Conditional]\n[Step index:2]'
        )
        self.assert_answer(HARD, article, False)

    def test_duplicate_empty_message(self):
        message = "No sales exceed the threshold."
        article = self.change_text(STORY, message, message + " " + message)
        self.assert_answer(HARD, article, False)

    def test_unsupported_function_call(self):
        article = self.change_text(STORY, CHART_DATA, '(()=>{return []})()')
        self.assert_answer(HARD, article, False)

    def test_unsupported_constructor_call(self):
        article = self.change_text(STORY, CHART_DATA, 'sales.constructor("return process")()')
        self.assert_answer(HARD, article, False)


if __name__ == "__main__":
    unittest.main()
