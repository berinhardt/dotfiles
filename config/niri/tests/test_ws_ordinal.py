"""Behaviour tests for the ws-ordinal helper's print-only decision mode.

Each test feeds a niri state snapshot and a digit, and asserts the workspace
the helper would act on. The socket is unavailable on purpose: print mode must
decide from the snapshot alone.
"""

import os
import subprocess
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parent.parent / "ws-ordinal"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


class HelperDecisionTest:
    action = None

    def assert_target(self, digit, fixture, expected):
        missing_socket = "/nonexistent/ws-ordinal-test.sock"
        env = dict(os.environ, NIRI_SOCKET=missing_socket)
        result = subprocess.run(
            [
                str(HELPER),
                self.action,
                str(digit),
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

    def test_one_occupied_workspace_plus_the_hidden_trailing_empty(self):
        self.assert_target(1, "one-occupied-trailing-empty.json", "1 11\n")
        self.assert_target(2, "one-occupied-trailing-empty.json", "1 11\n")

    def test_four_contiguous_occupied_workspaces(self):
        self.assert_target(3, "four-contiguous-occupied.json", "3 23\n")

    def test_focused_empty_workspace_in_the_middle(self):
        self.assert_target(2, "focused-empty-middle.json", "2 32\n")
        self.assert_target(3, "focused-empty-middle.json", "3 33\n")

    def test_digit_beyond_the_last_displayed_workspace_clamps_to_it(self):
        self.assert_target(9, "four-contiguous-occupied.json", "4 24\n")

    def test_screen_whose_only_workspace_is_active_and_empty_targets_it(self):
        self.assert_target(1, "active-empty-workspace.json", "1 81\n")
        self.assert_target(9, "active-empty-workspace.json", "1 81\n")

    def test_empty_workspaces_list_is_a_defensive_no_op(self):
        # Defensive only: niri always keeps one active workspace per output, so
        # this snapshot is unreachable. It guards the no-focused-output path.
        self.assert_target(1, "empty-workspaces-list.json", "")

    def test_two_outputs_only_the_focused_one_is_counted(self):
        self.assert_target(1, "two-outputs.json", "1 51\n")
        self.assert_target(9, "two-outputs.json", "1 51\n")

    def test_floating_only_workspace_is_absent_when_inactive(self):
        self.assert_target(1, "floating-only-inactive.json", "1 71\n")
        self.assert_target(2, "floating-only-inactive.json", "1 71\n")

    def test_floating_only_workspace_is_displayed_when_active(self):
        self.assert_target(1, "floating-only-active.json", "1 71\n")
        self.assert_target(2, "floating-only-active.json", "2 72\n")
        self.assert_target(9, "floating-only-active.json", "2 72\n")


class FocusDecisionTest(HelperDecisionTest, unittest.TestCase):
    action = "focus"


class MoveDecisionTest(HelperDecisionTest, unittest.TestCase):
    action = "move"
