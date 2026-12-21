import json
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request

from app.agent.graph import build_graph
from app.db.database import save_review
from app.utils.security import verify_signature

router = APIRouter()
graph = build_graph()
HANDLED_ACTIONS = {"opened", "synchronize", "reopened"}


def run_review(repo: str, pr_number: int, thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    try:
        graph.invoke({"repo": repo, "pr_number": pr_number}, config)
        waiting = bool(graph.get_state(config).next)   # paused for human approval?
        save_review(thread_id, repo, pr_number, "pending" if waiting else "no-conflicts")
        print(f"Review finished: {thread_id} -> {'waiting for approval' if waiting else 'no conflicts'}")
    except Exception as e:
        print(f"Review failed for {thread_id}: {e}")
        save_review(thread_id, repo, pr_number, "error")


@router.post("/webhook")
async def webhook(
    request: Request,
    background: BackgroundTasks,
    x_hub_signature_256: str | None = Header(None),
    x_github_event: str | None = Header(None),
):
    body = await request.body()
    if not verify_signature(body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid signature")

    if x_github_event == "ping":
        return {"message": "pong"}
    if x_github_event != "pull_request":
        return {"ignored": f"event {x_github_event}"}

    try:
        payload = json.loads(body)
        action = payload.get("action")
        repo = payload["repository"]["full_name"]
        pr_number = payload["pull_request"]["number"]
        sha = payload["pull_request"]["head"]["sha"][:7]
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        raise HTTPException(status_code=400, detail="Malformed payload")

    if action not in HANDLED_ACTIONS:
        return {"ignored": f"action {action}"}

    thread_id = f"{repo}#{pr_number}@{sha}"
    save_review(thread_id, repo, pr_number, "running")
    background.add_task(run_review, repo, pr_number, thread_id)
    return {"status": "queued", "thread_id": thread_id}