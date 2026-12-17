"""Check the classroom, grade and school circles in Task 1."""
from ..shared.results import make_test, summarize
from .evidence import Diagram, valid_evidence


def check_compiled(result):
    """Your diagram runs without errors."""
    # Require successful compilation and readable objects, labels, shapes and relationships.
    passed = isinstance(result, dict) and result.get("ok") is True and valid_evidence(result.get("evidence"))
    return make_test("compiled", "Your diagram runs without errors.",
                     passed, "Fix the error and run your diagram again.")


def check_classroom_circle(diagram):
    """A circle represents the classroom (A)."""
    # Look for a Set named A with a matching shape in the drawing.
    passed = diagram.has_object("A", "Set")
    return make_test("circle-A", "A circle represents the classroom (A).",
                     passed, "Create a set named A for the classroom.")


def check_grade_circle(diagram):
    """A circle represents the grade (B)."""
    # Look for a Set named B with a matching shape in the drawing.
    passed = diagram.has_object("B", "Set")
    return make_test("circle-B", "A circle represents the grade (B).",
                     passed, "Create a set named B for the grade.")


def check_school_circle(diagram):
    """A circle represents the school (C)."""
    # Look for a Set named C with a matching shape in the drawing.
    passed = diagram.has_object("C", "Set")
    return make_test("circle-C", "A circle represents the school (C).",
                     passed, "Create a set named C for the school.")


def check_classroom_label(diagram):
    """The classroom circle is labeled A."""
    # Ignore surrounding spaces but require the exact uppercase letter A.
    label = diagram.labels.get("A")
    passed = isinstance(label, str) and label.strip() == "A"
    return make_test("label-A", "The classroom circle is labeled A.",
                     passed, "Label the classroom circle A.")


def check_grade_label(diagram):
    """The grade circle is labeled B."""
    # Ignore surrounding spaces but require the exact uppercase letter B.
    label = diagram.labels.get("B")
    passed = isinstance(label, str) and label.strip() == "B"
    return make_test("label-B", "The grade circle is labeled B.",
                     passed, "Label the grade circle B.")


def check_school_label(diagram):
    """The school circle is labeled C."""
    # Ignore surrounding spaces but require the exact uppercase letter C.
    label = diagram.labels.get("C")
    passed = isinstance(label, str) and label.strip() == "C"
    return make_test("label-C", "The school circle is labeled C.",
                     passed, "Label the school circle C.")


def check_classroom_inside_grade(diagram):
    """The classroom circle (A) is completely inside the grade circle (B)."""
    # Require Subset(A, B). The center distance plus A's radius must fit within B's radius.
    passed = diagram.states_and_draws("Subset", "A", "B")
    return make_test("Subset-A-B", "The classroom circle (A) is completely inside the grade circle (B).",
                     passed, "Place circle A completely inside circle B.")


def check_grade_inside_school(diagram):
    """The grade circle (B) is completely inside the school circle (C)."""
    # Require Subset(B, C). The center distance plus B's radius must fit within C's radius.
    passed = diagram.states_and_draws("Subset", "B", "C")
    return make_test("Subset-B-C", "The grade circle (B) is completely inside the school circle (C).",
                     passed, "Place circle B completely inside circle C.")


def check(result, task_id, *, source=None, platform=None):
    tests = [check_compiled(result)]
    if not tests[0]["passed"]:
        return summarize(task_id, tests)

    diagram = Diagram(result["evidence"])
    classroom = check_classroom_circle(diagram)
    grade = check_grade_circle(diagram)
    school = check_school_circle(diagram)
    tests.extend([classroom, grade, school])

    # Only assess labels and relationships for circles the participant drew.
    if classroom["passed"]:
        tests.append(check_classroom_label(diagram))
    if grade["passed"]:
        tests.append(check_grade_label(diagram))
    if school["passed"]:
        tests.append(check_school_label(diagram))
    if classroom["passed"] and grade["passed"]:
        tests.append(check_classroom_inside_grade(diagram))
    if grade["passed"] and school["passed"]:
        tests.append(check_grade_inside_school(diagram))

    if diagram.objects.keys() - {"A", "B", "C"}:
        tests.append(make_test("object-set", "Only the three requested groups appear.", False,
                               "Keep just the classroom, grade, and school circles."))
    required = {("Subset", ("A", "B")), ("Subset", ("B", "C"))}
    if any(not diagram.draws(name, a, b) for name, (a, b) in diagram.predicates - required):
        tests.append(make_test("consistent-relations", "The circles fit together as described.", False,
                               "Remove any statements that conflict with the classroom, grade, and school arrangement."))
    return summarize(task_id, tests)
