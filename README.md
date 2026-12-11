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

Tests exercise incorrect solutions as well as reference answers. Run Python suites with:

```sh
/path/to/crowdsource-code-platform/.venv/bin/python -m unittest discover -s tests -v
```

The Idyll mutation suite is also runnable with the platform dependencies:

```sh
NODE_PATH=/path/to/crowdsource-code-platform/node_modules \
  node tests/idyll_checkers.cjs /path/to/crowdsource-code-platform
```

See each test file for its supported command. The six answers can be verified together using `scripts/verify.py` in the example-answer repository.

The resulting [six-answer validation report](https://github.com/HarryLuUMN/crowdsourcing-task-8q-example-answers/blob/main/validation-report.json) records each unit's result and hashes of the checker source used.

These are repository artifacts, not a production installation or deployment. Logic/state checks do not replace browser gesture tests or participant timing pilots. Retired KnitScript and Task 3 units are archived under [legacy/](legacy/) and are excluded from the registry.
