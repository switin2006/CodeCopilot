"""Checks on the smoke tasks in eval/smoke/.

The fast tests check structure. The full check (starting code fails, reference solution passes)
runs pytest twice per task, so it only runs when OURO_VERIFY_TASKS=1.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "eval"))

import tasklib  # noqa: E402

TASKS = tasklib.SMOKE_TASKS
TASK_IDS = tasklib.task_ids(TASKS)


def test_task_count_and_kinds():
    assert len(TASK_IDS) == 16
    kinds = {tasklib.load_meta(TASKS, t)["kind"] for t in TASK_IDS}
    assert kinds == {"bugfix", "feature"}


@pytest.mark.parametrize("task_id", TASK_IDS)
def test_task_structure(task_id):
    task_dir = TASKS / task_id
    for part in tasklib.REQUIRED_PARTS:
        assert (task_dir / part).exists(), part
    meta = tasklib.load_meta(TASKS, task_id)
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
    assert tasklib.verify(TASKS, task_id) == []


# ── Polyglot tasks (only if they have been downloaded) ─────────────

import json  # noqa: E402

POLYGLOT = tasklib.POLYGLOT_TASKS
SPLITS = json.loads((POLYGLOT.parent / "splits.json").read_text(encoding="utf-8"))


def test_polyglot_splits_are_disjoint_and_complete():
    development, heldout = set(SPLITS["development"]), set(SPLITS["heldout"])
    assert len(development) == 14 and len(heldout) == 20
    assert not development & heldout


@pytest.mark.skipif(not tasklib.task_ids(POLYGLOT), reason="run eval/polyglot/fetch_tasks.py first")
def test_polyglot_tasks_match_splits():
    assert set(tasklib.task_ids(POLYGLOT)) == set(SPLITS["development"]) | set(SPLITS["heldout"])
    for task_id in tasklib.task_ids(POLYGLOT):
        for part in tasklib.REQUIRED_PARTS:
            assert (POLYGLOT / task_id / part).exists(), (task_id, part)
