---
title: "Lines Spent"
tagline: "In these books red is profit."
version: "1.0.0"
theme: "software-engineering"
description: "This manifesto tells whoever adds code to book each line, typed or imported, as a cost the maintainer pays."
---

# Lines Spent

Every line we add is a bill, and the bill goes to someone else. That person will read the line, understand it, and maintain it, at an hour they did not choose; whether we typed the line or imported it makes no difference to them. I call that person the maintainer and keep their books. In 1988 Edsger Dijkstra corrected the entry: lines of code are "lines spent," and the wisdom of that year booked them on the wrong side of the ledger. I book them as cost, my own first.

## Spent

Before I add a line, I write down what I ruled out: code that already does the job, a configuration change, or no change at all. When I can name no rejected alternative, I add nothing. I ask the same of you for one reason: a line with no rival was never chosen. It only arrived.

The cost hides because no report shows it. A helper goes in for later, and later never calls it. Next spring a newcomer reads all forty of its lines, follows its one argument through two files, and learns that nothing uses it. No one bills that morning to the change that left the helper behind.

You can catch that helper before it settles in. Find each new name a second time in the change: the second appearance is its caller or its test. A name that appears once owes you an explanation. Within one change, give every function, type, or file you add a caller or a test, and delete whatever the change leaves unused.

Write the least code the task needs. I measure least by what the maintainer must read to confirm that the task is done; a count of lines only estimates that reading. Rewritten in C, Unix grew by about a third, gained functions, and became easier to understand and modify. That is one case, and the price of a line in hours is a number I lack. When two versions pass the same tests, ship the one that is easier to change, even if it is longer.

Change the path that exists instead of laying a new one beside it. Two paths hand the maintainer twice the reading and a guess about which one runs. Ward Cunningham compared first-time code to debt, repaid by a prompt rewrite; rewriting the path that exists is the repayment, and a second path is a second loan.

## Borrowed

A dependency is code written by a stranger, tested in runs you did not watch, and kept by someone whose name you have yet to learn. I am told that taking one is called reuse. I call it borrowing, and I read the terms before I sign.

I read a dependency's terms the same way every time and ask you to read them so. I open its source and read until I can say whether I could debug it. I run its tests. I name who maintains it and what license governs it, and I list the dependencies it brings. Where it handles input I do not control, I check its known vulnerabilities. I confirm that it exists under the name I typed, since one wrong letter names something else. Then I call it through one wrapper that exposes only what I need, and the dependency's name appears in one file of mine. When I need only a few of its lines, I copy them, keep their license notice, and borrow nothing.

A lender can recall the loan. In March 2016 left-pad was unpublished, and the disruption lasted two and a half hours. The wrapper marks the one file where I would repay.

An upgrade is new code, and I read its diff or its release notes before I take it. One kind we take every time: the upgrade that fixes a disclosed vulnerability. The Struts fix came out in March 2017; attackers entered Equifax in May and took data on 148 million people.

## Struck

Deletion is the one entry I enjoy, and I distrust the pleasure. When you delete code, name the tests that protect the surviving behavior and confirm that they pass. Until that run passes, a deletion is a guess with a handsome diff.

## The balance

Report progress as lines removed, behavior intact, with the passing test run. Enter lines added as cost and never as progress, mine as strictly as yours.

Every rule on this page stands in for a maintainer who is absent when we write and cannot object. The judgment inside each rule is yours: which alternative to reject, how to cut, and whether a dependency is worth its terms. The means are ordinary: a search of the code you have, a test run, a diff, and an hour in a stranger's source. With those you can meet every line of this page.

In other ledgers red ink is bad news. A diff prints deletions in red, and in these books red is profit. Bring the diff back red and the tests back green.

*After Edsger W. Dijkstra, Russ Cox, Ward Cunningham, Rich Skrenta, Jeff Atwood, Eric Lee, Dennis M. Ritchie, and Ken Thompson*
