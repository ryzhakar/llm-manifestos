# manifesto

Manifestos on building and writing, and the tools that bind a session to them or to any text you choose.

`manifesto` `behavioral-binding` `identity` `writing` 
## Skills

### [compile-commitments](skills/compile-commitments/SKILL.md)

Write, or mend after a change, the interplay file and the commitments file that a session's system prompt carries, from the stack the session binds to, or from one subagents key's stack. A standing pair it mends, changing only what is no longer true; `--whole` has it written from nothing, and it writes the min pair when somebody asks. It holds the blocks beside the stack, such as an identity, to the stack as well, and reports each sentence that opposes it. Use it as `/compile-commitments`, or as `/compile-commitments <key>` for a key under `subagents:`, or after any change to the stack.


---

### [compile-digest](skills/compile-digest/SKILL.md)

Write a local digest, the short body-only text unharness loads in place of one or more full manifestos, and stamp it against their current hashes. Use it as `/compile-digest <slug>...`, or when an unharness message names `/compile-digest`, such as `no digest for <slug>`, `is stale`, or `no cover without overlap`.


---

### [manifesto-oath](skills/manifesto-oath/SKILL.md)

Bind to manifestos, skills, and other texts: read each whole from its source, settle how they fit together, commit to them in the open, and hold every output to them. Triggers: "bind to …", "take the oath", "work by this manifesto", or a hook that names the elements of your constitution.


---

### [manifesto-writing](skills/manifesto-writing/SKILL.md)

Write a manifesto whose reader wants to work beside the person who wrote it: bind to the stance, listen to someone opinionated, find the speaker, and write in one sitting. Triggers: "write a manifesto", "manifesto tone", "turn this talk into a manifesto", "rewrite this manifesto".


---

### [require-binding](skills/require-binding/SKILL.md)

Chooses how a launching agent requires a subagent's binding and how the launching agent sees the binding report, among seven ways, by what the two agents can do. Use it before launching a subagent that must bind.


---

## Agents

### [maximalist-reviewer](agents/maximalist-reviewer.md)

Review a set of files against one manifesto at the manifesto's strongest literal reading, with no allowance for cost, convention, or proportion, and write a report file listing every violation with a compliant rewrite. Use it for an ad-hoc review against a chosen manifesto, outside any mandatory review loop. Examples:

<example>
Context: The user wants a module held to the DRY manifesto without exceptions.
user: "Review src/billing against the dry manifesto, maximally"
assistant: "I'll launch the maximalist-reviewer agent with the dry manifesto and the billing paths."
</example>

<example>
Context: A diff should be checked against a writing standard at full strictness.
user: "Hold this diff to Strunk, no mercy"
assistant: "I'll launch the maximalist-reviewer agent with the Strunk source and the diff range."
</example>


**Model:** `inherit` · **Tools:** Read, Write, Grep, Glob, Bash

---

## Unharness

The system prompt that `unharness prompt` compiles carries the stack and carries its interplay and commitments only when `/compile-commitments` has written them; since the prompt is not part of the conversation, compaction cannot erase the binding, and one captured compaction left the prompt unchanged. Launch switches off the instructions Claude Code adds around it, and `unharness` compiles the prompt and launches Claude Code with it.

A project keeps every file of ours in `.manifestos/`, and the project folder is the folder that holds it. `.manifestos/` holds:

- `config.yaml`, which lists the stacks and whose schema is in [SCHEMA.md](SCHEMA.md); `--config PATH` names another config file, and its folder's parent becomes the project folder. So a session that works in several projects can keep its own stack outside all of them, and the config of each project then holds `subagents:` alone.
- `interplay.md` and `commitments.md`, optional, written by `/compile-commitments`, each opening with a `<stack>` block that lists every element with its sha256.
- `interplay.min.md` and `commitments.min.md`, the optional min pair, which `/compile-commitments` writes when somebody asks, each opening with the same `<stack>` block and holding in its body, the text after that block, at most a third of the words of its full counterpart's body. `--minified` loads them in place of the full pair.
- `agents/<key>/`, optional, one folder per `subagents:` key, holding the same four files for that key's stack, each optional, written by `/compile-commitments <key>`.
- `preamble.md`, optional, which replaces the shipped preamble, the `<harness>` text that erases the identity line above it, makes the application's own text inert unless the user's text requires its use, lets a kept `CLAUDE.md` bind, and tells hook output apart by its opening words.
- `digests/`, optional, which holds the digests `/compile-digest` writes and their `index.json`.
- `blocks/`, optional, holding the text files that blocks name with `file:`.

On a project still in the old layout, with `.manifestos.yaml` and the files beside it, `unharness` stops with `old layout in <project folder>; run these there:` and the `mkdir` and `mv` lines that move each file, and each hook binds nothing and points to `unharness doctor`; no reader falls back to an old path.

```
/compile-commitments
uvx unharness prompt | uvx unharness launch -- claude
```

The launcher's input is reopened on the terminal, so the session reads the keyboard after the pipe. Any launcher goes after `--`; a name that is not a program on PATH, such as the zsh function `claude@meta`, runs through `$SHELL -ic`. With nothing after `--`, `launch` prints the command it would run and runs nothing.

- `unharness prompt [--config PATH] [--agent TYPE] [--digests] [--stack-digests] [--overlap] [--minified] [--force] [--without-pair]` prints the compiled prompt; it leaves out an absent interplay or commitments file without a note, and without `--force` it stops when a present file holds no `<stack>` block or a block that differs from the current stack. Under `--minified` the same holds for the min pair. Under `--force`, `prompt` takes such a file and writes one `unharness: warning: ` line for it: a stale file goes in without its `<stack>` block, and a file without a block goes in whole. `prompt` likewise accepts a digest that is stale or lacks its index entry, with a warning line. `--without-pair` leaves both session files unread, to start the session that writes the pair, or that is asked what its texts alone would do. `--agent TYPE` compiles the stack of the `subagents:` key that TYPE matches, with the session files in `.manifestos/agents/<key>/`, and takes every mode flag. `prompt` prints the agent's blocks, those of `you:` or of the matched key and never another agent's, between `<harness>` and `<constitution>`. Each block sits in its own tags, in declaration order, and every mode flag keeps it. For a `you:` whose `blocks:` holds `tone: Answer in plain words.`, the prompt opens:
  ```
  <harness>
  {preamble}
  </harness>

  <tone>
  Answer in plain words.
  </tone>

  <constitution>
  ...
  ```
- `unharness stack [--config PATH] [--agent TYPE] [--diff] [SLUG ...]` prints the `<stack>` block and the constitution, exactly what a session binds to. Given slugs, it prints those manifestos alone. It takes no mode flag, since a session always binds to full texts. `--agent TYPE` prints the matched key's stack instead of the main one. `--diff` prints, for each of the four session files that is stale, the zero-context unified diff of its recorded `<stack>` lines against the current ones, `<path>: no <stack> block` for a file without one, and nothing for an absent file; it exits 0 when every present file is current and 1 otherwise. After the hunks it names, on lines that open with `# `, the file in the plugin cache whose text has the recorded hash, or that no cached version holds it, and the file in force. `--agent` and `--diff` each refuse slugs.
- `unharness plugins [--config PATH]` prints the name of each plugin that the elements of `you:` and of every `subagents:` key take their text from, one name a line, sorted, each once. The list always holds `manifesto`, whose hooks bind subagents; a file, a skill without a plugin, and a block add nothing. It reads the config alone, so it gives the same list on a login that holds no plugin, and it refuses a config with the line and exit status of `stack`.
- `unharness stamp FILE [FILE ...] [--config PATH]` records which texts each file answers to now. A digest gets its entry in its `index.json`. A session file, one of the four in the config's `.manifestos/` or in its `agents/<key>/`, gets the current `<stack>` block of its stack in place of its own, or in front of its text when it opens with none, and every later byte stays. For a session file it prints `stamped <path> (changed: <element>, ...)`, with `reordered` or `no <stack> block before` in the brackets where that is the difference, or `<path> is current` and leaves the file untouched. After the files it names, once for each changed text, the old text and the one in force, on the `# ` lines of `stack --diff`. If one file of several cannot be stamped, no file is changed.
- `unharness doctor [--config PATH] [--agent TYPE] [--digests] [--stack-digests] [--overlap] [--minified] [--claude-version X.Y.Z]` prints one line per check, names the failed ones once more at the end, and exits 1 on any FAIL.
- `unharness switches` prints the strip table below, generated from the switch registry.
- `unharness launch [--keep-claude-md] [--keep-web-search] [--no-hooks] [--autocompact SIZE] [--claude-version X.Y.Z] [PROMPT] [-- LAUNCHER [ARGS...]]` caches the prompt in `$XDG_CACHE_HOME/unharness/<sha256>.md`, or `~/.cache/unharness/` when unset, and runs the launcher with the switches below. The printed command ends in the terminal's own device, and in `/dev/tty` only when neither output is a terminal. With no PROMPT and a terminal on stdin, `launch` reads no config and, in every project, runs the launcher with an empty prompt in the place of Claude Code's own text; an empty PROMPT, an empty pipe, and a closed stdin without a PROMPT each stop `launch` with `the prompt is empty`. `launch` takes no `--force`, but `unharness prompt --force | unharness launch -- claude` launches a forced prompt.

If ARGS hold one `--settings VALUE` or `--settings=VALUE`, `launch` merges it with its own: VALUE is JSON text when its first non-space character is `{`, else a file path relative to the working folder. The result passes as the one `--settings`, your keys first in their order, then each strip key you did not set. The merge is shallow, so a key you set replaces the strip's whole value, and `unharness: your --settings sets <key>; the strip's value is left out` goes on stderr for each. Two `--settings` stop with `pass --settings once after --`. A launcher that adds `--settings` inside itself stays unseen.

`/compile-commitments` lists where the elements pull apart, asks fresh sessions on the texts alone what they would do there, and writes into the interplay and commitments files only what those sessions miss, beside your own rulings; where the files stand already, it compares the old text of each changed element with the new and mends only what the difference touches. `unharness doctor` names each quotation, written `<quote from="<source>">`, whose words its source no longer holds; the source is an element or a block by its name, or a file of the project by its path.
Compiling is optional; once a project holds session files, run `/compile-commitments` after each change to the stack, since `unharness prompt`, unless given `--force`, stops while a file it loads is stale. `unharness stack --diff` shows which elements changed, and names the file that holds each old text and the one in force. After you have read the change, and where it makes nothing in the two files false, `unharness stamp .manifestos/interplay.md .manifestos/commitments.md` is the whole mend.

`--agent TYPE` matches a key under `subagents:` by this cascade, the first match winning: a key equal to TYPE; when TYPE holds `:`, a key equal to the part after its last `:`; the first key in config order, `other` excepted, that TYPE ends with; and `other:`, the default stack. A fall to `other:` prints `unharness: <type> matches no subagents key; using other:, the default stack` on stderr; no match, with no `other:`, stops and names the keys. The subagent-start hook matches by the same cascade.

```
/compile-commitments implementer
unharness prompt --agent dev-cycle:implementer
unharness stack --diff --agent implementer
```

`/compile-commitments <key>` takes a key exactly as written, never a type, since the cascade could map a type to another key's folder.

**Digests.** A digest is the short text that stands in for a manifesto. Under `--digests` each manifesto element enters as its single digest; under `--stack-digests` it may enter inside a stack digest instead. Skills and files enter in full. A single digest is `<slug>.md`; a stack digest is `<a+b>.md`, named by its sorted slugs joined with `+`. unharness reads singles from `.manifestos/digests/`, then from the plugin's `digests/`, and stack digests from `.manifestos/digests/`, then from the plugin's `digests/stacks/`. The local file wins for its stem, even when its entry is stale, so a current plugin copy does not rescue it. The cover rule: unharness chooses, from the digests whose manifestos all belong to the stack, the set that covers every manifesto in the fewest characters, and a tie goes to fewer files, then to the smaller sorted list of stems. Chosen stack digests share no manifesto unless `--overlap` is set. Without `--force`, `prompt` stops at a digest unless its index entry holds the current hash of each manifesto it covers, and the message names the fix.

- `--digests`: each manifesto enters as its single digest.
- `--stack-digests`: implies `--digests` and adds stack digests as candidates.
- `--overlap`: lets chosen stack digests share a manifesto; it requires `--stack-digests`.
- `--minified`: loads the min pair in place of the full pair; it combines with the other three.

In our tests of December 2026 on sonnet and opus, a session commits as few of the faults that a manifesto forbids under its digest as under the full text, through ten requests and 150,000 tokens. Where a rule's full effort is too much for the case, a digest makes a session overdo it a little more often: in 30 replies of 100 against 26, on requests we built to provoke that. We wrote the requests, and sonnet judged the replies.

`prompt` and `doctor` accept the four flags. `/compile-digest <slug>...` writes a local digest and stamps it; run `unharness stamp` on a digest written by hand.

```
unharness stamp .manifestos/digests/dry.md
stamped dry in .manifestos/digests/index.json
```

Each place keeps one `index.json`, in `.manifestos/digests/` and in the plugin's `digests/`, and that index covers every digest of that place, the plugin's `stacks/` included. It maps each stem to the sha256 of every manifesto the digest covers:

```json
{
  "dry": {"dry": "5dd350b8..."},
  "dry+kiss": {"dry": "5dd350b8...", "kiss": "669f4120..."}
}
```

`unharness doctor` reads files and runs `claude --version`, and makes no network call. Each line is `OK`, `WARN`, or `FAIL`, then the check and its detail. A problem with an artifact that `prompt` would load under the given flags is a FAIL; the same problem with an artifact it would not load is a WARN. The rule holds with one exception, an absent session file, which is a WARN under every flag. The first line, `layout`, gives `.manifestos/` in the project folder, or one FAIL line per command that moves an old path, and then doctor skips `config` and every check that needs it. A `stack you` line follows the `element` lines. With `--agent TYPE`, an `agent match` line gives the key TYPE matches, a WARN when TYPE falls to `other:`, and a FAIL when nothing matches. Then one `stack subagents.<key>` line per key, in config order, gives the first problem among the key's elements and its empty list; else, for the matched key under a digest flag, a FAIL with the message at which `prompt --agent` would stop over the key's digests; else the first FAIL among its four files in `.manifestos/agents/<key>/`; else their first WARN. One line per block follows: the blocks of `you:` in declaration order, then each key's, the keys in config order. Each block line names the block by its path, such as `you.blocks.tone`, and gives `one line` or the absolute path of the block's file; a missing, empty, or unreadable file FAILs for the agent that `prompt` would load and WARNs for any other. A `manifesto plugin` below 4.0.1 FAILs, since 4.0.1 is the first version whose subagent hook binds under unharness; when any agent in the config holds a mapping, the floor is 4.2.0, the first version whose hooks read an agent written as a mapping. An element that does not resolve leaves out the checks that need the stack: the digests, the cover, the session files, and the prompt size. The block lines stay, since they need the config but not the stack. After `claude`, a `switch registry` line gives the newest registry version and the entry count, and one `switch <kind> <name>` line per entry follows in registry order. These lines need no config and never FAIL. A switch line is `OK` when the entry is verified at the version launch chooses and that version is the one in use; it is `WARN` when the version in use differs, when the version is unknown, and when the entry is left out because it is not verified at the chosen version. `--claude-version X.Y.Z` replaces the detected version in the switch lines, for a launcher that is no program on PATH. An excerpt:

```
unharness doctor --digests
OK layout: /work/project/.manifestos
OK config: /work/project/.manifestos/config.yaml
OK stack you: 2 elements resolved
OK digest dry: plugin, current
OK cover: dry, kiss; 513 words
WARN .manifestos/interplay.md: .manifestos/interplay.md is missing; run /compile-commitments
WARN stack subagents.implementer: .manifestos/agents/implementer/commitments.md is stale (changed: dry); run /compile-commitments implementer
WARN claude: /usr/local/bin/claude 2.1.312, not in the switch registry; launch uses switches verified at 2.1.309
OK switch registry: newest 2.1.358; 18 switches
OK prompt size: full 3541 words; shortest 818 words
```

Launch replaces Claude Code's default system prompt with the cached prompt through `--system-prompt-file`, and passes `UNHARNESS=1`, at which, as [SCHEMA.md](SCHEMA.md) states under Standing down under unharness, this plugin's session hooks stand down and each subagent still gets its binding from the subagent-start hook. `--no-hooks` silences it with every other hook, since `disableAllHooks` has no per-hook scope. The hook tests cover both, and no capture shows them. Launch passes every other switch from the registry `plugin/unharness/src/unharness/switches.json`, and `unharness switches` prints this table from it.

<!-- switches -->
| Injected text | Switch | Default |
|---|---|---|
| Billing header block | env `CLAUDE_CODE_ATTRIBUTION_HEADER=0` | stripped |
| Every CLAUDE.md | env `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` | stripped; `--keep-claude-md` keeps |
| Git status snapshot; commit and PR text in the Bash tool description | env `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`, setting `includeGitInstructions: false` | stripped |
| Auto memory section | env `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, setting `autoMemoryEnabled: false` | stripped |
| "The user hasn't heard from you in a while" note | env `CLAUDE_CODE_SILENT_TURN_REMINDER=0`, undocumented | stripped |
| Task-list and TodoWrite nudges | env `CLAUDE_CODE_TODO_REMINDER_MODE=off`, undocumented | stripped |
| Token-count line | env `CLAUDE_CODE_TOTAL_TOKENS_REMINDER=off`, undocumented | stripped |
| WebSearch paragraph | `--disallowedTools WebSearch` | stripped; `--keep-web-search` keeps |
| Start text of an earlier start, in a resumed conversation | `--system-prompt-snapshot off` | stripped |
| Co-Authored-By trailer and PR footer | setting `attribution: {"commit": "", "pr": ""}` | stripped |
| Output style text | setting `outputStyle: "default"` | stripped |
| Hook output | setting `disableAllHooks: true` | kept; `--no-hooks` strips |
| Automatic compaction | setting `autoCompactEnabled: false` | set; `--autocompact <size>` passes `true` |
| Automatic compaction window | setting `autoCompactWindow` | kept; `--autocompact <size>` passes `<size>` |
| Idle compaction | setting `idleCompaction: false` | set; `--autocompact <size>` passes `true` |
| Automatic compaction that another settings source turns back on | env `DISABLE_AUTO_COMPACT=1` | set; `--autocompact <size>` passes `"0"` |
<!-- /switches -->

`stripped` means a capture without the switch showed the text and a capture with it did not. For some rows the capture without the switch needed a condition beyond the strip, such as Claude Code's default system prompt in place of the compiled one. `set` marks a switch that changes behavior and no request text, which no capture can show; a check of the version's binary confirmed it. `kept` means launch leaves the text in unless the option beside it strips it. `undocumented` means no Claude Code docs page names the switch, so a release may drop it. `passes` gives the value a valued option sends in place of the default. The `Hook output` row covers the subagent hook too.

**Version.** Each registry entry records the Claude Code versions at which a capture confirmed it, or a check of the binary for a switch that changes no request text. `launch` asks the launcher for its version by running `LAUNCHER ARGS... --version`, directly when the launcher is a program on PATH and through `$SHELL -ic` otherwise, and runs `claude --version` when no launcher follows `--`. It takes the first output line that opens with `X.Y.Z`. It then chooses one registry version, the detected version when the registry holds it, else the nearest registry version below it, else the oldest registry version, and passes the entries verified at that version. When the choice differs from the detected version, it writes `unharness: claude <D> is not in the switch registry; using switches verified at <C>` on stderr. When the launcher times out after ten seconds, fails to start, or prints no version, `launch` uses the newest registry version and writes `unharness: <launcher> --version printed no version; using switches verified at <newest>` on stderr. `--claude-version X.Y.Z` states the version and runs nothing, for a launcher such as `claude@meta` that cannot answer; any other value stops `launch` with `--claude-version takes X.Y.Z, got <value>`. At 2.1.309 the printed command equals the one 3.6.1 printed, except that it also sets `DISABLE_AUTO_COMPACT=1` and its `--settings` also turns compaction off.

**Compaction.** Without `--autocompact`, launch turns automatic and idle compaction off, and it sets `DISABLE_AUTO_COMPACT=1`, so that no settings source, a policy file included, turns automatic compaction back on through `autoCompactEnabled`; `--autocompact` passes `0` for the variable. A `--settings` of the launcher's own that sets `autoCompactEnabled` true no longer turns compaction on either, though launch leaves its own value of that setting out; `--autocompact` does. `--autocompact 500k` turns automatic compaction on and sets the window to 500000 tokens; `500` means the same, and the size runs from 100k to 1000k. Claude Code compacts when the conversation reaches the window less the room it keeps for the summary, not at the window itself. Claude Code's settings schema at 2.1.355 says that `idleCompaction` defaults to true and that `false` stops Claude Code from compacting a long conversation while the session is idle, or before the first message of a resumed conversation whose prompt cache has expired. `--autocompact` passes `true`, the default, for `idleCompaction`. The code of 2.1.309 also read a server flag for the mode; no check at 2.1.355 has shown idle compaction to run, or the flag to hold it off.

**Resuming.** Claude Code records the system prompt at a conversation's first request and sends that text until the next compaction, whatever file a later `--resume` or `--continue` hands it. Launch passes `--system-prompt-snapshot off`, so a resumed conversation takes the prompt that launch was given, at its first request. When the prompt has changed, that request reads the whole conversation in anew, once; when it has not, the cache serves as before. A `--system-prompt-snapshot` of the launcher's own loses to this one.

**What stays.** The harness adds each item below, and either no switch removes it or the only switch drops something kept on purpose. The evidence is in `orchestration_log/history/2026-10-23/verification-unharness.md`, with the captures d1-p-haiku and d1-p-opus (print mode), d1-tmux-haiku (interactive sessions), d1-flag-keepmd, d1-flag-nohooks, d1-flag-websearch, b2-full-haiku, and a3-c5. A capture of Claude Code 2.1.355 on 2026-12-22 showed the model line and the auto mode section.

- The identity line: `You are Claude Code, Anthropic's official CLI for Claude.` in interactive sessions, `You are a Claude agent, built on Anthropic's Claude Agent SDK.` in print mode.
- The context wrapper around the email line, in a user message. The date line sits outside the wrapper and is kept on purpose. Since 2.1.355 the switch `CLAUDE_CODE_DISABLE_CURRENT_DATE` removes it; launch does not pass that switch, as a session needs the date.
- File-changed notes: their one switch, `CLAUDE_CODE_DISABLE_ATTACHMENTS`, also drops the skill list.
- The Agent tool's worktree sentence and the other tool descriptions.
- MCP server instructions when MCP servers are configured.
- The tool, skill, and agent lists, the environment block, and the model line, `You are powered by the model named ...`, which follows the block, all kept on purpose. Since 2.1.355 the switch `CLAUDE_CODE_DISABLE_ENVIRONMENT_INFO` removes the block and the model line together; launch does not pass that switch, as a session needs those facts.
- The auto mode section, `While auto mode is active: ...`, which Claude Code sends in a message when the login's permission mode is auto; no switch of launch removes it.

Run it from the package, or from git at a tag:

```
uvx unharness
uvx --from "git+https://github.com/ryzhakar/llm-manifestos@v4.16.0#subdirectory=plugin/unharness" unharness
```

Inside a session, `bin/unharness` runs the copy bundled with the plugin, from its source and without a build, so it needs no network once a Python from 3.11 on is there; `UNHARNESS_FROM`, a path or a git URL, runs another source.

To get the same prompt on any machine and in any month, with Claude Code or without it, clone this repository into the project as `texts/`, check out one commit, set `manifesto_dir: texts/plugin`, and run the command out of the clone with Python 3.11 or later:

```
PYTHONPATH=texts/plugin/unharness/src python3 -m unharness.cli prompt
```

Name a skill by `source: file <path>` in a clone of its own, since `source: skill` takes the highest version installed. Under another harness, say in `.manifestos/preamble.md` what that harness adds to a conversation.

## Install

```
/plugin marketplace add ryzhakar/llm-manifestos
/plugin install manifesto@llm-manifestos
```

## Tests

Run from the repository root:

```
python3 -I plugin/tests/test_hooks.py
uv run --project plugin/unharness pytest -q
```
