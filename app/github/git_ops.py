import re
import shutil
import subprocess
import uuid
import ast
from pathlib import Path

from app.config import GITHUB_TOKEN

WORK_ROOT = Path(__file__).resolve().parent.parent.parent / "workspace"

CONFLICT_RE = re.compile(
    r"<<<<<<< [^\r\n]*\r?\n(.*?)^=======\r?\n(.*?)^>>>>>>> [^\r\n]*(?:\r?\n|$)",
    re.DOTALL | re.MULTILINE,
)


def _git(args, cwd, check=True):
    r = subprocess.run(
        ["git", "-c", "credential.helper=", *args], cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if check and r.returncode != 0:
        msg = (r.stderr or r.stdout).replace(GITHUB_TOKEN or "", "***")
        raise RuntimeError(f"git {args[0]} failed: {msg.strip()}")
    return r


def prepare_merge(repo, pr_number, head_ref, base_ref):
    """Clone the PR branch, merge the base branch into it, return conflict blocks."""
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    workdir = WORK_ROOT / f"{repo.replace('/', '_')}_pr{pr_number}_{uuid.uuid4().hex[:6]}"
    url = f"https://x-access-token:{GITHUB_TOKEN}@github.com/{repo}.git"

    _git(["clone", "-c", "core.autocrlf=false", "--branch", head_ref, url, str(workdir)], cwd=WORK_ROOT)
    _git(["config", "user.name", "PR Conflict Agent"], cwd=workdir)
    _git(["config", "user.email", "pr-agent@users.noreply.github.com"], cwd=workdir)
    _git(["fetch", "origin", base_ref], cwd=workdir)

    merge = _git(["merge", f"origin/{base_ref}", "--no-commit", "--no-ff"], cwd=workdir, check=False)
    if merge.returncode == 0:
        _git(["merge", "--abort"], cwd=workdir, check=False)
        return str(workdir), []

    files = _git(["diff", "--name-only", "--diff-filter=U"], cwd=workdir).stdout.splitlines()
    hunks, hid = [], 0
    for f in files:
        try:
            with open(workdir / f, encoding="utf-8", newline="") as fh:
                text = fh.read()
        except UnicodeDecodeError:
            continue  # binary files are not supported
        for m in CONFLICT_RE.finditer(text):
            hunks.append({"id": hid, "file": f, "ours": m.group(1), "theirs": m.group(2),
                          "proposed": "", "explanation": ""})
            hid += 1
    return str(workdir), hunks


def _merge_text(workdir, f, file_hunks, resolutions):
    with open(Path(workdir) / f, encoding="utf-8", newline="") as fh:
        text = fh.read()
    it = iter(file_hunks)

    def replace(_match):
        h = next(it)
        t = resolutions.get(str(h["id"]), h["proposed"])
        return t if (not t or t.endswith("\n")) else t + "\n"

    return CONFLICT_RE.sub(replace, text)


def validate_resolutions(workdir, hunks, resolutions):
    """Return a list of problems. An empty list means the result is safe to push."""
    by_file = {}
    for h in hunks:
        by_file.setdefault(h["file"], []).append(h)
    problems = []
    for f, file_hunks in by_file.items():
        new_text = _merge_text(workdir, f, file_hunks, resolutions)
        if "<<<<<<< " in new_text or ">>>>>>> " in new_text:
            problems.append(f"{f}: conflict markers are still present")
        if f.endswith(".py"):
            try:
                ast.parse(new_text)
            except SyntaxError as e:
                problems.append(f"{f}, line {e.lineno}: {e.msg}")
    return problems


def apply_and_push(workdir, head_ref, base_ref, hunks, resolutions):
    """Write the approved resolutions, commit the merge, push to the PR branch."""
    problems = validate_resolutions(workdir, hunks, resolutions)
    if problems:
        raise RuntimeError("; ".join(problems))

    by_file = {}
    for h in hunks:
        by_file.setdefault(h["file"], []).append(h)
    for f, file_hunks in by_file.items():
        new_text = _merge_text(workdir, f, file_hunks, resolutions)
        with open(Path(workdir) / f, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)

    _git(["add", *by_file.keys()], cwd=workdir)
    _git(["commit", "-m", f"Resolve merge conflicts with {base_ref} (approved by a human)"], cwd=workdir)
    _git(["push", "origin", f"HEAD:{head_ref}"], cwd=workdir)

def cleanup(workdir):
    shutil.rmtree(workdir, ignore_errors=True)