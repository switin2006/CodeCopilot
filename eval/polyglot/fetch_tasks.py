"""
Download the Python exercises of the Aider Polyglot benchmark and turn each
one into an Ouro task folder (see eval/tasklib.py) in eval/polyglot/tasks/.

The exercises come from Exercism's Python track (MIT license), as selected by
Aider's Polyglot benchmark. They are downloaded from a pinned commit rather
than stored in this repository. About 1 MB; no Docker needed.

Usage:
    python eval/polyglot/fetch_tasks.py            # download and convert
    python eval/polyglot/verify_tasks.py           # check every task
"""
import io
import json
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE / "tasks"
REPO = "Aider-AI/polyglot-benchmark"
COMMIT = "7e0611e77b54e2dea774cdc0aa00cf9f7ed6144f"
PREFIX = "python/exercises/practice/"

# Aider tells the model the same thing about the starter files.
FOOTER = (
    "\n\n---\n\n"
    "Implement this in {files}. Keep the names of existing functions and classes, "
    "because tests and other code use them. Use only the Python standard library."
)


def download(dest):
    url = f"https://codeload.github.com/{REPO}/tar.gz/{COMMIT}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = resp.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        members = [m for m in tar.getmembers() if PREFIX in m.name and (m.isfile() or m.isdir())]
        tar.extractall(dest, members=members, filter="data")
    roots = list(Path(dest).iterdir())
    return roots[0] / PREFIX


def convert(exercise_dir, out_dir):
    config = json.loads((exercise_dir / ".meta" / "config.json").read_text(encoding="utf-8"))
    files = config["files"]
    solution_files, test_files, example_files = files["solution"], files["test"], files["example"]
    if len(example_files) != len(solution_files):
        raise ValueError("example and solution files don't match one to one")

    docs = exercise_dir / ".docs"
    brief = (docs / "instructions.md").read_text(encoding="utf-8").strip()
    extra = docs / "instructions.append.md"
    if extra.exists():
        brief += "\n\n" + extra.read_text(encoding="utf-8").strip()
    names = ", ".join(f"`{f}`" for f in solution_files)
    brief = f"# {exercise_dir.name}\n\n" + brief + FOOTER.format(files=names)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    for part in ("repo", "tests", "solution"):
        (out_dir / part).mkdir(parents=True)
    for f in solution_files:
        shutil.copy(exercise_dir / f, out_dir / "repo" / f)
    for f in test_files:
        shutil.copy(exercise_dir / f, out_dir / "tests" / Path(f).name)
    for example, target in zip(example_files, solution_files):
        shutil.copy(exercise_dir / example, out_dir / "solution" / target)
    (out_dir / "task.md").write_text(brief + "\n", encoding="utf-8")
    meta = {
        "kind": "feature",
        "difficulty": "hard",
        "files": solution_files,
        "source": f"https://github.com/{REPO}/tree/{COMMIT}/{PREFIX}{exercise_dir.name}",
        "license": "MIT (Exercism Python track)",
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        practice = download(tmp)
        exercises = sorted(p for p in practice.iterdir() if p.is_dir())
        TASKS.mkdir(exist_ok=True)
        for ex in exercises:
            convert(ex, TASKS / ex.name)
    print(f"{len(exercises)} Polyglot Python tasks written to {TASKS}")


if __name__ == "__main__":
    main()
