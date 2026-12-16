# 🤖 GitHub PR Review Agent

An AI agent that reviews GitHub pull requests and posts its findings **only after a human approves them**. It reads a PR diff, uses an LLM to find bugs, security problems, and style issues, then pauses so a person can review, untick, or reject each finding before anything is posted.

Built with LangGraph, Groq, PyGithub, SQLite, and Streamlit. Every tool used is free.

## Features

- Fetches the diff of any pull request in a repository you have access to
- Detects bugs, security risks, and style issues with an LLM (Groq)
- **Human-in-the-loop approval:** the workflow pauses until you approve or reject
- Per-finding control: untick any finding you don't want posted
- Posts the approved findings as a comment on the PR
- Saves paused runs in SQLite, so approval can happen later
- Two ways to run it: a terminal script or a Streamlit web page

## How it works

```
fetch_pr → analyze → human_review ──approved──→ apply (post comment) → END
                          │
                          └──rejected──→ END
```

| Step | What it does |
|------|--------------|
| `fetch_pr` | Downloads the PR diff through the GitHub API |
| `analyze` | Sends the diff to the LLM and parses its findings as JSON |
| `human_review` | Pauses the graph with LangGraph `interrupt` and waits for a decision |
| `apply` | Posts the approved findings as a PR comment |

## Tech stack

| Area | Tool |
|------|------|
| Agent workflow | LangGraph |
| LLM | Groq (`openai/gpt-oss-20b` by default) |
| GitHub API | PyGithub |
| State storage | SQLite (LangGraph checkpointer) |
| UI | Streamlit |
| Language | Python 3.10+ |

## Project structure

```
github-pr-agent/
├── app/
│   ├── config.py                 # Loads environment variables
│   ├── agent/
│   │   ├── graph.py              # LangGraph workflow
│   │   ├── state.py              # Shared agent state
│   │   ├── nodes/                # fetch_pr, analyze, human_review, apply_fix
│   │   └── prompts/analyze.txt   # LLM review prompt
│   ├── github/
│   │   ├── pr_fetcher.py         # Reads PR diffs
│   │   └── commenter.py          # Posts PR comments
│   ├── llm/provider.py           # Groq client
│   └── db/checkpointer.py        # SQLite state storage
├── ui/streamlit_app.py           # Approval web page
├── run_cli.py                    # Terminal version
├── requirements.txt
└── .env.example
```

Some other folders and files (webhook, tools, tests) are placeholders for planned features.

## Setup

### 1. Clone and create an environment (Windows CMD)

```bat
git clone https://github.com/VamsiKrishna-9/github-pr-agent.git
cd github-pr-agent
python -m venv git_agent
git_agent\Scripts\activate
pip install -r requirements.txt
```

### 2. Get your free API keys

- **Groq API key:** https://console.groq.com/keys
- **GitHub token:** Settings → Developer settings → Personal access tokens

For a fine-grained token, select only the repository you want to review, then set:

| Permission | Access |
|------------|--------|
| Pull requests | **Read and write** |
| Issues | **Read and write** |
| Contents | Read-only |

(PR comments are posted through the Issues API, so both write permissions are needed.)

### 3. Create your `.env` file

Copy `.env.example` to `.env` and fill it in:

```
GITHUB_TOKEN=your_github_token
GROQ_API_KEY=your_groq_key
GROQ_MODEL=openai/gpt-oss-20b
```

`.env` is listed in `.gitignore`. Never commit it.

> Groq changes its available models often. To see which ones your key can use:
> ```bat
> python -c "import os; from dotenv import load_dotenv; load_dotenv(); from groq import Groq; [print(m.id) for m in Groq().models.list().data]"
> ```

## Usage

### Option A: Terminal

Edit the repo and PR number in `run_cli.py`, then run:

```bat
python run_cli.py
```

The agent prints its findings and asks `Approve and post to the PR? (y/n)`.

### Option B: Web UI

```bat
streamlit run ui/streamlit_app.py
```

Enter the repository and PR number, click **Analyze PR**, untick any findings you don't want, then click **Approve & post selected** or **Reject**.

Run both commands from the project root (the folder containing `app/`).

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `404 Not Found` on the PR | The PR number doesn't exist yet. Open a PR on GitHub first. |
| `GroqError: api_key must be set` | `GROQ_API_KEY` is missing or misspelled in `.env`. |
| `model_not_found` | The model was retired. List current models (command above) and update `GROQ_MODEL`. |
| `403 Resource not accessible by personal access token` | The token has read-only access. Set **Pull requests** and **Issues** to Read and write, then click **Update**. |
| `'app' is not a package` in Streamlit | Don't name a script `app.py` inside `ui/`. Use `streamlit_app.py`. |

## Roadmap

- [x] PR diff analysis with an LLM
- [x] Human approval before posting
- [x] SQLite-saved runs
- [x] Streamlit approval UI with per-finding selection
- [ ] FastAPI webhook to start reviews automatically when a PR opens
- [ ] Generate code fixes as GitHub "suggested changes"
- [ ] Inline comments on specific lines
- [ ] Unit tests and CI

## Contributing

Work on a feature branch and open a pull request. The agent can review its own PRs.

```bat
git checkout -b feature/your-change
```

## License

Add a license of your choice (for example MIT) before sharing the project publicly.# small change 
