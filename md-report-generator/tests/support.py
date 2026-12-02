"""shared test setup: import the package from src, build small sessions"""

import os
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)
SOURCE_DIR = os.path.join(PROJECT_DIR, "src")
EXAMPLES_DIR = os.path.join(os.path.dirname(PROJECT_DIR), "examples")
SAMPLE_NAME = "u3d-playledger-md-session-2025-01-02_15_12_33"

sys.path.insert(0, SOURCE_DIR)


def build_document(run=None, runs=None, **report):
    """
    :param run: run blocks of the report
    :param runs: recorded runs of the session
    :param report: further report keys
    :return: smallest valid document holding them
    """
    declaration = {"title": "Game Analytics", "run": run or []}
    declaration.update(report)
    return {
        "playledger": 1,
        "report": declaration,
        "session": {"title": "2025-01-02 15:12:33", "runs": runs or []},
    }
