# 🤖 PR Merge Conflict Resolver Agent

An AI agent that resolves merge conflicts in GitHub pull requests, **but only after a human approves**. When a PR has conflicts, the agent finds them, proposes a resolution for each one, and pauses. You review (and can edit) the proposals, then approve or decline. Nothing is pushed until you approve.

Built with LangGraph, Groq, PyGithub, SQLite, FastAPI, and Streamlit. Every tool used is free.


## How it works

<p align="center">
  <img src="docs/images/pr-agent-workflow.svg" alt="End-to-end workflow of the PR conflict resolver agent" width="900">
</p>

```
PR opened or updated
        │
        ▼
Does the PR have conflicts? ── no ──► stop
        │ yes
        ▼
Clone the PR branch, merge the base branch into it, find the conflict blocks
        │
        ▼
LLM proposes a resolution for each block
        │
        ▼
👤 HUMAN REVIEW: compare both versions, edit the proposal, then approve or decline
        │
        ├── approve ──► safety checks ──► commit the merge, push it to the PR branch, comment on the PR
        └── decline ──► delete the temporary copy, nothing changes on GitHub
```

The agent never merges the PR itself. It only adds a conflict-resolving merge commit to the PR branch. You or your teammate still click **Merge pull request**.

## Features

- Detects merge conflicts using GitHub's mergeable status
- Reproduces the conflict locally and extracts every conflict block, in one or many files
- Proposes a merged result for each block with an LLM (Groq)
- Human-in-the-loop approval: see both versions side by side and edit the proposal
- Safety checks before any push: proposals are re-indented to match the surrounding code, leftover conflict markers are rejected, and Python files that would not compile are blocked
- Pushes the resolution to the PR branch and posts a summary comment
- Saved runs in SQLite, so approval can happen later
- Two ways to run: manually from a web page, or automatically through a webhook
- Unit tests and a CI workflow

## Tech stack

| Area | Tool |
|------|------|
| Agent workflow | LangGraph |
| LLM | Groq (`openai/gpt-oss-20b` by default) |
| GitHub API | PyGithub |
| Git operations | `git` command line |
| Webhook server | FastAPI + Uvicorn |
| State storage | SQLite (LangGraph checkpointer) |
| Approval UI | Streamlit |
| Local webhook relay | smee.io (free) |
| Tests / CI | pytest, GitHub Actions |

## Project structure

```
github-pr-agent/
├── app/
│   ├── main.py                     # FastAPI app
│   ├── config.py                   # Loads environment variables
│   ├── api/
│   │   ├── webhook.py              # Receives GitHub pull_request events
│   │   └── health.py
│   ├── agent/
│   │   ├── graph.py                # LangGraph workflow
│   │   ├── state.py                # Shared agent state
│   │   └── nodes/
│   │       ├── check_conflicts.py      # Does the PR have conflicts?
│   │       ├── prepare_workspace.py    # Clone, merge, extract conflict blocks
│   │       ├── propose_resolution.py   # LLM proposes a fix per block
│   │       ├── human_review.py         # Pauses until a human decides
│   │       ├── apply_resolution.py     # Validate, commit, push after approval
│   │       └── cleanup.py              # Delete the temporary clone
│   ├── github/
│   │   ├── pr_info.py              # PR details and conflict status
│   │   ├── git_ops.py              # Clone, merge, validate, apply, push
│   │   └── commenter.py            # Posts PR comments
│   ├── llm/provider.py             # Groq client
│   ├── db/                         # SQLite database and checkpointer
│   └── utils/security.py           # Webhook signature check
├── ui/streamlit_app.py             # Approval web page
├── tests/                          # Unit tests
├── scripts/make_conflict.sh        # Creates a sample conflict for testing
├── .github/workflows/ci.yml        # Runs the tests on every push and PR
├── docs/                           # Screenshots
├── requirements.txt
└── .env.example
```

## Setup

### 1. Clone and install

```bat
git clone https://github.com/VamsiKrishna-9/github-pr-agent.git
cd github-pr-agent
python -m venv git_agent
git_agent\Scripts\activate
pip install -r requirements.txt
```

In Git Bash, activate the environment with `source git_agent/Scripts/activate`. Git must be installed and on your PATH, because the agent runs `git` commands.

### 2. Get your free keys

- **Groq API key:** https://console.groq.com/keys
- **GitHub fine-grained token:** Settings → Developer settings → Personal access tokens → Fine-grained tokens

Select only the repository you want to use, then set:

| Permission | Access | Why |
|------------|--------|-----|
| Contents | **Read and write** | Clone the repo and push the resolution |
| Pull requests | **Read and write** | Read PR status |
| Issues | **Read and write** | Post the summary comment (PR comments use the Issues API) |

Click **Update** or **Generate token** to save. Permission changes apply immediately.

### 3. Create your `.env` file

Copy `.env.example` to `.env` and fill it in:

```
GITHUB_TOKEN=your_github_token
GROQ_API_KEY=your_groq_key
GROQ_MODEL=openai/gpt-oss-20b
WEBHOOK_SECRET=a_long_random_string
```

Generate the webhook secret with:

```bat
python -c "import secrets; print(secrets.token_hex(32))"
```

`.env` is listed in `.gitignore`. Never commit it.

> Groq changes its available models often. To list the ones your key can use:
> ```bat
> python -c "import os; from dotenv import load_dotenv; load_dotenv(); from groq import Groq; [print(m.id) for m in Groq().models.list().data]"
> ```

## Usage

### Option A: Manual (simplest)

```bat
streamlit run ui/streamlit_app.py
```

1. Enter the repository (`owner/name`) and the PR number.
2. Click **Check PR for conflicts**.
3. For each conflict, compare the **PR branch version** and the **base branch version**, then read the AI's explanation.
4. Edit the proposed resolution if needed. Python needs exact indentation, and the page shows an error instead of pushing code with a syntax error.
5. Click **✅ Approve & push to the PR branch** or **❌ Decline**.

### Option B: Automatic (webhook)

Reviews start by themselves when a PR is opened, reopened, or updated. Use three terminals in the project folder.

```bat
:: Terminal 1: server
git_agent\Scripts\activate
uvicorn app.main:app --port 8000

:: Terminal 2: relay (GitHub cannot reach localhost directly)
npx smee-client --url https://smee.io/YOUR_CHANNEL --target http://localhost:8000/webhook

:: Terminal 3: approval page
git_agent\Scripts\activate
streamlit run ui/streamlit_app.py
```

Webhook settings on GitHub (repo → Settings → Webhooks → Add webhook):

| Field | Value |
|-------|-------|
| Payload URL | Your smee.io channel URL |
| Content type | `application/json` |
| Secret | The same value as `WEBHOOK_SECRET` |
| Events | Only **Pull requests** |

PRs with conflicts then appear under **Waiting for approval** in the page's sidebar. Click **Refresh**, open one, and approve or decline.

## Try it with a sample conflict

In Git Bash, from the project folder:

```bash
bash scripts/make_conflict.sh demo1
```

The script pushes a small calculator file (`examples/demo1.py`) to `main` and creates two branches that change the same lines differently. Then:

1. On GitHub, open a PR for `demo1-a` and **merge it**.
2. Open a PR for `demo1-b` and **don't merge it**. GitHub shows "This branch has conflicts".
3. Run the agent on the `demo1-b` PR (manually, or let the webhook pick it up).
4. Review the two proposals, approve, and merge the PR. The conflict is gone.

Use a new name each time (`demo2`, `demo3`, and so on).

## Run the tests

```bat
pip install pytest httpx
python -m pytest -q
```

The tests need no API keys or internet access. The same tests run in GitHub Actions on every push and pull request.

## Limits

- Only PRs from branches in the same repository are supported. PRs from forks are skipped.
- Binary files, and delete or rename conflicts, are not handled.
- The AI's proposal is a suggestion. Always read it before approving. The syntax check only covers Python files.
- One approval applies to all conflicts in the PR. You can edit any proposal first.
- Very large files or many conflict blocks may hit Groq's free-tier rate limits.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `git clone failed ... Authentication failed` | The token needs **Contents: Read and write**. |
| `403 Resource not accessible by personal access token` | Set **Pull requests**, **Issues**, and **Contents** to Read and write, then click **Update**. |
| "No merge conflicts in this PR" for a PR that has them | GitHub may still be computing. Wait a few seconds and retry, and check the PR number. |
| `model_not_found` | The model was retired. List current models (command above) and update `GROQ_MODEL`. |
| `401 Invalid signature` in the webhook | `WEBHOOK_SECRET` in `.env` must match the secret on GitHub. Restart the server after changing it. |
| Git keeps asking for an `x-access-token` login | Remove the saved `git:https://github.com` entry in Windows Credential Manager, then sign in again with your browser. |
| `'app' is not a package` | Don't name a script `app.py` inside `ui/`. |

## Roadmap

- [x] Conflict detection
- [x] LLM-proposed resolutions
- [x] Human approve, edit, or decline
- [x] Push the resolution to the PR branch
- [x] Webhook trigger and pending-review list
- [x] Safety checks (re-indent, block syntax errors)
- [x] Unit tests and CI
- [x] Remove the unused code-review files
- [ ] Support PRs from forks
- [ ] Re-check the PR after the push and report the result
- [ ] Host it so it does not need a laptop and a relay

## Contributing

Work on a feature branch and open a pull request. CI runs the tests on every PR.

```bat
git checkout -b feature/your-change
```

## License

Add a license of your choice (for example MIT) before sharing the project publicly.