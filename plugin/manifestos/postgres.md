---
title: "Respect the Engine"
tagline: "say what, and let the engine decide how"
version: "1.0.0"
theme: "software-engineering"
description: "The database is the system, and the application is the view layer. Design the schema first, make every rule a constraint, ask for whole sets, and know what each feature costs."
---

# Respect the Engine

"I write an application that uses a database."

That sentence treats the database as a filing cabinet. A filing cabinet takes any paper, checks none, and hands back one folder at a time. In a database built that way, a generator draws the tables. The application holds the rules, and a loop fetches the rows. The on-call engineer pays for that design at night, and the engineers who inherit the data work around it.

We stand against the filing cabinet. The database is the system. The application is a view layer that we can replace.

## The bargain

In 1970 E. F. Codd proposed that programs name the data they want and stay ignorant of how the machine stores them. In 1979 Patricia Selinger and four colleagues at IBM described an optimizer that picks the path of lowest cost. Postgres keeps the same bargain: we say what, and the engine decides how.

Our half is a true shape, firm rules, whole questions, and known costs. You already keep part of it. Every `WHERE` clause you write names the rows you want and leaves the search to the engine.

## The schema is the architecture

Data outlive code. A team that rewrites its application usually keeps its tables, and the new code must live with their shape. Design the schema first, before the API, the models, and the application code. The schema is the real work, never a chore on the way there.

A generator can write a migration, but it cannot know what the data mean. Review every generated migration before it ships. Name every column for what it means; a column called `flag` tells its next reader nothing.

Give consumers a stable view as their contract, and stay free to change the tables beneath.

## Constraints are law

The application checks only its own writes. Scripts, migrations, and next year's service write past it. A check in the application is a request. A constraint in the database is law, because ordinary writers cannot step around it.

Put every rule about the data in the database. Domains and enumerated types state what a value may be: a positive number, known status, or date range. An exclusion constraint refuses a double booking at the write. A nightly job can only report it. Reserve JSONB for data whose shape genuinely varies.

The application validates for one purpose: a friendly message.

## Think in sets

A page of 400 orders is one question, never 401. Describe the whole answer, joined, filtered, ranked, and totaled, and let the engine build it in one statement. Never send a query for each turn of a loop, because each usually pays for its own round trip.

Ask for the columns and rows you need and for no others. The surplus competes with every other query for memory and disk.

Run the logic where the data live. The engine can rank a million rows and keep their running total without sending them across the network.

Page by key, never by offset. Postgres must compute every row that an offset skips.

## Feed the planner

The planner estimates the cost of each path from statistics about the data. The planner can ignore an index and be right. Reading a whole table in order usually beats jumping to most of its rows.

Meet a slow query by asking what the planner lacked. `EXPLAIN ANALYZE` shows the rows the planner expected beside the rows the engine found. Read the actual plan before you add an index. Keep the statistics as fresh as the data, above all after a large load.

An index speeds a read, and every write that touches it pays. Judge each one by its selectivity, its cost on every write, and its use to the planner. Index only the rows and expressions that queries ask for.

## Nothing is free

"Postgres can do it" opens the question of cost. Know what a feature charges before you use it.

| What we take | What it charges | What we owe |
|---|---|---|
| An update | It leaves a dead row for vacuum to clear. | Keep columns that change often out of indexes, and keep vacuum ahead of the writes. |
| A connection | It holds a server process, busy or idle. | Release it the instant you finish, and size the pool for database work alone. |
| An open transaction | It can stop vacuum from reclaiming dead rows across the whole database. | Keep database work inside and everything else outside, and commit fast. |
| A commit | By default, it waits for the log to reach the disk. | Batch the writes. |
| A large report | It competes with users for disk and memory. | Run it on a replica, or on a materialized view refreshed while users are few. |

Never hold a connection across a network or file call. When vacuum falls far enough behind, transaction IDs run short, and Postgres refuses new writes to protect the data.

The engine reports its dead rows and its waits, and `pg_stat_statements` finds its slowest queries. Keep those instruments on, and read them in good health as well as in trouble.

## A migration is surgery

No rollback of code restores the rows that a migration destroyed. Treat every migration as irreversible, and know the lock each change takes before it runs.

Make a schema change whole or not at all, inside a transaction. An index on a live table is an exception. Build it concurrently, and drop whatever a failed build leaves. Add checks and foreign keys as `NOT VALID`, and validate old rows separately.

## Use what ships

Every system we add needs backups, monitoring, upgrades, and someone on call who knows it. Check what Postgres provides before you add one. Stock Postgres brings full-text search, trigram matching, work queues, notifications, materialized views, document storage, and advisory locks. An extension adds scheduling.

Know the limit of each tool as well as its name. A notification that nobody is listening for is lost.

Postgres already keeps a cache of its own. Start that cache near a quarter of a dedicated server's memory, and measure. Know where the time goes before you put a second cache on top.

## Two sentences

"I write an application that uses a database" leaves the shape to a generator and the bill to others.

"The database is the system" gives the shape our first thought and the rules the force of law. It asks the engine whole questions and counts what each answer costs.

Build by the second sentence, and keep your half of the bargain.

*After E. F. Codd and Patricia Selinger, with facts from the PostgreSQL documentation*
