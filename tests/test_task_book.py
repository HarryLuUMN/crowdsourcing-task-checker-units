"""Keep each documented check easy to find from its Task Book entry."""
import ast
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def criterion_functions(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    checks = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("check_"):
            checks.append((node.name, ast.get_docstring(node)))
    return checks


class TaskBookTests(unittest.TestCase):
    def test_one_documented_function_per_criterion_in_book_order(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        tasks = json.loads((ROOT / "criteria.json").read_text())["tasks"]
        for task in tasks:
            path = ROOT / registry[task["task_id"]]
            with self.subTest(checker=path):
                self.assertEqual(path.suffix, ".py")
                expected = [(c["function"], c["label"]) for c in task["criteria"]]
                self.assertEqual(len({name for name, _ in expected}), len(expected))
                self.assertEqual(criterion_functions(path), expected)

    def test_idyll_checks_show_the_decision_inside_each_function(self):
        for filename in ("task1_checker.py", "task2_checker.py"):
            path = ROOT / "idyll" / filename
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for function in tree.body:
                if not isinstance(function, ast.FunctionDef):
                    continue
                if not function.name.startswith("check_"):
                    continue
                with self.subTest(file=filename, criterion=function.name):
                    has_decision = False
                    for line in ast.walk(function):
                        if isinstance(line, ast.If):
                            has_decision = True
                        if isinstance(line, ast.Return):
                            self.assertNotIsInstance(line.value, ast.Call)
                        self.assertNotIsInstance(line, (ast.comprehension, ast.IfExp, ast.Lambda))
                    self.assertTrue(has_decision, "Show what makes this criterion fail with an explicit if.")
