"""Tests for confirm.py, run with `python3 -I test_confirm.py`; none starts Claude Code or uses the network."""

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("confirm", HERE / "confirm.py")
confirm = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(confirm)

VERSION = "2.1.400"
NUDGE = "You have not used the task tools"
NUDGE_SWITCH = {"name": "NUDGE_OFF", "kind": "env", "value": "1", "removes": "Nudge", "verified": ["2.1.309"]}
NUDGE_CHECK = {"NUDGE_OFF": (confirm.Check(texts=(NUDGE,)),)}


def sending(request_of):
    """Return a stand-in for running a command, in which Claude Code sends the request that request_of builds from its variables."""
    def execute(command, folder, variables):
        if command[0] != "git":
            bodies = Path(variables["OTEL_LOG_RAW_API_BODIES"].removeprefix("file:"))
            (bodies / f"{uuid.uuid4()}.request.json").write_text(request_of(variables))
        return subprocess.CompletedProcess(command, 0, "ok", "")
    return execute


def nudged_unless_switched_off(variables):
    return "" if "NUDGE_OFF" in variables else NUDGE


class ConfirmTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.registry = Path(temp.name) / "switches.json"

    def confirm(self, execute, entries=(NUDGE_SWITCH,), checks=NUDGE_CHECK, **options):
        self.registry.write_text(json.dumps(list(entries)))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = confirm.confirm_switches(VERSION, Path("/claude"), self.registry, checks, execute, **options)
        return code, out.getvalue()

    def test_a_text_present_without_the_switch_and_absent_with_it_confirms_the_switch(self):
        self.assertEqual(self.confirm(sending(nudged_unless_switched_off)),
                         (0, f"confirmed NUDGE_OFF: `{NUDGE}` present without it, absent with it\n"))

    def test_a_text_absent_on_both_sides_fails_the_switch(self):
        self.assertEqual(self.confirm(sending(lambda variables: "")), (1, f"failed NUDGE_OFF: `{NUDGE}` absent on both sides\n"))

    def test_a_text_present_on_both_sides_fails_the_switch(self):
        self.assertEqual(self.confirm(sending(lambda variables: NUDGE)), (1, f"failed NUDGE_OFF: `{NUDGE}` present on both sides\n"))

    def test_a_text_present_only_with_the_switch_fails_it(self):
        self.assertEqual(self.confirm(sending(lambda variables: NUDGE if "NUDGE_OFF" in variables else "")),
                         (1, f"failed NUDGE_OFF: `{NUDGE}` present only with it\n"))

    def test_a_run_that_errors_is_not_run_and_its_error_text_stays_unshown(self):
        def execute(command, folder, variables):
            return subprocess.CompletedProcess(command, 1, "", "owner@example.com has reached a limit")

        self.assertEqual(self.confirm(execute), (1, "not run NUDGE_OFF: exit 1\n"))

    def test_a_run_that_times_out_is_not_run(self):
        def execute(command, folder, variables):
            raise subprocess.TimeoutExpired(command, 60)

        self.assertEqual(self.confirm(execute), (1, "not run NUDGE_OFF: timed out\n"))

    def test_a_run_that_captures_no_request_is_not_run(self):
        def execute(command, folder, variables):
            return subprocess.CompletedProcess(command, 0, "ok", "")

        self.assertEqual(self.confirm(execute), (1, "not run NUDGE_OFF: no request captured\n"))

    def test_an_entry_without_a_row_is_not_run(self):
        self.assertEqual(self.confirm(sending(nudged_unless_switched_off), checks={}), (1, "not run NUDGE_OFF: no check\n"))

    def test_record_adds_the_version_to_each_confirmed_entry_alone(self):
        kept = {**NUDGE_SWITCH, "name": "OTHER_OFF", "removes": "Other"}
        entries = [{**NUDGE_SWITCH, "verified": ["2.1.309", "2.1.500"]}, kept]
        checks = {**NUDGE_CHECK, "OTHER_OFF": (confirm.Check(texts=("Never sent",)),)}

        self.confirm(sending(nudged_unless_switched_off), entries, checks)
        self.assertEqual(self.registry.read_text(), json.dumps(entries))
        for _ in range(2):
            self.confirm(sending(nudged_unless_switched_off), entries, checks, record=True)
            entries = json.loads(self.registry.read_text())
            self.assertEqual([entry["verified"] for entry in entries], [["2.1.309", VERSION, "2.1.500"], ["2.1.309"]])
        self.assertEqual(self.registry.read_text().splitlines()[2], f"  {json.dumps(kept)}")

    def test_only_checks_the_one_entry_named(self):
        other = {**NUDGE_SWITCH, "name": "OTHER_OFF", "removes": "Other"}

        code, out = self.confirm(sending(nudged_unless_switched_off), (other, NUDGE_SWITCH), only="NUDGE_OFF")

        self.assertEqual((code, out.count("\n")), (0, 1))
        self.assertIn("confirmed NUDGE_OFF", out)

    def test_the_pair_differs_in_the_checked_switch_alone(self):
        twin = {"name": "nudgeEnabled", "kind": "settings", "value": False, "removes": "Nudge", "verified": []}
        rest = [{"name": "styleKey", "kind": "settings", "value": "plain", "removes": "Style", "verified": []},
                {"name": "--drop", "kind": "flag", "value": "Tool", "removes": "Tool", "verified": []},
                {"name": "unsetKey", "kind": "settings", "value": None, "removes": "Window", "verified": []}]
        launches = []

        def execute(command, folder, variables):
            if command[0] != "git":
                settings = json.loads(command[command.index("--settings") + 1])
                launches.append(("NUDGE_OFF" in variables, settings, command[command.index("--drop") + 1]))
            return sending(nudged_unless_switched_off)(command, folder, variables)

        self.confirm(execute, (NUDGE_SWITCH, twin, *rest), only="NUDGE_OFF")

        self.assertEqual(launches, [(False, {"styleKey": "plain"}, "Tool"), (True, {"styleKey": "plain"}, "Tool")])

    def test_the_conditions_of_a_row_hold_on_both_sides_and_leave_nothing_on_disk(self):
        other = {**NUDGE_SWITCH, "name": "OTHER_OFF", "removes": "Other"}
        check = confirm.Check(
            texts=(NUDGE,), left_out=("OTHER_OFF",), environment={"TASKS": "1"}, settings={"styleKey": "plain"},
            files={".claude/settings.json": "{}"}, system_prompt=None, user_settings=True,
        )
        seen, folders = [], []

        def execute(command, folder, variables):
            if command[0] != "git":
                folders.append(folder)
                seen.append((
                    "OTHER_OFF" in variables, variables["TASKS"], json.loads(command[command.index("--settings") + 1]),
                    (folder / ".claude" / "settings.json").read_text(), "--system-prompt-file" in command,
                    command[command.index("--setting-sources") + 1],
                ))
            return sending(nudged_unless_switched_off)(command, folder, variables)

        self.confirm(execute, (NUDGE_SWITCH, other), {"NUDGE_OFF": (check,)}, only="NUDGE_OFF")

        self.assertEqual(seen, [(False, "1", {"styleKey": "plain"}, "{}", False, "user,project")] * 2)
        self.assertFalse(any(folder.parent.exists() for folder in folders))

    def test_a_continued_session_shows_a_text_that_a_later_request_first_holds(self):
        sessions = {}

        def execute(command, folder, variables):
            if command[0] == "git":
                return subprocess.CompletedProcess(command, 0, "", "")
            session = sessions.setdefault(folder, [])
            session.append(("--continue" in command, "--no-session-persistence" in command))
            sending(lambda own: nudged_unless_switched_off(own) if len(session) == 3 else "")(command, folder, variables)
            return subprocess.CompletedProcess(command, 1, "Error: Reached max turns (1)", "")

        checks = {"NUDGE_OFF": (confirm.Check(texts=(NUDGE,), requests=3),)}

        self.assertEqual(self.confirm(execute, checks=checks)[0], 0)
        self.assertEqual(list(sessions.values()), [[(False, False), (True, False), (True, False)]] * 2)

    def test_a_session_resumed_on_another_start_text_is_judged_by_its_last_request_alone(self):
        starts = {}

        def execute(command, folder, variables):
            if command[0] != "git":
                own = Path(command[command.index("--system-prompt-file") + 1]).read_text()
                first = starts.setdefault(folder, own)
                sending(lambda variables: own if "NUDGE_OFF" in variables else first)(command, folder, variables)
            return subprocess.CompletedProcess(command, 0, "ok", "")

        check = confirm.Check(texts=("old start",), requests=2, system_prompt="old start", resumed_prompt="new start")

        self.assertEqual(self.confirm(execute, checks={"NUDGE_OFF": (check,)}),
                         (0, "confirmed NUDGE_OFF: `old start` present without it, absent with it\n"))

    def test_a_session_of_one_request_is_not_kept(self):
        commands = []

        def execute(command, folder, variables):
            commands.append(command)
            return sending(nudged_unless_switched_off)(command, folder, variables)

        self.confirm(execute)

        self.assertTrue(all("--no-session-persistence" in command for command in commands if command[0] != "git"))

    def confirm_window(self, reply_to_x):
        window = {"name": "window", "kind": "settings", "value": None, "removes": "Window", "verified": []}
        check = confirm.Check(texts=("of 1m",), prompt="/context", other_values=((300, "of 300"), ("x", "of 1m")))
        replies = {None: "## Context Usage of 1m", 300: "## Context Usage of 300", "x": reply_to_x}

        def execute(command, folder, variables):
            if command[0] == "git":
                return subprocess.CompletedProcess(command, 0, "", "")
            self.assertIn("/context", command)
            return subprocess.CompletedProcess(command, 0, "", replies[json.loads(command[command.index("--settings") + 1]).get("window")])

        return self.confirm(execute, (window,), {"window": (check,)})

    def test_a_switch_of_behavior_is_judged_by_the_report_of_a_command_at_each_value(self):
        self.assertEqual(self.confirm_window("## Context Usage of 1m"),
                         (0, "confirmed window: `of 1m` present without it, absent with it; 300 gives `of 300`; \"x\" gives `of 1m`\n"))
        self.assertEqual(self.confirm_window("## Context Usage of 9"), (1, "failed window: \"x\" does not give `of 1m`\n"))

    def test_a_name_the_registry_lacks_is_not_run(self):
        self.assertEqual(self.confirm(sending(nudged_unless_switched_off), only="NUDGE"), (1, "not run NUDGE: not in the registry\n"))

    def test_a_reply_without_the_report_asked_for_is_not_run(self):
        self.assertEqual(self.confirm_window("of 1m"), (1, "not run window: no report from /context\n"))


if __name__ == "__main__":
    unittest.main()
