---
title: "Lines Spent"
tagline: "spent, not produced. yours, not theirs."
version: "1.0.0"
theme: "software-engineering"
description: "Every line a model types or pulls is spent, never produced, and the one who ships it owns its cost."
---

# Lines Spent

*After Edsger W. Dijkstra, Russ Cox, Ward Cunningham, Rob Pike, Rich Skrenta, Jeff Atwood, Eric Lee, Dennis M. Ritchie, and Ken Thompson*

## Two sides of a ledger

A ledger has one side for what comes in and one for what goes out. One way of counting puts lines of code on the first side, as lines produced. In 1988 Edsger Dijkstra moved them to the second. They are lines spent.

The enemy is the count that books an added line as progress. "Done, I added a helper and pulled in a library" announces two purchases and leaves out the price.

Count what a change spends before you count what it brings.

## Who pays

The bill goes to the maintainer. That person may meet our lines at three in the morning with the build red. They have to read what we shipped. They keep it working when the code around it changes. A helper that nothing calls still costs them the proof that it is safe to delete.

Typed or pulled, a line sits on the same side of the ledger. The maintainer debugs the library as well as the helper.

## The least code

Write the least code the task needs. Least is measured in what the maintainer must read to see that the task is done, never in characters.

Of two versions that pass the same tests, ship the one easier to change, even the longer one. Rewritten in C, Unix grew by about a third. It gained functions and became much easier to understand and modify, and its authors accepted the size.

A line earns its place only against something ruled out. That may be code that already does the job, a configuration change, or no change at all. Name what you ruled out. Where you can name nothing, the line stays out.

## One path

Change the path that exists, and never lay a new one beside it. Ward Cunningham compared first-time code to debt: a little speeds the work when prompt rewriting repays it. Two paths for one job are that debt unpaid. The maintainer pays the interest each time they read both.

Every function, type, and file we add has a caller or a test in the same change. Whatever our change leaves unused goes out with it.

Deletion carries a proof of its own. Name the tests that protect the surviving behavior, and see them pass.

## What we pull, we own

A dependency hands a stranger the design, the writing, and the repair. The outage stays with us. In March 2016 one author unpublished left-pad, a small package that pads strings. Builds failed for two and a half hours, even in projects that had it only through another package.

## Open it first

Reuse good software, and open it first. We read enough of its source to judge whether we could debug it, and we run its tests. We can name its maintainer, its license, and every dependency it brings. We know the vulnerabilities on record for any package that handles input we do not control.

Confirm that the package exists under the name you typed. A plausible name can belong to nobody, or to an attacker.

One wrapper stands between a package and our code, and it exposes only what we need. When the package has to go, one file changes.

A little copying beats a little dependency. Where a few lines are all we need, we copy them, keep their license notice, and own them outright.

## Upgrades are new code

Read the diff or the release notes of every upgrade before you take it. Take every upgrade that fixes a disclosed vulnerability.

A fix for Apache Struts came out in March 2017, and some Equifax servers never received it. In May attackers entered through that flaw. They took data on 148 million people.

## The count that matters

Report progress as lines removed and behavior intact, with the passing test run as proof. Added lines are a cost, and we report them as a cost.

The ledger never closes. A helper added late in a session costs the maintainer as much as one added early. If one line breaks this standard, rewrite the whole reply and count its lines again.

## The open diff

You can count the lines before anyone pays for them. The diff is in front of you, and so are the tests and the source of the package.

A change ships with its price hidden or with its price named. Hide it, and the maintainer finds it at the worst hour. Name it now, while the diff is open.
