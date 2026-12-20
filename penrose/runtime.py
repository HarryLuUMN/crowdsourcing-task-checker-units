"""Run Penrose and turn its compiler output into the data used by both checkers."""

import json
from pathlib import Path
import subprocess

from .source_evidence import read_indexed_rules, read_objects, read_predicates


ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "scripts" / "penrose_core.cjs"


def run_compiler(source, platform, *, draw):
    """Ask Penrose for the source statements or for the finished drawing."""
    root = Path(platform or ROOT).resolve()
    request = {
        "source": source,
        "domain": (root / "static/penrose-domain.dsl").read_text(encoding="utf-8"),
    }
    memory_mb = 128
    timeout = 10
    if draw:
        # Use the study's fixed layout so the same answer produces the same diagram.
        request["style"] = (root / "static/penrose-style.sty").read_text(encoding="utf-8")
        request["variation"] = "autodsl-eval-v1"
        request["layoutMillis"] = 12000
        request["maxRounds"] = 1000
        memory_mb = 256
        timeout = 25

    child = subprocess.run(
        ["node", f"--max-old-space-size={memory_mb}", str(BRIDGE)],
        input=json.dumps(request), cwd=root, text=True, capture_output=True,
        timeout=timeout, check=False,
    )
    if child.returncode or not child.stdout:
        raise RuntimeError("The Penrose compiler stopped unexpectedly. Check its dependencies.")
    if not draw and len(child.stdout) > 4_000_000:
        raise ValueError("The bounded Substance parser could not finish.")
    output = json.loads(child.stdout)
    output["stderr"] = child.stderr[-8000:]
    return output


def inspect_source(source, platform=None):
    """Read indexed rules independently of the diagram supplied by the host."""
    if not isinstance(source, str) or not source.strip() or len(source) > 100000:
        return {"ok": False, "error": "Provide the compiled Substance source."}

    try:
        output = run_compiler(source, platform, draw=False)
        if "error" in output:
            return {"ok": False, "error": output["error"]["message"]}
        statements = output["statements"]
        return {
            "ok": True,
            "objects": read_objects(output["objects"]),
            "predicates": read_predicates(statements),
            "indexed": read_indexed_rules(output["original"], statements),
        }
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired):
        return {"ok": False, "error": "The bounded Substance parser could not finish."}


def read_circles(shapes):
    """Keep each circle's owner, center and radius. Labels are separate shapes."""
    circles = {}
    for shape in shapes:
        if shape["shapeType"] != "Circle":
            continue
        owner = shape["path"]["access"]["parent"]["substanceObject"]["name"]
        center = []
        for coordinate in shape["center"]["contents"]:
            if isinstance(coordinate, dict):
                coordinate = coordinate["val"]
            center.append(coordinate)
        radius = shape["r"]["contents"]
        if isinstance(radius, dict):
            radius = radius["val"]
        circles[owner] = {"type": "Circle", "center": center, "radius": radius}
    return circles


def compile_diagram(source, platform=None):
    """Build the same diagram result that the CrowdCode checker receives."""
    if not isinstance(source, str) or not source.strip():
        message = "Write a Penrose Substance program before running."
        return {"ok": False, "error": {"type": "SourceError", "message": message}}

    output = run_compiler(source, platform, draw=True)
    if "error" in output:
        error = output["error"]
        if error["type"] == "OptimizationTimeout":
            error["message"] = ("The diagram layout did not converge within the execution limit. "
                                "Check for conflicting relationships.")
        return {"ok": False, "error": error, "stderr": output["stderr"]}

    labels = {}
    for name, label in output["labels"].items():
        labels[name] = label["value"]
    evidence = {
        "objects": read_objects(output["objects"]),
        "labels": labels,
        "predicates": read_predicates(output["statements"]),
        "shapes": read_circles(output["shapes"]),
    }
    return {
        "ok": True, "error": None, "evidence": evidence, "svg": output["svg"],
        "stdout": "Penrose Substance compiled and diagram layout completed.",
        "stderr": output["stderr"],
    }
