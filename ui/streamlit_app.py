import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from langgraph.types import Command

from app.agent.graph import build_graph
from app.db.database import init_db, list_reviews, save_review, set_status

st.set_page_config(page_title="PR Review Agent", page_icon="🤖")
st.title("🤖 PR Review Agent")

init_db()


@st.cache_resource
def get_graph():
    return build_graph()


graph = get_graph()


def cfg(thread_id):
    return {"configurable": {"thread_id": thread_id}}


# ---------- Sidebar: reviews waiting for approval ----------
st.sidebar.header("Pending reviews")
if st.sidebar.button("🔄 Refresh"):
    st.rerun()

pending = list_reviews("pending")
if not pending:
    st.sidebar.caption("Nothing waiting.")
for thread_id, repo_name, pr_no, _status, created in pending:
    if st.sidebar.button(f"{repo_name} #{pr_no}", key=f"pending-{thread_id}"):
        state = graph.get_state(cfg(thread_id))
        st.session_state.thread_id = thread_id
        st.session_state.findings = state.values.get("findings", [])
        st.session_state.done = False

# ---------- Manual run ----------
with st.expander("Analyze a PR manually"):
    repo = st.text_input("Repository (owner/name)", "VamsiKrishna-9/github-pr-agent")
    pr_number = st.number_input("PR number", min_value=1, value=1, step=1)
    if st.button("Analyze PR"):
        thread_id = str(uuid.uuid4())
        with st.spinner("Analyzing..."):
            result = graph.invoke({"repo": repo, "pr_number": int(pr_number)}, cfg(thread_id))
        interrupts = result.get("__interrupt__", [])
        save_review(thread_id, repo, int(pr_number), "pending")
        st.session_state.thread_id = thread_id
        st.session_state.findings = interrupts[0].value["findings"] if interrupts else []
        st.session_state.done = False

# ---------- Review panel ----------
if "thread_id" in st.session_state and not st.session_state.get("done"):
    tid = st.session_state.thread_id
    findings = st.session_state.findings
    st.subheader(f"Review: {tid}")

    if not findings:
        st.success("No issues found.")
        set_status(tid, "no-issues")
        st.session_state.done = True
    else:
        selected = []
        for i, f in enumerate(findings):
            label = f"[{f['severity'].upper()}] {f['file']}: {f['issue']}"
            if st.checkbox(label, value=True, key=f"{tid}-{i}"):
                selected.append(i)
            st.caption(f"Suggested fix: {f['suggestion']}")

        col1, col2 = st.columns(2)
        if col1.button("✅ Approve & post selected"):
            graph.invoke(Command(resume={"approved": True, "selected": selected}), cfg(tid))
            set_status(tid, "approved")
            st.session_state.done = True
            st.success("Posted to the PR.")
        if col2.button("❌ Reject"):
            graph.invoke(Command(resume={"approved": False}), cfg(tid))
            set_status(tid, "rejected")
            st.session_state.done = True
            st.info("Rejected. Nothing was posted.")