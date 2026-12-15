from langgraph.graph import StateGraph, START, END
from app.db.checkpointer import get_checkpointer  

from app.agent.state import AgentState
from app.agent.nodes.fetch_pr import fetch_pr_node
from app.agent.nodes.analyze import analyze_node
from app.agent.nodes.human_review import human_review_node
from app.agent.nodes.apply_fix import apply_node


def route_after_review(state):
    return "apply" if state.get("approved") else END


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("fetch_pr", fetch_pr_node)
    g.add_node("analyze", analyze_node)
    g.add_node("human_review", human_review_node)
    g.add_node("apply", apply_node)

    g.add_edge(START, "fetch_pr")
    g.add_edge("fetch_pr", "analyze")
    g.add_edge("analyze", "human_review")
    g.add_conditional_edges("human_review", route_after_review, {"apply": "apply", END: END})
    g.add_edge("apply", END)

    return g.compile(checkpointer=get_checkpointer())