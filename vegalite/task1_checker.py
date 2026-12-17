"""Vega-Lite Easy — Category Sales Bar Chart."""
import json
import subprocess

from vega_task import SALES_DATA
from ..shared.charts import number
from ..shared.results import make_test, summarize
from .runtime import observe


def check_compiles(result):
    """Your chart runs without errors."""
    # The host records whether it could compile and run the chart.
    if result.get("ok") is not True:
        return False
    return True


def check_mark(marks):
    """Your chart uses bars to show sales."""
    # Vega draws bars as rectangles. A blank chart has no bars to compare.
    if len(marks) == 0:
        return False

    for mark in marks:
        if mark.get("type") != "rect":
            return False
    return True


def check_books_bar(values):
    """There is exactly one bar for Books."""
    # Each Books bar contributes one entry, even if its value is incorrect.
    books_bars = values["Books"]
    if len(books_bars) != 1:
        return False
    return True


def check_games_bar(values):
    """There is exactly one bar for Games."""
    # Reject a missing Games bar or separate bars for individual months.
    games_bars = values["Games"]
    if len(games_bars) != 1:
        return False
    return True


def check_music_bar(values):
    """There is exactly one bar for Music."""
    # Count only the bars assigned to Music.
    music_bars = values["Music"]
    if len(music_bars) != 1:
        return False
    return True


def check_books_total(values):
    """The Books bar shows total sales of $950."""
    # Add the six months of Books sales from the supplied data.
    expected_total = 0
    for row in SALES_DATA:
        if row["category"] == "Books":
            expected_total += row["sales"]

    # The bar count check has already confirmed there is one Books bar.
    displayed_total = values["Books"][0]
    if displayed_total != expected_total:
        return False
    return True


def check_games_total(values):
    """The Games bar shows total sales of $855."""
    # Add the six months of Games sales and compare them with the single bar.
    expected_total = 0
    for row in SALES_DATA:
        if row["category"] == "Games":
            expected_total += row["sales"]

    displayed_total = values["Games"][0]
    if displayed_total != expected_total:
        return False
    return True


def check_music_total(values):
    """The Music bar shows total sales of $700."""
    # Sum the Music records across all months before reading the bar value.
    expected_total = 0
    for row in SALES_DATA:
        if row["category"] == "Music":
            expected_total += row["sales"]

    displayed_total = values["Music"][0]
    if displayed_total != expected_total:
        return False
    return True


def check_visible_bars(bars):
    """All three bars are visible."""
    # A visible bar needs positive area and a visible fill or outline.
    if len(bars) != 3:
        return False

    for bar in bars:
        if bar["width"] <= 0:
            return False
        if bar["height"] <= 0:
            return False
        if not bar["painted"]:
            return False
    return True


def check_separate_bars(bars):
    """The bars are displayed separately so they can be easily compared."""
    # Compare each pair once. Touching edges and tiny rounding errors are OK.
    tolerance = 0.000001
    for index, first in enumerate(bars):
        first_right = first["x"] + first["width"]
        first_bottom = first["y"] + first["height"]

        for second in bars[index + 1:]:
            second_right = second["x"] + second["width"]
            second_bottom = second["y"] + second["height"]

            # A gap on either axis keeps the bars apart.
            if first_right <= second["x"] + tolerance:
                continue
            if second_right <= first["x"] + tolerance:
                continue
            if first_bottom <= second["y"] + tolerance:
                continue
            if second_bottom <= first["y"] + tolerance:
                continue
            return False
    return True


def check_chart_title(titles):
    """Your chart has a title."""
    # The rendered title list contains only nonblank text.
    if "title" not in titles:
        return False
    return True


def check_horizontal_title(titles):
    """The horizontal axis has a title."""
    # The x entry identifies the horizontal axis title.
    if "x" not in titles:
        return False
    return True


def check_vertical_title(titles):
    """The vertical axis has a title."""
    # The y entry identifies the vertical axis title.
    if "y" not in titles:
        return False
    return True


def _contains_inline_data(node):
    if isinstance(node, dict):
        if "datasets" in node:
            return True
        data = node.get("data")
        if isinstance(data, dict) and "values" in data:
            return True
        children = node.values()
    elif isinstance(node, list):
        children = node
    else:
        return False

    for child in children:
        if _contains_inline_data(child):
            return True
    return False


def _values_by_category(bars):
    values = {"Books": [], "Games": [], "Music": []}
    for bar in bars:
        channels = bar.get("channels", {})
        x = channels.get("x", channels.get("xc"))
        y = channels.get("y", channels.get("yc"))

        # A vertical bar has a category on x. A horizontal bar has it on y.
        if isinstance(x, str):
            category = x
            amount = y
        else:
            category = y
            amount = x

        if not isinstance(category, str) or category not in values:
            continue
        if number(amount):
            amount = round(amount, 6)
        else:
            amount = None
        values[category].append(amount)
    return values


def _check_rendered_chart(spec, platform, tests):
    try:
        scene = observe(spec, platform, "easy")
        if "dataError" in scene:
            tests.append(make_test("supplied-data", "Supplied sales dataset", False, scene["dataError"]))
            return

        bars = scene["bars"]
        titles = scene["titles"]
        if len(bars) >= 3:
            visible = check_visible_bars(bars)
            tests.append(make_test("visible-bars", "All three bars are visible.", visible,
                                   "Show three visible bars."))
        if len(bars) >= 2:
            separate = check_separate_bars(bars)
            tests.append(make_test("separate-bars", "The bars are displayed separately.", separate,
                                   "Place the bars apart so they do not overlap."))

        chart_title = check_chart_title(titles)
        tests.append(make_test("chart-title", "Your chart has a title.", chart_title,
                               "Give your chart a title."))
        horizontal_title = check_horizontal_title(titles)
        tests.append(make_test("x-title", "The horizontal axis has a title.", horizontal_title,
                               "Give the horizontal axis a title."))
        vertical_title = check_vertical_title(titles)
        tests.append(make_test("y-title", "The vertical axis has a title.", vertical_title,
                               "Give the vertical axis a title."))
    except (ValueError, TypeError, KeyError, OSError, subprocess.TimeoutExpired):
        tests.append(make_test("runtime", "Chart preview", False,
                               "We could not check your chart. Try running it again."))


def check(result, task_id, *, source=None, platform=None):
    if source is None:
        source = result.get("source", "")
    try:
        spec = json.loads(source)
    except (ValueError, TypeError):
        spec = None

    tests = []
    if not isinstance(spec, dict) or spec.get("data") != {"url": "/sales-data.json"} or _contains_inline_data(spec):
        tests.append(make_test("supplied-data", "Sales data", False,
                               "Load the sales data from /sales-data.json."))
        report = summarize(task_id, tests)
        return report

    compiled = check_compiles(result)
    tests.append(make_test("compiles", "Your chart runs without errors.", compiled,
                           "Fix the error shown in Console output."))
    evidence = result.get("evidence", {})
    marks = evidence.get("marks", [])
    uses_bars = check_mark(marks)
    tests.append(make_test("mark", "Your chart uses bars to show sales.", uses_bars,
                           "Show sales using bars."))

    bars = []
    for mark in marks:
        if mark.get("type") == "rect":
            bars.append(mark)
    if not bars:
        report = summarize(task_id, tests)
        return report

    values = _values_by_category(bars)
    one_books_bar = check_books_bar(values)
    tests.append(make_test("bar-books", "There is exactly one bar for Books.", one_books_bar,
                           "Show exactly one bar for Books."))
    one_games_bar = check_games_bar(values)
    tests.append(make_test("bar-games", "There is exactly one bar for Games.", one_games_bar,
                           "Show exactly one bar for Games."))
    one_music_bar = check_music_bar(values)
    tests.append(make_test("bar-music", "There is exactly one bar for Music.", one_music_bar,
                           "Show exactly one bar for Music."))

    if one_books_bar:
        books_correct = check_books_total(values)
        tests.append(make_test("total-books", "The Books bar shows total sales of $950.", books_correct,
                               "Add up sales for Books to show $950."))
    if one_games_bar:
        games_correct = check_games_total(values)
        tests.append(make_test("total-games", "The Games bar shows total sales of $855.", games_correct,
                               "Add up sales for Games to show $855."))
    if one_music_bar:
        music_correct = check_music_total(values)
        tests.append(make_test("total-music", "The Music bar shows total sales of $700.", music_correct,
                               "Add up sales for Music to show $700."))

    if compiled:
        _check_rendered_chart(spec, platform, tests)
    report = summarize(task_id, tests)
    return report
