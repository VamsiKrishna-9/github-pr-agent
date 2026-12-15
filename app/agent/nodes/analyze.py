import json
import re
from pathlib import Path
from app.llm.provider import get_llm

PROMPT = (Path(__file__).parent.parent / "prompts" / "analyze.txt").read_text()


def analyze_node(state):
    prompt = PROMPT.replace("{diff}", state["diff"][:12000])
    response = get_llm().invoke(prompt)
    text = re.sub(r"```json|```", "", response.content).strip()
    try:
        findings = json.loads(text)
    except json.JSONDecodeError:
        findings = []
    return {"findings": findings}