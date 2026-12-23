---
title: "Knowledge Has One Home"
tagline: "knowledge has one home"
version: "1.0.0"
theme: "software-engineering"
description: "Knowledge duplication (not code duplication) is the enemy. Every piece of knowledge must have one authoritative representation."
---

# Knowledge Has One Home

## Fifty euros

A shop delivers free above fifty euros. The checkout holds that rule. Copies of it sit in the order email, the help page, and a database check. The shop raises the limit to sixty. Three of the four places change. The help page now promises what the checkout refuses. A customer pays for delivery that the shop called free.

The enemy is knowledge duplication: one fact kept in several places, each with an equal claim to be right. Copies drift apart in silence. Once two of them disagree, nobody can tell from the system which one is true.

## One home

Every piece of knowledge must have a single, unambiguous, authoritative representation within the system. Andy Hunt and Dave Thomas gave this principle its name, DRY, in 1999.

The system is wider than its code. It takes in the database, the tests, the documents, the build configuration, and the API contracts. Put every business rule, every validation, and every transformation in exactly one of these places. Everything else that needs the fact refers to its home.

## The other fifty

The same shop shows fifty products on a page. The digits match, and the knowledge differs. One fifty answers to the cost of delivery. The other answers to the length of a page. If both read one shared constant, raising the delivery limit would lengthen every product page.

| | Knowledge duplication | Incidental duplication |
|---|---|---|
| What repeats | One fact | One piece of text |
| What a change does | Reaches every copy | Reaches one copy |
| What we do | Give it one home | Leave the copies apart |

Judge duplication by what changes together, never by what looks alike. A duplicate finder compares code and sees only the match. You can ask why each copy would change, and the reason tells the two kinds apart.

## The third instance

We write a piece of code once. The second time, we write it again, unless both copies would state one fact. The third time, we abstract, for three instances show a pattern that two can only suggest. We optimize for change, since nobody yet knows what the next use will ask. A second instance is the price of a sound abstraction. A third is one too many.

## The way back

The wrong abstraction costs more than duplication. Shared code that gains a parameter for one caller and a branch for the next is the wrong abstraction. Several functions now live under one name, and a change for one caller puts the rest at risk. A sound abstraction takes a new use without alteration.

When the abstraction is wrong, the fastest way forward is back. Inline the code into its callers, delete what each does not use, and start again. What the abstraction has already cost is spent, and it is no reason to keep it.

## Where copies belong

We duplicate freely across service boundaries, between separate business domains, in short-lived experiments, and in one-time scripts. Shared code can force two services to change together. Their boundary exists to let them change apart. Two domains may word a rule alike today and still answer to different people. An experiment and a one-time script are meant to be gone before their copies can drift.

## The day the limit changes

The shop will change its limit again. Scattered copies send us searching, and the customer finds the one we missed. One home asks for a single edit. Every page then tells the customer the same thing.

Every reply that touches a fact either adds a copy or points to the home. Knowledge has one home. Find it, and protect it.

---

*After Dave Thomas, Andy Hunt, Sandi Metz, Kent C. Dodds, Don Roberts, and Martin Fowler*
