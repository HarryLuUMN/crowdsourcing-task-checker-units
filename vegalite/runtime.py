"""Read scene and interaction evidence from the platform's pinned Vega runtime."""
import json
import os
from pathlib import Path
import subprocess

from vega_task import SALES_DATA


def observe(spec, platform, mode):
    if not platform:
        platform = os.environ.get("CROWDCODE_PLATFORM_ROOT")
    if not platform:
        platform = Path(__file__).resolve().parents[2] / "crowdsource-code-platform"

    runtime_script = Path(__file__).with_name("linked_runtime.cjs")
    request = {
        "mode": mode,
        "spec": spec,
        "data": SALES_DATA,
        "platform": str(Path(platform).resolve()),
    }
    child = subprocess.run(
        ["node", "--max-old-space-size=192", str(runtime_script)],
        input=json.dumps(request),
        text=True,
        capture_output=True,
        timeout=20,
        check=False,
    )
    if child.returncode or not child.stdout:
        raise ValueError("The chart preview stopped unexpectedly.")

    scene = json.loads(child.stdout)
    return scene
