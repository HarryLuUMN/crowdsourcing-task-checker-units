"""Metadata for explicit, independently selectable criterion tests."""


def criterion_case(task_id, criterion_id, outcome):
    """Label a normal unittest method without wrapping or generating its body."""
    if outcome not in {"pass", "fail"}:
        raise ValueError("A criterion case must be labelled pass or fail.")

    def decorate(method):
        method.criterion_task = task_id
        method.criterion_id = criterion_id
        method.criterion_outcome = outcome
        return method

    return decorate
