"""Behaviour checks for the niri binds block.

The binds are configuration, so the observable checks are: niri's own validator
accepts the file, each intended chord maps to its action, every removed chord is
absent, the digits route through the helper, and the block is grouped by axis.
"""

import re
import shutil
import subprocess
import unittest
from pathlib import Path
from typing import NamedTuple

CONFIG = Path(__file__).resolve().parent.parent / "config.kdl"

MODIFIER_NAMES = {"mod", "shift", "ctrl", "control", "alt"}
GROUP_HEADERS = [
    "// Spawns",
    "// Screenshots, media and brightness",
    "// Columns",
    "// Stacked windows",
    "// Workspaces",
    "// Monitors",
    "// Layout and widths",
    "// Misc",
]


def binds_block():
    text = CONFIG.read_text()
    start = text.index("binds {")
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    raise AssertionError("unterminated binds block")


def parse_chord(text):
    modifiers = set()
    key = None
    for part in text.split("+"):
        name = part.lower()
        if name in MODIFIER_NAMES:
            modifiers.add("ctrl" if name == "control" else name)
        else:
            key = name
    return frozenset(modifiers), key


class Bind(NamedTuple):
    action: str
    line: str


def parse_binds():
    binds = {}
    for raw_line in binds_block().splitlines():
        line = raw_line.split("//", 1)[0].strip()
        if not line or line == "binds {" or line == "}":
            continue
        key_match = re.match(r"^([^\s{]+)", line)
        action_match = re.search(r"\{\s*([a-z0-9-]+)", line)
        if not key_match or not action_match:
            raise AssertionError(f"cannot parse bind line: {raw_line}")
        chord = parse_chord(key_match.group(1))
        if chord in binds:
            raise AssertionError(f"duplicate bind: {key_match.group(1)}")
        binds[chord] = Bind(action_match.group(1), line)
    return binds


BINDS = parse_binds()


def chord_of(text):
    return parse_chord(text)


def spawn_shell_command(text):
    match = re.search(r'spawn-sh\s+"([^"]*)"', BINDS[chord_of(text)].line)
    return match.group(1) if match else None


class ConfigValidatorTest(unittest.TestCase):
    def test_niri_accepts_the_config(self):
        niri = shutil.which("niri")
        if niri is None:
            self.skipTest("niri is not installed")
        result = subprocess.run(
            [niri, "validate", "-c", str(CONFIG)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class KeptBindingsTest(unittest.TestCase):
    def assert_bound(self, text, action):
        bind = BINDS.get(chord_of(text))
        self.assertIsNotNone(bind, f"{text} is not bound")
        self.assertEqual(bind.action, action, f"{text} is not bound to {action}")

    def test_columns_axis(self):
        self.assert_bound("Mod+H", "focus-column-left")
        self.assert_bound("Mod+L", "focus-column-right")

    def test_shift_columns_move_through_the_helper(self):
        for key, direction in (("H", "left"), ("L", "right")):
            text = f"Mod+Shift+{key}"
            self.assertEqual(
                BINDS.get(chord_of(text)).action, "spawn-sh", f"{text} action"
            )
            self.assertEqual(
                spawn_shell_command(text),
                f"{COLUMN_HELPER} {direction}",
                f"{text} command",
            )
            self.assertIn(
                "repeat=false", BINDS[chord_of(text)].line, f"{text} repeats"
            )

    def test_directional_consume_and_expel(self):
        self.assert_bound("Mod+Alt+H", "consume-or-expel-window-left")
        self.assert_bound("Mod+Alt+L", "consume-or-expel-window-right")

    def test_stacked_windows_axis(self):
        self.assert_bound("Mod+J", "focus-window-down")
        self.assert_bound("Mod+K", "focus-window-up")
        self.assert_bound("Mod+Shift+J", "move-window-down")
        self.assert_bound("Mod+Shift+K", "move-window-up")

    def test_consume_and_expel(self):
        # latam: [ and ] are the Shift level of the brace keys.
        self.assert_bound("Mod+Shift+braceleft", "consume-or-expel-window-left")
        self.assert_bound("Mod+Shift+braceright", "consume-or-expel-window-right")
        self.assert_bound("Mod+braceleft", "consume-window-into-column")
        self.assert_bound("Mod+braceright", "expel-window-from-column")

    def test_workspaces_axis(self):
        self.assert_bound("Mod+Ctrl+J", "focus-workspace-down")
        self.assert_bound("Mod+Ctrl+K", "focus-workspace-up")
        self.assert_bound("Mod+Ctrl+Shift+J", "move-window-to-workspace-down")
        self.assert_bound("Mod+Ctrl+Shift+K", "move-window-to-workspace-up")

    def test_monitors_axis(self):
        self.assert_bound("Mod+Ctrl+H", "focus-monitor-left")
        self.assert_bound("Mod+Ctrl+L", "focus-monitor-right")
        self.assert_bound("Mod+Ctrl+Shift+H", "move-column-to-monitor-left")
        self.assert_bound("Mod+Ctrl+Shift+L", "move-column-to-monitor-right")

    def test_overview_and_tabbed_columns(self):
        self.assert_bound("Mod+O", "toggle-overview")
        self.assert_bound("Mod+W", "toggle-column-tabbed-display")

    def test_layout_and_widths(self):
        self.assert_bound("Mod+R", "switch-preset-column-width")
        self.assert_bound("Mod+Shift+R", "switch-preset-column-width-back")
        self.assert_bound("Mod+Ctrl+Shift+R", "switch-preset-window-height")
        self.assert_bound("Mod+Ctrl+R", "reset-window-height")
        self.assert_bound("Mod+F", "maximize-window-to-edges")
        self.assert_bound("Mod+Shift+F", "maximize-column")
        self.assert_bound("Mod+Ctrl+F", "expand-column-to-available-width")
        self.assert_bound("Mod+C", "toggle-window-floating")
        self.assert_bound("Mod+Ctrl+C", "center-visible-columns")
        self.assert_bound("Mod+Minus", "set-column-width")
        self.assert_bound("Mod+Period", "set-column-width")
        self.assert_bound("Mod+Shift+Minus", "set-window-height")
        self.assert_bound("Mod+Shift+Period", "set-window-height")

    def test_spawns_screenshots_and_media(self):
        for text, action in [
            ("Mod+Shift+Slash", "show-hotkey-overlay"),
            ("Mod+Space", "spawn"),
            ("Mod+Return", "spawn"),
            ("Mod+Shift+Return", "spawn"),
            ("Mod+E", "spawn"),
            ("Mod+D", "spawn"),
            ("Mod+Z", "spawn-sh"),
            ("Print", "spawn-sh"),
            ("Ctrl+Print", "screenshot-screen"),
            ("Alt+Print", "screenshot-window"),
            ("XF86AudioRaiseVolume", "spawn-sh"),
            ("XF86AudioLowerVolume", "spawn-sh"),
            ("XF86AudioMute", "spawn-sh"),
            ("XF86AudioMicMute", "spawn-sh"),
            ("XF86AudioNext", "spawn"),
            ("XF86AudioPrev", "spawn"),
            ("XF86AudioPlay", "spawn"),
            ("XF86AudioPause", "spawn"),
            ("XF86MonBrightnessUp", "spawn-sh"),
            ("XF86MonBrightnessDown", "spawn-sh"),
        ]:
            self.assert_bound(text, action)

    def test_misc(self):
        self.assert_bound("Mod+Shift+Q", "close-window")
        self.assert_bound("Mod+Escape", "toggle-keyboard-shortcuts-inhibit")
        self.assert_bound("Mod+Shift+E", "quit")
        self.assert_bound("Ctrl+Alt+Delete", "quit")
        self.assert_bound("Mod+Shift+P", "power-off-monitors")


class RemovedBindingsTest(unittest.TestCase):
    def assert_no_matching_binding(self, predicate, description):
        matches = [
            bind.line
            for chord, bind in BINDS.items()
            if predicate(chord, bind)
        ]
        self.assertEqual(matches, [], f"{description}: {matches}")

    def test_no_arrow_bindings(self):
        arrows = {"left", "right", "up", "down"}
        self.assert_no_matching_binding(
            lambda chord, bind: chord[1] in arrows,
            "arrow bindings",
        )

    def test_no_page_bindings(self):
        page_keys = {"page_up", "page_down", "prior", "next"}
        self.assert_no_matching_binding(
            lambda chord, bind: chord[1] in page_keys,
            "page bindings",
        )

    def test_no_wheel_bindings(self):
        self.assert_no_matching_binding(
            lambda chord, bind: chord[1] is not None
            and chord[1].startswith("wheelscroll"),
            "wheel bindings",
        )

    def test_no_move_whole_workspace(self):
        removed_chords = {chord_of("Mod+Ctrl+U"), chord_of("Mod+Ctrl+I")}
        removed_actions = {"move-workspace-down", "move-workspace-up"}
        self.assert_no_matching_binding(
            lambda chord, bind: chord in removed_chords
            or bind.action in removed_actions,
            "whole-workspace moves",
        )

    def test_no_duplicate_overview_or_tabbed_toggle(self):
        removed_chords = {chord_of("Mod+S"), chord_of("Mod+V")}
        self.assert_no_matching_binding(
            lambda chord, bind: chord in removed_chords,
            "duplicate overview or tabbed toggle",
        )


HELPER_PATH = "~/.config/niri/ws-ordinal"
COLUMN_HELPER = "~/.config/niri/column-move"


class DigitsTest(unittest.TestCase):
    def test_digits_focus_displayed_workspace_through_the_helper(self):
        for digit in range(1, 10):
            text = f"Mod+{digit}"
            self.assertEqual(
                BINDS.get(chord_of(text)).action, "spawn-sh", f"{text} action"
            )
            self.assertEqual(
                spawn_shell_command(text),
                f"{HELPER_PATH} focus {digit}",
                f"{text} command",
            )

    def test_shift_digits_move_the_column_through_the_helper(self):
        for digit in range(1, 10):
            text = f"Mod+Shift+{digit}"
            self.assertEqual(
                BINDS.get(chord_of(text)).action, "spawn-sh", f"{text} action"
            )
            self.assertEqual(
                spawn_shell_command(text),
                f"{HELPER_PATH} move {digit}",
                f"{text} command",
            )

    def test_digit_binds_do_not_repeat(self):
        for digit in range(1, 10):
            for text in (f"Mod+{digit}", f"Mod+Shift+{digit}"):
                self.assertIn(
                    "repeat=false",
                    BINDS[chord_of(text)].line,
                    f"{text} repeats",
                )

    def test_old_fixed_index_digit_actions_are_gone(self):
        fixed_index_actions = {"focus-workspace", "move-window-to-workspace"}
        found = sorted(
            action for action in BINDS.values() if action in fixed_index_actions
        )
        self.assertEqual(found, [])

    def test_digits_live_in_the_workspaces_group(self):
        text = binds_block()
        workspaces = text.index("// Workspaces")
        monitors = text.index("// Monitors")
        for digit in range(1, 10):
            for prefix in ("Mod+", "Mod+Shift+"):
                position = text.index(f"{prefix}{digit} ", workspaces)
                self.assertLess(
                    position,
                    monitors,
                    f"{prefix}{digit} is outside Workspaces",
                )


class GroupingTest(unittest.TestCase):
    def test_groups_appear_in_order(self):
        positions = []
        lines = [line.strip() for line in binds_block().splitlines()]
        for header in GROUP_HEADERS:
            if header not in lines:
                self.fail(f"missing group header: {header}")
            positions.append(lines.index(header))
        self.assertEqual(positions, sorted(positions))

    def test_every_group_holds_at_least_one_binding(self):
        sections = {}
        current = None
        for raw_line in binds_block().splitlines():
            stripped = raw_line.strip()
            if stripped.startswith("//"):
                if any(stripped == header for header in GROUP_HEADERS):
                    current = stripped
                    sections[current] = []
                continue
            if stripped and stripped not in {"binds {", "}"}:
                if current is None:
                    self.fail(f"binding before the first group: {stripped}")
                sections[current].append(stripped)
        self.assertEqual(sorted(sections), sorted(GROUP_HEADERS))
        for header, binds in sections.items():
            self.assertTrue(binds, f"empty group: {header}")


if __name__ == "__main__":
    unittest.main()
