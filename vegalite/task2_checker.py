"""Vega-Lite Hard — Build a Linked Sales Explorer.

Each state records one rendered chart pair at a given price and month range.
The functions follow Task Book order. The dispatcher retains CrowdCode's result order.
"""
from collections import Counter
import json
import subprocess

from vega_task import SALES_DATA
from ..shared.charts import number
from ..shared.results import make_test, summarize
from .runtime import observe


def check_compiles(result):
    """Your visualization runs without errors."""
    # Read the host's compilation and initial render outcome.
    return result.get("ok") is True


def check_scatterplot(scene):
    """A scatterplot is displayed."""
    # Accept all three point-like mark types supported by Vega-Lite.
    return any(mark in ("point", "circle", "square") for mark in scene["marks"])


def check_bars(scene):
    """A bar chart is displayed."""
    # A bar panel may be empty after filtering. Every bar it does draw must be visible.
    return "bar" in scene["marks"] and all(
        bar["width"] > 0 and bar["height"] > 0 and bar["painted"]
        for state in scene["states"] for bar in state["bars"]
    )


def check_scatter_title(scene):
    """The scatterplot has a title."""
    # Count only nonblank titles rendered inside the scatterplot panel.
    return "title" in scene["scatterTitles"]


def check_bar_title(scene):
    """The bar chart has a title."""
    # An overall dashboard heading cannot supply the bar panel's title.
    return "title" in scene["barTitles"]


def check_scatter_axes(scene):
    """Both axes of the scatterplot have titles."""
    # Look for title text attached to both of this panel's scales.
    return {"x", "y"}.issubset(scene["scatterTitles"])


def check_bar_axes(scene):
    """Both axes of the bar chart have titles."""
    # Require both rendered axis titles even if the bars are horizontal.
    return {"x", "y"}.issubset(scene["barTitles"])


def check_slider_default(slider):
    """The minimum price slider starts at $120."""
    # Read the parameter's initial value before simulating slider movement.
    return slider.get("value") == 120


def check_slider_min(slider):
    """The slider’s lowest price is $0."""
    # Check the range input's lower bound, including zero.
    minimum = slider["bind"].get("min")
    return number(minimum) and minimum == 0


def check_slider_max(slider):
    """The slider’s highest price is $250."""
    # The maximum must reach 250 even though all recorded prices are lower.
    return slider["bind"].get("max") == 250


def check_slider_step(slider):
    """The slider moves in $10 increments."""
    # Read the increment of the bound range control.
    return slider["bind"].get("step") == 10


def check_month(states):
    """The scatterplot shows the correct month for each item."""
    # Compare the plotted x value to the month in the item's ISO date (January is 1).
    return all(point.get("x") == _month(point) and number(point.get("x"))
               for state in states for point in state["points"])


def check_price(states):
    """The scatterplot shows the correct price for each item."""
    # Check each y value against the same record's sales field at every price.
    return all(point.get("y") == point.get("sales")
               for state in states for point in state["points"])


def check_category_colors(states):
    """Different product categories are shown in different colors."""
    # Each category gets one consistent color, distinct from every other visible category.
    for state in states:
        colors = {}
        for point in state["points"]:
            color = point.get("color")
            if colors.setdefault(point.get("category"), color) != color:
                return False
        if len(set(colors.values())) != len(colors):
            return False
    return True


def check_point_filter(states):
    """The scatterplot only shows items priced at or above the selected minimum."""
    # Compare the full multiset of unbrushed records, including exact price matches.
    return all(_records(state["points"]) == _records(_selected_rows(state))
               for state in states if state["range"] is None)


def check_bar_filter(states):
    """The bar chart only includes items priced at or above the selected minimum."""
    # Isolate the slider by comparing category sums before any months are selected.
    for state in _slider_only(states).values():
        expected = _expected_bars(state)
        if expected and _bars(state) != expected:
            return False
    return True


def check_brush_target(scene):
    """Dragging across the scatterplot selects a range of months."""
    # Inspect the compiled interval fields scoped to the scatterplot, not the parameter name.
    fields = scene.get("fields") or []
    if len(fields) != 1 or not scene.get("xField"):
        return False
    field = fields[0]
    return field.get("field") == scene["xField"] and field.get("channel") == "x" and field.get("type") == "R"


def check_context(states):
    """Selecting months keeps the points outside the selected range visible but faded."""
    # Compare each selection with the same slider setting, then compare the two opacity groups.
    baseline = _slider_only(states)
    for state in states:
        bounds = state["range"]
        if bounds and _records(state["points"]) != _records(baseline[state["threshold"]]["points"]):
            return False
        inside, outside = [], []
        for point in state["points"]:
            if not (point["positioned"] and point["painted"] and point["size"] > 0 and point["alpha"] > 0):
                return False
            x = point.get("x")
            if not bounds or number(x) and bounds[0] <= x <= bounds[1]:
                inside.append(point["alpha"])
            else:
                outside.append(point["alpha"])
        if inside and outside and min(inside) <= max(outside):
            return False
    return True


def check_totals(states):
    """The bar chart shows the correct total for each category within the selected months."""
    # Recompute totals after both filters. Empty selections have a separate criterion.
    for state in states:
        if state["range"]:
            expected = _expected_bars(state)
            if expected and _bars(state) != expected:
                return False
    return True


def check_tooltip(states):
    """Hovering over each bar shows the correct total."""
    # Accept formatted numbers if one tooltip value matches the bar's encoded amount.
    return all(number(bar.get("total")) and any(abs(value - bar["total"]) < 1e-6 for value in bar["tooltip"])
               for state in states for bar in state["bars"])


def check_initial_totals(states):
    """Before any months are selected, the bar chart shows totals for all months."""
    # Compare the opening chart with its unbrushed counterpart at the same slider value.
    opening = next(state for state in states if state["phase"] == "initial")
    unbrushed = _slider_only(states).get(opening["threshold"])
    return unbrushed is None or _bars(opening) == _bars(unbrushed)


def check_clear(scene):
    """Double-clicking the scatterplot clears the month selection."""
    # Vega-Lite defaults to double-click when clear is omitted. Explicit false disables it.
    return scene.get("clear", "dblclick") == "dblclick"


def check_cleared_totals(states):
    """Clearing the selection restores totals for all months that meet the minimum price."""
    # An unchanged slider error is already reported by bar-filter. Detect stale selection totals.
    cleared = next(state for state in states if state["phase"] == "cleared")
    baseline = _slider_only(states)[cleared["threshold"]]
    return _bars(cleared) == _expected_bars(cleared) or _bars(cleared) == _bars(baseline)


def check_update_points(states):
    """Changing the minimum price updates the scatterplot."""
    # At least two slider values must produce different groups of points.
    points = [_records(state["points"]) for state in _slider_only(states).values()]
    return any(group != points[0] for group in points[1:])


def check_update_bars(states):
    """Changing the minimum price updates the bar chart."""
    # Compare the categories and amounts across the unbrushed price sweep.
    bars = [_bars(state) for state in _slider_only(states).values()]
    return any(group != bars[0] for group in bars[1:])


def check_persistence(states):
    """Changing the minimum price keeps the selected months unchanged."""
    # Inspect the live selection store even when the price removes every record.
    for state in states:
        store, bounds = state["store"], state["range"]
        if bounds is None:
            if store:
                return False
        elif len(store) != 1 or store[0]["values"][0] != bounds:
            return False
    return True


def check_empty_bars(states):
    """When no items match the selected filters, no bars are displayed."""
    # Both an excessive price and an interval between months can leave no matching items.
    return all(not state["bars"] for state in states if not _selected_rows(state))


def _month(row):
    # Some aggregates discard the source date. Such a point cannot establish its month.
    digits = str(row.get("month"))[5:7]
    return int(digits) if digits.isdecimal() else None


def _slider_only(states):
    return {state["threshold"]: state for state in states
            if state["phase"] == "slider" and state["range"] is None}


def _selected_rows(state):
    bounds = state["range"]
    if state["threshold"] is None:
        return []
    return [row for row in SALES_DATA if row["sales"] >= state["threshold"]
            and (not bounds or bounds[0] <= _month(row) <= bounds[1])]


def _records(points):
    return Counter((p.get("month"), p.get("sales"), p.get("category")) for p in points)


def _bars(state):
    return Counter((bar.get("category"), bar.get("total")) for bar in state["bars"])


def _expected_bars(state):
    totals = Counter()
    for row in _selected_rows(state):
        totals[row["category"]] += row["sales"]
    return Counter(totals.items())


def _evaluate(result, scene):
    if "dataError" in scene:
        return [make_test("supplied-data", "Supplied sales dataset", False, scene["dataError"])]
    if "runtimeError" in scene:
        return [make_test("runtime", "Interactive chart execution", False, scene["runtimeError"])]

    tests = [
        make_test("compiles", "Your visualization runs without errors.", check_compiles(result), "Fix the Vega-Lite compilation error."),
        make_test("scatterplot", "A scatterplot is displayed.", check_scatterplot(scene), "Show a scatterplot of prices by month."),
        make_test("bars", "A bar chart is displayed.", check_bars(scene),
                  "Make every bar visible." if "bar" in scene["marks"] else "Show a bar chart of total sales by category."),
    ]
    if not check_scatterplot(scene) or "bar" not in scene["marks"]:
        return tests
    if len(scene["marks"]) != 2 or scene["sharedPanel"]:
        message = "Display the two charts separately." if scene.get("sharedPanel") else "Show just one scatterplot and one bar chart."
        return tests + [make_test("views", "Two charts", False, message)]

    tests.extend([
        make_test("scatter-title", "The scatterplot has a title.", check_scatter_title(scene), "Give the scatterplot a title."),
        make_test("bar-title", "The bar chart has a title.", check_bar_title(scene), "Give the bar chart a title."),
        make_test("scatter-axes", "Both axes of the scatterplot have titles.", check_scatter_axes(scene), "Give both axes of the scatterplot titles."),
        make_test("bar-axes", "Both axes of the bar chart have titles.", check_bar_axes(scene), "Give both axes of the bar chart titles."),
    ])
    if len(scene["sliders"]) != 1:
        return tests + [make_test("slider", "Minimum price slider", False, "Include one slider for the minimum price.")]
    slider = scene["sliders"][0]
    tests.extend([
        make_test("slider-default", "The minimum price slider starts at $120.", check_slider_default(slider), "Start the slider at $120."),
        make_test("slider-min", "The slider’s lowest price is $0.", check_slider_min(slider), "Set the lowest price to $0."),
        make_test("slider-max", "The slider’s highest price is $250.", check_slider_max(slider), "Set the highest price to $250."),
        make_test("slider-step", "The slider moves in $10 increments.", check_slider_step(slider), "Move the slider in $10 increments."),
        make_test("brush-target", "Dragging across the scatterplot selects a range of months.", check_brush_target(scene),
                  "Let readers drag across the scatterplot to select months only."),
    ])
    if not check_brush_target(scene):
        return tests

    states = scene["states"]
    tests.append(make_test("clear", "Double-clicking the scatterplot clears the month selection.", check_clear(scene),
                           "Clear the month selection when the reader double-clicks the scatterplot."))
    tests.extend([
        make_test("month", "The scatterplot shows the correct month for each item.", check_month(states),
                  "Use the month number for each item."),
        make_test("price", "The scatterplot shows the correct price for each item.", check_price(states),
                  "Show each item’s price from the sales data."),
        make_test("category-colors", "Different categories have different colors.", check_category_colors(states),
                  "Use a different color for each category."),
        make_test("point-filter", "The scatterplot shows items at or above the minimum price.", check_point_filter(states),
                  "Show all items priced at or above the minimum and hide those below it."),
        make_test("bar-filter", "The bars include only items at or above the minimum price.", check_bar_filter(states),
                  "Add up only items priced at or above the minimum."),
        make_test("context", "Points outside the selected months stay visible but faded.", check_context(states),
                  "Fade the points outside the selected months while keeping them visible."),
        make_test("totals", "Each bar shows the category total for the selected months.", check_totals(states),
                  "Add up sales for each category within the selected months."),
        make_test("tooltip", "Hovering over each bar shows the correct total.", check_tooltip(states),
                  "Show the current total when the reader points to a bar."),
        make_test("initial-totals", "The bars initially show totals for all months.", check_initial_totals(states),
                  "Include all months before the reader selects a range."),
        make_test("cleared-totals", "Clearing the selection restores totals for all months.", check_cleared_totals(states),
                  "After clearing, include all months that meet the minimum price."),
        make_test("update-points", "Changing the minimum price updates the scatterplot.", check_update_points(states),
                  "Update the scatterplot when the reader changes the minimum price."),
        make_test("update-bars", "Changing the minimum price updates the bars.", check_update_bars(states),
                  "Update the bars when the reader changes the minimum price."),
        make_test("persistence", "Changing the minimum price keeps the selected months.", check_persistence(states),
                  "Keep the selected months when the minimum price changes."),
        make_test("empty-bars", "No bars appear when no items match.", check_empty_bars(states),
                  "Remove the bars when no items match."),
    ])
    return tests


def check(result, task_id, *, source=None, platform=None):
    if not check_compiles(result):
        return summarize(task_id, [make_test("compiles", "Chart compiles and executes", False, "Fix the Vega-Lite compilation error.")])
    try:
        spec = json.loads(source if source is not None else result.get("source", ""))
        scene = observe(spec, platform, "hard")
        summary = summarize(task_id, _evaluate(result, scene))
        summary["runtime_cases"] = len(scene.get("states", []))
        return summary
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError, subprocess.TimeoutExpired) as error:
        return summarize(task_id, [make_test("runtime", "Interactive chart evaluation", False, str(error))])
