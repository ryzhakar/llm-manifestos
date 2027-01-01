import errno
import json
import os

from helpers import SKIPPED_AS_ROOT, write
from test_cli import unharness
from test_diff import CACHE, current_lines, project, reviewer_project, sum_of

__all__ = ["project", "reviewer_project"]

AFTER_THE_BLOCK = "\n\n\n<body>\nMy own  sentence, kept.\n</body>"
STALE_DRY = f"dry {'0' * 64} one home"
LONG_AGO = 10**18
NO_NEW_FILES = 0o555


def block(lines: list[str]) -> str:
    return "<stack>\n" + "\n".join(lines) + "\n</stack>"


def stale_text(lines: list[str]) -> str:
    return block([STALE_DRY, *lines[1:]]) + AFTER_THE_BLOCK


def test_a_stale_session_file_takes_the_current_block_keeps_every_later_byte_and_binds_again(login, project):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_text(stale_text(lines))

    stamp = unharness(login, "stamp", ".manifestos/interplay.md", cwd=project)
    prompt = unharness(login, "prompt", cwd=project)

    assert stamp.returncode == 0, stamp.stderr
    assert interplay.read_bytes() == (block(lines) + AFTER_THE_BLOCK).encode()
    assert prompt.returncode == 0, prompt.stderr


def test_two_files_print_one_line_each_then_once_where_each_changed_text_lies(login, project):
    lines = current_lines(project, login)
    files = [project / ".manifestos" / name for name in ("interplay.md", "commitments.md")]
    for file in files:
        file.write_text(stale_text(lines))

    run = unharness(login, "stamp", ".manifestos/interplay.md", ".manifestos/commitments.md", cwd=project)

    assert (run.returncode, run.stderr) == (0, "")
    assert run.stdout == (
        "stamped .manifestos/interplay.md (changed: dry)\n"
        "stamped .manifestos/commitments.md (changed: dry)\n"
        "# dry, old text: in no cached version\n"
        f"# dry, text in force: {login / CACHE / 'manifesto' / '3.4.0' / 'manifestos' / 'dry.md'}\n"
    )
    assert [file.read_bytes() for file in files] == [(block(lines) + AFTER_THE_BLOCK).encode()] * 2


def test_a_file_that_records_the_elements_in_another_order_is_said_to_be_reordered(login, project):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_text(block(lines[::-1]) + AFTER_THE_BLOCK)

    run = unharness(login, "stamp", ".manifestos/interplay.md", cwd=project)

    assert (run.returncode, run.stdout, run.stderr) == (0, "stamped .manifestos/interplay.md (reordered)\n", "")
    assert interplay.read_bytes() == (block(lines) + AFTER_THE_BLOCK).encode()


def test_a_current_file_is_said_to_be_current_and_is_not_touched(login, project):
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_bytes((block(current_lines(project, login)) + AFTER_THE_BLOCK).encode())
    os.utime(interplay, ns=(LONG_AGO, LONG_AGO))
    before = interplay.stat()

    run = unharness(login, "stamp", ".manifestos/interplay.md", cwd=project)

    after = interplay.stat()
    assert (run.returncode, run.stdout, run.stderr) == (0, ".manifestos/interplay.md is current\n", "")
    assert (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)


def test_a_file_without_a_block_takes_the_current_block_in_front_of_its_text(login, project):
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_bytes(b"My own sentence.\n")

    run = unharness(login, "stamp", ".manifestos/interplay.md", cwd=project)

    assert (run.returncode, run.stdout, run.stderr) == (0, "stamped .manifestos/interplay.md (no <stack> block before)\n", "")
    assert interplay.read_bytes() == f"{block(current_lines(project, login))}\n\nMy own sentence.\n".encode()


def test_a_file_with_windows_line_endings_keeps_every_byte_after_its_block(login, project):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_bytes(stale_text(lines).replace("\n", "\r\n").encode())

    run = unharness(login, "stamp", ".manifestos/interplay.md", cwd=project)

    assert (run.returncode, run.stdout.splitlines()[0]) == (0, "stamped .manifestos/interplay.md (changed: dry)")
    assert interplay.read_bytes() == (block(lines) + AFTER_THE_BLOCK.replace("\n", "\r\n")).encode()


def test_the_min_files_of_a_key_are_stamped_against_the_stack_of_that_key(login, reviewer_project):
    folder = reviewer_project / ".manifestos" / "agents" / "reviewer"
    lines = current_lines(reviewer_project, login, "reviewer")
    names = ("interplay.min.md", "commitments.min.md")
    for name in names:
        (folder / name).write_text(block([f"dry {'0' * 64}"]) + AFTER_THE_BLOCK)

    run = unharness(login, "stamp", *(f".manifestos/agents/reviewer/{name}" for name in names), cwd=reviewer_project)

    assert run.returncode == 0, run.stderr
    assert run.stdout.splitlines()[:2] == [f"stamped .manifestos/agents/reviewer/{name} (changed: dry)" for name in names]
    assert [(folder / name).read_bytes() for name in names] == [(block(lines) + AFTER_THE_BLOCK).encode()] * 2


def test_a_config_outside_the_working_folder_stamps_the_files_beside_it(login, project, tmp_path):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_text(stale_text(lines))

    run = unharness(login, "stamp", str(interplay), "--config", str(project / ".manifestos" / "config.yaml"), cwd=tmp_path)

    assert run.returncode == 0, run.stderr
    assert run.stdout.splitlines()[0] == "stamped .manifestos/interplay.md (changed: dry)"
    assert interplay.read_bytes() == (block(lines) + AFTER_THE_BLOCK).encode()


def test_two_digests_of_one_place_both_enter_its_index_however_each_is_named(login, project):
    digests = project / ".manifestos" / "digests"
    digests.mkdir()
    for stem in ("dry", "kiss"):
        (digests / f"{stem}.md").write_text("Briefly.\n")
    (login / CACHE / "manifesto" / "3.4.0" / "manifestos" / "kiss.md").write_text("# Kiss\n")

    run = unharness(login, "stamp", ".manifestos/digests/dry.md", str(digests / "kiss.md"), cwd=project)

    assert run.returncode == 0, run.stderr
    assert run.stdout == f"stamped dry in .manifestos/digests/index.json\nstamped kiss in {digests / 'index.json'}\n"
    assert sorted(json.loads((digests / "index.json").read_text())) == ["dry", "kiss"]


def test_one_path_that_is_neither_kind_gets_the_digest_error_and_no_file_is_changed(login, project):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_text(stale_text(lines))
    digest = write(project / ".manifestos" / "digests" / "dry.md", "Briefly.\n")

    run = unharness(login, "stamp", ".manifestos/interplay.md", ".manifestos/digests/dry.md", "nowhere.md", cwd=project)

    assert (run.returncode, run.stdout, run.stderr) == (1, "", "unharness: no digest at nowhere.md\n")
    assert interplay.read_text() == stale_text(lines)
    assert not (digest.parent / "index.json").exists()


@SKIPPED_AS_ROOT
def test_a_write_that_the_system_refuses_changes_no_file_and_leaves_none_behind(login, project):
    lines = current_lines(project, login)
    interplay = project / ".manifestos" / "interplay.md"
    interplay.write_text(stale_text(lines))
    digest = write(project / ".manifestos" / "digests" / "dry.md", "Briefly.\n")
    before = sorted(project.rglob("*"))
    mode = digest.parent.stat().st_mode
    digest.parent.chmod(NO_NEW_FILES)

    run = unharness(login, "stamp", ".manifestos/interplay.md", ".manifestos/digests/dry.md", cwd=project)

    digest.parent.chmod(mode)
    refused = f"{digest.parent.resolve() / 'index.json'} cannot be written: {os.strerror(errno.EACCES)}"
    assert (run.returncode, run.stdout, run.stderr) == (1, "", f"unharness: {refused}\n")
    assert interplay.read_text() == stale_text(lines)
    assert sorted(project.rglob("*")) == before


def test_two_old_versions_of_one_text_are_listed_together_before_the_one_in_force(login, project):
    lines = current_lines(project, login)
    old_dry = sum_of("# Dry 3.3.0\n\nRoot is ${CLAUDE_PLUGIN_ROOT}.")
    (project / ".manifestos" / "interplay.md").write_text(block([f"dry {old_dry} one home", *lines[1:]]))
    (project / ".manifestos" / "commitments.md").write_text(stale_text(lines))

    run = unharness(login, "stamp", ".manifestos/interplay.md", ".manifestos/commitments.md", cwd=project)

    versions = login / CACHE / "manifesto"
    assert run.stdout.splitlines()[2:] == [
        f"# dry, old text: {versions / '3.3.0' / 'manifestos' / 'dry.md'}",
        "# dry, old text: in no cached version",
        f"# dry, text in force: {versions / '3.4.0' / 'manifestos' / 'dry.md'}",
    ]
