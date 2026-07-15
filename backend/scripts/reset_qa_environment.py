"""
Reset the local QA environment while preserving users and catalogs.

Run from the backend directory:
    .\.venv\Scripts\python.exe scripts/reset_qa_environment.py
"""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from scripts.seed_qa_environment import print_reset_summary, reset_qa_environment  # noqa: E402


if __name__ == "__main__":
    print_reset_summary(reset_qa_environment(force=False))
