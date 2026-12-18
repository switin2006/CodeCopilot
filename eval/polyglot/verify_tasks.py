"""Check the Polyglot tasks: each must fail on its starter code and pass with its reference solution.

Usage:
    python eval/polyglot/verify_tasks.py            # all tasks
    python eval/polyglot/verify_tasks.py wordy      # selected tasks
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tasklib import POLYGLOT_TASKS, verify_main  # noqa: E402

if __name__ == "__main__":
    sys.exit(verify_main(POLYGLOT_TASKS, sys.argv[1:]))
