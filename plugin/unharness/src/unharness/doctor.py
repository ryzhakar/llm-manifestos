"""Check that a project's unharness setup will work, one Finding per check, without the network."""

import json
import shutil
import subprocess
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from functools import cache
from pathlib import Path

from unharness.compile import (
    FULL_FILES,
    MINIFIED_FILES,
    SessionFiles,
    agent_files,
    compile_prompt,
    on_one_line,
    quotes,
    session_file_problem,
)
from unharness.config import (
    EMPTY_STACK_MESSAGE,
    PROJECT_FOLDER,
    TEXT_ENCODING,
    Block,
    Config,
    Element,
    KeyMatch,
    UnharnessError,
    agent_path,
    block_path,
    empty_key_message,
    load,
    no_subagent_key_message,
    old_layout,
    project_folder,
    subagent_match,
)
from unharness.digests import (
    Digest,
    DigestMode,
    Located,
    constitution_blocks,
    digest_mode,
    digest_problem,
    index_of,
    locate_single,
    locate_stacks,
    missing_message,
    read_index,
    select_cover,
    slugs_of,
    stack_hashes,
    stack_slugs,
)
from unharness.resolve import (
    MANIFESTO_PLUGIN,
    Document,
    locate,
    locate_block,
    manifesto_plugin_dir,
    resolve_block,
    resolve_stack,
    skill_plugin,
    version_key,
)
from unharness.session import load_preamble, read_if_present
from unharness.switches import Switch, choose_version, newest_version, parse_version, require_version

SUBAGENT_HOOK_NOTE = "under unharness its subagent hook binds subagents unless launch --no-hooks"
INSTALLED_PLUGINS_FILE = Path("plugins") / "installed_plugins.json"
VERSION_FLAG = "--version"
VERSION_TIMEOUT_SECONDS = 10
CLAUDE_BINARY = "claude"
UV_BINARY = "uv"
UVX_BINARY = "uvx"
MARKETPLACE_SEPARATOR = "@"
STACKS_WITH_OVERLAP = DigestMode(stacks=True, overlap=True)
NO_DIGESTS = "none"
ONE_LINE = "one line"
SUBAGENTS_ALONE = "none; this config binds subagents alone, and no session starts from it"
MAIN_PAIRS = (FULL_FILES, MINIFIED_FILES)

IndexReading = dict[str, dict[str, str]] | UnharnessError


class Status(StrEnum):
    OK = "OK"
    WARN = "WARN"
    FAIL = "FAIL"


@dataclass(frozen=True)
class Finding:
    status: Status
    name: str
    detail: str

    @property
    def line(self) -> str:
        return f"{self.status} {self.name}: {self.detail}"


@dataclass(frozen=True)
class PluginFloor:
    """The lowest manifesto plugin version a project can bind under, with the reason the version is the floor."""

    version: str
    reason: str


SUBAGENT_HOOK_FLOOR = PluginFloor("4.0.1", "the first version whose subagent hook binds under unharness")
MAPPING_AGENT_FLOOR = PluginFloor("4.2.0", "the first version whose hooks read an agent written as a mapping")


@dataclass(frozen=True)
class Modes:
    digests: bool
    stack_digests: bool
    overlap: bool
    minified: bool
    agent: str | None


def doctor(
    config_path: Path, modes: Modes, login: Path, environ: Mapping[str, str], version_of: Callable[[Path], str],
    switches: Sequence[Switch], claude_version_override: str | None,
) -> list[Finding]:
    """Return one Finding per check, in the order the spec lists them; the override replaces the detected claude version in the switch lines."""
    override = None if claude_version_override is None else require_version(claude_version_override)
    binary = _on_path(CLAUDE_BINARY, environ)
    detected = None if binary is None else parse_version(version_of(binary))
    host = [
        _claude_finding(binary, detected, switches),
        *_switch_findings(switches, override or detected),
        _uv_finding(environ),
    ]
    layout = _layout_findings(project_folder(config_path))
    if has_failed(layout):
        return [*layout, *host, _manifesto_plugin_finding(login, _plugin_floor(None))]
    try:
        config = load(config_path)
    except UnharnessError as error:
        return [*layout, Finding(Status.FAIL, "config", str(error)), *host, _manifesto_plugin_finding(login, _plugin_floor(None))]
    plugin = manifesto_plugin_dir(config.registry, login)
    match = None if modes.agent is None else subagent_match(modes.agent, list(config.subagents))
    matched = None if match is None else match.key
    outcomes = [_resolve_element(element, config, login) for element in config.you.stack]
    documents = [document for _, document in outcomes]
    stack = None if not documents or None in documents else documents
    skills = [
        _skill_finding(element, config, login)
        for element, document in zip(config.you.stack, documents)
        if document and skill_plugin(element) is not None
    ]
    mode, flag_error = _flagged_mode(modes)
    loads_you = modes.agent is None
    loaded_pair = MINIFIED_FILES if modes.minified else FULL_FILES
    you_block_outcomes = [_block_outcome(block, agent_path(None), config.directory, loads_you) for block in config.you.blocks]
    on_stack = [] if stack is None else [
        *_digest_findings(config.you.stack, stack, config.directory, plugin, mode, loads_you),
        _cover_finding(config.you.stack, stack, config.directory, plugin, mode, flag_error, loads_you),
        *_session_findings(stack, config.directory, MAIN_PAIRS, loaded_pair if loads_you else None),
        *_quote_findings([*stack, *[document for _, document in you_block_outcomes if document]], config.directory, MAIN_PAIRS),
    ]
    size = [] if stack is None else [
        _prompt_size_finding(config.you.stack, stack, config.directory, plugin, [document for _, document in you_block_outcomes if document]),
    ]
    return [
        *layout,
        Finding(Status.OK, "config", str(config_path.resolve())),
        *[finding for finding, _ in outcomes],
        Finding(Status.OK, "stack you", SUBAGENTS_ALONE) if config.subagents and not outcomes
        else _stack_finding(_elements_problem(outcomes, EMPTY_STACK_MESSAGE), len(outcomes), loaded=loads_you),
        *skills,
        *on_stack,
        *_agent_match_findings(modes.agent, match, list(config.subagents)),
        *_subagent_findings(config, login, loaded_pair, mode, matched),
        *[finding for finding, _ in you_block_outcomes],
        *_subagent_block_findings(config, matched),
        _preamble_finding(config.directory),
        *host,
        _manifesto_plugin_finding(login, _plugin_floor(config)),
        *size,
    ]


def has_failed(findings: list[Finding]) -> bool:
    """Say whether any finding is a FAIL."""
    return any(finding.status is Status.FAIL for finding in findings)


def _layout_findings(project: Path) -> list[Finding]:
    """Report the project folder's layout: one FAIL per command that moves an old path, else one OK."""
    commands = old_layout(project)
    if not commands:
        return [Finding(Status.OK, "layout", str(project / PROJECT_FOLDER))]
    return [Finding(Status.FAIL, "layout", command) for command in commands]


def _resolve_element(element: Element, config: Config, login: Path) -> tuple[Finding, Document | None]:
    """Resolve one element; return its finding, and its Document when it resolved."""
    name = f"element {element.name}"
    try:
        document = resolve_stack([element], config.directory, config.registry, login)[0]
    except UnharnessError as error:
        return Finding(Status.FAIL, name, str(error)), None
    return Finding(Status.OK, name, str(locate(element, config.directory, config.registry, login)[0])), document


def _elements_problem(outcomes: list[tuple[Finding, Document | None]], empty_message: str) -> str | None:
    """Return the empty message for no elements, else the first resolver message, None when every element resolved."""
    if not outcomes:
        return empty_message
    return next((finding.detail for finding, document in outcomes if document is None), None)


def _stack_finding(problem: str | None, count: int, loaded: bool) -> Finding:
    """Report that the stack of you resolved its elements, or the problem, a FAIL when the prompt would load the stack."""
    name = "stack you"
    if problem:
        return Finding(Status.FAIL if loaded else Status.WARN, name, problem)
    return Finding(Status.OK, name, f"{count} elements resolved")


def _agent_match_findings(agent_type: str | None, match: KeyMatch | None, keys: list[str]) -> list[Finding]:
    """Report the subagents key the agent type matches, none without an agent type."""
    if agent_type is None:
        return []
    name = "agent match"
    if match is None:
        return [Finding(Status.FAIL, name, no_subagent_key_message(agent_type, keys))]
    if match.by_default:
        return [Finding(Status.WARN, name, f"{agent_type} -> {match.key}, the default stack")]
    return [Finding(Status.OK, name, f"{agent_type} -> {match.key}")]


def _subagent_findings(
    config: Config, login: Path, loaded_pair: SessionFiles, mode: DigestMode | None, matched: str | None,
) -> list[Finding]:
    """Report each subagents key's stack in config order; the matched key's problems fail where the flags load them."""
    return [
        finding
        for key, agent in config.subagents.items()
        for finding in _key_findings(key, agent.stack, _loading_blocks(agent.blocks, key, config.directory), config, login, loaded_pair, mode, key == matched)
    ]


def _key_findings(
    key: str, elements: list[Element], blocks: list[Document], config: Config, login: Path, loaded_pair: SessionFiles, mode: DigestMode | None, is_matched: bool,
) -> list[Finding]:
    """Report the first problem in the key's elements or their empty list, else the matched key's cover refusal under a mode, else the first FAIL among its four files, else their first WARN, else that all is current; then the quotes of its files."""
    name = f"stack subagents.{key}"
    outcomes = [_resolve_element(element, config, login) for element in elements]
    problem = _elements_problem(outcomes, empty_key_message(key))
    if problem:
        return [Finding(Status.FAIL if is_matched else Status.WARN, name, problem)]
    documents = [document for _, document in outcomes]
    if is_matched and mode:
        refusal = _cover_refusal(elements, documents, config.directory, manifesto_plugin_dir(config.registry, login), mode)
        if refusal:
            return [Finding(Status.FAIL, name, refusal)]
    full, minified = MAIN_PAIRS
    key_pairs = agent_files(full, key), agent_files(minified, key)
    quoted = _quote_findings([*documents, *blocks], config.directory, key_pairs)
    findings = _session_findings(documents, config.directory, key_pairs, agent_files(loaded_pair, key) if is_matched else None)
    for status in (Status.FAIL, Status.WARN):
        for finding in findings:
            if finding.status is status:
                return [Finding(status, name, finding.detail), *quoted]
    return [Finding(Status.OK, name, f"{len(documents)} elements resolved; session files current"), *quoted]


def _cover_refusal(elements: list[Element], documents: list[Document], directory: Path, plugin: Path, mode: DigestMode) -> str | None:
    """Return the message at which prompt stops over the stack's digests under the mode, None when it finds a cover."""
    try:
        select_cover(elements, documents, directory, plugin, mode)
    except UnharnessError as error:
        return str(error)
    return None


def _subagent_block_findings(config: Config, matched: str | None) -> list[Finding]:
    """Report each block of each subagents key in config order; a file problem fails for the matched key."""
    return [
        _block_outcome(block, agent_path(key), config.directory, key == matched)[0]
        for key, agent in config.subagents.items()
        for block in agent.blocks
    ]


def _loading_blocks(blocks: Sequence[Block], key: str, directory: Path) -> list[Document]:
    """Return the Document of each of the key's blocks that loads."""
    outcomes = [_block_outcome(block, agent_path(key), directory, loaded=False) for block in blocks]
    return [document for _, document in outcomes if document]


def _block_outcome(block: Block, agent_label: str, directory: Path, loaded: bool) -> tuple[Finding, Document | None]:
    """Report the block by its path, one line or its file's path, else why its file cannot load; return its Document when it loads."""
    name = block_path(agent_label, block.name)
    try:
        document = resolve_block(block, agent_label, directory)
    except UnharnessError as error:
        return Finding(Status.FAIL if loaded else Status.WARN, name, str(error)), None
    return Finding(Status.OK, name, ONE_LINE if block.file is None else str(locate_block(block, directory))), document


def _skill_finding(element: Element, config: Config, login: Path) -> Finding:
    """Compare the cached version a plugin skill resolves to with the version installed_plugins.json records."""
    plugin = skill_plugin(element)
    cached = locate(element, config.directory, config.registry, login)[1].name
    recorded = _installed_versions(login, plugin)
    name = f"skill {element.reference}"
    if cached in recorded:
        return Finding(Status.OK, name, cached)
    seen = f"records {', '.join(recorded)}" if recorded else f"has no record of {plugin}"
    return Finding(Status.WARN, name, f"cached {cached}, {INSTALLED_PLUGINS_FILE.name} {seen}")


def _digest_findings(
    elements: list[Element], documents: list[Document], directory: Path, plugin: Path, mode: DigestMode | None, loads_you: bool,
) -> list[Finding]:
    """Check each manifesto's single digest, then each candidate stack digest, reading each index once; a problem fails where the flags load the digest."""
    slugs = _manifesto_slugs(elements)
    hashes = stack_hashes(elements, documents)
    read_index_once = cache(_read_index_or_error)
    singles = [_single_finding(slug, directory, plugin, hashes, read_index_once, mode, loads_you) for slug in slugs]
    stacks = [
        _usable_finding(located, hashes, read_index_once, loaded=loads_you and mode is not None and mode.stacks)
        for located in locate_stacks(slugs, directory, plugin)
    ]
    return [*singles, *stacks]


def _cover_finding(
    elements: list[Element], documents: list[Document], directory: Path, plugin: Path,
    mode: DigestMode | None, flag_error: UnharnessError | None, loads_you: bool,
) -> Finding:
    """Report the cover the flags choose, else the one with stack digests and overlap; a refusal fails only when the flags choose."""
    if flag_error:
        return Finding(Status.FAIL, "cover", str(flag_error))
    try:
        cover = select_cover(elements, documents, directory, plugin, mode or STACKS_WITH_OVERLAP)
    except UnharnessError as error:
        return Finding(Status.FAIL if loads_you and mode else Status.WARN, "cover", str(error))
    chosen = _in_render_order(_manifesto_slugs(elements), [*cover.stacks, *cover.singles.values()])
    stems = ", ".join(digest.stem for digest in chosen) or NO_DIGESTS
    return Finding(Status.OK, "cover", f"{stems}; {_word_count(digest.text for digest in chosen)} words")


def _prompt_size_finding(
    elements: list[Element], documents: list[Document], directory: Path, plugin: Path, blocks: list[Document],
) -> Finding:
    """Count the words of the full prompt and of the shortest one, the blocks of you included; warn when the shortest cannot compile."""
    name = "prompt size"
    preamble = load_preamble(directory).text
    full = _prompt_word_count(documents, preamble, documents, directory, FULL_FILES, blocks)
    try:
        cover_blocks = constitution_blocks(elements, documents, directory, plugin, STACKS_WITH_OVERLAP)
    except UnharnessError as error:
        return Finding(Status.WARN, name, f"shortest mode cannot compile: {error}")
    shortest = _prompt_word_count(documents, preamble, cover_blocks, directory, MINIFIED_FILES, blocks)
    return Finding(Status.OK, name, f"full {full} words; shortest {shortest} words")


def _prompt_word_count(
    documents: list[Document], preamble: str, constitution: list[Document], directory: Path, files: SessionFiles, blocks: list[Document],
) -> int:
    """Count the words of the prompt with that preamble, that constitution, and that pair of session files, a faulty file taken in as under --force."""
    interplay, commitments = (read_if_present(directory / path) for path in files.paths)
    prompt = compile_prompt(
        documents, preamble, interplay, commitments, constitution, files, blocks, _take_faulty_file,
    )
    return _word_count([prompt])


def _take_faulty_file(problem: str) -> None:
    """Let a faulty session file into the counted prompt, since its own line reports the problem."""


def _session_findings(
    documents: list[Document], directory: Path, pairs: tuple[SessionFiles, SessionFiles], loaded: SessionFiles | None,
) -> list[Finding]:
    """Check each session file of the full pair, then of the minified one, against the stack; loaded is the pair the prompt would load, None when it loads neither, and an absent minified file is left out unless it is loaded, since nothing writes one unasked."""
    full, _ = pairs
    return [
        _session_finding(path, pair.fix_command, directory, documents, loaded=pair == loaded)
        for pair in pairs
        for path in pair.paths
        if pair in (full, loaded) or (directory / path).exists()
    ]


def _quote_findings(documents: list[Document], directory: Path, pairs: tuple[SessionFiles, SessionFiles]) -> list[Finding]:
    """Report, for each session file, each quote whose source no longer holds its words, else how many stand; then the quotes whose source is none of the documents and no file of the project."""
    findings = []
    for path in [path for pair in pairs for path in pair.paths]:
        found = quotes(read_if_present(directory / path) or "")
        texts = {source: _source_text(source, documents, directory) for source, _ in found}
        readable = [(source, words) for source, words in found if texts[source] is not None]
        lost = [f'{source} no longer holds "{words}"' for source, words in readable if words not in texts[source]]
        name = f"quotes {path}"
        findings += [Finding(Status.WARN, name, detail) for detail in lost]
        if readable and not lost:
            findings.append(Finding(Status.OK, name, f"{len(readable)} stand in their sources"))
        unread = [source for source, text in texts.items() if text is None]
        if unread:
            count = len(found) - len(readable)
            findings.append(Finding(Status.OK, name, f"{count} unchecked, from {', '.join(unread)}: no element, block, or file of the project"))
    return findings


def _source_text(source: str, documents: list[Document], directory: Path) -> str | None:
    """Return on one line the text a quote names as its source, an element or a block by its name or a file by its path in the project, None for any other."""
    text = next((document.text for document in documents if document.name == source), None)
    if text is None and (directory / source).is_file():
        text = (directory / source).read_text(encoding="utf-8", errors="replace")
    return None if text is None else on_one_line(text)


def _preamble_finding(directory: Path) -> Finding:
    """Report which preamble the prompt will carry."""
    return Finding(Status.OK, "preamble", load_preamble(directory).source)


def claude_version(binary: Path) -> str:
    """Run the binary with --version and return what it prints, empty when it cannot run."""
    try:
        run = subprocess.run([binary, VERSION_FLAG], capture_output=True, text=True, timeout=VERSION_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return run.stdout


def _claude_finding(binary: Path | None, detected: str | None, switches: Sequence[Switch]) -> Finding:
    """Report the claude on PATH and whether the switch registry holds its version."""
    if binary is None:
        return Finding(Status.WARN, CLAUDE_BINARY, "not on PATH; a shell function can still launch it")
    if detected is None:
        return Finding(Status.WARN, CLAUDE_BINARY, f"{binary} printed no version")
    chosen = choose_version(switches, detected)
    if chosen != detected:
        return Finding(Status.WARN, CLAUDE_BINARY, f"{binary} {detected}, not in the switch registry; launch uses switches verified at {chosen}")
    return Finding(Status.OK, CLAUDE_BINARY, f"{binary} {detected}")


def _switch_findings(switches: Sequence[Switch], version: str | None) -> list[Finding]:
    """Report the registry, then each switch against the version launch would choose for the version in use, None when unknown."""
    newest = newest_version(switches)
    chosen = newest if version is None else choose_version(switches, version)
    registry = Finding(Status.OK, "switch registry", f"newest {newest}; {len(switches)} switches")
    return [registry, *(_switch_finding(switch, chosen, version) for switch in switches)]


def _switch_finding(switch: Switch, chosen: str, version: str | None) -> Finding:
    name = f"switch {switch.kind} {switch.name}"
    if chosen not in switch.verified:
        return Finding(Status.WARN, name, f"left out; last verified at {switch.verified[-1]}")
    if version is None:
        return Finding(Status.WARN, name, f"verified at {chosen}, claude version unknown")
    if chosen != version:
        return Finding(Status.WARN, name, f"verified at {chosen}, not at {version}")
    return Finding(Status.OK, name, f"verified at {chosen}")


def _uv_finding(environ: Mapping[str, str]) -> Finding:
    """Find uv and uvx on PATH; the plugin launches unharness through uvx."""
    uv, uvx = _on_path(UV_BINARY, environ), _on_path(UVX_BINARY, environ)
    if uvx is None:
        return Finding(Status.FAIL, UV_BINARY, f"{UVX_BINARY} is not on PATH; install uv, which ships it")
    return Finding(Status.OK, UV_BINARY, " ".join(str(path) for path in (uv, uvx) if path))


def _plugin_floor(config: Config | None) -> PluginFloor:
    """Return the manifesto plugin floor: 4.2.0 for a loaded config with an agent written as a mapping, else 4.0.1."""
    return MAPPING_AGENT_FLOOR if config is not None and config.mapping_form else SUBAGENT_HOOK_FLOOR


def _manifesto_plugin_finding(login: Path, floor: PluginFloor) -> Finding:
    """Check that the installed manifesto plugin reaches the floor, naming the floor's reason when it falls below."""
    name = "manifesto plugin"
    versions = _installed_versions(login, MANIFESTO_PLUGIN)
    if not versions:
        return Finding(Status.FAIL, name, f"absent from {login / INSTALLED_PLUGINS_FILE}")
    newest = max(versions, key=version_key)
    if version_key(newest) < version_key(floor.version):
        return Finding(Status.FAIL, name, f"{newest} is below {floor.version}, {floor.reason}")
    return Finding(Status.OK, name, f"{newest}; {SUBAGENT_HOOK_NOTE}")


def _installed_versions(login: Path, plugin: str) -> list[str]:
    """Return the versions of the plugin recorded in the login's installed_plugins.json, none when it records none."""
    path = login / INSTALLED_PLUGINS_FILE
    try:
        records = json.loads(path.read_text(encoding=TEXT_ENCODING))["plugins"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    if not isinstance(records, dict):
        return []
    return [
        entry["version"]
        for key, entries in records.items()
        if key.partition(MARKETPLACE_SEPARATOR)[0] == plugin and isinstance(entries, list)
        for entry in entries
        if isinstance(entry, dict) and isinstance(entry.get("version"), str)
    ]


def _flagged_mode(modes: Modes) -> tuple[DigestMode | None, UnharnessError | None]:
    """Return the digest mode the flags name, or the refusal that the flags earn."""
    try:
        return digest_mode(modes.digests, modes.stack_digests, modes.overlap), None
    except UnharnessError as error:
        return None, error


def _manifesto_slugs(elements: list[Element]) -> list[str]:
    return list(dict.fromkeys(stack_slugs(elements)))


def _single_finding(
    slug: str, directory: Path, plugin: Path, hashes: dict[str, str], read: Callable[[Path], IndexReading], mode: DigestMode | None, loads_you: bool,
) -> Finding:
    """Report the slug's single digest, or that none exists; a problem fails where the flags load it."""
    located = locate_single(slug, directory, plugin)
    if located is None:
        loaded = loads_you and mode is not None and not mode.stacks
        return Finding(Status.FAIL if loaded else Status.WARN, f"digest {slug}", missing_message(slug, directory, plugin))
    return _usable_finding(located, hashes, read, loaded=loads_you and mode is not None)


def _read_index_or_error(path: Path) -> IndexReading:
    """Return the index at the path, or the error that stops its reading."""
    try:
        return read_index(path)
    except UnharnessError as error:
        return error


def _usable_finding(located: Located, hashes: dict[str, str], read: Callable[[Path], IndexReading], loaded: bool) -> Finding:
    """Report whether the digest is usable by the index that read gives, a FAIL for a faulty digest the flags load."""
    name = f"digest {located.stem}"
    reading = index_of(located, read)
    problem = str(reading) if isinstance(reading, UnharnessError) else digest_problem(located, reading, hashes)
    if problem:
        return Finding(Status.FAIL if loaded else Status.WARN, name, problem)
    return Finding(Status.OK, name, f"{located.place}, current")


def _in_render_order(slugs: list[str], digests: list[Digest]) -> list[Digest]:
    return sorted(digests, key=lambda digest: (min(slugs.index(slug) for slug in slugs_of(digest.stem)), digest.stem))


def _word_count(texts: Iterable[str]) -> int:
    return sum(len(text.split()) for text in texts)


def _session_finding(name: str, fix_command: str, directory: Path, documents: list[Document], loaded: bool) -> Finding:
    """Report the session file as current, or its problem: a FAIL for a faulty file the prompt would load, else a WARN, an absent file included."""
    text = read_if_present(directory / name)
    problem = session_file_problem(name, text, documents, fix_command)
    if problem is None:
        return Finding(Status.OK, name, "current")
    return Finding(Status.FAIL if loaded and text is not None else Status.WARN, name, problem)


def _on_path(binary: str, environ: Mapping[str, str]) -> Path | None:
    found = shutil.which(binary, path=environ.get("PATH", ""))
    return Path(found) if found else None
