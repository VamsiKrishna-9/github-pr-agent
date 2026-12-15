from typing import TypedDict, List, Optional


class Finding(TypedDict):
    file: str
    severity: str      # low / medium / high
    issue: str
    suggestion: str


class AgentState(TypedDict, total=False):
    repo: str          # "owner/repo"
    pr_number: int
    diff: str
    findings: List[Finding]
    approved: Optional[bool]
    report: str