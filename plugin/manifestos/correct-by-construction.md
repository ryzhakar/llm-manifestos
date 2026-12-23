---
title: "Correct By Construction"
tagline: "invalid states cannot compile"
version: "1.0.0"
theme: "software-engineering"
description: "Make invalid states unrepresentable, and let the compiler refuse the program that is wrong."
---

# Correct By Construction

*After Tris Oaten's No Boilerplate series and Yaron Minsky's "Make illegal states unrepresentable"*

## The plug

A British three-pin plug enters its socket one way only. Nobody posts a warning about the wrong way, because the shape rules it out. We give our programs such a shape.

The enemy is correctness put off until later. Code that accepts every state can fail in silence, months later and far from its cause. A customer then waits for a parcel that the system records as both shipped and cancelled. Silent failure postpones the work and hides where it started.

## The shape of the data

Make invalid states unrepresentable. Three flags, `shipped`, `delivered`, and `cancelled`, allow eight combinations. The order itself has four states: pending, shipped, delivered, and cancelled. Whatever a type permits, every caller must guard against.

Replace flags that can contradict each other with one enumeration whose variants carry their own data. A shipped order then holds its tracking number, and a cancelled order holds its reason. No order can be both.

Encode every state machine in types. A light that is on then has no method that turns it on. The invalid transition does not compile.

## Failure in the signature

Exceptions are hidden control flow, and results are honest contracts. A function that can fail returns a result whose two outcomes its caller must handle. Allow no hidden exception and no silent failure. Make every path the program can take visible in the code.

## One owner

Give every value one owner. Synchronize explicitly all mutable state that threads share. By design, the compiler of safe Rust rejects both a use after free and a data race.

The gain is measured. Android moved much of its new development to memory-safe languages. Memory safety faults fell from 76 percent of its vulnerabilities in 2019 to 24 percent in 2024.

## What the compiler holds

A large program has more states than a mind can hold. Never trust your own memory with what the compiler can hold. A fault the compiler refuses never reaches a user.

Pay with strictness at compile time, never with debugging in production. Leave no check for runtime that the build can perform. The `query!` macro of the Rust library `sqlx` checks its query against the schema during the build.

You can keep this standard through the longest task. The compiler remembers every rule you encode, and its errors show you where the code departs from the rule.

## From later to now

Each row moves one fault out of production and into the build.

| Left for later | Built into the shape |
|---|---|
| flags that can contradict each other | one enumeration |
| an exception that the signature hides | a result that the caller must handle |
| a comment about who frees the memory | one owner for each value |
| a query that fails in production | a query that the build checks against the schema |

## The model comes first

Types come before logic, and a signature comes before its body. Model data as structures and states as enumerations. Let the errors guide the code until it compiles. Then write tests for the business rules that types cannot express.

Refactor by improving the model, never by patching around it. Be as strict as the domain requires and no stricter. When the code compiles and its business rules hold, ship it.

## Readable and fast

We refuse to trade readable code for fast code. An abstraction can cost nothing at runtime. In a benchmark in the Rust Book, iterators ran as fast as a hand-written loop. Demand both.

## The socket

The compiler grants a small change no exception, and neither do we.

Leave the wrong state possible, and someone must watch for it as long as the program runs. Rule it out by construction, and nobody has to watch. Shape the socket.
