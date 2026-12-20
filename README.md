# CrowdCode task checkers

Check a saved Vega-Lite, Penrose or Idyll answer in VS Code. Everything runs locally. This repository includes all six checkers, the compilers, study data, examples and tests. You only need this repository.

## Set up with one prompt

Paste this into **Codex, Claude Code or Cursor** on the computer where you want to work. Use an agent that can run local commands and open desktop apps. You can start in an empty folder.

```text
Clone https://github.com/HarryLuUMN/crowdsourcing-task-checker-units.git into a new folder on my computer, follow the README’s agent setup instructions to install any missing prerequisites and verify all six checkers, then open the project and the Vega-Lite Easy example in VS Code and tell me how to check my own file.
```

Once VS Code opens, press **Cmd+Shift+B** on macOS or **Ctrl+Shift+B** on Windows or Linux and choose **Vega-Lite Easy**. The terminal should show **PASS 13/13**. If the editor asks you to trust the folder, review it before enabling workspace tasks.

## Check your own file

1. Keep the checker repository open as the VS Code workspace. Open your answer with **File → Open File** or edit one of the copies under `my-answers/`. Save the file.
2. With that answer active, use the shortcut above or choose **Terminal → Run Task → Check current answer**.
3. Pick the language and difficulty that match your answer. The checker reads the saved file, including files outside the repository. Review the feedback in the terminal, save your changes and run again.

Try removing the line `"title": "Sales by category",` from the editable Vega-Lite Easy example. Leave the two axis titles in place. The next run should show

```text
FAIL  12/13 checks passed  vega-lite-bar-v1  …
  [chart-title] Give your chart a title.
```

Undo the edit and save to get 13/13 again. A failed check returns exit code 1, which VS Code may also display. If the program cannot run, the checker may report only the error or the checks it could evaluate.

| Choose in VS Code | Editable file under `my-answers/` | Task ID for the terminal | Checker |
| --- | --- | --- | --- |
| Vega-Lite Easy | `vegalite/easy.json` | `vega-lite-bar-v1` | [13 checks](vegalite/task1_checker.py) |
| Vega-Lite Hard | `vegalite/hard.json` | `vega-lite-linked-sales-v1` | [27 checks](vegalite/task2_checker.py) |
| Penrose Easy | `penrose/easy.substance` | `penrose-nested-v1` | [9 checks](penrose/task1_checker.py) |
| Penrose Hard | `penrose/hard.substance` | `penrose-regions-v1` | [34 checks](penrose/task2_checker.py) |
| Idyll Easy | `idyll/easy.idyll` | `idyll-calculator-v2` | [20 checks](idyll/task1_checker.py) |
| Idyll Hard | `idyll/hard.idyll` | `idyll-scroll-story-v1` | [41 checks](idyll/task2_checker.py) |

See the [task descriptions](TASKS.md). Supply the same source you would paste into CrowdCode. The runner supplies the sales data and Penrose Domain and Style. No server, participant account, API key, other checkout or `.env` file is needed. Keep private work in `my-answers/` or outside the checkout. Git ignores these local copies.

## Agent setup instructions

1. Work in a fresh clone of this repository. Preserve existing files and check for Git, Python 3.10+ with `venv`, Node.js 20+ with npm, and desktop VS Code. Prefer Node.js 22. If needed, install missing tools using the OS package manager or official installer within the user's permissions. Keep working installations. Respect OS permission and workspace trust prompts.
2. Run the command below for this OS **from the repository root**. It creates `.venv`, installs the locked Node packages, runs the six original answers, creates editable copies, installs missing [VS Code extensions](.vscode/extensions.json) for Python debugging and opens the folder with `my-answers/vegalite/easy.json`. Existing answers are preserved. Expect six PASS lines with the counts in the table.
3. Verify the failure case without editing any examples. Run the command below for the **chart-title pair**. Both tests should pass because the second expects the missing title to be detected. Check that the editor launch succeeded. If the desktop is unavailable, report that step separately.
4. Tell the user the folder path, what passed, and how to run **Check current answer** on a saved file. Leave the project open. Do not edit the checkers or commit setup artifacts.

**macOS or Linux**

```sh
python3 scripts/setup.py --open-vscode
.venv/bin/python scripts/test_criteria.py --task vega-lite-bar-v1 --criterion chart-title
```

**Windows PowerShell**

```powershell
py -3 scripts/setup.py --open-vscode
.\.venv\Scripts\python.exe scripts/test_criteria.py --task vega-lite-bar-v1 --criterion chart-title
```

## Manual setup

If you prefer to set up the tools yourself, install the prerequisites above, then run

```sh
git clone https://github.com/HarryLuUMN/crowdsourcing-task-checker-units.git
cd crowdsourcing-task-checker-units
```

Run the setup command for your OS above. To skip extension installation and window launch, omit `--open-vscode` or open the folder and run **Terminal → Run Task → Set up checkers**. Internet access is needed for the initial downloads. The Python code uses the standard library. Repeating setup refreshes `node_modules/` from [package-lock.json](package-lock.json) and preserves work in `my-answers/`.

## Test and debug

- **All tests** — Choose **Terminal → Run Task → Run all checker tests**. The suite includes one passing and one failing example for each of the 144 criteria, plus regression and integration tests.
- **One Python test** — Select the workspace `.venv` with **Python: Select Interpreter**. In the Testing sidebar, click Run or Debug next to a case.
- **Your own answer** — Set a breakpoint in a Python checker, open the saved answer again, select **Python: debug current answer** under Run and Debug, and press F5.
- **Both outcomes of a criterion** — Select **Python: debug criterion pair**, choose Vega-Lite Easy, and enter `total-books`. Set a breakpoint in [check_books_total](vegalite/task1_checker.py#L58) to watch the checker add each month’s sales. Find other IDs in [criteria.json](criteria.json).
- **An Idyll check** — In [the calculator checker](idyll/task1_checker.py), put a breakpoint inside `check_total`. Choose **Python: debug criterion pair**, select **Idyll Easy** and enter `reactive-results`. Follow the selected quantity, price and total in the Variables panel. To debug your own answer instead, save the `.idyll` file, make it the active tab and use **Python: debug current answer**.

### How to read an Idyll checker

For a first run, open the checker and set a breakpoint inside `check_total` (Easy) or `check_highlight_total` (Hard). In **Run and Debug**, choose **Python: debug Idyll Easy example** or **Python: debug Idyll Hard example** and press F5. These shortcuts use your saved copies under `my-answers/idyll/`. You can keep the Python file open. Press F10 to step through the calculation.

Start with [the calculator](idyll/task1_checker.py) or [the scrolling story](idyll/task2_checker.py). Each `check_…` function starts with one sentence from the Task Book. The comments explain what to look for. The remaining lines show the checks and the feedback a participant sees. [The Python tests](tests/test_idyll_criteria.py) include a passing and failing example for each sentence.

Python chooses the slider values and scrolling sequence, interprets the displayed results and decides which checks pass. Node.js is still required to compile the article and render the requested states using Idyll expressions. You can debug all 61 grading decisions in Python.

### How to debug a Vega-Lite chart

For [Easy](vegalite/task1_checker.py), try the Books total example above. For [Hard](vegalite/task2_checker.py), set a breakpoint inside `check_tooltip`. Open `my-answers/vegalite/hard.json`, choose **Python: debug current answer**, press F5 and select **Vega-Lite Hard**. Look at the selected months, the price threshold and the amount shown on each bar.

To follow a slider change from the beginning, start in `plan_interactions` in [runtime.py](vegalite/runtime.py). Python chooses the prices and month ranges, [reads the rendered bars and points](vegalite/scene.py) and evaluates all 40 criteria. Node.js runs the bundled Vega-Lite and Vega libraries to draw the charts and replay those changes.

### How to debug a Penrose diagram

Set a breakpoint in `check_classroom_inside_grade` in [Easy](penrose/task1_checker.py) or `check_where` in [Hard](penrose/task2_checker.py). Open the matching `.substance` file under `my-answers/penrose/`, select **Python: debug current answer**, press F5 and choose the matching Penrose task.

To trace a Hard answer, step through `read_indexed_rules` in [source_evidence.py](penrose/source_evidence.py). Watch which students each rule creates and which relationships survive its `where` condition. For example, the sample rule about students outside Music Club produces two names, `p_0` and `p_3`.

Python [reads the diagram](penrose/runtime.py) and evaluates all 43 criteria. Node.js calls the Penrose library to parse and compile the program, solve the layout and render the SVG.

### Terminal commands

On Windows, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`. Quote file paths that contain spaces.

```sh
.venv/bin/python run_checker.py --task-id vega-lite-bar-v1 --source "my-answers/vegalite/easy.json" --summary
.venv/bin/python scripts/test_criteria.py --list
.venv/bin/python scripts/test_criteria.py --task penrose-regions-v1 --criterion In-p_0-A --outcome fail
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/test_criteria.py --task idyll-calculator-v2 --criterion reactive-results
.venv/bin/python -m unittest discover -s tests -p "test_idyll*.py"
```

Omit `--summary` for JSON with the individual checks, messages and hashes. Use `--source -` for standard input. Exit codes are 0 for a passing answer, 1 for a failed answer or compilation, and 2 for an invalid command or unreadable file.

### Troubleshooting

- **Python, Node or npm is missing** — Check the versions in the same terminal you use for setup. Restart VS Code after installing tools so it gets the updated PATH. On Linux, your distribution may package `venv` separately.
- **The editor did not open** — Open the cloned folder in VS Code and select `my-answers/vegalite/easy.json`. To enable automatic launch, put the VS Code `code` command on PATH and retry. Some managed machines require permission to install extensions.
- **No tasks or tests appear** — Open the repository folder, check workspace trust and select the local `.venv` interpreter. If you used an older setup, unset `CROWDCODE_PLATFORM_ROOT`, `CROWDCODE_PLATFORM` and `NODE_PATH` in the shell and remove stale overrides from your local `.env`.

## For maintainers

[registry.json](registry.json) maps each task to a checker. [criteria.json](criteria.json) lists the original Task Book wording, function names and result IDs. [The documentation test](tests/test_task_book.py) verifies the wording and order. Match results by ID. [The paired-test report](criterion-test-report.json) covers all 288 scenarios. Run `.venv/bin/python scripts/test_criteria.py --report criterion-test-report.json` to refresh it.

The standalone runtime is based on [CrowdCode a089565](https://github.com/HarryLuUMN/crowdsource-code-platform/tree/a089565441a546e80b192d58df81e57b4b57f758). Keep the three compiler scripts, the Python runtime helpers, study assets and [pinned Vega builds](static/vendor/README.md) aligned with that platform. See [integration instructions](INTEGRATION.md) for the compiled-result adapter and optional external runtime.
