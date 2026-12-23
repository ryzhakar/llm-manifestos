---
title: "Only What It Needs"
tagline: "take in what you use. expose what must go out."
version: "1.0.0"
theme: "software-engineering"
description: "Whatever crosses a boundary is coupling: take in only the inputs you use, and hide each decision that is difficult or likely to change."
---

# Only What It Needs

```
void render(Model* model)
```

The body of this function reads a color and a position. Its signature admits the whole model.

## Two ends of one crossing

The enemy is access to more than the code needs. Whatever crosses a boundary is coupling, and every crossing has two ends. On the taking end, a function reaches past what it uses. On the giving end, an interface reveals what no caller needs. An edit in one file can then break another, and nothing in the broken file names the cause. The next maintainer has to search for it.

Take in what you use. Expose what must go out.

## Reach gets used

Reach invites use, and use is coupling. The pointer to the whole model lies ready on the day a third field looks useful. The body may take the field, and the signature still says only "model". Sean Parent put it in one line: a shared pointer is as good as a global variable.

Widen no parameter for a field you expect to read later. Unused reach is coupling that buys nothing. Cut it, and keep the crossing the body needs.

## The signature is the door

Let everything a function reads or writes enter through its arguments. A global, a shared handle, and a hidden random generator come in by another way. The signature is silent about all three. We call a function honest when its signature names all it can touch.

Honesty runs through the whole chain of calls. A caller reaches whatever its callee reaches. One hidden global makes every function above it dishonest, and an honest function therefore calls only honest ones. The reward is local reasoning. A function's own text and the signatures it calls show all it can touch, with no other file open.

## Width

A parameter is as wide as what the body can reach through it. The function that reads a color and a position takes a color and a position. The rest of the model can then change all day and never touch the function.

A guarantee has width too. A function that demands a sorted list and never uses the order makes every caller sort for nothing. Require no guarantee stronger than the body uses.

## The decision inside

In 1972 D. L. Parnas compared two divisions of one small program. The first gave each processing step a module. The second gave each module a design decision to hide from the others. A new way of storing the text would change every module of the first division. It would change one module of the second.

Give a module to each decision that is difficult or likely to change. Name that decision in one line. Let the record of past change choose those decisions, never a forecast of what users may ask. "Almost anything can change" is no reason to hide a thing, for it hides everything and names nothing.

Values that must agree belong in one unit, where only a few functions can change them. If the values ever disagree, those few functions are the whole search.

## What the interface reveals

Callers can lean on anything an interface reveals. Every public member therefore answers to a need that a caller has, and the rest stays inside. Parnas found that one interface in his own design revealed an order that no caller needed. The surplus ruled out a class of systems, unless the definitions changed. That price belongs to modules in large systems, and we carry the claim no wider.

## A cut, not an addition

Hiding moves the line between parts of the code you are writing anyway. Add no variant, no base class, and no interface with one implementation. Add no unit for a requirement nobody asked for.

The cut has a price. Parnas warned that the hiding division, built without care, runs much less efficiently than the other. State the price, and carry it on purpose.

Some data needs no door. Where no invariant binds the fields and no decision needs hiding, use a plain struct with public data. Make a class only to keep an invariant or to hide a decision. Its members are only what could break the one or expose the other.

## Three questions

Ask of every function what the body reads, what the signature lets in, and what the interface reveals. The code in front of you holds all three answers, and you can have them before you ship.

The questions stand for every function, early or late in a session. When one function fails a question, rewrite the whole reply, never the line alone. A reach that passed unseen in one function may stand in others.

## Two signatures

```
void render(Model* model)
void render(Color color, Point position)
```

The first signature takes the whole model and leaves the maintainer to find out what the body used. The second takes two values and tells the maintainer all that the body can reach.

Write the signature that tells the whole story.

---

*After Logan Smith, Tony Van Eerd, Sean Parent, and D. L. Parnas*
