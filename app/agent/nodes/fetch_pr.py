from app.github.pr_fetcher import get_pr_diff


def fetch_pr_node(state):
    return {"diff": get_pr_diff(state["repo"], state["pr_number"])}