"""One pass and one fail test for every public Penrose checker criterion."""
import unittest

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

    @criterion_case("penrose-nested-v1", "objects", "pass")
    def test_objects_pass(self):
        self.assert_criterion("objects", True)

    @criterion_case("penrose-nested-v1", "objects", "fail")
    def test_objects_fail(self):
        self.result["evidence"]["objects"]["A"] = "Point"
        self.assert_criterion("objects", False)

    @criterion_case("penrose-nested-v1", "labels", "pass")
    def test_labels_pass(self):
        self.assert_criterion("labels", True)

    @criterion_case("penrose-nested-v1", "labels", "fail")
    def test_labels_fail(self):
        self.result["evidence"]["labels"]["B"] = ""
        self.assert_criterion("labels", False)

    @criterion_case("penrose-nested-v1", "object-set", "pass")
    def test_object_set_pass(self):
        self.assert_criterion("object-set", True)

    @criterion_case("penrose-nested-v1", "object-set", "fail")
    def test_object_set_fail(self):
        self.result["evidence"]["objects"]["extra"] = "Set"
        self.assert_criterion("object-set", False)

    @criterion_case("penrose-nested-v1", "visible-labels", "pass")
    def test_visible_labels_pass(self):
        self.assert_criterion("visible-labels", True)

    @criterion_case("penrose-nested-v1", "visible-labels", "fail")
    def test_visible_labels_fail(self):
        self.result["evidence"]["labels"]["C"] = ""
        self.assert_criterion("visible-labels", False)

    @criterion_case("penrose-nested-v1", "consistent-relations", "pass")
    def test_consistent_relations_pass(self):
        self.assert_criterion("consistent-relations", True)

    @criterion_case("penrose-nested-v1", "consistent-relations", "fail")
    def test_consistent_relations_fail(self):
        self.result["evidence"]["predicates"].append({"name": "Disjoint", "args": ["A", "C"]})
        self.assert_criterion("consistent-relations", False)

    @criterion_case("penrose-nested-v1", "Subset-A-B", "pass")
    def test_subset_a_b_pass(self):
        self.assert_relation_case("Subset", "A", "B", True)

    @criterion_case("penrose-nested-v1", "Subset-A-B", "fail")
    def test_subset_a_b_fail(self):
        self.assert_relation_case("Subset", "A", "B", False)

    @criterion_case("penrose-nested-v1", "Subset-B-C", "pass")
    def test_subset_b_c_pass(self):
        self.assert_relation_case("Subset", "B", "C", True)

    @criterion_case("penrose-nested-v1", "Subset-B-C", "fail")
    def test_subset_b_c_fail(self):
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

    @criterion_case("penrose-regions-v1", "objects", "pass")
    def test_objects_pass(self):
        self.assert_criterion("objects", True)

    @criterion_case("penrose-regions-v1", "objects", "fail")
    def test_objects_fail(self):
        self.result["evidence"]["objects"]["p_0"] = "Set"
        self.assert_criterion("objects", False)

    @criterion_case("penrose-regions-v1", "labels", "pass")
    def test_labels_pass(self):
        self.assert_criterion("labels", True)

    @criterion_case("penrose-regions-v1", "labels", "fail")
    def test_labels_fail(self):
        self.result["evidence"]["labels"]["p_3"] = ""
        self.assert_criterion("labels", False)

    @criterion_case("penrose-regions-v1", "object-set", "pass")
    def test_object_set_pass(self):
        self.assert_criterion("object-set", True)

    @criterion_case("penrose-regions-v1", "object-set", "fail")
    def test_object_set_fail(self):
        self.result["evidence"]["objects"]["extra"] = "Set"
        self.assert_criterion("object-set", False)

    @criterion_case("penrose-regions-v1", "visible-labels", "pass")
    def test_visible_labels_pass(self):
        self.assert_criterion("visible-labels", True)

    @criterion_case("penrose-regions-v1", "visible-labels", "fail")
    def test_visible_labels_fail(self):
        self.result["evidence"]["labels"]["U"] = ""
        self.assert_criterion("visible-labels", False)

    @criterion_case("penrose-regions-v1", "consistent-relations", "pass")
    def test_consistent_relations_pass(self):
        self.assert_criterion("consistent-relations", True)

    @criterion_case("penrose-regions-v1", "consistent-relations", "fail")
    def test_consistent_relations_fail(self):
        self.result["evidence"]["predicates"].append({"name": "In", "args": ["p_0", "C"]})
        self.assert_criterion("consistent-relations", False)

    @criterion_case("penrose-regions-v1", "source-evidence", "pass")
    def test_source_evidence_pass(self):
        self.assert_criterion("source-evidence", True)

    @criterion_case("penrose-regions-v1", "source-evidence", "fail")
    def test_source_evidence_fail(self):
        self.source += "\nIn(p_0, C)\n"
        self.assert_criterion("source-evidence", False)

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

    @criterion_case("penrose-regions-v1", "Subset-A-U", "pass")
    def test_subset_a_u_pass(self):
        self.assert_relation_case("Subset", "A", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-A-U", "fail")
    def test_subset_a_u_fail(self):
        self.assert_relation_case("Subset", "A", "U", False)

    @criterion_case("penrose-regions-v1", "Subset-B-U", "pass")
    def test_subset_b_u_pass(self):
        self.assert_relation_case("Subset", "B", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-B-U", "fail")
    def test_subset_b_u_fail(self):
        self.assert_relation_case("Subset", "B", "U", False)

    @criterion_case("penrose-regions-v1", "Subset-C-U", "pass")
    def test_subset_c_u_pass(self):
        self.assert_relation_case("Subset", "C", "U", True)

    @criterion_case("penrose-regions-v1", "Subset-C-U", "fail")
    def test_subset_c_u_fail(self):
        self.assert_relation_case("Subset", "C", "U", False)

    @criterion_case("penrose-regions-v1", "Intersecting-A-B", "pass")
    def test_intersecting_a_b_pass(self):
        self.assert_relation_case("Intersecting", "A", "B", True)

    @criterion_case("penrose-regions-v1", "Intersecting-A-B", "fail")
    def test_intersecting_a_b_fail(self):
        self.assert_relation_case("Intersecting", "A", "B", False)

    @criterion_case("penrose-regions-v1", "Intersecting-B-C", "pass")
    def test_intersecting_b_c_pass(self):
        self.assert_relation_case("Intersecting", "B", "C", True)

    @criterion_case("penrose-regions-v1", "Intersecting-B-C", "fail")
    def test_intersecting_b_c_fail(self):
        self.assert_relation_case("Intersecting", "B", "C", False)

    @criterion_case("penrose-regions-v1", "Disjoint-A-C", "pass")
    def test_disjoint_a_c_pass(self):
        self.assert_relation_case("Disjoint", "A", "C", True)

    @criterion_case("penrose-regions-v1", "Disjoint-A-C", "fail")
    def test_disjoint_a_c_fail(self):
        self.assert_relation_case("Disjoint", "A", "C", False)

    @criterion_case("penrose-regions-v1", "In-p_0-U", "pass")
    def test_in_p_0_u_pass(self):
        self.assert_relation_case("In", "p_0", "U", True)

    @criterion_case("penrose-regions-v1", "In-p_0-U", "fail")
    def test_in_p_0_u_fail(self):
        self.assert_relation_case("In", "p_0", "U", False)

    @criterion_case("penrose-regions-v1", "In-p_1-U", "pass")
    def test_in_p_1_u_pass(self):
        self.assert_relation_case("In", "p_1", "U", True)

    @criterion_case("penrose-regions-v1", "In-p_1-U", "fail")
    def test_in_p_1_u_fail(self):
        self.assert_relation_case("In", "p_1", "U", False)

    @criterion_case("penrose-regions-v1", "In-p_2-U", "pass")
    def test_in_p_2_u_pass(self):
        self.assert_relation_case("In", "p_2", "U", True)

    @criterion_case("penrose-regions-v1", "In-p_2-U", "fail")
    def test_in_p_2_u_fail(self):
        self.assert_relation_case("In", "p_2", "U", False)

    @criterion_case("penrose-regions-v1", "In-p_3-U", "pass")
    def test_in_p_3_u_pass(self):
        self.assert_relation_case("In", "p_3", "U", True)

    @criterion_case("penrose-regions-v1", "In-p_3-U", "fail")
    def test_in_p_3_u_fail(self):
        self.assert_relation_case("In", "p_3", "U", False)

    @criterion_case("penrose-regions-v1", "In-p_0-A", "pass")
    def test_in_p_0_a_pass(self):
        self.assert_relation_case("In", "p_0", "A", True)

    @criterion_case("penrose-regions-v1", "In-p_0-A", "fail")
    def test_in_p_0_a_fail(self):
        self.assert_relation_case("In", "p_0", "A", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-B", "pass")
    def test_notin_p_0_b_pass(self):
        self.assert_relation_case("NotIn", "p_0", "B", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-B", "fail")
    def test_notin_p_0_b_fail(self):
        self.assert_relation_case("NotIn", "p_0", "B", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-C", "pass")
    def test_notin_p_0_c_pass(self):
        self.assert_relation_case("NotIn", "p_0", "C", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_0-C", "fail")
    def test_notin_p_0_c_fail(self):
        self.assert_relation_case("NotIn", "p_0", "C", False)

    @criterion_case("penrose-regions-v1", "In-p_1-A", "pass")
    def test_in_p_1_a_pass(self):
        self.assert_relation_case("In", "p_1", "A", True)

    @criterion_case("penrose-regions-v1", "In-p_1-A", "fail")
    def test_in_p_1_a_fail(self):
        self.assert_relation_case("In", "p_1", "A", False)

    @criterion_case("penrose-regions-v1", "In-p_1-B", "pass")
    def test_in_p_1_b_pass(self):
        self.assert_relation_case("In", "p_1", "B", True)

    @criterion_case("penrose-regions-v1", "In-p_1-B", "fail")
    def test_in_p_1_b_fail(self):
        self.assert_relation_case("In", "p_1", "B", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_1-C", "pass")
    def test_notin_p_1_c_pass(self):
        self.assert_relation_case("NotIn", "p_1", "C", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_1-C", "fail")
    def test_notin_p_1_c_fail(self):
        self.assert_relation_case("NotIn", "p_1", "C", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_2-A", "pass")
    def test_notin_p_2_a_pass(self):
        self.assert_relation_case("NotIn", "p_2", "A", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_2-A", "fail")
    def test_notin_p_2_a_fail(self):
        self.assert_relation_case("NotIn", "p_2", "A", False)

    @criterion_case("penrose-regions-v1", "In-p_2-B", "pass")
    def test_in_p_2_b_pass(self):
        self.assert_relation_case("In", "p_2", "B", True)

    @criterion_case("penrose-regions-v1", "In-p_2-B", "fail")
    def test_in_p_2_b_fail(self):
        self.assert_relation_case("In", "p_2", "B", False)

    @criterion_case("penrose-regions-v1", "In-p_2-C", "pass")
    def test_in_p_2_c_pass(self):
        self.assert_relation_case("In", "p_2", "C", True)

    @criterion_case("penrose-regions-v1", "In-p_2-C", "fail")
    def test_in_p_2_c_fail(self):
        self.assert_relation_case("In", "p_2", "C", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-A", "pass")
    def test_notin_p_3_a_pass(self):
        self.assert_relation_case("NotIn", "p_3", "A", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-A", "fail")
    def test_notin_p_3_a_fail(self):
        self.assert_relation_case("NotIn", "p_3", "A", False)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-B", "pass")
    def test_notin_p_3_b_pass(self):
        self.assert_relation_case("NotIn", "p_3", "B", True)

    @criterion_case("penrose-regions-v1", "NotIn-p_3-B", "fail")
    def test_notin_p_3_b_fail(self):
        self.assert_relation_case("NotIn", "p_3", "B", False)

    @criterion_case("penrose-regions-v1", "In-p_3-C", "pass")
    def test_in_p_3_c_pass(self):
        self.assert_relation_case("In", "p_3", "C", True)

    @criterion_case("penrose-regions-v1", "In-p_3-C", "fail")
    def test_in_p_3_c_fail(self):
        self.assert_relation_case("In", "p_3", "C", False)


if __name__ == "__main__":
    unittest.main()
