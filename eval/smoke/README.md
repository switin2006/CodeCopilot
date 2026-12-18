# Smoke tasks

16 small Python tasks for checking the runner and grader while they are built. Each runs in seconds, so bugs in the tooling show up cheaply. **They are not used for any score.** Scored tasks come from Aider Polyglot (`eval/polyglot`) and SWE-bench (`eval/swebench`).

## Layout

The helpers that copy a task, overlay its solution and run its hidden tests are in `eval/tasklib.py`, shared with the Polyglot tasks.

```
eval/smoke/
├── verify_tasks.py      # checks every task fails on its starting code and passes with its solution
└── tasks/<task_id>/
    ├── task.md          # what the agent is told
    ├── meta.json        # kind (bugfix/feature), difficulty, files involved
    ├── repo/            # starting code
    ├── tests/           # hidden tests, copied into hidden_tests/ when grading
    └── solution/        # reference solution, overlaid on repo/
```

## Tasks

| Task | Kind | Difficulty |
|---|---|---|
| slugify | bugfix | easy |
| merge-intervals | bugfix | easy |
| inventory | bugfix (2 files) | easy |
| binary-search | bugfix | easy |
| parse-duration | bugfix | medium |
| flatten-dict | bugfix | medium |
| meeting-conflicts | bugfix (2 files) | medium |
| bank-transfer | bugfix | medium |
| env-config | bugfix | medium |
| matrix-ops | feature | easy |
| lru-cache | feature | medium |
| csv-stats | feature | medium |
| build-order | feature | medium |
| roman-numerals | feature | medium |
| text-wrap | feature | medium |
| token-bucket | feature | hard |

## Checking the tasks

```bash
python eval/smoke/verify_tasks.py            # all tasks
python eval/smoke/verify_tasks.py slugify    # one task
```

Or with the test suite: `OURO_VERIFY_TASKS=1 python -m pytest -q`.
