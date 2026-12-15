import sys
import uuid
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from langgraph.types import Command
from app.agent.graph import build_graph

st.set_page_config(page_title="PR Review Agent", page_icon="🤖")
st.title("🤖 PR Review Agent")


@st.cache_resource
def get_graph():
    return build_graph()


graph = get_graph()

repo = st.text_input("Repository (owner/name)", "VamsiKrishna-9/github-pr-agent")
pr_number = st.number_input("PR number", min_value=1, value=1, step=1)

if st.button("Analyze PR"):
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    with st.spinner("Fetching the PR and analyzing it..."):
        result = graph.invoke({"repo": repo, "pr_number": int(pr_number)}, config)
    interrupts = result.get("__interrupt__", [])
    st.session_state.thread_id = thread_id
    st.session_state.findings = interrupts[0].value["findings"] if interrupts else []
    st.session_state.done = False

if "thread_id" in st.session_state and not st.session_state.get("done"):
    findings = st.session_state.findings
    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    if not findings:
        st.success("No issues found.")
    else:
        st.subheader("Findings (untick any you don't want posted)")
        selected = []
        for i, f in enumerate(findings):
            label = f"[{f['severity'].upper()}] {f['file']}: {f['issue']}"
            if st.checkbox(label, value=True, key=f"{st.session_state.thread_id}-{i}"):
                selected.append(i)
            st.caption(f"Suggested fix: {f['suggestion']}")

        col1, col2 = st.columns(2)
        if col1.button("✅ Approve & post selected"):
            graph.invoke(Command(resume={"approved": True, "selected": selected}), config)
            st.session_state.done = True
            st.success("Posted to the PR.")
        if col2.button("❌ Reject"):
            graph.invoke(Command(resume={"approved": False}), config)
            st.session_state.done = True
            st.info("Rejected. Nothing was posted.")