---
title: "Only What It Needs"
tagline: "A signature is a promise. Keep it."
version: "1.0.0"
theme: "software-engineering"
description: "Functions keep their signatures, and every module or class names the decision it hides."
---

# Only What It Needs

*After Logan Smith, Tony Van Eerd, Sean Parent, and D. L. Parnas*

I read a signature as a promise. `total(cart)` tells me that the cart decides the total, and I build on that word, since the signature is the one line a caller must read.

Before I ask for your promise, I owe you mine. This page takes one function you wrote this week and the module around it. It hands both back with three questions you can answer by looking, and it reads nothing else of yours.

## Saturday

On Friday the test for `total(cart)` passes. On Saturday it fails, code and cart unchanged. Three lines in, the body asks the system clock for the day, since weekends carry a discount. The signature says "the cart." The body means "the cart, and whatever day this machine believes it is." Whoever debugs the failure trusts the signature and searches the cart all morning.

The repair, `total(cart, today)`, costs seven characters and buys a test that can choose its own Saturday.

## The taking end

Whatever crosses a boundary is coupling, and a function's first boundary is its signature. Read and write only what enters through the arguments: no global, no shared handle, and no random generator outside the signature. Call no function that reaches outside its own signature, because the caller inherits the callee's reach. Let the clock in once, at the top of the program, and pass it down by name. If the honest signature runs long, believe it: it is counting what the body uses.

Take a parameter no wider than the fields the body reads, and cut the rest, for unused reach is coupling for nothing. A function that takes a whole `Customer` to read one email address has been handed the house keys to fetch the mail. Widen no parameter for a field you expect to read later. Require no guarantee stronger than the body uses: a body that only walks its items needs no sorted array. Sean Parent said that a shared pointer is as good as a global variable. I call the shared pointer a global with a parameter name.

## The giving end

A module's boundary is its interface, and there the rule faces outward: reveal only what callers need. In 1972 D. L. Parnas compared two divisions of one program, by step and by decision. A new way of storing the text would change every module of the first division. It would change only one module of the second. Mind the "would": he reasoned about that change and reported making none. One interface in his design revealed a needless order and restricted the systems one could build. I carry the larger argument, that revealing more forecloses whole classes of systems, to large systems and no wider.

## One line

**Every module or class says, in one line, which decision it hides. A unit whose line cannot be written hides nothing.**

`TextStore` hides how the text is stored. When the best line for `OrderManager` is "it manages orders," the unit is a folder with a constructor.

Give a module to each difficult decision and to each decision likely to change, and name the likely ones from recorded variation in use. Past change can show which decisions those are, though not in every system. A forecast of what users may ask often misses. Keep values that must agree, or a structure that several functions keep in step by hand, in one unit only a few functions can change.

## Scissors

One view holds that hiding is something you build: a layer, an interface, or a base class for flexibility. I hold the other side, and gladly. Hide by cutting code you are writing anyway, and add nothing for hiding's sake: no variant, no interface with one implementation, no unit for an unasked requirement, and no base class. Each is a new boundary with no decision behind it. "Almost anything can change" is no trigger; it hides everything and names nothing.

A cut has a cost: `today` now rides in every signature above `total`. Parnas warned that a division by decision, built without care, is much less efficient. State what your cut costs, and carry the cost on purpose.

Where a unit has no invariant to keep and no decision to hide, use public data: a plain struct and no class. A point is two public numbers.

## With the other files closed

You already read with the other files closed: you call `sort(items)` and trust it to sort the items and leave your clock alone. The standard is that trust, paid back to whoever calls you. You can meet it today with no tool but your eyes.

Before you ship, can you understand each function from its own text and the signatures it calls, opening nothing else? Can you write the line for each module and class? Does every public member have a caller who needs it?

How you carry the clock down is your call. The promise is fixed.

I still owe you my own line. This page hides one decision, what may cross a boundary, and its title gives the answer away.
