from app.github.git_ops import cleanup


def cleanup_node(state):
    if state.get("workdir"):
        cleanup(state["workdir"])
    return {"result": "declined or nothing to do"}