"""Behaviour tests for the column-move helper's print-only decision mode.

Each test feeds a niri window snapshot and a direction, and asserts the action
the helper would perform. The socket is unavailable on purpose: print mode must
decide from the snapshot alone.
"""

import os
import subprocess
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parent.parent / "column-move"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


class HelperDecisionTest(unittest.TestCase):
    def assert_action(self, direction, fixture, expected):
        missing_socket = "/nonexistent/column-move-test.sock"
        env = dict(os.environ, NIRI_SOCKET=missing_socket)
        result = subprocess.run(
            [
                str(HELPER),
                direction,
                "--print",
                "--state",
                str(FIXTURES / fixture),
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)

    def test_lone_window_in_its_column_moves_the_column(self):
        # A stacked neighbour column must not change the decision: the count is
        # per column, not per workspace.
        self.assert_action("left", "single-window-column.json", "move-column-left\n")
        self.assert_action("right", "single-window-column.json", "move-column-right\n")

    def test_stacked_column_expels_the_focused_window(self):
        self.assert_action(
            "left", "stacked-column.json", "consume-or-expel-window-left\n"
        )
        self.assert_action(
            "right", "stacked-column.json", "consume-or-expel-window-right\n"
        )

    def test_adjacent_stacked_columns_still_expel(self):
        self.assert_action(
            "left", "adjacent-stacked-columns.json", "consume-or-expel-window-left\n"
        )
        self.assert_action(
            "right", "adjacent-stacked-columns.json", "consume-or-expel-window-right\n"
        )

    def test_focused_floating_window_moves_the_column(self):
        self.assert_action("left", "focused-floating.json", "move-column-left\n")
        self.assert_action("right", "focused-floating.json", "move-column-right\n")

    def test_window_without_a_scrolling_position_moves_the_column(self):
        self.assert_action("left", "focused-without-layout.json", "move-column-left\n")
        self.assert_action(
            "right", "focused-without-layout.json", "move-column-right\n"
        )

    def test_no_focused_window_is_a_no_op(self):
        self.assert_action("left", "no-focused-window.json", "")
        self.assert_action("right", "no-focused-window.json", "")


if __name__ == "__main__":
    unittest.main()
