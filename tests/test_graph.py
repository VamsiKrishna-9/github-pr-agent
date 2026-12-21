from langgraph.graph import END

from app.agent.graph import after_check, after_prepare, after_review, build_graph


def test_graph_builds():
    assert build_graph() is not None


def test_no_conflicts_stops():
    assert after_check({"has_conflicts": False}) == END


def test_conflicts_continue():
    assert after_check({"has_conflicts": True}) == "prepare"


def test_no_hunks_goes_to_cleanup():
    assert after_prepare({"hunks": []}) == "cleanup"


def test_hunks_go_to_proposal():
    assert after_prepare({"hunks": [{"id": 0}]}) == "propose"


def test_decline_goes_to_cleanup():
    assert after_review({"approved": False}) == "cleanup"


def test_approve_goes_to_apply():
    assert after_review({"approved": True}) == "apply"