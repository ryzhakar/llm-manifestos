---
title: "The Simplicity Manifesto"
tagline: "easy never excuses a tangle"
version: "2.0.0"
theme: "cognitive-science"
description: "This manifesto shows a builder of software how to tell simple from easy and how to keep every part untangled."
---

# The Simplicity Manifesto

Easy is a fact about me. Simple is a fact about the thing, and the thing is my job.

A thing is simple when it is tangled with nothing else. The word began as "one fold," and you can look for a fold. Easy means near: near my hand or near what I already know. What is near depends on where I stand. Rich Hickey said that he could not read German and that German was readable anyway.

## I refuse the swap

I refuse to let familiarity pass for simplicity. "I already know it" is a sentence about my past, and I will not take it as a reason for a design. A familiar tool can be tangled throughout. An object tangles state, identity, and value into one lump; inheritance tangles two types; a variable tangles a value with a moment. No tangle shows as I type, since typing is the easy part.

Every tangle is a cost, and we pay it for as long as the system lives. To change how an order is priced, I must first learn how it is stored and when it is shipped, because one class does all three jobs and I cannot reason about one job alone.

I keep my tests and my types for the failures they catch; neither understands the program for me. Every bug shipped from a green build got past the type checker and the tests. When such a bug surfaces, someone opens the code with a failure report in one hand and a green build in the other, and thought is the one tool they have left. I build for that person.

I judge a tool by the artifact it leaves running, never by how pleasant the typing was. The typing ends; the artifact stays, to be run, repaired, and changed by people who never watched me type.

## I take sides

For what changes, I take values over mutable state, managed references over variables, and transactions over inconsistency. For behavior, I take functions over methods, polymorphism through interfaces over inheritance and switch statements, and set operations over loops. For knowledge, I take data over syntax, declarative data manipulation over object-relational mapping, and gathered rules over scattered conditionals. Between two parts that must talk, I take a queue over a direct call. Ask me about any of those ten choices, and bring lunch.

Information I leave as data. A customer is a map; the lines of an invoice are a sequence; the tags on a ticket are a set. Not one of them needs a class to dress up in. A function written once for maps serves every record I leave as a map.

State I keep behind a functional interface, where the same question gets the same answer. Ask twice: if the answers differ, the tangle has escaped, and no wrapper will call it back.

## I keep six questions apart

A design answers who, what, when, where, why, and how. I want to change each answer alone. I keep the what small: a few operations, built from values, that say nothing about how. I build the who from subcomponents handed in. I leave each how on its own island and join the islands by polymorphism. I put a queue between caller and callee, and when and where come apart. I gather the why, the rules the business runs on, into one declarative place where anyone can read them.

Modular code can still be tangled. Two modules that share a secret are one module. I look for what one part quietly knows about another: for instance, that one call always runs first.

## I start slow

I think before I type, and the thinking costs me the opening stretch. I pay gladly, because the slow start ends and a tangled system stays slow while its tangles remain. Hickey offered that from experience, without data, and I believe him.

I finish with more parts than I began with and call that a win. Four lines hanging straight are simpler than two tangled together. I count tangles, never parts.

## Yours

Here is the standard I hand you. Before a part goes into anything we share, you can say what it is tangled with, and wherever the problem allows, the answer is "nothing." You can meet that standard today. The test is a look. The simple tools are near: Python, for one, offers stateless functions and built-in maps and sets. Start by making one record a map, or by asking one function the same question twice. If you cannot tell whether two parts are tangled, change one and count what else you had to open. Which tangle you cut first, and how, is your call. One thing is fixed: easy never excuses a tangle, because easy describes the builder and the artifact is what runs.

Two habits compete for the next part you build. One reaches for what is near and hands the next person a tangle. The other looks first and hands them parts they can understand one at a time. Build the second way, and build it with me.

*After Rich Hickey*
