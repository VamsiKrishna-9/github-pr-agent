from langgraph.graph import StateGraph, START, END

from app.agent.state import AgentState
from app.agent.nodes.check_conflicts import check_conflicts_node
from app.agent.nodes.prepare_workspace import prepare_workspace_node
from app.agent.nodes.propose_resolution import propose_resolution_node
from app.agent.nodes.human_review import human_review_node
from app.agent.nodes.apply_resolution import apply_node
from app.agent.nodes.cleanup import cleanup_node
from app.db.checkpointer import get_checkpointer


def after_check(state):
    return "prepare" if state.get("has_conflicts") else END


def after_prepare(state):
    return "propose" if state.get("hunks") else "cleanup"


def after_review(state):
    return "apply" if state.get("approved") else "cleanup"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("check_conflicts", check_conflicts_node)
    g.add_node("prepare", prepare_workspace_node)
    g.add_node("propose", propose_resolution_node)
    g.add_node("human_review", human_review_node)
    g.add_node("apply", apply_node)
    g.add_node("cleanup", cleanup_node)

    g.add_edge(START, "check_conflicts")
    g.add_conditional_edges("check_conflicts", after_check, {"prepare": "prepare", END: END})
    g.add_conditional_edges("prepare", after_prepare, {"propose": "propose", "cleanup": "cleanup"})
    g.add_edge("propose", "human_review")
    g.add_conditional_edges("human_review", after_review, {"apply": "apply", "cleanup": "cleanup"})
    g.add_edge("apply", END)
    g.add_edge("cleanup", END)

    return g.compile(checkpointer=get_checkpointer())