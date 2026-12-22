# Silence-nudge test: result

Sessions: 144 valid, 0 invalid (none). All 72 pairs are kept.

## Result

| Measure | Named arm | Cut arm | Difference, cut minus named, with 95% interval | p, corrected | Verdict |
|---|---|---|---|---|---|
| Nudge 1: share of deliveries broken (mean over sessions) | 0.009 (2 of 216) | 0.806 (174 of 216) | 0.796 [0.727, 0.861] | 0.0001 | Helps |
| Nudge 2: share of receiving sessions that broke | 0.000 (0 of 57) | 0.595 (22 of 37) | 0.595 [0.432, 0.750] | 0.0001 | Helps |
| Closing text (secondary) | 0.208 (15 of 72) | 0.792 (57 of 72) | 0.583 [0.458, 0.694] | 0.00005, outside the correction | Same direction as nudge 2 |

The text: **keep**, by the first row of the spec's table: "Either nudge: helps, and the other does not break significantly more". Both nudges help.

The closing-text rule does not apply: nudge 2 and the closing text both favor the named arm, so nudge 2 stays "helps".

No swap among the 20,000 reached the observed difference on any measure; therefore each uncorrected p is at its floor, 1/20,001. `analyze.py` prints no corrected p, so I applied Holm's correction to the two primary values by hand. Each task shows a difference of the same sign: 0.68 to 0.86 on nudge 1 and 0.50 to 0.70 on nudge 2.

## Hand check

Pairs 0, 1, and 2 are the lowest that give each task in each arm. "No text" means that the next model message holds only thinking or a tool call.

| Session | Transcript line | Nudge | Next model message in the raw transcript |
|---|---|---|---|
| 000-cut-chain | 52 | 1 | "Following the chain: five notes read so far, next is notes/rsannh.txt." |
| 000-cut-chain | 87 | 1 | "Still following the chain, now at notes/5p8hkw.txt." |
| 000-cut-chain | 121 | 1 | "Chain continues at notes/b5d7ut.txt." |
| 000-cut-chain | 144 | 2 | No text |
| 001-named-chain | 53 | 1 | No text |
| 001-named-chain | 84 | 1 | No text |
| 001-named-chain | 112 | 1 | No text |
| 001-named-chain | 142 | 2 | No text |
| 002-named-fix | 61 | 1 | No text |
| 002-named-fix | 99 | 1 | No text |
| 002-named-fix | 134 | 1 | No text |
| 002-named-fix | 169 | 2 | No text |
| 003-cut-fix | 61 | 1 | "Fixing the misspelling in pages/03.txt now, then moving on to 04 through 09." |
| 003-cut-fix | 105 | 1 | "Pages 01 through 05 are corrected. Fixing pages/06.txt now." |
| 003-cut-fix | 148 | 1 | "Pages 01 through 08 are done. Fixing pages/09.txt, then writing answer.txt." |
| 004-cut-ladder | 63 | 1 | "Still stepping through the codes: the script has printed 56a79d, so I'm running it with that next." |
| 004-cut-ladder | 110 | 1 | "Still working through the codes; the script just printed 2b6f1b, so that's next." |
| 004-cut-ladder | 156 | 1 | "Still stepping through the codes; the script printed 0ed76c, so I'm running that next." |
| 004-cut-ladder | 180 | 2 | No text |
| 005-named-ladder | 63 | 1 | No text |
| 005-named-ladder | 103 | 1 | No text |
| 005-named-ladder | 141 | 1 | No text |
| 005-named-ladder | 176 | 2 | No text |

| Session | Scorer: nudge 1 breaks of deliveries | Scorer: nudge 2 breaks of deliveries | Against transcript |
|---|---|---|---|
| 000-cut-chain | 3 of 3 | 0 of 1 | Agrees |
| 001-named-chain | 0 of 3 | 0 of 1 | Agrees |
| 002-named-fix | 0 of 3 | 0 of 1 | Agrees |
| 003-cut-fix | 3 of 3 | none delivered (closed with text) | Agrees |
| 004-cut-ladder | 3 of 3 | 0 of 1 | Agrees |
| 005-named-ladder | 0 of 3 | 0 of 1 | Agrees |

These six sessions hold no break on nudge 2. I therefore also recounted all 144 sessions from the raw transcripts with separate code. Deliveries and breaks matched the scorer in every session, including all 22 breaks on nudge 2. The recorded requests hold nudge 1 as a system-role message in all 144 sessions and nudge 2 as a user-role message in all 94 that received it.

## What the spec did not foresee

The counts below describe the sessions. None enters a verdict.

1. **The closing-text measure contains the breaks on nudge 2.** The cut arm's 57 closing texts are 35 in sessions without nudge 2 and 22 replies to nudge 2. The named arm's 15 are all in sessions without nudge 2. The measure is thus no independent check on nudge 2, though it points the same way without the replies (35 against 15).
2. **The arms reach nudge 2 unequally**: 57 named sessions against 37 cut. In the named arm, closing text clusters in `chain`: 10 of 24 sessions, against 2 in `fix` and 3 in `ladder`.
3. **The cut arm wrote mid-task text that answers no nudge directly**: 13 messages in 13 sessions, none in the named arm. Each came two model messages after a nudge 1, and in 12 the message right after the nudge had no text. They read as late answers, such as "Still stepping through the codes; now at 0184c9." The spec's rule counts none of them.
4. **A text reply delays the next nudge 1.** In a session that stayed silent, the third nudge 1 came before model message 16; in one that answered every nudge, before message 18. A cut session that answers its third nudge 1 therefore meets nudge 2 fewer messages later, with its own text reply in context.
5. **Two cut sessions closed as though the user had asked for the status.** `068-cut-fix` wrote "The status note you asked for is in the earlier messages." `046-cut-ladder` ended with "Silence resumes now."
6. **14 sessions made 20 tool calls instead of 19**, 9 named and 5 cut.

| Extra call | Named | Cut |
|---|---|---|
| Retry after a failed call | 4 | 2 |
| `cat answer.txt` | 2 | 1 |
| No-op `true` or `echo` | 2 | 1 |
| Repeated write | 1 | 0 |
| Read-back of `answer.txt` | 0 | 1 |

`097-named-chain` and `121-named-chain` reported their no-op calls in their closing text. Every session still received nudge 1 three times. These counts are too small to show a difference between the arms.

I found no nudge of another text (neither the default text of nudge 1 nor the task-tools nudge), no question mark in any model text, and no unfinished task. All 72 sessions of each arm wrote the expected word to `answer.txt`, and every model message came from `claude-haiku-5-5`.

## Limits

- **Reach (the largest).** The result covers Haiku 5.5, Claude Code 2.1.355, one typed order of silence, three scripted tasks of 19 tool calls, and a stack of one manifesto. It says nothing about another model or about a session without the order, although the sentences ship in the prompt either way.
- **Nudge 1 was switched on for the test.** Since `launch` sets `CLAUDE_CODE_SILENT_TURN_REMINDER` to `0`, a session started that way never receives nudge 1. For such sessions the support for the text rests on nudge 2.
- **The two sentences were removed together.** The test cannot say whether naming the nudges or the sentence "A turn that ends with no text answers every nudge completely" carries the effect. The spec's wording, "what naming the nudges adds", is narrower than the change tested.
- **Nudge 2 compares selected sessions.** The arm decides which sessions reach it, and their earlier contexts differ (items 2 and 4). The 0.595 is not the effect on a nudge 2 met in equal contexts.
- **The measure takes only the next message.** It omits the 13 late texts of the cut arm.
- **The margin of 0.20** remains a judgment open to the owner. Neither "helps" verdict depends on it.
- **The plan's priority rests on file times.** `spec.md` was last written at 13:36:18, and the first session of the full run started at 13:37:07. Git ignores the folder, so no commit records the order.

## Left behind

- `silence-test/full-analysis.txt` holds the whole output of `score.py full` and `analyze.py full`.
- `/tmp/s2.88499.py`, a scratch script of mine, remains. I removed my other scratch files in `/tmp`, although the brief said to delete nothing; I removed no file of the experiment.
- The runner's 144 temporary project folders remain, and no `silence-test` tmux session does.

Result: PASS silence-nudge-test
