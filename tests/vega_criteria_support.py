"""Local fixtures and real-runtime execution for explicit Vega criterion tests."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "vegalite"
PLATFORM = Path(os.environ.get("CROWDCODE_PLATFORM_ROOT",
                               os.environ.get("CROWDCODE_PLATFORM", ROOT.parent / "crowdsource-code-platform"))).resolve()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PLATFORM))
from run_checker import _load_checker
from vega_task import evaluate_vega_runtime


def fixture(difficulty):
    """Return a fresh mutable copy of a source file stored in this repository."""
    return json.loads((FIXTURES / f"{difficulty}.json").read_text())


def evaluate(specification, difficulty):
    """Call the individual unit even when compilation fails, to inspect compiles."""
    source = json.dumps(specification)
    result = evaluate_vega_runtime(source)
    task_id = "vega-lite-bar-v1" if difficulty == "easy" else "vega-lite-linked-sales-v1"
    relative = f"vegalite/task{1 if difficulty == 'easy' else 2}_checker.py"
    return _load_checker(relative).check(result, task_id, source=source, platform=PLATFORM)


def linked_states():
    """Collect editable snapshots for transition failures that require a stale view."""
    checker = _load_checker("vegalite/task2_checker.py")
    return checker, checker.observe(fixture("hard"), PLATFORM, "hard")["states"]
