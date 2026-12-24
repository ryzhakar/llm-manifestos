"""Tests for the four hook scripts, each run as Claude Code runs it."""

import json
import os
import shutil
import subprocess
import tempfile
import sys
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(PLUGIN_ROOT, "hooks")
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "unharness", "src", "unharness"))
from config import subagent_key

FIRST_PRINCIPLES = os.path.join(PLUGIN_ROOT, "manifestos", "first-principles.md")


def tagline_of(path):
    with open(path) as f:
        for line in f:
            if line.startswith("tagline:"):
                return line.split(":", 1)[1].strip().strip("\"'")
    raise AssertionError("no tagline in " + path)


def run_hook(script, config, stdin="", files=None, setup_dirs=(), hooks=HOOKS, **extra_env):
    """Run one hook in a fresh project folder, with no config file when config is None; the folder's path rides on the result as `project`."""
    with tempfile.TemporaryDirectory() as project:
        if config is not None:
            os.mkdir(os.path.join(project, ".manifestos"))
            with open(os.path.join(project, ".manifestos", "config.yaml"), "w") as f:
                f.write(config)
        for folder in setup_dirs:
            os.makedirs(os.path.join(project, folder))
        for name, text in (files or {}).items():
            with open(os.path.join(project, name), "w") as f:
                f.write(text)
        env = {k: v for k, v in os.environ.items() if k != "UNHARNESS"}
        env.update(CLAUDE_PLUGIN_ROOT=PLUGIN_ROOT, CLAUDE_PROJECT_DIR=project, **extra_env)
        result = subprocess.run(
            ["bash", os.path.join(hooks, script)],
            input=stdin, capture_output=True, text=True, env=env, timeout=30,
        )
        result.project = project
        return result


def unbound_line(message):
    """Return the line a binding hook prints for a config error, the message's one trailing colon dropped."""
    return f"No manifesto bound: {message.removesuffix(':')}; run unharness doctor for the fix."


def injected_context(script, stdout):
    """Return the context a binding hook printed: stdout as is for session-start, the additionalContext of its JSON otherwise."""
    if script == "session-start.sh":
        return stdout.rstrip("\n")
    return json.loads(stdout)["hookSpecificOutput"]["additionalContext"].rstrip("\n")


OATH_HEADING = "\n# Manifesto Oath\n"
ELEMENT_LINE_OPENING = "- `"


def element_lines(context):
    """Return the lines of the binding frame that each name one element."""
    return [line for line in context.split(OATH_HEADING)[0].splitlines() if line.startswith(ELEMENT_LINE_OPENING)]


HAPPY = "you:\n  - first-principles\n"
COMPACTION_MATCHER = "compact"
COMPACTION_HOOK_EVENT_NAME = "SessionStart"
BROKEN_CONFIG = "you: [first-principles]\n"
MISSING = "you:\n  - no-such-manifesto\n"
ALL_HOOKS = ("session-start.sh", "post-compact.sh", "subagent-start.sh", "drift-reminder.sh")
BINDING_HOOKS = ("session-start.sh", "post-compact.sh", "subagent-start.sh")
SUBAGENTS = "subagents:\n  other:\n    - {name}\n"
MAIN_SESSION_HOOKS = ("session-start.sh", "post-compact.sh", "drift-reminder.sh")
SUBAGENT_BINDING_CASES = (
    ("a matched key", "subagents:\n  worker:\n    - first-principles\n  other:\n    - no-such-manifesto\n"),
    ("a fall to other", SUBAGENTS.format(name="first-principles")),
    ("no subagents section", HAPPY),
    ("a config error", BROKEN_CONFIG),
)


FRAME_OPENINGS = (
    ("session-start.sh", "Bind to the elements below before any other work"),
    ("post-compact.sh", "Compaction took your binding with it."),
    ("subagent-start.sh", "Bind to the elements below before your task"),
)
LAST_LINE_OF_THE_OATH = "When the user revokes the binding, confirm it in a line and work without it."


class BindingText(unittest.TestCase):
    def test_every_binding_hook_hands_over_its_own_frame_with_the_elements_in_it_and_the_oath_after_it(self):
        for script, opening in FRAME_OPENINGS:
            with self.subTest(script):
                r = run_hook(script, HAPPY + SUBAGENTS.format(name="first-principles"), stdin=json.dumps({"agent_type": "worker"}))
                self.assertEqual((r.returncode, r.stderr), (0, ""))
                context = injected_context(script, r.stdout)
                self.assertTrue(context.startswith(f"# Your constitution\n\n{opening}"), context)
                self.assertEqual(element_lines(context), [f"- `first-principles`: {FIRST_PRINCIPLES}"])
                self.assertTrue(context.split(OATH_HEADING)[1].endswith(LAST_LINE_OF_THE_OATH), context)
                self.assertNotIn("name: manifesto-oath", context)


FIXED_TEXT_LIMIT = 4_000
HOOK_TEXT_LIMIT = 10_000
TWELVE_MANIFESTOS = (
    "cargo-cult-science", "correct-by-construction", "dry", "first-principles", "intervention", "kiss",
    "lines-spent", "only-what-it-needs", "postgres", "raise-the-bar", "self-documenting-code", "simple-made-easy",
)
PURPOSE = "how this project weighs, names, and orders the parts of its work before any of them is written"


class TextSize(unittest.TestCase):
    def test_every_frame_with_the_oath_and_twelve_elements_with_purposes_stays_within_the_limits(self):
        elements = "".join(f"    - name: {name}\n      purpose: {PURPOSE}\n" for name in TWELVE_MANIFESTOS)
        config = f"you:\n{elements}subagents:\n  worker:\n{elements}"
        for script in BINDING_HOOKS:
            with self.subTest(script):
                r = run_hook(script, config, stdin=json.dumps({"agent_type": "worker"}))
                context = injected_context(script, r.stdout)
                lines = element_lines(context)
                self.assertEqual(len(lines), len(TWELVE_MANIFESTOS), r.stderr)
                self.assertLess(len(context), HOOK_TEXT_LIMIT)
                self.assertLess(len(context) - len("\n".join(lines)), FIXED_TEXT_LIMIT)

    def test_the_frame_for_a_type_without_elements_stays_within_the_limit_of_the_fixed_text(self):
        r = run_hook("subagent-start.sh", HAPPY, stdin=json.dumps({"agent_type": "worker"}))
        self.assertLess(len(injected_context("subagent-start.sh", r.stdout)), FIXED_TEXT_LIMIT)


class ElementLines(unittest.TestCase):
    def test_a_purpose_stands_between_the_name_and_the_absolute_path(self):
        r = run_hook("session-start.sh", "you:\n  - name: notes\n    purpose: house rules\n    source: file notes/rules.md\n",
                     files={"notes/rules.md": "Be kind.\n"}, setup_dirs=("notes",))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(element_lines(r.stdout), [f"- `notes` governs house rules: {r.project}/notes/rules.md"])

    def test_an_element_without_a_file_is_named_to_look_for_by_its_reference_and_else_by_its_name(self):
        with tempfile.TemporaryDirectory() as login:
            r = run_hook("session-start.sh",
                         "you:\n  - agent-conduct:write-well\n  - name: prose\n    purpose: every sentence\n    source: skill agent-conduct:write-well\n"
                         "  - name: mine\n    source: skill my-skill\n  - name: notes\n    source: file notes.md\n"
                         "  - name: again\n    source: manifesto no-such-manifesto\n",
                         CLAUDE_CONFIG_DIR=login)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(element_lines(r.stdout), [
            "- `agent-conduct:write-well`: no file found; look for it by this name",
            "- `agent-conduct:write-well` governs every sentence: no file found; look for it by this name",
            "- `my-skill`: no file found; look for it by this name",
            "- `notes.md`: no file found; look for it by this name",
            "- `no-such-manifesto`: no file found; look for it by this name",
        ])

    def test_a_plugin_skill_is_the_file_of_its_highest_cached_version(self):
        with tempfile.TemporaryDirectory() as login:
            versions = os.path.join(login, "plugins", "cache", "market", "agent-conduct")
            for version in ("1.9.0", "1.10.0"):
                skill = os.path.join(versions, version, "skills", "write-well")
                os.makedirs(skill)
                with open(os.path.join(skill, "SKILL.md"), "w") as f:
                    f.write("Omit needless words.\n")
            r = run_hook("session-start.sh", "you:\n  - name: prose\n    source: skill agent-conduct:write-well\n", CLAUDE_CONFIG_DIR=login)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(element_lines(r.stdout), [f"- `prose`: {versions}/1.10.0/skills/write-well/SKILL.md"])

    def test_elements_keep_the_order_of_the_config(self):
        r = run_hook("session-start.sh", "you:\n  - yagni\n  - name: again\n    source: manifesto first-principles\n  - dry\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        manifestos = os.path.join(PLUGIN_ROOT, "manifestos")
        self.assertEqual(element_lines(r.stdout),
                         [f"- `yagni`: {manifestos}/yagni.md", f"- `again`: {FIRST_PRINCIPLES}", f"- `dry`: {manifestos}/dry.md"])

    def test_a_bare_item_with_a_colon_is_a_name_and_crashes_nothing(self):
        for script in MAIN_SESSION_HOOKS:
            r = run_hook(script, "you:\n  - agent-conduct:write-well\n")
            self.assertEqual(r.returncode, 0, script + r.stderr)
            self.assertIn("agent-conduct:write-well", r.stdout, script)


PLUGIN_ROOT_PLACEHOLDER = "${CLAUDE_PLUGIN_ROOT}"


class ManifestoFolder(unittest.TestCase):
    def test_the_elements_and_the_oath_name_the_folder_that_a_relative_manifesto_dir_sets(self):
        r = run_hook("session-start.sh", "manifesto_dir: reg\nyou:\n  - own\n",
                     files={"reg/manifestos/own.md": "Be kind.\n"}, setup_dirs=("reg/manifestos",))
        self.assertEqual(r.returncode, 0, r.stderr)
        manifestos = os.path.join(os.path.realpath(r.project), "reg", "manifestos")
        self.assertEqual(element_lines(r.stdout), [f"- `own`: {manifestos}/own.md"])
        self.assertIn(f"look in `{manifestos}/`", r.stdout)
        self.assertNotIn(PLUGIN_ROOT_PLACEHOLDER, r.stdout)

    def test_the_oath_names_the_folder_of_the_plugin_without_a_manifesto_dir(self):
        r = run_hook("session-start.sh", HAPPY)
        self.assertIn(f"look in `{PLUGIN_ROOT}/manifestos/`", r.stdout)
        self.assertNotIn(PLUGIN_ROOT_PLACEHOLDER, r.stdout)


SYSTEM_PATH = "/usr/bin:/bin"


class SystemPython(unittest.TestCase):
    def test_every_binding_hook_names_its_element_under_the_python3_of_the_system(self):
        for script in BINDING_HOOKS:
            with self.subTest(script):
                r = run_hook(script, HAPPY + SUBAGENTS.format(name="first-principles"), stdin=json.dumps({"agent_type": "worker"}), PATH=SYSTEM_PATH)
                self.assertEqual((r.returncode, r.stderr), (0, ""))
                self.assertEqual(element_lines(injected_context(script, r.stdout)), [f"- `first-principles`: {FIRST_PRINCIPLES}"])


class ConfigProblems(unittest.TestCase):
    def test_a_broken_config_is_named_on_stderr_and_in_the_output_form_of_every_binding_hook(self):
        message = "you must be a mapping with stack: and optional blocks:, or a list of elements"
        r = run_hook("drift-reminder.sh", BROKEN_CONFIG)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", f"unharness: {message}\n"))
        for script in BINDING_HOOKS:
            r = run_hook(script, BROKEN_CONFIG, stdin=json.dumps({"agent_type": "worker"}))
            self.assertEqual(r.returncode, 0, script)
            self.assertEqual(r.stderr, f"unharness: {message}\n", script)
            self.assertEqual(injected_context(script, r.stdout), unbound_line(message), script)

    def test_a_legacy_source_is_refused_in_one_line_in_every_binding_hook(self):
        for source in ("https://example.com/x.md", "./a.md", "some hint"):
            for script in BINDING_HOOKS:
                r = run_hook(script, "you:\n  - name: x\n    source: " + source + "\n", stdin=json.dumps({"agent_type": "worker"}))
                self.assertEqual(r.returncode, 0, script)
                self.assertEqual(len(r.stderr.splitlines()), 1, script)
                self.assertIn("write a path as file <path>", r.stderr, script)
                self.assertEqual(injected_context(script, r.stdout), unbound_line(r.stderr.removeprefix("unharness: ").rstrip("\n")), script)

    def test_an_old_layout_is_printed_whole_on_stderr_and_its_first_line_enters_the_context(self):
        for script in BINDING_HOOKS:
            r = run_hook(script, None, stdin=json.dumps({"agent_type": "worker"}), files={".manifestos.yaml": HAPPY})
            self.assertEqual(r.returncode, 0, script)
            first, *commands = r.stderr.removeprefix("unharness: ").splitlines()
            self.assertEqual(first, "old layout in " + r.project + "; run these there:", script)
            self.assertEqual(commands, ["mkdir -p .manifestos", "mv .manifestos.yaml .manifestos/config.yaml"], script)
            self.assertEqual(injected_context(script, r.stdout), unbound_line(first), script)

    def test_drift_reminder_keeps_stderr_alone_on_an_old_layout(self):
        r = run_hook("drift-reminder.sh", None, files={".manifestos.yaml": HAPPY})
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertIn("old layout in", r.stderr)

    def test_python_chatter_on_stderr_does_not_corrupt_a_valid_config(self):
        for script in MAIN_SESSION_HOOKS:
            r = run_hook(script, HAPPY, PYTHONVERBOSE="1")
            self.assertEqual(r.returncode, 0, script)
            self.assertIn("first-principles", r.stdout, script)

    def test_a_missing_config_stays_silent_in_every_hook(self):
        for script in ALL_HOOKS:
            r = run_hook(script, None, stdin=json.dumps({"agent_type": "worker"}))
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), script)


class StandDownUnderUnharness(unittest.TestCase):
    def test_every_main_session_hook_prints_nothing_when_unharness_is_set(self):
        subagents = HAPPY + SUBAGENTS.format(name="first-principles")
        for script in MAIN_SESSION_HOOKS:
            r = run_hook(script, subagents, UNHARNESS="1")
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), script)

    def test_the_subagent_hook_binds_under_unharness_exactly_as_in_a_plain_session(self):
        for label, config in SUBAGENT_BINDING_CASES:
            with self.subTest(label):
                plain = run_hook("subagent-start.sh", config, stdin=json.dumps({"agent_type": "worker"}))
                unharnessed = run_hook("subagent-start.sh", config, stdin=json.dumps({"agent_type": "worker"}), UNHARNESS="1")
                self.assertNotEqual(plain.stdout, "")
                self.assertEqual((unharnessed.returncode, unharnessed.stdout, unharnessed.stderr),
                                 (plain.returncode, plain.stdout, plain.stderr))

    def test_unharness_zero_leaves_every_hook_running(self):
        subagents = HAPPY + SUBAGENTS.format(name="first-principles")
        for script in ALL_HOOKS:
            r = run_hook(script, subagents, stdin=json.dumps({"agent_type": "worker"}), UNHARNESS="0")
            self.assertIn("first-principles", r.stdout, script)



LIST_AGENTS = HAPPY + "subagents:\n  worker:\n    - first-principles\n  other:\n    - no-such-manifesto\n"
MAPPING_AGENTS = (
    "you:\n  stack:\n    - first-principles\n  blocks:\n    tone: Be brief.\n    reading:\n      file: missing.md\n"
    "subagents:\n  worker:\n    stack:\n      - first-principles\n    blocks:\n      scope: Stay in scope.\n"
    "  other:\n    stack:\n      - no-such-manifesto\n"
)
HOOK_RUNS = (
    ("session-start.sh", "worker", "first-principles"),
    ("post-compact.sh", "worker", "first-principles"),
    ("drift-reminder.sh", "worker", "first-principles"),
    ("subagent-start.sh", "worker", "first-principles"),
    ("subagent-start.sh", "stranger", "no-such-manifesto"),
)
RESERVED_BLOCK = "you:\n  stack:\n    - first-principles\n  blocks:\n    harness: Mine.\n"
RESERVED_MESSAGE = (
    "block name 'harness' in you.blocks is reserved; the reserved names are harness, constitution, interplay, commitments, and stack"
)


class MappingAgents(unittest.TestCase):
    def test_every_hook_prints_the_same_bytes_for_mapping_agents_with_blocks_as_for_the_same_stacks_as_lists(self):
        for script, agent_type, element in HOOK_RUNS:
            with self.subTest(script=script, agent_type=agent_type):
                stdin = json.dumps({"agent_type": agent_type})
                lists = run_hook(script, LIST_AGENTS, stdin=stdin)
                mappings = run_hook(script, MAPPING_AGENTS, stdin=stdin)
                self.assertIn(element, lists.stdout)
                self.assertEqual((mappings.returncode, mappings.stdout, mappings.stderr), (lists.returncode, lists.stdout, lists.stderr))

    def test_a_malformed_block_makes_every_binding_hook_print_the_unbound_line(self):
        for script in BINDING_HOOKS:
            r = run_hook(script, RESERVED_BLOCK, stdin=json.dumps({"agent_type": "worker"}))
            self.assertEqual(r.returncode, 0, script)
            self.assertEqual(r.stderr, f"unharness: {RESERVED_MESSAGE}\n", script)
            self.assertEqual(injected_context(script, r.stdout), unbound_line(RESERVED_MESSAGE), script)


class PostCompact(unittest.TestCase):
    def test_happy_path_emits_session_start_json(self):
        r = run_hook("post-compact.sh", HAPPY)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], COMPACTION_HOOK_EVENT_NAME)
        self.assertIn("first-principles", out["additionalContext"])

    def test_a_config_error_emits_session_start_json(self):
        r = run_hook("post-compact.sh", BROKEN_CONFIG)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], COMPACTION_HOOK_EVENT_NAME)

    def test_missing_manifesto_file_still_emits_json(self):
        r = run_hook("post-compact.sh", MISSING)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertIn("no-such-manifesto", out["additionalContext"])


def registered_hooks():
    """Return the hook registrations of hooks.json, keyed by event name."""
    with open(os.path.join(HOOKS, "hooks.json")) as f:
        return json.load(f)["hooks"]


def hook_command(script):
    """Return the command hooks.json registers to run one hook script from the plugin folder."""
    return 'bash "${CLAUDE_PLUGIN_ROOT}/hooks/' + script + '"'


class HookRegistration(unittest.TestCase):
    def test_no_post_compact_event_is_registered(self):
        self.assertNotIn("PostCompact", registered_hooks())

    def test_session_start_runs_session_start_at_startup_resume_and_clear_and_post_compact_after_compaction(self):
        commands = [(entry["matcher"], [hook["command"] for hook in entry["hooks"]]) for entry in registered_hooks()["SessionStart"]]
        self.assertEqual(commands, [
            ("startup|resume|clear", [hook_command("session-start.sh")]),
            (COMPACTION_MATCHER, [hook_command("post-compact.sh")]),
        ])

    def test_the_compaction_hook_keeps_its_timeout_and_status_message(self):
        compaction_hooks = [hook for entry in registered_hooks()["SessionStart"] if entry["matcher"] == COMPACTION_MATCHER for hook in entry["hooks"]]
        self.assertEqual([(hook.get("timeout"), hook.get("statusMessage")) for hook in compaction_hooks], [(30, "Re-binding constitution...")])


REQUIRE_BINDING = "require-binding"
FRONTMATTER_FENCE = "---\n"
FENCES_AROUND_FRONTMATTER = 2
FOLDED_DESCRIPTION = r"(?m)^description: >\n  \S"


class RequireBindingSkill(unittest.TestCase):
    def test_the_require_binding_skill_opens_with_its_name_beside_a_folded_description(self):
        with open(os.path.join(PLUGIN_ROOT, "skills", REQUIRE_BINDING, "SKILL.md")) as f:
            before_frontmatter, frontmatter, _ = f.read().split(FRONTMATTER_FENCE, FENCES_AROUND_FRONTMATTER)
        self.assertEqual(before_frontmatter, "")
        self.assertIn(f"name: {REQUIRE_BINDING}\n", frontmatter)
        self.assertRegex(frontmatter, FOLDED_DESCRIPTION)


NO_ROLE_MATCH = "No element of this project's constitution is set for your agent type."
CONFIGS_WITHOUT_ELEMENTS_FOR_A_WORKER = (
    ("no key matches", HAPPY + "subagents:\n  reviewer:\n    - first-principles\n"),
    ("no subagents section", HAPPY),
    ("a key without elements", HAPPY + "subagents:\n  worker:\n  other:\n    - first-principles\n"),
)


class SubagentStart(unittest.TestCase):
    def test_happy_path_emits_subagent_json(self):
        r = run_hook("subagent-start.sh", SUBAGENTS.format(name="first-principles"),
                     stdin=json.dumps({"agent_type": "worker"}))
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SubagentStart")
        self.assertIn("first-principles", out["additionalContext"])

    def test_missing_manifesto_file_still_emits_json(self):
        r = run_hook("subagent-start.sh", SUBAGENTS.format(name="no-such-manifesto"),
                     stdin=json.dumps({"agent_type": "worker"}))
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertIn("no-such-manifesto", out["additionalContext"])

    def test_a_type_without_elements_is_pointed_to_its_launch_text_and_the_file_of_the_oath(self):
        for label, config in CONFIGS_WITHOUT_ELEMENTS_FOR_A_WORKER:
            with self.subTest(label):
                r = run_hook("subagent-start.sh", config, stdin=json.dumps({"agent_type": "worker"}))
                self.assertEqual((r.returncode, r.stderr), (0, ""))
                self.assertEqual(
                    injected_context("subagent-start.sh", r.stdout),
                    f"{NO_ROLE_MATCH} Where your launch text names any, bind to them before your task, by the oath in "
                    f"{PLUGIN_ROOT}/skills/manifesto-oath/SKILL.md. A manifesto it names alone stands in {PLUGIN_ROOT}/manifestos/.")

    def test_a_type_without_elements_is_pointed_to_the_folder_that_manifesto_dir_sets(self):
        r = run_hook("subagent-start.sh", "manifesto_dir: reg\n" + HAPPY, stdin=json.dumps({"agent_type": "worker"}))
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        manifestos = os.path.join(os.path.realpath(r.project), "reg", "manifestos")
        self.assertTrue(injected_context("subagent-start.sh", r.stdout).endswith(f"stands in {manifestos}/."), r.stdout)


CASCADE_ROWS = (
    ("exact", "worker", ["worker", "other"], "worker"),
    ("part after the last colon", "dev-cycle:implementer", ["implementer", "other"], "implementer"),
    ("suffix", "my-implementer", ["implementer", "other"], "implementer"),
    ("config order between two suffix keys", "code-reviewer", ["viewer", "reviewer"], "viewer"),
    ("exact other", "other", ["worker", "other"], "other"),
    ("empty type", "", ["worker", "other"], "other"),
    ("fall-through", "stranger", ["worker", "other"], "other"),
    ("no match", "stranger", ["worker"], None),
)


class SubagentCascade(unittest.TestCase):
    def test_subagent_key_and_the_hook_choose_the_same_key_for_every_row(self):
        for label, agent_type, keys, expected in CASCADE_ROWS:
            with self.subTest(label):
                self.assertEqual(subagent_key(agent_type, keys), expected)
                config = "subagents:\n" + "".join(f"  {key}:\n    - element-of-{key}\n" for key in keys)
                r = run_hook("subagent-start.sh", config, stdin=json.dumps({"agent_type": agent_type}))
                context = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
                if expected is None:
                    self.assertIn(NO_ROLE_MATCH, context)
                    continue
                self.assertNotIn(NO_ROLE_MATCH, context)
                named = [key for key in keys if f"`element-of-{key}`" in context]
                self.assertEqual(named, [expected])


class BrokenCascadeImport(unittest.TestCase):
    def test_a_cascade_import_that_fails_unbinds_the_subagent_with_the_import_error(self):
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(HOOKS, os.path.join(root, "hooks"))
            package = os.path.join(root, "unharness", "src", "unharness")
            os.makedirs(package)
            with open(os.path.join(PLUGIN_ROOT, "unharness", "src", "unharness", "config.py")) as f:
                source = f.read()
            with open(os.path.join(package, "config.py"), "w") as f:
                f.write(source.replace("def subagent_key(", "def renamed_key("))
            r = run_hook("subagent-start.sh", "subagents:\n  other:\n    - x\n", stdin=json.dumps({"agent_type": "worker"}),
                         hooks=os.path.join(root, "hooks"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ImportError", r.stderr)
        self.assertTrue(injected_context("subagent-start.sh", r.stdout).startswith("No manifesto bound: ImportError: cannot import name 'subagent_key'"))


class DriftReminder(unittest.TestCase):
    def test_a_name_is_matched_to_its_manifesto_file_exactly_and_never_by_title(self):
        r = run_hook("drift-reminder.sh", "you:\n  - decomplect\n")
        self.assertEqual(r.stdout.strip(), "Active bindings: decomplect")

    def test_a_manifesto_source_names_the_file_whatever_the_element_is_called(self):
        r = run_hook("drift-reminder.sh", "you:\n  - name: fp\n    source: manifesto first-principles\n")
        self.assertEqual(r.stdout.strip(), 'Active bindings: fp: "' + tagline_of(FIRST_PRINCIPLES) + '"')

    def test_a_skill_or_a_file_element_prints_its_bare_name(self):
        r = run_hook("drift-reminder.sh", "you:\n  - name: first-principles\n    source: skill a:b\n")
        self.assertEqual(r.stdout.strip(), "Active bindings: first-principles")

    def test_happy_path_prints_tagline_from_bundled_file(self):
        r = run_hook("drift-reminder.sh", HAPPY)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Active bindings: first-principles", r.stdout)
        self.assertIn(tagline_of(FIRST_PRINCIPLES), r.stdout)

    def test_a_block_scalar_in_frontmatter_surfaces_its_message_and_the_name_prints_bare(self):
        r = run_hook("drift-reminder.sh", "manifesto_dir: reg\nyou:\n  - folded\n",
                     files={"reg/manifestos/folded.md": "---\ntagline: >\n  folded text\n---\nbody\n"}, setup_dirs=("reg/manifestos",))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "Active bindings: folded"))
        self.assertIn("key 'tagline' holds a block scalar; block scalars are not supported; write the value on one line", r.stderr)

    def test_missing_manifesto_file_prints_bare_name(self):
        r = run_hook("drift-reminder.sh", MISSING)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "Active bindings: no-such-manifesto")


if __name__ == "__main__":
    unittest.main()
