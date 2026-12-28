"""Resolve each config element to the text it contributes, by its explicit source type."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from stat import S_ISREG

from unharness.config import MANIFESTO_SOURCE, SKILL_SOURCE, TEXT_ENCODING, Block, Element, UnharnessError, block_path

PLUGIN_ROOT_PLACEHOLDER = "${CLAUDE_PLUGIN_ROOT}"
FRONTMATTER = re.compile(r"\A---\n(?=[A-Za-z_][\w-]*:).*?\n---\n", re.S)
LOGIN_VARIABLE = "CLAUDE_CONFIG_DIR"
MANIFESTO_PLUGIN = "manifesto"
PLUGIN_SKILL_SEPARATOR = ":"
PLUGINS_VERB = "plugins"
NOT_UTF_8_TEXT = "not UTF-8 text"


@dataclass(frozen=True)
class Document:
    name: str
    purpose: str | None
    text: str
    sha256: str | None = None


def login_dir(environ: Mapping[str, str], home: Path) -> Path:
    """Return the login folder: CLAUDE_CONFIG_DIR, else .claude in the home folder."""
    return Path(environ[LOGIN_VARIABLE]) if environ.get(LOGIN_VARIABLE) else home / ".claude"


def manifesto_slug(element: Element) -> str | None:
    """Return the registry stem the element names, None for a skill or a file."""
    return (element.reference or element.name) if element.source_type in (None, MANIFESTO_SOURCE) else None


def manifesto_elements(slugs: list[str]) -> list[Element]:
    """Return one registry-manifesto element per slug, named by the slug."""
    return [Element(slug, None, MANIFESTO_SOURCE, slug) for slug in slugs]


def manifesto_plugin_dir(registry: Path | None, login: Path) -> Path:
    """Return the folder holding manifestos/ and digests/: the configured one, else the manifesto plugin's highest cached version."""
    return registry or _highest_version_dir(login, MANIFESTO_PLUGIN)


def resolve_stack(elements: list[Element], directory: Path, registry: Path | None, login: Path) -> list[Document]:
    """Resolve each element, in order, to its Document; stop at the first that does not resolve."""
    return [_resolve_element(element, directory, registry, login) for element in elements]


def stack_plugins(elements: list[Element]) -> list[str]:
    """Return the plugins the elements take their text from and the manifesto plugin, whose hooks bind subagents, sorted, each once."""
    named = {skill_plugin(element) for element in elements}
    return sorted(named - {None} | {MANIFESTO_PLUGIN})


def skill_plugin(element: Element) -> str | None:
    """Return the plugin whose skill the element names, None for any other element."""
    if element.source_type != SKILL_SOURCE:
        return None
    plugin, separator, _ = element.reference.partition(PLUGIN_SKILL_SEPARATOR)
    return plugin if separator else None


def resolve_block(block: Block, agent_label: str, directory: Path) -> Document:
    """Return the agent's block as a Document without a purpose, its line or its file's text read as a file element's, stripped."""
    if block.file is None:
        return Document(block.name, None, block.line.strip())
    path = locate_block(block, directory)
    place = block_path(agent_label, block.name)
    if not _is_file(path, place):
        raise UnharnessError(f"{place} did not resolve; tried {path}")
    text = _body(path, place)
    if not text:
        raise UnharnessError(f"{place} has no text in {path}")
    return Document(block.name, None, text)


def locate_block(block: Block, directory: Path) -> Path:
    """Return the file a file block names, against the project folder, as a file element's path resolves."""
    return directory / block.file


def _resolve_element(element: Element, directory: Path, registry: Path | None, login: Path) -> Document:
    path, plugin_root = locate(element, directory, registry, login)
    place = f"element {element.name}"
    if not _is_file(path, place):
        plugin = _login_plugin(element, registry)
        if plugin and not plugin_root.is_dir():
            raise UnharnessError(
                f"{place} did not resolve; the plugin {plugin} is not installed in {login}; "
                f"run unharness {PLUGINS_VERB} for every plugin this project needs"
            )
        raise UnharnessError(f"{place} did not resolve; tried {path}")
    body = _body(path, place)
    return Document(
        element.name,
        element.purpose,
        body.replace(PLUGIN_ROOT_PLACEHOLDER, str(plugin_root)) if plugin_root else body,
        _text_hash(body),
    )


def _login_plugin(element: Element, registry: Path | None) -> str | None:
    """Return the plugin the element takes its text from in the login, None when it takes its text from elsewhere."""
    if manifesto_slug(element):
        return None if registry else MANIFESTO_PLUGIN
    return skill_plugin(element)


def _is_file(path: Path, place: str) -> bool:
    """Say whether a file is at the path, False when nothing or no file is there, and stop with the cannot-be-read line when the system refuses to look."""
    try:
        return S_ISREG(path.stat().st_mode)
    except (FileNotFoundError, NotADirectoryError, ValueError):
        return False
    except OSError as error:
        raise _unreadable(place, path, error.strerror) from None


def _body(path: Path, place: str) -> str:
    """Return the file's text with its frontmatter removed, stripped, else stop with the cannot-be-read line."""
    return FRONTMATTER.sub("", read_text(path, place)).strip()


def read_text(path: Path, place: str | None = None) -> str:
    """Return the file's text, else stop with the cannot-be-read line when the system refuses the file or the file is not UTF-8 text."""
    try:
        return path.read_text(encoding=TEXT_ENCODING)
    except UnicodeDecodeError:
        raise _unreadable(place, path, NOT_UTF_8_TEXT) from None
    except OSError as error:
        raise _unreadable(place, path, error.strerror) from None


def _unreadable(place: str | None, path: Path, reason: str) -> UnharnessError:
    """Return the cannot-be-read error, which names the place in the config when one names the file, the path, and the reason the file cannot be read."""
    file = f"{place} file {path}" if place else str(path)
    return UnharnessError(f"{file} cannot be read: {reason}")


def locate(element: Element, directory: Path, registry: Path | None, login: Path) -> tuple[Path, Path | None]:
    """Return the file the element names, and the plugin folder that ${CLAUDE_PLUGIN_ROOT} stands for, if any."""
    place = _place_in_plugin(element)
    if place is not None:
        plugin, inner = place
        plugin_root = manifesto_plugin_dir(registry, login) if plugin == MANIFESTO_PLUGIN and manifesto_slug(element) else _highest_version_dir(login, plugin)
        return plugin_root / inner, plugin_root
    if element.source_type == SKILL_SOURCE:
        return login / "skills" / element.reference / "SKILL.md", None
    return directory / element.reference, None


def cached_path(element: Element, text_hash: str, login: Path) -> Path | None:
    """Return the file in the login's plugin cache whose text has the hash, in the highest version that holds it, None when none does or no plugin holds the element."""
    place = _place_in_plugin(element)
    if place is None:
        return None
    plugin, inner = place
    paths = [version_dir / inner for version_dir in _version_dirs(login, plugin)]
    return next((path for path in paths if path.is_file() and _text_hash(_body(path, f"element {element.name}")) == text_hash), None)


def _place_in_plugin(element: Element) -> tuple[str, Path] | None:
    """Return the plugin that holds the element and the file's place in it, None for a user skill or a file."""
    slug = manifesto_slug(element)
    if slug is not None:
        return MANIFESTO_PLUGIN, Path("manifestos") / f"{slug}.md"
    plugin = skill_plugin(element)
    if plugin is None:
        return None
    return plugin, Path("skills") / element.reference.removeprefix(f"{plugin}{PLUGIN_SKILL_SEPARATOR}") / "SKILL.md"


def _text_hash(body: str) -> str:
    return sha256(body.encode()).hexdigest()


def _version_dirs(login: Path, plugin: str) -> list[Path]:
    """Return the plugin's cached version folders, the highest first."""
    return sorted(login.glob(_versions_pattern(plugin)), key=lambda version_dir: version_key(version_dir.name), reverse=True)


def _versions_pattern(plugin: str) -> str:
    return f"plugins/cache/*/{plugin}/*"


def _highest_version_dir(login: Path, plugin: str) -> Path:
    """Return the plugin's highest cached version folder, or the pattern that matched none."""
    return next(iter(_version_dirs(login, plugin)), login / _versions_pattern(plugin))


def version_key(version: str) -> tuple[int, ...]:
    """Return the numbers in a version name, for ordering versions."""
    return tuple(int(number) for number in re.findall(r"\d+", version))
