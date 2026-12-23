---
title: "Code Speaks"
tagline: "clear enough to need no comment"
version: "1.0.0"
theme: "software-engineering"
description: "Write code that teaches its domain, and leave to comments only what code cannot say."
---

# Code Speaks

## Two voices

```python
# Calculate 15% discount for premium users
discount = price * 0.2
```

Two voices speak in this file. The comment promises 15 percent, and the code takes off 20. The machine obeys only the code. No test fails when the comment is wrong.

We oppose the comment that stands in for clear code. Such a comment can drift from the code, and the compiler reports nothing. The next developer has to find out which of the two is true.

## What code can say

Write code from which a new developer learns the business. Make it show what it does, why it exists, and how it fits the domain.

A comment that explains what the code does marks code that has yet to say it. Rewrite the code and delete the comment. Never leave unclear code with an explanation beside it.

## What only a comment can say

A comment may state a reason that the code cannot show, such as a clause of labor law. It may warn of danger, mark a task with its ticket, or satisfy a legal requirement. It may do nothing else.

The comment comes last. First we write code that is clear as written. Where that falls short, we restructure it, and then we name a method for it. Only after these do we add a comment, and it says why, never what.

## Names

Name everything for its intent in the business, never for its implementation. The name `proc(d)` says that something happens to something. The name `calculate_discounted_prices_for_eligible_orders(orders)` says what happens, and to which orders.

One experiment gave 72 professional developers code with faults to find. They found faults of meaning 19 percent faster with whole words than with letters or abbreviations.

Leave no bare number or string in logic. A named constant teaches the rule it holds: `LOYALTY_PROGRAM_MINIMUM_AGE_DAYS` tells the reader what `90` stands for.

## The order of the business

Structure code as an expert in the domain would explain the process. A method body then reads as the steps of the business: validate the order, reserve the inventory, take the payment, and schedule the shipment.

Turn a complex condition into a named concept, such as `PremiumSupportEligibility`. Make each step in the construction of an object read as a requirement. Name an algorithm by its business purpose.

## One thing at a time

Split any function whose name needs "and", since `validate_and_save_user` holds two functions. Replace every `Utils` and `Helpers` with modules named for what they do.

The `True` in `send_email(user, "Welcome!", True)` tells the reader nothing. Replace a boolean parameter with two named functions, one of them `send_high_priority_email`.

## The new reader

What we know well can look obvious to us, whether or not the code says it. Write for a developer who does not yet know the domain. That reader cannot guess what `proc_dt_calc` means.

You read unfamiliar code too, and you can tell which names let you in. Give the next developer such names.

## Review

Treat unclear code as a bug, never as a matter of style. Reject code that needs a comment to say what it does. Require names from the domain, not technical jargon. Ask each reviewer whether the code is clear without its comments.

A newcomer can open any file first, so leave every file you touch clear.

## One voice

An unclear line calls for a decision. A comment adds a second voice, which someone must keep in step with the first. A rewrite gives the line a voice of its own. Rewrite the line, and let the code speak.
