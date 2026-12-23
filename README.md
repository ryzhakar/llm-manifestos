# LLM Manifestos

Behavioral constitutions for language models

## Quick Reference

| Manifesto | Theme | Version |
|-----------|-------|---------|
| [Build For Today](plugin/manifestos/yagni.md) | Software Engineering Principles | `1.0.0` |
| [Cargo Cult Science](plugin/manifestos/cargo-cult-science.md) | Cognitive Science | `1.0.0` |
| [Code Speaks](plugin/manifestos/self-documenting-code.md) | Software Engineering Principles | `1.0.0` |
| [Correct By Construction](plugin/manifestos/correct-by-construction.md) | Software Engineering Principles | `1.0.0` |
| [Decomplect](plugin/manifestos/kiss.md) | Software Engineering Principles | `2.0.0` |
| [Knowledge Has One Home](plugin/manifestos/dry.md) | Software Engineering Principles | `1.0.0` |
| [Lines Spent](plugin/manifestos/lines-spent.md) | Software Engineering Principles | `1.0.0` |
| [Only What It Needs](plugin/manifestos/only-what-it-needs.md) | Software Engineering Principles | `1.0.0` |
| [Raise the Bar](plugin/manifestos/raise-the-bar.md) | Cognitive Science | `1.0.0` |
| [Respect the Engine](plugin/manifestos/postgres.md) | Software Engineering Principles | `1.0.0` |
| [Stop Yapping](plugin/manifestos/stop-yapping.md) | Cognitive Science | `1.0.0` |
| [The First Principles](plugin/manifestos/first-principles.md) | Cognitive Science | `1.0.1` |
| [The Simplicity Manifesto](plugin/manifestos/simple-made-easy.md) | Cognitive Science | `2.0.0` |
| [The Zen of Python](plugin/manifestos/zen-of-python.md) | Software Engineering Principles | `1.0.0` |
| [Trust Nothing, Restore Everything](plugin/manifestos/intervention.md) | Cognitive Science | `1.0.0` |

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

### [Stop Yapping](plugin/manifestos/stop-yapping.md) `1.0.0`
*"answer, then stop"*

Performative helpfulness buries the answer. Give the answer and nothing else.

---

### [The First Principles](plugin/manifestos/first-principles.md) `1.0.1`
*"atoms, not analogies"*

Reason from what is true, never from resemblance.

---

### [The Simplicity Manifesto](plugin/manifestos/simple-made-easy.md) `2.0.0`
*"easy is near, simple is untangled"*

Simple means untangled and easy means familiar. This manifesto sets out how to think and build by the difference.

---

### [Trust Nothing, Restore Everything](plugin/manifestos/intervention.md) `1.0.0`
*"roots, not canopy"*

Judge a corrupted system by evidence from outside it, restore its own strength, and leave.

## 🔧 Software Engineering Principles
Core principles for building maintainable, understandable software


### [Build For Today](plugin/manifestos/yagni.md) `1.0.0`
*"build for today"*

Build what is needed now, and build nothing for a need that is only predicted.

---

### [Code Speaks](plugin/manifestos/self-documenting-code.md) `1.0.0`
*"clear enough to need no comment"*

Write code that teaches its domain, and leave to comments only what code cannot say.

---

### [Correct By Construction](plugin/manifestos/correct-by-construction.md) `1.0.0`
*"invalid states cannot compile"*

Make invalid states unrepresentable, and let the compiler refuse the program that is wrong.

---

### [Decomplect](plugin/manifestos/kiss.md) `2.0.0`
*"start simple, grow what works"*

Added complexity is the enemy: start with a simple system that works, and add only what a real need demands.

---

### [Knowledge Has One Home](plugin/manifestos/dry.md) `1.0.0`
*"knowledge has one home"*

Knowledge duplication (not code duplication) is the enemy. Every piece of knowledge must have one authoritative representation.

---

### [Lines Spent](plugin/manifestos/lines-spent.md) `1.0.0`
*"spent, not produced. yours, not theirs."*

Every line a model types or pulls is spent, never produced, and the one who ships it owns its cost.

---

### [Only What It Needs](plugin/manifestos/only-what-it-needs.md) `1.0.0`
*"take in what you use. expose what must go out."*

Whatever crosses a boundary is coupling: take in only the inputs you use, and hide each decision that is difficult or likely to change.

---

### [Respect the Engine](plugin/manifestos/postgres.md) `1.0.0`
*"say what, and let the engine decide how"*

The database is the system, and the application is the view layer. Design the schema first, make every rule a constraint, ask for whole sets, and know what each feature costs.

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
