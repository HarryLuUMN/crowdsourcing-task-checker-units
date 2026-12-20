"""Prepare the sales data, run the charts and record the interactions for each task."""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

from vega_task import SALES_DATA
from .scene import panel_titles, read_bar, read_point, rectangle, vega_number


def supply_sales_data(node):
    """Replace each permitted file reference with the same local sales records."""
    found = False
    if isinstance(node, list):
        for child in node:
            if supply_sales_data(child):
                found = True
    elif isinstance(node, dict):
        if "datasets" in node:
            raise ValueError("Load the sales data from /sales-data.json.")
        if node.get("data") is not None:
            if node["data"] != {"url": "/sales-data.json"}:
                raise ValueError("Use /sales-data.json as the data source.")
            node["data"] = {"values": SALES_DATA}
            found = True
        for key, child in node.items():
            if key != "data" and supply_sales_data(child):
                found = True
    return found


def render(spec, platform, edits=None, store=None):
    """Ask the pinned Vega libraries to draw the chart and replay any edits."""
    root = Path(__file__).resolve().parents[1]
    if not platform:
        platform = os.environ.get("CROWDCODE_PLATFORM_ROOT") or root

    request = {
        "spec": spec,
        "platform": str(Path(platform).resolve()),
        "properties": [
            "x", "y", "width", "height", "size", "opacity", "tooltip",
            "fill", "fillOpacity", "stroke", "strokeOpacity", "strokeWidth",
        ],
        "fields": ["month", "sales", "category"],
        "channels": [],
        "store": store,
        "edits": edits,
    }
    if edits:
        request["channels"] = ["x", "y"]

    runtime_script = root / "scripts" / "vega_render.cjs"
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


def collect_charts(node, charts, parameters):
    """Find chart definitions and controls, including those inside a layout."""
    if not isinstance(node, dict):
        return
    if isinstance(node.get("params"), list):
        parameters.extend(node["params"])
    if node.get("mark"):
        charts.append(node)
    for layout in ("vconcat", "hconcat", "concat", "layer"):
        for child in node.get(layout, []):
            collect_charts(child, charts, parameters)


def find_panel(group, mark_name):
    """Find the compiled panel that owns a particular mark."""
    for mark in group.get("marks", []):
        if mark.get("name") == mark_name:
            return group
    for child in group.get("marks", []):
        panel = find_panel(child, mark_name)
        if panel is not None:
            return panel
    return None


def read_controls(scene, parameters, scatterplot, panel):
    """Record the controls and locate the selection that belongs to the x-axis."""
    sliders = []
    brush = None
    for parameter in parameters:
        binding = parameter.get("bind")
        if isinstance(binding, dict) and binding.get("input") == "range":
            sliders.append(parameter)

    for parameter in parameters:
        selection = parameter.get("select")
        if selection == "interval":
            selection = {"type": "interval"}
        if not isinstance(selection, dict) or selection.get("type") != "interval":
            continue
        if selection.get("encodings") == ["x"]:
            brush = parameter
            break
        if brush is None:
            brush = parameter

    scene["sliders"] = sliders
    if len(sliders) != 1:
        return None
    axis = scatterplot.get("encoding", {}).get("x", {})
    if "field" in axis:
        scene["xField"] = axis["field"]
    if brush is None:
        return None
    selection = brush["select"]
    if isinstance(selection, dict) and "clear" in selection:
        scene["clear"] = selection["clear"]

    # Vega records the selected fields in the panel's tuple_fields signal.
    if panel is None:
        return None
    for signal in panel.get("signals", []):
        if signal["name"] == brush["name"] + "_tuple_fields":
            scene["fields"] = signal.get("value")
            break

    # Replaying numeric month ranges only makes sense for a continuous x-axis.
    fields = scene.get("fields")
    if not fields or len(fields) != 1:
        return None
    field = fields[0]
    if field.get("channel") != "x" or field.get("type") != "R":
        return None
    if not scene.get("xField") or field.get("field") != scene["xField"]:
        return None
    return brush


def plan_interactions(slider, scatter_name, fields):
    """Pair each requested Vega snapshot with the price and months being tested."""
    edits = [{"capture": True}]
    # An omitted value leaves the slider unset. An explicit null acts like zero.
    initial = None
    if "value" in slider:
        initial = vega_number(slider["value"])
    states = [{"phase": "initial", "threshold": initial, "range": None}]

    # Test no selection, some months, all months and a gap between two months.
    for months in (None, [2, 4], [1, 6], [3.2, 3.8]):
        records = []
        if months is not None:
            records.append({"unit": scatter_name, "fields": fields, "values": [months]})
        edits.append({"records": records})
        for price in range(0, 251, 10):
            edits.append({"signal": slider["name"], "value": price, "capture": True})
            states.append({"phase": "slider", "threshold": price, "range": months})

    # Clear a nonempty selection and inspect the restored totals at $130.
    edits.append({"records": [], "signal": slider["name"], "value": 130, "capture": True})
    states.append({"phase": "cleared", "threshold": 130, "range": None})
    return edits, states


def observe_linked_charts(spec, platform):
    """Identify both panels before replaying the price slider and month selection."""
    scene = {"marks": [], "states": []}
    charts = []
    parameters = []
    collect_charts(spec, charts, parameters)
    scatterplot = None
    bar_chart = None
    for chart in charts:
        mark = chart["mark"]
        if isinstance(mark, dict):
            mark = mark.get("type")
        scene["marks"].append(mark)
        if mark in ("point", "circle", "square"):
            scatterplot = chart
        if mark == "bar":
            bar_chart = chart
    if not scatterplot or not bar_chart or len(charts) != 2:
        return scene

    # Stable names let us match the participant's charts to Vega's rendered marks.
    if not scatterplot.get("name"):
        scatterplot["name"] = "checker_monthly_scatter"
    if not bar_chart.get("name"):
        bar_chart["name"] = "checker_category_totals"
    point_name = scatterplot["name"] + "_marks"
    bar_name = bar_chart["name"] + "_marks"
    preview = render(spec, platform)
    if "runtimeError" in preview:
        return preview
    root = {"marks": preview["definitions"], "signals": preview.get("signals", [])}
    scatter_panel = find_panel(root, point_name)
    bar_panel = find_panel(root, bar_name)
    scene["sharedPanel"] = scatter_panel is bar_panel
    if scene["sharedPanel"]:
        return scene
    scene["scatterTitles"] = panel_titles(preview, scatter_panel)
    scene["barTitles"] = panel_titles(preview, bar_panel)

    brush = read_controls(scene, parameters, scatterplot, scatter_panel)
    if brush is None:
        return scene
    edits, states = plan_interactions(scene["sliders"][0], scatterplot["name"], scene["fields"])
    replay = render(spec, platform, edits, brush["name"] + "_store")
    if "runtimeError" in replay:
        return replay

    for index, state in enumerate(states):
        frame = replay["frames"][index]
        state["store"] = frame["store"]
        state["points"] = []
        state["bars"] = []
        for item in frame["marks"]:
            if item.get("name") == point_name:
                state["points"].append(read_point(item))
            if item.get("name") == bar_name:
                state["bars"].append(read_bar(item))
    scene["states"] = states
    return scene


def observe(spec, platform, mode):
    """Collect the evidence used by the Easy or Hard checker without editing the answer."""
    chart = deepcopy(spec)
    try:
        if not supply_sales_data(chart):
            return {"dataError": "Load /sales-data.json rather than precomputed chart values."}
    except ValueError as error:
        return {"dataError": str(error)}

    if mode == "easy":
        preview = render(chart, platform)
        if "runtimeError" in preview:
            return preview
        bars = []
        for item in preview["marks"]:
            if item["type"] == "rect":
                bars.append(rectangle(item))
        return {"bars": bars, "titles": panel_titles(preview)}

    scene = observe_linked_charts(chart, platform)
    return scene
