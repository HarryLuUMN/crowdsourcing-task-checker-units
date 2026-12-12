# Current six-task programming checker units

These checkers implement the current task book for **Vega-Lite, Penrose, and Idyll**, with one easy and one hard task each. Each active checker includes comments explaining its requirements, evidence, boundary cases, and limitations.

| DSL | Task 1 / easy | Task 2 / hard |
| --- | --- | --- |
| Vega-Lite | [Category totals](vegalite/task1_checker.py) | [Linked sales explorer](vegalite/task2_checker.py) |
| Penrose | [Nested sets](penrose/task1_checker.py) | [Indexed region diagram](penrose/task2_checker.py) |
| Idyll | [Quantity and price calculator](idyll/task1_checker.cjs) | [Three-stage scroll story](idyll/task2_checker.cjs) |

[registry.json](registry.json) contains only the six current task IDs. [tasks.json](tasks.json) supplies their titles and difficulty; [TASKS.md](TASKS.md) records the descriptions and concept coverage. Matching complete answers are in the [example-answer repository](https://github.com/HarryLuUMN/crowdsourcing-task-8q-example-answers).

## Run a checker

Use an existing [CrowdCode checkout](https://github.com/HarryLuUMN/crowdsource-code-platform) with its pinned Python/Node dependencies installed. Nothing is copied into that checkout.

```sh
/path/to/crowdsource-code-platform/.venv/bin/python run_checker.py \
  --task-id idyll-scroll-story-v1 \
  --source /path/to/crowdsourcing-task-8q-example-answers/idyll/hard.idyll \
  --platform /path/to/crowdsource-code-platform
```

Source may also be passed through stdin with `--source -`. The runner returns JSON with `compiled`, `passed`, `passed_count`, `total_count`, individual `tests`, and source/checker hashes. Its exit status is 0 only when compilation and every unit pass.

The runner calls the platform’s compiler, then the checker in this repository. Python task modules expose `check(result, task_id, source=..., platform=...)`; Idyll modules expose `check(ast, data)`. The runner sets `NODE_PATH` to the platform’s installed modules for the Idyll model.

## What is checked

Vega-Lite units check compiled marks and execute the actual parameter/selection behavior across threshold and brush states. Penrose units combine typed objects, explicit relationships, real geometry, labels, and indexed-source requirements. Idyll units interpret the compiled AST with bounded expression models and sweep the specified controls and narrative stages. Participant JavaScript is not evaluated with `eval`.

## One passing and failing test per criterion

[criteria.json](criteria.json) lists the 70 normal, passable criteria. Each has exactly two explicit, independently selectable test methods: a valid task scenario and a scenario that fails that named criterion. A failing scenario is a **successful unit test when the checker rejects it**.

| DSL | Easy criteria | Hard criteria | Dedicated tests |
| --- | ---: | ---: | ---: |
| Vega-Lite | 6 | 11 | 34 |
| Penrose | 8 | 32 | 80 |
| Idyll | 5 | 8 | 26 |
| Total | 19 | 51 | 140 |

The inputs are complete local answers in [tests/fixtures](tests/fixtures), using the actual task data. The example-answer checkout is not needed to run any test here. Fatal compiler/runner error guards are covered separately; an error-only guard is not counted as a passable rubric criterion.

- [Vega-Lite tests](tests/test_vega_criteria.py) compile and run real charts, for example summing Books/Games/Music sales versus taking their means. Brush persistence uses real Vega selection-store snapshots and the same production criterion function.
- [Penrose tests](tests/test_penrose_criteria.py) compile genuine diagrams once, then copy their evidence for small isolated cases such as moving `p_0` outside A. Source requirements also pass the real Substance parser.
- [Idyll tests](tests/idyll_criteria.cjs) compile complete article source, changing one feature such as multiplication to addition or `>` to `>=`. [Python entries](tests/test_idyll_criteria.py) invoke each exact native case, so every case appears in Python Test Explorer.

Every case asserts that its **specific criterion exists** and has the expected boolean result. None relies only on the overall task result. Some criteria overlap, so a negative scenario can also fail other criteria.

From this repository's root, choose the Python interpreter from your existing platform checkout:

```sh
export CROWDCODE_PLATFORM_ROOT=/path/to/crowdsource-code-platform
export NODE_PATH="$CROWDCODE_PLATFORM_ROOT/node_modules"
# Use that checkout's .venv/bin/python in place of python below.
python scripts/test_criteria.py --report criterion-test-report.json
python scripts/test_criteria.py --list
python scripts/test_criteria.py --task vega-lite-bar-v1 --criterion titles
python scripts/test_criteria.py --task penrose-regions-v1 --criterion In-p_0-A --outcome fail
```

The runner verifies the complete inventory even when selecting one case: every listed criterion must have exactly one pass and one fail method, without duplicates or extra criteria. [The checked-in report](criterion-test-report.json) records the result of all 140 cases. Integration tests compare the inventory against the IDs returned by all six real answers, preventing stale coverage declarations.

## Run and step through tests in VSCode

1. Open **this repository folder**. Install/use the Python and Python Debugger extensions, then select the existing platform's `.venv/bin/python` interpreter.
2. Copy [.env.example](.env.example) to `.env` and set both paths to your platform checkout and its `node_modules` folder. If the platform is the sibling `crowdsource-code-platform`, Python tests also work with the default path.
3. Open **Testing**. Every Python criterion case is a normal test method: select its Run or Debug button and set breakpoints in the test or Python checker. No test-generation framework or additional package is required.
4. To debug a whole pass/fail pair, choose **Python: debug criterion pair** in Run and Debug, then enter a task and criterion ID from `criteria.json`.
5. To step into the actual Idyll JavaScript checker, choose **Node: debug one Idyll criterion scenario**. Use an anchored name such as `^hard/chart-stages/fail$`; set a breakpoint in [the native test](tests/idyll_criteria.cjs), [scenario helper](tests/idyll_criteria_support.cjs), or checker. Python debugging stops in the Python bridge; the Node launch follows the JavaScript child process.

The native Node case can also run directly:

```sh
node --test --test-name-pattern '^hard/chart-stages/fail$' tests/idyll_criteria.cjs
```

## Regression and integration checks

Run all Python criterion, regression, and adapter suites with:

```sh
/path/to/crowdsource-code-platform/.venv/bin/python -m unittest discover -s tests -v
```

The Idyll mutation suite is also runnable with the platform dependencies:

```sh
NODE_PATH=/path/to/crowdsource-code-platform/node_modules \
  node tests/idyll_checkers.cjs /path/to/crowdsource-code-platform
```

See each test file for its supported command. The six answers can also be verified together using `scripts/verify.py` in the example-answer repository.

The resulting [six-answer validation report](https://github.com/HarryLuUMN/crowdsourcing-task-8q-example-answers/blob/main/validation-report.json) records each unit's result and hashes of the checker source used.

## Connect the checkers to CrowdCode

[integration.py](integration.py) exposes a public adapter, also exported by `__init__.py`:

```python
check_task(task_id, result, *, source=None, platform=None)
```

It accepts the result already produced by the existing compiler and returns the frontend's existing shape:

```json
{
  "task_id": "idyll-calculator-v2",
  "passed": true,
  "passed_count": 5,
  "total_count": 5,
  "tests": [{"id": "controls", "label": "...", "passed": true, "message": "..."}],
  "error": null
}
```

The shortened `tests` array above illustrates the fields; real results include every criterion. The adapter does not recompile the complete source. Vega hard still executes its interaction checks; Penrose hard still parses source to verify indexed rules.

To integrate, vendor this repository's package and its data/helpers into the platform under an importable folder such as `programming_checker_units`. At the existing dispatch point, after compilation, use:

```python
from programming_checker_units import check_task

result["check"] = check_task(task_id, result, source=source, platform=ROOT)
```

Keep the exact source used for compilation. If the host must keep the two-positional-argument call, it can retain that text as `result["source"]` instead. **Vega-Lite tasks and hard Penrose explicitly fail when the source is missing**; their provenance/source rules must not be skipped. Idyll and easy Penrose can use compiled results alone. `platform` is the CrowdCode root containing its pinned dependencies; `CROWDCODE_PLATFORM_ROOT` is the equivalent environment setting.

The host also needs to register the six current IDs from [tasks.json](tasks.json) in its language/task routing and UI task catalog. Route only those IDs to this adapter; preserve any other existing task dispatch separately. An unknown ID raises `ValueError`, while malformed submissions and compiler failures return failed frontend-compatible checks. Integration tests invoke the actual current compiler functions for all six tasks and check the return contract, missing-source failures, and compiler-error handling.

These changes prepare the repository for integration; they do not install it into the current platform or deploy it. Logic/state checks do not replace browser gesture tests or participant timing pilots. Retired KnitScript and Task 3 units are archived under [legacy/](legacy/) and are excluded from the registry.
