"""Check the task set: every task must fail on its starting code and pass with its reference solution.

Usage:
    python eval/verify_tasks.py            # all tasks
    python eval/verify_tasks.py slugify    # selected tasks
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tasks_lib import (  # noqa: E402
    REQUIRED_PARTS, TASKS_DIR, apply_solution, copy_repo, load_splits, run_hidden_tests, task_ids,
)


def check_splits():
    splits = load_splits()
    training, heldout = set(splits["training"]), set(splits["heldout"])
    problems = []
    if training & heldout:
        problems.append(f"in both splits: {sorted(training & heldout)}")
    missing = set(task_ids()) - training - heldout
    if missing:
        problems.append(f"in no split: {sorted(missing)}")
    unknown = (training | heldout) - set(task_ids())
    if unknown:
        problems.append(f"in a split but no task folder: {sorted(unknown)}")
    return problems


def verify(task_id):
    """Return a list of problems with one task (empty if it is fine)."""
    task_dir = TASKS_DIR / task_id
    missing = [part for part in REQUIRED_PARTS if not (task_dir / part).exists()]
    if missing:
        return [f"missing {', '.join(missing)}"]
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        copy_repo(task_id, tmp)
        passed, _ = run_hidden_tests(task_id, tmp)
        if passed:
            problems.append("hidden tests already pass on the starting code")
    with tempfile.TemporaryDirectory() as tmp:
        copy_repo(task_id, tmp)
        apply_solution(task_id, tmp)
        passed, output = run_hidden_tests(task_id, tmp)
        if not passed:
            tail = "\n".join(output.strip().splitlines()[-15:])
            problems.append(f"reference solution fails:\n{tail}")
    return problems


def main(argv):
    ids = argv or task_ids()
    split_problems = check_splits()
    for problem in split_problems:
        print(f"splits.json: {problem}")
    failed = 0
    for task_id in ids:
        problems = verify(task_id)
        print(f"{'ok' if not problems else 'FAIL':4}  {task_id}")
        for problem in problems:
            print("      " + problem.replace("\n", "\n      "))
        failed += bool(problems)
    print(f"\n{len(ids) - failed}/{len(ids)} tasks verified")
    return 1 if failed or split_problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
