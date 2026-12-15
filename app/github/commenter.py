from github import Github, GithubException
from app.config import GITHUB_TOKEN


def post_comment(repo_name: str, pr_number: int, body: str) -> None:
    try:
        pr = Github(GITHUB_TOKEN).get_repo(repo_name).get_pull(pr_number)
        pr.create_issue_comment(body)
        print("Comment posted successfully.")
    except GithubException as e:
        print(f"GitHub refused the comment ({e.status}): {e.data.get('message')}")
        print("Check token permissions: Pull requests + Issues must be Read and write.")
        raise