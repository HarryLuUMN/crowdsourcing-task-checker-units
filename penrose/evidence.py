"""Shared access to Penrose's declarations, expanded statements and drawing."""
from ..shared.geometry import relation_test


def predicate_set(items):
    if not isinstance(items, list):
        return None
    facts = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            return None
        args = item.get("args")
        if not isinstance(args, list) or len(args) != 2 or not all(isinstance(arg, str) for arg in args):
            return None
        facts.add((item["name"], tuple(args)))
    return facts


def valid_evidence(evidence):
    return (isinstance(evidence, dict)
            and all(isinstance(evidence.get(key), dict) for key in ("objects", "labels", "shapes"))
            and predicate_set(evidence.get("predicates")) is not None)


class Diagram:
    def __init__(self, evidence):
        self.objects = evidence["objects"]
        self.labels = evidence["labels"]
        self.shapes = evidence["shapes"]
        self.predicates = predicate_set(evidence["predicates"])

    def has_object(self, name, kind):
        return self.objects.get(name) == kind and name in self.shapes

    def states_and_draws(self, relation, first, second):
        return relation_test(relation, first, second, True, self.predicates, self.shapes)["passed"]

    def draws(self, relation, first, second):
        # Supply the requested fact so only the geometry affects this result.
        fact = (relation, (first, second))
        return relation_test(relation, first, second, True, {fact}, self.shapes)["passed"]
