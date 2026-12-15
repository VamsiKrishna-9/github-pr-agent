from langgraph.types import interrupt


def human_review_node(state):
    decision = interrupt({
        "message": "Review these findings before posting to the PR",
        "findings": state.get("findings", []),
    })

    approved = bool(decision.get("approved", False))
    selected = decision.get("selected")  # list of indexes, or None for "all"
    findings = state.get("findings", [])

    if selected is not None:
        findings = [f for i, f in enumerate(findings) if i in selected]

    return {"approved": approved and bool(findings), "findings": findings}