"""Vega-Lite Easy — Category Sales Bar Chart."""
import json
import subprocess

from vega_task import SALES_DATA
from ..shared.charts import number
from ..shared.results import make_test, summarize
from .runtime import observe


def check_compiles(result):
    """Your chart runs without errors."""
    # The host has already compiled and executed the submitted specification.
    return result.get("ok") is True


def check_mark(marks):
    """Your chart uses bars to show sales."""
    # Vega compiles bars to rectangles. Exclude empty charts and mixed mark types.
    return bool(marks) and all(mark.get("type") == "rect" for mark in marks)


def check_books_bar(values):
    """There is exactly one bar for Books."""
    # Count Books rectangles before checking their height or width.
    return len(values["Books"]) == 1


def check_games_bar(values):
    """There is exactly one bar for Games."""
    # Count Games rectangles even if the total is incorrect.
    return len(values["Games"]) == 1


def check_music_bar(values):
    """There is exactly one bar for Music."""
    # A separate Music rectangle for each month would give a count of six.
    return len(values["Music"]) == 1


def check_books_total(values):
    """The Books bar shows total sales of $950."""
    # Sum all six Books records and compare with the encoded bar value.
    return values["Books"][0] == sum(row["sales"] for row in SALES_DATA if row["category"] == "Books")


def check_games_total(values):
    """The Games bar shows total sales of $855."""
    # Compare the Games bar with the sum of Games sales across months.
    return values["Games"][0] == sum(row["sales"] for row in SALES_DATA if row["category"] == "Games")


def check_music_total(values):
    """The Music bar shows total sales of $700."""
    # Compare the Music bar with the sum of Music sales across months.
    return values["Music"][0] == sum(row["sales"] for row in SALES_DATA if row["category"] == "Music")


def check_visible_bars(bars):
    """All three bars are visible."""
    # Each rectangle must have positive area and a visible fill or stroke.
    return len(bars) == 3 and all(
        bar["width"] > 0 and bar["height"] > 0 and bar["painted"] for bar in bars
    )


def check_separate_bars(bars):
    """The bars are displayed separately so they can be easily compared."""
    # For each pair, the rectangles must be separated on at least one axis.
    # Allow touching edges and a tiny rounding error in pixel positions.
    for index, first in enumerate(bars):
        for second in bars[index + 1:]:
            if not (first["x"] + first["width"] <= second["x"] + 1e-6
                    or second["x"] + second["width"] <= first["x"] + 1e-6
                    or first["y"] + first["height"] <= second["y"] + 1e-6
                    or second["y"] + second["height"] <= first["y"] + 1e-6):
                return False
    return True


def check_chart_title(titles):
    """Your chart has a title."""
    # The scene collector includes only titles with nonblank text.
    return "title" in titles


def check_horizontal_title(titles):
    """The horizontal axis has a title."""
    # Require a nonblank axis title attached to the rendered x scale.
    return "x" in titles


def check_vertical_title(titles):
    """The vertical axis has a title."""
    # Require a nonblank axis title attached to the rendered y scale.
    return "y" in titles


def _contains_inline_data(node):
    if isinstance(node, list):
        return any(_contains_inline_data(child) for child in node)
    if not isinstance(node, dict):
        return False
    if "datasets" in node or isinstance(node.get("data"), dict) and "values" in node["data"]:
        return True
    return any(_contains_inline_data(child) for child in node.values())


def _values_by_category(marks):
    values = {"Books": [], "Games": [], "Music": []}
    for mark in marks:
        if mark.get("type") != "rect":
            continue
        channels = mark.get("channels", {})
        x = channels.get("x", channels.get("xc"))
        y = channels.get("y", channels.get("yc"))
        # Accept either horizontal or vertical bars.
        category, value = (x, y) if isinstance(x, str) else (y, x)
        if isinstance(category, str) and category in values:
            values[category].append(round(value, 6) if number(value) else None)
    return values


def check(result, task_id, *, source=None, platform=None):
    try:
        spec = json.loads(source if source is not None else result.get("source", ""))
    except (ValueError, TypeError):
        spec = None
    if not isinstance(spec, dict) or spec.get("data") != {"url": "/sales-data.json"} or _contains_inline_data(spec):
        return summarize(task_id, [make_test("supplied-data", "Sales data", False, "Load the sales data from /sales-data.json.")])

    marks = result.get("evidence", {}).get("marks", [])
    tests = [
        make_test("compiles", "Your chart runs without errors.", check_compiles(result), "Fix the error shown in Console output."),
        make_test("mark", "Your chart uses bars to show sales.", check_mark(marks), "Show sales using bars."),
    ]
    if not any(mark.get("type") == "rect" for mark in marks):
        return summarize(task_id, tests)

    values = _values_by_category(marks)
    categories = [
        ("Books", check_books_bar, check_books_total, 950),
        ("Games", check_games_bar, check_games_total, 855),
        ("Music", check_music_bar, check_music_total, 700),
    ]
    for category, count_check, _, _ in categories:
        tests.append(make_test(f"bar-{category.lower()}", f"There is exactly one bar for {category}.",
                               count_check(values), f"Show exactly one bar for {category}."))
    for category, count_check, total_check, total in categories:
        if count_check(values):
            tests.append(make_test(f"total-{category.lower()}", f"The {category} bar shows total sales of ${total}.",
                                   total_check(values), f"Add up sales for {category} to show ${total}."))

    if result.get("ok") is True:
        try:
            scene = observe(spec, platform, "easy")
            if "dataError" in scene:
                tests.append(make_test("supplied-data", "Supplied sales dataset", False, scene["dataError"]))
                return summarize(task_id, tests)
            bars, titles = scene["bars"], scene["titles"]
            if len(bars) >= 3:
                tests.append(make_test("visible-bars", "All three bars are visible.", check_visible_bars(bars), "Show three visible bars."))
            if len(bars) >= 2:
                tests.append(make_test("separate-bars", "The bars are displayed separately.", check_separate_bars(bars), "Place the bars apart so they do not overlap."))
            tests.extend([
                make_test("chart-title", "Your chart has a title.", check_chart_title(titles), "Give your chart a title."),
                make_test("x-title", "The horizontal axis has a title.", check_horizontal_title(titles), "Give the horizontal axis a title."),
                make_test("y-title", "The vertical axis has a title.", check_vertical_title(titles), "Give the vertical axis a title."),
            ])
        except (ValueError, TypeError, KeyError, OSError, subprocess.TimeoutExpired):
            tests.append(make_test("runtime", "Chart preview", False, "We could not check your chart. Try running it again."))
    return summarize(task_id, tests)
