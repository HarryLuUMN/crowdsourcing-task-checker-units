"""Bounded subprocess runners for Idyll and Penrose source."""

import json
import subprocess
import time
from http import HTTPStatus
from pathlib import Path

if __package__:
    from .penrose.runtime import compile_diagram
    from .vega_task import SALES_DATA
else:
    from penrose.runtime import compile_diagram
    from vega_task import SALES_DATA

ROOT = Path(__file__).resolve().parent


def evaluate_runtime(source, task_id):
    started = time.monotonic()
    status = HTTPStatus.OK
    try:
        if task_id == "penrose-playground-v1":
            result = compile_diagram(source, ROOT)
            stderr = result.get("stderr", "")
        elif task_id == "idyll-playground-v1":
            completed = subprocess.run(
                ["node", "--max-old-space-size=256", str(ROOT / "scripts/idyll_compile.cjs")],
                input=json.dumps({"source": source}), text=True, capture_output=True,
                cwd=ROOT, timeout=25, check=False,
            )
            if completed.returncode:
                raise RuntimeError("The language runner stopped unexpectedly. Check that its dependencies are installed.")
            result = json.loads(completed.stdout)
            stderr = completed.stderr[-8000:]
        else:
            raise ValueError("Unknown language runtime.")
        if not isinstance(result, dict) or not isinstance(result.get("ok"), bool):
            raise ValueError("The language runner returned an invalid response.")
        result["stderr"] = stderr
        result["exit_code"] = 0
    except subprocess.TimeoutExpired:
        status = HTTPStatus.REQUEST_TIMEOUT
        result = {"ok": False, "error": {"type": "Timeout", "message": "Execution exceeded 25 seconds."}}
    except (OSError, ValueError, RuntimeError) as error:
        status = HTTPStatus.INTERNAL_SERVER_ERROR
        result = {"ok": False, "error": {"type": "RunnerError", "message": str(error)}}
    if task_id == "idyll-playground-v1" and result.get("ok"):
        result["datasets"] = {"sales": SALES_DATA}
    result["duration_ms"] = round((time.monotonic() - started) * 1000)
    result["check"] = {"task_id": task_id, "passed": False, "passed_count": 0, "total_count": 0, "tests": []}
    return status, result
