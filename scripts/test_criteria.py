"""List or run explicit pass/fail tests and verify every rubric criterion has a pair."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))


def cases_in(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from cases_in(item)
        else:
            yield item


def case_key(case):
    method = getattr(case, case._testMethodName)
    return (method.criterion_task, method.criterion_id, method.criterion_outcome)


def discover_cases():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*criteria.py")
    cases = list(cases_in(suite))
    expected = Counter((task["task_id"], criterion["id"], outcome)
                       for task in json.loads((ROOT / "criteria.json").read_text())["tasks"]
                       for criterion in task["criteria"] for outcome in ("pass", "fail"))
    actual = Counter()
    for case in cases:
        try:
            actual[case_key(case)] += 1
        except AttributeError as error:
            raise ValueError(f"Unlabelled or failed-to-import criterion test: {case.id()}") from error
    if actual != expected:
        raise ValueError(f"Criterion coverage mismatch. Missing: {list((expected - actual).elements())}; "
                         f"extra/duplicated: {list((actual - expected).elements())}")
    return sorted(cases, key=case_key)


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.outcomes = {}

    def addSuccess(self, test):
        self.outcomes[test.id()] = "passed"
        super().addSuccess(test)

    def addFailure(self, test, error):
        self.outcomes[test.id()] = "failed"
        super().addFailure(test, error)

    def addError(self, test, error):
        self.outcomes[test.id()] = "error"
        super().addError(test, error)

    def addSkip(self, test, reason):
        self.outcomes[test.id()] = "skipped"
        super().addSkip(test, reason)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List unittest IDs without running compilers")
    parser.add_argument("--task", help="Exact registry task ID")
    parser.add_argument("--criterion", help="Exact criterion ID from criteria.json")
    parser.add_argument("--outcome", choices=("pass", "fail"))
    parser.add_argument("--platform", type=Path, help="CrowdCode checkout with installed dependencies")
    parser.add_argument("--report", type=Path, help="Write machine-readable results to this file")
    args = parser.parse_args()
    if args.platform:
        os.environ["CROWDCODE_PLATFORM_ROOT"] = str(args.platform.resolve())
    try:
        all_cases = discover_cases()
    except ValueError as error:
        parser.error(str(error))
    selected = [case for case in all_cases
                if all(wanted is None or wanted == actual
                       for wanted, actual in zip((args.task, args.criterion, args.outcome), case_key(case)))]
    if not selected:
        parser.error("No matching criterion tests; use --list to see available IDs.")
    if args.list:
        for case in selected:
            print(" / ".join(case_key(case)) + "  " + case.id())
        return 0
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(unittest.TestSuite(selected))
    complete = len(selected) == len(all_cases)
    report = {
        "complete_inventory": complete,
        "criteria_count": len({case_key(case)[:2] for case in selected}),
        "tests_run": result.testsRun,
        "passed": result.wasSuccessful() and result.testsRun == len(selected) and not result.skipped,
        "cases": [{"task_id": case_key(case)[0], "criterion_id": case_key(case)[1],
                   "scenario": case_key(case)[2], "test": case.id(),
                   "status": result.outcomes.get(case.id(), "not-run")} for case in selected],
    }
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
