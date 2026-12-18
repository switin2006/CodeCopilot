# SWE-bench task sets

Real GitHub issues from SWE-bench Verified, graded by the official SWE-bench grader. See `docs/self-improvement-plan.md` for how each set is used.

| File | What | Used for |
|---|---|---|
| `training.json` | 8 Verified tasks labelled "<15 min fix", not in Verified Mini, one per project | The self-improvement loop runs, reflects on and selects with these |
| `heldout_mini.json` | 10 tasks from SWE-bench Verified Mini: 5 Django, 5 Sphinx | Final score, comparable with the HAL leaderboard. Never used to choose changes. |
| `excluded.json` | Tasks the grader can't judge reliably, with the reason | Left out of both sets |
| `checks/*.json` | Result of `check_tasks.py` for each task | Proof each task works |

## Files

- `select_tasks.py`: picks the tasks. Deterministic: the same seed always gives the same lists. Needs the `datasets` package (`.venv-eval`).
- `check_tasks.py`: checks every task with the official grader. With the real fix (gold patch) it must be resolved; with a patch that changes nothing relevant it must not be. Needs Docker.
- `grader.Dockerfile`: the grader runs in a Linux container, because on Windows it writes scripts with CRLF line endings and the wrong text encoding, which breaks them. `check_tasks.py` builds this image on first use. Pass `--native` to run the grader directly on Linux.

## Running the checks

```bash
python eval/swebench/check_tasks.py training.json heldout_mini.json
python eval/swebench/check_tasks.py training.json --only pallets__flask-5014
```

Grader logs go to `eval/swebench/.grader/`, which is not committed. Each task needs its own Docker image of about 4 GB, downloaded on first use, which is why the sets are small. Use `--workers 1` or `2` to keep the laptop cooler, and remove images you no longer need with `docker image rm`.

## Adding an exclusion

If a task fails with its real fix, record why in `excluded.json`, rerun `select_tasks.py` to pick a training replacement, and check the replacement with `check_tasks.py`.
