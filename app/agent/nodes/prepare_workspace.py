from app.github.git_ops import prepare_merge


def prepare_workspace_node(state):
    workdir, hunks = prepare_merge(
        state["repo"], state["pr_number"], state["head_ref"], state["base_ref"]
    )
    return {"workdir": workdir, "hunks": hunks}