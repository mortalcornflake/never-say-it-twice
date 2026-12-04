"""Discover and run the unit tests, then print a one-line summary."""
import os
import sys
import unittest

sys.path[0] = os.getcwd()

import app  # noqa: E402,F401

def main() -> int:
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    result = unittest.TextTestRunner(stream=open(os.devnull, "w")).run(suite)
    for _, trace in result.errors + result.failures:
        print(trace.strip().splitlines()[-1])
    failed = len(result.failures) + len(result.errors)
    passed = result.testsRun - failed
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
