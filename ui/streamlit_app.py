import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from langgraph.types import Command

from app.agent.graph import build_graph
from app.db.database import init_db, list_reviews, save_review, set_status
from app.github.git_ops import validate_resolutions
st.set_page_config(page_title="PR Conflict Resolver", page_icon="🤖", layout="wide")
st.title("🤖 PR Conflict Resolver")
init_db()


@st.cache_resource
def get_graph():
    return build_graph()


graph = get_graph()


def cfg(thread_id):
    return {"configurable": {"thread_id": thread_id}}


def load_review(tid):
    state = graph.get_state(cfg(tid))
    st.session_state.thread_id = tid
    st.session_state.hunks = state.values.get("hunks", [])
    st.session_state.done = False


# ---------- Sidebar: reviews waiting for a human ----------
st.sidebar.header("Waiting for approval")
if st.sidebar.button("🔄 Refresh"):
    st.rerun()
pending = list_reviews("pending")
if not pending:
    st.sidebar.caption("Nothing waiting.")
for thread_id, repo_name, pr_no, _status, _created in pending:
    if st.sidebar.button(f"{repo_name} #{pr_no}", key=f"pending-{thread_id}"):
        load_review(thread_id)

# ---------- Manual check ----------
with st.expander("Check a PR manually", expanded=True):
    repo = st.text_input("Repository (owner/name)", "VamsiKrishna-9/github-pr-agent")
    pr_number = st.number_input("PR number", min_value=1, value=5, step=1)
    if st.button("Check PR for conflicts"):
        tid = str(uuid.uuid4())
        with st.spinner("Checking the PR and preparing a resolution..."):
            try:
                graph.invoke({"repo": repo, "pr_number": int(pr_number)}, cfg(tid))
            except Exception as e:
                st.error(f"Failed: {e}")
            else:
                if graph.get_state(cfg(tid)).next:
                    save_review(tid, repo, int(pr_number), "pending")
                    load_review(tid)
                else:
                    st.success("No merge conflicts in this PR. Nothing to do.")

# ---------- Review panel ----------
if "thread_id" in st.session_state and not st.session_state.get("done"):
    tid = st.session_state.thread_id
    hunks = st.session_state.hunks
    st.subheader(f"Conflicts to resolve: {len(hunks)}")

    edited = {}
    for h in hunks:
        st.markdown(f"**{h['file']}** (conflict {h['id'] + 1})")
        c1, c2 = st.columns(2)
        c1.caption("PR branch version")
        c1.code(h["ours"])
        c2.caption("Base branch version")
        c2.code(h["theirs"])
        st.caption(f"AI explanation: {h['explanation']}")
        edited[str(h["id"])] = st.text_area(
            "Proposed resolution (you can edit it)", value=h["proposed"],
            key=f"{tid}-{h['id']}", height=120,
        )
        st.divider()

    col1, col2 = st.columns(2)
    if col1.button("✅ Approve & push to the PR branch"):
        workdir = graph.get_state(cfg(tid)).values.get("workdir")
        problems = validate_resolutions(workdir, hunks, edited)
        if problems:
            for p in problems:
                st.error(p)
            st.warning("Fix the proposal in the text box above (Python needs exact indentation), then click Approve again.")
        else:
            try:
                with st.spinner("Committing and pushing..."):
                    graph.invoke(Command(resume={"approved": True, "resolutions": edited}), cfg(tid))
                set_status(tid, "approved")
                st.session_state.done = True
                st.success("Done. The resolved merge commit was pushed to the PR branch.")
            except Exception as e:
                st.error(f"Push failed: {e}")