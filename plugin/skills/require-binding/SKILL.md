---
name: require-binding
description: >
  Choose how a launching agent, one that starts a subagent, requires the subagent's binding and how it sees the binding report, by what each of the two agents can do.
  "require binding", "bind the subagent", "see the binding report", "did the subagent bind", "two-step launch", or any turn about to launch or continue a subagent that must bind.
---

<know-the-terms>
The launching agent starts a subagent and receives its final message. The launch text is the first message the launching agent sends the subagent; the text the hook injects for a type without elements calls it the dispatch prompt. A binding order is a sentence of the launch text that commands the subagent to bind to named elements before the work. A mechanic is an act that a harness, the program an agent runs in, lets the agent perform.

The skill `manifesto:manifesto-oath` defines a binding and, in its step 3, what the binding report holds.

`unharness` stands for `${CLAUDE_PLUGIN_ROOT}/bin/unharness`, run from the project folder; the config is `.manifestos/config.yaml` in that folder or, only when that file is absent, the `## Active Manifestos` section of the folder's `CLAUDE.md`.
</know-the-terms>

<carry-the-demand>
W1 to W3 carry to the subagent the demand to bind.

**W1, the hook alone**
- **Needs:** a harness that runs the plugin's SubagentStart hook, and a config whose `subagents:` holds a key that matches the subagent's type, or `other:`. The hook injects the oath with each element's name, purpose, and absolute path, never its content; the subagent loads the content from the path. For an element whose file does not exist, the line ends in `no file found; look for it by this name` in place of the path. `unharness stack --agent TYPE` prints the stack the hook will name, since it matches a type as the hook does; it stops for a type the hook leaves without elements, and names the keys when none matches; it also stops at an element it cannot resolve, such as a skill listed without a `source`, though the hook still names that element, and `unharness prompt --agent` stops there too, which closes W3 to that type.
- **Shows:** nothing of the binding. The binding report stays in the subagent's transcript, and the final message arrives when the work is done.
- **Launch text:** the task alone.
- **When lacking:** without a config, with an empty one, under `unharness launch --no-hooks`, or in a harness that runs no such hook, the subagent receives no word of binding, and nothing tells the launching agent. On a config error, the subagent receives the one line `No manifesto bound: ...`. In a config that binds others but gives the type neither a key nor `other:`, or gives it a key with no elements, the subagent receives no oath, only a text that opens "No role-specific elements matched for this agent type." and gives the absolute path of the oath's `SKILL.md`; it binds to nothing unless the launch text names elements.
- **Fits:** work that is cheap to redo or that a review follows, when the hook names every element the work needs. One project reported that its subagents "do bind well when told only by the hook".

**W2, a binding order in the launch text**
- **Needs:** the launch text, which every launching agent writes.
- **Shows:** what W1 shows and no more.
- **Launch text:** the binding order as a command, "Bind to X — show your commitments before working", where X is every element the work needs, both those the hook names and those its stack lacks, and never as the declaration "You operate under X", which demands no output; the path or URL of each element whose path the hook does not give; and the task. Where the hook injects nothing, the launch text also names the oath, as the skill `manifesto:manifesto-oath` or as the path of its `SKILL.md`.
- **When lacking:** a subagent that cannot read a named source cannot load the element, and by the oath "a binding to a guess binds you to nothing". The launch text then carries the element's text, which `unharness stack --agent TYPE` prints for a type whose stack holds the element.
- **Fits:** a silent hook, and a hook that names too little, as for a type without a key, an element the config omits, or a launch that needs one element more.

**W3, a compiled prompt**
- **Needs:** a launching agent that sets the subagent's system prompt, as does one that starts the subagent as a process of its own with `unharness prompt --agent TYPE | unharness launch -- claude -p "$(cat <launch-text file>)"`. The launch text goes in a file, since a shell expands backticks and `$` inside double quotes. `/compile-commitments <key>` writes the key's interplay and commitments beforehand. Such a process is a session: its session hooks stand down, the SubagentStart hook does not run for it, and the compiled prompt is its one binding.
- **Shows:** before the launch, the commitments the subagent will carry, in `.manifestos/agents/<key>/commitments.md`, and the exit status of `unharness prompt`, which stops on a stale file unless `--force` is given; from the subagent, no binding report.
- **Launch text:** the task alone when the key's files exist. When they are absent, `unharness prompt` leaves them out without a note, and the prompt carries the elements' full texts and no commitment; the launch text then adds the binding order of W2.
- **When lacking:** a launching agent that cannot set a system prompt has no use for the compiled prompt, whose opening `<harness>` text is written for the system prompt's place. A subagent that the hook does reach binds again from source, over the compiled prompt.
- **Fits:** a subagent that runs as its own process; a stack that binds many launches, since one compile serves them all; and a binding that must outlast compaction in the subagent, since compaction cannot erase a system prompt.
</carry-the-demand>

<return-the-report>
W4 to W7 bring the binding report to the launching agent.

**W4, the binding report in the final message**
- **Needs:** the final message, which every launching agent reads.
- **Shows:** the binding report beside the result, once the work is done.
- **Launch text:** the binding order of W2, the order to open the final message with the binding report, and the task.
- **When lacking:** no launching agent lacks the mechanic, but a subagent whose definition fixes its final message cannot comply. The plugin's `maximalist-reviewer`, for one, must return "the report path as the whole final message"; W5 serves such a subagent.
- **Fits:** work for which evidence after the work is enough, since a wrong binding costs one rejected result and one relaunch.

**W5, a binding report written to a file**
- **Needs:** a path that both agents reach, absolute and outside any folder the harness removes with the subagent, and a file-writing tool on the subagent. To see the binding report before the work ends, the launching agent must run while the subagent runs; to act on a wrong one, it must be able to stop the subagent or to message it.
- **Shows:** the binding report from the moment the subagent writes it: before the work for a launching agent that runs beside the subagent, after the work for one that waits.
- **Launch text:** the binding order of W2, the path, the order to write the binding report there before any task work, and the task.
- **When lacking:** without the tool, or with a path the subagent cannot reach, no file appears, and an absent file is an unseen binding. A launching agent that waits learns no sooner than under W4, though the file remains as a record.
- **Fits:** a binding that must stay on record outside the transcript; several subagents launched at once, whose binding reports the launching agent reads as they land; and a subagent whose final message has a fixed form.

**W6, a binding report sent by message during the run**
- **Needs:** a messaging tool among the subagent's tools, and a launching agent that receives a message from a running subagent.
- **Shows:** the binding report before the work, while the subagent runs.
- **Launch text:** the binding order of W2, the order to send the binding report to the launching agent before any task work, the address by which the tool reaches that agent, whether to go on or to wait for an answer, and the task.
- **When lacking:** a subagent without the tool cannot send the binding report, and one told to wait never receives its answer. A launching agent that receives no message during a run sees the binding report late or never.
- **Fits:** agents that already work by message, such as a team whose members address one another.

**W7, the two-step launch**
- **Needs:** a launching agent that continues a finished subagent by message, with the subagent's context intact, and a subagent of a type that the harness lets it continue.
- **Shows:** the binding report as the whole final message of the first turn, before any task work.
- **Launch text:** the binding order of W2; two or three sentences that name the task, so that the commitments can name what they govern; and the order to end the turn on the binding report, with no task file read and no task command run. The brief stays out; the message that follows carries the go-ahead with the brief, or a correction first.
- **When lacking:** a launching agent that cannot continue a finished subagent loses the bound context: the subagent ends with no task, and a fresh launch starts unbound. A subagent whose definition refuses a launch text short of its task items ends the first turn unbound, as `maximalist-reviewer` returns `Dispatch malformed: <missing items>`.
- **Fits:** a wrong binding that costs more than one added round trip per launch: work that is long, costly, or impossible to undo, and a stack or an agent type launched for the first time.
</return-the-report>

<combine-the-ways>
Take one or more of W1 to W3 and, when the launching agent must see the binding report, one of W4 to W7.

Put the binding order of W2 in the launch text of each of W4 to W7, since no injected text orders a report to the launching agent; never expect the hook to ask for one.
</combine-the-ways>

<choose-the-way>
Answer three questions in this order:

1. When must the launching agent see the binding report: never, after the work, or before it? The cost of a wrong binding answers. Work that is cheap to redo needs no binding report, or one after the work; work that is long, costly, or impossible to undo needs one before it. W1, W2, and W3 show none. W4 shows it after the work, as W5 does for a launching agent that waits. W6, W7, and W5 for a launching agent that runs beside the subagent show it before the work.
2. Which mechanics do both agents hold? A way whose mechanic either agent lacks is out.
3. Which of the ways left costs least, in added turns first and in added launch text second?

Choose W1, with the task alone in the launch text, where the hook names every element the subagent needs and the first answer is never.
</choose-the-way>

<handle-a-missing-mechanic>
Check each mechanic of the chosen way before the launch, against the launching agent's own tools, the subagent's tools, and, for W7, the subagent types that the harness lets the launching agent continue; count a mechanic that cannot be confirmed as missing.

When the chosen way lacks a mechanic, take the first way, in the order W7, W6, W5, W4, whose mechanics both agents hold and whose orders the subagent's definition allows; when none remains, launch by W1 or W2, and the binding stays unseen.

Never give an order the subagent cannot carry out, such as an order to send a message without a messaging tool.

When the binding report does not arrive by the way ordered, count the binding as unseen; never state that the subagent bound.
</handle-a-missing-mechanic>
