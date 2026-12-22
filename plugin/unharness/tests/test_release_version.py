import json
import re
import tomllib

import pytest
from helpers import PACKAGE_FOLDER, PACKAGE_README, PLUGIN_FOLDER, PLUGIN_README, REPOSITORY

MARKETPLACE = REPOSITORY / ".claude-plugin" / "marketplace.json"
TAGGED_VERSION = re.compile(r"\bv(\d+\.\d+\.\d+)")


def test_every_place_that_carries_the_release_version_states_the_package_version():
    """Fail a release that leaves a place at another version, and name that place."""
    if not MARKETPLACE.exists():
        pytest.skip("the repository's files are absent")
    project = tomllib.loads((PACKAGE_FOLDER / "pyproject.toml").read_text())["project"]
    plugin = json.loads((PLUGIN_FOLDER / ".claude-plugin" / "plugin.json").read_text())
    listed = next(entry for entry in json.loads(MARKETPLACE.read_text())["plugins"] if entry["name"] == plugin["name"])
    locked = next(entry for entry in tomllib.loads((PACKAGE_FOLDER / "uv.lock").read_text())["package"] if entry["name"] == project["name"])

    versions_stated = {
        "plugin.json": {plugin["version"]},
        "marketplace.json": {listed["version"]},
        "uv.lock": {locked["version"]},
        "pyproject.toml Documentation": set(TAGGED_VERSION.findall(project["urls"]["Documentation"])),
        "plugin/README.md": set(TAGGED_VERSION.findall(PLUGIN_README.read_text())),
        "plugin/unharness/README.md": set(TAGGED_VERSION.findall(PACKAGE_README.read_text())),
    }

    assert versions_stated == dict.fromkeys(versions_stated, {project["version"]})
