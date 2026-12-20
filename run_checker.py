"""Compile an answer and run a current checker without changing the platform."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

try:
    from .integration import (CHECK_ERRORS, ROOT, _failure, _load_checker, _node,
                              _platform_root, _summarize, _task_entry, check_task)
except ImportError:
    from integration import (CHECK_ERRORS, ROOT, _failure, _load_checker, _node,
                             _platform_root, _summarize, _task_entry, check_task)


def check_source(task_id, source, platform=None):
    platform = _platform_root(platform)
    task, relative, checker_path = _task_entry(task_id)
    compiled = False
    try:
        if not isinstance(source, str) or not source.strip() or len(source) > 100000:
            raise ValueError("Supply nonempty source of at most 100,000 characters.")
        if str(platform) not in sys.path:
            sys.path.insert(0, str(platform))
        if task["dsl"] == "vegalite":
            from vega_task import evaluate_vega_runtime
            result = evaluate_vega_runtime(source)
        elif task["dsl"] == "penrose":
            penrose = _load_checker("penrose/runtime.py")
            result = penrose.compile_diagram(source, platform)
        else:
            result = _node(platform / "scripts/idyll_compile.cjs", {"source": source}, platform)
        compiled = isinstance(result, dict) and result.get("ok") is True
        output = check_task(task_id, result, source=source, platform=platform)
    except CHECK_ERRORS as error:
        output = _failure(task_id, error)
    output.update(compiled=compiled, dsl=task["dsl"], difficulty=task["difficulty"],
                  source_sha256=hashlib.sha256(source.encode()).hexdigest() if isinstance(source, str) else None,
                  checker_file=relative, checker_sha256=hashlib.sha256(checker_path.read_bytes()).hexdigest())
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--source", required=True, help="UTF-8 answer file, or - for stdin")
    parser.add_argument("--platform", type=Path, help="Optional external CrowdCode runtime")
    parser.add_argument("--summary", action="store_true", help="Show the score and failed checks instead of JSON")
    args = parser.parse_args()
    try:
        if args.source == "-":
            source = sys.stdin.read()
        else:
            source = Path(args.source).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(f"Cannot read {args.source} as a UTF-8 answer file. {error}")
    try:
        result = check_source(args.task_id, source, args.platform)
    except ValueError as error:
        parser.error(str(error))
    if args.summary:
        status = "FAIL"
        if result["passed"]:
            status = "PASS"
        print(f"{status}  {result['passed_count']}/{result['total_count']} checks passed  {args.task_id}  {args.source}")
        for check in result["tests"]:
            if not check["passed"]:
                print(f"  [{check['id']}] {check['message']}")
    else:
        print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
