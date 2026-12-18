"""Check the smoke tasks: every task must fail on its starting code and pass with its reference solution.

Usage:
    python eval/smoke/verify_tasks.py            # all tasks
    python eval/smoke/verify_tasks.py slugify    # selected tasks
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tasklib import SMOKE_TASKS, verify_main  # noqa: E402

if __name__ == "__main__":
    sys.exit(verify_main(SMOKE_TASKS, sys.argv[1:]))
