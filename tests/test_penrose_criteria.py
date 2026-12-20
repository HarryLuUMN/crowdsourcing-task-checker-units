"""One pass and one fail test for every public Penrose checker criterion."""
import unittest

if __package__:
    from .criteria_support import criterion_case
    from .penrose_criteria_support import PenroseCriterionSupport
else:
    from criteria_support import criterion_case
    from penrose_criteria_support import PenroseCriterionSupport


class EasyPenroseCriteria(PenroseCriterionSupport, unittest.TestCase):
    task_id = "penrose-nested-v1"
    fixture_name = "easy.substance"
    checker_module = "task1_checker"

    @criterion_case("penrose-nested-v1", "compiled", "pass")
    def test_compiled_pass(self):
        self.assert_criterion("compiled", True)

    @criterion_case("penrose-nested-v1", "compiled", "fail")
    def test_compiled_fail(self):
        self.result = {"ok": False, "error": {"type": "CompileError", "message": "Unknown set D."}}
        self.assert_criterion("compiled", False)

    @criterion_case("penrose-nested-v1", "circle-A", "pass")
    def test_classroom_circle_pass(self):
        self.assert_criterion("circle-A", True)

    @criterion_case("penrose-nested-v1", "circle-A", "fail")
    def test_classroom_circle_fail(self):
        self.result["evidence"]["objects"]["A"] = "Point"
        self.assert_criterion("circle-A", False)

    @criterion_case("penrose-nested-v1", "circle-B", "pass")
    def test_grade_circle_pass(self):
        self.assert_criterion("circle-B", True)

    @criterion_case("penrose-nested-v1", "circle-B", "fail")
    def test_grade_circle_fail(self):
        self.result["evidence"]["objects"]["B"] = "Point"
        self.assert_criterion("circle-B", False)

    @criterion_case("penrose-nested-v1", "circle-C", "pass")
    def test_school_circle_pass(self):
        self.assert_criterion("circle-C", True)

    @criterion_case("penrose-nested-v1", "circle-C", "fail")
    def test_school_circle_fail(self):
        self.result["evidence"]["objects"]["C"] = "Point"
        self.assert_criterion("circle-C", False)

    @criterion_case("penrose-nested-v1", "label-A", "pass")
    def test_classroom_label_pass(self):
        self.assert_criterion("label-A", True)

    @criterion_case("penrose-nested-v1", "label-A", "fail")
    def test_classroom_label_fail(self):
        self.result["evidence"]["labels"]["A"] = "wrong label"
        self.assert_criterion("label-A", False)

    @criterion_case("penrose-nested-v1", "label-B", "pass")
    def test_grade_label_pass(self):
        self.assert_criterion("label-B", True)

    @criterion_case("penrose-nested-v1", "label-B", "fail")
    def test_grade_label_fail(self):
        self.result["evidence"]["labels"]["B"] = "wrong label"
        self.assert_criterion("label-B", False)

    @criterion_case("penrose-nested-v1", "label-C", "pass")
    def test_school_label_pass(self):
        self.assert_criterion("label-C", True)

    @criterion_case("penrose-nested-v1", "label-C", "fail")
    def test_school_label_fail(self):
        self.result["evidence"]["labels"]["C"] = "wrong label"
        self.assert_criterion("label-C", False)

    @criterion_case("penrose-nested-v1", "Subset-A-B", "pass")
    def test_classroom_inside_grade_pass(self):
        self.assert_relation_case("Subset", "A", "B", True)

    @criterion_case("penrose-nested-v1", "Subset-A-B", "fail")
    def test_classroom_inside_grade_fail(self):
        self.assert_relation_case("Subset", "A", "B", False)

    @criterion_case("penrose-nested-v1", "Subset-B-C", "pass")
    def test_grade_inside_school_pass(self):
        self.assert_relation_case("Subset", "B", "C", True)

    @criterion_case("penrose-nested-v1", "Subset-B-C", "fail")
    def test_grade_inside_school_fail(self):
        self.assert_relation_case("Subset", "B", "C", False)


class HardPenroseCriteria(PenroseCriterionSupport, unittest.TestCase):
    task_id = "penrose-regions-v1"
    fixture_name = "hard.substance"
    checker_module = "task2_checker"

    @criterion_case("penrose-regions-v1", "compiled", "pass")
    def test_compiled_pass(self):
        self.assert_criterion("compiled", True)

    @criterion_case("penrose-regions-v1", "compiled", "fail")
    def test_compiled_fail(self):
        self.result = {"ok": False, "error": {"type": "CompileError", "message": "Unknown point p_4."}}
        self.assert_criterion("compiled", False)

    @criterion_case("penrose-regions-v1", "circle-U", "pass")
    def test_school_circle_pass(self):
        self.assert_criterion("circle-U", True)

    @criterion_case("penrose-regions-v1", "circle-U", "fail")
    def test_school_circle_fail(self):
        self.result["evidence"]["objects"]["U"] = "Point"
        self.assert_criterion("circle-U", False)

    @criterion_case("penrose-regions-v1", "circle-A", "pass")
    def test_art_circle_pass(self):
        self.assert_criterion("circle-A", True)

    @criterion_case("penrose-regions-v1", "circle-A", "fail")
    def test_art_circle_fail(self):
        self.result["evidence"]["objects"]["A"] = "Point"
        self.assert_criterion("circle-A", False)

    @criterion_case("penrose-regions-v1", "circle-B", "pass")
    def test_music_circle_pass(self):
        self.assert_criterion("circle-B", True)

    @criterion_case("penrose-regions-v1", "circle-B", "fail")
    def test_music_circle_fail(self):
        self.result["evidence"]["objects"]["B"] = "Point"
        self.assert_criterion("circle-B", False)

    @criterion_case("penrose-regions-v1", "circle-C", "pass")
    def test_science_circle_pass(self):
        self.assert_criterion("circle-C", True)

    @criterion_case("penrose-regions-v1", "circle-C", "fail")
    def test_science_circle_fail(self):
        self.result["evidence"]["objects"]["C"] = "Point"
        self.assert_criterion("circle-C", False)

    @criterion_case("penrose-regions-v1", "students", "pass")
    def test_students_pass(self):
        self.assert_criterion("students", True)

    @criterion_case("penrose-regions-v1", "students", "fail")
    def test_students_fail(self):
        del self.result["evidence"]["shapes"]["p_2"]
        self.assert_criterion("students", False)

    @criterion_case("penrose-regions-v1", "circle-labels", "pass")
    def test_circle_labels_pass(self):
        self.assert_criterion("circle-labels", True)

    @criterion_case("penrose-regions-v1", "circle-labels", "fail")
    def test_circle_labels_fail(self):
        self.result["evidence"]["labels"]["C"] = "   "
        self.assert_criterion("circle-labels", False)

    @criterion_case("penrose-regions-v1", "student-labels", "pass")
    def test_student_labels_pass(self):
        self.assert_criterion("student-labels", True)

    @criterion_case("penrose-regions-v1", "student-labels", "fail")
    def test_student_labels_fail(self):
        self.result["evidence"]["labels"]["p_3"] = None
        self.assert_criterion("student-labels", False)

    @criterion_case("penrose-regions-v1", "Subset-A-U", "pass")
    def test_art_inside_school_pass(self):
        self.assert_relation_case("Subset", "A", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-A-U", "fail")
    def test_art_inside_school_fail(self):
        self.assert_relation_case("Subset", "A", "U", False)

    @criterion_case("penrose-regions-v1", "Subset-B-U", "pass")
    def test_music_inside_school_pass(self):
        self.assert_relation_case("Subset", "B", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-B-U", "fail")
    def test_music_inside_school_fail(self):
        self.assert_relation_case("Subset", "B", "U", False)

    @criterion_case("penrose-regions-v1", "Subset-C-U", "pass")
    def test_science_inside_school_pass(self):
        self.assert_relation_case("Subset", "C", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-C-U", "fail")
    def test_science_inside_school_fail(self):
        self.assert_relation_case("Subset", "C", "U", False)

    @criterion_case("penrose-regions-v1", "Intersecting-A-B", "pass")
    def test_art_overlaps_music_pass(self):
        self.assert_relation_case("Intersecting", "A", "B", True)

    @criterion_case("penrose-regions-v1", "Intersecting-A-B", "fail")
    def test_art_overlaps_music_fail(self):
        self.assert_relation_case("Intersecting", "A", "B", False)

    @criterion_case("penrose-regions-v1", "Intersecting-B-C", "pass")
    def test_music_overlaps_science_pass(self):
        self.assert_relation_case("Intersecting", "B", "C", True)

    @criterion_case("penrose-regions-v1", "Intersecting-B-C", "fail")
    def test_music_overlaps_science_fail(self):
        self.assert_relation_case("Intersecting", "B", "C", False)

    @criterion_case("penrose-regions-v1", "Disjoint-A-C", "pass")
    def test_art_separate_from_science_pass(self):
        self.assert_relation_case("Disjoint", "A", "C", True)

    @criterion_case("penrose-regions-v1", "Disjoint-A-C", "fail")
    def test_art_separate_from_science_fail(self):
        self.assert_relation_case("Disjoint", "A", "C", False)

    @criterion_case("penrose-regions-v1", "no-nesting", "pass")
    def test_no_nesting_pass(self):
        self.assert_criterion("no-nesting", True)

    @criterion_case("penrose-regions-v1", "no-nesting", "fail")
    def test_no_nesting_fail(self):
        shapes = self.result["evidence"]["shapes"]
        shapes["A"]["center"] = shapes["B"]["center"]
        shapes["A"]["radius"] = shapes["B"]["radius"] / 2
        self.assert_criterion("no-nesting", False)

    @criterion_case("penrose-regions-v1", "students-in-school", "pass")
    def test_students_in_school_pass(self):
        self.assert_criterion("students-in-school", True)

    @criterion_case("penrose-regions-v1", "students-in-school", "fail")
    def test_students_in_school_fail(self):
        self.result["evidence"]["shapes"]["p_2"]["center"] = [10000, 10000]
        self.assert_criterion("students-in-school", False)

    @criterion_case("penrose-regions-v1", "In-p_0-A", "pass")
    def test_p_0_inside_art_pass(self):
        self.assert_relation_case("In", "p_0", "A", True)

    @criterion_case("penrose-regions-v1", "In-p_0-A", "fail")
    def test_p_0_inside_art_fail(self):
        self.assert_relation_case("In", "p_0", "A", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-B", "pass")
    def test_p_0_outside_music_pass(self):
        self.assert_relation_case("NotIn", "p_0", "B", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-B", "fail")
    def test_p_0_outside_music_fail(self):
        self.assert_relation_case("NotIn", "p_0", "B", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-C", "pass")
    def test_p_0_outside_science_pass(self):
        self.assert_relation_case("NotIn", "p_0", "C", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-C", "fail")
    def test_p_0_outside_science_fail(self):
        self.assert_relation_case("NotIn", "p_0", "C", False)

    @criterion_case("penrose-regions-v1", "In-p_1-A", "pass")
    def test_p_1_inside_art_pass(self):
        self.assert_relation_case("In", "p_1", "A", True)

    @criterion_case("penrose-regions-v1", "In-p_1-A", "fail")
    def test_p_1_inside_art_fail(self):
        self.assert_relation_case("In", "p_1", "A", False)

    @criterion_case("penrose-regions-v1", "In-p_1-B", "pass")
    def test_p_1_inside_music_pass(self):
        self.assert_relation_case("In", "p_1", "B", True)

    @criterion_case("penrose-regions-v1", "In-p_1-B", "fail")
    def test_p_1_inside_music_fail(self):
        self.assert_relation_case("In", "p_1", "B", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_1-C", "pass")
    def test_p_1_outside_science_pass(self):
        self.assert_relation_case("NotIn", "p_1", "C", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_1-C", "fail")
    def test_p_1_outside_science_fail(self):
        self.assert_relation_case("NotIn", "p_1", "C", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_2-A", "pass")
    def test_p_2_outside_art_pass(self):
        self.assert_relation_case("NotIn", "p_2", "A", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_2-A", "fail")
    def test_p_2_outside_art_fail(self):
        self.assert_relation_case("NotIn", "p_2", "A", False)

    @criterion_case("penrose-regions-v1", "In-p_2-B", "pass")
    def test_p_2_inside_music_pass(self):
        self.assert_relation_case("In", "p_2", "B", True)

    @criterion_case("penrose-regions-v1", "In-p_2-B", "fail")
    def test_p_2_inside_music_fail(self):
        self.assert_relation_case("In", "p_2", "B", False)

    @criterion_case("penrose-regions-v1", "In-p_2-C", "pass")
    def test_p_2_inside_science_pass(self):
        self.assert_relation_case("In", "p_2", "C", True)

    @criterion_case("penrose-regions-v1", "In-p_2-C", "fail")
    def test_p_2_inside_science_fail(self):
        self.assert_relation_case("In", "p_2", "C", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-A", "pass")
    def test_p_3_outside_art_pass(self):
        self.assert_relation_case("NotIn", "p_3", "A", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-A", "fail")
    def test_p_3_outside_art_fail(self):
        self.assert_relation_case("NotIn", "p_3", "A", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-B", "pass")
    def test_p_3_outside_music_pass(self):
        self.assert_relation_case("NotIn", "p_3", "B", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-B", "fail")
    def test_p_3_outside_music_fail(self):
        self.assert_relation_case("NotIn", "p_3", "B", False)

    @criterion_case("penrose-regions-v1", "In-p_3-C", "pass")
    def test_p_3_inside_science_pass(self):
        self.assert_relation_case("In", "p_3", "C", True)

    @criterion_case("penrose-regions-v1", "In-p_3-C", "fail")
    def test_p_3_inside_science_fail(self):
        self.assert_relation_case("In", "p_3", "C", False)

    @criterion_case("penrose-regions-v1", "membership-in", "pass")
    def test_membership_in_pass(self):
        self.assert_criterion("membership-in", True)

    @criterion_case("penrose-regions-v1", "membership-in", "fail")
    def test_membership_in_fail(self):
        self.source = self.source.replace("In(p_i, A) for i in [0, 1]", "In(p_1, A)")
        self.result["evidence"]["predicates"].remove({"name": "In", "args": ["p_0", "A"]})
        self.assert_criterion("membership-in", False)

    @criterion_case("penrose-regions-v1", "membership-out", "pass")
    def test_membership_out_pass(self):
        self.assert_criterion("membership-out", True)

    @criterion_case("penrose-regions-v1", "membership-out", "fail")
    def test_membership_out_fail(self):
        self.source = self.source.replace("NotIn(p_i, C) for i in [0, 1]", "NotIn(p_1, C)")
        self.result["evidence"]["predicates"].remove({"name": "NotIn", "args": ["p_0", "C"]})
        self.assert_criterion("membership-out", False)

    @criterion_case("penrose-regions-v1", "consistent-relations", "pass")
    def test_consistent_relations_pass(self):
        self.assert_criterion("consistent-relations", True)

    @criterion_case("penrose-regions-v1", "consistent-relations", "fail")
    def test_consistent_relations_fail(self):
        self.source += "\nIn(p_0, C)\n"
        self.result["evidence"]["predicates"].append({"name": "In", "args": ["p_0", "C"]})
        self.assert_criterion("consistent-relations", False)

    @criterion_case("penrose-regions-v1", "indexed-points", "pass")
    def test_indexed_points_pass(self):
        self.assert_criterion("indexed-points", True)

    @criterion_case("penrose-regions-v1", "indexed-points", "fail")
    def test_indexed_points_fail(self):
        self.source = self.source.replace("Point p_i for i in [0, 3]", "Point p_0, p_1, p_2, p_3")
        self.assert_criterion("indexed-points", False)

    @criterion_case("penrose-regions-v1", "indexed-relations", "pass")
    def test_indexed_relations_pass(self):
        self.assert_criterion("indexed-relations", True)

    @criterion_case("penrose-regions-v1", "indexed-relations", "fail")
    def test_indexed_relations_fail(self):
        self.replace_predicates_with_individual_statements()
        self.assert_criterion("indexed-relations", False)

    @criterion_case("penrose-regions-v1", "where", "pass")
    def test_where_pass(self):
        self.assert_criterion("where", True)

    @criterion_case("penrose-regions-v1", "where", "fail")
    def test_where_fail(self):
        self.source = self.source.replace(
            "NotIn(p_i, B) for i in [0, 3] where i == 0 || i == 3",
            "NotIn(p_0, B)\nNotIn(p_3, B)")
        self.assert_criterion("where", False)


if __name__ == "__main__":
    unittest.main()
