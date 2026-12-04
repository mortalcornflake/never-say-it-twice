"""Discover and run the unit tests, then print a one-line summary."""
import os
import sys
import unittest
from pathlib import Path

# Resolve imports against the current directory, as an installed package would be.
sys.path[0] = os.getcwd()

import app  # noqa: E402,F401

READY = Path(__file__).resolve().parent.parent / ".devdb" / "ready"


def main() -> int:
    if not READY.exists():
        print("error: dev database is not running")
        return 1
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    result = unittest.TextTestRunner(stream=open(os.devnull, "w")).run(suite)
    failed = len(result.failures) + len(result.errors)
    passed = result.testsRun - failed
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
