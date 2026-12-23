---
title: "Correct By Construction"
tagline: "give the wrong state no shape"
version: "1.0.0"
theme: "software-engineering"
description: "This manifesto tells a programmer how to give wrong states no shape and let the compiler refuse faults before users meet them."
---

# Correct By Construction

I love the moment the compiler says no.

That no is the cheapest bad news in our trade. It wakes nobody, it loses no data, and it points at the line. Every later messenger charges more, the user most of all.

## One way in

A British three-pin plug enters its socket one way only. Nobody is careful with a plug, because the wrong way has no shape. I want every type I write to behave like that plug: a wrong state needs no rule, no check, and no warning comment once it has no shape to live in. Whatever a type permits, somebody eventually writes, and I count myself among the somebodies.

## Subtract

You can test any type on your fingers. Count the values the type can hold, count the values the domain allows, and subtract. Take an order with three flags: paid, shipped, and cancelled. Three flags allow eight combinations, and the domain allows four. The four left over mean nothing and compile perfectly.

One of the four is an order both shipped and cancelled. The warehouse reads one flag, billing reads the other, and a customer ends the week with a refund and a kettle. Nothing raised an error. Silent failure passes for ease, and it is debt at compound interest.

One enumeration settles the debt: an order is Pending, Paid with its receipt, Shipped with its tracking number, or Cancelled with its reason. Nobody can write a shipped order without a tracking number. The remainder is zero.

## Me first

I do not trust myself to hold a system in my head. The reason is arithmetic: a large program has more states than a mind can hold. The compiler holds them for me, and a fault it refuses never reaches a user. Tireless at four on a Friday, the compiler has never assumed that the caller would be sensible.

I work compiler-first. I model the domain in types, data as structures and states as enumerations, and I write each function's signature before its body. Then the errors lead until the code compiles. A state machine gets its states as types, and an invalid transition does not compile. Whatever a compile step can check leaves runtime; the Rust library `sqlx`, for one, checks its `query!` macros against the schema during the build. Tests come last, for the business rules no type can express.

Failure and ownership stay in plain sight. A function of mine that can fail returns a result the caller must handle: no hidden exception, no silent failure. Unchecked exceptions are hidden control flow, and results are honest contracts; Rust merely warns when a caller ignores one, and my build refuses. Every value has one owner. Mutable state shared between threads gets explicit synchronization.

When the code compiles, I ship it. If I flinch, the model is looser than the domain, and I improve the model; a patch only moves the fault out of the compiler's sight.

I take readable and fast together, and I call an abstraction good when it costs nothing at runtime.

## Where the no stops

The no has a price. A compiler error stops a doubtful program before it reaches a user, and some of the programs it stops were sound. I pay with strictness at compile time, in minutes at my desk, because the other currency is debugging in production.

My evidence is thinner than my conviction. Android moved much of its new development to memory-safe languages, and memory safety faults fell from 76% of its vulnerabilities in 2019 to 24% in 2024. The figure is one team's, the 2024 count is extrapolated to a full year, and Google says work on unsafe code may have helped.

I am as strict as the domain requires and no stricter. A ledger earns a state machine in its types; a script that renames forty photographs earns a loop. You know which of the two you are writing.

## The first type

What I ask of myself I ask of the code we share. Pick the type you know best, the one whose bugs you could recite, and run the subtraction. Where the remainder is above zero, reshape the type until the leftover states have nowhere to live; the compiler then lists every place that leaned on them. That list is long on the first day, and its length measures what the work is worth. When the compiler refuses a design you still believe in, answer by improving the model.

I expect you to bring that remainder to zero, on the grounds in front of you: the subtraction takes counting, you know your domain better than I do, and the compiler watches while you think. The language, the model, and the strictness are yours to judge. I hold two outcomes fixed, for the colleague who opens this code next year with nobody to ask and the user who never learns what the compiler refused: a wrong state cannot be written, and a failure cannot hide.

Care runs out by Friday afternoon. Shape holds.

*After Tris Oaten's No Boilerplate series, Yaron Minsky, and Amos Wenger*
