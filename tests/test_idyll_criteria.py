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

    @criterion_case(EASY, "controls", "pass")
    def test_easy_controls_pass(self):
        self.run_node_criterion("easy/controls/pass")

    @criterion_case(EASY, "controls", "fail")
    def test_easy_controls_fail(self):
        self.run_node_criterion("easy/controls/fail")

    @criterion_case(EASY, "placement", "pass")
    def test_easy_placement_pass(self):
        self.run_node_criterion("easy/placement/pass")

    @criterion_case(EASY, "placement", "fail")
    def test_easy_placement_fail(self):
        self.run_node_criterion("easy/placement/fail")

    @criterion_case(EASY, "reactive-declarations", "pass")
    def test_easy_reactive_declarations_pass(self):
        self.run_node_criterion("easy/reactive-declarations/pass")

    @criterion_case(EASY, "reactive-declarations", "fail")
    def test_easy_reactive_declarations_fail(self):
        self.run_node_criterion("easy/reactive-declarations/fail")

    @criterion_case(EASY, "visible-controls", "pass")
    def test_easy_visible_controls_pass(self):
        self.run_node_criterion("easy/visible-controls/pass")

    @criterion_case(EASY, "visible-controls", "fail")
    def test_easy_visible_controls_fail(self):
        self.run_node_criterion("easy/visible-controls/fail")

    @criterion_case(EASY, "reactive-results", "pass")
    def test_easy_reactive_results_pass(self):
        self.run_node_criterion("easy/reactive-results/pass")

    @criterion_case(EASY, "reactive-results", "fail")
    def test_easy_reactive_results_fail(self):
        self.run_node_criterion("easy/reactive-results/fail")

    @criterion_case(HARD, "layout", "pass")
    def test_hard_layout_pass(self):
        self.run_node_criterion("hard/layout/pass")

    @criterion_case(HARD, "layout", "fail")
    def test_hard_layout_fail(self):
        self.run_node_criterion("hard/layout/fail")

    @criterion_case(HARD, "controls", "pass")
    def test_hard_controls_pass(self):
        self.run_node_criterion("hard/controls/pass")

    @criterion_case(HARD, "controls", "fail")
    def test_hard_controls_fail(self):
        self.run_node_criterion("hard/controls/fail")

    @criterion_case(HARD, "reactive-declarations", "pass")
    def test_hard_reactive_declarations_pass(self):
        self.run_node_criterion("hard/reactive-declarations/pass")

    @criterion_case(HARD, "reactive-declarations", "fail")
    def test_hard_reactive_declarations_fail(self):
        self.run_node_criterion("hard/reactive-declarations/fail")

    @criterion_case(HARD, "chart-stages", "pass")
    def test_hard_chart_stages_pass(self):
        self.run_node_criterion("hard/chart-stages/pass")

    @criterion_case(HARD, "chart-stages", "fail")
    def test_hard_chart_stages_fail(self):
        self.run_node_criterion("hard/chart-stages/fail")

    @criterion_case(HARD, "stage-name", "pass")
    def test_hard_stage_name_pass(self):
        self.run_node_criterion("hard/stage-name/pass")

    @criterion_case(HARD, "stage-name", "fail")
    def test_hard_stage_name_fail(self):
        self.run_node_criterion("hard/stage-name/fail")

    @criterion_case(HARD, "highlight-summary", "pass")
    def test_hard_highlight_summary_pass(self):
        self.run_node_criterion("hard/highlight-summary/pass")

    @criterion_case(HARD, "highlight-summary", "fail")
    def test_hard_highlight_summary_fail(self):
        self.run_node_criterion("hard/highlight-summary/fail")

    @criterion_case(HARD, "empty-message", "pass")
    def test_hard_empty_message_pass(self):
        self.run_node_criterion("hard/empty-message/pass")

    @criterion_case(HARD, "empty-message", "fail")
    def test_hard_empty_message_fail(self):
        self.run_node_criterion("hard/empty-message/fail")

    @criterion_case(HARD, "state-preservation", "pass")
    def test_hard_state_preservation_pass(self):
        self.run_node_criterion("hard/state-preservation/pass")

    @criterion_case(HARD, "state-preservation", "fail")
    def test_hard_state_preservation_fail(self):
        self.run_node_criterion("hard/state-preservation/fail")


if __name__ == "__main__":
    unittest.main()
