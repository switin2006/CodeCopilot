"""
Helpers for tasks that run without Docker: the smoke tasks (eval/smoke/tasks)
and the Polyglot tasks (eval/polyglot/tasks).

Every task is a folder with:
    task.md      what the agent is told
    meta.json    kind, difficulty, files involved, source
    repo/        starting code
    tests/       hidden tests, copied into hidden_tests/ when grading
    solution/    reference solution, overlaid on repo/
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
SMOKE_TASKS = EVAL_DIR / "smoke" / "tasks"
POLYGLOT_TASKS = EVAL_DIR / "polyglot" / "tasks"

# Hidden tests are copied here when grading, so they can't clash with tests the agent writes.
HIDDEN_TESTS_DIR = "hidden_tests"
REQUIRED_PARTS = ("task.md", "meta.json", "repo", "tests", "solution")


def task_ids(tasks_dir):
    tasks_dir = Path(tasks_dir)
    if not tasks_dir.exists():
        return []
    return sorted(p.name for p in tasks_dir.iterdir() if p.is_dir())


def load_meta(tasks_dir, task_id):
    return json.loads((Path(tasks_dir) / task_id / "meta.json").read_text(encoding="utf-8"))


def copy_repo(tasks_dir, task_id, workdir):
    """Copy a task's starting code into workdir."""
    shutil.copytree(Path(tasks_dir) / task_id / "repo", workdir, dirs_exist_ok=True)


def apply_solution(tasks_dir, task_id, workdir):
    """Overlay the reference solution files onto workdir."""
    shutil.copytree(Path(tasks_dir) / task_id / "solution", workdir, dirs_exist_ok=True)


def run_hidden_tests(tasks_dir, task_id, workdir, timeout=120):
    """Copy the hidden tests into workdir and run them. Returns (passed, output)."""
    workdir = Path(workdir)
    target = workdir / HIDDEN_TESTS_DIR
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(Path(tasks_dir) / task_id / "tests", target)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", HIDDEN_TESTS_DIR]
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout}s"
    return proc.returncode == 0, proc.stdout + proc.stderr


def verify(tasks_dir, task_id):
    """Problems with one task: it must fail on its starting code and pass with its solution."""
    task_dir = Path(tasks_dir) / task_id
    missing = [part for part in REQUIRED_PARTS if not (task_dir / part).exists()]
    if missing:
        return [f"missing {', '.join(missing)}"]
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        copy_repo(tasks_dir, task_id, tmp)
        passed, _ = run_hidden_tests(tasks_dir, task_id, tmp)
        if passed:
            problems.append("hidden tests already pass on the starting code")
    with tempfile.TemporaryDirectory() as tmp:
        copy_repo(tasks_dir, task_id, tmp)
        apply_solution(tasks_dir, task_id, tmp)
        passed, output = run_hidden_tests(tasks_dir, task_id, tmp)
        if not passed:
            tail = "\n".join(output.strip().splitlines()[-15:])
            problems.append(f"reference solution fails:\n{tail}")
    return problems


def verify_main(tasks_dir, ids):
    """Verify tasks and print a report. Returns a process exit code."""
    ids = ids or task_ids(tasks_dir)
    failed = 0
    for task_id in ids:
        problems = verify(tasks_dir, task_id)
        print(f"{'ok' if not problems else 'FAIL':4}  {task_id}")
        for problem in problems:
            print("      " + problem.replace("\n", "\n      "))
        failed += bool(problems)
    print(f"\n{len(ids) - failed}/{len(ids)} tasks verified")
    return 1 if failed else 0
