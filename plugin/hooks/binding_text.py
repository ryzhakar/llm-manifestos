#!/usr/bin/env python3
"""Print the text that binds an agent to the elements given as JSON on stdin, or the text for an agent without any."""

import json
import os
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "unharness" / "src"))
from unharness.config import SKILL_SOURCE, Element
from unharness.resolve import FRONTMATTER, PLUGIN_ROOT_PLACEHOLDER, locate, login_dir, read_text

FRAMES = PLUGIN_ROOT / "hooks" / "templates" / "parts"
UNMATCHED_FRAME_NAME = "frame-unmatched.txt"
OATH = PLUGIN_ROOT / "skills" / "manifesto-oath" / "SKILL.md"
OATH_PLACEHOLDER = "${OATH}"
ELEMENTS_PLACEHOLDER = "${ELEMENTS}"
NO_FILE_FOUND = "no file found; look for it by this name"


def binding_text(frame_name, elements, project, manifesto_dir, login):
    """Return the frame with a line for each element in it and the oath after it, both naming the manifesto folder."""
    text = read_text(FRAMES / frame_name) + FRONTMATTER.sub("", read_text(OATH))
    lines = [element_line(element, project, manifesto_dir, login) for element in elements]
    return text.replace(PLUGIN_ROOT_PLACEHOLDER, str(manifesto_dir)).replace(ELEMENTS_PLACEHOLDER, "\n".join(lines))


def text_without_elements(manifesto_dir):
    """Return the frame for an agent whose config names no elements, with the path of the oath and the manifesto folder."""
    frame = read_text(FRAMES / UNMATCHED_FRAME_NAME)
    return frame.replace(OATH_PLACEHOLDER, str(OATH)).replace(PLUGIN_ROOT_PLACEHOLDER, str(manifesto_dir))


def element_line(element, project, manifesto_dir, login):
    """Return the line that gives an element's name, its purpose, and the path of its file, or the name to look for it by."""
    path, _ = locate(element, project, manifesto_dir, login)
    found = os.path.isfile(path)
    name = element.name if found or element.source_type != SKILL_SOURCE else element.reference
    governs = f" governs {element.purpose}" if element.purpose else ""
    return f"- `{name}`{governs}: {path if found else NO_FILE_FOUND}"


def main(frame_name, project, manifesto_dir):
    """Write the binding text of the elements on stdin to stdout."""
    elements = [Element(**fields) for fields in json.load(sys.stdin)]
    login = login_dir(os.environ, Path.home())
    text = binding_text(frame_name, elements, Path(project), Path(manifesto_dir), login) if elements else text_without_elements(manifesto_dir)
    sys.stdout.write(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
