# Polyglot tasks

The 34 Python exercises of the [Aider Polyglot benchmark](https://github.com/Aider-AI/polyglot-benchmark): the hardest problems from Exercism's Python track. They are what the self-improvement loop practises on. About 1 MB; attempts run in one small shared container (see `eval/README.md`).

The exercises are MIT-licensed (Exercism) and are downloaded from a pinned commit instead of being stored here.

## Setup

```bash
python eval/polyglot/fetch_tasks.py     # download and convert into eval/polyglot/tasks/
python eval/polyglot/verify_tasks.py    # each task must fail on its starter code and pass with its reference solution
```

All 34 tasks verify.

## How a task runs

Each task is converted into the same layout as the smoke tasks (see `eval/tasklib.py`):

- `task.md`: the exercise instructions, plus a note naming the file to implement
- `repo/`: the starter file, which is what the agent sees
- `tests/`: the exercise's tests, hidden from the agent and copied in only for grading
- `solution/`: Exercism's reference solution, used only to check the task itself

Unlike Aider's own benchmark, the agent never sees the tests and gets one attempt, so scores aren't directly comparable with the Aider leaderboard.

## Splits

`splits.json` holds a fixed, seeded split: 14 **training** tasks that the loop runs, reflects on and selects with, and 20 **held-out** tasks used only for the final before/after score.
