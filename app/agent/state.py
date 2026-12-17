from typing import TypedDict, List, Optional


class Hunk(TypedDict):
    id: int
    file: str
    ours: str          # version from the PR branch
    theirs: str        # version from the base branch (usually main)
    proposed: str      # AI's suggested resolution
    explanation: str


class AgentState(TypedDict, total=False):
    repo: str
    pr_number: int
    head_ref: str
    base_ref: str
    head_repo: str
    has_conflicts: bool
    workdir: str
    hunks: List[Hunk]
    approved: Optional[bool]
    resolutions: dict
    result: str