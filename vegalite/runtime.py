"""Read scene and interaction evidence from the platform's pinned Vega runtime."""
import json
import os
from pathlib import Path
import subprocess

from vega_task import SALES_DATA


def observe(spec, platform, mode):
    root = platform or os.environ.get("CROWDCODE_PLATFORM_ROOT") or Path(__file__).resolve().parents[2] / "crowdsource-code-platform"
    child = subprocess.run(
        ["node", "--max-old-space-size=192", str(Path(__file__).with_name("linked_runtime.cjs"))],
        input=json.dumps({"mode": mode, "spec": spec, "data": SALES_DATA, "platform": str(Path(root).resolve())}),
        text=True, capture_output=True, timeout=20, check=False,
    )
    if child.returncode or not child.stdout:
        raise ValueError("The chart preview stopped unexpectedly.")
    return json.loads(child.stdout)
