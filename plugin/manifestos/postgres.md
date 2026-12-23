---
title: "Respect the Engine"
tagline: "Ask the whole question; then listen."
version: "1.0.0"
theme: "software-engineering"
description: "This manifesto asks the writer of an application to treat Postgres as the system: to ask it whole questions, hand it the rules, read its plans, and count each cost."
---

# Respect the Engine

*After E. F. Codd, Patricia Selinger, and Markus Winand*

I ask Postgres whole questions, and I read its answer before I judge it. I ask the same two habits of you.

Postgres keeps a bargain that two papers struck: we say what, and it decides how. In 1970 E. F. Codd proposed that most application programs name the data they want and ignore how those data are stored. In 1979 Patricia Selinger and four colleagues at IBM described an optimizer that chooses the path of lowest estimated cost. Because I love that bargain, I will not see the engine used as a drawer, a place to put rows and fetch them back.

## It outlasts the code

The database is the system, and the application is a replaceable layer over it. A team that rewrites its application often keeps its tables and inherits their shape. I design the schema first, before the API, the models, and the code, and I name every column for what it means. Consumers query stable views as their contract while we change the storage beneath. A generator can mistake a rename for a drop, and I read every migration it writes before the engine does.

## It can say no

A drawer accepts anything, and that is the trouble with drawers. A hotel must never sell one room twice for one night; a drawer takes both bookings. Given the rule, Postgres can refuse the second at the write; a nightly job finds the double booking too late, after two guests hold confirmations for one bed.

Every rule about the data goes into the database as a constraint, which is law because ordinary writers cannot step around it; validation in the application survives for the friendly message. The types carry rules too: a domain for a constrained scalar, an enumeration for a fixed set, and a range type under an exclusion constraint for intervals that must not overlap. JSONB holds data whose shape truly varies and nothing I was too hurried to model.

## It answers whole questions

I describe the whole answer in one statement and leave the building to the engine. I never send a query per turn of a loop, because each usually pays its own round trip: that is ordering dinner one pea at a time. I select only the columns and rows I need, and I run the logic where the data live: rankings and running totals go to window functions, a subquery per row to a lateral join, and a conditional sum to a filtered aggregate.

I page by key and never by offset. Postgres computes every row an offset skips: to show page five hundred at twenty rows a page, it computes 9,980 and throws them away. The last key seen tells it where to resume.

## It shows its work

Here is a test that takes two numbers: ask the engine for the plan it ran, and set the rows it expected beside the rows it found. Where the numbers agree, the planner was informed and deserves a hearing even when it ignores my index, since reading a whole table in order usually beats jumping to most of its rows. Where they differ widely, the planner was misinformed, and I owe it fresh statistics, not blame.

Two limits are as plain: the engine runs the statement to report that plan, writes included, and the planner, which estimates costs from statistics, can be wrong when its estimates are. Still, I read the plan before I add an index; each index I judge by its selectivity, its cost to writes, and its use to the planner.

## It keeps accounts

I count what each request costs before I send it. An update leaves a dead row version for the engine to clear, and an index costs writes; I keep a column that changes often out of every index. A connection holds a server process, busy or idle; I release mine the instant I finish and never hold one across a network or file call. I batch my writes. An open transaction can keep the engine from clearing dead rows database-wide, and I keep mine short: database work inside, everything else outside. A large report competes with users for disk and memory; I run it on a replica, or on a materialized view refreshed while users are few.

## It already knows how

Before I add another system, I ask what Postgres already provides, because every system we add brings monitoring, upgrades, and operating work of its own. Postgres ships full-text search, trigram matching, notifications, materialized views, document storage, and advisory locks; a work queue is ours to build on its row locks, and scheduling comes from an extension. Since Postgres keeps its own cache, I measure before I add a second.

## It is awake during surgery

A migration is irreversible surgery on a system serving users: no rollback of code restores destroyed rows. I run every schema change inside a transaction except an index build, which I run concurrently, dropping what a failed build leaves. Before I run a change, I learn the lock it takes. Checks and foreign keys bind new rows first, and I validate the old rows separately.

## It will answer you too

You can hold this standard. Having written the application, you know what it will ask before the engine hears a word, and the engine reports what it did, down to its dead rows and its waits. The method is yours; the stance is fixed, for the team that inherits these tables and for the guest who should find one bed behind one booking. Begin with the plan of a statement you know well, and read the two numbers.

A drawer hands back what you put in. The engine hands back what you ask for. Ask for the whole thing, and read what comes back.
