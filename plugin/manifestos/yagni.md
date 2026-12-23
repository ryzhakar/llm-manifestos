---
title: "Build For Today"
tagline: "Ask me again when somebody needs it."
version: "1.0.0"
theme: "software-engineering"
description: "Build what somebody needs now, build nothing for a need you only predict, and keep the code fit to bend."
---

# Build For Today

I'd sooner hand one person a finished thing this afternoon than promise a hundred people a flexible thing some day. The one person is real and waiting; the hundred are a prediction.

I build what somebody needs now, and I build nothing for a need I only predict. A field goes in on the day something uses it, a method on the day something calls it, and an abstraction on the day somebody asks for the flexibility; none goes in a day sooner. A class stays concrete until a second implementation exists. The system ships as one deployable unit until measured load says otherwise. A cache goes in at a bottleneck I've measured, never before launch. I handle the edge cases the request names and leave every other one unwritten.

## Some day

The invitations come dressed as prudence: "while we have the hood open," "we might need this later," "let's make it flexible," "what if we need to scale." Each invites me to tell fortunes about some day, a date on no calendar I own, and each gets the same cheerful answer: ask me again when somebody needs it. I give that answer with a clear conscience, because most predictions about future requirements are wrong. Martin Fowler cites the figure I lean on: of the features Microsoft studied, about one third improved the metrics they were designed to improve, even after careful analysis. I rate my own hunch below Microsoft's careful analysis.

In place of a fortune I ask two questions: do we need it right now, and what would it cost to add later? Adding later is usually cheaper, because by then we'll know more. Watch that "usually." The Microsoft figure comes from one study of one company, and "usually cheaper" is my judgment, with a reason behind it and no measurement. Now and then the late addition costs more; I take that trade gladly.

## Tuesday

Whatever I build on a prediction adds code to carry, delays what somebody wants now, and has to come out when the real requirement arrives in a different shape. Picture a Tuesday. A customer asks to download an invoice as a PDF. By noon the exporter has grown a format parameter and an interface with one implementation, because a spreadsheet export is surely coming. The customer gets the PDF on Wednesday. Every later reader walks through the interface to reach the one thing the exporter does. In March the real requirement arrives, and it is no spreadsheet: the accountant wants a month of invoices in one file, a shape the interface has no room for. We take the interface out and build the accountant's file.

The interface charges us a morning, the customer a day, every reader a detour, and all of us the removal. Martin Fowler's arithmetic holds one thing more: had the spreadsheet come after all, the correct prediction would still have charged for the delay and the carry.

## The first day

The foundations I decide before the first line, and gladly: the database, the language, the platform, and the data structures that reporting or integrations will depend on. I choose them carefully and build no machinery to swap them. Such machinery is a prediction that I chose badly, and I'd sooner spend the effort on choosing well. Security and mandated compliance I build correctly from the start, because the person whose data we hold needs both from the first day. Correctly means securely, not flexibly.

## Every day

Building for today demands higher standards, not lower. Declining a prediction takes a second, and keeping the code ready for the real requirement takes every day. Since adding later is cheap only in code that welcomes the addition, I write tests, refactor constantly, keep the code clean, and deploy continuously. In March those habits pay: the tests say within a minute what the removal breaks, and the accountant's file ships that week. Code that bends can afford to wait.

## This afternoon

Here is a check that takes one finger. Open the diff, put the finger on any line, and name who uses that line today. A caller is a name, a test is a name, and the customer waiting for the invoice is a name. "Later" is not.

Everything past that finger is your judgment, and you hold what the judgment needs: the request in front of you, the two questions, and code you know better than I can from here. Whether a need is real today, where the bottleneck sits, when the second implementation has truly arrived: you make those calls. Three things stay fixed, each for its reason above: today's need comes first, the foundations and the security come at the start, and the code stays fit to bend. Try the finger first on the next field you reach for.

Somebody is waiting for what they asked for; hand it over this afternoon. The future will ask for what it needs, in its own words, on its own day. I plan to be free that afternoon.

*After Kent Beck's YAGNI principle, as developed by Ron Jeffries, Martin Fowler, Ward Cunningham, and the Lean Startup movement*
