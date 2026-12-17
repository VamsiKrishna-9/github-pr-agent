import time
from github import Github
from app.config import GITHUB_TOKEN


def get_pr_info(repo_name: str, pr_number: int, retries: int = 6, wait: int = 3) -> dict:
    """Return PR details, including whether it has merge conflicts."""
    pr = Github(GITHUB_TOKEN).get_repo(repo_name).get_pull(pr_number)

    # GitHub calculates 'mergeable' in the background, so it can be None at first
    for _ in range(retries):
        if pr.mergeable is not None:
            break
        time.sleep(wait)
        pr.update()

    return {
        "head_ref": pr.head.ref,
        "base_ref": pr.base.ref,
        "head_repo": pr.head.repo.full_name,
        "mergeable": pr.mergeable,
        "mergeable_state": pr.mergeable_state,
        "has_conflicts": pr.mergeable_state == "dirty",
    }