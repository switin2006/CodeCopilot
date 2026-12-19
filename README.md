<div align="center">

<img src="assets/ouro.svg" alt="Ouro icon: a golden snake forming a loop around a terminal prompt" width="140">

```
   ___    _   _   ____     ___
  / _ \  | | | | |  _ \   / _ \
 | | | | | | | | | |_) | | | | |
 | |_| | | |_| | |  _ <  | |_| |
  \___/   \___/  |_| \_\  \___/
```

### A terminal coding agent that is learning to improve itself

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Inference](https://img.shields.io/badge/Inference-OpenAI--compatible-FF6B00?style=flat-square)](#configuration)
[![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](#development)

**[Quick start](#quick-start)** · **[Tools](#tools)** · **[How it works](#how-it-works)** · **[Safety](#safety)** · **[Roadmap](#roadmap-self-improvement)**

</div>

---

**Ouro** is an autonomous coding agent that runs in your terminal. It plans work, reads and edits files, runs code, searches the web and hands sub-tasks to worker agents, using 13 native function-calling tools. Every file write, shell command and code run waits for your approval.

The next step is making it **improve itself**: a reflective loop where Ouro reads its own failed runs, proposes a fix to its prompts and tools, tests it on a benchmark, and keeps only the changes that measurably help. See the [roadmap](#roadmap-self-improvement).

> **Why "Ouro"?** It's short for *ouroboros*, the snake that eats its own tail: a loop that feeds on its own output.

---

## Quick start

**You need:** Python 3.10+ and an API key from one of these:
- [NVIDIA](https://build.nvidia.com): free, about 40 requests a minute, a smaller choice of models.
- [OpenRouter](https://openrouter.ai/keys): hundreds of models, mostly paid, and every response reports its cost.

**1. Install**

```bash
git clone https://github.com/switin2006/CodeCopilot.git ouro
cd ouro
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

**2. Add your API key.** Copy `.env.example` to `.env` in the install folder and set your key:

```dotenv
NVIDIA_API_KEY="nvapi-..."
# NVIDIA_MODEL="nvidia/nemotron-3.5-lightning-30b-a3b"   # the default

# or, with NVIDIA_API_KEY left out:
# OPENROUTER_API_KEY="sk-or-..."
# OPENROUTER_MODEL="deepseek/deepseek-v4.1-flash"   # the default; any OpenRouter model with tool support
```

`.env.example` lists every other setting, including how to use a custom OpenAI-compatible endpoint such as a local model server.

**3. Run it**

```bash
python cli.py                                  # work on the current folder
python cli.py --workdir D:\some\other\project  # work on another folder
python cli.py --persona coder                  # skip auto-routing
```

On Windows, `ouro.bat` runs it from any folder. Add the install folder to your user `PATH` to type `ouro` anywhere:

```powershell
[Environment]::SetEnvironmentVariable("PATH", [Environment]::GetEnvironmentVariable("PATH", "User") + ";C:\path\to\ouro", "User")
```

---

## Example session

```text
[19:24] ❯ Add a /health endpoint to app.py and test it

→ CODER persona

  🗺️  plan        action=create              ✓ done
  📖  read_file   file_path=app.py           ✓ done
  ────────────── ⚠ Approve edit_file? ──────────────
  file_path: app.py
  old_text: app = Flask(__name__)
  new_text: app = Flask(__name__) ...
    Allow? (y/N) ❯ y
  🔧  edit_file   file_path=app.py           ✓ done
  ────────────── ⚠ Approve bash_tool? ──────────────
  command: python -m pytest -q
    Allow? (y/N) ❯ y
  ⚡  bash_tool   command=python -m pytest   ✓ done

  ◯ Ouro: Added GET /health returning {"status": "ok"}; 4 tests pass.
```

---

## Tools

| | Tool | What it does | Asks first |
|---|---|---|:---:|
| 📂 | `list_files` | List a folder | |
| 🔍 | `glob_tool` | Find files by pattern, such as `**/*.py` | |
| 🔎 | `grep_tool` | Regex search across files | |
| 📖 | `read_file` | Read a file with line numbers, in chunks | |
| ✍️ | `write_file` | Create or overwrite a file | ✅ |
| 🔧 | `edit_file` | Replace an exact piece of text and show the diff | ✅ |
| ⚡ | `bash_tool` | Run a shell command | ✅ |
| 🐍 | `code_exec` | Run a Python snippet | ✅ |
| 🌐 | `web_search` | Instant answers from DuckDuckGo (limited coverage) | |
| 🌍 | `fetch_url` | Fetch a page and extract its text | |
| 🗺️ | `plan` | Create and track a step-by-step plan | |
| ❓ | `question_tool` | Ask you a clarifying question | |
| 🤖 | `spawn_agent` | Hand a sub-task to an isolated worker agent | |

Tools are loaded automatically: drop a function decorated with `@tool` into `tools/` and it appears on the next start.

---

## How it works

### The agent loop

```mermaid
flowchart TD
    A[User prompt] --> B[Add to memory]
    B --> C[Call the model with all tools]
    C --> D{Tool calls?}
    D -->|yes| E[Ask approval if needed, then run tools in parallel]
    E --> G[Plain-text results, long output shortened]
    G --> B
    D -->|no| F[Final answer + usage line]
```

- The loop ends when the model replies without tool calls.
- **Step limit:** the main agent gets 60 model calls per request and workers 30 (both configurable). At the limit, Ouro asks the model for a summary of what it did and what is left, instead of stopping silently.
- **Readable tool output:** tools return JSON for the terminal display, but the model gets plain text. Output longer than 12,000 characters keeps its start and end, with a note on what was cut.
- **Memory:** your latest request is always kept, and a tool call is never separated from its result. When the window fills up, older steps are shortened first (their output becomes a one-line note), and only then dropped.
- **Usage:** after each answer, a line shows model calls, tool calls, tokens, cost (when the provider reports it) and time.
- **Run logs:** every session writes a JSONL file to `runs/` with each model call and tool call, so you can see exactly what happened. Set `OURO_RUN_LOG_DIR=off` to turn this off. `python viewlog.py` lists them; `python viewlog.py latest --follow` shows messages, tool calls and outputs live.

### Workers

```mermaid
flowchart LR
    O[Main agent] -->|task + context| S[spawn_agent]
    S --> W1[Worker: coder]
    S --> W2[Worker: debugger]
    S --> W3[Worker: default]
    W1 -->|result| O
    W2 -->|result| O
    W3 -->|result| O
```

- Workers run the **same loop** as the main agent, with fresh memory and only the `context` the main agent passes them.
- Workers have every tool except `spawn_agent`, so they **can't spawn more workers**.
- Up to 4 tool calls, including workers, run **in parallel**.
- A worker's tool calls go through the **same approval check** as the main agent's.

### Personas

| Persona | Best for | Focus |
|---|---|---|
| **coder** | Building features and refactoring | Matches project conventions, updates and runs tests |
| **debugger** | Fixing bugs and tracing failures | Evidence first: reproduce, fix the root cause, verify |
| **default** | Questions and research | Reads the code or looks things up, then summarizes |

All personas share one working method: explore before changing anything, reproduce bugs, make the smallest change, verify with tests, and finish with a short summary. Each persona adds a short focus section on top.

By default every message is routed to a persona by a small classifier call, with a keyword fallback if that fails. Switching persona keeps the conversation. Use `--persona` to choose one yourself.

---

## Safety

- **Approval gate.** `write_file`, `edit_file`, `bash_tool` and `code_exec` show the full call and ask `y/N` before running, for the main agent and workers alike. Pressing Enter means **no**.
- **Approved commands are not sandboxed.** A shell command or Python snippet you approve can do anything your account can, so read it first.
- **Path sandbox.** File tools, including `glob_tool`, only work inside the project folder and reject `..` and symlink escapes.
- **Protected files.** `.env`, `.git/`, `id_rsa`, `node_modules/` and other hidden files are blocked for reading, searching and writing.
- **No runaway agents.** Turn limits, and workers can't spawn workers.

---

## Roadmap: self-improvement

The full plan is in **[docs/self-improvement-plan.md](docs/self-improvement-plan.md)**.

| Phase | What | Status |
|---|---|:---:|
| 0 | Fix bugs that would distort scores; add tests | ✅ Done |
| 1 | Task sets: 34 Aider Polyglot Python tasks (14 development, 20 held-out) and 8 SWE-bench Django tasks for the real-world score | ⏳ In progress |
| 2 | Runner and grader in Docker, model access, baseline score and cost | ⏳ Runner works, baseline next |
| 3 | Prompts stored as editable variants | ⬜ |
| 4 | Reflective loop (GEPA-style): learn from failed runs, keep what helps | ⬜ |
| 5 | Evolve tool code too (optional) | ⬜ |
| 6 | Held-out evaluation vs leaderboards and mini-SWE-agent, write-up | ⬜ |

Results will be reported on tasks the loop never sees while choosing changes.

---

## CLI commands

| Command | Action |
|---|---|
| `/help` | Show all commands |
| `/tools` | List loaded tools |
| `/clear` | Clear the conversation |
| `/persona <name>` | Switch to `coder`, `debugger` or `default` |
| `/cwd` | Show the working folder |
| `exit` / `quit` | Quit |

---

## Configuration

Settings live in `utils/config.py`. Set these in `.env` to override them:

| Variable | Default | Purpose |
|---|---|---|
| `NVIDIA_API_KEY` | — | API key for NVIDIA's free API; used whenever it is set |
| `NVIDIA_MODEL` | `nvidia/nemotron-3.5-lightning-30b-a3b` | Model on NVIDIA |
| `OPENROUTER_API_KEY` | — | API key for OpenRouter; used when no NVIDIA key is set |
| `OPENROUTER_MODEL` | `deepseek/deepseek-v4.1-flash` | Model on OpenRouter; ids contain a `/` |
| `OURO_PROVIDER_ORDER` | — | OpenRouter hosts to use, in order, with no fallback, e.g. `deepinfra,together` |
| `OPENAI_BASE_URL` / `OPENAI_API_KEY` | — | A custom OpenAI-compatible endpoint, used only when no NVIDIA or OpenRouter key is set |
| `MODEL_ID` | — | Model for the custom endpoint |
| `ROUTER_MODEL` | same as the main model | Persona classifier model |
| `OURO_CONTEXT_LIMIT` | `64000` | The model's context window, in tokens |
| `OURO_MAX_OUTPUT_TOKENS` | `8192` | Longest reply per model call |
| `OURO_TEMPERATURE` | `0.1` | Sampling temperature |
| `OURO_MAX_TURNS` | `60` | Model calls per request (main agent) |
| `OURO_WORKER_MAX_TURNS` | `30` | Model calls per task (workers) |
| `OURO_MAX_TOOL_OUTPUT` | `12000` | Longest tool output the model sees, in characters |
| `OURO_BASH_TIMEOUT_MS` | `120000` | Default timeout for shell commands |
| `OURO_DISABLED_TOOLS` | — | Comma-separated tools to hide, e.g. `web_search,fetch_url` |
| `OURO_RUN_LOG_DIR` | `runs/` in the install folder | Where run logs go; `off` turns them off |

Parallel tool calls (4) are set in code.

---

## Project structure

```
ouro/
├── cli.py              # Terminal UI and approval prompt
├── main.py             # Main agent
├── viewlog.py          # Shows run logs: messages, tool calls, outputs
├── tool_registry.py    # Loads tools, runs them, checks approval
├── ouro.bat            # Windows launcher
├── agents/
│   ├── core.py         # Agent loop shared by main agent and workers
│   ├── router.py       # Persona classifier
│   └── worker.py       # Worker agent (no spawning)
├── tools/              # 13 tools, loaded automatically
├── utils/
│   ├── config.py       # Settings and the AgentEvent type
│   ├── context.py      # Memory and token budgeting
│   ├── prompts.py      # Shared working method + persona focus
│   ├── llm.py          # Model client and provider options
│   ├── runlog.py       # JSONL run logs
│   ├── schema_helper.py# @tool decorator and JSON schemas
│   └── secure_fs.py    # Path sandbox and blocklist
├── tests/              # pytest suite
├── eval/               # Benchmark tasks, isolated runner and grading (see eval/README.md)
└── docs/
    └── self-improvement-plan.md
```

---

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests use a fake model, so they need no API key or network.

To set up and check the tasks in `eval/` (each must fail on its starting code and pass with its reference solution):

```bash
python eval/smoke/verify_tasks.py
python eval/polyglot/fetch_tasks.py
python eval/polyglot/verify_tasks.py
```

---

## Troubleshooting

**`401 Unauthorized`:** check that the right key for your backend is in `.env` and that no old `OPENAI_API_KEY` system variable is overriding it. Restart after editing `.env`.

**`Model ... is not available`:** the key can't use that `MODEL_ID`. Ask the provider which models your key can use and set one in `.env`.

**`needs payment or credit`:** the provider wants credit on the account before it answers (HTTP 402).

**`429 queue_exceeded`:** the provider's free tier is busy. Wait 30 seconds and retry, or set a smaller `MODEL_ID`.

---

## License

MIT. See [LICENSE](LICENSE).
