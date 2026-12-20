"""Archived temperature converter and Low/Medium/High exercises."""

import re

from ...idyll.runtime import render_calculator
from ...shared.results import make_test


def check_control(ast, task, initial):
    """Input control and range"""
    # Match each control to the variable it writes to, then inspect its bounds.
    variables = set()
    components = {}
    pending = [ast]
    while pending:
        node = pending.pop()
        pending.extend(node.get("children", []))
        if node["type"] == "var":
            variables.add(node["properties"]["name"]["value"])
        if node["type"] == "component":
            components[node["id"]] = node

    candidates = []
    for control in initial["controls"]:
        component = components[control["id"]]
        binding = component.get("properties", {}).get("value", {})
        if binding.get("type") != "variable":
            continue
        if binding["value"] not in variables:
            continue
        if control.get("disabled"):
            continue
        if task != "idyll-converter-v1" and component["name"].lower() != "range":
            continue
        try:
            if float(control.get("step", 1)) != 1:
                continue
            if float(control.get("min")) != 0:
                continue
            if float(control.get("max")) != 100:
                continue
        except (TypeError, ValueError):
            continue
        candidates.append((control["id"], binding["value"]))
    return candidates


def check_output(task, states, control_id, variable):
    """Reactive output across the input range"""
    # Try every input from 0 to 100. A fixed number in the article cannot pass.
    for value, state in enumerate(states):
        visible = False
        for control in state["controls"]:
            if control["id"] == control_id and control["visible"]:
                visible = True
        if not visible:
            return False

        if task == "idyll-converter-v1":
            expected = value * 9 / 5 + 32
        else:
            expected = value
            if value < 30:
                label = "Low"
            elif value < 70:
                label = "Medium"
            else:
                label = "High"
            labels = re.findall(r"\b(Low|Medium|High)\b", state["text"])
            if labels != [label]:
                return False

        found = False
        for display in state["displays"]:
            if variable not in display["direct_reads"]:
                continue
            number = display["value"]
            if number is not None and abs(number - expected) < 0.011:
                found = True
                break
        if not found:
            return False
    return True


def check(ast, task, platform=None):
    initial = render_calculator(ast, [{}], platform)[0]
    candidates = check_control(ast, task, initial)
    hint = "Bind a control to a declared variable with the requested minimum and maximum."
    control = make_test("control", "Input control and range", len(candidates) > 0, hint)
    # Archived reports kept this hint even for a valid control.
    control["message"] = hint

    passed = False
    detail = "Display the required reactive result for every input value."
    for control_id, variable in candidates:
        choices = []
        for value in range(101):
            choices.append({variable: value})
        try:
            states = render_calculator(ast, choices, platform)
            if check_output(task, states, control_id, variable):
                passed = True
                break
        except ValueError as error:
            detail = str(error)

    output = make_test("reactive-output", "Reactive output across the input range", passed, detail)
    if passed:
        output["message"] = "Required output verified at every integer input in the specified range."
    return [control, output]
