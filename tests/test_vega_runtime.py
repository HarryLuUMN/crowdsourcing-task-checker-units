"""Check the chart evidence that reaches the Python grading functions."""
import copy
import unittest

if __package__:
    from .vega_criteria_support import PLATFORM, evaluate, fixture, linked_states
else:
    from vega_criteria_support import PLATFORM, evaluate, fixture, linked_states
from run_checker import _load_checker

runtime = _load_checker("vegalite/runtime.py")


class VegaRuntimeTests(unittest.TestCase):
    def test_transparent_bars_are_visible_only_with_a_visible_outline(self):
        spec = fixture("easy")
        spec["mark"] = {"type": "bar", "fill": "transparent", "stroke": "black"}
        for width, visible in [(2, True), (0, False)]:
            with self.subTest(width=width):
                spec["mark"]["strokeWidth"] = width
                scene = runtime.observe(spec, PLATFORM, "easy")
                self.assertEqual(len(scene["bars"]), 3)
                for bar in scene["bars"]:
                    self.assertIs(bar["painted"], visible)

    def test_bar_visibility_uses_the_opacity_rendered_by_vega(self):
        spec = fixture("easy")
        for opacity, visible in [(None, True), ("0.5", True), ("0", False)]:
            with self.subTest(opacity=opacity):
                spec["mark"] = {"type": "bar", "opacity": opacity}
                scene = runtime.observe(spec, PLATFORM, "easy")
                self.assertEqual(len(scene["bars"]), 3)
                for bar in scene["bars"]:
                    self.assertIs(bar["painted"], visible)

    def test_null_starting_price_only_fails_the_slider_default(self):
        spec = fixture("hard")
        spec["params"][0]["value"] = None
        report = evaluate(spec, "hard")

        failed = []
        for check in report["tests"]:
            if not check["passed"]:
                failed.append(check["id"])
        self.assertEqual(failed, ["slider-default"])

    def test_rendering_unnamed_charts_leaves_the_submission_unchanged(self):
        spec = fixture("hard")
        for chart in spec["vconcat"]:
            del chart["name"]
        original = copy.deepcopy(spec)

        scene = runtime.observe(spec, PLATFORM, "hard")

        self.assertTrue(scene["states"])
        self.assertEqual(spec, original)

    def test_every_month_selection_is_tried_at_every_slider_price(self):
        _, states = linked_states()
        self.assertEqual(states[0]["phase"], "initial")
        self.assertEqual(states[-1]["phase"], "cleared")
        self.assertEqual(states[-1]["store"], [])

        # The last interval lies between months, so it should select no bars.
        for months in [None, [2, 4], [1, 6], [3.2, 3.8]]:
            with self.subTest(months=months):
                prices = []
                for state in states[1:-1]:
                    if state["range"] == months:
                        prices.append(state["threshold"])
                self.assertEqual(prices, list(range(0, 251, 10)))

    def test_currency_tooltips_keep_the_selected_months_totals(self):
        spec = fixture("hard")
        bar_chart = spec["vconcat"][1]
        bar_chart["encoding"]["tooltip"][1]["format"] = "$,.2f"
        scene = runtime.observe(spec, PLATFORM, "hard")

        # At $120, only February through April prices of at least $120 count.
        tooltips = {}
        for state in scene["states"]:
            if state["range"] == [2, 4] and state["threshold"] == 120:
                for bar in state["bars"]:
                    tooltips[bar["category"]] = bar["tooltip"]
        self.assertEqual(tooltips, {"Books": [445], "Games": [290], "Music": [125]})


if __name__ == "__main__":
    unittest.main()
