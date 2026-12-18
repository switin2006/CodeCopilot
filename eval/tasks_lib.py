"""Shared helpers for the evaluation task set in eval/tasks/."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
TASKS_DIR = EVAL_DIR / "tasks"
SPLITS_FILE = EVAL_DIR / "splits.json"

# Hidden tests are copied here when grading, so they can't clash with tests the agent writes.
HIDDEN_TESTS_DIR = "hidden_tests"
REQUIRED_PARTS = ("task.md", "meta.json", "repo", "tests", "solution")


def load_splits():
    return json.loads(SPLITS_FILE.read_text(encoding="utf-8"))


def task_ids():
    return sorted(p.name for p in TASKS_DIR.iterdir() if p.is_dir())


def load_meta(task_id):
    return json.loads((TASKS_DIR / task_id / "meta.json").read_text(encoding="utf-8"))


def copy_repo(task_id, workdir):
    """Copy a task's starting code into workdir."""
    shutil.copytree(TASKS_DIR / task_id / "repo", workdir, dirs_exist_ok=True)


def apply_solution(task_id, workdir):
    """Overlay the reference solution files onto workdir."""
    shutil.copytree(TASKS_DIR / task_id / "solution", workdir, dirs_exist_ok=True)


def run_hidden_tests(task_id, workdir, timeout=120):
    """Copy the hidden tests into workdir and run them. Returns (passed, output)."""
    workdir = Path(workdir)
    target = workdir / HIDDEN_TESTS_DIR
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(TASKS_DIR / task_id / "tests", target)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", HIDDEN_TESTS_DIR]
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout}s"
    return proc.returncode == 0, proc.stdout + proc.stderr
