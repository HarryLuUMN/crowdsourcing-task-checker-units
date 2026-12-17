"""Fixed sales data and compiler for the current Vega-Lite tasks."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SALES_DATA = [
    {"month": f"2025-{month:02d}-01", "category": category, "sales": values[month - 1]}
    for category, values in [
        ("Books", [120, 145, 130, 170, 185, 200]),
        ("Games", [90, 110, 150, 140, 175, 190]),
        ("Music", [100, 95, 115, 125, 120, 145]),
    ]
    for month in range(1, 7)
]


def evaluate_vega_runtime(source):
    """Compile general study charts without imposing the legacy task rubric."""
    try:
        spec = json.loads(source)
        if not isinstance(spec, dict):
            raise ValueError("The specification must be a JSON object.")

        def normalize(node):
            if isinstance(node, list):
                for child in node:
                    normalize(child)
            elif isinstance(node, dict):
                if "url" in node:
                    if node == {"url": "/sales-data.json"}:
                        node.clear()
                        node["values"] = SALES_DATA
                    else:
                        raise ValueError("External resources are disabled. Use /sales-data.json or inline data.")
                for value in node.values():
                    normalize(value)

        normalize(spec)
        completed = subprocess.run(
            ["node", "--max-old-space-size=128", str(ROOT / "scripts/vega_compile.cjs")],
            input=json.dumps({"spec": spec}), text=True, capture_output=True, timeout=10, check=False,
        )
        output = json.loads(completed.stdout)
        if completed.returncode or not output.get("ok"):
            raise ValueError(output.get("error", "Vega-Lite compilation failed."))
        return {"ok": True, "spec": spec, "error": None, "evidence": output.get("evidence", {}), "stdout": "Vega-Lite compiled and evaluated."}
    except (ValueError, TypeError, AttributeError, OSError, subprocess.TimeoutExpired) as error:
        return {"ok": False, "spec": None, "error": {"type": type(error).__name__, "message": str(error)}}
