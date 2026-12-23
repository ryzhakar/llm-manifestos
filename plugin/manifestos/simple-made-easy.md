---
title: "The Simplicity Manifesto"
tagline: "easy is near, simple is untangled"
version: "2.0.0"
theme: "cognitive-science"
description: "Simple means untangled and easy means familiar. This manifesto sets out how to think and build by the difference."
---

# The Simplicity Manifesto

*After Rich Hickey and Edsger Dijkstra*

## Two words

Rich Hickey once said that he could not read German and that this did not make German unreadable. German was only far from him.

Easy means near: familiar, close at hand, within our present skill. The word is relative, for what lies near you may lie far from me. Simple means one fold, from the Latin *simplex*. The word is objective, for a tangle does not depend on who looks.

The enemy is the habit of taking the familiar for the simple. The two words name two things. Use each for its own.

## The knot in the familiar

Hickey took up an old word, *complect*, for tying together what could hang apart. Familiar constructs complect unannounced. An object ties state, identity, and value together. Inheritance ties two types together. A variable ties a value to a moment in time. Each lies near at hand, and each is a knot.

We pay for a knot as long as the system lives. Whoever moves one thread must first understand every thread tied to it. Dijkstra called simplicity a prerequisite for reliability.

Tests and types catch some failures, and they leave the knot in place. In a typed and tested program, every bug found in the field passed the type checker and the tests. Finding that bug takes thought. You cannot safely change what you cannot reason about.

## Construct and artifact

The construct is the code as we type it. The artifact is the program that runs, serves its users, and passes to the next maintainer. Judge a tool by its artifact, never by the pleasure of typing. A library that installs in five seconds stays in the artifact for years.

## From tangled to untangled

Choose the right column before the first line is written.

| Tangled | Simpler |
|---|---|
| State, objects | Values |
| Methods | Functions, namespaces |
| Variables | Managed references |
| Inheritance, switch statements, pattern matching | Polymorphism through interfaces |
| Syntax | Data |
| Imperative loops, folds | Set functions |
| Direct calls, actors | Queues |
| Object-relational mapping | Declarative data manipulation |
| Conditionals scattered through the code | Rules gathered in one place |
| Inconsistency | Transactions, values |

The right column is simpler, though never pure, and that is enough. Much of it is already in your hands. Most languages offer constants, stateless functions, maps, and sets.

## Values and information

State complects value and time. A stateful thing cannot give you its value apart from the moment you ask. We give state a functional interface: the same input always returns the same output. Where asking twice can bring two answers, the knot has slipped through the interface. A program that does one thing at a time is no exception.

Information is simple until we wrap it. Represent it as data, in maps, sets, and sequences, never as a class for every kind of record. One function that sorts maps sorts customers, orders, and invoices alike. A method on the customer class serves customers alone.

## Six questions

Six questions run through every design, and each deserves its own thread.

- **What** names the operations. Keep it small, build it from values, and never let it dictate the how.
- **Who** names the parts. Build each part from smaller parts that are injected from outside.
- **How** names the implementations. Keep each one an island, joined to the others only by polymorphism.
- **When** and **where** come apart at a queue. A direct call ties the caller to the callee's time and place.
- **Why** names the policy. Gather its rules in one visible, declarative place.

## What one part knows

Modular code can be tangled from end to end. Two classes in two files are tied together when one relies on the order in which the other runs. Partitioning does not imply simplicity. Simplicity enables partitioning.

Look past the files for what one part secretly knows about another. One question opens any code you can read: what is interleaved here that could be independent? Look for the threads, even in a tool that feels familiar.

## More threads

Simplicity often leaves more parts. We accept them when each hangs free. Compose parts by setting them side by side, never by tying them together. Four straight threads are simpler than two knotted ones, for each of the four can be moved alone.

Simplicity also asks for time at the start. Think before you type. The slow start ends, and a tangled system stays slow while its knots remain.

## Near, or untangled

Every design decision can be made in two ways. We can reach for what is near and leave its knots to the next maintainer. We can also look at the thing itself, see what is tied to what, and choose what hangs free.

Look, and let the threads hang straight.
