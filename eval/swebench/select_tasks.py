"""
Choose the SWE-bench task sets and write them to JSON. Deterministic: the
same seed and datasets always give the same lists.

    training.json      20 SWE-bench Verified tasks labelled "<15 min fix",
                       none of them in Verified Mini, spread across repositories
    heldout_mini.json  the SWE-bench Verified Mini tasks

Tasks listed in excluded.json are left out, with the reason recorded there:
the grader can't judge them reliably (for example, their tests need internet
access). Training picks a replacement; held-out tasks are simply dropped, so
the held-out score is over fewer than 50 tasks.

Run with the grader environment (it needs the `datasets` package):
    .venv-eval\\Scripts\\python eval\\swebench\\select_tasks.py
"""
import json
import random
from collections import defaultdict
from pathlib import Path

from datasets import load_dataset

HERE = Path(__file__).resolve().parent
VERIFIED = "SWE-bench/SWE-bench_Verified"
MINI = "MariusHobbhahn/swe-bench-verified-mini"
SEED = 20261218
TRAINING_SIZE = 20
MAX_PER_REPO = 4
EXCLUDED_FILE = HERE / "excluded.json"


def load_excluded():
    if not EXCLUDED_FILE.exists():
        return {}
    return json.loads(EXCLUDED_FILE.read_text(encoding="utf-8"))


def summary(row, source):
    return {
        "instance_id": row["instance_id"],
        "repo": row["repo"],
        "created_at": row["created_at"],
        "difficulty": row.get("difficulty"),
        "source": source,
    }


def pick_training(verified, excluded):
    """Round-robin across repositories so no single project dominates."""
    by_repo = defaultdict(list)
    for row in verified:
        if row["difficulty"] == "<15 min fix" and row["instance_id"] not in excluded:
            by_repo[row["repo"]].append(row)
    rng = random.Random(SEED)
    for rows in by_repo.values():
        rows.sort(key=lambda r: r["instance_id"])
        rng.shuffle(rows)
    repos = sorted(by_repo)
    rng.shuffle(repos)

    chosen = []
    for round_ in range(MAX_PER_REPO):
        for repo in repos:
            if len(chosen) == TRAINING_SIZE:
                return chosen
            if round_ < len(by_repo[repo]):
                chosen.append(by_repo[repo][round_])
    return chosen


def main():
    verified = load_dataset(VERIFIED, split="test")
    mini = load_dataset(MINI, split="test")
    verified_by_id = {row["instance_id"]: row for row in verified}
    mini_ids = sorted(mini["instance_id"])

    missing = [i for i in mini_ids if i not in verified_by_id]
    if missing:
        raise SystemExit(f"Mini tasks not found in Verified: {missing}")

    excluded = load_excluded()
    training = pick_training(verified, set(mini_ids) | set(excluded))
    kept_mini = [i for i in mini_ids if i not in excluded]
    if len(training) != TRAINING_SIZE:
        raise SystemExit(f"only found {len(training)} training tasks")

    out = {
        "training.json": {
            "dataset": VERIFIED,
            "description": f"{TRAINING_SIZE} '<15 min fix' Verified tasks, not in Verified Mini, seed {SEED}",
            "tasks": sorted((summary(r, VERIFIED) for r in training), key=lambda t: t["instance_id"]),
        },
        "heldout_mini.json": {
            "dataset": VERIFIED,
            "description": (
                f"SWE-bench Verified Mini, graded against SWE-bench Verified: "
                f"{len(kept_mini)} of {len(mini_ids)} tasks (the rest are in excluded.json)"
            ),
            "tasks": [summary(verified_by_id[i], MINI) for i in kept_mini],
        },
    }
    for name, data in out.items():
        (HERE / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        repos = sorted({t["repo"] for t in data["tasks"]})
        print(f"{name}: {len(data['tasks'])} tasks from {len(repos)} repos")


if __name__ == "__main__":
    main()
