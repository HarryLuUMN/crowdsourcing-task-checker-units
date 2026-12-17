"""Check the school, clubs and students in Task 2 against the drawing and original source."""
import json
from pathlib import Path
import subprocess

from ..shared.results import make_test, summarize
from .evidence import Diagram, TOLERANCE, predicate_set, valid_evidence


CIRCLES = ("U", "A", "B", "C")
CLUBS = {"A": "Art Club", "B": "Music Club", "C": "Science Club"}
MEMBERSHIP = {"p_0": {"A"}, "p_1": {"A", "B"}, "p_2": {"B", "C"}, "p_3": {"C"}}
CLUB_RELATIONS = [
    ("Subset", "A", "U"), ("Subset", "B", "U"), ("Subset", "C", "U"),
    ("Intersecting", "A", "B"), ("Intersecting", "B", "C"), ("Disjoint", "A", "C"),
]
MEMBERSHIP_FACTS = set()
for student, clubs in MEMBERSHIP.items():
    MEMBERSHIP_FACTS.add(("In", (student, "U")))
    for club in CLUBS:
        if club in clubs:
            MEMBERSHIP_FACTS.add(("In", (student, club)))
        else:
            MEMBERSHIP_FACTS.add(("NotIn", (student, club)))


def check_compiled(result):
    """Your diagram runs without errors."""
    # Require successful compilation and readable objects, labels, shapes and relationships.
    passed = False
    if isinstance(result, dict) and result.get("ok") is True:
        evidence = result.get("evidence")
        if valid_evidence(evidence):
            passed = True

    feedback = make_test(
        "compiled",
        "Your diagram runs without errors.",
        passed,
        "Fix the error and run your diagram again.",
    )
    return feedback


def check_school_circle(diagram):
    """A circle represents the school (U)."""
    # Look for a Set named U with a matching shape in the drawing.
    passed = False
    if diagram.objects.get("U") == "Set":
        if "U" in diagram.shapes:
            passed = True

    feedback = make_test(
        "circle-U",
        "A circle represents the school (U).",
        passed,
        "Create a set named U for the school.",
    )
    return feedback


def check_art_circle(diagram):
    """A circle represents the Art Club (A)."""
    # Look for a Set named A with a matching shape in the drawing.
    passed = False
    if diagram.objects.get("A") == "Set":
        if "A" in diagram.shapes:
            passed = True

    feedback = make_test(
        "circle-A",
        "A circle represents the Art Club (A).",
        passed,
        "Create a set named A for the Art Club.",
    )
    return feedback


def check_music_circle(diagram):
    """A circle represents the Music Club (B)."""
    # Look for a Set named B with a matching shape in the drawing.
    passed = False
    if diagram.objects.get("B") == "Set":
        if "B" in diagram.shapes:
            passed = True

    feedback = make_test(
        "circle-B",
        "A circle represents the Music Club (B).",
        passed,
        "Create a set named B for the Music Club.",
    )
    return feedback


def check_science_circle(diagram):
    """A circle represents the Science Club (C)."""
    # Look for a Set named C with a matching shape in the drawing.
    passed = False
    if diagram.objects.get("C") == "Set":
        if "C" in diagram.shapes:
            passed = True

    feedback = make_test(
        "circle-C",
        "A circle represents the Science Club (C).",
        passed,
        "Create a set named C for the Science Club.",
    )
    return feedback


def check_students(diagram):
    """Four dots represent the four students."""
    # Each of the four student IDs must have a Point declaration and a drawn dot.
    passed = True
    for student in MEMBERSHIP:
        if diagram.objects.get(student) != "Point":
            passed = False
            break
        if student not in diagram.shapes:
            passed = False
            break

    feedback = make_test(
        "students",
        "Four dots represent the four students.",
        passed,
        "Draw a dot for each student from p_0 through p_3.",
    )
    return feedback


def check_circle_labels(diagram, circles):
    """Each circle has a visible label."""
    # Look for missing, blank or non-text labels on the circles that were drawn.
    missing = []
    for name in circles:
        label = diagram.labels.get(name)
        if not isinstance(label, str):
            missing.append(name)
        elif label.strip() == "":
            missing.append(name)

    passed = True
    if missing:
        passed = False

    feedback = make_test(
        "circle-labels",
        "Each circle has a visible label.",
        passed,
        f"Add a visible label for {', '.join(missing)}.",
    )
    return feedback


def check_student_labels(diagram, students):
    """Each student has a visible label."""
    # Look for missing, blank or non-text labels on the students that were drawn.
    missing = []
    for name in students:
        label = diagram.labels.get(name)
        if not isinstance(label, str):
            missing.append(name)
        elif label.strip() == "":
            missing.append(name)

    passed = True
    if missing:
        passed = False

    feedback = make_test(
        "student-labels",
        "Each student has a visible label.",
        passed,
        f"Add a visible label for {', '.join(missing)}.",
    )
    return feedback


def check_art_inside_school(diagram):
    """The Art Club circle is completely inside the school circle."""
    # Require Subset(A, U) and check that the whole club circle fits inside U.
    passed = False
    statement = ("Subset", ("A", "U"))
    measurements = diagram.measure("A", "U")
    if statement in diagram.predicates and measurements is not None:
        distance, inner_radius, outer_radius = measurements
        farthest_edge = distance + inner_radius
        if farthest_edge <= outer_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "Subset-A-U",
        "The Art Club circle is completely inside the school circle.",
        passed,
        "Place the Art Club circle completely inside the school circle.",
    )
    return feedback


def check_music_inside_school(diagram):
    """The Music Club circle is completely inside the school circle."""
    # Require Subset(B, U) and check that the whole club circle fits inside U.
    passed = False
    statement = ("Subset", ("B", "U"))
    measurements = diagram.measure("B", "U")
    if statement in diagram.predicates and measurements is not None:
        distance, inner_radius, outer_radius = measurements
        farthest_edge = distance + inner_radius
        if farthest_edge <= outer_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "Subset-B-U",
        "The Music Club circle is completely inside the school circle.",
        passed,
        "Place the Music Club circle completely inside the school circle.",
    )
    return feedback


def check_science_inside_school(diagram):
    """The Science Club circle is completely inside the school circle."""
    # Require Subset(C, U) and check that the whole club circle fits inside U.
    passed = False
    statement = ("Subset", ("C", "U"))
    measurements = diagram.measure("C", "U")
    if statement in diagram.predicates and measurements is not None:
        distance, inner_radius, outer_radius = measurements
        farthest_edge = distance + inner_radius
        if farthest_edge <= outer_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "Subset-C-U",
        "The Science Club circle is completely inside the school circle.",
        passed,
        "Place the Science Club circle completely inside the school circle.",
    )
    return feedback


def check_art_overlaps_music(diagram):
    """The Art and Music circles partially overlap."""
    # Accept either order of Intersecting(A, B) and require crossing circle edges.
    passed = False
    forward = ("Intersecting", ("A", "B"))
    reverse = ("Intersecting", ("B", "A"))
    if forward in diagram.predicates or reverse in diagram.predicates:
        measurements = diagram.measure("A", "B")
        if measurements is not None:
            distance, first_radius, second_radius = measurements
            nesting_limit = abs(first_radius - second_radius) + TOLERANCE
            separation_limit = first_radius + second_radius - TOLERANCE
            if distance > nesting_limit and distance < separation_limit:
                passed = True

    feedback = make_test(
        "Intersecting-A-B",
        "The Art Club and Music Club circles partially overlap.",
        passed,
        "Make the Art Club and Music Club circles overlap without either enclosing the other.",
    )
    return feedback


def check_music_overlaps_science(diagram):
    """The Music and Science circles partially overlap."""
    # Accept either order of Intersecting(B, C) and require crossing circle edges.
    passed = False
    forward = ("Intersecting", ("B", "C"))
    reverse = ("Intersecting", ("C", "B"))
    if forward in diagram.predicates or reverse in diagram.predicates:
        measurements = diagram.measure("B", "C")
        if measurements is not None:
            distance, first_radius, second_radius = measurements
            nesting_limit = abs(first_radius - second_radius) + TOLERANCE
            separation_limit = first_radius + second_radius - TOLERANCE
            if distance > nesting_limit and distance < separation_limit:
                passed = True

    feedback = make_test(
        "Intersecting-B-C",
        "The Music Club and Science Club circles partially overlap.",
        passed,
        "Make the Music Club and Science Club circles overlap without either enclosing the other.",
    )
    return feedback


def check_art_separate_from_science(diagram):
    """The Art and Science circles do not overlap."""
    # Accept either order of Disjoint(A, C) and require the circles to be separate.
    passed = False
    forward = ("Disjoint", ("A", "C"))
    reverse = ("Disjoint", ("C", "A"))
    if forward in diagram.predicates or reverse in diagram.predicates:
        measurements = diagram.measure("A", "C")
        if measurements is not None:
            distance, art_radius, science_radius = measurements
            minimum_distance = art_radius + science_radius - TOLERANCE
            if distance >= minimum_distance:
                passed = True

    feedback = make_test(
        "Disjoint-A-C",
        "The Art Club and Science Club circles do not overlap.",
        passed,
        "Keep the Art Club and Science Club circles separate.",
    )
    return feedback


def check_no_nesting(diagram, clubs):
    """No club circle is completely inside another club circle."""
    # Test both containment directions for each drawn pair, independent of their declarations.
    passed = True
    for inner_club in clubs:
        for outer_club in clubs:
            if inner_club == outer_club:
                continue
            measurements = diagram.measure(inner_club, outer_club)
            if measurements is None:
                continue
            distance, inner_radius, outer_radius = measurements
            farthest_edge = distance + inner_radius
            if farthest_edge <= outer_radius + TOLERANCE:
                passed = False

    feedback = make_test(
        "no-nesting",
        "No club circle is completely inside another club circle.",
        passed,
        "Move the club circles so none completely surrounds another.",
    )
    return feedback


def check_students_in_school(diagram, students):
    """All four students are inside the school circle."""
    # Each drawn student needs an explicit In statement and a dot fully inside U.
    outside = []
    for student in sorted(students):
        statement = ("In", (student, "U"))
        if statement not in diagram.predicates:
            outside.append(student)
            continue

        measurements = diagram.measure(student, "U")
        if measurements is None:
            outside.append(student)
            continue

        distance, dot_radius, school_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge > school_radius + TOLERANCE:
            outside.append(student)

    passed = True
    if outside:
        passed = False

    feedback = make_test(
        "students-in-school",
        "All four students are inside the school circle.",
        passed,
        f"Place {', '.join(outside)} inside the school circle.",
    )
    return feedback


def check_p_0_inside_art(diagram):
    """Student p_0 is inside the Art circle."""
    # The center distance plus p_0's radius must fit within A's radius.
    passed = False
    measurements = diagram.measure("p_0", "A")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_0-A",
        "Student p_0 is inside the Art Club circle.",
        passed,
        "Place p_0 inside the Art Club circle.",
    )
    return feedback


def check_p_0_outside_music(diagram):
    """Student p_0 is outside the Music circle."""
    # Compare the distance between p_0 and B with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_0", "B")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_0-B",
        "Student p_0 is outside the Music Club circle.",
        passed,
        "Place p_0 outside the Music Club circle.",
    )
    return feedback


def check_p_0_outside_science(diagram):
    """Student p_0 is outside the Science circle."""
    # Compare the distance between p_0 and C with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_0", "C")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_0-C",
        "Student p_0 is outside the Science Club circle.",
        passed,
        "Place p_0 outside the Science Club circle.",
    )
    return feedback


def check_p_1_inside_art(diagram):
    """Student p_1 is inside the Art circle."""
    # The center distance plus p_1's radius must fit within A's radius.
    passed = False
    measurements = diagram.measure("p_1", "A")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_1-A",
        "Student p_1 is inside the Art Club circle.",
        passed,
        "Place p_1 inside the Art Club circle.",
    )
    return feedback


def check_p_1_inside_music(diagram):
    """Student p_1 is inside the Music circle."""
    # The center distance plus p_1's radius must fit within B's radius.
    passed = False
    measurements = diagram.measure("p_1", "B")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_1-B",
        "Student p_1 is inside the Music Club circle.",
        passed,
        "Place p_1 inside the Music Club circle.",
    )
    return feedback


def check_p_1_outside_science(diagram):
    """Student p_1 is outside the Science circle."""
    # Compare the distance between p_1 and C with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_1", "C")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_1-C",
        "Student p_1 is outside the Science Club circle.",
        passed,
        "Place p_1 outside the Science Club circle.",
    )
    return feedback


def check_p_2_outside_art(diagram):
    """Student p_2 is outside the Art circle."""
    # Compare the distance between p_2 and A with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_2", "A")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_2-A",
        "Student p_2 is outside the Art Club circle.",
        passed,
        "Place p_2 outside the Art Club circle.",
    )
    return feedback


def check_p_2_inside_music(diagram):
    """Student p_2 is inside the Music circle."""
    # The center distance plus p_2's radius must fit within B's radius.
    passed = False
    measurements = diagram.measure("p_2", "B")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_2-B",
        "Student p_2 is inside the Music Club circle.",
        passed,
        "Place p_2 inside the Music Club circle.",
    )
    return feedback


def check_p_2_inside_science(diagram):
    """Student p_2 is inside the Science circle."""
    # The center distance plus p_2's radius must fit within C's radius.
    passed = False
    measurements = diagram.measure("p_2", "C")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_2-C",
        "Student p_2 is inside the Science Club circle.",
        passed,
        "Place p_2 inside the Science Club circle.",
    )
    return feedback


def check_p_3_outside_art(diagram):
    """Student p_3 is outside the Art circle."""
    # Compare the distance between p_3 and A with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_3", "A")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_3-A",
        "Student p_3 is outside the Art Club circle.",
        passed,
        "Place p_3 outside the Art Club circle.",
    )
    return feedback


def check_p_3_outside_music(diagram):
    """Student p_3 is outside the Music circle."""
    # Compare the distance between p_3 and B with the sum of their radii to rule out overlap.
    passed = False
    measurements = diagram.measure("p_3", "B")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        minimum_distance = dot_radius + club_radius - TOLERANCE
        if distance >= minimum_distance:
            passed = True

    feedback = make_test(
        "NotIn-p_3-B",
        "Student p_3 is outside the Music Club circle.",
        passed,
        "Place p_3 outside the Music Club circle.",
    )
    return feedback


def check_p_3_inside_science(diagram):
    """Student p_3 is inside the Science circle."""
    # The center distance plus p_3's radius must fit within C's radius.
    passed = False
    measurements = diagram.measure("p_3", "C")
    if measurements is not None:
        distance, dot_radius, club_radius = measurements
        farthest_edge = distance + dot_radius
        if farthest_edge <= club_radius + TOLERANCE:
            passed = True

    feedback = make_test(
        "In-p_3-C",
        "Student p_3 is inside the Science Club circle.",
        passed,
        "Place p_3 inside the Science Club circle.",
    )
    return feedback


def check_membership_in(diagram, students, clubs):
    """Your program explicitly states which clubs each student belongs to."""
    # Compare expanded In statements with the expected memberships for existing students and clubs.
    missing = []
    for student in students:
        for club in clubs:
            if club not in MEMBERSHIP[student]:
                continue
            statement = ("In", (student, club))
            if statement not in diagram.predicates:
                missing.append(f"{student} inside the {CLUBS[club]} circle")

    passed = True
    if missing:
        passed = False

    feedback = make_test(
        "membership-in",
        "Your program states which clubs each student belongs to.",
        passed,
        f"Include statements placing {', '.join(missing)}.",
    )
    return feedback


def check_membership_out(diagram, students, clubs):
    """Your program explicitly states which clubs each student does not belong to."""
    # For every club a student does not attend, look for an explicit NotIn statement.
    missing = []
    for student in students:
        for club in clubs:
            if club in MEMBERSHIP[student]:
                continue
            statement = ("NotIn", (student, club))
            if statement not in diagram.predicates:
                missing.append(f"{student} outside the {CLUBS[club]} circle")

    passed = True
    if missing:
        passed = False

    feedback = make_test(
        "membership-out",
        "Your program states which clubs each student does not belong to.",
        passed,
        f"Include statements placing {', '.join(missing)}.",
    )
    return feedback


def check_consistent_relations(diagram):
    """Your program contains no conflicting statements about club memberships."""
    # Either order describes the same overlap or separation. Reject extra membership
    # statements and any other extra relationship contradicted by the drawing.
    expected = MEMBERSHIP_FACTS.copy()
    for relation, first, second in CLUB_RELATIONS:
        expected.add((relation, (first, second)))

    passed = True
    for relation, (first, second) in diagram.predicates:
        if relation in ("Disjoint", "Intersecting"):
            first, second = sorted((first, second))
        if (relation, (first, second)) in expected:
            continue
        if relation in ("In", "NotIn"):
            passed = False
            break
        if not diagram.draws(relation, first, second):
            passed = False
            break

    feedback = make_test(
        "consistent-relations",
        "Your program contains no conflicting statements about club memberships.",
        passed,
        "Remove statements that conflict with the club or student memberships.",
    )
    return feedback


def check_indexed_points(indexed):
    """You use indexed statements to create the four students."""
    # Collect the points actually generated by the indexed declarations and require all four IDs.
    points = set()
    for rule in indexed:
        if rule.get("objectType") == "Point":
            for student in rule["names"]:
                points.add(student)

    passed = False
    if points == MEMBERSHIP.keys():
        passed = True

    feedback = make_test(
        "indexed-points",
        "You use indexed statements to create the four students.",
        passed,
        "Use indexed statements to create p_0 through p_3.",
    )
    return feedback


def check_indexed_relations(indexed):
    """You use indexed statements to describe repeated membership patterns."""
    # A single indexed rule must expand to at least two distinct required student relationships.
    passed = False
    for rule in indexed:
        if rule["type"] != "ApplyPredicate":
            continue

        distinct_statements = predicate_set(rule["predicates"])
        matching_count = 0
        for statement in distinct_statements:
            if statement in MEMBERSHIP_FACTS:
                matching_count += 1
        if matching_count >= 2:
            passed = True
            break

    feedback = make_test(
        "indexed-relations",
        "You use indexed statements to describe repeated membership patterns.",
        passed,
        "Use an indexed statement to describe more than one membership.",
    )
    return feedback


def check_where(indexed):
    """You use at least one `where` condition to select the intended students."""
    # A where clause must produce a student declaration or an expected membership.
    # Empty ranges, comments and unrelated club relationships cannot satisfy it.
    passed = False
    for rule in indexed:
        if not rule["hasWhere"]:
            continue

        for student in rule["names"]:
            if student in MEMBERSHIP:
                passed = True
                break
        if passed:
            break

        statements = predicate_set(rule["predicates"])
        for statement in statements:
            if statement in MEMBERSHIP_FACTS:
                passed = True
                break
        if passed:
            break

    feedback = make_test(
        "where",
        "You use a where condition to select the intended students.",
        passed,
        "Use a where condition in an indexed statement that selects students for the diagram.",
    )
    return feedback


def _source_evidence(source, platform):
    # Source is data for the trusted compiler, never executable JavaScript.
    # These bounds also contain attempted enormous index expansions.
    if not isinstance(source, str) or not source.strip() or len(source) > 100000:
        return {"ok": False, "error": "Provide the compiled Substance source."}
    checker_file = Path(__file__)
    parser = checker_file.with_name("source_evidence.mjs")
    if platform:
        platform_folder = Path(platform)
        root = platform_folder.resolve()
    else:
        absolute_checker_file = checker_file.resolve()
        root = absolute_checker_file.parents[2] / "crowdsource-code-platform"

    try:
        parser_input = json.dumps({"source": source, "platform": str(root)})
        completed = subprocess.run(
            ["node", "--max-old-space-size=128", str(parser)],
            input=parser_input,
            text=True, capture_output=True, timeout=10, check=False,
        )
        if completed.returncode or len(completed.stdout) > 4000000:
            return {"ok": False, "error": "The bounded Substance parser could not finish."}
        parsed = json.loads(completed.stdout)
        return parsed
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {"ok": False, "error": "The bounded Substance parser could not finish."}


def check(result, task_id, *, source=None, platform=None):
    compiled = check_compiled(result)
    tests = [compiled]
    if not compiled["passed"]:
        summary = summarize(task_id, tests)
        return summary

    diagram = Diagram(result["evidence"])
    tests.extend([
        check_school_circle(diagram),
        check_art_circle(diagram),
        check_music_circle(diagram),
        check_science_circle(diagram),
        check_students(diagram),
    ])

    # Missing objects already have their own feedback. Skip only the checks that need them.
    circles = []
    clubs = []
    for name in CIRCLES:
        if diagram.objects.get(name) == "Set" and name in diagram.shapes:
            circles.append(name)
            if name in CLUBS:
                clubs.append(name)

    students = []
    for student in MEMBERSHIP:
        if diagram.objects.get(student) == "Point" and student in diagram.shapes:
            students.append(student)

    if circles:
        tests.append(check_circle_labels(diagram, circles))
    if students:
        tests.append(check_student_labels(diagram, students))

    if "A" in circles and "U" in circles:
        tests.append(check_art_inside_school(diagram))
    if "B" in circles and "U" in circles:
        tests.append(check_music_inside_school(diagram))
    if "C" in circles and "U" in circles:
        tests.append(check_science_inside_school(diagram))
    if "A" in circles and "B" in circles:
        tests.append(check_art_overlaps_music(diagram))
    if "B" in circles and "C" in circles:
        tests.append(check_music_overlaps_science(diagram))
    if "A" in circles and "C" in circles:
        tests.append(check_art_separate_from_science(diagram))

    if len(clubs) >= 2:
        tests.append(check_no_nesting(diagram, clubs))
    if "U" in circles and students:
        tests.append(check_students_in_school(diagram, students))

    if "p_0" in students and "A" in clubs:
        tests.append(check_p_0_inside_art(diagram))
    if "p_0" in students and "B" in clubs:
        tests.append(check_p_0_outside_music(diagram))
    if "p_0" in students and "C" in clubs:
        tests.append(check_p_0_outside_science(diagram))
    if "p_1" in students and "A" in clubs:
        tests.append(check_p_1_inside_art(diagram))
    if "p_1" in students and "B" in clubs:
        tests.append(check_p_1_inside_music(diagram))
    if "p_1" in students and "C" in clubs:
        tests.append(check_p_1_outside_science(diagram))
    if "p_2" in students and "A" in clubs:
        tests.append(check_p_2_outside_art(diagram))
    if "p_2" in students and "B" in clubs:
        tests.append(check_p_2_inside_music(diagram))
    if "p_2" in students and "C" in clubs:
        tests.append(check_p_2_inside_science(diagram))
    if "p_3" in students and "A" in clubs:
        tests.append(check_p_3_outside_art(diagram))
    if "p_3" in students and "B" in clubs:
        tests.append(check_p_3_outside_music(diagram))
    if "p_3" in students and "C" in clubs:
        tests.append(check_p_3_inside_science(diagram))

    if clubs and students:
        tests.append(check_membership_in(diagram, students, clubs))
        tests.append(check_membership_out(diagram, students, clubs))

    for name in diagram.objects:
        if name not in CIRCLES and name not in MEMBERSHIP:
            tests.append(make_test("object-set", "Only the requested circles and dots appear.", False,
                                   "Keep only the school, the three clubs, and the four students."))
            break
    if not students:
        summary = summarize(task_id, tests)
        return summary

    tests.append(check_consistent_relations(diagram))
    parsed = _source_evidence(source, platform)
    source_matches = True
    if parsed.get("ok") is not True:
        source_matches = False
    elif parsed.get("objects") != diagram.objects:
        source_matches = False
    elif predicate_set(parsed.get("predicates")) != diagram.predicates:
        source_matches = False

    if source_matches:
        indexed = parsed["indexed"]
        tests.append(check_indexed_points(indexed))
        tests.append(check_indexed_relations(indexed))
        tests.append(check_where(indexed))
    else:
        tests.append(make_test("source-evidence", "Your program matches the diagram.", False,
                               "Run the current program again before submitting."))

    summary = summarize(task_id, tests)
    return summary
