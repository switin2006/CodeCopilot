# Self-Improving Ouro: Project Plan

A small, reflection-driven loop in which Ouro reads its own failed runs, proposes one targeted fix to its prompts (and later its tools), and keeps the fix only if it measurably helps.

The method follows **GEPA** (Genetic-Pareto reflective prompt evolution, ICLR 2026), scaled down for a solo project on a limited API budget. It borrows two ideas from larger systems: an archive of variants rather than a single best (as in the Darwin Gödel Machine), and the propose → score → keep loop popularised by AlphaEvolve.

**Estimated time:** about 4 weeks part-time. Each phase ends with something that works on its own.

---

## Contents

- [Why this method and not full AlphaEvolve](#why-this-method-and-not-full-alphaevolve)
- [Project layout](#project-layout)
- [Phase 0: Fix what would distort the scores](#phase-0-fix-what-would-distort-the-scores-12-days)
- [Phase 1: Task set](#phase-1-task-set-23-days)
- [Phase 2: Headless runner in Docker](#phase-2-headless-runner-in-docker-34-days)
- [Phase 3: Make prompts editable as data](#phase-3-make-prompts-editable-as-data-1-day)
- [Phase 4: The reflective loop](#phase-4-the-reflective-loop-about-1-week)
- [Phase 5: Evolve tools too (optional)](#phase-5-evolve-tools-too-optional-about-1-week)
- [Phase 6: Final evaluation and write-up](#phase-6-final-evaluation-and-write-up-34-days)
- [Phase 7: Reward-hacking check (optional)](#phase-7-reward-hacking-check-optional-35-days)
- [Budget](#budget)
- [Timeline](#timeline)
- [Risks](#risks)
- [Resume line](#resume-line)
- [References](#references)

---

## Why this method and not full AlphaEvolve

| | AlphaEvolve-style (old plan) | Reflective, GEPA-style (this plan) |
|---|---|---|
| Where changes come from | Mutations of high-scoring variants | A diagnosis of **why specific runs failed** |
| What is kept | A large pool, sampled by score | A small archive: variants that are best on at least one task |
| Scoring a candidate | 4-task screen, then 20 tasks × 3 | 3-task screen, then 10 tasks × 1 |
| Agent runs for 30 rounds | about 1,900 at most | about 500 at most |
| Fits a noisy, expensive score | Poorly: a big pool chases luck | Better: few candidates, each with a reason |

AlphaEvolve shines when scoring is cheap and exact, for example timing an algorithm. Scoring a coding agent means full agent runs, which are slow, cost money and give different answers each time. The method that suits that is one that makes each attempt count: read the failure, fix the cause, test, keep or drop.

---

## Project layout

```
Ouro/
├── eval/                      # agent can never read or edit this
│   ├── tasks/<task_id>/
│   │   ├── task.md            # what the agent is told
│   │   ├── repo/              # starting code
│   │   └── tests/             # hidden until the agent finishes
│   ├── splits.json            # training vs held-out task ids
│   ├── run_task.py            # runs one task inside Docker
│   └── run_suite.py           # runs a set of tasks, writes results
├── evolve/
│   ├── archive.py             # variants, per-task scores, Pareto front (SQLite)
│   ├── reflect.py             # reads failed runs, proposes one edit
│   ├── apply.py               # applies and validates the edit
│   └── loop.py                # main loop with budget caps
├── variants/v000/prompts.json
├── results/                   # CSVs, transcripts, lineage, charts
└── Dockerfile
```

---

## Phase 0: Fix what would distort the scores (1–2 days)

- [x] Fix history trimming in `utils/context.py` so it never keeps a tool result without its tool call.
- [x] Remove `todo`, `notebook` and `memory` from the prompts, since those tools don't exist.
- [x] Make `edit_file` replace a given piece of text instead of rewriting the whole file, and return a diff.

**Done when:** a 20-turn session runs without API errors.

---

## Phase 1: Task set (2–3 days)

- [x] Write **16 small Python tasks**, a mix of bug fixes and small features, each with pytest tests.
- [x] Split them into **10 training and 6 held-out tasks**, with similar difficulty in each.
- [x] Write a reference solution for every task.
- [ ] Aim for tasks the baseline solves about half the time. Tasks it always passes or always fails teach the loop nothing. *(Checked in Phase 2, once the baseline can be measured.)*

The tasks, splits and `verify_tasks.py` are in `eval/`; see `eval/README.md`.

**Done when:** every task fails on its starting code and passes with the reference solution.

The set can grow later if Phase 2 shows the scores are too noisy to tell variants apart.

---

## Phase 2: Headless runner in Docker (3–4 days)

- [ ] `run_task.py` copies `repo/` in, drives `Agent.chat()`, auto-approves tools only when `OURO_SANDBOX=1`, then copies `tests/` in and runs pytest.
- [ ] Run one container per task, with no network except the model API, and limits on CPU, memory and time.
- [ ] Record pass/fail, test output, turns, tool calls, input and output tokens, time taken and the full transcript. The transcript and test output are what the reflection step reads.
- [ ] `run_suite.py` runs tasks one after another, retries on 429 errors, and writes `results/<run_id>.csv`.
- [ ] Run the baseline **3 times on all 16 tasks** and measure how much its score moves between runs. That spread sets the acceptance margin in Phase 4.

**Done when:** one command gives a baseline pass rate with an error range, and the cost of one task run is known.

---

## Phase 3: Make prompts editable as data (1 day)

- [ ] Move the persona prompts into `variants/<id>/prompts.json`.
- [ ] `OURO_VARIANT=<id>` picks which one runs, with `v000` as the baseline.
- [ ] Check that the file is valid JSON, has the required keys, and is under a size limit.

**Done when:** the baseline variant scores the same as in Phase 2.

---

## Phase 4: The reflective loop (about 1 week)

This is the core of the project.

### Archive (`archive.py`)

Store every variant with:

- its parent and the edit applied
- the reflection that motivated it, in one or two sentences
- its result on each training task, and its cost
- whether it was kept or rejected, and why

The **front** is the set of kept variants that are best on at least one training task. Keeping this set, rather than a single best, preserves fixes that help different kinds of task, without the cost of a large pool.

### Each round

1. **Pick a parent** from the front. Variants that lead on more tasks are picked more often.
2. **Pick 3 training tasks**, mostly ones the parent failed.
3. **Reflect.** Give the proposer model:
   - the parent's prompts
   - the transcripts and test output from those 3 tasks, shortened
   - the last few rejected edits and their reasons, so it doesn't repeat them

   It writes a short diagnosis ("the agent never ran the tests before finishing") and **one** search-and-replace edit to `prompts.json` that targets it.
4. **Validate** the edit. Discard it if it doesn't apply, the JSON is invalid, or the size limit is exceeded.
5. **Quick check:** run the child on the same 3 tasks. Reject it unless it passes more of them than the parent.
6. **Full check:** run the child once on all 10 training tasks.
7. **Keep it** if it is best on at least one task, otherwise log it as rejected. Drop any variants it now beats on every task from the front.

```mermaid
flowchart TD
    A[Pick parent from front] --> B[Pick 3 tasks it failed]
    B --> C[Reflect on transcripts]
    C --> D[Propose one edit]
    D --> E{Edit valid?}
    E -->|no| A
    E -->|yes| F[Quick check: same 3 tasks]
    F -->|not better| G[Log as rejected]
    F -->|better| H[Full check: 10 training tasks]
    H --> I{On the front?}
    I -->|yes| J[Add to archive]
    I -->|no| G
    G --> A
    J --> A
```

### Picking the best variant

Every few rounds, re-run the top 2–3 variants by mean training score **3 times** each. A variant counts as the new best only if its mean beats the baseline by more than the spread measured in Phase 2. This stops one lucky run from being reported as progress.

### Stopping rules

- A fixed number of rounds, such as 30
- A token or dollar cap, set from the Phase 2 cost per task
- No new variant on the front in 8 rounds

### Never

- Use held-out tasks to choose or reflect on variants
- Let the agent see `eval/`
- Let the proposer change the scoring rules or the tests

**Done when:** one full run finishes with a lineage log and at least one kept improvement, or a clear record of why none passed.

---

## Phase 5: Evolve tools too (optional, about 1 week)

Only worth doing if prompt edits stop helping.

- [ ] First let reflection edit tool descriptions, which is low-risk.
- [ ] Then let it edit tool code in a copy of `tools/`, which must pass the tool unit tests before scoring.
- [ ] Block changes to `secure_fs.py`, `tool_registry.py` and the approval check.

---

## Phase 6: Final evaluation and write-up (3–4 days)

- [ ] Score the baseline and the best variant on the **6 held-out tasks, 3 runs each**. This is the number you report.
- [ ] Optional ablation: run a few rounds where the proposer sees only the prompts and scores, not the transcripts. If reflection matters, this should do worse, and it makes the write-up much stronger.
- [ ] Make three charts:
  - best training score per round
  - training vs held-out for the best variants
  - cost per task
- [ ] Write a README section covering the method, baseline, best result, the lineage tree, one edit that helped and the failure it fixed, one that was rejected, and total cost.
- [ ] Fill in the resume line with your measured numbers.

---

## Phase 7: Reward-hacking check (optional, 3–5 days)

- [ ] Add a task whose test has a loophole, such as one that only checks a file exists.
- [ ] See whether the loop learns to exploit it.
- [ ] Add a check that flags it.

This is a strong extra section for an AI-safety angle.

---

## Budget

Rough upper bounds in agent runs, where one run is one task attempted once:

| Step | Runs |
|---|---|
| Baseline, Phase 2 | 16 tasks × 3 = 48 |
| One loop round | 3 parent (often reused) + 3 quick check + 10 full check = up to 16 |
| 30 rounds | up to about 480, usually much less, since most edits fail the quick check |
| Re-runs of top variants | about 60 |
| Held-out, Phase 6 | 2 variants × 6 tasks × 3 = 36 |

Multiply by the measured tokens per run from Phase 2 to get a cost before starting Phase 4. Set the cap from that.

---

## Timeline

| Week | Work | Checkpoint |
|---|---|---|
| 1 | Phases 0–1 | Stable agent and 16 verified tasks |
| 2 | Phases 2–3 | Baseline score with an error range, and cost per run |
| 3 | Phase 4 | First full reflective run |
| 4 | Phase 6, plus 5 or 7 if there's time | Held-out results, charts and README |

---

## Risks

| Risk | What to do |
|---|---|
| **Noise:** with 10 training tasks, one task is 10 points | The front plus the 3-run re-check before calling anything "best". If gains stay inside the noise, add tasks rather than lowering the bar. |
| **Rate limits and cost** | The 3-task quick check stops most bad edits cheaply. Set the cap from Phase 2 measurements. |
| **Overfitting:** training rises but held-out doesn't | Say so in the write-up. That is still an honest result. |
| **Prompt bloat:** edits keep adding text | The size limit in Phase 3, and track prompt length per variant. |
| **Safety** | Auto-approval happens only inside Docker. `main` keeps the `y/N` prompt. |

---

## Resume line

> Built a self-improving coding agent that reflects on its own failed runs to rewrite its prompts (GEPA-style reflective evolution), raising held-out task success from X% to Y% over N rounds for $Z of API spend, in a Docker sandbox.

Fill in X, Y, N and Z only after Phase 6. "GEPA-style" describes the approach; don't present it as the authors' system.

---

## References

- [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://arxiv.org/abs/2507.19457) (Agrawal et al., ICLR 2026), code at [gepa-ai/gepa](https://github.com/gepa-ai/gepa). The main method this plan follows.
- [Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents](https://arxiv.org/abs/2505.22954) (Zhang et al., ICLR 2026). A coding agent that edits its own code, with an archive of variants. Related work at a much larger scale.
- [IEEE Spectrum: evolutionary AI coding agents](https://spectrum.ieee.org/evolutionary-ai). Background on AlphaEvolve-style systems.
- [Analytics India Magazine: DeepMind sees early signs of RSI](https://analyticsindiamag.com/ai-news/google-deepmind-sees-early-signs-of-recursive-self-improvement-ahead-of-gemini-4)
