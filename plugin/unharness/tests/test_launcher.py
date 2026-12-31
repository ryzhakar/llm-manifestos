"""Tests for plugin/bin/unharness, run on a PATH whose uv is a stand-in that knows Pythons and nothing else: no build, no cache, no network."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAUNCHER = os.path.join(PLUGIN_ROOT, "bin", "unharness")
GIT_SOURCE = "git+https://example.com/repo@v1#subdirectory=plugin/unharness"
UV = f"""#!/bin/sh
echo "$*" >> "$CALLS"
case "$1 $2" in
  "python find") [ -z "$NO_PYTHON" ] || [ -e "$CALLS.installed" ] || exit 2; echo '{sys.executable}';;
  "python install") [ "$NO_PYTHON" != forever ] || exit 1; : > "$CALLS.installed";;
  *) exit 9;;
esac
"""
UVX = '#!/bin/sh\necho "uvx $*" >> "$CALLS"\n'
SOURCE = "import json, os, sys\ndef main():\n    print(json.dumps([sys.argv[1:], os.environ.get('PATH'), 'VIRTUAL_ENV' in os.environ]))\n    return 7\n"


class Launcher(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder, self.calls = temp.name, os.path.join(temp.name, "calls")
        for name, text in (("uv", UV), ("uvx", UVX)):
            path = os.path.join(self.folder, name)
            with open(path, "w") as stub:
                stub.write(text)
            os.chmod(path, 0o755)
        self.path = self.folder + ":/usr/bin:/bin"

    def launch(self, *arguments, **environment):
        env = {"PATH": self.path, "HOME": self.folder, "CALLS": self.calls, **environment}
        return subprocess.run(["bash", LAUNCHER, *arguments], env=env, cwd=self.folder, capture_output=True, text=True)

    def source(self):
        package = os.path.join(self.folder, "a source", "src", "unharness")
        os.makedirs(package)
        for name, text in (("__init__.py", ""), ("cli.py", SOURCE)):
            with open(os.path.join(package, name), "w") as module:
                module.write(text)
        return os.path.join(self.folder, "a source")

    def called(self):
        with open(self.calls) as calls:
            return calls.read().splitlines()

    def test_the_bundled_copy_runs_from_its_source_with_no_build(self):
        run = self.launch("switches")

        self.assertEqual((run.returncode, run.stderr), (0, ""))
        self.assertIn("CLAUDE_CODE_DISABLE_CLAUDE_MDS", run.stdout)
        self.assertEqual([call.split()[:2] for call in self.called()], [["python", "find"]])

    def test_a_folder_runs_with_its_arguments_its_exit_status_and_an_untouched_environment(self):
        run = self.launch("stack", "--config", "a b", UNHARNESS_FROM=self.source())

        self.assertEqual((run.returncode, json.loads(run.stdout)), (7, [["stack", "--config", "a b"], self.path, False]))

    def test_a_missing_python_is_installed_once(self):
        run = self.launch("stack", UNHARNESS_FROM=self.source(), NO_PYTHON="yes")

        self.assertEqual((run.returncode, [call.split()[1] for call in self.called()]), (7, ["find", "install", "find"]))

    def test_a_python_that_cannot_be_had_ends_in_one_line(self):
        run = self.launch("stack", UNHARNESS_FROM=self.source(), NO_PYTHON="forever")

        self.assertEqual((run.returncode, run.stdout), (1, ""))
        self.assertEqual(run.stderr, "unharness launcher: no Python 3.11 or newer here, and uv could not install one\n")

    def test_a_git_source_goes_through_uvx(self):
        self.launch("stack", "--config", "x", UNHARNESS_FROM=GIT_SOURCE)

        self.assertEqual(self.called(), [f"uvx --from {GIT_SOURCE} unharness stack --config x"])


if __name__ == "__main__":
    unittest.main()
