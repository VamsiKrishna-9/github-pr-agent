import re
import textwrap

from app.llm.provider import get_llm

PROMPT = """You are resolving a git merge conflict.
File: {file}

Version from the PR branch:
{ours}
Version from the base branch ({base}):
{theirs}
Write the merged code that keeps the intent of BOTH changes.
Reply in exactly this format and nothing else:
<explanation>one or two short sentences</explanation>
<resolved>
merged code only, with no conflict markers
</resolved>"""


def _parse(text):
    exp = re.search(r"<explanation>(.*?)</explanation>", text, re.DOTALL)
    res = re.search(r"<resolved>\r?\n?(.*?)</resolved>", text, re.DOTALL)
    return (exp.group(1).strip() if exp else ""), (res.group(1) if res else None)


def _indent_of(text):
    for line in text.splitlines():
        if line.strip():
            return line[: len(line) - len(line.lstrip())]
    return ""


def _fix_indent(proposed, reference):
    """Give the proposal the same indentation as the lines it replaces."""
    body = textwrap.dedent(proposed)
    return textwrap.indent(body, _indent_of(reference), lambda line: line.strip() != "")


def propose_resolution_node(state):
    llm = get_llm()
    out = []
    for h in state["hunks"]:
        resp = llm.invoke(PROMPT.format(
            file=h["file"], base=state["base_ref"], ours=h["ours"], theirs=h["theirs"]))
        explanation, resolved = _parse(resp.content)
        if resolved is None or "<<<<<<<" in resolved or ">>>>>>>" in resolved:
            resolved = h["ours"]
            explanation = "The AI answer could not be used, so this defaults to the PR branch version."

        # NEW: copy the indentation of the lines being replaced
        resolved = _fix_indent(resolved, h["ours"] or h["theirs"])

        if resolved and not resolved.endswith("\n"):
            resolved += "\n"
        out.append({**h, "proposed": resolved, "explanation": explanation})
    return {"hunks": out}