# Current six-task programming checker units

Each of the six tasks has one checker file. Inside each file, the criterion functions follow the order in the Task Book. Each Python docstring or JavaScript JSDoc comment quotes one complete criterion. The comment inside the function explains what evidence it checks.

| DSL | Task 1 / easy | Task 2 / hard |
| --- | --- | --- |
| Vega-Lite | [Category totals](vegalite/task1_checker.py) | [Linked sales explorer](vegalite/task2_checker.py) |
| Penrose | [Nested sets](penrose/task1_checker.py) | [Indexed region diagram](penrose/task2_checker.py) |
| Idyll | [Quantity and price calculator](idyll/task1_checker.cjs) | [Three-stage scroll story](idyll/task2_checker.cjs) |

## Find a check

1. Open the checker above and search for a sentence from the Task Book. For example, search for “The Books bar shows total sales of $950.” in Vega-Lite Easy.
2. Read `check_books_total` to see how the checker sums all six months and compares that sum with the bar value. The task calls it only when the chart has exactly one Books bar.
3. Look up `check_books_total` in [criteria.json](criteria.json) to find the result ID `total-books`. Run the passing and failing examples together with `python scripts/test_criteria.py --task vega-lite-bar-v1 --criterion total-books`.

[registry.json](registry.json) maps each task ID to its checker. [criteria.json](criteria.json) maps the original Task Book wording to each function and result ID. Repeated sentences in the Idyll story have different functions for Overview, Focus and Threshold. The platform can use shorter feedback labels and a different display order. Match results by ID. [The documentation test](tests/test_task_book.py) checks function names, wording and order against this index.

The [task overview](TASKS.md) gives background on the exercises. [Example answers](https://github.com/HarryLuUMN/crowdsourcing-task-8q-example-answers) are also available separately.

## Run a checker

Use an existing [CrowdCode checkout](https://github.com/HarryLuUMN/crowdsource-coding-platform) with its pinned Python/Node dependencies installed. Nothing is copied into that checkout.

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

[criteria.json](criteria.json) lists 144 Task Book criteria. Each has two independently selectable tests. One uses a valid example and the other violates the named criterion. A failing scenario is a **successful unit test when the checker rejects it**.

| DSL | Easy criteria | Hard criteria | Dedicated tests |
| --- | ---: | ---: | ---: |
| Vega-Lite | 13 | 27 | 80 |
| Penrose | 9 | 34 | 86 |
| Idyll | 20 | 41 | 122 |
| Total | 42 | 102 | 288 |

The inputs are complete local answers in [tests/fixtures](tests/fixtures), using the actual task data. The example-answer checkout is not needed to run any test here. Fatal compiler/runner error guards are covered separately; an error-only guard is not counted as a passable rubric criterion.

- [Vega-Lite tests](tests/test_vega_criteria.py) compile and run real charts, for example summing Books/Games/Music sales versus taking their means. For a lost month selection, a test changes one saved chart state and calls the same function the checker uses.
- [Penrose tests](tests/test_penrose_criteria.py) compile genuine diagrams once, then copy their evidence for small isolated cases such as moving `p_0` outside A. Source requirements also pass the real Substance parser.
- [Idyll tests](tests/idyll_criteria.cjs) compile complete article source, changing one feature by doubling the total or replacing `>` with `>=`. [Python entries](tests/test_idyll_criteria.py) invoke each exact native case, so every case appears in Python Test Explorer.

Every test checks the result for its **specific criterion**. Some criteria overlap, so one example can fail more than one check.

Run these commands from the checker repository with the Python interpreter from your platform checkout.

```sh
export CROWDCODE_PLATFORM_ROOT=/path/to/crowdsource-code-platform
export NODE_PATH="$CROWDCODE_PLATFORM_ROOT/node_modules"
# Use that checkout's .venv/bin/python in place of python below.
python scripts/test_criteria.py --report criterion-test-report.json
python scripts/test_criteria.py --list
python scripts/test_criteria.py --task vega-lite-bar-v1 --criterion chart-title
python scripts/test_criteria.py --task penrose-regions-v1 --criterion In-p_0-A --outcome fail
```

Even when you run one case, the runner checks that every criterion has exactly one passing and one failing example. [The checked-in report](criterion-test-report.json) records the result of all 288 cases. Integration tests compare the inventory against the IDs returned by all six real answers, preventing stale coverage declarations.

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

The [criterion report](criterion-test-report.json) covers the checkers in this repository. Use the checker hashes when comparing runs from different releases.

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
