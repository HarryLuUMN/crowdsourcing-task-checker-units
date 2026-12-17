"""Check the school, clubs and students in Task 2 against the drawing and original source."""
import json
from pathlib import Path
import subprocess

from ..shared.results import make_test, summarize
from .evidence import Diagram, predicate_set, valid_evidence


CIRCLES = ("U", "A", "B", "C")
CLUBS = {"A": "Art Club", "B": "Music Club", "C": "Science Club"}
MEMBERSHIP = {"p_0": {"A"}, "p_1": {"A", "B"}, "p_2": {"B", "C"}, "p_3": {"C"}}
CLUB_RELATIONS = [
    ("Subset", "A", "U"), ("Subset", "B", "U"), ("Subset", "C", "U"),
    ("Intersecting", "A", "B"), ("Intersecting", "B", "C"), ("Disjoint", "A", "C"),
]
MEMBERSHIP_FACTS = {
    ("In" if club in groups else "NotIn", (point, club))
    for point, groups in MEMBERSHIP.items() for club in CLUBS
}
MEMBERSHIP_FACTS.update(("In", (point, "U")) for point in MEMBERSHIP)


def check_compiled(result):
    """Your diagram runs without errors."""
    # Require successful compilation and readable objects, labels, shapes and relationships.
    passed = isinstance(result, dict) and result.get("ok") is True and valid_evidence(result.get("evidence"))
    return make_test("compiled", "Your diagram runs without errors.",
                     passed, "Fix the error and run your diagram again.")


def check_school_circle(diagram):
    """A circle represents the school (U)."""
    # Look for a Set named U with a matching shape in the drawing.
    passed = diagram.has_object("U", "Set")
    return make_test("circle-U", "A circle represents the school (U).",
                     passed, "Create a set named U for the school.")


def check_art_circle(diagram):
    """A circle represents the Art Club (A)."""
    # Look for a Set named A with a matching shape in the drawing.
    passed = diagram.has_object("A", "Set")
    return make_test("circle-A", "A circle represents the Art Club (A).",
                     passed, "Create a set named A for the Art Club.")


def check_music_circle(diagram):
    """A circle represents the Music Club (B)."""
    # Look for a Set named B with a matching shape in the drawing.
    passed = diagram.has_object("B", "Set")
    return make_test("circle-B", "A circle represents the Music Club (B).",
                     passed, "Create a set named B for the Music Club.")


def check_science_circle(diagram):
    """A circle represents the Science Club (C)."""
    # Look for a Set named C with a matching shape in the drawing.
    passed = diagram.has_object("C", "Set")
    return make_test("circle-C", "A circle represents the Science Club (C).",
                     passed, "Create a set named C for the Science Club.")


def check_students(diagram):
    """Four dots represent the four students."""
    # Each of the four student IDs must have a Point declaration and a drawn dot.
    passed = all(diagram.has_object(point, "Point") for point in MEMBERSHIP)
    return make_test("students", "Four dots represent the four students.",
                     passed, "Draw a dot for each student from p_0 through p_3.")


def check_circle_labels(diagram, circles):
    """Each circle has a visible label."""
    # Look for missing, blank or non-text labels on the circles that were drawn.
    missing = [name for name in circles if not isinstance(diagram.labels.get(name), str)
               or not diagram.labels[name].strip()]
    return make_test("circle-labels", "Each circle has a visible label.",
                     not missing, f"Add a visible label for {', '.join(missing)}.")


def check_student_labels(diagram, students):
    """Each student has a visible label."""
    # Look for missing, blank or non-text labels on the students that were drawn.
    missing = [name for name in students if not isinstance(diagram.labels.get(name), str)
               or not diagram.labels[name].strip()]
    return make_test("student-labels", "Each student has a visible label.",
                     not missing, f"Add a visible label for {', '.join(missing)}.")


def check_art_inside_school(diagram):
    """The Art Club circle is completely inside the school circle."""
    # Require Subset(A, U) and check that the whole club circle fits inside U.
    passed = diagram.states_and_draws("Subset", "A", "U")
    return make_test("Subset-A-U", "The Art Club circle is completely inside the school circle.",
                     passed, "Place the Art Club circle completely inside the school circle.")


def check_music_inside_school(diagram):
    """The Music Club circle is completely inside the school circle."""
    # Require Subset(B, U) and check that the whole club circle fits inside U.
    passed = diagram.states_and_draws("Subset", "B", "U")
    return make_test("Subset-B-U", "The Music Club circle is completely inside the school circle.",
                     passed, "Place the Music Club circle completely inside the school circle.")


def check_science_inside_school(diagram):
    """The Science Club circle is completely inside the school circle."""
    # Require Subset(C, U) and check that the whole club circle fits inside U.
    passed = diagram.states_and_draws("Subset", "C", "U")
    return make_test("Subset-C-U", "The Science Club circle is completely inside the school circle.",
                     passed, "Place the Science Club circle completely inside the school circle.")


def check_art_overlaps_music(diagram):
    """The Art and Music circles partially overlap."""
    # Accept either order of Intersecting(A, B) and require crossing circle edges.
    passed = diagram.states_and_draws("Intersecting", "A", "B")
    return make_test("Intersecting-A-B", "The Art Club and Music Club circles partially overlap.",
                     passed, "Make the Art Club and Music Club circles overlap without either enclosing the other.")


def check_music_overlaps_science(diagram):
    """The Music and Science circles partially overlap."""
    # Accept either order of Intersecting(B, C) and require crossing circle edges.
    passed = diagram.states_and_draws("Intersecting", "B", "C")
    return make_test("Intersecting-B-C", "The Music Club and Science Club circles partially overlap.",
                     passed, "Make the Music Club and Science Club circles overlap without either enclosing the other.")


def check_art_separate_from_science(diagram):
    """The Art and Science circles do not overlap."""
    # Accept either order of Disjoint(A, C) and require the circles to be separate.
    passed = diagram.states_and_draws("Disjoint", "A", "C")
    return make_test("Disjoint-A-C", "The Art Club and Science Club circles do not overlap.",
                     passed, "Keep the Art Club and Science Club circles separate.")


def check_no_nesting(diagram, clubs):
    """No club circle is completely inside another club circle."""
    # Test both containment directions for each drawn pair, independent of their declarations.
    nested = any(diagram.draws("Subset", a, b) for a in clubs for b in clubs if a != b)
    return make_test("no-nesting", "No club circle is completely inside another club circle.",
                     not nested, "Move the club circles so none completely surrounds another.")


def check_students_in_school(diagram, students):
    """All four students are inside the school circle."""
    # Each drawn student needs an explicit In statement and a dot fully inside U.
    outside = [point for point in sorted(students) if not diagram.states_and_draws("In", point, "U")]
    return make_test("students-in-school", "All four students are inside the school circle.",
                     not outside, f"Place {', '.join(outside)} inside the school circle.")


def check_p_0_inside_art(diagram):
    """Student p_0 is inside the Art circle."""
    # The center distance plus p_0's radius must fit within A's radius.
    passed = diagram.draws("In", "p_0", "A")
    return make_test("In-p_0-A", "Student p_0 is inside the Art Club circle.",
                     passed, "Place p_0 inside the Art Club circle.")


def check_p_0_outside_music(diagram):
    """Student p_0 is outside the Music circle."""
    # Compare the distance between p_0 and B with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_0", "B")
    return make_test("NotIn-p_0-B", "Student p_0 is outside the Music Club circle.",
                     passed, "Place p_0 outside the Music Club circle.")


def check_p_0_outside_science(diagram):
    """Student p_0 is outside the Science circle."""
    # Compare the distance between p_0 and C with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_0", "C")
    return make_test("NotIn-p_0-C", "Student p_0 is outside the Science Club circle.",
                     passed, "Place p_0 outside the Science Club circle.")


def check_p_1_inside_art(diagram):
    """Student p_1 is inside the Art circle."""
    # The center distance plus p_1's radius must fit within A's radius.
    passed = diagram.draws("In", "p_1", "A")
    return make_test("In-p_1-A", "Student p_1 is inside the Art Club circle.",
                     passed, "Place p_1 inside the Art Club circle.")


def check_p_1_inside_music(diagram):
    """Student p_1 is inside the Music circle."""
    # The center distance plus p_1's radius must fit within B's radius.
    passed = diagram.draws("In", "p_1", "B")
    return make_test("In-p_1-B", "Student p_1 is inside the Music Club circle.",
                     passed, "Place p_1 inside the Music Club circle.")


def check_p_1_outside_science(diagram):
    """Student p_1 is outside the Science circle."""
    # Compare the distance between p_1 and C with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_1", "C")
    return make_test("NotIn-p_1-C", "Student p_1 is outside the Science Club circle.",
                     passed, "Place p_1 outside the Science Club circle.")


def check_p_2_outside_art(diagram):
    """Student p_2 is outside the Art circle."""
    # Compare the distance between p_2 and A with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_2", "A")
    return make_test("NotIn-p_2-A", "Student p_2 is outside the Art Club circle.",
                     passed, "Place p_2 outside the Art Club circle.")


def check_p_2_inside_music(diagram):
    """Student p_2 is inside the Music circle."""
    # The center distance plus p_2's radius must fit within B's radius.
    passed = diagram.draws("In", "p_2", "B")
    return make_test("In-p_2-B", "Student p_2 is inside the Music Club circle.",
                     passed, "Place p_2 inside the Music Club circle.")


def check_p_2_inside_science(diagram):
    """Student p_2 is inside the Science circle."""
    # The center distance plus p_2's radius must fit within C's radius.
    passed = diagram.draws("In", "p_2", "C")
    return make_test("In-p_2-C", "Student p_2 is inside the Science Club circle.",
                     passed, "Place p_2 inside the Science Club circle.")


def check_p_3_outside_art(diagram):
    """Student p_3 is outside the Art circle."""
    # Compare the distance between p_3 and A with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_3", "A")
    return make_test("NotIn-p_3-A", "Student p_3 is outside the Art Club circle.",
                     passed, "Place p_3 outside the Art Club circle.")


def check_p_3_outside_music(diagram):
    """Student p_3 is outside the Music circle."""
    # Compare the distance between p_3 and B with the sum of their radii to rule out overlap.
    passed = diagram.draws("NotIn", "p_3", "B")
    return make_test("NotIn-p_3-B", "Student p_3 is outside the Music Club circle.",
                     passed, "Place p_3 outside the Music Club circle.")


def check_p_3_inside_science(diagram):
    """Student p_3 is inside the Science circle."""
    # The center distance plus p_3's radius must fit within C's radius.
    passed = diagram.draws("In", "p_3", "C")
    return make_test("In-p_3-C", "Student p_3 is inside the Science Club circle.",
                     passed, "Place p_3 inside the Science Club circle.")


def check_membership_in(diagram, students, clubs):
    """Your program explicitly states which clubs each student belongs to."""
    # Compare expanded In statements with the expected memberships for existing students and clubs.
    missing = [
        f"{student} inside the {CLUBS[club]} circle"
        for student in students for club in clubs
        if club in MEMBERSHIP[student] and ("In", (student, club)) not in diagram.predicates
    ]
    return make_test("membership-in", "Your program states which clubs each student belongs to.",
                     not missing, f"Include statements placing {', '.join(missing)}.")


def check_membership_out(diagram, students, clubs):
    """Your program explicitly states which clubs each student does not belong to."""
    # For every club a student does not attend, look for an explicit NotIn statement.
    missing = [
        f"{student} outside the {CLUBS[club]} circle"
        for student in students for club in clubs
        if club not in MEMBERSHIP[student] and ("NotIn", (student, club)) not in diagram.predicates
    ]
    return make_test("membership-out", "Your program states which clubs each student does not belong to.",
                     not missing, f"Include statements placing {', '.join(missing)}.")


def check_consistent_relations(diagram):
    """Your program contains no conflicting statements about club memberships."""
    # Either order describes the same overlap or separation. Reject extra membership
    # statements and any other extra relationship contradicted by the drawing.
    expected = MEMBERSHIP_FACTS | {(name, (a, b)) for name, a, b in CLUB_RELATIONS}
    consistent = True
    for name, (a, b) in diagram.predicates:
        if name in {"Disjoint", "Intersecting"}:
            a, b = sorted((a, b))
        if (name, (a, b)) in expected:
            continue
        if name in {"In", "NotIn"} or not diagram.draws(name, a, b):
            consistent = False
            break
    return make_test("consistent-relations", "Your program contains no conflicting statements about club memberships.",
                     consistent, "Remove statements that conflict with the club or student memberships.")


def check_indexed_points(indexed):
    """You use indexed statements to create the four students."""
    # Collect the points actually generated by the indexed declarations and require all four IDs.
    points = {name for rule in indexed if rule.get("objectType") == "Point" for name in rule["names"]}
    return make_test("indexed-points", "You use indexed statements to create the four students.",
                     points == MEMBERSHIP.keys(), "Use indexed statements to create p_0 through p_3.")


def check_indexed_relations(indexed):
    """You use indexed statements to describe repeated membership patterns."""
    # A single indexed rule must expand to at least two distinct required student relationships.
    repeated = any(
        rule["type"] == "ApplyPredicate" and len(predicate_set(rule["predicates"]) & MEMBERSHIP_FACTS) >= 2
        for rule in indexed
    )
    return make_test("indexed-relations", "You use indexed statements to describe repeated membership patterns.",
                     repeated, "Use an indexed statement to describe more than one membership.")


def check_where(indexed):
    """You use at least one `where` condition to select the intended students."""
    # A where clause must produce a student declaration or an expected membership.
    # Empty ranges, comments and unrelated club relationships cannot satisfy it.
    selected = any(
        rule["hasWhere"] and (set(rule["names"]) & MEMBERSHIP.keys()
                              or predicate_set(rule["predicates"]) & MEMBERSHIP_FACTS)
        for rule in indexed
    )
    return make_test("where", "You use a where condition to select the intended students.",
                     selected, "Use a where condition in an indexed statement that selects students for the diagram.")


def _source_evidence(source, platform):
    # Source is data for the trusted compiler, never executable JavaScript.
    # These bounds also contain attempted enormous index expansions.
    if not isinstance(source, str) or not source.strip() or len(source) > 100000:
        return {"ok": False, "error": "Provide the compiled Substance source."}
    root = Path(platform).resolve() if platform else Path(__file__).resolve().parents[2] / "crowdsource-code-platform"
    try:
        completed = subprocess.run(
            ["node", "--max-old-space-size=128", str(Path(__file__).with_name("source_evidence.mjs"))],
            input=json.dumps({"source": source, "platform": str(root)}),
            text=True, capture_output=True, timeout=10, check=False,
        )
        if completed.returncode or len(completed.stdout) > 4000000:
            return {"ok": False, "error": "The bounded Substance parser could not finish."}
        return json.loads(completed.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {"ok": False, "error": "The bounded Substance parser could not finish."}


def check(result, task_id, *, source=None, platform=None):
    tests = [check_compiled(result)]
    if not tests[0]["passed"]:
        return summarize(task_id, tests)

    diagram = Diagram(result["evidence"])
    tests.extend([
        check_school_circle(diagram),
        check_art_circle(diagram),
        check_music_circle(diagram),
        check_science_circle(diagram),
        check_students(diagram),
    ])

    # Missing objects already have their own feedback. Skip only the checks that need them.
    circles = [name for name in CIRCLES if diagram.has_object(name, "Set")]
    clubs = [name for name in CLUBS if name in circles]
    students = [name for name in MEMBERSHIP if diagram.has_object(name, "Point")]
    if circles:
        tests.append(check_circle_labels(diagram, circles))
    if students:
        tests.append(check_student_labels(diagram, students))

    for first, second, criterion in [
        ("A", "U", check_art_inside_school),
        ("B", "U", check_music_inside_school),
        ("C", "U", check_science_inside_school),
        ("A", "B", check_art_overlaps_music),
        ("B", "C", check_music_overlaps_science),
        ("A", "C", check_art_separate_from_science),
    ]:
        if first in circles and second in circles:
            tests.append(criterion(diagram))

    if len(clubs) >= 2:
        tests.append(check_no_nesting(diagram, clubs))
    if "U" in circles and students:
        tests.append(check_students_in_school(diagram, students))

    for student, club, criterion in [
        ("p_0", "A", check_p_0_inside_art),
        ("p_0", "B", check_p_0_outside_music),
        ("p_0", "C", check_p_0_outside_science),
        ("p_1", "A", check_p_1_inside_art),
        ("p_1", "B", check_p_1_inside_music),
        ("p_1", "C", check_p_1_outside_science),
        ("p_2", "A", check_p_2_outside_art),
        ("p_2", "B", check_p_2_inside_music),
        ("p_2", "C", check_p_2_inside_science),
        ("p_3", "A", check_p_3_outside_art),
        ("p_3", "B", check_p_3_outside_music),
        ("p_3", "C", check_p_3_inside_science),
    ]:
        if student in students and club in clubs:
            tests.append(criterion(diagram))
    if clubs and students:
        tests.append(check_membership_in(diagram, students, clubs))
        tests.append(check_membership_out(diagram, students, clubs))

    if diagram.objects.keys() - set(CIRCLES) - MEMBERSHIP.keys():
        tests.append(make_test("object-set", "Only the requested circles and dots appear.", False,
                               "Keep only the school, the three clubs, and the four students."))
    if not students:
        return summarize(task_id, tests)

    tests.append(check_consistent_relations(diagram))
    parsed = _source_evidence(source, platform)
    if (parsed.get("ok") is not True or parsed.get("objects") != diagram.objects
            or predicate_set(parsed.get("predicates")) != diagram.predicates):
        tests.append(make_test("source-evidence", "Your program matches the diagram.", False,
                               "Run the current program again before submitting."))
    else:
        indexed = parsed["indexed"]
        tests.extend([check_indexed_points(indexed), check_indexed_relations(indexed), check_where(indexed)])
    return summarize(task_id, tests)
