"""Keep each documented check easy to find from its Task Book entry."""
import ast
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


def criterion_functions(path):
    source = path.read_text()
    if path.suffix == ".py":
        return [(node.name, ast.get_docstring(node)) for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name.startswith("check_")]

    # Idyll uses one line of JSDoc immediately above each named check.
    pattern = r"^(?:/\*\* (.*?) \*/\n)?function (check[A-Z]\w*)\("
    return [(name, doc) for doc, name in re.findall(pattern, source, re.MULTILINE)]


class TaskBookTests(unittest.TestCase):
    def test_one_documented_function_per_criterion_in_book_order(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        tasks = json.loads((ROOT / "criteria.json").read_text())["tasks"]
        for task in tasks:
            path = ROOT / registry[task["task_id"]]
            with self.subTest(checker=path):
                expected = [(c["function"], c["label"]) for c in task["criteria"]]
                self.assertEqual(len({name for name, _ in expected}), len(expected))
                self.assertEqual(criterion_functions(path), expected)
