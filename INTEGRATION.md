# Connect the checkers to CrowdCode

[integration.py](integration.py) exposes a public adapter, also exported by `__init__.py`:

```python
check_task(task_id, result, *, source=None, platform=None)
```

It accepts the result already produced by the existing compiler and returns the frontend's existing shape:

```json
{
  "task_id": "idyll-calculator-v2",
  "passed": true,
  "passed_count": 20,
  "total_count": 20,
  "tests": [{"id": "controls", "label": "...", "passed": true, "message": "..."}],
  "error": null
}
```

The shortened `tests` array illustrates the fields. Complete solutions exercise every criterion. Incomplete programs can skip checks that depend on missing components. The adapter reuses the compilation result. Vega-Lite Hard executes the interaction checks and Penrose Hard parses the source for indexed rules.

To integrate, vendor this repository's package and its data/helpers into the platform under an importable folder such as `programming_checker_units`. At the existing dispatch point, after compilation, use:

```python
from programming_checker_units import check_task

result["check"] = check_task(task_id, result, source=source, platform=ROOT)
```

Keep the exact source used for compilation. If the host must keep the two-positional-argument call, it can retain that text as `result["source"]` instead. **Vega-Lite tasks and hard Penrose explicitly fail when the source is missing**; their provenance/source rules must not be skipped. Idyll and easy Penrose can use compiled results alone. `platform` is the CrowdCode root containing its pinned dependencies; `CROWDCODE_PLATFORM_ROOT` is the equivalent environment setting.

The host also needs to register the six current IDs from [tasks.json](tasks.json) in its language/task routing and UI task catalog. Route only those IDs to this adapter; preserve any other existing task dispatch separately. An unknown ID raises `ValueError`, while malformed submissions and compiler failures return failed frontend-compatible checks. Integration tests invoke the actual current compiler functions for all six tasks and check the return contract, missing-source failures, and compiler-error handling.

These changes prepare the repository for integration; they do not install it into the current platform or deploy it. Logic/state checks do not replace browser gesture tests or participant timing pilots. Retired KnitScript and Task 3 units are archived under [legacy/](legacy/) and are excluded from the registry.
