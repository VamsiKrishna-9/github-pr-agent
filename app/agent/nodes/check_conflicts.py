from app.github.pr_info import get_pr_info


def check_conflicts_node(state):
    info = get_pr_info(state["repo"], state["pr_number"])
    has_conflicts = info["has_conflicts"]
    if has_conflicts and info["head_repo"] != state["repo"]:
        print("PR comes from a fork; pushing to forks is not supported. Skipping.")
        has_conflicts = False
    return {
        "head_ref": info["head_ref"],
        "base_ref": info["base_ref"],
        "head_repo": info["head_repo"],
        "has_conflicts": has_conflicts,
    }