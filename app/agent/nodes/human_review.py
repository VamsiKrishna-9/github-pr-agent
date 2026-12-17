from langgraph.types import interrupt


def human_review_node(state):
    decision = interrupt({
        "message": "Approve or decline the proposed conflict resolutions",
        "hunks": state.get("hunks", []),
    })
    return {
        "approved": bool(decision.get("approved", False)),
        "resolutions": decision.get("resolutions", {}),
    }