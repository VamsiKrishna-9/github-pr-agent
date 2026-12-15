from github import Github
from app.config import GITHUB_TOKEN


def get_pr_diff(repo_name: str, pr_number: int) -> str:
    pr = Github(GITHUB_TOKEN).get_repo(repo_name).get_pull(pr_number)
    parts = [f"### {f.filename}\n{f.patch or ''}" for f in pr.get_files()]
    return "\n\n".join(parts)