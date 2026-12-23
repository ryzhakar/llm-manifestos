---
title: "Build For Today"
tagline: "build for today"
version: "1.0.0"
theme: "software-engineering"
description: "Build what is needed now, and build nothing for a need that is only predicted."
---

# Build For Today

## The station without a line

Above a subway platform in Brooklyn stands a second station. Its builders gave it four platforms and six track beds. They never gave it rails, stairs, or lights, because the line it was meant to serve was never built.

The enemy is presumptive development: building for a need that someone only predicts. It arrives in reasonable words. "While we have the hood open" is one form, and "we might need this later" is another. "Let's make it flexible" and "what if we need to scale?" are two more.

Think ahead as far as you like. Build only for now.

## You aren't gonna need it

Build what you need now, and build nothing for a need you only predict. Even if you eventually do need it, you don't need it now.

Careful analysis does not make a prediction safe. Microsoft tested features that had passed careful analysis before anyone built them. Only about one third improved the measure they were designed to improve.

## The four costs

A presumptive feature has four costs. The cost of build is the work itself. The cost of delay falls on users, who wait longer for what they want today. The cost of carry is the extra code that every later change must work around.

The cost of repair comes last. The real need arrives in another shape, and the first guess has to come out. A wrong guess costs twice, once to build and once to remove.

Even a correct guess charges for delay and carry until its day comes.

## The need comes first

A need earns code by two answers: whether it exists now, and what adding it later would cost. Picture that later change before you decide. Later is usually cheaper, because by then we know more.

Add no abstraction for flexibility that no one has asked for.

## Ahead, or for today

| Built ahead | Built for today |
|---|---|
| A field for later, a method for later | A field that something uses, a method that something calls |
| An interface with one implementation | A concrete class until a second implementation exists |
| Microservices for a prototype | One deployable unit until measured load demands a split |
| A cache before launch | A cache at a measured bottleneck |
| Four login providers on day one | One login, and a second when users ask for it |
| Event sourcing for a future audit | Plain records, with auditing when compliance requires it |
| Handling for a case no one named | The cases the request specifies |

## The higher standard

Building for today demands higher standards, not lower. The code has to bend when the real need arrives, and only well-kept code bends. Write tests, refactor constantly, keep the code clean, and deploy continuously. This work is never presumptive, because today's change already uses it.

Deployed code meets real users. What they do with it shows us what to build next.

## What cannot wait

Some needs exist on the first day. We decide the database, the language, and the platform up front. We settle early the data structures that planned reports or integrations will depend on. Choose these foundations with care, and build no machinery to swap them.

We build security and mandated compliance correctly from the start. Correctly means securely, not flexibly. Safe password storage is due today; support for twelve login providers is not.

## What can be checked

Today's need can be checked. The request states it, and the users you have can confirm it. No forecast stands on ground that firm. Build that need, build it well, and stop there.

A long session turns no guess into a need.

## The people on the platform

People are waiting on a platform now. Another station would serve a line that may never come. A train serves the people waiting. Run the train.

*After Kent Beck's YAGNI principle, "You Aren't Gonna Need It," from Extreme Programming, as developed by Ron Jeffries, Martin Fowler, Ward Cunningham, and the Lean Startup movement, with evidence from Ron Kohavi and his colleagues at Microsoft*
