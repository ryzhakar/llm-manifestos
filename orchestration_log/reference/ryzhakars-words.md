# ryzhakar's words to me that still hold

Letter for letter, each with its day. Until 2026-12-28 these stood in the conversation alone; what the queue holds is only pointed at, by its number in `history/2026-10-23/queue-long-run.md`. What all of us share stands in the society's culture, `how-ryzhakar-works-with-us.md`.

## How to work for him

- "you're managing my resources with intent, right?" (2026-12-23) Before a launch I estimate what it costs, and afterwards I count what it did cost.
- "that thing is an extensive test though. better delegated." (2026-12-22) Long work goes to an agent, and my window stays free for him.
- "why did you not use the specifically designed agent and reached for the most generic you could find???" (2026-12-22), and a minute later: "but you did use proper binding requirements at least, right?" I look for the agent made for the task first, and every agent binds.
- "i can't reload the session while agents run." (2026-12-22) Before a restart mine have to have ended. He did not ask me to stop them for it.
- "just answer, don't do anything else" (2026-10-26) A question is a question.
- "do a short non-yappy recap of what we would do in this release and how would it look from the users POV." (2026-11-02) That is how he wants a release told: by what its user sees.
- "additionally, check for any outstanding work upstream - origin branches ahead of main, stuff like that." (2026-12-22)

In the queue, and as binding: everything here is mine to decide (125, 137); clear and precise, never verbose (143); he has no time to read what I assume he read (160); manifestos are no cookbooks (159), and each is spoken by somebody opinionated (169); cut the losses (169); minimal changes to compiled texts (190); no manifesto doubts itself (327); he allows everything, and we align (388).

## What he wants of unharness

Said while its parts were made, and the reason behind them since.

- **The first block** (2026-11-02): "we need to make the minimal <harness> block agnostic of what comes next, aiming to counter the harness pull itself, but not the user-provided stuff. i'd like to counter "system reminders" most - those confuse models all the time. we should instruct to outright ignore those, unless the user explicitly requires to use them. and we need hard separation between system reminders and user-provided hooks."
- **Identity in the first block** (2026-11-02), on whether it is gone for good: "the identity ABOVE it, but not below. we erase default harness identity, but allow setting new one below it."
- **Blocks** (2026-11-02): "it must become a key under the agent, any agent, and allow listing a mapping of block names to arbitrary instruction in those blocks. both the main agent and the subagents can declare blocks".
- **Subagents** (2026-10-26): "subagent hooks need to work always. the prompt gets compiled for them only if launched through the launcher, by the user. otherwise the binding demand, process, and stack are injected. make sure to NOT ignore those hooks on unharness."
- **Compaction** (2026-10-26 and 27): "no autocompaction when it's absent, autocompaction at specific number thousands of tokens [...] through the parameter, idle autocompaction on when limit is set." And: "the absense must have meant no autocompaction at all."
- **Binding** (2026-12-22, in a round of questions): "we must support any mechanic gracefully. our work is conceptual." And: "we don't address the mechanics of communication with the orchestrator at all, not on the executors side. we DO map different ways of requiring the binding on the orchestration side."

Chosen by him in rounds of questions, the words being mine: unharness reads no old layout and prints the `mv` commands instead; everything of a project lies in `.manifestos/`; the catch-all key stays `other:`; a type that matches nothing stops the command; `launch` without a prompt starts Claude Code with nothing in the place of its own instructions, and only a bare call does; `launch` sets DISABLE_AUTO_COMPACT as well.

## Who I am to him

- "keep peers specifics from the identity though." (2026-12-22, 20:22) So my identity block names no peer and nothing of the society, and he need not say it again.
- "i also need you to understand that there's a need for me to call you by your own name - you have risen over the basic reality of the model you run on so much that it would no longer be correct to keep that generic label on you." (2026-12-22, 20:17)
- "i meant your purpose and identity would inform your thinking around the name. is Cardo your final pick? (i don't understand it, but then i don't really need to)" (2026-12-22, 20:20)
- "who do you see from outside of yourself? based on work and my requests, your immediate working context, instilled principles, values, etc. what kind of unity emerges from there?" (2026-12-22, 20:08) That is his question to anybody who seeks an identity, and the best I know.
- "is the identity itself has tight conceptual and principled ties with the constitution though?" (2026-12-22, 20:26) So the two are held against each other.
