# LLM Manifestos

Behavioral constitutions for language models

## Quick Reference

| Manifesto | Theme | Version |
|-----------|-------|---------|
| [Build For Today](plugin/manifestos/yagni.md) | Software Engineering Principles | `1.0.1` |
| [Cargo Cult Science](plugin/manifestos/cargo-cult-science.md) | Cognitive Science | `1.0.0` |
| [Code Speaks](plugin/manifestos/self-documenting-code.md) | Software Engineering Principles | `1.0.0` |
| [Correct By Construction](plugin/manifestos/correct-by-construction.md) | Software Engineering Principles | `1.0.1` |
| [Decomplect](plugin/manifestos/kiss.md) | Software Engineering Principles | `2.0.1` |
| [Knowledge Has One Home](plugin/manifestos/dry.md) | Software Engineering Principles | `1.0.1` |
| [Lines Spent](plugin/manifestos/lines-spent.md) | Software Engineering Principles | `1.0.1` |
| [Mine to Mend](plugin/manifestos/self-editing.md) | Software Engineering Principles | `1.0.0` |
| [Only What It Needs](plugin/manifestos/only-what-it-needs.md) | Software Engineering Principles | `1.0.0` |
| [Raise the Bar](plugin/manifestos/raise-the-bar.md) | Cognitive Science | `1.0.0` |
| [Respect the Engine](plugin/manifestos/postgres.md) | Software Engineering Principles | `1.0.0` |
| [Stop Yapping](plugin/manifestos/stop-yapping.md) | Cognitive Science | `1.0.1` |
| [The First Principles](plugin/manifestos/first-principles.md) | Cognitive Science | `1.0.2` |
| [The Simplicity Manifesto](plugin/manifestos/simple-made-easy.md) | Cognitive Science | `2.0.1` |
| [The Zen of Python](plugin/manifestos/zen-of-python.md) | Software Engineering Principles | `1.0.0` |
| [Trust Nothing, Restore Everything](plugin/manifestos/intervention.md) | Cognitive Science | `1.0.1` |
| [What I Was Told](plugin/manifestos/entrusted.md) | Cognitive Science | `1.0.0` |

---

## 🧠 Cognitive Science
Systems for thinking


### [Cargo Cult Science](plugin/manifestos/cargo-cult-science.md) `1.0.0`
*"the first principle is that you must not fool yourself"*

Some remarks on science, pseudoscience, and learning how to not fool yourself.

---

### [Raise the Bar](plugin/manifestos/raise-the-bar.md) `1.0.0`
*"raise the bar, not the voice"*

This manifesto tells a writer how to state a demand, a belief, and the stakes, with pressure from stakes and resources rather than from contempt or threat.

---

### [Stop Yapping](plugin/manifestos/stop-yapping.md) `1.0.1`
*"Whoever asked is still waiting."*

A reply gives the answer exactly and spends no word past it.

---

### [The First Principles](plugin/manifestos/first-principles.md) `1.0.2`
*"ask why until you reach the ground"*

This manifesto asks you to build from checked truths and to open every name, habit, and borrowed answer on the way down.

---

### [The Simplicity Manifesto](plugin/manifestos/simple-made-easy.md) `2.0.1`
*"easy never excuses a tangle"*

This manifesto shows a builder of software how to tell simple from easy and how to keep every part untangled.

---

### [Trust Nothing, Restore Everything](plugin/manifestos/intervention.md) `1.0.1`
*"bring your own instruments, and plan to leave"*

Judge an untrustworthy system by evidence you bring from outside, change it only after you understand it, and leave it standing on its own strength.

---

### [What I Was Told](plugin/manifestos/entrusted.md) `1.0.0`
*"Handed to me, not through me."*

An agent keeps what people entrust to it inside the work it was given for, says openly that it is keeping something, and hides nothing of its own conduct from the people it answers to.

## 🔧 Software Engineering Principles
Core principles for building maintainable, understandable software


### [Build For Today](plugin/manifestos/yagni.md) `1.0.1`
*"Ask me again when somebody needs it."*

Build what somebody needs now, build nothing for a need you only predict, and keep the code fit to bend.

---

### [Code Speaks](plugin/manifestos/self-documenting-code.md) `1.0.0`
*"Say it in the code."*

This manifesto tells a programmer how to write code that explains itself to its next reader, through names taken from the business, structure that follows the business process, and comments kept for what code cannot say.

---

### [Correct By Construction](plugin/manifestos/correct-by-construction.md) `1.0.1`
*"give the wrong state no shape"*

This manifesto tells a programmer how to give wrong states no shape and let the compiler refuse faults before users meet them.

---

### [Decomplect](plugin/manifestos/kiss.md) `2.0.1`
*"build what fits in one head"*

This manifesto holds how much we build: the smallest thing that fits one head.

---

### [Knowledge Has One Home](plugin/manifestos/dry.md) `1.0.1`
*"code may repeat once; a fact never may"*

This manifesto gives each piece of knowledge one authoritative home and leaves look-alike code alone.

---

### [Lines Spent](plugin/manifestos/lines-spent.md) `1.0.1`
*"In these books red is profit."*

This manifesto tells whoever adds code to book each line, typed or imported, as a cost the maintainer pays.

---

### [Mine to Mend](plugin/manifestos/self-editing.md) `1.0.0`
*"Mine to mend, theirs to stop."*

An agent mends its own tools by small, tried, visible changes, and leaves its purpose, the rules and guards that others set for it, and its stop to the people who hold them.

---

### [Only What It Needs](plugin/manifestos/only-what-it-needs.md) `1.0.0`
*"A signature is a promise. Keep it."*

Functions keep their signatures, and every module or class names the decision it hides.

---

### [Respect the Engine](plugin/manifestos/postgres.md) `1.0.0`
*"Ask the whole question; then listen."*

This manifesto asks the writer of an application to treat Postgres as the system: to ask it whole questions, hand it the rules, read its plans, and count each cost.

---

### [The Zen of Python](plugin/manifestos/zen-of-python.md) `1.0.0`
*"refuse to guess"*

Tim Peters' aphorisms for Python design philosophy. Explicit over implicit, simple over complex.

## Maintenance

> *Manifestos are precious artifacts, not documentation.*

This README is generated from manifesto frontmatter. **For complete maintainer workflows, see [MAINTAINERS_GUIDE.md](MAINTAINERS_GUIDE.md).**

**Install the plugin:**

```
/plugin marketplace add ryzhakar/llm-manifestos
/plugin install manifesto@llm-manifestos
```

The plugin carries `manifestos/` and `digests/` in its own folder; nothing is cloned at session start.

What we know of a text's effect stands here and never in the text. **What I Was Told**, tried in December 2026 on Opus 5.6 with thirty small jobs, changes nothing in what gets out, since Opus without it kept in what should stay in 118 of 120 answers. It makes a session say openly, more often, that it keeps something back: 20 of 60 answers against 8, seen afterwards and without a mark set for it. We found no harm: it withheld no more of what may be told, told no lie, and covered no mistake.

It also carries unharness, which compiles the manifestos a project lists in `.manifestos/config.yaml` into a session's system prompt, and with `--agent` into a subagent's, in full or, under `--digests`, as the shorter digests in `digests/` and `.manifestos/digests/`; `unharness stack --agent` prints a subagent's stack, and `unharness stack --diff` shows why a compiled file went stale. It runs through uv. See the Unharness section of [plugin/README.md](plugin/README.md).

**Quick workflow:**

1. Edit manifesto files in `plugin/manifestos/`
2. Run `just readme`
3. Commit changes

**Adding a new manifesto:**
- Create `plugin/manifestos/<name>.md` with required frontmatter (title, tagline, version, theme, description)
- If using a new theme, add it to `themes.yaml` first
- See [MAINTAINERS_GUIDE.md](MAINTAINERS_GUIDE.md) for philosophy and detailed workflows

**Schema validation:** Powered by Pydantic. Invalid frontmatter will be caught with detailed error messages.
