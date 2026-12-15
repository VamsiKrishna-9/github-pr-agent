from app.github.commenter import post_comment


def apply_node(state):
    lines = [
        f"- **{f['severity'].upper()}** `{f['file']}`: {f['issue']}\n  Fix: {f['suggestion']}"
        for f in state["findings"]
    ]
    body = "🤖 **AI Review (approved by a human)**\n\n" + "\n".join(lines)
    post_comment(state["repo"], state["pr_number"], body)
    return {"report": body}