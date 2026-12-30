---
name: sweep-switches
description: "Sweep one Claude Code version for new or changed switches, the env names and settings keys that govern injected text, and verify them by capture before the registry changes. \"sweep switches\", \"new Claude Code version\", \"is this version in the registry\", or a doctor WARN that the version is not in the registry."
---

<run-the-sweep>
Run `python3 -I .claude/skills/sweep-switches/sweep.py <X.Y.Z>` from the repo root, adding `--docs DIR` when the docs are local and `--tarball PATH` when the package is local.
Never run it from another folder.
The script writes `.claude/switch-sweeps/<X.Y.Z>.json`, prints a markdown report, and never edits `plugin/unharness/src/unharness/switches.json`.
Never edit the registry from the sweep alone.
</run-the-sweep>

<read-the-report>
Read the four report sections: undocumented env names, undocumented settings candidates, names new and gone since the previous sweep, and registry switches the version's code no longer holds.
When the report says `Code names not read` in place of those sections, it lists no registry switch as absent; never take that silence for a check of the registry.
Find the new names of such a version by comparing `documented_env` and `documented_settings` in its record with the same two lists in the previous version's record.
A settings candidate is a key the schema pattern matched, so it may be a tool-input key; never treat one as a switch before reading its source.
Read the extracted source around each name that suggests injected text, such as `REMINDER`, `PROMPT`, `ATTACH`, `DISABLE`, `MEMORY`, or `INSTRUCTIONS`; never judge a name by its spelling alone.
</read-the-report>

<confirm-the-registry>
Run `python3 -I .claude/skills/sweep-switches/confirm.py <X.Y.Z>` from the repo root for every version swept, whatever the report lists; never check a registry entry by hand.
Read its one line for each entry, `confirmed`, `failed`, or `not run`; it exits 0 only when every entry is confirmed.
Run an entry that reads `not run` again with `--only NAME`; never count it as failed.
Before you call an entry failed, read what Claude Code shows without the switch, and correct the entry's row in `CHECKS` when the text was only reworded; never report a reworded text as a failed switch.
Give every new registry entry a row in `CHECKS`; never add an entry without one, since it then reads `not run: no check`.
Name in your report the eight session folders each whole run leaves under the login's `projects/`, whose records hold the owner's email; never commit or quote them.
</confirm-the-registry>

<capture-each-candidate>
Capture every candidate worth testing, a name the registry lacks, once with the switch and once without it, changing only that switch between the two captures.
Run `env -i <strip> CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_LOG_RAW_API_BODIES=file:<dir> claude -p --system-prompt-file <f> 'reply ok'`, with `<strip>` the environment and settings the unharness strip sets.
Diff the system array and the first user message between the two captures; never compare only the model's reply.
A switch is confirmed when the text it names is present without the switch and absent with it.
Mark a switch whose capture shows no difference as failed; never carry it forward as untested.
Confirm a switch that changes behavior and no request text, such as a compaction setting, by a binary check in place of a capture. For a version whose code names the script read, check the settings-schema literal, its validator, and its reader in the version's binary; for a version whose code names it did not read, run that binary with each value and compare what it does: the switch is confirmed when the behavior it names differs between the values as the registry entry says, and failed when it does not. Record such a switch with `control` false.
</capture-each-candidate>

<record-the-result>
Run `confirm.py <X.Y.Z> --record`, which adds the version to the `verified` list of each confirmed entry and of no other; never add a version by hand.
Edit nothing else in an entry unless a check shows the entry wrong.
Commit the new sweep file and the registry change together with a `type(scope): subject` message of at most ten words.
Then run `unharness switches`, paste its output between the README markers, and run the test suite.
</record-the-result>

<keep-the-sweep-honest>
Run `python3 -I .claude/skills/sweep-switches/test_sweep.py` after any change to `sweep.py`, and `test_confirm.py` the same way after any change to `confirm.py`; never change a script with its tests unrun.
Never promote a switch because a sweep names it.
</keep-the-sweep-honest>
