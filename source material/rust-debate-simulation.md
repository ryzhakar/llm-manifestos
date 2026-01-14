# The Debate: Rust as Simplicity Strategy

*A conversation between two senior engineers following the CTO's message on complexity*

---

## The Setting

Friday afternoon. Alex and Jordan grab coffee after the all-hands where the CTO's message about complexity was discussed. They've worked together for years and respect each other's judgment.

---

## The Conversation

**Jordan**: So, the CTO's message. "Simplicity is a choice. It's your fault if you don't have a simple system." That hit different this time.

**Alex**: Yeah. The Hickey talk link was a nice touch. I actually rewatched it last night.

**Jordan**: Me too. And I've been thinking... I want to pitch something to the team, and I'd like your honest reaction first. Before I embarrass myself.

**Alex**: Shoot.

**Jordan**: I think we should start moving toward Rust. Gradually. Not a rewrite - an evolution. And I think it's not despite the simplicity strategy, but because of it.

**Alex**: *[pauses]* Okay. I'll bite. Explain how the language famous for fighting the borrow checker is "simple."

**Jordan**: That's exactly the question I was hoping you'd ask. Because I think we're using the word wrong.

Hickey makes this distinction: simple versus easy. They're not the same thing.

Simple means "not interleaved" - one fold, not braided together. It's objective. You can look at a system and assess whether concerns are separated or tangled.

Easy means "familiar, at hand." It's relative - easy for whom? Easy because I already know it?

Python is easy. We know it. It's familiar. We can be productive in it immediately. But is it simple?

**Alex**: I'd say yes. Clean syntax. Readable. "There should be one obvious way to do it."

**Jordan**: Readable syntax isn't the same as simple systems. Let me give you some examples of Python interleaving concerns:

Every variable is mutable by default. Value is interleaved with time - you can't ask "what is x" without asking "when."

Any function can return None. Presence and absence are interleaved with the value itself.

Any function can throw any exception. The happy path is interleaved with invisible error paths. The signature lies about what can happen.

Duck typing means "what this is" is interleaved with "what I hope it can do." Verified at runtime, not design time.

These aren't syntax issues. They're semantic interleaving. Complexity in Hickey's precise sense.

**Alex**: But we don't experience that as complexity day-to-day. We have patterns. Type hints. Pydantic. Tests.

**Jordan**: Exactly. We've built guardrails. And Hickey specifically addresses this.

*[pulls up notes]*

"Guardrail programming is really sad. Do guardrails help you get where you want to go? Do they point your car anywhere? No. There are guardrails everywhere. They don't point your car in any particular direction."

Tests don't prevent complexity. They detect symptoms of complexity after it exists. We're not building simple systems - we're building complex systems with safety nets.

**Alex**: That's a bit harsh. Our tests catch real bugs.

**Jordan**: They catch the bugs we thought to test for. What about the ones we didn't? What about the edge cases that only appear in production at 3am?

"What's true of every bug found in the field?" Hickey asks. "It passed the type checker. It passed all the tests."

**Alex**: Okay, so how does Rust change this? Rust has its own complexity. Lifetimes. The borrow checker fighting you. Six different string types. Async that's notoriously painful.

**Jordan**: You're right. Rust has complexity. But it's a different kind.

Most of Rust's difficulty is about learning new concepts - ownership, borrowing, lifetimes. That's hard. Unfamiliar. Takes months to internalize.

But once you've internalized it, the complexity doesn't compound. It's not interleaved with your domain logic. It's the framework you think within.

Python's complexity is different. It's the complexity that sneaks in over time. The None that propagates through five functions. The exception that's caught too broadly. The mutable state that's modified from somewhere unexpected. That complexity compounds.

**Alex**: I'm not sure I buy the distinction. Complexity is complexity. And Rust's learning curve is brutal. During a period when the CTO wants us to move faster, you're proposing we slow down to learn a new language?

**Jordan**: I'm proposing we invest. And the question isn't "what's the cost of learning Rust?" It's "what's the cost of not learning it?"

How much time do we spend:
- Debugging None-related errors that a type system would make impossible?
- Writing tests for type correctness that a compiler would verify?
- Investigating production incidents that only happen under specific state conditions?
- Being afraid to refactor because we might break an implicit contract?

The learning curve is real. It's a one-time cost. The benefits compound.

**Alex**: *[leans back]* Let's talk about something concrete. We're a pricing company. We do ML. NumPy, Pandas, scikit-learn, PyTorch. There's no Rust equivalent for that ecosystem.

**Jordan**: You're absolutely right. And I'm not proposing we rewrite our ML pipelines.

The scientific Python ecosystem is a genuine moat. Decades of work. Deep integration. If you're training models, Python is the only realistic choice.

But here's what I am proposing:

We have different kinds of code. There's the data science experimentation - Jupyter notebooks, model training, analysis. That stays in Python. That's Python's strength.

Then there's the pricing engine that runs those models. The service that handles millions of pricing requests. The core business logic where a bug means we charge customers wrong.

Those are different concerns. The first benefits from Python's exploration strengths. The second benefits from Rust's correctness guarantees.

**Alex**: So you're proposing we have two languages. Two ecosystems. Two sets of expertise. How is that simpler?

**Jordan**: Three responses.

First: we already have multiple languages. Python plus whatever C/C++ underlies NumPy, TensorFlow, PyTorch. We just don't see it. Python is a coordination layer for compiled libraries. When we need performance, we're already escaping to other languages - we're just using other people's escapes.

Second: service boundaries are natural language boundaries. A Rust pricing service and a Python ML service communicate via API. They don't care about each other's implementation. The complexity is contained.

Third: PyO3 lets us write Python extensions in Rust. Same deployment artifact. Python interface, Rust internals. Gradual migration path.

The question isn't "is two languages more complex than one?" It's "is two languages more complex than the complexity Python accumulates over time?"

**Alex**: *[sighs]* You keep coming back to this "Python accumulates complexity" thing. But we've been running production Python for years. We know how to write good Python.

**Jordan**: How's that working out?

**Alex**: ...

**Jordan**: I don't mean that as a gotcha. Genuinely. The CTO's message exists for a reason. If discipline were enough, we wouldn't need reminders about simplicity. We wouldn't have a strategy stating that complexity is existential risk.

I've worked in both worlds now. Personal projects in Rust for five years. Production Python here.

In Rust, when I return to code after months, the compiler catches what I've forgotten. It tells me if I've broken something. I change a type, and every place that needs updating lights up.

In Python, I have to re-read everything. Run the tests. Hope I covered the edge cases. Manually trace through what happens if this returns None or that throws an exception.

The peace of mind is real. And I move faster in Rust on mature projects, despite the reputation.

**Alex**: That's personal projects, though. Not teams. Not production systems with fifteen people touching the code.

**Jordan**: Fifteen people is exactly where Rust shines more.

Python's implicit contracts work when you hold the whole system in your head. One person, small codebase - you remember that this function can return None, that one can throw.

Fifteen people? Nobody holds it all. Implicit contracts get violated. Someone adds a case that doesn't handle None. Someone catches an exception too broadly. Someone mutates state that someone else assumed was stable.

Rust makes contracts explicit. The function signature says "I might fail" - you can't call it without handling that. The type says "this might be absent" - you can't use it without checking. Ownership says "I will modify this" - you can see it at the call site.

That scales to teams better than discipline does.

**Alex**: Okay. You've clearly thought about this. But I've seen language migrations before. They never go as planned. The rewrite takes twice as long, the team is split between maintaining old and building new, and you end up worse than you started.

**Jordan**: Which is why I'm not proposing a rewrite.

I'm proposing a pilot. One bounded, non-critical service. Something we can carve out cleanly.

We learn the patterns. We discover what's hard and what's easy. We measure real things: development time, bug rate, maintenance burden, team sentiment.

We compare to a similar Python service. Same complexity of problem. Different implementation.

Then we make a data-driven decision.

If I'm wrong, we've learned something and invested a few person-months in expanding our capabilities. If I'm right, we've found a tool that serves the strategy.

**Alex**: And if the pilot succeeds?

**Jordan**: Gradual expansion. Not a big bang.

New services default to Rust unless there's a specific reason for Python - like heavy ML integration.

Performance-critical paths in existing services become candidates for Rust extraction.

Core business logic - the stuff where correctness matters most - migrates over time.

Data science and exploration stay in Python. That's where Python excels. We don't fight that.

It's not "Rust instead of Python." It's "Rust where Rust's strengths matter, Python where Python's strengths matter."

**Alex**: That sounds reasonable in principle. But I have concerns about the team. Not everyone wants to learn a new language. Some people specifically chose Python because they don't want to deal with systems programming concerns.

**Jordan**: That's fair. And I don't think everyone needs to become a Rust expert.

The pricing engine team - the people building performance-critical, correctness-critical systems - they should learn Rust. That's maybe five people.

The data scientists? Keep doing what they're doing. Python, notebooks, experimentation. Their output becomes input to the Rust systems via well-defined interfaces.

The full-stack folks building internal tools? Python's probably still right for them. Fast iteration, good enough performance, familiar tooling.

This isn't about converting everyone. It's about using the right tool for each job. And acknowledging that some of our jobs benefit from Rust's guarantees.

**Alex**: What would you pick for the pilot?

**Jordan**: Something with clear boundaries. Heavy on correctness requirements. Not entangled with the ML stack.

Maybe the rate limiting service? It's relatively isolated. Correctness matters - we can't have it fail silently. Performance matters - it's in the critical path. And it's small enough to be a reasonable pilot scope.

**Alex**: *[thinks]* That's not a terrible choice. It's also something where a bug is embarrassing but not catastrophic. Good for a learning exercise.

**Jordan**: Exactly. We're not betting the company on the pilot. We're testing a hypothesis.

**Alex**: I'm still skeptical. But I can't argue against trying. The CTO's asking us to take simplicity seriously. If Rust is a path to that, we should at least explore it.

What would you need to make this happen?

**Jordan**: A small team. Maybe three people to start. Time - I'm thinking a quarter to build the pilot and evaluate. Support from leadership to treat this as a legitimate experiment, not a side project.

And honestly? I'd want you involved. You'll find the problems I'm blind to. If the skeptic is convinced, the argument is stronger.

**Alex**: *[laughs]* Using me as your test case?

**Jordan**: Using you as quality assurance. If it survives your scrutiny, it might be real.

**Alex**: Fair enough. Write up the proposal. I'll poke holes in it. If it still stands, I'll support bringing it to the team.

**Jordan**: That's all I'm asking.

---

## Post-Conversation Reflection

### What Alex found compelling:

1. The simple vs easy distinction - Python being "easy" but potentially "complex" in Hickey's sense
2. The guardrail programming critique - tests detect but don't prevent complexity
3. The targeted approach - not replacing Python everywhere, using each language's strengths
4. The pilot structure - low risk, data-driven, reversible

### What Alex remains skeptical about:

1. Whether the team will embrace a new language
2. Whether the productivity gains are real or theoretical
3. Whether two languages is actually simpler than one well-used language
4. Whether the learning curve cost is worth the long-term benefit

### What Jordan acknowledged:

1. Rust has its own complexity, especially for newcomers
2. Python's scientific ecosystem is irreplaceable
3. Not everyone needs to learn Rust
4. The pilot could fail, and that would be valid data

### The Path Forward:

A bounded pilot. Real measurement. Data-driven decision.

Not "Rust is better." But "let's find out if Rust serves our simplicity strategy."

---

## Unresolved Questions

1. **Will the compiler-driven development advantage hold for a team, or just individuals?**
   - Jordan believes yes. Alex wants evidence.

2. **Is the learning curve worth it for a team that's already productive in Python?**
   - Depends on how much time is currently lost to Python's implicit complexity.

3. **Can we actually measure "simplicity" or just proxies like bug rate?**
   - Bug rate, time to onboard new team members, refactoring confidence, production incidents.

4. **What happens when the Rust experts leave?**
   - Same question applies to Python experts. Mitigated by documentation, tests, and Rust's self-documenting nature.

5. **Is "peace of mind" a real productivity factor or just a feeling?**
   - Hard to measure. But Jordan's experience suggests it translates to faster, more confident changes.
