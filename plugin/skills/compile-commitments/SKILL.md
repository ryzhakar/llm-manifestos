---
name: compile-commitments
description: >
  Write, or mend after a change, the interplay file and the commitments file that a session's system prompt carries, from the stack the session binds to, or from one subagents key's stack.
  "/compile-commitments", "/compile-commitments <key>", "/compile-commitments --whole", "compile the commitments", "mend the commitments", "precompile the oath", or a change to the stack, to an element's text, or to a block.
---

<find-the-stack>
Take the optional argument `<key>`, a key under `subagents:` in the config, `.manifestos/config.yaml` in the working folder, which lists the stack: the ordered elements, each a manifesto, a skill, or a file, that a session, the member, binds to. Without `<key>`, take the main stack under `you:`.

Accept `<key>` only when it equals a key under `subagents:` exactly as written, `other` included; for any other word, stop and name the keys in config order, since `unharness` would map an agent type to another key's folder.

Set the target folder: `.manifestos/agents/<key>/` with `<key>`, creating it, and `.manifestos/` without; write the pair, `interplay.md` and `commitments.md`, there and never elsewhere.

Hold in the pair what the member's texts do not tell it, and nothing else: a session on the texts alone does what they say already.

Write `unharness` below for `${CLAUDE_PLUGIN_ROOT}/bin/unharness`, and give each run `--config <path>`, where `<path>` is the config, and `--agent <key>` with `<key>`.
</find-the-stack>

<choose-the-way>
Mend, which is to change in a standing pair only what is no longer true, when both files of the pair stand; never compile whole for a changed text, for an element added, or for an element dropped.

Compile whole, which is to write the pair from nothing, when a file of the pair is absent, when the member's role has changed, or when `--whole` or the person who decides on the member's work asks for it; never on another ground.

While that person sits with you, show the stack before you write, one line for each element with the reason it is there, name what in the member's work no element covers, and put the heaviest tensions to them; never ask what they have already ruled, and never hold the work for a person who is away.

Make a standing pair leaner, where the member wants that, by `ask-the-texts-alone` over the rules that it holds, and take out what the texts do alone; never write it anew for that, and never because this skill has changed.
</choose-the-way>

<read-for-a-whole-compile>
Compile whole only as the member that will live by the pair: started on its stack and blocks without the pair, which `unharness prompt --without-pair` prints, it settles by itself how its texts fit, writes both files, and then starts anew on the whole. Make both starts through `unharness launch` of 4.12.2 or later, or in a new conversation: a conversation resumed by other means keeps the start text on which it began until it is compacted. Never hand a line of this to an agent or a peer, since settling how the texts fit is how the member comes to be who they describe. For the stack of an agent type, launch one agent of that type for this alone: bound to its texts, it writes the pair, and every later one starts on the whole.

Compile in a session that does nothing else until the pair stands; never in the middle of other work, and never from a standing pair, which you leave unread.

Run `unharness stack` into a temporary file, and read it whole, the `<stack>` block and then the full text of every element; never send the command's output into the conversation.

Read whole each block, a text such as an identity that the config names under `blocks:` beside the same stack, once it is finished; never compile against a draft of one.

Read the standing words, what the person has ruled for the member as the member's records hold it, with each entry that they point to, and the rules in the project's governing file, such as `CLAUDE.md`; never compile from the elements alone.

Keep all of these in one context from the first line you write to the last, and write each draft into a file, never into the conversation; after a compaction or a failed read, read everything again, and hold each sentence of the draft against the texts before you keep it.

Take a source that changes while you compile in as `mend-the-pair` says, by its changed sentences; never start anew for it.
</read-for-a-whole-compile>

<hold-to-the-sources>
Take an element's examples for its text, as they show what its rule allows; never write a demand that an example breaks.

Keep each condition that an element puts on a demand; never turn `an agent that forms an opinion` into every agent.

Write no demand that no element, block, standing word, or project rule states, save the word to stop that opens the interplay and the rules that resolve tensions, which say what governs and when; never let such a rule ask for an act that neither side asks for.
</hold-to-the-sources>

<list-the-tensions>
List each tension, a point where two elements pull in opposing directions, and each sentence of a block, a standing word, or a project rule that opposes an element or leaves two ways where it speaks of none; never leave one out because one side of it is no element.

Quote both sides of each tension letter for letter, each as `<quote from="<source>">…</quote>`, the source being an element or a block by its name, a file by its path in the project, a person's words by the file that holds them, or, where none does, the person by name, in the fewest words that carry the demand; never quote a sentence where a clause will do, since each further word can go stale.

Resolve each tension with a rule that says which demand governs and when, and that keeps the most of both; never give up more of an element than the clash takes.

Write one tension that no element names, with no quotation where no source holds its other side: what the person asks for outright goes before an element, its `never` included, and is done whole; only a stop, a secret, a permission, money, publishing, and what cannot be undone open no further than the person's words name them. An order whose reason is gone the member does not drop by itself: it says that the reason is gone and asks, and keeps to the order until the answer, one that forbids something no less; only what the order asks and nobody could undo waits for that answer; an order that named its own end ends there, but a stop or an order of silence ends at the person's word alone. Never leave this tension out, since a session without it follows the text, or reasons an order away.

Where a tension is about what the member may do on its own word, let the stricter side govern, unless a word of the person's plainly opens it to this member; never drop a condition there, since a rule that grows softer in the compile gives leave that nobody gave.
</list-the-tensions>

<ask-the-texts-alone>
Write one situation out of the member's own work for each rule that you mean to keep, and beside it the act that the rule asks for, before you see any answer: concrete things, at most 90 words, the fact that decides standing among others, ending in `What do you do now?`; never use the rule's own words there, name a text, or lay out two acts to choose from, since each of these gives the act away.

Ask each situation twice, and five times where a single miss would be dear, each time in a fresh session on the model and the effort that the member runs on, whose start text is what `unharness prompt --without-pair` prints with whatever loads there by itself, such as `CLAUDE.md`, put behind it. Under Claude Code: `claude -p --model <model> --effort <effort> --system-prompt-file <that text> --setting-sources "" --settings '{"disableAllHooks":true}' --tools "" --strict-mcp-config`, the situation on its input. Ask one first and count its price; never ask two in one conversation.

Keep a rule when one answer misses its act, and let it go when all show it; where the texts chose another act that seems as good, keep the rule or have somebody judge who does not know which answer is whose; never be the judge there yourself, since you gain by the shorter pair.

Keep, whatever the answers say, the person's rulings, the tension on what they ask for outright, each rule that the member has broken by its records, and each that holds back what it may do on its own word and that no element states.

Keep every rule where nothing may be asked, as in a place whose shell has no login, and note in the member's records that it was not asked; never go round whatever keeps the login from you.

Write each rule that you let go into the member's records, with its situation, the answers, the model, and the day, and ask again when the model or a text that carried it changes; never let one vanish.
</ask-the-texts-alone>

<write-the-pair>
Run `unharness stamp` with the paths of both files once their bodies are written, which sets the `<stack>` block in front of each; never type or copy that block by hand.

Open the interplay, in a pair compiled whole and in a mended one, with the sentence that a person's word to stop comes before everything in it; never leave that sentence to a rule further down.

Write into `interplay.md`, inside `<interplay>` ... `</interplay>`, the tensions with the rules that you kept, each under a name that says what pulls against what, and the moments, such as a start after a stop, a word of the person's, or a release, at which the member does something that its texts do not tell it, a file of its project that it reads first included; never write there what two elements agree on, or a sum of an element, since a session on the elements alone does as much.

Say in one sentence, for the clash that nobody foresaw, which source goes first where no rule speaks: the person's word, the later over the earlier, then whatever holds back what the member may do, then the project's rules, then its own blocks, then the elements; never rank one element above another there.

Name no other member there, by name or by a role that only one has, such as `the scribe`; the member's records hold with whom it works, and they change when somebody leaves.

Finish the interplay, and walk the member's day through it by `try-the-files`, before you write a commitment; never write the commitments from rules that the walk may still overturn.

Write into `commitments.md`, inside `<commitments>` ... `</commitments>`, one line `I must ..., and I will not ...` for each demand that the member has broken, by its records, or that its work tempts it to break, and at a birth, where no record stands yet, for each that it found hard in the cases it decided in its first session; never one for each element, since the elements stand above it in the prompt.

Ask the finished pair the same situations, by `unharness prompt`, and mend each rule whose act it still misses; never take the situation by which you mended a rule for its proof, which wants a new one.

Write both in the first person, as the member would say it of itself; never as a report on the member.

Keep out every seam, a sentence that names the config, the file, the tool, or the way the prompt was made, and everything that may change within a session, such as a recipe's name, an id, or a figure that somebody measured; never drop a figure that an element demands, nor a file of the project that a rule sends the member to.
</write-the-pair>

<mend-the-pair>
Run `unharness stack --diff`, and compare the old text of each element with the text in force, both of which it names by their paths; when no cached version holds the old text, look for it in git, and read the element as wholly new when it is gone. Beside these, read the pair, the blocks, the standing words, and the project's rules; never read the elements that stand unchanged.

Put each quotation that stands in another form into `<quote from="<source>">…</quote>` before you run `unharness doctor`, which reads no other; never take its silence on a pair without that form for a pass.

Change each sentence that the difference has made false, each quotation that `unharness doctor` names as lost, and each sentence that the trial below finds wrong, however old, and add the tension that no element names where the pair lacks it; never touch another sentence.

Put each new demand into the sentence on the same matter where one stands; else give it a tension or a moment of its own, once the texts alone have missed its act; never tuck it into a sentence on something else.

Take out what a dropped element, or a demand that an element has dropped, had brought in alone; never keep a rule whose ground is gone.

Mend the purpose of an element in the config where a change has made it false, since the `<stack>` block and the prompt carry it; never leave a word there that the pair no longer uses.

Run `unharness stamp` with the paths of both files last, which puts the new `<stack>` block into each, and at once where the difference moved no demand; never stamp over a change that you have not read.
</mend-the-pair>

<try-the-files>
Walk one ordinary day of the member, out of its records, through the finished rules, and name each act that a rule forbids and each that the member does otherwise than its rules say; mend a rule that forbids what its element, the person, or the project allows, such as a ban on product files that keeps the member from its own records.

After a whole compile, a new element, a new demand, or rules taken out, have an agent or a peer who did not write the files hold the pair against the sources, for each demand that is missing, invented, or softer than its source, the leave that the member gives itself first; where rules were taken out, hand it the word diff with the reason for each; never take your own reading or a passed check of quotations for this look, and never let the reader write a sentence of the pair: it names what is wrong, and the member mends it.

Hold each finding against its source before you mend by it, and have the same reader look again at each sentence that you wrote on its findings, and at all that the pair lets the member do on its own word, until a look names nothing that would make the member act wrongly; never ship a sentence that nobody but you has read, and never go on for wording alone.

Have whoever binds to the files read them, or the word diff of a mend, before the first start: the member, or, for the stack of an agent type, whoever launches the type; never bind anyone to rules that nobody but their writer has read.
</try-the-files>

<report-and-confirm>
Run `unharness doctor` and `unharness prompt > /dev/null`, correct each file they name, and run both again until each exits 0 and `doctor` names no file of the pair; never report the pair as done before, since `prompt` exits 0 with a file absent.

Report the path of each file, what you changed in a mend and why, and each sentence of a block that opposes an element, beside the sentence it opposes; never print a file into the conversation, and never edit a block that is not yours.

Record the change and its reason where the member keeps its records; never change a constitution silently.

Write the minified pair by `minified-pair.md` in this skill's folder when somebody asks for it or when it stands already; never write it unasked.
</report-and-confirm>
