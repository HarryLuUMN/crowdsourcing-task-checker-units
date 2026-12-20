"""Archived four-section sales story, including the old Average section."""

from ...idyll.runtime import render_story
from ...idyll.story import Story, same_rows
from ...shared.results import make_test


CATEGORIES = ["Books", "Games", "Music"]
STAGES = ["Overview", "Focus", "Average", "Threshold"]


def is_monthly_chart(chart, panel_id):
    if panel_id not in chart["ancestors"]:
        return False
    settings = chart["props"]
    if settings.get("type") != "line":
        return False
    if settings.get("x") != "month" or settings.get("y") != "sales":
        return False
    if settings.get("color") != "category":
        return False
    return True


def check_scaffold(story):
    """Provided scroll-story scaffold"""
    # The old article supplied four numbered steps and a single pinned chart.
    if len(story.scrollers) != 1 or len(story.panels) != 1:
        return False
    if len(story.steps) != 4 or len(story.charts) != 1:
        return False
    if story.parents[story.panel_id][-1:] != [story.scroller_id]:
        return False
    for index, step in enumerate(story.steps):
        if story.parents[step["id"]][-1:] != [story.scroller_id]:
            return False
        number = step.get("properties", {}).get("index", {}).get("value")
        if number != index or isinstance(number, bool):
            return False

    if len(story.selectors) != 1 or len(story.sliders) != 1:
        return False
    selector = story.selectors[0]
    slider = story.sliders[0]
    for control in (selector, slider):
        if story.panel_id not in control["ancestors"]:
            return False
        if control["props"].get("disabled"):
            return False
    options = []
    for item in selector["props"]["options"]:
        if isinstance(item, str):
            options.append(item)
        else:
            options.append(item["value"])
    if options != CATEGORIES or selector["props"].get("value") != "Books":
        return False
    settings = slider["props"]
    if settings.get("min") != 0 or settings.get("max") != 500:
        return False
    if settings.get("step") != 10 or settings.get("value") != 150:
        return False

    # The scroll position and both controls need three separate variables.
    names = [story.stage_variable, story.category_variable, story.target_variable]
    if None in names or len(set(names)) != 3:
        return False
    start = story.variables[story.stage_variable].get("value")
    if start != 0 or isinstance(start, bool):
        return False
    for item in story.initial["visible"]:
        if item["name"] == "chart" and is_monthly_chart(item, story.panel_id):
            return True
    return False


def check_stage_display(story, shown, stage):
    """Reactive stage name in the pinned region"""
    # A single label in the pinned panel must track the scroll variable.
    labels = []
    for item in shown["visible"]:
        if item["name"] == "display" and item["props"].get("role") == "stage":
            labels.append(item)
    if len(labels) != 1:
        return False
    label = labels[0]
    if label["rendered"] != STAGES[stage]:
        return False
    if story.panel_id not in label["ancestors"]:
        return False
    if story.stage_variable not in label["dependencies"].get("value", []):
        return False
    return True


def check_overview(chart, data):
    """Overview: all sales records"""
    # The starting view shows every sale without singling out a category or month.
    settings = chart["props"]
    if not same_rows(settings.get("data", []), data):
        return False
    if settings.get("focus", "") != "":
        return False
    if settings.get("reference", []) or settings.get("highlight", []):
        return False
    return True


def check_focus(chart, data, category):
    """Focus: selected category with all records"""
    # Keep other categories on the chart while focusing the chosen one.
    settings = chart["props"]
    if not same_rows(settings.get("data", []), data):
        return False
    if settings.get("focus") != category:
        return False
    if settings.get("reference", []) or settings.get("highlight", []):
        return False
    return True


def check_average(chart, data, category):
    """Average: selected category and monthly means"""
    # The line uses just the chosen category. Each average uses every category.
    settings = chart["props"]
    if settings.get("focus", "") not in ("", category):
        return False
    if settings.get("highlight", []):
        return False
    if "sales" not in chart["dependencies"].get("reference", []):
        return False
    selected = []
    sales_by_month = {}
    for row in data:
        if row["category"] == category:
            selected.append(row)
        month = row["month"]
        if month not in sales_by_month:
            sales_by_month[month] = []
        sales_by_month[month].append(row["sales"])
    if not same_rows(settings.get("data", []), selected):
        return False

    reference = settings.get("reference", [])
    if len(reference) != len(sales_by_month):
        return False
    for month, amounts in sales_by_month.items():
        total = 0
        for amount in amounts:
            total += amount
        average = total / len(amounts)
        matches = 0
        for point in reference:
            if point["month"] == month and abs(point["sales"] - average) < 0.000001:
                matches += 1
        if matches != 1:
            return False
    return True


def check_threshold(chart, data, category, threshold):
    """Threshold: selected category and strict-threshold highlights"""
    # A sale exactly at the threshold belongs on the line but gets no highlight.
    settings = chart["props"]
    if settings.get("focus", "") not in ("", category):
        return False
    if settings.get("reference", []):
        return False
    selected = []
    highlighted = []
    for row in data:
        if row["category"] != category:
            continue
        selected.append(row)
        if row["sales"] > threshold:
            highlighted.append(row)
    if not same_rows(settings.get("data", []), selected):
        return False
    if "highlight" not in settings or not same_rows(settings["highlight"], highlighted):
        return False
    return True


def current_chart(story, shown, category, threshold):
    # Check that scrolling did not reset or hide the controls.
    charts = []
    controls = []
    for item in shown["visible"]:
        if item["name"] == "chart":
            charts.append(item)
        if item["name"] in ("select", "range"):
            controls.append(item)
    if len(charts) != 1 or len(controls) != 2:
        return None
    values = {}
    for item in controls:
        if item["props"].get("disabled"):
            return None
        values[item["name"]] = item["props"].get("value")
    if values.get("select") != category or values.get("range") != threshold:
        return None

    chart = charts[0]
    if not is_monthly_chart(chart, story.panel_id):
        return None
    if "sales" not in chart["dependencies"].get("data", []):
        return None
    return chart


def check(ast, data, platform=None):
    story = Story(ast, platform, data)
    scaffold = check_scaffold(story)
    tests = [make_test(
        "scaffold", "Provided scroll-story scaffold", scaffold,
        "Retain the supplied enabled category Select (Books, Games, Music; initially Books), "
        "threshold Range (0–500, step 10; initially 150), and Scroller bound to a distinct variable "
        "initially 0. Keep four direct Step sections indexed 0–3 and one direct Pinned region "
        "containing the controls and line Chart (month, sales, category).",
    )]
    if not scaffold:
        return tests

    thresholds = [0, 150, 500]
    for row in data:
        sale = row["sales"]
        for value in (sale - 1, sale, sale + 1):
            if 0 <= value <= 500 and value not in thresholds:
                thresholds.append(value)

    labels_correct = True
    passed = [True, True, True, True]
    hints = [
        "Overview must show all sales records without category focus, a reference line, or highlights.",
        "Focus must keep all sales records visible and focus the currently selected category, without a reference line or highlights.",
        "Average must show only the selected category and a monthly reference mean computed across all categories, with no highlights.",
        "Threshold must show only the selected category and highlight exactly its records with sales strictly greater than the threshold, with no reference line.",
    ]
    # Follow the original route in both directions, keeping the same control values.
    for stage in (0, 1, 2, 3, 2, 1, 0):
        choices = []
        for category in CATEGORIES:
            for threshold in thresholds:
                choices.append({
                    story.category_variable: category,
                    story.target_variable: threshold,
                    story.stage_variable: stage,
                })
        try:
            states = render_story(ast, choices, platform, data)
        except ValueError as error:
            labels_correct = False
            passed[stage] = False
            hints[stage] = str(error)
            continue
        for choice, shown in zip(choices, states):
            category = choice[story.category_variable]
            threshold = choice[story.target_variable]
            if not check_stage_display(story, shown, stage):
                labels_correct = False
            chart = current_chart(story, shown, category, threshold)
            if chart is None:
                passed[stage] = False
                continue
            if stage == 0:
                correct = check_overview(chart, data)
            elif stage == 1:
                correct = check_focus(chart, data, category)
            elif stage == 2:
                correct = check_average(chart, data, category)
            else:
                correct = check_threshold(chart, data, category, threshold)
            if not correct:
                passed[stage] = False

    tests.append(make_test(
        "stage-display", "Reactive stage name in the pinned region", labels_correct,
        'Bind the pinned Display role:"stage" to the current step: Overview, Focus, Average, Threshold '
        'for steps 0, 1, 2, 3, including when scrolling back.',
    ))
    tests.append(make_test("overview", "Overview: all sales records", passed[0], hints[0]))
    tests.append(make_test("focus", "Focus: selected category with all records", passed[1], hints[1]))
    tests.append(make_test("average", "Average: selected category and monthly means", passed[2], hints[2]))
    tests.append(make_test("threshold", "Threshold: selected category and strict-threshold highlights", passed[3], hints[3]))
    return tests
