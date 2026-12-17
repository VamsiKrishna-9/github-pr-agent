from app.github.git_ops import apply_and_push, cleanup
from app.github.commenter import post_comment


def apply_node(state):
    apply_and_push(
        state["workdir"], state["head_ref"], state["base_ref"],
        state["hunks"], state.get("resolutions", {}),
    )
    files = sorted({h["file"] for h in state["hunks"]})
    lines = [f"- `{h['file']}`: {h['explanation']}" for h in state["hunks"]]
    body = (
        f"🤖 **Merge conflicts resolved** (approved by a human) by merging "
        f"`{state['base_ref']}` into `{state['head_ref']}`.\n\n"
        f"Files: {', '.join(f'`{f}`' for f in files)}\n\n" + "\n".join(lines)
    )
    post_comment(state["repo"], state["pr_number"], body)
    cleanup(state["workdir"])
    return {"result": "pushed"}