"""Checks on the evaluation task set in eval/.

The fast tests check structure. The full check (starting code fails, reference solution passes)
runs pytest once per task twice, so it only runs when OURO_VERIFY_TASKS=1.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "eval"))

import tasks_lib  # noqa: E402
import verify_tasks  # noqa: E402

TASK_IDS = tasks_lib.task_ids()


def test_task_count_and_splits():
    splits = tasks_lib.load_splits()
    assert len(TASK_IDS) == 16
    assert len(splits["training"]) == 10
    assert len(splits["heldout"]) == 6
    assert verify_tasks.check_splits() == []


def test_splits_mix_kinds():
    splits = tasks_lib.load_splits()
    for name in ("training", "heldout"):
        kinds = {tasks_lib.load_meta(t)["kind"] for t in splits[name]}
        assert kinds == {"bugfix", "feature"}, name


@pytest.mark.parametrize("task_id", TASK_IDS)
def test_task_structure(task_id):
    task_dir = tasks_lib.TASKS_DIR / task_id
    for part in tasks_lib.REQUIRED_PARTS:
        assert (task_dir / part).exists(), part
    meta = tasks_lib.load_meta(task_id)
    assert meta["kind"] in {"bugfix", "feature"}
    assert meta["difficulty"] in {"easy", "medium", "hard"}
    for name in meta["files"]:
        assert (task_dir / "repo" / name).is_file(), name
    solution_files = {p.relative_to(task_dir / "solution") for p in (task_dir / "solution").rglob("*.py")}
    assert solution_files, "solution is empty"
    for path in solution_files:
        assert (task_dir / "repo" / path).is_file(), f"solution adds a file not in repo: {path}"
    assert list((task_dir / "tests").glob("test_*.py")), "no hidden tests"
    brief = (task_dir / "task.md").read_text(encoding="utf-8")
    assert brief.startswith("# ")
    assert "hidden" not in brief.lower()


@pytest.mark.skipif(os.environ.get("OURO_VERIFY_TASKS") != "1", reason="set OURO_VERIFY_TASKS=1 to run")
@pytest.mark.parametrize("task_id", TASK_IDS)
def test_task_fails_then_passes(task_id):
    assert verify_tasks.verify(task_id) == []
