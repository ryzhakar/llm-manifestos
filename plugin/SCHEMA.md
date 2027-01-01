# .manifestos/config.yaml Schema Reference

## Format variants

### Flat list (backwards compatible, orchestrator-only)

Root is a YAML list. All elements bind to the orchestrator. No subagent bindings.

```yaml
- only-fluff-die
- first-principles
- agentic-delegation
```

### Grouped mapping (full form)

Root is a YAML mapping with `you:` and/or `subagents:` keys. Supports optional top-level fields.

```yaml
manifesto_dir: /path/to/a/folder/with/a/manifestos/subfolder
you:
  - only-fluff-die
  - name: first-principles
    purpose: reasoning methodology
  - name: agentic-delegation
    purpose: orchestration operating model
    source: skill orchestration:agentic-delegation

subagents:
  instruction-writer:
    - name: first-principles
    - name: strunk-spr-v3
      purpose: writing compression standard
      source: file standards/strunk_spr_v3_complete.xml
  other:
    - first-principles
```

### Agents as mappings

Any agent, `you` or a key under `subagents:`, may hold a mapping in place of its list. The list moves under `stack:`, and `blocks:` names the agent's instruction blocks, which `unharness prompt` prints between `<harness>` and `<constitution>`. One config may mix the two forms.

```yaml
you:
  stack:
    - dry
  blocks:
    tone: Answer in plain words.
    reading:
      file: .manifestos/blocks/reading.md
```

---

## Where the config lives

1. Hooks: `.manifestos/config.yaml` in `$CLAUDE_PROJECT_DIR`, else in the current folder. `unharness`: the `--config` path, default `.manifestos/config.yaml` in the current folder.
2. Only when that file is absent: the `## Active Manifestos` section of the `CLAUDE.md` in the project folder, the folder that holds `.manifestos/`, up to the next `## ` heading, read as the same YAML.
3. Neither: the hooks stay silent; `unharness` stops with `no config: tried <path> and the Active Manifestos section of <CLAUDE.md path>`.

One module reads it: `unharness/src/unharness/config.py`. The hooks run it with `python3 <config> --json --project <folder>`, which prints `directory` (the project folder), `registry` (the resolved `manifesto_dir`, or empty), and each element's `name`, `purpose`, `source_type`, and `reference`; `unharness` imports it. It needs only the standard library and runs on Python 3.9 or later when run as a script, as does `hooks/binding_text.py`, which imports it and `resolve.py`. Since `--json` prints each agent's stack alone, under `you` and under each key of `subagents`, whichever form the agent takes, and prints no block, the hooks read a mapping agent as they read a list and ignore its blocks.

---

## Element forms

Each element in any list is one of:

**String** — a registry manifesto by name.

```yaml
- only-fluff-die
```

A colon not followed by a space belongs to the name: `- agent-conduct:write-well` is the name `agent-conduct:write-well`.

**Mapping** — `name`, and optionally `purpose` and `source`. Other keys are dropped.

```yaml
- name: first-principles
  purpose: reasoning methodology
  source: manifesto first-principles
```

**Null** (`~`, `null`, or an empty item) — dropped. An empty or absent list is an empty stack.

---

## Agent forms

An agent is `you` or a key under `subagents:`. Its value takes one of three forms:

**List** — the agent's stack, one element per item. A flat top-level list is the stack of `you`.

**Mapping** — the stack under `stack:` and, optionally, the agent's blocks under `blocks:`. Any other key stops the load, so that a misspelled `blocks:` cannot vanish. A null `stack:` is an empty stack, a null `blocks:` holds no blocks, and a mapping without `stack:` stops the load.

**Null** — an empty stack with no blocks.

`blocks:` maps each block name to one line of text or to a mapping whose one key, `file`, holds a path:

```yaml
blocks:
  tone: Answer in plain words.
  reading:
    file: .manifestos/blocks/reading.md
```

A line's text is the scalar as the YAML reader returns it, with one pair of enclosing quotes dropped and a trailing comment cut. Since the reader cuts an unquoted line at its first ` #`, a line that holds ` #` needs quotes, as in `tone: "Mark a heading with # and a space."`. A `file` path resolves against the project folder, the folder that holds `.manifestos/`, as a `file` element's path does, and the block takes the file's text with its frontmatter removed. `unharness prompt` strips either text before it prints the block. A missing file, or one with no text once its frontmatter is gone, stops `prompt`, and doctor reports it. The load never reads the file; a missing file therefore unbinds no hook.

A block name is one word. The names `harness`, `constitution`, `interplay`, `commitments`, and `stack` are reserved, matched exactly, case included, since each names a tag that the prompt or its session files use. A block may share an element's name, because element tags sit inside `<constitution>`.

---

## Fields

### Top-level mapping fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `you` | list of elements, or a mapping with `stack:` and `blocks:` | no | empty | The orchestrator's constitution, and in the mapping form its blocks. |
| `subagents` | mapping of role to an agent: a list of elements, or a mapping with `stack:` and `blocks:` | no | empty | Constitutions by agent type, and in the mapping form their blocks. A role with no value is an empty stack with no blocks. |
| `manifesto_dir` | string (path) | no | hooks: `${CLAUDE_PLUGIN_ROOT}`; `unharness`: the manifesto plugin at its highest version in the plugin cache | The folder whose `manifestos/` subfolder is the registry. Ignored in the flat list form. A relative path resolves against the project folder, the folder that holds `.manifestos/`, to an absolute path with symlinks followed, in the hooks and in `unharness` alike. |

Any other top-level key is ignored.

### Element fields

| Field | Required | Description |
|-------|----------|-------------|
| `name` | yes, except for a `file` source | The label and tag, with no whitespace. For a `file` source it defaults to the file's stem. |
| `purpose` | no | Freeform text. Hooks put it after `governs` in the element's line; `unharness` puts it in `governs`. |
| `source` | no | A source type and its reference, below. Absent means a registry manifesto named `name`. |

### Source types

| Source | Resolves to |
|--------|-------------|
| none, or `manifesto <name>` | `<registry>/manifestos/<name>.md` (the reference is `name` when no source is given) |
| `skill <plugin>:<skill>` | `skills/<skill>/SKILL.md` of the plugin at its highest version under `<login>/plugins/cache/<marketplace>/<plugin>/<version>/` |
| `skill <skill>` | `<login>/skills/<skill>/SKILL.md` |
| `file <path>` | the file, relative to the project folder, the folder that holds `.manifestos/` |
| any other first word (a bare path, a URL, a hint), or `manifesto`, `skill`, or `file` with no reference | stops the load, naming the `file <path>` form |

The login folder is `$CLAUDE_CONFIG_DIR`, else `~/.claude`. Versions compare by number, so `1.10.0` is above `1.9.0`. `unharness` strips a text file's frontmatter, only when the line after the opening `---` starts a `key:` line, so a block of prose between two rules stays; it replaces `${CLAUDE_PLUGIN_ROOT}` with the registry's plugin folder or the skill's version folder; a user skill and a file keep the placeholder as written.

---

## Errors

Every error is one line, except the old-layout error, which holds one line per command. `unharness` prints `unharness: <message>` on stderr and exits 1. A line that opens `unharness: warning: ` is no error: `prompt --force` writes it in place of a stop and goes on. It does so for four messages alone, a session file's `<file> is stale (...)` and `<file> has no <stack> block`, and a digest's `<digest path> has no entry in <index path>; ...` and `<digest path> is stale (changed: <slug>, ...); ...`; every other row of the table that stops `prompt` stops `prompt --force` too. When `config.py --json` exits 1, or a config, parse, or resolve error otherwise stops a hook, the SessionStart hook at startup, at resume, and after `/clear`, the SessionStart hook after compaction, and SubagentStart each print the whole message on stderr, then one line on stdout in the hook's own output form, plain text for the first and `hookSpecificOutput.additionalContext` for the other two, and exit 0. The line enters the session's context:

    No manifesto bound: <the message's first line>; run unharness doctor for the fix.

UserPromptSubmit prints the message on stderr alone. A missing config is the exception: the hooks stay silent on both streams, and `config.py` exits 2 instead of 1 so they can tell it apart.

In a line, `<agent>` stands for `you` or `subagents.<key>`, and `<list>` for an agent's list of elements: `<agent>` itself, or `<agent>.stack` in the mapping form.

| Line | Cause |
|------|-------|
| `no config: tried ...` | no config file and no CLAUDE.md section |
| `<agent> must be a mapping with stack: and optional blocks:, or a list of elements` | an agent holds a scalar or a flow list such as `[a, b]` |
| `unknown key '<key>' in <agent>; stack: and blocks: are the only keys a mapping agent holds` | a mapping agent's first key other than `stack` and `blocks` |
| `no stack: in <agent>; add stack: and list its elements under it` | a mapping agent without `stack` |
| `<agent>.stack must be a list of elements` | a `stack` that holds a scalar or a mapping |
| `<agent>.blocks must map each block name to one line of text or file: <path>` | a `blocks` that holds a scalar or a list |
| `block name '<name>' in <agent>.blocks must be one word` | a block name that is empty, as `'': text` gives, or that holds whitespace |
| `block name '<name>' in <agent>.blocks is reserved; the reserved names are harness, constitution, interplay, commitments, and stack` | a reserved block name, matched exactly |
| `<agent>.blocks.<name> must be one line of text or file: <path>` | a null value, a value empty after stripping, a list, or a `file` that holds no path |
| `unknown key '<key>' in <agent>.blocks.<name>; file: is the only key a mapping block holds` | a mapping block's first key other than `file` |
| `<agent>.blocks.<name> did not resolve; tried <path>` | `unharness prompt` or doctor finds no file at a block's path; the load never reads it |
| `<agent>.blocks.<name> has no text in <path>` | `unharness prompt` or doctor finds a block file empty once its frontmatter is removed and its text stripped |
| `<agent>.blocks.<name> file <path> cannot be read: <reason>` | `unharness prompt` or doctor finds a block file that the system refuses to open or that is not UTF-8 text; `<reason>` is the system's error text, or `not UTF-8 text` |
| `subagents must be a mapping of role to list of elements` | `subagents` holds a scalar or a list |
| `element N of <list> has no name; add name: or a file source` | an element mapping without `name` and without a `file` source |
| `element X did not resolve; tried <path>` | the one path the source names does not exist; with no cached plugin the path shows the pattern `plugins/cache/*/<plugin>/*/...` |
| `element X file <path> cannot be read: <reason>` | an element's file that the system refuses to open or that is not UTF-8 text; `<reason>` is the system's error text, or `not UTF-8 text` |
| `element N of <list> has source 'S' that is none of manifesto <name>, skill <plugin>:<skill>, skill <skill>, or file <path>; write a path as file <path>` | a legacy or malformed source |
| `element N of <list> name 'X' must hold no whitespace; add name:` | a name, or a file stem used as one, that holds whitespace |
| `cannot place the line 'L'; check its indent`, `the line 'L' is indented with a tab; indent with spaces`, `key 'K' appears twice` | the YAML reader refuses a line it cannot place, a tab indent, or a repeated key |
| `old layout in <project folder>; run these there:` and then one command per line | an old path such as `.manifestos.yaml` or `.claude/digests` exists in the project folder; a `# both <old> and <new> exist; keep one and delete the other` line stands for a pair whose new path exists |
| `key 'K' holds a block scalar; block scalars are not supported; write the value on one line`, `the line 'L' holds a block scalar; ...` | a value that is `>` or `|` with an optional `-` or `+` and digit, as a mapping value or a list item, in the config or in manifesto frontmatter |
| `subagents key 'K' cannot name a folder` | a `subagents:` key that holds `/` or is `.` or `..` |
| `the stack is empty` | `unharness prompt`, `stack` with no slug, or `stamp` of a session file of `you`, and no element in `you` |
| `<file> is stale (...)`, `<file> has no <stack> block` | a session file of `unharness prompt`, the min pair under `--minified`, that is stale or holds no `<stack>` block; each names the file by its path under the project folder and ends `run /compile-commitments`, or `run /compile-commitments <key>` for `.manifestos/agents/<key>/` under `--agent` |
| `<file> is missing; run /compile-commitments`, `<file> is missing; run /compile-commitments <key>` | not an error: the detail of doctor's WARN for an absent session file; the WARN stops nothing. Doctor leaves out an absent file of the min pair unless it runs under `--minified` for that stack |
| `<source> no longer holds "<words>"` | not an error: the detail of doctor's WARN `quotes <file>`, one line for each `<quote from="<source>">` of a session file whose words the source no longer holds, line breaks aside; the source is an element or a block of the same stack by its name, or a file by its path in the project folder, and an OK line counts and names the quotes from any other |
| `<type> matches no subagents key and the config has no other:; keys: <key>, <key>` | `--agent` with a type no key matches and no `other:`; `keys: none` when the config has no subagents |
| `subagents.<key> is empty` | the matched `subagents:` key holds no element |
| `<type> matches no subagents key; using other:, the default stack` | not an error: the one line `--agent` prints on stderr when the type lands on `other:` by the last step |
| `--agent takes no slugs`, `--diff takes no slugs` | `stack --agent` or `stack --diff` with slugs |
| `pass --settings once after --` | two or more `--settings` after `--` in `launch` |
| `--settings file <path> cannot be read: <reason>`, `--settings <value> is not a JSON object` | the `--settings` you passed names an unreadable file, or holds text that is no JSON object |
| `your --settings sets <key>; the strip's value is left out` | not an error: the note `launch` prints on stderr for each key the `--settings` you passed shares with the strip |
| `--overlap requires --stack-digests` | `--overlap` without `--stack-digests` |
| `manifesto <slug> appears twice in the stack; digest modes need each once` | a digest flag on a stack that lists one manifesto twice |
| `no digest for <slug>: tried <local path> and <plugin path>; run /compile-digest <slug>` | a digest flag, and no single or stack digest covers the manifesto |
| `<digest path> has no entry in <index path>; run unharness stamp <digest path>` | a digest the flags load, and its index lacks its stem or holds an entry for other slugs |
| `<digest path> is stale (changed: <slug>, ...); run /compile-digest <slug> ...` | a manifesto changed since its digest was stamped |
| `<path> cannot be read: <reason>` | a digest or an `index.json` that a digest flag makes `prompt` read, or the `index.json` that `unharness stamp` updates, or a session file it stamps, when the system refuses to open the file, as it does for an absent session file, or it is not UTF-8 text; `<reason>` is the system's error text, or `not UTF-8 text` |
| `<index path> is not a JSON object of stems to slug hashes; fix or delete it, then run unharness stamp on each digest it covers` | a malformed `index.json` |
| `no cover without overlap; add --overlap or run /compile-digest <slug> for each of: <slugs>` | stack digests cover a manifesto that has no single digest, and every choice of them overlaps |
| `no digest at <path>`, `<name> is not named by sorted, distinct slugs joined by +` | `unharness stamp` on a path that is no session file of the config: a missing file, or a stem with unsorted or repeated slugs |
| `<path> cannot be written: <reason>` | `unharness stamp`, when the system refuses to write the new content of a session file or an `index.json`; no file is changed |

---

## YAML subset

Block mappings and lists of string scalars, indented with spaces. A list must be indented deeper than its key; a list written at its key's own indent stops the load. Whole-line and trailing `#` comments are dropped. A quoted scalar loses one pair of quotes. `~`, `null`, and an empty value are null. Flow collections, anchors, and block scalars (`>` and `|`) are not supported; a block scalar stops the load with its own error. A line the reader cannot place, such as a mis-indented list item or element field, a tab in the indent, and a repeated key, stops the load with an error that names the line or key. Manifesto frontmatter is read by the same reader.

---

## Scope keys

| Key | Meaning |
|-----|---------|
| `you:` | Orchestrator constitution. Injected as one line per element by the SessionStart hooks at startup, at resume, after `/clear`, and after compaction. |
| `subagents:` | Mapping of agent-type keys. Each key holds the agent for that agent type: a list of elements, or a mapping with `stack:` and `blocks:`. |
| `other:` (under `subagents:`) | The default stack: the key for agents matching no specific key. |

---

## Hook behavior

Every hook reads an agent's stack alone, through `config.py --json`, and ignores its blocks: a subagent that SubagentStart binds gets its binding and its stack, never its blocks. Since a malformed block still stops the load, each binding hook prints its `No manifesto bound` line until the block is fixed.

### SessionStart

Reads the config through `config.py --json` and injects a frame, which holds one line for each `you:` element in the config's order, and after it the body of `skills/manifesto-oath/SKILL.md` without its frontmatter. Compaction has a frame of its own; startup, resume, and `/clear` share one. In the injected text, `${CLAUDE_PLUGIN_ROOT}` is replaced by the manifesto folder: the one `manifesto_dir` sets, else the plugin's own.

| Element | Line |
|---------|------|
| with a purpose | `` - `<name>` governs <purpose>: <absolute path> `` |
| without a purpose | `` - `<name>`: <absolute path> `` |
| whose file does not exist | the same line, ending in `no file found; look for it by this name` in place of the path; the name is the element's reference, such as `agent-conduct:write-well`, when it has one |

The path is the file under [Source types](#source-types), and `locate` in `unharness/src/unharness/resolve.py` finds it for the hooks and for `unharness` alike. Without a `manifesto_dir`, the hooks take a registry manifesto from the plugin's own folder. A missing file stops no hook.

The frame tells the session how to take an element the user adds. For the launching of subagents, the oath names the skill `require-binding`, which maps the ways to require a subagent's binding.

The orchestrator is NOT responsible for supplying base subagent bindings — SubagentStart handles that automatically. The orchestrator MAY augment subagent bindings in the launch text.

### SubagentStart

Reads `agent_type` from stdin JSON. Matches against `subagents:` keys in `.manifestos/config.yaml` with `subagent_key` from `config.py`, which `unharness prompt --agent` calls too, so the hook and the package cannot disagree. The cascade:

1. Exact key match
2. Prefix-strip match (the part after the last `:`)
3. Suffix match (the first key in config order, `other` excepted, that `agent_type` ends with)
4. `other:`, the default stack; an empty `agent_type` goes straight here
5. No key: the type matches none and the config has no `other:`

For a key that holds elements, injects the subagent's frame with one line per element, and the oath after it, as SessionStart does. The text carries each element's name, purpose, and path, never its content: the subagent reads each element itself. The launch text may add an element, leave one out, or say where the binding report goes; it carries the source of each element the config omits.

For a type that matches no key, and for a key that holds no elements, injects a frame alone, which points to the launch text for elements and gives the absolute path of the oath's `SKILL.md` in place of the oath.

### UserPromptSubmit

Fires on every user message. Looks up the file `<manifesto_dir>/manifestos/<reference>.md` for each `you:` element with no source or a `manifesto` source, the reference being the element's name when no source is given, and prints that file's frontmatter tagline; any other element, and a file with no tagline, prints bare. Injects the taglines as a brief drift-prevention reminder into the hook output.

Output accumulates in conversation history (platform behavior) — this is intentional. Each injection reinforces the active constitution without a new binding.

### Standing down under unharness

When `UNHARNESS` is set and not `0`, both SessionStart hooks and UserPromptSubmit each print nothing and exit 0, because the compiled system prompt already carries the binding. They stand down even when, given no PROMPT and a terminal on stdin, `launch` passes an empty prompt that carries no binding. SubagentStart runs as in a plain session, since a subagent's prompt is not the compiled prompt.

### Launch switches

`unharness launch` passes the switches that `plugin/unharness/src/unharness/switches.json` records. The strip table in the Unharness section of [`README.md`](README.md) lists each one and says whether a Claude Code docs page names it; a release may drop an undocumented switch. `launch` picks the entries verified at one registry version, chosen from the launcher's version or from `--claude-version X.Y.Z`; the Unharness section of [`README.md`](README.md) states the rule and its fallbacks.

### Template architecture

The frames live in `hooks/templates/parts/`:

| File | Used by |
|------|---------|
| `frame-session.txt` | SessionStart at startup, at resume, and after `/clear` |
| `frame-compact.txt` | SessionStart after compaction |
| `frame-subagent.txt` | SubagentStart, for a key that holds elements |
| `frame-unmatched.txt` | SubagentStart, for a type that matches no key or whose key holds no elements |

`hooks/binding_text.py`, which all three binding hooks call, writes the element lines into the frame and puts the oath after it.

---

## Bundled manifestos

The plugin carries `manifestos/` and `digests/` in its own folder. Every hook reads `${CLAUDE_PLUGIN_ROOT}/manifestos` (or the `manifesto_dir` override) directly; no hook clones, pulls, or touches the network.

---

## Parsing rules

1. Root is a list → treat as `you:` section; no subagent bindings.
2. Root is a mapping → read `you:`, `subagents:`, and `manifesto_dir:`.
3. Agent, `you:` or a key under `subagents:`, that holds a mapping → its stack from `stack:` and its blocks from `blocks:`, in declaration order; a null agent → an empty stack with no blocks.
4. String node in any list → `{name: <string>}`.
5. Mapping node in any list → `{name:, purpose:, source_type:, reference:}`, the source split into its type and reference; a file source supplies the name when `name` is absent.
6. Null node → dropped.
