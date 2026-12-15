from langgraph.types import Command
from app.agent.graph import build_graph

graph = build_graph()
config = {"configurable": {"thread_id": "pr-test-1"}}

result = graph.invoke(
    {"repo": "VamsiKrishna-9/github-pr-agent", "pr_number": 1},
    config,
)

for item in result.get("__interrupt__", []):
    for f in item.value["findings"]:
        print(f"[{f['severity']}] {f['file']}: {f['issue']}")

answer = input("\nApprove and post to the PR? (y/n): ")
graph.invoke(Command(resume={"approved": answer.strip().lower() == "y"}), config)
print("Done.")