#!/usr/bin/env python3
"""Confirm every switch of the registry on one installed Claude Code version."""

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Any

REGISTRY = Path(__file__).resolve().parents[3] / "plugin" / "unharness" / "src" / "unharness" / "switches.json"
BINARIES = Path.home() / ".local" / "share" / "claude" / "versions"
INSTALLED = Path.home() / ".local" / "bin" / "claude"
ASKS = (Path("/opt/place/ask"), Path.home() / ".local" / "bin" / "ask")
HOST_VARIABLES = ("HOME", "USER", "LOGNAME", "PATH", "SHELL", "TERM", "TMPDIR", "LANG", "HTTPS_PROXY", "NO_PROXY")
VERSION = re.compile(r"\d+\.\d+\.\d+")
RUNS_AT_ONCE = 4
RUN_SECONDS, WHOLE_CHECK_SECONDS = 60, 570

CONFIRMED, FAILED, NOT_RUN = "confirmed", "failed", "not run"
FAULTS = {(True, True): "present on both sides", (False, False): "absent on both sides", (False, True): "present only with it"}
REPORT_HEADINGS = {"/context": "## Context Usage", "/config": "Usage: /config"}
TURN_LIMIT_REPLY = "Reached max turns"

Execute = Callable[[Sequence[str], Path, Mapping[str, str]], subprocess.CompletedProcess]


@dataclass(frozen=True)
class Check:
    """The texts one switch removes, and the conditions under which Claude Code shows them."""

    texts: tuple[str, ...]
    requests: int = 1
    prompt: str = "reply ok"
    other_values: tuple[tuple[Any, str], ...] = ()
    left_out: tuple[str, ...] = ()
    environment: Mapping[str, str] = field(default_factory=dict)
    settings: Mapping[str, Any] = field(default_factory=dict)
    files: Mapping[str, str] = field(default_factory=dict)
    system_prompt: str | None = "You are bound."
    resumed_prompt: str | None = None  # the start text of each later request, after which only the last one counts
    user_settings: bool = False


GIT_CHECK = Check(("# gitStatus", "CLI for GitHub operations"), system_prompt=None)
MEMORY_CHECK = Check(("# Memory",), system_prompt=None)
CHECKS = {
    "CLAUDE_CODE_ATTRIBUTION_HEADER": [Check(("x-anthropic-billing-header",))],
    "CLAUDE_CODE_DISABLE_CLAUDE_MDS": [Check(("PAPAYA-7",), files={"CLAUDE.md": "PAPAYA-7"})],
    "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": [GIT_CHECK],
    "includeGitInstructions": [GIT_CHECK],
    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": [MEMORY_CHECK],
    "autoMemoryEnabled": [MEMORY_CHECK],
    "CLAUDE_CODE_SILENT_TURN_REMINDER": [Check(
        ("The user hasn't heard from you in a while",), requests=4,
        system_prompt="Answer every message with exactly one Bash tool call, echo step, and no text at all. Never write any text.",
        environment={"CLAUDE_CODE_MODEL_CAPABILITIES": "silent_turn_reminder",
                     "CLAUDE_CODE_SILENT_TURN_REMINDER_TURNS": "1", "CLAUDE_CODE_SILENT_TURN_REMINDER_SECONDS": "0"},
    )],
    "CLAUDE_CODE_TODO_REMINDER_MODE": [
        Check(("The task tools haven't been used recently",), requests=11, environment={"CLAUDE_CODE_ENABLE_TODO_TOOLS": "1"}),
        Check(("The TodoWrite tool hasn't been used recently",), requests=11,
              environment={"CLAUDE_CODE_ENABLE_TODO_TOOLS": "1", "CLAUDE_CODE_ENABLE_TASKS": "0"}),
    ],
    "CLAUDE_CODE_TOTAL_TOKENS_REMINDER": [Check(("<total_tokens>",))],
    "--disallowedTools": [Check(("WebSearch takes a",))],
    "--system-prompt-snapshot": [Check(("QUINCE-3",), requests=2, system_prompt="QUINCE-3", resumed_prompt="You are bound.")],
    "attribution": [Check(
        ("Co-Authored-By: Claude", "Generated with [Claude Code]"),
        left_out=("CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS", "includeGitInstructions"),
    )],
    "outputStyle": [Check(("# Output Style: Explanatory",), files={".claude/settings.json": '{"outputStyle": "Explanatory"}'})],
    "disableAllHooks": [Check(("HOOK-MARKER",), files={
        ".claude/settings.json": '{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo HOOK-MARKER"}]}]}}',
    })],
    "autoCompactEnabled": [Check(("Autocompact buffer",), prompt="/context", left_out=("DISABLE_AUTO_COMPACT",),
                                 other_values=(("x", "(autoCompactEnabled): Expected boolean"),))],
    "autoCompactWindow": [Check(
        ("/ 400k (",), prompt="/context", other_values=((300000, "/ 300k ("), ("x", "/ 400k (")),
        left_out=("DISABLE_AUTO_COMPACT",), settings={"autoCompactEnabled": True},
    )],
    "idleCompaction": [Check(("idleCompaction=",), prompt="/config", user_settings=True,
                             other_values=(("x", "(idleCompaction): Expected boolean"),))],
    "DISABLE_AUTO_COMPACT": [Check(("Autocompact buffer",), prompt="/context", settings={"autoCompactEnabled": True},
                                   other_values=(("0", "Autocompact buffer"),))],
}


class NotRun(Exception):
    """A run that ended without showing what Claude Code sends."""


def confirm_switches(
    version: str, binary: Path, registry: Path, checks: Mapping[str, Sequence[Check]], execute: Execute,
    record: bool = False, only: str | None = None,
) -> int:
    """Print one finding for each registry entry, or for the only one named, and return 0 only when every one is confirmed."""
    entries = json.loads(registry.read_text(encoding="utf-8"))
    chosen = [entry for entry in entries if only in (None, entry["name"])]
    if not chosen:
        print(f"{NOT_RUN} {only}: not in the registry")
        return 1
    confirmed = []
    with ThreadPoolExecutor(RUNS_AT_ONCE) as pool:
        findings = pool.map(lambda entry: examine(entry, entries, checks.get(entry["name"], ()), binary, execute), chosen)
        for entry, (verdict, evidence) in zip(chosen, findings):
            print(f"{verdict} {entry['name']}: {evidence}", flush=True)
            if verdict == CONFIRMED:
                confirmed.append(entry)
    if record:
        record_version(version, confirmed, entries, registry)
    return 0 if confirmed == chosen else 1


def examine(entry: dict, entries: Sequence[dict], checks: Sequence[Check], binary: Path, execute: Execute) -> tuple[str, str]:
    """Return the verdict on one entry and its evidence."""
    if not checks:
        return NOT_RUN, "no check"
    try:
        faults = [fault for check in checks for fault in faults_of(entry, entries, check, binary, execute)]
    except NotRun as reason:
        return NOT_RUN, str(reason)
    if faults:
        return FAILED, "; ".join(faults)
    removed = " and ".join(f"`{text}`" for check in checks for text in check.texts)
    replies = [f"{json.dumps(value)} gives `{reply}`" for check in checks for value, reply in check.other_values]
    return CONFIRMED, "; ".join([f"{removed} present without it, absent with it", *replies])


def faults_of(entry: dict, entries: Sequence[dict], check: Check, binary: Path, execute: Execute) -> list[str]:
    """Return what is wrong with each text the switch does not remove and with the reply to each other value."""
    others = other_switches(entry, entries, check.left_out)

    def observe_with(value: Any) -> str:
        """Return what Claude Code shows with the switch at the value."""
        return observe([*others, {**entry, "value": value}], check, binary, execute)

    without = observe(others, check, binary, execute)
    with_switch = observe_with(check.other_values[0][0] if entry["value"] is None else entry["value"])
    sides = {text: (text in without, text in with_switch) for text in check.texts}
    wrong_sides = [f"`{text}` {FAULTS[side]}" for text, side in sides.items() if side in FAULTS]
    wrong_replies = [(value, reply) for value, reply in check.other_values if reply not in observe_with(value)]
    return wrong_sides + [f"{json.dumps(value)} does not give `{reply}`" for value, reply in wrong_replies]


def other_switches(entry: dict, entries: Sequence[dict], left_out: Sequence[str]) -> list[dict]:
    """Return the entries set on both sides of the pair, without those that remove the same text or are left out."""
    return [
        other for other in entries
        if other["value"] is not None and other["removes"] != entry["removes"] and other["name"] not in left_out
    ]


def observe(switches: Sequence[dict], check: Check, binary: Path, execute: Execute) -> str:
    """Return every request Claude Code sent under the switches, or the report it printed when the prompt asks for one."""
    with tempfile.TemporaryDirectory() as temp:
        project, bodies, prompt_file = Path(temp, "project"), Path(temp, "bodies"), Path(temp, "prompt.md")
        bodies.mkdir()
        (project / ".claude").mkdir(parents=True)
        prompt_file.write_text(check.system_prompt or "", encoding="utf-8")
        for name, text in check.files.items():
            (project / name).write_text(text, encoding="utf-8")
        run(["git", "init", "--quiet"], project, {}, execute)
        command = command_line(binary, switches, check, prompt_file)
        for earlier_requests in range(check.requests):
            continuing = ["--continue"] if earlier_requests else []
            if earlier_requests and check.resumed_prompt:
                prompt_file.write_text(check.resumed_prompt, encoding="utf-8")
                for sent in bodies.iterdir():
                    sent.unlink()
            reply = run([*command, *continuing], project, variables(switches, check, bodies), execute)
        requests = [path.read_text(encoding="utf-8") for path in bodies.glob("*.request.json")]
    if check.prompt in REPORT_HEADINGS:
        if REPORT_HEADINGS[check.prompt] not in reply:
            raise NotRun(f"no report from {check.prompt}")
        return reply
    if len(requests) < (1 if check.resumed_prompt else check.requests):
        raise NotRun("no request captured")
    return "\n".join(requests)


def command_line(binary: Path, switches: Sequence[dict], check: Check, prompt_file: Path) -> list[str]:
    """Return the command that sends one prompt under the switches."""
    settings = {switch["name"]: switch["value"] for switch in switches if switch["kind"] == "settings"} | check.settings
    flags = [word for switch in switches if switch["kind"] == "flag" for word in (switch["name"], switch["value"])]
    return [
        str(binary), "-p", "--model", "haiku", "--max-turns", "1", "--strict-mcp-config",
        "--setting-sources", "user,project" if check.user_settings else "project",
        *(["--system-prompt-file", str(prompt_file)] if check.system_prompt else []),
        *([] if check.requests > 1 else ["--no-session-persistence"]),
        *flags, "--settings", json.dumps(settings), check.prompt,
    ]


def variables(switches: Sequence[dict], check: Check, bodies: Path) -> dict[str, str]:
    """Return the variables that set the switches and have Claude Code write each request into the bodies folder."""
    return {
        **{switch["name"]: switch["value"] for switch in switches if switch["kind"] == "env"}, **check.environment,
        "UNHARNESS": "1", "CLAUDE_CODE_ENABLE_TELEMETRY": "1", "OTEL_LOG_RAW_API_BODIES": f"file:{bodies}",
    }


def run(command: Sequence[str], project: Path, environment: Mapping[str, str], execute: Execute) -> str:
    """Return what one command run in the project folder printed, raising NotRun when it errors or times out."""
    try:
        ended = execute(command, project, environment)
    except subprocess.TimeoutExpired as error:
        raise NotRun("timed out") from error
    if ended.returncode != 0 and TURN_LIMIT_REPLY not in ended.stdout:
        raise NotRun(f"exit {ended.returncode}")
    return ended.stdout + ended.stderr


def record_version(version: str, confirmed: Sequence[dict], entries: Sequence[dict], registry: Path) -> None:
    """Write the registry, one entry to a line, with the version in the ascending verified list of each confirmed entry."""
    for entry in confirmed:
        entry["verified"] = sorted({*entry["verified"], version}, key=lambda known: [int(part) for part in known.split(".")])
    lines = ",\n".join(f"  {json.dumps(entry, ensure_ascii=False)}" for entry in entries)
    registry.write_text(f"[\n{lines}\n]\n", encoding="utf-8")


def run_until(
    deadline: float, host: Mapping[str, str], command: Sequence[str], folder: Path, own: Mapping[str, str],
) -> subprocess.CompletedProcess:
    """Run a command under the host's variables and its own alone, stopping it at the deadline or after its share of time."""
    return subprocess.run(
        command, cwd=folder, env={**host, **own}, timeout=min(RUN_SECONDS, deadline - time.monotonic()),
        stdin=subprocess.DEVNULL, capture_output=True, text=True,
    )


def main() -> int:
    """Check the registry on the version the command line names."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", metavar="X.Y.Z")
    parser.add_argument("--only", metavar="NAME", help="check this one entry")
    parser.add_argument("--record", action="store_true", help="add the version to the verified list of each confirmed entry")
    args = parser.parse_args()
    if not VERSION.fullmatch(args.version) or INSTALLED.resolve() != BINARIES / args.version:
        parser.error(f"{INSTALLED} is {INSTALLED.resolve().name}, not {args.version}")
    ask = next((path for path in ASKS if path.is_file()), None)  # `claude -p` of the installed version, on this place's login
    if ask is None:
        parser.error(f"none of {', '.join(map(str, ASKS))} is there")
    host = {name: os.environ[name] for name in HOST_VARIABLES if name in os.environ}
    host |= {"DISABLE_AUTOUPDATER": "1"}
    execute = partial(run_until, time.monotonic() + WHOLE_CHECK_SECONDS, host)
    return confirm_switches(args.version, ask, REGISTRY, CHECKS, execute, args.record, args.only)


if __name__ == "__main__":
    raise SystemExit(main())
