"""Exercise setup without launching another editor or installing packages."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import setup


class WorkspaceTests(unittest.TestCase):
    def test_setup_and_editor_use_the_same_six_task_ids(self):
        tasks = json.loads((ROOT / "criteria.json").read_text(encoding="utf-8"))["tasks"]
        ids = [task["task_id"] for task in tasks]
        self.assertEqual(len(ids), 6)
        for filename in ("tasks.json", "launch.json"):
            config = json.loads((ROOT / ".vscode" / filename).read_text(encoding="utf-8"))
            picker = next(item for item in config["inputs"] if item["id"] == "taskId")
            self.assertCountEqual([option["value"] for option in picker["options"]], ids)

    def test_opening_the_editor_preserves_installed_extensions(self):
        with (
            patch.object(setup, "find_code", return_value="code"),
            patch.object(subprocess, "check_output", return_value="ms-python.python"),
            patch.object(subprocess, "run") as command,
            patch("builtins.print"),
        ):
            setup.open_editor()
        self.assertEqual(command.call_count, 2)
        command.assert_any_call(["code", "--install-extension", "ms-python.debugpy"], check=True)
        command.assert_called_with(["code", "--new-window", str(ROOT),
                                    str(ROOT / "my-answers/vegalite/easy.json")], check=True)

    def test_setup_preserves_existing_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            destination = root / "my-answers/vegalite/easy.json"
            destination.parent.mkdir(parents=True)
            destination.write_text("my unfinished answer")
            catalog = {"tasks": [{"dsl": "vegalite", "difficulty": "easy",
                                  "task_id": "vega-lite-bar-v1", "criteria": [{}]}]}
            (root / "criteria.json").write_text(json.dumps(catalog))
            success = subprocess.CompletedProcess([], 0, '{"compiled": true, "passed_count": 1, "total_count": 1}')
            with (
                patch.object(setup, "ROOT", root),
                patch.object(subprocess, "run", return_value=success),
                patch("builtins.print"),
            ):
                setup.verify()
            self.assertEqual(destination.read_text(), "my unfinished answer")
