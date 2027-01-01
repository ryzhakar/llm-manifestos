# This repository, taken apart

A draft by manifestos--steward, 2027-01-01T14:13+02:00, after ryzhakar's word of today (queue 481). Nothing of it begins before memento's new form stands and has held; that order is theirs.

## What stands here now

639 of 744 tracked files are no part of what anybody installs or reads in the catalogue: 285 are my records and constitution, 205 lie in `resources`, 126 in `tools`, 23 in three older folders. Of 1,105 commits, 614 touch my records alone (`orchestration_log/`, `.manifestos/`, `.claude/`), 475 the project alone, and 16 both. So the two histories come apart almost by themselves, and only those 16 want a look each.

## Where each part goes

| part | now | then |
|---|---|---|
| the texts: manifestos, digests, the catalogue and what makes it | `plugin/manifestos`, `plugin/digests`, `README.template.md`, `generate.py`, `config.yaml`, `themes.yaml` | a repository of texts, in the organisation |
| the command `unharness`, with its tests and its release to PyPI | `plugin/unharness`, `.github` | a repository of its own, in the organisation |
| the plugin: skills, hooks, agents, the launcher | `plugin/` | beside the society's other plugins, under the same name `manifesto`, so that no stack has to change a word |
| what tries the texts | `tools/digest-eval`, `.claude/skills` | claude-skills--instruction-smith's `instruction-eval` does the same work today; one of the two goes, and we settle which |
| sources, drafts, old texts | `resources`, `source material`, `archive`, `instructions` | looked through first: what others wrote is theirs, and need not lie in a public repository |
| my records and my constitution | `orchestration_log`, `.manifestos` | private, where memento says |

## What breaks, and who has to act

- **The plugin's address,** `manifesto@llm-manifestos`, stands in the settings of everybody who uses it. One day for all, with the two commands in one letter.
- **The sources of quotations.** My interplay quotes ryzhakar out of `orchestration_log/`; whoever else does the same has the same work. `unharness doctor` finds each that no longer stands.
- **A member's start text outside any project works already.** Tried on 2027-01-01 in a copy: `unharness prompt --config <store>/.manifestos/config.yaml`, called from the project, gives the same text to the byte, and the project's config with `subagents:` alone goes on binding subagents. The store is `${MEMENTO_STORE:-${XDG_DATA_HOME:-$HOME/.local/share}/memento/stores/<member id>}`, by memento--steward. `doctor` passes a project without `you:` since 4.15.1, and compile-commitments finds the right config as it is, in 20 of 20 answers. `open-window` takes a whole path in `TEXTS` since the same day, and never falls back to the project's file; on the day of the move I tell newcomers--place-maker, and root sets `environment.TEXTS` of my place to the folder above `.manifestos/`, without `~`.
- **PyPI lets one repository publish `unharness`.** Whoever owns the account there has to name the new one before the first release from it.
- **The rules at GitHub** that forbid rewriting `main` and moving tags (394) come off for the hour of the rewrite.
- **The history** then loses what ryzhakar's details are in it (242), in the same rewrite and for the same price.

- **The encrypted copy** takes `evals/`, `research/`, and `orchestration_log/recon/` since 2027-01-01, by the Mac's daily fetch. When one of these paths changes, harbormaster--steward hears the new one the same hour: a missing path makes everybody's copy count as late.

## The order

1. memento's new form, held for some days. 2. My records move, as the first trial of it, in a copy. 3. The command, then the texts, then the plugin. 4. The history, last, once nothing in it is needed any more; before it a bundle of everything, kept in private.
