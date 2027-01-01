"""The unharness command: print the compiled prompt, the stack a session binds to, the plugins a project needs, or the strip table, or launch a session."""

import argparse
import os
import shutil
import sys
import sysconfig
from collections import defaultdict
from pathlib import Path

from unharness.compile import (
    FULL_FILES,
    MINIFIED_FILES,
    SessionFiles,
    agent_files,
    compile_prompt,
    recorded_hashes,
    session_file_diff,
    stack_change,
    stack_view,
    with_stack_block,
)
from unharness.config import (
    CONFIG_PATH,
    EMPTY_STACK_MESSAGE,
    TEXT_ENCODING,
    Agent,
    Config,
    Element,
    UnharnessError,
    agent_path,
    empty_key_message,
    fail,
    load,
    no_subagent_key_message,
    stop_at_fault,
    subagent_match,
)
from unharness.digests import (
    DIGESTS_FLAG,
    OVERLAP_FLAG,
    STACK_DIGESTS_FLAG,
    constitution_blocks,
    digest_entry,
    digest_mode,
    index_path_of,
    index_text,
    read_index,
)
from unharness.doctor import Modes, Status, claude_version, doctor
from unharness.launch import (
    Options,
    cache_home,
    execute_launcher,
    launch,
    read_text_file,
    reopen_terminal,
    terminal_device,
    version_output,
)
from unharness.resolve import (
    PLUGINS_VERB,
    Document,
    cached_path,
    locate,
    login_dir,
    manifesto_elements,
    manifesto_plugin_dir,
    read_text,
    resolve_block,
    resolve_stack,
    stack_plugins,
)
from unharness.session import load_preamble, read_if_present
from unharness.switches import VALUED_OPTION, shipped_switches, strip_table

PROMPT_VERB = "prompt"
STACK_VERB = "stack"
STAMP_VERB = "stamp"
LAUNCH_VERB = "launch"
DOCTOR_VERB = "doctor"
SWITCHES_VERB = "switches"
CLAUDE_VERSION_FLAG = "--claude-version"
MINIFIED_FLAG = "--minified"
AGENT_FLAG = "--agent"
DIFF_FLAG = "--diff"
FORCE_FLAG = "--force"
WITHOUT_PAIR_FLAG = "--without-pair"
MODE_FLAGS = (DIGESTS_FLAG, STACK_DIGESTS_FLAG, OVERLAP_FLAG, MINIFIED_FLAG)
LAUNCHER_SEPARATOR = "--"


def main(argv: list[str] | None = None) -> int:
    """Run the verb named in argv; print its output, fail in one line with exit status 1, or exit 0 quietly when stdout closes early."""
    try:
        status = _run(sys.argv[1:] if argv is None else argv)
        sys.stdout.flush()
    except BrokenPipeError:
        _discard_stdout()
        return 0
    return status


def _discard_stdout() -> None:
    """Point stdout at the null device, so the interpreter's flush at exit finds nothing to fail on."""
    os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def _run(argv: list[str]) -> int:
    """Parse argv, run its verb, and return the exit status."""
    argv, launcher = _split_launcher(argv)
    parser = argparse.ArgumentParser(prog="unharness")
    verbs = parser.add_subparsers(dest="verb", required=True)
    prompt_parser = verbs.add_parser(PROMPT_VERB)
    stack_parser = verbs.add_parser(STACK_VERB)
    stack_parser.add_argument("slugs", nargs="*")
    stack_parser.add_argument(DIFF_FLAG, action="store_true")
    for parser_of_verb in (prompt_parser, stack_parser):
        parser_of_verb.add_argument("--config", type=Path, default=CONFIG_PATH)
        parser_of_verb.add_argument(AGENT_FLAG)
    for flag in MODE_FLAGS:
        prompt_parser.add_argument(flag, action="store_true")
    prompt_parser.add_argument(FORCE_FLAG, action="store_true")
    prompt_parser.add_argument(WITHOUT_PAIR_FLAG, action="store_true")
    stamp_parser = verbs.add_parser(STAMP_VERB)
    stamp_parser.add_argument("files", nargs="+", type=Path, metavar="FILE")
    stamp_parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    plugins_parser = verbs.add_parser(PLUGINS_VERB)
    plugins_parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    launch_parser = verbs.add_parser(LAUNCH_VERB)
    launch_parser.add_argument("prompt", nargs="?")
    for flag in ("--keep-claude-md", "--keep-web-search", "--no-hooks"):
        launch_parser.add_argument(flag, action="store_true")
    launch_parser.add_argument(VALUED_OPTION)
    launch_parser.add_argument(CLAUDE_VERSION_FLAG)
    verbs.add_parser(SWITCHES_VERB)
    doctor_parser = verbs.add_parser(DOCTOR_VERB)
    doctor_parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    doctor_parser.add_argument(CLAUDE_VERSION_FLAG)
    doctor_parser.add_argument(AGENT_FLAG)
    for flag in MODE_FLAGS:
        doctor_parser.add_argument(flag, action="store_true")
    arguments = parser.parse_args(argv)
    try:
        if arguments.verb == LAUNCH_VERB:
            return _launch(arguments, launcher)
        if arguments.verb == DOCTOR_VERB:
            return _doctor(arguments)
        if arguments.verb == SWITCHES_VERB:
            print(strip_table(shipped_switches()))
            return 0
        if arguments.verb == PLUGINS_VERB:
            print(_plugins(arguments))
            return 0
        login = login_dir(os.environ, Path.home())
        if arguments.verb == STACK_VERB and arguments.diff:
            return _diff(arguments, login)
        print(_stamp(arguments, login, os.getpid()) if arguments.verb == STAMP_VERB else _output(arguments, login))
    except UnharnessError as error:
        return fail(error)
    return 0


def _split_launcher(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split a launch command line at its first --, into the verb's own arguments and the launcher with its arguments."""
    if argv[:1] != [LAUNCH_VERB] or LAUNCHER_SEPARATOR not in argv:
        return argv, []
    separator = argv.index(LAUNCHER_SEPARATOR)
    return argv[:separator], argv[separator + 1:]


def _launch(arguments: argparse.Namespace, launcher: list[str]) -> int:
    options = Options(
        arguments.keep_claude_md, arguments.keep_web_search, arguments.no_hooks, launcher, arguments.claude_version, arguments.autocompact,
    )
    return launch(
        _prompt_to_launch(arguments.prompt),
        options,
        shipped_switches(),
        os.environ,
        cache_home(os.environ, Path.home()),
        terminal_device(),
        reopen_terminal,
        execute_launcher,
        version_output,
        read_text_file,
        prefix=sys.prefix,
        scripts_folder=sysconfig.get_path("scripts") if sys.prefix != sys.base_prefix else None,
    )


def _prompt_to_launch(argument: str | None) -> str:
    """Return the PROMPT argument, else the empty prompt at a terminal, else the text on stdin, refusing a closed stdin and a text of whitespace alone."""
    if argument is not None:
        prompt = argument
    elif sys.stdin is None:
        prompt = ""
    elif sys.stdin.isatty():
        return ""
    else:
        prompt = sys.stdin.read()
    if not prompt.strip():
        raise UnharnessError("the prompt is empty")
    return prompt


def _stamp(arguments: argparse.Namespace, login: Path, process_id: int) -> str:
    """Stamp every file or none, and return one line for each and then where each changed text lies."""
    config = load(arguments.config)
    places = _session_file_places(config)
    lines: list[str] = []
    texts: dict[Path, str] = {}
    indexes: dict[Path, dict[str, dict[str, str]]] = {}
    recorded: defaultdict[str | None, list[dict[str, str]]] = defaultdict(list)
    for file in arguments.files:
        target = file.resolve()
        if target in places:
            name, key = places[target]
            _, documents = _stack_of(config, key, login)
            line, stamped, old_hashes = _session_file_stamp(file, name, documents)
            if stamped is not None:
                texts[target] = stamped
                recorded[key].append(old_hashes)
        else:
            entry = digest_entry(file, config.registry, login)
            index_path = index_path_of(file)
            resolved_index_path = index_path.resolve()
            indexes[resolved_index_path] = (indexes.get(resolved_index_path) or read_index(index_path)) | {file.stem: entry}
            line = f"stamped {file.stem} in {index_path}"
        lines.append(line)
    notes = [note for key, hashes in recorded.items() for note in _text_notes(*_stack_of(config, key, login), hashes, config, login)]
    _write_all_or_none(texts | {index_path: index_text(index) for index_path, index in indexes.items()}, process_id)
    return "\n".join([*lines, *dict.fromkeys(notes)])


def _stack_of(config: Config, key: str | None, login: Path) -> tuple[list[Element], list[Document]]:
    """Return the elements of the main stack, or of the subagents key, and the documents they resolve to."""
    agent, _ = _agent_to_bind(config, key)
    return agent.stack, resolve_stack(agent.stack, config.directory, config.registry, login)


def _session_file_stamp(file: Path, name: str, documents: list[Document]) -> tuple[str, str | None, dict[str, str]]:
    """Return the session file's line, its new text unless it is current, and the hashes its old block records."""
    text = read_text(file)
    change = stack_change(text, documents)
    if change is None:
        return f"{name} is current", None, {}
    stamped = with_stack_block(file.read_bytes().decode(TEXT_ENCODING), documents)
    return f"stamped {name} ({change})", stamped, recorded_hashes(text)


def _write_all_or_none(contents: dict[Path, str], process_id: int) -> None:
    """Give each file its new content whole, or change no file when the system refuses to write one."""
    drafts: dict[Path, Path] = {}
    try:
        for path, content in contents.items():
            draft = path.with_name(f".{path.name}.{process_id}")
            with draft.open("xb") as file:
                drafts[draft] = path
                file.write(content.encode(TEXT_ENCODING))
            if path.exists():
                shutil.copymode(path, draft)
    except OSError as error:
        for draft in drafts:
            draft.unlink()
        raise UnharnessError(f"{path} cannot be written: {error.strerror}") from None
    for draft, path in drafts.items():
        draft.replace(path)


def _doctor(arguments: argparse.Namespace) -> int:
    modes = Modes(arguments.digests, arguments.stack_digests, arguments.overlap, arguments.minified, arguments.agent)
    findings = doctor(arguments.config, modes, login_dir(os.environ, Path.home()), os.environ, claude_version, shipped_switches(), arguments.claude_version)
    print("\n".join(finding.line for finding in findings), flush=True)
    failed = [finding.name for finding in findings if finding.status is Status.FAIL]
    if failed:
        print(f"unharness: {len(failed)} of {len(findings)} checks failed: {', '.join(dict.fromkeys(failed))}", file=sys.stderr)
    return 1 if failed else 0


def _plugins(arguments: argparse.Namespace) -> str:
    """Return the plugins that the stacks of every agent in the config need, one name a line."""
    config = load(arguments.config)
    you, _ = _agent_to_bind(config, None)
    agents = [you, *config.subagents.values()]
    return "\n".join(stack_plugins([element for agent in agents for element in agent.stack]))


def _diff(arguments: argparse.Namespace, login: Path) -> int:
    if arguments.slugs:
        raise UnharnessError(f"{DIFF_FLAG} takes no slugs")
    config = load(arguments.config)
    agent, key = _agent_to_bind(config, arguments.agent)
    documents = resolve_stack(agent.stack, config.directory, config.registry, login)
    names = _session_file_names(key)
    texts = {name: read_if_present(config.directory / name) for name in names}
    differences = [line for name, text in texts.items() for line in session_file_diff(name, text, documents)]
    if differences:
        recorded = [recorded_hashes(text) for text in texts.values()]
        print("\n".join([*differences, *_text_notes(agent.stack, documents, recorded, config, login)]))
    return 1 if differences else 0


def _text_notes(elements: list[Element], documents: list[Document], recorded: list[dict[str, str]], config: Config, login: Path) -> list[str]:
    """Return, for each element whose text a session file records under another hash, where that old text lies and where the one in force does."""
    notes = []
    for element, document in zip(elements, documents):
        old_hashes = dict.fromkeys(hashes[element.name] for hashes in recorded if hashes.get(element.name, document.sha256) != document.sha256)
        notes += [f"# {element.name}, old text: {cached_path(element, old, login) or 'in no cached version'}" for old in old_hashes]
        if old_hashes:
            notes.append(f"# {element.name}, text in force: {locate(element, config.directory, config.registry, login)[0]}")
    return notes


def _output(arguments: argparse.Namespace, login: Path) -> str:
    verb = arguments.verb
    mode = digest_mode(arguments.digests, arguments.stack_digests, arguments.overlap) if verb == PROMPT_VERB else None
    if verb == PROMPT_VERB and arguments.without_pair and arguments.minified:
        raise UnharnessError(f"{WITHOUT_PAIR_FLAG} and {MINIFIED_FLAG} contradict each other")
    config = load(arguments.config)
    if verb == STACK_VERB and arguments.slugs:
        if arguments.agent is not None:
            raise UnharnessError(f"{AGENT_FLAG} takes no slugs")
        return stack_view(resolve_stack(manifesto_elements(arguments.slugs), config.directory, config.registry, login))
    agent, key = _agent_to_bind(config, arguments.agent)
    documents = resolve_stack(agent.stack, config.directory, config.registry, login)
    if verb == STACK_VERB:
        return stack_view(documents)
    blocks = [resolve_block(block, agent_path(key), config.directory) for block in agent.blocks]
    session_files = _session_files(key, arguments.minified)
    interplay, commitments = (None if arguments.without_pair else read_if_present(config.directory / path) for path in session_files.paths)
    on_fault = _warn_of_fault if arguments.force else stop_at_fault
    return compile_prompt(
        documents,
        load_preamble(config.directory).text,
        interplay,
        commitments,
        constitution_blocks(agent.stack, documents, config.directory, manifesto_plugin_dir(config.registry, login), mode, on_fault),
        session_files,
        blocks,
        on_fault,
    )


def _warn_of_fault(message: str) -> None:
    """Write the message of a failed check as one warning line on stderr."""
    print(f"unharness: warning: {message}", file=sys.stderr)


def _agent_to_bind(config: Config, agent_type: str | None) -> tuple[Agent, str | None]:
    """Return the agent to bind and the subagents key it came from, None for you."""
    if agent_type is None:
        if not config.you.stack:
            raise UnharnessError(EMPTY_STACK_MESSAGE)
        return config.you, None
    keys = list(config.subagents)
    match = subagent_match(agent_type, keys)
    if match is None:
        raise UnharnessError(no_subagent_key_message(agent_type, keys))
    key = match.key
    if match.by_default:
        print(f"unharness: {agent_type} matches no subagents key; using other:, the default stack", file=sys.stderr)
    if not config.subagents[key].stack:
        raise UnharnessError(empty_key_message(key))
    return config.subagents[key], key


def _session_file_places(config: Config) -> dict[Path, tuple[str, str | None]]:
    """Return, for the resolved path of each session file the config has a place for, its name in the project folder and its subagents key."""
    return {(config.directory / name).resolve(): (name, key) for key in (None, *config.subagents) for name in _session_file_names(key)}


def _session_file_names(key: str | None) -> list[str]:
    """Return the names of the four session files of the main stack, or of the subagents key, the full pair first."""
    return [name for minified in (False, True) for name in _session_files(key, minified).paths]


def _session_files(key: str | None, minified: bool) -> SessionFiles:
    """Return the session files of the main stack, or of the subagents key, in the full or the minified pair."""
    pair = MINIFIED_FILES if minified else FULL_FILES
    return pair if key is None else agent_files(pair, key)


if __name__ == "__main__":
    sys.exit(main())
