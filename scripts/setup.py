"""Prepare this checkout for VS Code and verify all six local checkers."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv


ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
EXTENSIONS = {"vegalite": ".json", "penrose": ".substance", "idyll": ".idyll"}


def install():
    if sys.version_info < (3, 10):
        sys.exit("Install Python 3.10 or newer and run this script again.")
    node = shutil.which("node")
    npm = shutil.which("npm")
    if not node or not npm:
        sys.exit("Install Node.js 22 with npm, restart the terminal, and run setup again.")
    version = subprocess.check_output([node, "-p", "process.versions.node"], text=True).strip()
    if int(version.split(".")[0]) < 20:
        sys.exit(f"Found Node.js {version}. Use Node.js 20 or newer.")

    print(f"Python {sys.version.split()[0]} and Node.js {version}", flush=True)
    if not PYTHON.is_file():
        # All Python code uses the standard library. No pip downloads are needed.
        venv.create(ENV, with_pip=False)
    version_check = subprocess.run([str(PYTHON), "-c", "import sys; sys.exit(sys.version_info < (3, 10))"])
    if version_check.returncode:
        sys.exit("This .venv uses an older Python. Move it aside and rerun setup with Python 3.10+.")
    subprocess.run([npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefer-offline"],
                   cwd=ROOT, check=True)


def verify():
    catalog = json.loads((ROOT / "criteria.json").read_text(encoding="utf-8"))
    for task in catalog["tasks"]:
        dsl = task["dsl"]
        filename = task["difficulty"] + EXTENSIONS[dsl]
        fixture = ROOT / "tests" / "fixtures" / dsl / filename
        # Always verify the original, even if a researcher edited their local copy.
        command = [str(PYTHON), str(ROOT / "run_checker.py"), "--platform", str(ROOT),
                   "--task-id", task["task_id"], "--source", str(fixture)]
        output = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, text=True)
        if output.returncode:
            sys.exit(f"Could not verify {filename} for {dsl}.\n{output.stdout}")
        result = json.loads(output.stdout)
        expected = len(task["criteria"])
        if not result["compiled"] or result["passed_count"] != expected or result["total_count"] != expected:
            sys.exit(f"Expected {expected} passing checks for {fixture}.\n{output.stdout}")
        print(f"PASS  {expected}/{expected}  {task['task_id']}", flush=True)

        destination = ROOT / "my-answers" / dsl / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            shutil.copyfile(fixture, destination)

    print("Ready. Open an answer in my-answers/ and run 'Check current answer' in VS Code.")


def find_code():
    command = shutil.which("code")
    if command:
        return command
    if sys.platform == "darwin":
        # Finder installations often have no shell command. Check the signature
        # before running a copy discovered outside Applications.
        folders = [Path("/Applications"), Path.home() / "Applications", Path.home() / "Downloads"]
        for folder in folders:
            app = folder / "Visual Studio Code.app"
            cli = app / "Contents/Resources/app/bin/code"
            if not cli.is_file():
                continue
            signature = ('identifier "com.microsoft.VSCode" and anchor apple generic '
                         'and certificate leaf[subject.OU] = "UBF8T346G9"')
            if subprocess.run(["/usr/bin/codesign", "--verify", "-R=" + signature, app]).returncode == 0:
                return str(cli)
    if os.name == "nt":
        for key, suffix in [("LOCALAPPDATA", "Programs/Microsoft VS Code"), ("ProgramFiles", "Microsoft VS Code")]:
            if key in os.environ:
                cli = Path(os.environ[key]) / suffix / "bin/code.cmd"
                if cli.is_file():
                    return str(cli)
    sys.exit("Checks passed. Install VS Code or add its code command to PATH, then retry --open-vscode.")


def open_editor():
    code = find_code()
    config = ROOT / ".vscode" / "extensions.json"
    extensions = json.loads(config.read_text(encoding="utf-8"))["recommendations"]
    installed = subprocess.check_output([code, "--list-extensions"], text=True).splitlines()
    for extension in extensions:
        if extension not in installed:
            subprocess.run([code, "--install-extension", extension], check=True)
    example = ROOT / "my-answers/vegalite/easy.json"
    subprocess.run([code, "--new-window", str(ROOT), str(example)], check=True)
    print(f"Requested a new VS Code window for {ROOT} with {example.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open-vscode", action="store_true",
                        help="Install missing recommended extensions and open the workspace with an editable example")
    args = parser.parse_args()
    try:
        install()
        verify()
        if args.open_vscode:
            open_editor()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Setup failed. {error}")
