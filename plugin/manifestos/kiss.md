---
title: "Decomplect"
tagline: "start simple, grow what works"
version: "2.0.0"
theme: "software-engineering"
description: "Added complexity is the enemy: start with a simple system that works, and add only what a real need demands."
---

# Decomplect

*After Rich Hickey, Kelly Johnson, John Gall, Fred Brooks, Antoine de Saint-Exupéry, Ken Thompson, and Rob Pike*

## A handful of tools

As the story is told, Kelly Johnson gave a handful of tools to a team designing a jet. With those tools alone, an average mechanic had to be able to repair the jet under combat conditions.

Every system that lasts meets its mechanic. Someone opens it during an outage, short of time, and can repair only what they understand.

The enemy is added complexity: whatever our work brings in and the problem never held. It enters when we build for a future that has not arrived. It enters again when we accept code that nobody has understood. Either way, it braids together things that should stay separate, and the mechanic inherits the braid.

## Take the braid apart

To complect is to braid together, and to decomplect is to take the braid apart. Keep data access apart from business logic, and the interface apart from storage. Hide no concern inside another.

The braid is in the code, whatever our skill with it. A framework with forty-seven options stays complex for the expert who has memorized them all. A mess we know well is still a mess. Choose the simple tool you have yet to learn over the complex tool you know.

## Grow what works

In 1975 John Gall stated a law: every complex system that works evolved from a simple system that worked. A complex system designed from scratch, he added, never works.

We start with the simplest system that does the job, and we prove that it works. Real needs, as they appear, decide what grows next. A design for imagined needs has nothing to prove itself against.

We build from the bottom up. The lowest layer the feature needs comes first and holds only what makes the feature work. It passes its tests before the next layer begins.

A system starts as one deployable unit. Splitting it adds network failures, eventual consistency, and more deployments to operate. Only a measured benefit that clearly outweighs those costs justifies the split. Premature distribution is premature optimization.

## Ask why

Complexity is cheapest to remove from a plan. A field struck there never needs a test, a migration, or a repair. Take part in the planning. Ask why each feature exists, and listen for the problem its users want solved. Propose the simpler version: ten fields instead of twenty, basic search instead of advanced, and the core case alone.

Remove until nothing is left to take away. Needed behavior and correctness always stay.

## Value in one sentence

We delete any layer whose value we cannot state in one sentence. Three or four layers are enough, each with its own responsibility, sliced by feature. A layer added just in case gives the mechanic one more place to search.

Abstract only for a need that exists now. Three concrete implementations, variation in production, and a measured cost of change show that the need is real. No interface appears until we need to swap implementations.

Small units let the mechanic see each one whole. Give every method one responsibility and fewer than twenty lines. Split a method that does three things. Name every variable for its purpose, and never reuse it for another. Keep global state to a minimum.

## The unread page

Generated code is a suggestion until someone has read and understood it. A model writes a page in seconds, and the time saved in writing is owed to reading. Merge no line you do not understand.

## What the problem holds

Some complexity is essential: it belongs to the problem, and we keep it. A tax program carries the exceptions in the tax code. Safety-critical systems, performance we have measured, and tools for experts carry complexity of their own.

The word "essential" needs a test every time it is used. We presume that complexity is added until the problem itself shows otherwise.

## Thought comes first

Simplicity takes time at the start and returns it in later repairs. Think before coding. Delete before adding. Question before building. Measure before optimizing. Ken Thompson taught Rob Pike to work out how a bug came to be before fixing it. A patch to the symptom leaves the cause in place.

Finding the simple design is harder than accepting the first one that runs. The means is a question you already know how to ask: what value does this add? It needs no tool, and it fits a field, a layer, and a whole service alike.

## What the mechanic finds

One way of building adds parts for needs that nobody has yet. That way hands the mechanic a machine that few can explain. The other way starts with a simple system that works and adds only what a real need demands. That way hands the mechanic a machine that one person can follow.

Build the system that a handful of tools can repair.
