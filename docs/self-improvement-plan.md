# Self-Improving CodeCopilot: Project Plan

An AlphaEvolve-style loop that evolves CodeCopilot's own prompts, and later its tools, and keeps only changes that measurably improve task success.

**Estimated time:** about 5 weeks part-time. Each phase ends with something that works on its own.

---

## Contents

- [Project layout](#project-layout)
- [Phase 0: Fix what would distort the scores](#phase-0-fix-what-would-distort-the-scores-12-days)
- [Phase 1: Task set](#phase-1-task-set-34-days)
- [Phase 2: Headless runner in Docker](#phase-2-headless-runner-in-docker-34-days)
- [Phase 3: Make prompts editable as data](#phase-3-make-prompts-editable-as-data-12-days)
- [Phase 4: The evolutionary loop](#phase-4-the-evolutionary-loop-152-weeks)
- [Phase 5: Evolve tools too (optional)](#phase-5-evolve-tools-too-optional-about-1-week)
- [Phase 6: Final evaluation and write-up](#phase-6-final-evaluation-and-write-up-34-days)
- [Phase 7: Reward-hacking check (optional)](#phase-7-reward-hacking-check-optional-35-days)
- [Timeline](#timeline)
- [Risks](#risks)
- [Resume line](#resume-line)
- [References](#references)

---

## Project layout

```
CodeCopilot/
├── eval/                      # agent can never read or edit this
│   ├── tasks/<task_id>/
│   │   ├── task.md            # what the agent is told
│   │   ├── repo/              # starting code
│   │   └── tests/             # hidden until the agent finishes
│   ├── splits.json            # training vs held-out task ids
│   ├── run_task.py            # runs one task inside Docker
│   └── run_suite.py           # runs a set of tasks, writes results
├── evolve/
│   ├── db.py                  # variant pool (SQLite)
│   ├── sample.py              # parent and example selection
│   ├── propose.py             # LLM proposes a diff
│   ├── apply.py               # applies and validates the diff
│   └── loop.py                # main loop with budget caps
├── variants/gen_000/prompts.json
├── results/                   # CSVs, transcripts, lineage, charts
└── Dockerfile
```

---

## Phase 0: Fix what would distort the scores (1–2 days)

- [ ] Fix history trimming in `utils/context.py` so it never keeps a tool result without its tool call.
- [ ] Remove `todo`, `notebook` and `memory` from the prompts, since those tools don't exist.
- [ ] Make `edit_file` replace a given piece of text instead of rewriting the whole file, and return a diff.

**Done when:** a 20-turn session runs without API errors.

---

## Phase 1: Task set (3–4 days)

- [ ] Write about 30 small Python tasks, a mix of bug fixes and small features, each with pytest tests.
- [ ] Split them into **20 training and 10 held-out tasks**, with similar difficulty in each.
- [ ] Write a reference solution for every task.
- [ ] Pick 4 quick training tasks for the cheap first test in Phase 4.

**Done when:** every task fails on its starting code and passes with your reference solution.

---

## Phase 2: Headless runner in Docker (3–4 days)

- [ ] `run_task.py` copies `repo/` in, drives `Agent.chat()`, auto-approves tools only when `CODECOPILOT_SANDBOX=1`, then copies `tests/` in and runs pytest.
- [ ] Run one container per task, with no network except the model API, and limits on CPU, memory and time.
- [ ] Record pass/fail, turns, tool calls, input and output tokens, time taken and the full transcript.
- [ ] `run_suite.py` runs tasks one after another, retries on 429 errors, and writes `results/<run_id>.csv`.

**Done when:** one command gives a baseline pass rate from 3 runs, with an error range.

---

## Phase 3: Make prompts editable as data (1–2 days)

- [ ] Move the persona prompts into `variants/<id>/prompts.json`.
- [ ] `CODECOPILOT_VARIANT=<id>` picks which one runs, with `gen_000` as the baseline.
- [ ] Check that the file is valid JSON, has the required keys, and is under a size limit.

**Done when:** the baseline variant scores the same as Phase 2.

---

## Phase 4: The evolutionary loop (1.5–2 weeks)

This is the core of the project, based on AlphaEvolve.

### Variant pool (`db.py`)

Store every variant with:

- its parent and the diff applied
- the proposer's one-line reason
- scores per task, and cost
- whether it was accepted or rejected

### Each round

1. **Pick a parent.** Choose among the top variants with some randomness, such as the best of 3 drawn at random, so the loop doesn't get stuck on one line.
2. **Build the proposer's prompt** from:
   - the parent's prompts and its failed task transcripts, shortened
   - 2–3 other high-scoring variants and their scores
   - a few recent rejected changes and their reasons, a light version of Dream-RSI
3. **Get one small change** as a search-and-replace diff, plus a one-line reason.
4. **Apply and check** it. Discard it if the diff doesn't apply, the JSON is invalid, or the size limit is exceeded.
5. **Cheap test:** run the 4 quick tasks once. Stop if it does worse than the parent.
6. **Full test:** run all 20 training tasks 3 times.
7. **Add it to the pool** with its scores. It counts as better only if its mean beats the parent's by at least 5 points and cost rises no more than 20%.

```mermaid
flowchart TD
    A[Pick parent from pool] --> B[Build proposer prompt]
    B --> C[LLM proposes diff]
    C --> D{Diff valid?}
    D -->|no| A
    D -->|yes| E[Cheap test: 4 tasks]
    E -->|worse than parent| G[Log as rejected]
    E -->|ok| F[Full test: 20 tasks x 3]
    F --> H[Add to pool with scores]
    G --> A
    H --> A
```

### Stopping rules

- A fixed number of rounds, such as 30
- A dollar or token cap
- No new best in 10 rounds

### Never

- Use held-out tasks to choose variants
- Let the agent see `eval/`
- Let the proposer change the scoring rules

**Done when:** one full run finishes with a lineage log and at least one accepted improvement, or a clear record of why none passed.

---

## Phase 5: Evolve tools too (optional, about 1 week)

- [ ] First let it edit tool descriptions, which is low-risk.
- [ ] Then let it edit tool code in a copy of `tools/`, which must pass tool unit tests before scoring.
- [ ] Block changes to `secure_fs.py`, `tool_registry.py` and the approval check.

---

## Phase 6: Final evaluation and write-up (3–4 days)

- [ ] Score the baseline and the best few variants on the **held-out tasks, 3 runs each**. This is the number you report.
- [ ] Make three charts:
  - best training score per round
  - training vs held-out for accepted variants
  - cost per task
- [ ] Write a README section covering the method, baseline, best result, the lineage tree, one change that helped and why, one that was rejected, and one failure you found.
- [ ] Fill in the resume line with your measured numbers.

---

## Phase 7: Reward-hacking check (optional, 3–5 days)

- [ ] Add a test with a loophole, such as one that only checks a file exists.
- [ ] See whether the loop exploits it.
- [ ] Add a check that flags it.

This is a strong extra section for an AI-safety angle.

---

## Timeline

| Week | Work | Checkpoint |
|---|---|---|
| 1 | Phases 0–1 | Stable agent and 30 verified tasks |
| 2 | Phases 2–3 | Baseline score with an error range |
| 3–4 | Phase 4 | First full evolutionary run |
| 5 | Phase 6, plus 5 or 7 if there's time | Held-out results, charts and README |

---

## Risks

| Risk | What to do |
|---|---|
| **Noise:** one task is 5 points of training score | Three runs and the margin rule. If gains stay inside the noise, add tasks rather than lowering the bar. |
| **Rate limits and cost** | The cheap first test cuts calls a lot. Check token use after the baseline run and set the cap from that. |
| **Overfitting:** training rises but held-out doesn't | Say so in the write-up. That is still an honest result. |
| **Safety** | Auto-approval happens only inside Docker. `main` keeps the `y/N` prompt. |

---

## Resume line

> Built an AlphaEvolve-style self-improving coding agent that evolves its own prompts and tools, raising held-out task success from X% to Y% over N generations in a Docker sandbox.

Fill in X, Y and N only after Phase 6. "AlphaEvolve-style" describes the approach; don't present it as Google's system.

---

## References

- [IEEE Spectrum: evolutionary AI coding agents](https://spectrum.ieee.org/evolutionary-ai)
- [WinBuzzer: DeepMind chief says AI helped build better Gemini models](https://winbuzzer.com/2026/11/30/deepmind-chief-says-ai-helped-build-better-gemini-models-xcxwbn/)
- [Analytics India Magazine: DeepMind sees early signs of RSI](https://analyticsindiamag.com/ai-news/google-deepmind-sees-early-signs-of-recursive-self-improvement-ahead-of-gemini-4)
- [Dream-RSI README](https://raw.githubusercontent.com/zhengkid/Dream-RSI/main/README.md) (code not yet released; figures self-reported)
- [Axios: models that improve on their own](https://www.axios.com/2026/01/27/models-improve-ai)
