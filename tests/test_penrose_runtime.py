"""Check what Python reads from the Penrose compiler before scoring an answer."""

import unittest

if __package__:
    from .penrose_criteria_support import FIXTURES, PLATFORM, load_checker
else:
    from penrose_criteria_support import FIXTURES, PLATFORM, load_checker

runtime = load_checker("runtime")


class PenroseRuntimeTests(unittest.TestCase):
    def test_separate_rules_keep_their_own_generated_students(self):
        source = """Point p_i for i in [0, 1]
Point p_i for i in [2, 3]"""
        result = runtime.inspect_source(source, PLATFORM)
        self.assertTrue(result["ok"], result)
        first, second = result["indexed"]
        self.assertEqual(first["names"], ["p_0", "p_1"])
        self.assertEqual(second["names"], ["p_2", "p_3"])

    def test_where_keeps_only_the_two_students_outside_music_club(self):
        source = (FIXTURES / "hard.substance").read_text()
        result = runtime.inspect_source(source, PLATFORM)
        self.assertTrue(result["ok"], result)
        conditions = []
        for rule in result["indexed"]:
            if rule["hasWhere"]:
                conditions.append(rule["predicates"])
        self.assertEqual(conditions, [[
            {"name": "NotIn", "args": ["p_0", "B"]},
            {"name": "NotIn", "args": ["p_3", "B"]},
        ]])

    def test_empty_range_generates_no_memberships(self):
        source = "Set U\nPoint p_0\nIn(p_i, U) for i in [3, 0] where true"
        result = runtime.inspect_source(source, PLATFORM)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["indexed"][0]["predicates"], [])

    def test_source_analysis_rejects_invalid_input(self):
        for source in ["", None, "x" * 100001, "Set A\nSubset(A, Unknown)"]:
            with self.subTest(length=len(source or "")):
                result = runtime.inspect_source(source, PLATFORM)
                self.assertFalse(result["ok"])

    def test_diagram_preserves_svg_and_circle_measurements(self):
        source = (FIXTURES / "easy.substance").read_text()
        result = runtime.compile_diagram(source, PLATFORM)
        self.assertTrue(result["ok"], result)
        self.assertIn("<svg", result["svg"])
        shapes = result["evidence"]["shapes"]
        self.assertEqual(set(shapes), {"A", "B", "C"})
        for circle in shapes.values():
            self.assertEqual(circle["type"], "Circle")
            self.assertEqual(len(circle["center"]), 2)
            self.assertGreater(circle["radius"], 0)


if __name__ == "__main__":
    unittest.main()
