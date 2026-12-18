# Evaluation task set

16 small Python **smoke tasks** for checking the runner while it is built. They are not used for any score: scored tasks come from SWE-bench Verified and SWE-rebench (see `docs/self-improvement-plan.md`).

The agent must never see this folder. When a task runs, only `repo/` is copied into the agent's workspace. The hidden tests are copied in afterwards, into `hidden_tests/`, to grade the result.

## Layout

```
eval/
├── splits.json          # 10 training and 6 held-out task ids
├── tasks_lib.py         # helpers: copy a task, overlay the solution, run hidden tests
├── verify_tasks.py      # checks every task fails on its starting code and passes with its solution
└── tasks/<task_id>/
    ├── task.md          # what the agent is told
    ├── meta.json        # kind (bugfix/feature), difficulty, files involved
    ├── repo/            # starting code
    ├── tests/           # hidden tests
    └── solution/        # reference solution, overlaid on repo/
```

## Tasks

| Task | Kind | Difficulty | Split |
|---|---|---|---|
| slugify | bugfix | easy | training |
| parse-duration | bugfix | medium | training |
| inventory | bugfix (2 files) | easy | training |
| binary-search | bugfix | easy | training |
| flatten-dict | bugfix | medium | training |
| meeting-conflicts | bugfix (2 files) | medium | training |
| lru-cache | feature | medium | training |
| csv-stats | feature | medium | training |
| build-order | feature | medium | training |
| matrix-ops | feature | easy | training |
| merge-intervals | bugfix | easy | held-out |
| bank-transfer | bugfix | medium | held-out |
| env-config | bugfix | medium | held-out |
| roman-numerals | feature | medium | held-out |
| text-wrap | feature | medium | held-out |
| token-bucket | feature | hard | held-out |

Both splits mix bug fixes and features, and easy and harder tasks. The held-out tasks are only used for the final score, never to choose or reflect on changes.

## Checking the tasks

```bash
python eval/verify_tasks.py            # all tasks
python eval/verify_tasks.py slugify    # one task
```

Or as part of the test suite: `OURO_VERIFY_TASKS=1 python -m pytest -q`.

## Adding a task

1. Create `tasks/<task_id>/` with the five parts above. Keep the brief in `task.md` free of any mention of the tests.
2. Add the id to one split in `splits.json`.
3. Run `python eval/verify_tasks.py <task_id>`.
