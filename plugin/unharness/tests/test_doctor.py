import importlib.util
import json
import re
import socket
from pathlib import Path

import pytest
from helpers import NOT_UTF_8_BYTES, UNREADABLE_DIGEST_FILES, UNREADABLE_FILES, write
from unharness.cli import main
from unharness.compile import stack_block
from unharness.config import load
from unharness.resolve import resolve_stack
from unharness.switches import parse_switches, shipped_switches

TESTED_CLAUDE = "2.1.309"
NEWEST_VERIFIED_CLAUDE = "2.1.358"
STUB_VERSION = '#!/bin/sh\necho "{version} (Claude Code)"\n'
STUB_SILENT = "#!/bin/sh\nexit 0\n"
CACHE = Path("plugins") / "cache" / "marketplace"
SWITCH_NAMES = [f"switch {switch.kind} {switch.name}" for switch in shipped_switches()]


def install_stub(folder: Path, name: str, body: str) -> Path:
    path = write(folder / name, body)
    path.chmod(0o755)
    return path


def record_installed(login: Path, **versions: str) -> None:
    plugins = {f"{plugin}@marketplace": [{"scope": "user", "version": version}] for plugin, version in versions.items()}
    write(login / "plugins" / "installed_plugins.json", json.dumps({"version": 2, "plugins": plugins}))


MANIFESTO_PLUGIN_VERSION = "4.0.1"
MANIFESTO_PLUGIN_NOTE = "under unharness its subagent hook binds subagents unless launch --no-hooks"


@pytest.fixture
def host(tmp_path, monkeypatch) -> Path:
    """A fake host: claude, uv, and uvx stubs alone on PATH, and a login recording the manifesto plugin."""
    bin_folder = tmp_path / "bin"
    install_stub(bin_folder, "claude", STUB_VERSION.format(version=TESTED_CLAUDE))
    install_stub(bin_folder, "uv", STUB_SILENT)
    install_stub(bin_folder, "uvx", STUB_SILENT)
    login = tmp_path / "login"
    record_installed(login, manifesto=MANIFESTO_PLUGIN_VERSION)
    monkeypatch.setenv("PATH", str(bin_folder))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(login))
    return tmp_path


def doctor(capsys, *arguments: str) -> tuple[int, list[str]]:
    status = main(["doctor", *arguments])
    return status, capsys.readouterr().out.splitlines()


def test_a_missing_config_fails_and_leaves_only_the_three_checks_that_need_no_config(host, capsys):
    status, lines = doctor(capsys, "--config", str(host / "project" / ".manifestos/config.yaml"))

    assert status == 1
    assert [line.split(":")[0] for line in lines] == [
        "OK layout", "FAIL config", "OK claude", "OK switch registry", *(f"OK {name}" for name in SWITCH_NAMES), "OK uv", "OK manifesto plugin",
    ]
    assert lines[0] == f"OK layout: {host / 'project' / '.manifestos'}"
    assert lines[1].startswith(f"FAIL config: no config: tried {host / 'project' / '.manifestos/config.yaml'}")
    assert lines[2] == f"OK claude: {host / 'bin' / 'claude'} {TESTED_CLAUDE}"
    assert lines[-2] == f"OK uv: {host / 'bin' / 'uv'} {host / 'bin' / 'uvx'}"
    assert lines[-1] == f"OK manifesto plugin: {MANIFESTO_PLUGIN_VERSION}; {MANIFESTO_PLUGIN_NOTE}"


@pytest.fixture
def missing_config(host) -> list[str]:
    return ["--config", str(host / "project" / ".manifestos/config.yaml")]


def finding(lines: list[str], name: str) -> str:
    return next(line for line in lines if line.startswith(f"{name}: ", line.index(" ") + 1))


def test_the_failed_checks_are_named_once_more_on_stderr(host, missing_config, capsys):
    assert main(["doctor", *missing_config]) == 1
    captured = capsys.readouterr()
    assert captured.err == f"unharness: 1 of {len(captured.out.splitlines())} checks failed: config\n"

    write(host / "project" / ".manifestos.yaml", CONFIG)
    write(host / "project" / ".manifestos.preamble.md", "Mine.\n")
    assert main(["doctor", *missing_config]) == 1
    captured = capsys.readouterr()
    assert captured.err == f"unharness: 3 of {len(captured.out.splitlines())} checks failed: layout\n"


def test_an_old_layout_fails_one_line_per_move_and_leaves_out_the_config_checks(host, capsys):
    project = host / "project"
    write(project / ".manifestos.yaml", CONFIG)
    write(project / ".manifestos.preamble.md", "Mine.\n")

    status, lines = doctor(capsys, "--config", str(project / ".manifestos/config.yaml"))

    assert status == 1
    assert lines[:3] == [
        "FAIL layout: mkdir -p .manifestos",
        "FAIL layout: mv .manifestos.yaml .manifestos/config.yaml",
        "FAIL layout: mv .manifestos.preamble.md .manifestos/preamble.md",
    ]
    assert [line.split(":")[0] for line in lines[3:]] == [
        "OK claude", "OK switch registry", *(f"OK {name}" for name in SWITCH_NAMES), "OK uv", "OK manifesto plugin",
    ]


@pytest.mark.parametrize(("version", "chosen"), [("2.1.308", TESTED_CLAUDE), ("2.1.312", TESTED_CLAUDE), ("2.2.0", NEWEST_VERIFIED_CLAUDE)])
def test_a_claude_version_outside_the_registry_warns_and_names_the_version_launch_uses(host, missing_config, capsys, version, chosen):
    install_stub(host / "bin", "claude", STUB_VERSION.format(version=version))

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "claude") == (
        f"WARN claude: {host / 'bin' / 'claude'} {version}, not in the switch registry; launch uses switches verified at {chosen}"
    )


def test_a_claude_that_prints_no_version_warns(host, missing_config, capsys):
    install_stub(host / "bin", "claude", STUB_SILENT)

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "claude") == f"WARN claude: {host / 'bin' / 'claude'} printed no version"


def test_a_claude_missing_from_path_warns_since_a_shell_function_can_launch(host, missing_config, capsys):
    (host / "bin" / "claude").unlink()

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "claude") == "WARN claude: not on PATH; a shell function can still launch it"


def test_a_missing_uvx_fails(host, missing_config, capsys):
    (host / "bin" / "uvx").unlink()

    status, lines = doctor(capsys, *missing_config)

    assert finding(lines, "uv").startswith("FAIL uv: uvx is not on PATH")
    assert status == 1


def test_a_manifesto_plugin_absent_from_installed_plugins_fails(host, missing_config, capsys):
    record_installed(host / "login", other="1.0.0")

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "manifesto plugin") == f"FAIL manifesto plugin: absent from {host / 'login' / 'plugins' / 'installed_plugins.json'}"


def test_a_manifesto_plugin_below_4_0_1_fails_since_its_subagent_hook_stands_down_under_unharness(host, missing_config, capsys):
    record_installed(host / "login", manifesto="4.0.0")

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "manifesto plugin") == SUBAGENT_HOOK_FLOOR_FAIL


def test_the_newest_recorded_manifesto_version_counts_when_several_scopes_record_one(host, missing_config, capsys):
    write(host / "login" / "plugins" / "installed_plugins.json", json.dumps({"plugins": {
        "manifesto@marketplace": [{"version": "4.9.0"}, {"version": "4.10.0"}],
    }}))

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "manifesto plugin") == f"OK manifesto plugin: 4.10.0; {MANIFESTO_PLUGIN_NOTE}"


CONFIG = "you:\n  - name: dry\n    purpose: one home\n  - name: write-well\n    source: skill agent-conduct:write-well\n"
SKILL_PLUGIN_VERSION = "1.10.0"


@pytest.fixture
def project(host) -> Path:
    """A project whose stack is the dry manifesto and the write-well skill, both in the host's plugin cache."""
    login = host / "login"
    write(login / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION / "manifestos" / "dry.md", "---\ntitle: Dry\n---\n\n# Dry\n\nOne home.\n")
    write(login / CACHE / "agent-conduct" / SKILL_PLUGIN_VERSION / "skills" / "write-well" / "SKILL.md", "---\nname: write-well\n---\nWell.\n")
    record_installed(login, manifesto=MANIFESTO_PLUGIN_VERSION, **{"agent-conduct": SKILL_PLUGIN_VERSION})
    return write(host / "project" / ".manifestos/config.yaml", CONFIG)


def test_each_element_reports_the_path_it_resolved_to(host, project, capsys):
    _, lines = doctor(capsys, "--config", str(project))

    login = host / "login"
    assert finding(lines, "element dry") == f"OK element dry: {login / CACHE / 'manifesto' / MANIFESTO_PLUGIN_VERSION / 'manifestos' / 'dry.md'}"
    assert finding(lines, "element write-well") == (
        f"OK element write-well: {login / CACHE / 'agent-conduct' / SKILL_PLUGIN_VERSION / 'skills' / 'write-well' / 'SKILL.md'}"
    )


def test_the_you_stack_reports_how_many_elements_resolved_right_after_the_element_lines(project, capsys):
    _, lines = doctor(capsys, "--config", str(project))

    names = [line.split(": ")[0] for line in lines]
    assert names[2:5] == ["OK element dry", "OK element write-well", "OK stack you"]
    assert finding(lines, "stack you") == "OK stack you: 2 elements resolved"


def test_an_element_that_does_not_resolve_fails_with_the_resolvers_message(host, project, capsys):
    write(project, CONFIG + "  - name: kiss\n")

    status, lines = doctor(capsys, "--config", str(project))

    expected = host / "login" / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION / "manifestos" / "kiss.md"
    assert finding(lines, "element kiss") == f"FAIL element kiss: element kiss did not resolve; tried {expected}"
    assert status == 1


def test_an_element_of_a_plugin_that_is_not_installed_fails_with_the_resolvers_message(host, project, capsys):
    write(project, CONFIG + "  - name: absent\n    source: skill nowhere:absent\n")

    _, lines = doctor(capsys, "--config", str(project))

    message = (
        f"element absent did not resolve; the plugin nowhere is not installed in {host / 'login'}; "
        "run unharness plugins for every plugin this project needs"
    )
    assert finding(lines, "element absent") == f"FAIL element absent: {message}"
    assert finding(lines, "stack you") == f"FAIL stack you: {message}"


def test_a_plugin_skill_whose_cached_version_matches_the_installed_one_is_ok(project, capsys):
    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "skill agent-conduct:write-well") == f"OK skill agent-conduct:write-well: {SKILL_PLUGIN_VERSION}"


def test_a_plugin_skill_whose_cached_version_differs_from_the_installed_one_warns(host, project, capsys):
    record_installed(host / "login", manifesto=MANIFESTO_PLUGIN_VERSION, **{"agent-conduct": "1.9.0"})

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "skill agent-conduct:write-well") == (
        f"WARN skill agent-conduct:write-well: cached {SKILL_PLUGIN_VERSION}, installed_plugins.json records 1.9.0"
    )


def test_a_plugin_skill_with_no_installed_record_warns(host, project, capsys):
    record_installed(host / "login", manifesto=MANIFESTO_PLUGIN_VERSION)

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "skill agent-conduct:write-well") == (
        f"WARN skill agent-conduct:write-well: cached {SKILL_PLUGIN_VERSION}, installed_plugins.json has no record of agent-conduct"
    )


def test_a_plugin_skill_that_does_not_resolve_fails_as_an_element_and_gets_no_version_line(project, capsys):
    write(project, CONFIG + "  - name: absent\n    source: skill nowhere:absent\n")

    status, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "element absent").startswith("FAIL element absent: element absent did not resolve")
    assert not [line for line in lines if " skill nowhere:absent:" in line]


FULL_PAIR = (".manifestos/interplay.md", ".manifestos/commitments.md")
MINIFIED_PAIR = (".manifestos/interplay.min.md", ".manifestos/commitments.min.md")
WRITING_SKILL = "/compile-commitments"
STALE_FILE = f"<stack>\ndry {'0' * 64}\n</stack>\n\nBound.\n"
FILE_WITHOUT_A_BLOCK = "no block\n"


def write_session_files(project: Path, login: Path, names: tuple[str, ...], key: str | None = None) -> None:
    config = load(project)
    elements = config.you.stack if key is None else config.subagents[key].stack
    block = stack_block(resolve_stack(elements, config.directory, config.registry, login))
    for name in names:
        write(project.parent.parent / name, f"{block}\n\nBound.\n")


def test_the_shipped_preamble_is_reported_when_the_project_has_no_override(project, capsys):
    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "preamble") == "OK preamble: shipped"


def test_a_preamble_override_is_reported_by_its_file_name(project, capsys):
    write(project.parent.parent / ".manifestos/preamble.md", "Mine.\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "preamble") == "OK preamble: .manifestos/preamble.md"


def test_current_session_files_are_ok(host, project, capsys):
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)

    _, lines = doctor(capsys, "--config", str(project))

    assert [finding(lines, name) for name in FULL_PAIR + MINIFIED_PAIR] == [f"OK {name}: current" for name in FULL_PAIR + MINIFIED_PAIR]


@pytest.mark.parametrize("flags", [(), ("--minified",)])
def test_an_absent_full_file_warns_with_the_command_that_writes_it_whatever_the_flags_and_exits_0(project, capsys, flags):
    status, lines = doctor(capsys, "--config", str(project), *flags)

    assert [finding(lines, name) for name in FULL_PAIR] == [f"WARN {name}: {name} is missing; run {WRITING_SKILL}" for name in FULL_PAIR]
    assert status == 0


def test_an_absent_minified_file_warns_only_under_the_minified_flag_since_nothing_writes_it_unasked(project, capsys):
    _, without_flag = doctor(capsys, "--config", str(project))
    _, with_flag = doctor(capsys, "--config", str(project), "--minified")

    assert not [line for line in without_flag if ".min.md" in line]
    assert [finding(with_flag, name) for name in MINIFIED_PAIR] == [
        f"WARN {name}: {name} is missing; run {WRITING_SKILL}" for name in MINIFIED_PAIR
    ]


def test_a_stale_session_file_reports_the_changed_element(host, project, capsys):
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)
    write(host / "login" / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION / "manifestos" / "dry.md", "# Dry\n\nChanged.\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, FULL_PAIR[0]) == f"FAIL {FULL_PAIR[0]}: {FULL_PAIR[0]} is stale (changed: dry); run {WRITING_SKILL}"
    assert finding(lines, MINIFIED_PAIR[0]).startswith(f"WARN {MINIFIED_PAIR[0]}: {MINIFIED_PAIR[0]} is stale")


def test_under_the_minified_flag_a_stale_min_file_fails_and_a_stale_full_file_only_warns(project, capsys):
    full, minified = FULL_PAIR[0], MINIFIED_PAIR[0]
    for name in (full, minified):
        write(project.parent.parent / name, STALE_FILE)

    _, lines = doctor(capsys, "--config", str(project), "--minified")

    assert finding(lines, minified) == f"FAIL {minified}: {minified} is stale (changed: dry, write-well); run {WRITING_SKILL}"
    assert finding(lines, full) == f"WARN {full}: {full} is stale (changed: dry, write-well); run {WRITING_SKILL}"


def quoting(path: Path, *quotes: tuple[str, str]) -> None:
    """Append one quote per (element, words) to the session file."""
    path.write_text(path.read_text() + "".join(f'<quote from="{element}">{words}</quote>\n' for element, words in quotes))


def test_quotes_that_stand_in_their_elements_are_counted_on_one_ok_line_whatever_their_line_breaks(host, project, capsys):
    write_session_files(project, host / "login", FULL_PAIR)
    quoting(project.parent.parent / FULL_PAIR[0], ("dry", "One home."), ("write-well", "Well."), ("dry", "Dry\n  One\nhome."))

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, f"quotes {FULL_PAIR[0]}") == f"OK quotes {FULL_PAIR[0]}: 3 stand in their sources"
    assert not [line for line in lines if f"quotes {FULL_PAIR[1]}" in line]


def test_each_quote_whose_element_no_longer_holds_its_words_warns_on_a_line_of_its_own_and_exits_0(host, project, capsys):
    write_session_files(project, host / "login", FULL_PAIR)
    quoting(project.parent.parent / FULL_PAIR[0], ("dry", "Two homes."), ("write-well", "Well."), ("write-well", "One home."))

    status, lines = doctor(capsys, "--config", str(project))

    assert [line for line in lines if " quotes " in line] == [
        f'WARN quotes {FULL_PAIR[0]}: dry no longer holds "Two homes."',
        f'WARN quotes {FULL_PAIR[0]}: write-well no longer holds "One home."',
    ]
    assert status == 0


def test_a_quote_is_held_against_a_block_and_a_file_of_the_project_as_against_an_element(host, project, capsys):
    write(project, "you:\n  stack:\n    - name: dry\n  blocks:\n    tone: Be brief.\n")
    write(project.parent.parent / "CLAUDE.md", "Tests run first.\n")
    write_session_files(project, host / "login", FULL_PAIR)
    quoting(project.parent.parent / FULL_PAIR[0], ("tone", "Be brief."), ("tone", "Be long."), ("CLAUDE.md", "Tests run first."), ("CLAUDE.md", "No tests."))

    _, lines = doctor(capsys, "--config", str(project))

    assert [line for line in lines if " quotes " in line] == [
        f'WARN quotes {FULL_PAIR[0]}: tone no longer holds "Be long."',
        f'WARN quotes {FULL_PAIR[0]}: CLAUDE.md no longer holds "No tests."',
    ]


def test_a_quote_from_a_source_doctor_cannot_read_is_named_as_unchecked(host, project, capsys):
    write_session_files(project, host / "login", FULL_PAIR)
    quoting(project.parent.parent / FULL_PAIR[0], ("dry", "One home."), ("Kim", "Go."), ("ontology", "A session."), ("Kim", "Stop."))

    _, lines = doctor(capsys, "--config", str(project))

    assert [line for line in lines if " quotes " in line] == [
        f"OK quotes {FULL_PAIR[0]}: 1 stand in their sources",
        f"OK quotes {FULL_PAIR[0]}: 3 unchecked, from Kim, ontology: no element, block, or file of the project",
    ]


def test_a_quote_in_a_subagents_keys_file_is_held_against_the_keys_own_blocks(host, project, capsys):
    write(project, CONFIG + "subagents:\n  implementer:\n    stack:\n      - name: dry\n    blocks:\n      scope: Only the parser.\n")
    write_agent_files(project, host / "login", "implementer")
    path = AGENT_PAIRS["implementer"][0]
    quoting(project.parent.parent / path, ("scope", "Only the parser."), ("scope", "All of it."))

    _, lines = doctor(capsys, "--config", str(project))

    assert [line for line in lines if " quotes " in line] == [f'WARN quotes {path}: scope no longer holds "All of it."']


AGENT_CONFIG = CONFIG + "subagents:\n  implementer:\n    - name: dry\n  other:\n    - name: dry\n    - name: write-well\n      source: skill agent-conduct:write-well\n"
AGENT_PAIRS = {key: tuple(f".manifestos/agents/{key}/{name}" for name in ("interplay.md", "commitments.md", "interplay.min.md", "commitments.min.md")) for key in ("implementer", "other")}


def write_agent_files(project: Path, login: Path, key: str, count: int = 4) -> None:
    write_session_files(project, login, AGENT_PAIRS[key][:count], key=key)


def test_a_subagents_key_with_current_session_files_is_ok_in_config_order_after_the_main_session_files(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)
    write_agent_files(project, host / "login", "implementer")
    write_agent_files(project, host / "login", "other")

    _, lines = doctor(capsys, "--config", str(project))

    names = [line.split(": ")[0] for line in lines]
    assert names[names.index("OK .manifestos/commitments.min.md") + 1:][:2] == ["OK stack subagents.implementer", "OK stack subagents.other"]
    assert finding(lines, "stack subagents.implementer") == "OK stack subagents.implementer: 1 elements resolved; session files current"
    assert finding(lines, "stack subagents.other") == "OK stack subagents.other: 2 elements resolved; session files current"


def test_a_lost_quote_in_a_subagents_keys_file_warns_after_the_keys_line(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer")
    path = AGENT_PAIRS["implementer"][0]
    quoting(project.parent.parent / path, ("dry", "Two homes."))

    _, lines = doctor(capsys, "--config", str(project))

    names = [line.split(": ")[0] for line in lines]
    assert names[names.index("OK stack subagents.implementer") + 1] == f"WARN quotes {path}"


def test_a_subagents_key_without_session_files_warns_with_the_path_and_the_keys_command(project, capsys):
    write(project, AGENT_CONFIG)

    status, lines = doctor(capsys, "--config", str(project))

    first = AGENT_PAIRS["implementer"][0]
    assert finding(lines, "stack subagents.implementer") == f"WARN stack subagents.implementer: {first} is missing; run {WRITING_SKILL} implementer"
    assert finding(lines, "stack subagents.other").startswith("WARN stack subagents.other: ")
    assert status == 0


def test_a_keys_line_reports_its_first_fail_else_its_first_warn_among_the_four_files(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer")
    absent, stale = AGENT_PAIRS["implementer"][0], AGENT_PAIRS["implementer"][3]
    (project.parent.parent / absent).unlink()
    write(project.parent.parent / stale, STALE_FILE)

    _, minified = doctor(capsys, "--config", str(project), "--agent", "implementer", "--minified")
    _, full = doctor(capsys, "--config", str(project), "--agent", "implementer")

    assert finding(minified, "stack subagents.implementer") == (
        f"FAIL stack subagents.implementer: {stale} is stale (changed: dry); run {WRITING_SKILL} implementer"
    )
    assert finding(full, "stack subagents.implementer") == (
        f"WARN stack subagents.implementer: {absent} is missing; run {WRITING_SKILL} implementer"
    )


def test_a_keys_line_reports_the_first_of_its_warns_in_file_order_whether_the_file_is_absent_or_faulty(project, capsys):
    write(project, AGENT_CONFIG)
    write(project.parent.parent / AGENT_PAIRS["implementer"][0], FILE_WITHOUT_A_BLOCK)

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack subagents.implementer") == (
        f"WARN stack subagents.implementer: {AGENT_PAIRS['implementer'][0]} has no <stack> block; run {WRITING_SKILL} implementer"
    )


def test_a_keys_line_names_its_stale_commitments_before_its_stale_minified_interplay(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer")
    _, commitments, minified_interplay, _ = AGENT_PAIRS["implementer"]
    for name in (commitments, minified_interplay):
        write(project.parent.parent / name, STALE_FILE)

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack subagents.implementer") == (
        f"WARN stack subagents.implementer: {commitments} is stale (changed: dry); run {WRITING_SKILL} implementer"
    )


def test_a_stale_minified_agent_file_is_the_problem_when_the_full_pair_is_current(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer", count=2)
    write_agent_files(project, host / "login", "other")
    write(project.parent.parent / AGENT_PAIRS["implementer"][2], FILE_WITHOUT_A_BLOCK)

    _, lines = doctor(capsys, "--config", str(project))

    minified = AGENT_PAIRS["implementer"][2]
    assert finding(lines, "stack subagents.implementer") == f"WARN stack subagents.implementer: {minified} has no <stack> block; run {WRITING_SKILL} implementer"


def test_an_unresolvable_element_under_a_key_warns_with_the_resolvers_message(host, project, capsys):
    write(project, CONFIG + "subagents:\n  implementer:\n    - name: kiss\n")

    _, lines = doctor(capsys, "--config", str(project))

    expected = host / "login" / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION / "manifestos" / "kiss.md"
    assert finding(lines, "stack subagents.implementer") == f"WARN stack subagents.implementer: element kiss did not resolve; tried {expected}"


def test_an_empty_subagents_list_warns_as_prompt_would_refuse_it(project, capsys):
    write(project, CONFIG + "subagents:\n  implementer:\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack subagents.implementer") == "WARN stack subagents.implementer: subagents.implementer is empty"


def test_a_failing_you_element_does_not_hide_the_subagents_lines(project, capsys):
    write(project, CONFIG + "  - name: kiss\nsubagents:\n  implementer:\n    - name: dry\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack subagents.implementer").startswith("WARN stack subagents.implementer: ")


def test_agent_match_names_the_key_a_type_matches_after_the_main_session_files(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "dev-cycle:implementer")

    names = [line.split(": ")[0] for line in lines]
    assert names[names.index("OK .manifestos/commitments.min.md") + 1] == "OK agent match"
    assert finding(lines, "agent match") == "OK agent match: dev-cycle:implementer -> implementer"


def test_no_agent_match_line_appears_without_the_agent_flag(project, capsys):
    write(project, AGENT_CONFIG)

    _, lines = doctor(capsys, "--config", str(project))

    assert not [line for line in lines if " agent match:" in line]


def test_a_type_that_falls_through_to_other_warns_with_the_default_stack(project, capsys):
    write(project, AGENT_CONFIG)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "reviewer")

    assert finding(lines, "agent match") == "WARN agent match: reviewer -> other, the default stack"


def test_a_type_that_is_other_itself_matches_without_a_warning(project, capsys):
    write(project, AGENT_CONFIG)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "other")

    assert finding(lines, "agent match") == "OK agent match: other -> other"


def test_a_type_that_matches_no_key_fails_with_the_keys_in_config_order(project, capsys):
    write(project, CONFIG + "subagents:\n  implementer:\n    - name: dry\n  planner:\n    - name: dry\n")

    status, lines = doctor(capsys, "--config", str(project), "--agent", "reviewer")

    assert finding(lines, "agent match") == "FAIL agent match: reviewer matches no subagents key and the config has no other:; keys: implementer, planner"
    assert status == 1


def test_a_type_that_matches_no_key_in_a_config_without_subagents_fails_with_keys_none(project, capsys):
    _, lines = doctor(capsys, "--config", str(project), "--agent", "reviewer")

    assert finding(lines, "agent match") == "FAIL agent match: reviewer matches no subagents key and the config has no other:; keys: none"


def test_a_faulty_file_of_the_matched_key_fails_while_the_other_keys_only_warn(project, capsys):
    write(project, AGENT_CONFIG)
    write(project.parent.parent / AGENT_PAIRS["implementer"][0], FILE_WITHOUT_A_BLOCK)
    write(project.parent.parent / AGENT_PAIRS["other"][0], FILE_WITHOUT_A_BLOCK)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "implementer")

    assert finding(lines, "stack subagents.implementer").startswith("FAIL stack subagents.implementer: ")
    assert finding(lines, "stack subagents.other").startswith("WARN stack subagents.other: ")


def test_a_problem_in_the_matched_keys_elements_fails(project, capsys):
    write(project, CONFIG + "subagents:\n  implementer:\n    - name: kiss\n")

    _, lines = doctor(capsys, "--config", str(project), "--agent", "implementer")

    assert finding(lines, "stack subagents.implementer").startswith("FAIL stack subagents.implementer: element kiss did not resolve")


def test_a_fall_through_type_fails_the_other_keys_problems(project, capsys):
    write(project, AGENT_CONFIG)
    write(project.parent.parent / AGENT_PAIRS["implementer"][0], FILE_WITHOUT_A_BLOCK)
    write(project.parent.parent / AGENT_PAIRS["other"][0], FILE_WITHOUT_A_BLOCK)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "reviewer")

    assert finding(lines, "stack subagents.other").startswith("FAIL stack subagents.other: ")
    assert finding(lines, "stack subagents.implementer").startswith("WARN stack subagents.implementer: ")


def test_the_matched_keys_minified_pair_fails_only_under_the_minified_flag(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer", count=2)
    write(project.parent.parent / AGENT_PAIRS["implementer"][2], FILE_WITHOUT_A_BLOCK)

    _, plain = doctor(capsys, "--config", str(project), "--agent", "implementer")
    _, minified = doctor(capsys, "--config", str(project), "--agent", "implementer", "--minified")

    assert finding(plain, "stack subagents.implementer").startswith("WARN stack subagents.implementer: ")
    assert finding(minified, "stack subagents.implementer").startswith("FAIL stack subagents.implementer: ")


def test_a_stale_full_file_of_the_matched_key_only_warns_under_the_minified_flag(host, project, capsys):
    write(project, AGENT_CONFIG)
    write_agent_files(project, host / "login", "implementer")
    stale = AGENT_PAIRS["implementer"][0]
    write(project.parent.parent / stale, STALE_FILE)

    _, lines = doctor(capsys, "--config", str(project), "--agent", "implementer", "--minified")

    assert finding(lines, "stack subagents.implementer") == (
        f"WARN stack subagents.implementer: {stale} is stale (changed: dry); run {WRITING_SKILL} implementer"
    )


def test_the_you_stack_only_warns_when_agent_names_another_stack(project, capsys):
    write(project, CONFIG + "  - name: kiss\nsubagents:\n  implementer:\n    - name: dry\n")

    _, lines = doctor(capsys, "--config", str(project), "--agent", "implementer")

    assert finding(lines, "stack you").startswith("WARN stack you: element kiss did not resolve")


@pytest.mark.parametrize(
    ("files_without_a_block", "warned"), [((), FULL_PAIR), (FULL_PAIR + MINIFIED_PAIR, FULL_PAIR + MINIFIED_PAIR)], ids=["absent", "without-a-block"],
)
def test_the_main_stacks_session_files_only_warn_when_agent_names_another_stack(host, project, capsys, files_without_a_block, warned):
    write(project, AGENT_CONFIG)
    for name in files_without_a_block:
        write(project.parent.parent / name, FILE_WITHOUT_A_BLOCK)
    write_agent_files(project, host / "login", "implementer")
    write_agent_files(project, host / "login", "other")

    status, lines = doctor(capsys, "--config", str(project), "--agent", "implementer")

    assert [finding(lines, name).split(":")[0] for name in warned] == [f"WARN {name}" for name in warned]
    assert status == 0


needs_digests = pytest.mark.skipif(importlib.util.find_spec("unharness.digests") is None, reason="C1 has not landed unharness.digests")
DIGESTED_CONFIG = "you:\n  - name: dry\n    purpose: one home\n  - name: kiss\n  - name: write-well\n    source: skill agent-conduct:write-well\n"
LONG_BODY = " ".join(f"word{number}" for number in range(40))
DRY_DIGEST = "Dry in five plain words."
KISS_DIGEST = "Kiss in five plain words."
STACK_DIGEST = "Both in four words."
STEMS = ("dry", "kiss", "dry+kiss")


def plugin_folder(host: Path) -> Path:
    return host / "login" / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION


def stamp(host: Path, project: Path, folder: Path, *stems: str) -> None:
    """Write the index entries for the stems in the folder's index, with the manifestos' current hashes."""
    config = load(project)
    hashes = {document.name: document.sha256 for document in resolve_stack(config.you.stack, config.directory, config.registry, host / "login")}
    index_path = folder / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    for stem in stems:
        index[stem] = {slug: hashes[slug] for slug in stem.split("+")}
    write(index_path, json.dumps(index))


@pytest.fixture
def healthy(host, project) -> Path:
    """A project with every artifact current: three elements, three plugin digests with their index, and all four session files."""
    for slug in ("dry", "kiss"):
        write(plugin_folder(host) / "manifestos" / f"{slug}.md", f"# {slug}\n\n{LONG_BODY}\n")
    write(project, DIGESTED_CONFIG)
    digests = plugin_folder(host) / "digests"
    write(digests / "dry.md", DRY_DIGEST)
    write(digests / "kiss.md", KISS_DIGEST)
    write(digests / "stacks" / "dry+kiss.md", STACK_DIGEST)
    stamp(host, project, digests, *STEMS)
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)
    return project


@needs_digests
def test_a_healthy_project_gives_one_ok_line_per_check_and_exits_0(healthy, capsys):
    status, lines = doctor(capsys, "--config", str(healthy))

    assert status == 0
    assert [line.split(": ")[0] for line in lines] == [
        "OK layout", "OK config", "OK element dry", "OK element kiss", "OK element write-well", "OK stack you", "OK skill agent-conduct:write-well",
        "OK digest dry", "OK digest kiss", "OK digest dry+kiss", "OK cover",
        *(f"OK {name}" for name in FULL_PAIR + MINIFIED_PAIR),
        "OK preamble", "OK claude", "OK switch registry", *(f"OK {name}" for name in SWITCH_NAMES), "OK uv", "OK manifesto plugin",
        "OK prompt size",
    ]


@needs_digests
def test_a_digest_line_names_where_the_digest_lives_and_that_it_is_current(healthy, capsys):
    _, lines = doctor(capsys, "--config", str(healthy))

    assert [finding(lines, f"digest {stem}") for stem in STEMS] == [f"OK digest {stem}: plugin, current" for stem in STEMS]


@needs_digests
def test_a_local_digest_wins_over_the_plugins(host, healthy, capsys):
    write(healthy.parent.parent / ".manifestos" / "digests" / "dry.md", "Local dry.")
    stamp(host, healthy, healthy.parent.parent / ".manifestos" / "digests", "dry")

    _, lines = doctor(capsys, "--config", str(healthy))

    assert finding(lines, "digest dry") == "OK digest dry: local, current"


@needs_digests
def test_a_missing_single_digest_warns_without_flags_and_fails_under_digests(host, healthy, capsys):
    (plugin_folder(host) / "digests" / "kiss.md").unlink()
    expected = (
        f"digest kiss: no digest for kiss: tried {healthy.parent.parent / '.manifestos' / 'digests' / 'kiss.md'} "
        f"and {plugin_folder(host) / 'digests' / 'kiss.md'}; run /compile-digest kiss"
    )

    _, plain = doctor(capsys, "--config", str(healthy))
    status, flagged = doctor(capsys, "--config", str(healthy), "--digests")

    assert finding(plain, "digest kiss") == f"WARN {expected}"
    assert finding(flagged, "digest kiss") == f"FAIL {expected}"
    assert status == 1


@needs_digests
def test_a_missing_single_that_a_stack_digest_covers_only_warns_under_stack_digests(host, healthy, capsys):
    (plugin_folder(host) / "digests" / "kiss.md").unlink()

    status, lines = doctor(capsys, "--config", str(healthy), "--stack-digests")

    assert finding(lines, "digest kiss").startswith("WARN digest kiss: no digest for kiss")
    assert finding(lines, "cover") == "OK cover: dry+kiss; 4 words"
    assert status == 0


@needs_digests
def test_a_stale_single_digest_warns_without_flags_and_fails_under_digests(host, healthy, capsys):
    write(plugin_folder(host) / "manifestos" / "dry.md", "# dry\n\nChanged.\n")
    write_session_files(healthy, host / "login", FULL_PAIR + MINIFIED_PAIR)
    path = plugin_folder(host) / "digests" / "dry.md"
    expected = f"digest dry: {path} is stale (changed: dry); run /compile-digest dry"

    _, plain = doctor(capsys, "--config", str(healthy))
    _, flagged = doctor(capsys, "--config", str(healthy), "--digests")

    assert finding(plain, "digest dry") == f"WARN {expected}"
    assert finding(flagged, "digest dry") == f"FAIL {expected}"


@needs_digests
def test_a_stack_digest_without_an_index_entry_fails_only_under_stack_digests(host, healthy, capsys):
    index_path = plugin_folder(host) / "digests" / "index.json"
    index = json.loads(index_path.read_text())
    del index["dry+kiss"]
    write(index_path, json.dumps(index))
    stack_path = plugin_folder(host) / "digests" / "stacks" / "dry+kiss.md"
    expected = f"digest dry+kiss: {stack_path} has no entry in {index_path}; run unharness stamp {stack_path}"

    _, singles_only = doctor(capsys, "--config", str(healthy), "--digests")
    _, with_stacks = doctor(capsys, "--config", str(healthy), "--stack-digests")

    assert finding(singles_only, "digest dry+kiss") == f"WARN {expected}"
    assert finding(with_stacks, "digest dry+kiss") == f"FAIL {expected}"


@needs_digests
def test_a_malformed_index_gives_its_message_on_every_digest_line_it_covers(host, healthy, capsys):
    index_path = plugin_folder(host) / "digests" / "index.json"
    write(index_path, "[]")

    _, lines = doctor(capsys, "--config", str(healthy))

    message = f"{index_path} is not a JSON object of stems to slug hashes; fix or delete it, then run unharness stamp on each digest it covers"
    assert [finding(lines, f"digest {stem}") for stem in STEMS] == [f"WARN digest {stem}: {message}" for stem in STEMS]


@needs_digests
def test_the_cover_line_names_the_chosen_stems_in_render_order_and_their_words(healthy, capsys):
    _, best_case = doctor(capsys, "--config", str(healthy))
    _, singles = doctor(capsys, "--config", str(healthy), "--digests")

    assert finding(best_case, "cover") == "OK cover: dry+kiss; 4 words"
    assert finding(singles, "cover") == "OK cover: dry, kiss; 10 words"


@needs_digests
def test_a_cover_that_the_flags_cannot_reach_fails_and_without_flags_only_warns(host, healthy, capsys):
    (plugin_folder(host) / "digests" / "kiss.md").unlink()

    _, plain = doctor(capsys, "--config", str(healthy))
    status, flagged = doctor(capsys, "--config", str(healthy), "--digests")

    assert finding(plain, "cover").startswith("OK cover: dry+kiss")
    assert finding(flagged, "cover").startswith("FAIL cover: no digest for kiss")
    assert status == 1


@needs_digests
def test_a_cover_with_no_digest_for_a_manifesto_warns_without_flags(host, healthy, capsys):
    (plugin_folder(host) / "digests" / "stacks" / "dry+kiss.md").unlink()
    (plugin_folder(host) / "digests" / "kiss.md").unlink()

    status, lines = doctor(capsys, "--config", str(healthy))

    assert finding(lines, "cover").startswith("WARN cover: no digest for kiss")
    assert status == 0


AGENT_SUBAGENTS = "subagents:\n  other:\n    - name: dry\n"


@needs_digests
def test_under_agent_a_missing_single_digest_and_its_cover_only_warn_under_digests(host, healthy, capsys):
    write(healthy, DIGESTED_CONFIG + AGENT_SUBAGENTS)
    (plugin_folder(host) / "digests" / "kiss.md").unlink()

    _, lines = doctor(capsys, "--config", str(healthy), "--agent", "worker", "--digests")

    assert finding(lines, "digest kiss").startswith("WARN digest kiss: no digest for kiss")
    assert finding(lines, "cover").startswith("WARN cover: no digest for kiss")


@needs_digests
def test_under_agent_a_stale_single_digest_only_warns_under_digests(host, healthy, capsys):
    write(healthy, DIGESTED_CONFIG + AGENT_SUBAGENTS)
    write(plugin_folder(host) / "manifestos" / "dry.md", "# dry\n\nChanged.\n")

    _, lines = doctor(capsys, "--config", str(healthy), "--agent", "worker", "--digests")

    assert finding(lines, "digest dry").startswith("WARN digest dry: ")


@needs_digests
def test_under_agent_a_stack_digest_without_an_index_entry_only_warns_under_stack_digests(host, healthy, capsys):
    write(healthy, DIGESTED_CONFIG + AGENT_SUBAGENTS)
    index_path = plugin_folder(host) / "digests" / "index.json"
    index = json.loads(index_path.read_text())
    del index["dry+kiss"]
    write(index_path, json.dumps(index))

    _, lines = doctor(capsys, "--config", str(healthy), "--agent", "worker", "--stack-digests")

    assert finding(lines, "digest dry+kiss").startswith("WARN digest dry+kiss: ")


@pytest.mark.parametrize("flags, cover_status", [
    ((), "WARN"), (("--digests",), "FAIL"), (("--stack-digests",), "FAIL"), (("--agent", "worker", "--digests"), "WARN"),
])
def test_a_digest_that_is_not_utf_8_gives_the_cover_and_prompt_size_lines_its_message(host, healthy, capsys, flags, cover_status):
    write(healthy, DIGESTED_CONFIG + AGENT_SUBAGENTS)
    unreadable = plugin_folder(host) / "digests" / "kiss.md"
    unreadable.write_bytes(NOT_UTF_8_BYTES)

    _, lines = doctor(capsys, "--config", str(healthy), *flags)

    message = f"{unreadable} cannot be read: not UTF-8 text"
    assert finding(lines, "cover") == f"{cover_status} cover: {message}"
    assert finding(lines, "prompt size") == f"WARN prompt size: shortest mode cannot compile: {message}"
    assert finding(lines, "digest kiss") == "OK digest kiss: plugin, current"


WORKER_CONFIG = (
    "you:\n  - name: alpha\nsubagents:\n  worker:\n    - name: beta\n    - name: gamma\n    - name: delta\n  implementer:\n    - name: alpha\n"
)
WORKER_FILES = tuple(name.replace(".manifestos/", ".manifestos/agents/worker/") for name in FULL_PAIR + MINIFIED_PAIR)
WORKER_WITHOUT_FILES = f"WARN stack subagents.worker: {WORKER_FILES[0]} is missing; run {WRITING_SKILL} worker"


@pytest.fixture
def worker_project(host, project, capsys) -> Path:
    """A project whose worker key lists three manifestos that you: does not, with a stamped local digest for each manifesto and two stack digests of the worker's."""
    for slug in ("alpha", "beta", "gamma", "delta"):
        write(plugin_folder(host) / "manifestos" / f"{slug}.md", f"# {slug}\n")
    write(project, WORKER_CONFIG)
    for stem in ("alpha", "beta", "gamma", "delta", "beta+gamma", "delta+gamma"):
        digest = write(project.parent / "digests" / f"{stem}.md", f"{stem} digest")
        main(["stamp", "--config", str(project), str(digest)])
    capsys.readouterr()
    return project


def test_a_stale_digest_that_the_matched_key_alone_lists_fails_its_line_only_under_a_digest_flag(host, worker_project, capsys):
    write(plugin_folder(host) / "manifestos" / "gamma.md", "# gamma\n\nChanged.\n")

    status, flagged = doctor(capsys, "--config", str(worker_project), "--agent", "worker", "--digests")
    plain_status, plain = doctor(capsys, "--config", str(worker_project), "--agent", "worker")

    gamma = worker_project.parent / "digests" / "gamma.md"
    assert finding(flagged, "stack subagents.worker") == (
        f"FAIL stack subagents.worker: {gamma} is stale (changed: gamma); run /compile-digest gamma"
    )
    assert finding(flagged, "cover") == "OK cover: alpha; 2 words"
    assert finding(plain, "stack subagents.worker") == WORKER_WITHOUT_FILES
    assert (status, plain_status) == (1, 0)


WORKER_DIGEST_FAULTS = [
    pytest.param("--digests", {"digests/index.json": b"{}"}, "has no entry in", id="no-index-entry"),
    pytest.param("--digests", {"digests/index.json": b'{"beta": {"beta": "old"}}'}, "is stale (changed: beta)", id="stale"),
    pytest.param("--digests", {"digests/gamma.md": None}, "no digest for gamma: tried", id="absent"),
    pytest.param("--digests", {"config.yaml": WORKER_CONFIG.replace("delta", "beta").encode()}, "manifesto beta appears twice", id="named-twice"),
    pytest.param("--stack-digests", {f"digests/{slug}.md": None for slug in ("beta", "gamma", "delta")}, "add --overlap", id="needs-overlap"),
    pytest.param("--digests", {"digests/index.json": b"[]"}, "is not a JSON object", id="malformed-index"),
    pytest.param("--digests", {"digests/gamma.md": NOT_UTF_8_BYTES}, "cannot be read: not UTF-8 text", id="not-utf-8"),
    pytest.param("--stack-digests", {"digests/beta+gamma.md": NOT_UTF_8_BYTES}, "cannot be read: not UTF-8 text", id="stack-digest-not-utf-8"),
]


@pytest.mark.parametrize("flag, files, fault", WORKER_DIGEST_FAULTS)
def test_the_matched_keys_line_fails_with_the_digest_message_that_stops_its_prompt_before_a_faulty_session_file(
    worker_project, capsys, flag, files, fault,
):
    write(worker_project.parent.parent / WORKER_FILES[0], FILE_WITHOUT_A_BLOCK)
    for name, content in files.items():
        path = worker_project.parent / name
        if content is None:
            path.unlink()
        else:
            path.write_bytes(content)
    prompt_status = main(["prompt", "--config", str(worker_project), "--agent", "worker", flag])
    message = capsys.readouterr().err.removeprefix("unharness: ").removesuffix("\n")

    status, lines = doctor(capsys, "--config", str(worker_project), "--agent", "worker", flag)

    assert fault in message
    assert finding(lines, "stack subagents.worker") == f"FAIL stack subagents.worker: {message}"
    assert (prompt_status, status) == (1, 1)


@pytest.mark.parametrize("flag", ["--digests", "--stack-digests"])
def test_a_matched_key_with_usable_digests_has_its_session_files_judged_under_a_digest_flag(host, worker_project, capsys, flag):
    write_session_files(worker_project, host / "login", WORKER_FILES, key="worker")
    _, current = doctor(capsys, "--config", str(worker_project), "--agent", "worker", flag)
    write(worker_project.parent.parent / WORKER_FILES[1], FILE_WITHOUT_A_BLOCK)
    _, faulty = doctor(capsys, "--config", str(worker_project), "--agent", "worker", flag)

    assert finding(current, "stack subagents.worker") == "OK stack subagents.worker: 3 elements resolved; session files current"
    assert finding(faulty, "stack subagents.worker") == (
        f"FAIL stack subagents.worker: {WORKER_FILES[1]} has no <stack> block; run {WRITING_SKILL} worker"
    )


@pytest.mark.parametrize("worker_list, problem", [
    ("    - name: gamma\n    - name: absent\n", "element absent did not resolve; tried "), ("", "subagents.worker is empty"),
], ids=["unresolved-element", "empty-list"])
def test_a_problem_in_the_matched_keys_list_comes_before_its_stale_digest(worker_project, capsys, worker_list, problem):
    write(worker_project, f"you:\n  - name: alpha\nsubagents:\n  worker:\n{worker_list}")
    write(worker_project.parent / "digests" / "index.json", json.dumps({"gamma": {"gamma": "old"}}))

    _, lines = doctor(capsys, "--config", str(worker_project), "--agent", "worker", "--digests")

    assert finding(lines, "stack subagents.worker").startswith(f"FAIL stack subagents.worker: {problem}")


@pytest.mark.parametrize("arguments", [(), ("--agent", "implementer")], ids=["without-agent", "another-keys-type"])
def test_a_key_that_the_type_does_not_match_gets_no_digest_check(worker_project, capsys, arguments):
    (worker_project.parent / "digests" / "gamma.md").unlink()

    status, lines = doctor(capsys, "--config", str(worker_project), *arguments, "--digests")

    assert finding(lines, "stack subagents.worker") == WORKER_WITHOUT_FILES
    assert status == 0


@pytest.fixture
def split_digests_project(host, worker_project, capsys) -> Path:
    """The worker project with the digest of you: in the plugin folder, so that the worker alone loads the local digests and their index."""
    digest = write(plugin_folder(host) / "digests" / "alpha.md", "alpha digest")
    main(["stamp", "--config", str(worker_project), str(digest)])
    capsys.readouterr()
    (worker_project.parent / "digests" / "alpha.md").unlink()
    return worker_project


@pytest.mark.parametrize("file_name, spoil, reason", UNREADABLE_DIGEST_FILES)
def test_a_digest_or_index_of_you_that_cannot_be_read_fails_the_cover_among_every_check(
    host, split_digests_project, capsys, file_name, spoil, reason,
):
    _, healthy_lines = doctor(capsys, "--config", str(split_digests_project), "--digests")
    unreadable = plugin_folder(host) / "digests" / file_name.format(stem="alpha")
    spoil(unreadable)

    status, lines = doctor(capsys, "--config", str(split_digests_project), "--digests")

    message = f"{unreadable} cannot be read: {reason}"
    assert finding(lines, "cover") == f"FAIL cover: {message}"
    assert finding(lines, "prompt size") == f"WARN prompt size: shortest mode cannot compile: {message}"
    assert (status, checks(lines)) == (1, checks(healthy_lines))


@pytest.mark.parametrize("file_name, spoil, reason", UNREADABLE_DIGEST_FILES)
def test_a_digest_or_index_that_the_matched_key_alone_loads_and_cannot_be_read_fails_its_line_and_changes_no_other(
    split_digests_project, capsys, file_name, spoil, reason,
):
    arguments = ("--config", str(split_digests_project), "--agent", "worker", "--digests")
    _, healthy_lines = doctor(capsys, *arguments)
    unreadable = split_digests_project.parent / "digests" / file_name.format(stem="gamma")
    spoil(unreadable)

    status, lines = doctor(capsys, *arguments)

    failure = f"FAIL stack subagents.worker: {unreadable} cannot be read: {reason}"
    assert lines == [failure if line == WORKER_WITHOUT_FILES else line for line in healthy_lines]
    assert (status, lines.count(failure)) == (1, 1)


@needs_digests
def test_overlap_without_stack_digests_fails_the_cover_line_with_the_flags_message(healthy, capsys):
    status, lines = doctor(capsys, "--config", str(healthy), "--overlap")

    assert finding(lines, "cover") == "FAIL cover: --overlap requires --stack-digests"
    assert status == 1


@needs_digests
def test_prompt_size_counts_the_full_prompt_and_the_shortest_one(healthy, capsys):
    _, lines = doctor(capsys, "--config", str(healthy))

    full, shortest = map(int, re.fullmatch(r"OK prompt size: full (\d+) words; shortest (\d+) words", finding(lines, "prompt size")).groups())
    assert shortest < full


@needs_digests
def test_a_shortest_mode_that_cannot_compile_warns_in_the_size_line_with_its_message(host, healthy, capsys):
    (plugin_folder(host) / "digests" / "stacks" / "dry+kiss.md").unlink()
    (plugin_folder(host) / "digests" / "kiss.md").unlink()

    _, lines = doctor(capsys, "--config", str(healthy))

    assert finding(lines, "prompt size").startswith("WARN prompt size: shortest mode cannot compile: no digest for kiss")



def test_an_empty_stack_fails_the_you_stack_line_as_prompt_would(project, capsys):
    write(project, "you:\n")

    status, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack you") == "FAIL stack you: the stack is empty"
    assert status == 1


def test_a_config_that_binds_subagents_alone_passes_without_a_you_stack(project, capsys):
    write(project, "subagents:\n  implementer:\n    - name: dry\n")

    status, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "stack you") == "OK stack you: none; this config binds subagents alone, and no session starts from it"
    assert status == 0


def test_an_element_that_does_not_resolve_fails_the_you_stack_line_with_its_message(host, project, capsys):
    write(project, CONFIG + "  - name: kiss\n")

    _, lines = doctor(capsys, "--config", str(project))

    expected = host / "login" / CACHE / "manifesto" / MANIFESTO_PLUGIN_VERSION / "manifestos" / "kiss.md"
    assert finding(lines, "stack you") == f"FAIL stack you: element kiss did not resolve; tried {expected}"


def test_an_element_that_does_not_resolve_leaves_out_the_checks_that_need_the_stack(project, capsys):
    write(project, CONFIG + "  - name: kiss\n")

    _, lines = doctor(capsys, "--config", str(project))

    names = [line.split(": ")[0].split(" ", 1)[1] for line in lines]
    assert names == ["layout", "config", "element dry", "element write-well", "element kiss", "stack you", "skill agent-conduct:write-well", "preamble", "claude", "switch registry", *SWITCH_NAMES, "uv", "manifesto plugin"]


@needs_digests
def test_warnings_alone_exit_0(host, healthy, capsys):
    install_stub(host / "bin", "claude", STUB_VERSION.format(version="2.1.312"))

    status, lines = doctor(capsys, "--config", str(healthy))

    assert finding(lines, "claude").startswith("WARN claude")
    assert status == 0


@needs_digests
def test_doctor_makes_no_network_call(healthy, capsys, monkeypatch):
    def refuse(*arguments, **keywords):
        raise AssertionError("doctor opened a socket")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    status, _ = doctor(capsys, "--config", str(healthy))

    assert status == 0


@needs_digests
def test_a_stale_single_fails_under_stack_digests_since_the_flag_implies_digests(host, healthy, capsys):
    write(plugin_folder(host) / "manifestos" / "dry.md", "# dry\n\nChanged.\n")
    write_session_files(healthy, host / "login", FULL_PAIR + MINIFIED_PAIR)

    status, lines = doctor(capsys, "--config", str(healthy), "--stack-digests")

    assert finding(lines, "digest dry").startswith("FAIL digest dry: ")
    assert status == 1


@needs_digests
@pytest.mark.parametrize("compiled_files, faulty_text", [
    (FULL_PAIR + MINIFIED_PAIR, None), ((), None), (FULL_PAIR + MINIFIED_PAIR, STALE_FILE), (FULL_PAIR + MINIFIED_PAIR, FILE_WITHOUT_A_BLOCK),
], ids=["compiled", "uncompiled", "one-stale-of-each-pair", "one-without-a-block-of-each-pair"])
@pytest.mark.parametrize("config", [
    "you:\n  - name: dry\n",
    "you:\n  stack:\n    - name: dry\n  blocks:\n    tone: Be brief.\n    reading:\n      file: reading.md\n",
])
def test_prompt_size_equals_the_word_count_of_the_forced_prompts_it_names(host, project, capsys, config, compiled_files, faulty_text):
    write(plugin_folder(host) / "manifestos" / "dry.md", "# dry\n\nOne two.\n")
    write(project, config)
    write(project.parent.parent / "reading.md", "---\ntitle: Reading\n---\nRead the date and the folder.\n")
    write(plugin_folder(host) / "digests" / "dry.md", "Short.")
    stamp(host, project, plugin_folder(host) / "digests", "dry")
    write_session_files(project, host / "login", compiled_files)
    for full_file in (project.parent.parent / name for name in compiled_files if name in FULL_PAIR):
        write(full_file, full_file.read_text() + "Bound at more length than the min pair.\n")
    if faulty_text:
        for name in (FULL_PAIR[0], MINIFIED_PAIR[1]):
            write(project.parent.parent / name, faulty_text)
    prompts = {}
    for key, flags in (("full", []), ("shortest", ["--stack-digests", "--overlap", "--minified"])):
        main(["prompt", "--force", "--config", str(project), *flags])
        prompts[key] = len(capsys.readouterr().out.split())

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "prompt size") == f"OK prompt size: full {prompts['full']} words; shortest {prompts['shortest']} words"


MALFORMED_RECORDS = [
    "[]",
    '{"plugins": null}',
    '{"plugins": []}',
    '{"plugins": {"manifesto@marketplace": null}}',
    '{"plugins": {"manifesto@marketplace": [3]}}',
    '{"plugins": {"manifesto@marketplace": [{"scope": "user"}]}}',
]


@pytest.mark.parametrize("content", MALFORMED_RECORDS)
def test_a_malformed_installed_plugins_file_counts_as_no_record_instead_of_crashing(host, missing_config, capsys, content):
    write(host / "login" / "plugins" / "installed_plugins.json", content)

    status, lines = doctor(capsys, *missing_config)

    assert status == 1
    assert finding(lines, "manifesto plugin") == f"FAIL manifesto plugin: absent from {host / 'login' / 'plugins' / 'installed_plugins.json'}"


def test_an_unusable_record_of_one_plugin_leaves_the_records_of_the_others_standing(host, missing_config, capsys):
    write(host / "login" / "plugins" / "installed_plugins.json", json.dumps({"plugins": {
        "manifesto@marketplace": [{"version": MANIFESTO_PLUGIN_VERSION}],
        "other@marketplace": [{"scope": "user"}, 3],
    }}))

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "manifesto plugin") == f"OK manifesto plugin: {MANIFESTO_PLUGIN_VERSION}; {MANIFESTO_PLUGIN_NOTE}"


def test_a_uvx_without_uv_prints_the_one_path_found(host, missing_config, capsys):
    (host / "bin" / "uv").unlink()

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "uv") == f"OK uv: {host / 'bin' / 'uvx'}"


def test_the_config_line_prints_the_absolute_path_of_a_relative_config(project, capsys, monkeypatch):
    monkeypatch.chdir(project.parent)

    _, lines = doctor(capsys, "--config", project.name)

    assert lines[1] == f"OK config: {project.resolve()}"


def test_a_stack_of_skills_alone_reports_a_cover_of_none(project, capsys):
    write(project, "you:\n  - name: write-well\n    source: skill agent-conduct:write-well\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "cover") == "OK cover: none; 0 words"


def registry_of(monkeypatch, entries: list[dict]) -> None:
    monkeypatch.setattr("unharness.cli.shipped_switches", lambda: parse_switches(json.dumps(entries)))


def switch_entry(**overrides) -> dict:
    return {
        "name": "SWITCH_ONE", "kind": "env", "value": "1", "removes": "Some text", "documented": True, "control": True,
        "verified": [TESTED_CLAUDE], "default": True, "option": None, **overrides,
    }


def test_the_switch_registry_line_names_the_newest_version_and_the_entry_count(missing_config, capsys):
    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "switch registry") == f"OK switch registry: newest {NEWEST_VERIFIED_CLAUDE}; {len(SWITCH_NAMES)} switches"


def test_the_three_compaction_settings_follow_disable_all_hooks_as_switch_lines(missing_config, capsys):
    _, lines = doctor(capsys, *missing_config)

    after_hooks = lines[lines.index("OK switch settings disableAllHooks: verified at 2.1.309") + 1:][:3]
    assert after_hooks == [
        "OK switch settings autoCompactEnabled: verified at 2.1.309",
        "OK switch settings autoCompactWindow: verified at 2.1.309",
        "OK switch settings idleCompaction: verified at 2.1.309",
    ]


def test_every_switch_verified_at_the_version_in_use_is_ok_in_registry_order(missing_config, capsys):
    _, lines = doctor(capsys, *missing_config)

    switch_lines = [line for line in lines if " switch " in line and "registry" not in line]
    assert switch_lines == [f"OK {name}: verified at {TESTED_CLAUDE}" for name in SWITCH_NAMES]


def test_a_version_off_the_registry_warns_on_every_switch_with_both_versions(host, missing_config, capsys):
    install_stub(host / "bin", "claude", STUB_VERSION.format(version="2.1.312"))

    status, lines = doctor(capsys, *missing_config)

    switch_lines = [line for line in lines if " switch " in line and "registry" not in line]
    assert switch_lines == [f"WARN {name}: verified at {TESTED_CLAUDE}, not at 2.1.312" for name in SWITCH_NAMES]


@pytest.mark.parametrize("claude_stub", [None, STUB_SILENT])
def test_a_claude_whose_version_is_unknown_warns_on_every_switch_with_the_newest_version(host, missing_config, capsys, claude_stub):
    if claude_stub is None:
        (host / "bin" / "claude").unlink()
    else:
        install_stub(host / "bin", "claude", claude_stub)

    _, lines = doctor(capsys, *missing_config)

    switch_lines = [line for line in lines if " switch " in line and "registry" not in line]
    assert switch_lines == [f"WARN {name}: verified at {NEWEST_VERIFIED_CLAUDE}, claude version unknown" for name in SWITCH_NAMES]


def test_a_switch_not_verified_at_the_chosen_version_is_left_out_and_names_its_last_version(missing_config, capsys, monkeypatch):
    registry_of(monkeypatch, [
        switch_entry(name="DROPPED", verified=["2.1.300"]),
        switch_entry(name="KEPT", removes="Other", verified=["2.1.300", TESTED_CLAUDE]),
    ])

    _, lines = doctor(capsys, *missing_config)

    assert finding(lines, "switch env DROPPED") == "WARN switch env DROPPED: left out; last verified at 2.1.300"
    assert finding(lines, "switch env KEPT") == f"OK switch env KEPT: verified at {TESTED_CLAUDE}"


def test_claude_version_replaces_the_detected_version_in_the_switch_lines_alone(host, missing_config, capsys, monkeypatch):
    registry_of(monkeypatch, [switch_entry(verified=["2.1.300", TESTED_CLAUDE])])
    (host / "bin" / "claude").unlink()

    _, lines = doctor(capsys, *missing_config, "--claude-version", "2.1.300")

    assert finding(lines, "claude") == "WARN claude: not on PATH; a shell function can still launch it"
    assert finding(lines, "switch env SWITCH_ONE") == "OK switch env SWITCH_ONE: verified at 2.1.300"


def test_claude_version_off_the_registry_chooses_the_nearest_lower_version(missing_config, capsys):
    _, lines = doctor(capsys, *missing_config, "--claude-version", "2.1.400")

    assert finding(lines, "switch env CLAUDE_CODE_ATTRIBUTION_HEADER") == (
        f"WARN switch env CLAUDE_CODE_ATTRIBUTION_HEADER: verified at {NEWEST_VERIFIED_CLAUDE}, not at 2.1.400"
    )


def test_a_malformed_claude_version_fails_in_one_line_with_status_1(missing_config, capsys):
    status = main(["doctor", *missing_config, "--claude-version", "latest"])

    captured = capsys.readouterr()
    assert (status, captured.out, captured.err) == (1, "", "unharness: --claude-version takes X.Y.Z, got latest\n")


def test_no_switch_line_fails_whatever_the_version(missing_config, capsys, monkeypatch):
    registry_of(monkeypatch, [switch_entry(verified=["2.1.300"]), switch_entry(name="TWO", verified=["2.1.300", "2.1.400"], removes="Other")])

    _, lines = doctor(capsys, *missing_config, "--claude-version", "1.0.0")

    assert [line for line in lines if line.startswith("FAIL switch")] == []
    assert len([line for line in lines if line.startswith("WARN switch env")]) == 2


BLOCKS_CONFIG = (
    "you:\n  stack:\n    - name: dry\n      purpose: one home\n    - name: write-well\n      source: skill agent-conduct:write-well\n"
    "  blocks:\n    tone: Answer in plain words.\n    reading:\n      file: .manifestos/blocks/reading.md\n"
    "subagents:\n  implementer:\n    stack:\n      - name: dry\n    blocks:\n      scope:\n        file: scope.md\n"
    "  reviewer:\n    stack:\n      - name: dry\n    blocks:\n      focus: Read the diff.\n"
)


@pytest.fixture
def blocks_project(project) -> Path:
    """The project with blocks for you and two keys; you's file exists and implementer's does not."""
    write(project, BLOCKS_CONFIG)
    write(project.parent.parent / ".manifestos/blocks/reading.md", "Read the date.\n")
    return project


def test_each_block_prints_one_line_by_its_path_after_the_subagent_stacks_and_before_the_preamble(blocks_project, capsys):
    _, lines = doctor(capsys, "--config", str(blocks_project))

    folder = blocks_project.parent.parent
    names = [line.split(": ")[0] for line in lines]
    first = names.index("OK you.blocks.tone")
    assert lines[first:first + 4] == [
        TONE_LINE,
        f"OK you.blocks.reading: {folder / '.manifestos/blocks/reading.md'}",
        f"WARN subagents.implementer.blocks.scope: subagents.implementer.blocks.scope did not resolve; tried {folder / 'scope.md'}",
        "OK subagents.reviewer.blocks.focus: one line",
    ]
    assert names[first - 1].endswith(" stack subagents.reviewer") and names[first + 4] == "OK preamble"


def remove(path: Path) -> None:
    path.unlink(missing_ok=True)


def empty(path: Path) -> None:
    write(path, "---\ntitle: Empty\n---\n\n")


LOADED_AGENT_STATUSES = [((), "FAIL", "WARN"), (("--agent", "implementer"), "WARN", "FAIL")]


@pytest.mark.parametrize("spoil, problem", [(remove, "did not resolve; tried"), (empty, "has no text in")])
@pytest.mark.parametrize("arguments, you_status, implementer_status", LOADED_AGENT_STATUSES)
def test_a_missing_or_empty_block_file_fails_for_the_loaded_agent_and_warns_for_another(
    blocks_project, capsys, spoil, problem, arguments, you_status, implementer_status,
):
    folder = blocks_project.parent.parent
    reading, scope = folder / ".manifestos/blocks/reading.md", folder / "scope.md"
    spoil(reading)
    spoil(scope)

    _, lines = doctor(capsys, "--config", str(blocks_project), *arguments)

    assert finding(lines, "you.blocks.reading") == f"{you_status} you.blocks.reading: you.blocks.reading {problem} {reading}"
    assert finding(lines, "subagents.implementer.blocks.scope") == (
        f"{implementer_status} subagents.implementer.blocks.scope: subagents.implementer.blocks.scope {problem} {scope}"
    )


def checks(lines: list[str]) -> list[str]:
    """Return the check name of each doctor line, its status left out."""
    return [line.split(": ")[0].partition(" ")[2] for line in lines]


@pytest.mark.parametrize("unreadable, reason", UNREADABLE_FILES)
@pytest.mark.parametrize("arguments, you_status, implementer_status", LOADED_AGENT_STATUSES)
def test_a_block_file_that_cannot_be_read_fails_for_the_loaded_agent_and_warns_for_another_among_every_check(
    blocks_project, capsys, unreadable, reason, arguments, you_status, implementer_status,
):
    folder = blocks_project.parent.parent
    _, before = doctor(capsys, "--config", str(blocks_project), *arguments)
    with unreadable(folder) as file:
        write(blocks_project, BLOCKS_CONFIG.replace(".manifestos/blocks/reading.md", file).replace("scope.md", file))
        _, lines = doctor(capsys, "--config", str(blocks_project), *arguments)

    unread = f"file {folder / file} cannot be read: {reason}"
    assert finding(lines, "you.blocks.reading") == f"{you_status} you.blocks.reading: you.blocks.reading {unread}"
    assert finding(lines, "subagents.implementer.blocks.scope") == (
        f"{implementer_status} subagents.implementer.blocks.scope: subagents.implementer.blocks.scope {unread}"
    )
    assert checks(lines) == checks(before)


@pytest.mark.parametrize("unreadable, reason", UNREADABLE_FILES)
def test_a_file_element_that_cannot_be_read_fails_its_line_and_prints_the_checks_a_missing_file_prints(
    project, capsys, unreadable, reason,
):
    folder = project.parent.parent
    write(project, CONFIG + "  - name: rules\n    source: file rules.md\n")
    _, missing = doctor(capsys, "--config", str(project))
    with unreadable(folder) as file:
        write(project, CONFIG + f"  - name: rules\n    source: file {file}\n")
        status, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "element rules") == f"FAIL element rules: element rules file {folder / file} cannot be read: {reason}"
    assert (status, checks(lines)) == (1, checks(missing))


def test_block_lines_stay_when_an_element_fails(blocks_project, capsys):
    write(blocks_project, BLOCKS_CONFIG.replace("  blocks:\n    tone:", "    - name: kiss\n  blocks:\n    tone:", 1))

    _, lines = doctor(capsys, "--config", str(blocks_project))

    assert finding(lines, "stack you").startswith("FAIL stack you: element kiss did not resolve")
    assert finding(lines, "you.blocks.tone") == TONE_LINE


MAPPING_KEY_CONFIG = CONFIG + "subagents:\n  implementer:\n    stack:\n      - name: dry\n"
BROKEN_MAPPING_CONFIG = "you:\n  stack:\n    - name: dry\n  blocks:\n    harness: Mine.\n"
MAPPING_FLOOR_FAIL = "FAIL manifesto plugin: 4.1.0 is below 4.2.0, the first version whose hooks read an agent written as a mapping"
SUBAGENT_HOOK_FLOOR_FAIL = "FAIL manifesto plugin: 4.0.0 is below 4.0.1, the first version whose subagent hook binds under unharness"
TONE_LINE = "OK you.blocks.tone: one line"


@pytest.mark.parametrize("config, version, line", [
    (MAPPING_KEY_CONFIG, "4.1.0", MAPPING_FLOOR_FAIL),
    (MAPPING_KEY_CONFIG, "4.2.0", f"OK manifesto plugin: 4.2.0; {MANIFESTO_PLUGIN_NOTE}"),
    (CONFIG, "4.1.0", f"OK manifesto plugin: 4.1.0; {MANIFESTO_PLUGIN_NOTE}"),
    (CONFIG, "4.0.0", SUBAGENT_HOOK_FLOOR_FAIL),
    (BROKEN_MAPPING_CONFIG, "4.1.0", f"OK manifesto plugin: 4.1.0; {MANIFESTO_PLUGIN_NOTE}"),
])
def test_the_plugin_floor_is_4_2_0_for_a_loaded_config_with_a_mapping_agent_and_4_0_1_otherwise(host, project, capsys, config, version, line):
    write(project, config)
    record_installed(host / "login", manifesto=version, **{"agent-conduct": SKILL_PLUGIN_VERSION})

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "manifesto plugin") == line


ONE_LINE_BLOCK = "  blocks:\n    tone: Be brief.\n"
UNLOADABLE_BLOCKS = "    gone:\n      file: gone.md\n    hollow:\n      file: hollow.md\n"
SUBAGENT_BLOCK = "subagents:\n  other:\n    stack:\n      - name: dry\n    blocks:\n      tone: Be brief.\n"


@pytest.mark.parametrize("config, size", [
    ("you:\n  - name: dry\n", "full 14 words; shortest 11 words"),
    ("you:\n  stack:\n    - name: dry\n" + ONE_LINE_BLOCK, "full 18 words; shortest 15 words"),
    ("you:\n  stack:\n    - name: dry\n" + ONE_LINE_BLOCK + UNLOADABLE_BLOCKS, "full 18 words; shortest 15 words"),
    ("you:\n  - name: dry\n" + SUBAGENT_BLOCK, "full 14 words; shortest 11 words"),
])
def test_prompt_size_grows_by_the_words_of_the_blocks_of_you_that_load(host, project, capsys, config, size):
    write(plugin_folder(host) / "manifestos" / "dry.md", "# dry\n\nOne two.\n")
    write(project, config)
    write(plugin_folder(host) / "digests" / "dry.md", "Short.")
    stamp(host, project, plugin_folder(host) / "digests", "dry")
    write_session_files(project, host / "login", FULL_PAIR + MINIFIED_PAIR)
    write(project.parent.parent / ".manifestos/preamble.md", "Alpha beta.")
    write(project.parent.parent / "hollow.md", "---\ntitle: Hollow\n---\n")

    _, lines = doctor(capsys, "--config", str(project))

    assert finding(lines, "prompt size") == f"OK prompt size: {size}"
