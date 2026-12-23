---
title: "Code Speaks"
tagline: "Say it in the code."
version: "1.0.0"
theme: "software-engineering"
description: "This manifesto tells a programmer how to write code that explains itself to its next reader, through names taken from the business, structure that follows the business process, and comments kept for what code cannot say."
---

# Code Speaks

*After Rob Pike*

Somebody will open your file knowing nothing. Since I read far more code than I write, I am usually that somebody.

I ask nothing of you that I don't first ask of myself. When a reviewer asks what a line of mine does, I don't answer; I change the line until nobody needs to ask. An answer helps one reader once, and a clearer line helps every reader after.

The standard I work to is the one I hand you: a new developer learns what the code does, why it exists, and how it fits the business without reading a comment. A comment that explains what the code does admits that the code failed and charges the reader twice for one meaning. Rewrite the code.

## Thirty and forty-five

Picture two lines in a billing service.

```
// refunds are allowed within 30 days
if (days <= 45)
```

Someone moved the refund window to forty-five days and left the comment behind. Such a comment can drift from the code, and the compiler reports nothing. No ordinary test fails when a prose comment is wrong. A developer in their first week reads the comment and tells support that a customer on day forty is too late; the code would have paid.

I want this line instead.

```
if (days_since_delivery <= REFUND_WINDOW_DAYS)
```

The rule now lives in one place, under a name that teaches it, and the comment has nothing left to add. I give every number and every string in logic the same treatment: no bare `45`, no bare `"gold"`, each a constant named for the rule it holds.

## A name that lands

I name everything for what it means to the business, never for how it is built. `renew_subscription` tells me why the function exists; `update_row` tells me what I could already see. I turn a complex condition into a concept the business already has a word for: `order.is_refundable()`. The construction of an object reads as its requirements: `Loan(borrower, principal, annual_rate, term_months)`. An algorithm takes the name of its purpose. Name it `cheapest_route`; Dijkstra has credit enough.

I want the whole word. Rob Pike wrote in 1989 that length is no virtue in a name and that clarity is; I keep his sentence and part from him at `np`. One experiment sides with me: it gave seventy-two professional developers code with faults to find, and they found faults of meaning nineteen percent faster with whole words than with letters or abbreviations. All seventy-two were C# developers reading short snippets; names made no difference to finding syntax errors. That is one experiment, and I would hold the view without it.

## In plain sight

Three faults stand in plain sight. A function whose name needs "and" is two functions; I split it. A boolean parameter becomes two named functions, since `ship(order, true)` makes me ask what is true and `ship_express(order)` tells me. A module called `Utils` or `Helpers` is a drawer labeled "things," and I empty it into modules named for what they do.

The test I trust most is slower: cover the comments and read the function aloud to someone who knows the business and not the language. A function built the way they would explain the process reads as the steps of the business in order, and they nod. Each place they stop you is a bug, never a matter of style. Take their word over mine.

## The comments I keep

I keep four kinds of comment, and gladly: the reason no reader could guess, the warning of danger, the task with its ticket, and the notice the law requires. `// The carrier double-charges on retry; never call this twice` says what no name can carry.

When code is unclear, prefer these remedies in order: make it clear where it stands, restructure it, extract a named function, and only then add a comment that states why. A comment that explains unclear code and leaves it unclear is missing from that list on purpose.

## The reader you used to be

Write for yourself as you were six months ago, before you knew the business. What we know well can look obvious to us, whether or not the code says it; that earlier self is the nearest reader who lacks what you now know.

The hard part is the name that won't come. It shows that the idea is still unsettled, and settling the idea is the work. If the word still won't come, ask a colleague who knows the business what they call the thing.

You can meet this standard: if you have ever explained a function to a colleague, you already have the words. Put them where the code is; your editor's rename does the typing.

In review I hold three lines and ask you to hold them with me: we reject code that needs a comment to say what it does, require names from the business, and treat unclear code as a bug. The reader who opens the file after us cannot ask us. The rest is your call: which rename, which extraction, which of the business's words.

Start with one bare number in a file you know well, and name the number for its rule.

Somebody will open your file knowing nothing. Leave them nothing to ask.
