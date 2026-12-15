import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """Point the file-tool sandbox at a fresh temporary project folder."""
    import pathlib
    from utils import secure_fs

    root = pathlib.Path(tmp_path).resolve()
    monkeypatch.setattr(secure_fs, "PROJECT_ROOT", root)
    monkeypatch.chdir(root)
    return root
