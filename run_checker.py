"""Compile an answer and run a current checker without changing the platform."""

import argparse
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PACKAGE = "crowd_checker_units"


def _node(script, payload, platform, *arguments):
    # Use the platform's pinned dependencies; this repository adds no dependencies.
    environment = {**os.environ, "NODE_PATH": str(platform / "node_modules")}
    child = subprocess.run(
        ["node", "--max-old-space-size=256", str(script), *map(str, arguments)],
        input=json.dumps(payload), text=True, capture_output=True,
        cwd=platform, env=environment, timeout=45, check=False,
    )
    if child.returncode or not child.stdout.strip():
        raise RuntimeError((child.stderr or child.stdout or "No compiler result.")[-2000:])
    return json.loads(child.stdout)


def _load_checker(relative):
    # Stable package naming allows relative imports without installing into the platform.
    if PACKAGE not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            PACKAGE, ROOT / "__init__.py", submodule_search_locations=[str(ROOT)],
        )
        package = importlib.util.module_from_spec(spec)
        sys.modules[PACKAGE] = package
        spec.loader.exec_module(package)
    return importlib.import_module(PACKAGE + "." + ".".join(Path(relative).with_suffix("").parts))


def _summarize(task_id, tests):
    # Empty or malformed rubrics must never accidentally pass a submission.
    if not tests or any(not isinstance(test.get("passed"), bool) for test in tests):
        raise ValueError("Return nonempty test units with boolean passed values.")
    if len({test["id"] for test in tests}) != len(tests):
        raise ValueError("Checker test IDs must be unique.")
    count = sum(test["passed"] for test in tests)
    return {"task_id": task_id, "passed": count == len(tests), "passed_count": count,
            "total_count": len(tests), "tests": tests}


def check_source(task_id, source, platform):
    platform = Path(platform).resolve()
    tasks = {task["id"]: task for task in json.loads((ROOT / "tasks.json").read_text())["tasks"]}
    registry = json.loads((ROOT / "registry.json").read_text())
    if task_id not in tasks or task_id not in registry:
        raise ValueError("Choose one of the six current task IDs in tasks.json.")
    task, relative = tasks[task_id], registry[task_id]
    checker_path = (ROOT / relative).resolve()
    if not checker_path.is_relative_to(ROOT) or not checker_path.is_file():
        raise ValueError("Checker registry paths must refer to files in this repository.")
    sys.path.insert(0, str(platform))
    from vega_task import SALES_DATA, evaluate_vega_runtime

    compiled = False
    runtime_cases = None
    try:
        if not isinstance(source, str) or not source.strip() or len(source) > 100000:
            raise ValueError("Supply nonempty source of at most 100,000 characters.")
        if task["dsl"] == "vegalite":
            result = evaluate_vega_runtime(source)
        else:
            script = "idyll_compile.cjs" if task["dsl"] == "idyll" else "penrose_compile.mjs"
            result = _node(platform / "scripts" / script, {"source": source}, platform)
        if not result.get("ok"):
            error = result.get("error") or {"message": "Compilation failed."}
            raise ValueError(error.get("message", str(error)))
        compiled = True
        # Units receive the same source that produced the compiled evidence. Source is
        # needed for indexed Penrose syntax and for executing live Vega interaction states.
        if task["dsl"] == "idyll":
            tests = _node(ROOT / "scripts" / "run_idyll_check.cjs",
                          {"ast": result["ast"], "data": SALES_DATA}, platform, checker_path)
        else:
            checked = _load_checker(relative).check(result, task_id, source=source, platform=platform)
            tests = checked["tests"]
            runtime_cases = checked.get("runtime_cases")
        output = _summarize(task_id, tests)
        output["error"] = None
    except (ValueError, TypeError, KeyError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        output = _summarize(task_id, [{"id": "execution", "label": "Compile and check safely",
                                     "passed": False, "message": str(error)}])
        output["error"] = {"type": type(error).__name__, "message": str(error)}
    output.update(compiled=compiled, dsl=task["dsl"], difficulty=task["difficulty"],
                  source_sha256=hashlib.sha256(source.encode()).hexdigest() if isinstance(source, str) else None,
                  checker_file=relative, checker_sha256=hashlib.sha256(checker_path.read_bytes()).hexdigest())
    if runtime_cases is not None:
        output["runtime_cases"] = runtime_cases
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--source", required=True, help="UTF-8 answer file, or - for stdin")
    parser.add_argument("--platform", type=Path, default=ROOT.parent / "crowdsource-code-platform")
    args = parser.parse_args()
    source = sys.stdin.read() if args.source == "-" else Path(args.source).read_text()
    try:
        result = check_source(args.task_id, source, args.platform)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
