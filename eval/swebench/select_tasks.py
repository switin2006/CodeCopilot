"""
Choose the SWE-bench task sets and write them to JSON. Deterministic: the
same seed and datasets always give the same lists.

    training.json      8 SWE-bench Verified tasks labelled "<15 min fix",
                       none of them in Verified Mini, each from a different project
    heldout_mini.json  10 SWE-bench Verified Mini tasks, half Django, half Sphinx

The sets are kept small so everything runs on a laptop: each task needs its
own Docker image of about 4 GB. Change TRAINING_SIZE / HELDOUT_SIZE to scale up.

Tasks listed in excluded.json are left out, with the reason recorded there:
the grader can't judge them reliably (for example, their tests need internet
access). Both sets pick a replacement.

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
TRAINING_SIZE = 8
TRAINING_MAX_PER_REPO = 1
HELDOUT_SIZE = 10
HELDOUT_MAX_PER_REPO = 5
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


def round_robin(rows, size, max_per_repo):
    """Pick `size` rows, round-robin across repositories so no project dominates."""
    by_repo = defaultdict(list)
    for row in rows:
        by_repo[row["repo"]].append(row)
    rng = random.Random(SEED)
    for rows in by_repo.values():
        rows.sort(key=lambda r: r["instance_id"])
        rng.shuffle(rows)
    repos = sorted(by_repo)
    rng.shuffle(repos)

    chosen = []
    for round_ in range(max_per_repo):
        for repo in repos:
            if len(chosen) == size:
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
    skip = set(mini_ids) | set(excluded)
    training = round_robin(
        [r for r in verified if r["difficulty"] == "<15 min fix" and r["instance_id"] not in skip],
        TRAINING_SIZE, TRAINING_MAX_PER_REPO,
    )
    heldout = round_robin(
        [verified_by_id[i] for i in mini_ids if i not in excluded],
        HELDOUT_SIZE, HELDOUT_MAX_PER_REPO,
    )
    if len(training) != TRAINING_SIZE or len(heldout) != HELDOUT_SIZE:
        raise SystemExit(f"found {len(training)} training and {len(heldout)} held-out tasks")

    out = {
        "training.json": {
            "dataset": VERIFIED,
            "description": f"{TRAINING_SIZE} '<15 min fix' Verified tasks, not in Verified Mini, seed {SEED}",
            "tasks": sorted((summary(r, VERIFIED) for r in training), key=lambda t: t["instance_id"]),
        },
        "heldout_mini.json": {
            "dataset": VERIFIED,
            "description": (
                f"{HELDOUT_SIZE} of the {len(mini_ids)} SWE-bench Verified Mini tasks, "
                f"graded against SWE-bench Verified, seed {SEED}"
            ),
            "tasks": sorted((summary(r, MINI) for r in heldout), key=lambda t: t["instance_id"]),
        },
    }
    for name, data in out.items():
        (HERE / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        repos = sorted({t["repo"] for t in data["tasks"]})
        print(f"{name}: {len(data['tasks'])} tasks from {len(repos)} repos")


if __name__ == "__main__":
    main()
