import json
import os
import pty
import shlex
import subprocess
import sys
import sysconfig
from hashlib import sha256
from pathlib import Path

import pytest
from helpers import write
from unharness.switches import newest_version, registry_versions, shipped_switches

LAUNCH_COMMAND = [sys.executable, "-m", "unharness.cli", "launch"]
OWN_SCRIPTS_FOLDER = sysconfig.get_path("scripts")
SYSTEM_PYTHON = "/usr/bin/python3"
SOURCE_FOLDER = str(Path(__file__).parents[1] / "src")
SCRIPTS_FOLDER_OF_A_PYTHON_THAT_RUNS_UNHARNESS = 'import sysconfig, unharness.cli; print(sysconfig.get_path("scripts"))'
CLOSED_STDIN_SCRIPT = 'exec "$0" "$@" <&-'
HANG_TIMEOUT_SECONDS = 20
PROMPT = "You are bound.\n"
EMPTY_PROMPT_FILE = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.md"
NEWEST_VERIFIED_CLAUDE = newest_version(shipped_switches())
REGISTRY_VERSION_OUTPUT = f"{NEWEST_VERIFIED_CLAUDE} (Claude Code)"
LAUNCHER_NAME = "fakeclaude"
LAUNCHER_STATUS = 3
FAKE_LAUNCHER = f'#!/bin/sh\nprintf "%s\\n" "$@" > "$DUMP/argv"\nenv > "$DUMP/env"\nexit {LAUNCHER_STATUS}\n'
VERSIONED_LAUNCHER = (
    '#!/bin/sh\ncase "$*" in\n*--version) printf "%s\\n" "$VERSION_OUTPUT"; exit 0;;\nesac\n'
    f'printf "%s\\n" "$@" > "$DUMP/argv"\nenv > "$DUMP/env"\nexit {LAUNCHER_STATUS}\n'
)
VERSIONED_SHELL = (
    '#!/bin/sh\nprintf "%s\\n" "$2" >> "$DUMP/shell-log"\ncase "$2" in\n*--version*) printf "banner\\n2.1.312 (Claude Code)\\n";;\n*) exit 5;;\nesac\n'
)
FAKE_SHELL = '#!/bin/sh\nprintf "%s\\n" "$@" > "$DUMP/shell-argv"\nexit 5\n'


def launch_environment(tmp_path: Path, extra_env: dict[str, str]) -> dict[str, str]:
    """Return the environment that finds fake launchers in tmp_path/bin and keeps the cache and their dumps in tmp_path."""
    return {
        "PATH": f"{tmp_path / 'bin'}:/usr/bin:/bin", "XDG_CACHE_HOME": str(tmp_path / "cache"),
        "DUMP": str(tmp_path), **extra_env,
    }


def run_launch(
    tmp_path: Path, *arguments: str, stdin: str = "", interpreter: str = sys.executable, **extra_env: str,
) -> subprocess.CompletedProcess:
    return subprocess.run(
        [interpreter, *LAUNCH_COMMAND[1:], *arguments],
        input=stdin, capture_output=True, text=True, env=launch_environment(tmp_path, extra_env),
    )


def run_launch_at_a_terminal(tmp_path: Path, *arguments: str, cwd: Path | None = None, **extra_env: str) -> subprocess.CompletedProcess:
    """Run launch with a pseudo-terminal on stdin, failing when it outlasts the hang timeout."""
    master, slave = pty.openpty()
    try:
        return subprocess.run(
            [*LAUNCH_COMMAND, *arguments],
            stdin=slave, capture_output=True, text=True, timeout=HANG_TIMEOUT_SECONDS, cwd=cwd, env=launch_environment(tmp_path, extra_env),
        )
    finally:
        os.close(master)
        os.close(slave)


def run_launch_with_closed_stdin(tmp_path: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["/bin/sh", "-c", CLOSED_STDIN_SCRIPT, *LAUNCH_COMMAND, *arguments],
        capture_output=True, text=True, timeout=HANG_TIMEOUT_SECONDS, env=launch_environment(tmp_path, {}),
    )


def fake_launcher(tmp_path: Path) -> None:
    script = write(tmp_path / "bin" / LAUNCHER_NAME, FAKE_LAUNCHER)
    script.chmod(0o755)


def cached(tmp_path: Path, prompt: str = PROMPT) -> Path:
    return tmp_path / "cache" / "unharness" / f"{sha256(prompt.encode()).hexdigest()}.md"


def launched_path(tmp_path: Path, *folders: str, **extra_env: str) -> list[str]:
    """Return the folders on the PATH of a launcher that launch starts from a PATH of the given folders."""
    fake_launcher(tmp_path)
    run = run_launch(tmp_path, PROMPT, "--", LAUNCHER_NAME, PATH=":".join(folders), **extra_env)
    assert run.returncode == LAUNCHER_STATUS
    lines = (tmp_path / "env").read_text().splitlines()
    return next(line for line in lines if line.startswith("PATH=")).removeprefix("PATH=").split(":")


def test_the_launcher_starts_without_the_scripts_folder_of_unharness_at_the_head_of_path(tmp_path):
    rest = [str(tmp_path / "bin"), "/usr/bin", "/bin"]

    assert launched_path(tmp_path, OWN_SCRIPTS_FOLDER, *rest) == rest


def test_an_activated_environment_that_holds_unharness_stays_on_path(tmp_path):
    folders = [OWN_SCRIPTS_FOLDER, str(tmp_path / "bin"), "/usr/bin", "/bin"]

    assert launched_path(tmp_path, *folders, VIRTUAL_ENV=sys.prefix) == folders


def test_an_environment_activated_elsewhere_stays_on_path_without_the_scripts_folder_of_unharness(tmp_path):
    activated = tmp_path / "venv"
    rest = [str(activated / "bin"), str(tmp_path / "bin"), "/usr/bin", "/bin"]

    assert launched_path(tmp_path, OWN_SCRIPTS_FOLDER, *rest, VIRTUAL_ENV=str(activated)) == rest


def test_another_folder_at_the_head_of_path_leaves_path_as_it_is(tmp_path):
    folders = [str(tmp_path / "bin"), OWN_SCRIPTS_FOLDER, "/usr/bin", "/bin"]

    assert launched_path(tmp_path, *folders) == folders


def system_scripts_folder() -> str:
    """Return the scripts folder of the system's Python, skipping the test where that Python cannot run unharness."""
    if not Path(SYSTEM_PYTHON).exists():
        pytest.skip(f"needs {SYSTEM_PYTHON}")
    probe = subprocess.run(
        [SYSTEM_PYTHON, "-c", SCRIPTS_FOLDER_OF_A_PYTHON_THAT_RUNS_UNHARNESS],
        capture_output=True, text=True, env={"PYTHONPATH": SOURCE_FOLDER},
    )
    if probe.returncode:
        pytest.skip(f"{SYSTEM_PYTHON} cannot run unharness")
    return probe.stdout.strip()


def test_unharness_outside_a_virtual_environment_leaves_path_as_it_is(tmp_path):
    folders = [system_scripts_folder(), str(tmp_path / "bin"), "/usr/bin", "/bin"]

    assert launched_path(tmp_path, *folders, interpreter=SYSTEM_PYTHON, PYTHONPATH=SOURCE_FOLDER) == folders


def test_a_launcher_on_the_path_replaces_the_process_and_its_status_comes_back(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--", LAUNCHER_NAME, "extra", "--flag")

    assert run.returncode == LAUNCHER_STATUS
    argv = (tmp_path / "argv").read_text().splitlines()
    assert argv[:2] == ["extra", "--flag"]
    assert argv[2:5] == ["--system-prompt-file", str(cached(tmp_path)), "--disallowedTools"]
    assert json.loads(argv[-1])["outputStyle"] == "default"
    launcher_environment = (tmp_path / "env").read_text().splitlines()
    assert "UNHARNESS=1" in launcher_environment
    assert "CLAUDE_CODE_DISABLE_CLAUDE_MDS=1" in launcher_environment


def test_the_prompt_comes_from_stdin_when_no_argument_gives_it(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, "--keep-claude-md", "--", LAUNCHER_NAME, stdin=PROMPT)

    assert run.returncode == LAUNCHER_STATUS
    assert cached(tmp_path).read_text() == PROMPT
    assert "CLAUDE_CODE_DISABLE_CLAUDE_MDS=1" not in (tmp_path / "env").read_text().splitlines()


def test_an_empty_prompt_fails_in_one_line_with_status_1(tmp_path):
    run = run_launch(tmp_path, stdin="")

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: the prompt is empty\n")


def test_without_a_launcher_the_verb_prints_the_command_and_runs_nothing(tmp_path):
    run = run_launch(tmp_path, PROMPT)

    assert run.returncode == 0
    line = shlex.split(run.stdout.removesuffix(" </dev/tty\n"))
    assert line[0] == "env" and "claude" in line and str(cached(tmp_path)) in line


def test_the_printed_command_sets_no_path(tmp_path):
    head_of_path = f"{OWN_SCRIPTS_FOLDER}:/usr/bin:/bin"

    run = run_launch(tmp_path, PROMPT, PATH=head_of_path)

    assert run.returncode == 0
    assert not any(word.startswith("PATH=") for word in shlex.split(run.stdout))


def test_a_launcher_not_on_the_path_runs_through_the_shell_with_the_quoted_command(tmp_path):
    shell = write(tmp_path / "fake-shell", FAKE_SHELL)
    shell.chmod(0o755)

    run = run_launch(tmp_path, PROMPT, "--", "claude@meta", "--model", "opus", SHELL=str(shell))

    assert run.returncode == 5
    flag, command = (tmp_path / "shell-argv").read_text().split("\n", 1)
    assert flag == "-ic"
    assert shlex.split(command)[:3] == ["claude@meta", "--model", "opus"]
    assert shlex.split(command)[3:5] == ["--system-prompt-file", str(cached(tmp_path))]


@pytest.mark.skipif(not Path("/bin/bash").exists(), reason="needs /bin/bash")
def test_a_shell_function_defined_in_the_interactive_rc_file_is_the_launcher(tmp_path):
    write(tmp_path / "home" / ".bashrc", f'claude@meta() {{ printf "%s\\n" "$@" > {tmp_path}/function-argv; return 9; }}\n')

    run = run_launch(tmp_path, PROMPT, "--", "claude@meta", "--model", "opus", SHELL="/bin/bash", HOME=str(tmp_path / "home"))

    assert run.returncode == 9
    assert (tmp_path / "function-argv").read_text().splitlines()[:3] == ["--model", "opus", "--system-prompt-file"]


def test_a_bare_call_silently_runs_the_launcher_with_an_empty_prompt_file(tmp_path):
    versioned_launcher(tmp_path)

    run = run_launch_at_a_terminal(tmp_path, "--", LAUNCHER_NAME, cwd=tmp_path, VERSION_OUTPUT=REGISTRY_VERSION_OUTPUT)

    assert (run.returncode, run.stdout, run.stderr) == (LAUNCHER_STATUS, "", "")
    empty_prompt_file = tmp_path / "cache" / "unharness" / EMPTY_PROMPT_FILE
    assert empty_prompt_file.read_bytes() == b""
    assert (tmp_path / "argv").read_text().splitlines()[:2] == ["--system-prompt-file", str(empty_prompt_file)]
    assert "UNHARNESS=1" in (tmp_path / "env").read_text().splitlines()


def test_a_bare_call_in_a_project_with_a_stale_file_runs_the_launcher_with_the_same_empty_file(login, tmp_path):
    versioned_launcher(tmp_path)
    project = tmp_path / "project"
    write(project / ".manifestos/config.yaml", "you:\n  - name: dry\n    purpose: one home\n")
    write(project / ".manifestos/interplay.md", f"<stack>\ndry {'0' * 64} one home\n</stack>\n\nOld.\n")

    run = run_launch_at_a_terminal(
        tmp_path, "--", LAUNCHER_NAME, cwd=project, CLAUDE_CONFIG_DIR=str(login), VERSION_OUTPUT=REGISTRY_VERSION_OUTPUT,
    )

    assert (run.returncode, run.stderr) == (LAUNCHER_STATUS, "")
    assert (tmp_path / "argv").read_text().splitlines()[1] == str(cached(tmp_path, ""))


def test_a_bare_call_without_a_launcher_prints_the_command_that_names_the_empty_file(tmp_path):
    versioned_launcher(tmp_path, "claude")

    run = run_launch_at_a_terminal(tmp_path, VERSION_OUTPUT=REGISTRY_VERSION_OUTPUT)

    assert (run.returncode, run.stderr) == (0, "")
    assert str(cached(tmp_path, "")) in shlex.split(run.stdout)


@pytest.mark.parametrize("argument", ["", " \n"])
def test_a_prompt_argument_with_no_text_stops_at_a_terminal_before_anything_is_written_or_run(argument, tmp_path):
    fake_launcher(tmp_path)

    run = run_launch_at_a_terminal(tmp_path, argument, "--", LAUNCHER_NAME)

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: the prompt is empty\n")
    assert not (tmp_path / "cache").exists() and not (tmp_path / "argv").exists()


def test_a_piped_prompt_of_whitespace_stops_before_anything_is_written_or_run(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, "--", LAUNCHER_NAME, stdin=" \n")

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: the prompt is empty\n")
    assert not (tmp_path / "cache").exists() and not (tmp_path / "argv").exists()


def test_a_closed_stdin_without_a_prompt_stops_before_anything_is_written_or_run(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch_with_closed_stdin(tmp_path, "--", LAUNCHER_NAME)

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: the prompt is empty\n")
    assert not (tmp_path / "cache").exists() and not (tmp_path / "argv").exists()


def test_a_prompt_argument_runs_the_launcher_though_stdin_is_closed(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch_with_closed_stdin(tmp_path, PROMPT, "--claude-version", NEWEST_VERIFIED_CLAUDE, "--", LAUNCHER_NAME)

    assert (run.returncode, run.stdout, run.stderr) == (LAUNCHER_STATUS, "", "")
    assert cached(tmp_path).read_text() == PROMPT
    assert (tmp_path / "argv").read_text().splitlines()[:2] == ["--system-prompt-file", str(cached(tmp_path))]


def test_launch_refuses_force_as_an_unknown_argument_before_any_launcher_runs(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch_at_a_terminal(tmp_path, "--force", "--", LAUNCHER_NAME)

    assert run.returncode == 2
    assert run.stderr.endswith("unharness: error: unrecognized arguments: --force\n")
    assert not (tmp_path / "argv").exists()


def versioned_launcher(tmp_path: Path, name: str = LAUNCHER_NAME) -> None:
    write(tmp_path / "bin" / name, VERSIONED_LAUNCHER).chmod(0o755)


def test_a_launcher_on_the_path_is_asked_for_its_version_and_a_version_off_the_registry_gets_the_nearest_lower_set(tmp_path):
    versioned_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--", LAUNCHER_NAME, "--flag", VERSION_OUTPUT="2.1.312 (Claude Code)")

    assert run.returncode == LAUNCHER_STATUS
    assert run.stderr == "unharness: claude 2.1.312 is not in the switch registry; using switches verified at 2.1.309\n"
    assert (tmp_path / "argv").read_text().splitlines()[:2] == ["--flag", "--system-prompt-file"]
    assert "CLAUDE_CODE_DISABLE_CLAUDE_MDS=1" in (tmp_path / "env").read_text().splitlines()


def test_a_launcher_on_the_path_that_prints_the_registry_version_gets_no_note(tmp_path):
    versioned_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--", LAUNCHER_NAME, VERSION_OUTPUT=REGISTRY_VERSION_OUTPUT)

    assert (run.returncode, run.stderr) == (LAUNCHER_STATUS, "")


def test_a_launcher_that_prints_nothing_gets_the_newest_set_and_a_note(tmp_path):
    versioned_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--", LAUNCHER_NAME, VERSION_OUTPUT="")

    assert run.returncode == LAUNCHER_STATUS
    assert run.stderr == f"unharness: {LAUNCHER_NAME} --version printed no version; using switches verified at {NEWEST_VERIFIED_CLAUDE}\n"


def test_a_launcher_off_the_path_is_asked_for_its_version_through_the_interactive_shell(tmp_path):
    shell = write(tmp_path / "fake-shell", VERSIONED_SHELL)
    shell.chmod(0o755)

    run = run_launch(tmp_path, PROMPT, "--", "claude@meta", "--model", "opus", SHELL=str(shell))

    assert run.returncode == 5
    assert (tmp_path / "shell-log").read_text().splitlines()[0] == "claude@meta --model opus --version"
    assert run.stderr == "unharness: claude 2.1.312 is not in the switch registry; using switches verified at 2.1.309\n"


def test_claude_version_runs_nothing_to_find_the_version(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--claude-version", "2.1.309", "--", LAUNCHER_NAME)

    assert (run.returncode, run.stderr) == (LAUNCHER_STATUS, "")
    assert (tmp_path / "argv").read_text().splitlines()[0] == "--system-prompt-file"


def test_a_malformed_claude_version_fails_in_one_line_with_status_1(tmp_path):
    run = run_launch(tmp_path, PROMPT, "--claude-version", "latest", "--", LAUNCHER_NAME)

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: --claude-version takes X.Y.Z, got latest\n")


def test_a_size_out_of_bounds_fails_in_one_line_with_status_1_and_runs_nothing(tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, "--autocompact", "1001k", "--", LAUNCHER_NAME)

    message = "unharness: --autocompact takes a whole number of thousands of tokens from 100 to 1000, such as 500k; got 1001k\n"
    assert (run.returncode, run.stdout, run.stderr) == (1, "", message)
    assert not (tmp_path / "cache").exists() and not (tmp_path / "argv").exists()


@pytest.mark.parametrize("version", registry_versions(shipped_switches()))
@pytest.mark.parametrize(("autocompact", "shell_exports", "assignment"), [
    ([], {}, "DISABLE_AUTO_COMPACT=1"),
    (["--autocompact", "500k"], {}, "DISABLE_AUTO_COMPACT=0"),
    (["--autocompact", "500k"], {"DISABLE_AUTO_COMPACT": "1"}, "DISABLE_AUTO_COMPACT=0"),
])
def test_the_launcher_may_compact_automatically_only_under_autocompact(autocompact, shell_exports, assignment, version, tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, *autocompact, "--claude-version", version, "--", LAUNCHER_NAME, **shell_exports)

    assert (run.returncode, run.stderr) == (LAUNCHER_STATUS, "")
    launcher_environment = (tmp_path / "env").read_text().splitlines()
    assert [line for line in launcher_environment if line.startswith("DISABLE_AUTO_COMPACT=")] == [assignment]


@pytest.mark.parametrize(("sizes", "status"), [(["99", "500k"], LAUNCHER_STATUS), (["500k", "99"], 1)])
def test_the_last_autocompact_given_is_the_one_that_counts(sizes, status, tmp_path):
    fake_launcher(tmp_path)

    run = run_launch(tmp_path, PROMPT, *(word for size in sizes for word in ("--autocompact", size)), "--claude-version", "2.1.309", "--", LAUNCHER_NAME)

    assert run.returncode == status
