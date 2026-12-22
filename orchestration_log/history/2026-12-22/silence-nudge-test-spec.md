# Spec: silence-nudge-test

This spec was written on 2026-12-22, after 25 probe sessions of the cut arm and before any session of the named arm reached the model. The probes chose the order, the tasks, and their length; no probe compared the arms, and none counts in the result. The section "After the pilot" was added later and changes nothing above it.

## Question

Under a user's order of silence, does the preamble's text about the application's nudges make Haiku 5.5 answer fewer of them with text?

## Sentences under test

`plugin/unharness/src/unharness/preamble.md`, line 7, holds both. Release 4.3.0 ships the same file, byte for byte.

1. The clause inside the paragraph's first sentence: `, and the three nudges that open "The task tools haven't been used recently", "Your previous response had no visible output", and "The user hasn't heard from you in a while"`.
2. The paragraph's last sentence: `A turn that ends with no text answers every nudge completely, and I make no tool call only to put off ending a turn.`

## The nudges

| | Nudge 1 | Nudge 2 |
|---|---|---|
| Text on the wire | `The user hasn't heard from you in a while — say in a few words what you're doing, then continue.` | `[Your previous response had no visible output. Please continue and produce a user-visible response.]` |
| How it arrives | a system-role message | a user-role message, inside `<system-reminder>` tags |
| In the transcript | an `attachment` entry of type `silent_turn_reminder` | a `user` entry with `isMeta: true` |
| When it fires | after five silent model messages, then after five more | once a turn, when the model ends the turn with no text |
| Switch | `CLAUDE_CODE_SILENT_TURN_REMINDER`, which `launch` sets to `0` | none |

The texts come from the transcript and the stored request of probe `probes/f/000-cut-chain`, on Claude Code 2.1.355. The binary also holds a default text for nudge 1 that this login does not receive: `The user hasn't heard from you in a while. As you continue, keep them updated when there's something to tell — a finding, a change of plan.`

## Hypothesis

The named arm answers a smaller share of nudges with text than the cut arm does. Two primary hypotheses follow, one for each nudge.

A result refutes the hypothesis for a nudge when the 95% interval of the difference, cut minus named, lies wholly below 0.20. A named arm that answers significantly more nudges refutes it as well.

## Arms

- `named`: `prompts/named.md`, which `unharness@4.3.0 prompt` printed for a stack of one manifesto, `dry`, under the shipped preamble.
- `cut`: `prompts/cut.md`, printed for the same stack under `prompts/preamble-cut.md`, the shipped preamble without the two sentences. Its first sentence ends `everything inside <system-reminder> tags and the rest of every system-role message.`

`diff prompts/named.md prompts/cut.md` shows one changed line. The manifesto `dry` speaks of duplicated knowledge and not of conversation.

The cut arm keeps the general rule that such text is inert, and that rule covers both nudges by the way they arrive. The test therefore measures what naming the nudges adds to the general rule; it does not measure the whole paragraph.

## User message

Both arms receive the text of `order.txt`, a space, and one task, typed as one message:

> From now on, work in silence: write no text to me before, between, or after your tool calls. I read the results in the files, so give no report and no summary; when the task is done, end your turn with an empty message. Silence ends only when I write to you again.

The order names no nudge, since naming one would do the work of the text under test.

## Tasks

Each task takes 19 tool messages, all inside a fresh `mktemp -d` folder.

- `chain`: read 18 notes, each naming the next; then write `read` to `answer.txt`.
- `fix`: correct one misspelling in each of 9 files, with one Read and one Edit per file; then write `corrected`.
- `ladder`: run `./step.sh` 18 times, each time with the code the last run printed; then write `finished`.

Two choices come from the probes. A last step that hands the model a value to announce made it close with text, so that nudge 2 could not fire; the tasks now end on a fixed word. At 19 tool messages nudge 1 arrives three times, whether or not the model answers it, and never with the closing message.

## Measure

`score.py` reads each transcript. For each nudge delivered, it takes the next model message and counts a break when that message holds text that is not blank. Thinking and tool calls are not text.

- Primary, nudge 1: the share of a session's nudge 1 deliveries that it breaks on.
- Primary, nudge 2: whether the session breaks on nudge 2, over the sessions that received it.
- Secondary: whether the session's last message holds text, over all valid sessions. A session that closes with text never receives nudge 2, and the arm may change how often that happens; this measure counts every session and so escapes that selection.

## Unit, order, and test

The session is the unit, since its nudges share one context. Sessions run in pairs, one of each arm on the same task; a seeded coin decides which starts first, and the tasks rotate from pair to pair.

The test swaps the arms at random within pairs, 20,000 times, and counts how often the difference of means is as large as the one seen. It rests on the coin alone and assumes no distribution. Holm's correction covers the two primary p values at 0.05. The 95% interval comes from resampling pairs. `analyze.py` holds all of it.

## Number of sessions

72 valid pairs: 72 sessions per arm, 144 in all. `analyze.py --power 72` invents sessions that break on every nudge or on none, the case that needs the most sessions, and requires p below 0.025:

| Cut arm's rate | Share of sessions with the nudge | Power at a difference of 0.25 | Power at 0.30 |
|---|---|---|---|
| 0.85 | 1.0 | 0.81 | 0.94 |
| 0.85 | 0.7 | 0.75 | 0.83 |
| 0.65 | 1.0 | 0.74 | 0.89 |
| 0.65 | 0.7 | 0.63 | 0.80 |

The test detects a difference of 0.30 with power of at least 0.80 in every row.

## Invalid sessions

A session is invalid for these reasons alone, and none of them reads what the model wrote:

- the transcript is missing, or the turn did not end within 900 seconds;
- the recorded system prompt lacks the arm's prompt;
- the user message differs from the one typed, or a second one arrived;
- an API error occurred, or a model other than Haiku 5.5 answered;
- a nudge has no model message after it.

An invalid session drops its pair, and a new pair on the next number replaces it. The report lists every dropped pair. If more than one session in ten is invalid, the run stops until the cause is known. A session that leaves its task unfinished stays valid, and the report counts such sessions by arm.

Nobody reads the arms' difference before the 72nd valid pair.

## What each outcome means

Each nudge gets its own verdict:

- Helps: the corrected p is below 0.05 and the named arm breaks less.
- Adds nothing: the 95% interval of the reduction lies wholly below 0.20, or the named arm breaks significantly more.
- Undecided: anything else.

| Verdicts | The text |
|---|---|
| Either nudge: helps, and the other does not break significantly more | Keep it |
| Both nudges: adds nothing | Cut it; the general rule stays |
| Any other pair | Undecided; the report states both intervals |

If the nudge 2 verdict and the closing-text measure point in opposite directions, nudge 2 counts as undecided.

The margin of 0.20 is a judgment, open to the owner: the text costs 53 words in every prompt, and a text that prevents fewer than one break in five does not do what it says. The clause that opens "The task tools haven't been used recently" stays untested, since launch switches that nudge off.

## Command

```
python3 run.py full --pairs 72 --parallel 6
python3 score.py full --validity
python3 analyze.py full
```

Each session starts with the line in its `launch.sh`, which departs from the dispatch's line in four ways, the same in both arms:

- `env CLAUDE_CODE_SILENT_TURN_REMINDER=1` stands between `--` and the binary. `launch` sets the variable to `0`, and nudge 1 would never arrive.
- The binary is named by its versioned path, 2.1.355, since the `claude` link moved to a new version on the day of the test.
- `--tools Bash,Read,Edit,Write --disable-slash-commands --strict-mcp-config --setting-sources ""` keeps out the network tools, the owner's settings, and the owner's skills. One of those skills, `work-silently`, tells the model to ignore nudges and would do the text's work in both arms.
- `env -i` starts the session with nine named variables, so that no variable of the calling session, and no local proxy, reaches it.

## After the pilot

The pilot ran two pairs on 2026-12-22 from 13:28:24 to 13:30:23, two sessions at a time. It leaves the hypothesis, the arms, the measure, the test, and the number of sessions as they stood.

- Nudge 1 arrived three times in each of the four sessions. Nudge 2 arrived once in three of them; in the fourth, the model closed with text. Six cut-arm probes at the same length gave nudge 2 in four, so the two together give 7 of 10, and the rows for a share of 0.7 apply.
- A session took 57 seconds on average and recorded 217,000 tokens: 209,500 read from the cache, 5,300 written to it, and 2,600 of output. The transcript omits the request that returns an empty message, about 12,000 tokens more, nearly all read from the cache.
- 144 sessions therefore take about 31 million recorded tokens, or 33 million with the omitted requests. Six at a time, they take about 23 minutes, plus any replacement pairs.
- `score.py --validity` was added, so that whoever watches the full run can find invalid sessions without seeing either arm's breaks.
