"""Compile resolved documents and the session's own files into the system prompt."""

import difflib
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath

from unharness.config import (
    AGENTS_PATH,
    COMMITMENTS_PATH,
    INTERPLAY_PATH,
    MINIFIED_COMMITMENTS_PATH,
    MINIFIED_INTERPLAY_PATH,
    FaultHandler,
)
from unharness.resolve import Document

QUOTE = re.compile(r'<quote from="([^"\n]+)">(.*?)</quote>', re.S)
STACK_BLOCK = re.compile(r"\A<stack>\n(.*?)\n</stack>\n*", re.S)
DOUBLE_QUOTE = '"'
SINGLE_QUOTE = "'"
WRITING_SKILL = "/compile-commitments"
CURRENT_LABEL = "current"


@dataclass(frozen=True)
class SessionFiles:
    interplay: str
    commitments: str
    fix_command: str = WRITING_SKILL

    @property
    def paths(self) -> tuple[str, str]:
        """The two session file paths, interplay first."""
        return self.interplay, self.commitments


FULL_FILES = SessionFiles(INTERPLAY_PATH, COMMITMENTS_PATH)
MINIFIED_FILES = SessionFiles(MINIFIED_INTERPLAY_PATH, MINIFIED_COMMITMENTS_PATH)


def agent_files(files: SessionFiles, key: str) -> SessionFiles:
    """Return the pair of session files the subagents key has beside the main pair, with the command that rewrites them."""
    return SessionFiles(*(f"{AGENTS_PATH}/{key}/{PurePosixPath(name).name}" for name in files.paths), f"{WRITING_SKILL} {key}")


def compile_prompt(
    documents: list[Document], preamble: str, interplay: str | None, commitments: str | None,
    constitution: Sequence[Document], files: SessionFiles, agent_blocks: Sequence[Document], on_fault: FaultHandler,
) -> str:
    """Return the system prompt: preamble, the agent's blocks, constitution, interplay, commitments; leave out an absent session file and take a faulty one if on_fault returns."""
    present = [(name, text) for name, text in ((files.interplay, interplay), (files.commitments, commitments)) if text is not None]
    for name, text in present:
        if problem := session_file_problem(name, text, documents, files.fix_command):
            on_fault(problem)
    session_bodies = [STACK_BLOCK.sub("", text).strip() for _, text in present]
    return "\n\n".join([
        f"<harness>\n{preamble.strip()}\n</harness>",
        *map(_tagged, agent_blocks),
        constitution_block(constitution),
        *session_bodies,
    ])


def stack_view(documents: list[Document]) -> str:
    """Return the stack block, then the constitution: what a session binds to."""
    return f"{stack_block(documents)}\n\n{constitution_block(documents)}"


def stack_block(documents: list[Document]) -> str:
    """Return the stack block: one line per document, in order."""
    return "<stack>\n" + "\n".join(_stack_lines(documents)) + "\n</stack>"


def constitution_block(blocks: Sequence[Document]) -> str:
    """Return the constitution block: one tagged text per block, in order."""
    return "<constitution>\n" + "\n".join(_tagged(block) for block in blocks) + "\n</constitution>"


def _stack_lines(documents: list[Document]) -> list[str]:
    return [f"{document.name} {document.sha256} {document.purpose or ''}".rstrip() for document in documents]


def _tagged(block: Document) -> str:
    governs = f' governs="{block.purpose.replace(DOUBLE_QUOTE, SINGLE_QUOTE)}"' if block.purpose else ""
    return f"<{block.name}{governs}>\n{block.text}\n</{block.name}>"


def _difference(recorded_lines: list[str], current_lines: list[str]) -> str:
    recorded, current = Counter(recorded_lines), Counter(current_lines)
    changed = sorted({line.split(" ")[0] for line in (recorded - current) + (current - recorded)})
    return f"changed: {', '.join(changed)}" if changed else "reordered"


def session_file_diff(file_name: str, text: str | None, documents: list[Document]) -> list[str]:
    """Return the lines showing how the session file's recorded stack differs from the documents', none when it is current or absent."""
    if text is None:
        return []
    recorded = STACK_BLOCK.match(text)
    if not recorded:
        return [f"{file_name}: no <stack> block"]
    return list(difflib.unified_diff(
        recorded.group(1).split("\n"), _stack_lines(documents), fromfile=file_name, tofile=CURRENT_LABEL, lineterm="", n=0,
    ))


def recorded_hashes(text: str | None) -> dict[str, str]:
    """Return the hash recorded for each element in the session file's stack block, none when the file is absent or has no block."""
    recorded = STACK_BLOCK.match(text or "")
    return dict(line.split(" ")[:2] for line in recorded.group(1).split("\n") if " " in line) if recorded else {}


def element_quotes(text: str, documents: list[Document]) -> list[tuple[str, str, bool]]:
    """Return the element, the words, and whether the element still holds them, for each quote the text takes from a document, its line breaks left aside."""
    texts = {document.name: _on_one_line(document.text) for document in documents}
    quotes = [(name, _on_one_line(words)) for name, words in QUOTE.findall(text) if name in texts]
    return [(name, words, words in texts[name]) for name, words in quotes]


def _on_one_line(text: str) -> str:
    return " ".join(text.split())


def session_file_problem(file_name: str, text: str | None, documents: list[Document], fix_command: str) -> str | None:
    """Return why the session file is not current, None when it is."""
    if text is None:
        return f"{file_name} is missing; run {fix_command}"
    recorded = STACK_BLOCK.match(text)
    if not recorded:
        return f"{file_name} has no <stack> block; run {fix_command}"
    recorded_lines, current_lines = recorded.group(1).split("\n"), _stack_lines(documents)
    if recorded_lines != current_lines:
        return f"{file_name} is stale ({_difference(recorded_lines, current_lines)}); run {fix_command}"
    return None
