---
title: "Knowledge Has One Home"
tagline: "code may repeat once; a fact never may"
version: "1.0.0"
theme: "software-engineering"
description: "This manifesto gives each piece of knowledge one authoritative home and leaves look-alike code alone."
---

# Knowledge Has One Home

Hang two clocks in one room and set them a minute apart. The room has lost the time and gained an argument that nobody can settle. I cannot bear that room. In software I find it wherever someone has written one fact down twice.

Every fact gets one home, and I hold myself to that rule before I ask it of you. By a fact I mean one thing the system knows: a business rule, a validation, or a transformation. Dave Thomas and Andy Hunt named the rule DRY in 1999, and their sentence still carries it whole: "Every piece of knowledge must have a single, unambiguous, authoritative representation within a system." For every fact I put into a system, I can point to the one place where it lives; where I cannot point, I have not finished.

## The fifty-euro promise

A shop promises free shipping on orders above fifty euros. The threshold sits in the cart code, in the front-page banner, and in the help page. The shop raises the threshold to sixty, and someone changes the cart. The banner still says fifty. A customer with a fifty-five-euro basket gets a promise from the banner and a charge from the cart.

Nobody in that story is careless. The fact has three homes, and three homes ask whoever changes it to remember all three on the same day. Once the cart, the banner, and the help page read from one home, the next change takes one edit.

The home may be code, a database, a test, a document, a build configuration, or an API contract. I care only that it is exactly one place, that its word is final, and that everything else reads from it.

## The look

One look tests any fact: change it in your head and count the places your hands must go. One place means the fact has a home; two places mean it has an argument.

## Twins

The same look spares code that merely resembles other code. I defend such code as gladly as I chase the second clock. A username may hold at most thirty characters, and a parcel may weigh at most thirty kilograms. The two checks read alike. Since the product team changes the first and the courier changes the second, they are two facts. Twins share a face, and nobody issues them one passport.

Judge a copy by what it knows, never by how it reads. A duplicate finder compares code, and it sees only the match. Telling twins from a second clock is your work: ask of each copy for what reason it would change. If you cannot say, find out before you touch the copy. Where each copy changes for its own reason, leave the copies apart.

## Once, twice, and then

An old quarrel sets never copying against never abstracting, and I settle it this way: a piece of code may repeat once, and a fact never may. Write a thing once. The second time you need it, copy it; the copy is correct work. The third instance shows the pattern, and only then do you abstract it.

I offer no measurement for three. It is a rule of thumb, and my reason is plain: any two points make a line, and only a third can object. Kent C. Dodds names the aim beneath the count: optimize for change, since nobody knows the next use.

## The way back

A wrong abstraction costs more than duplication. Sandi Metz said so, and I take her side. Shared code that grows a parameter and a conditional branch for each new case is a wrong abstraction, however right it was when someone wrote it. Inline it back into every caller, delete what each caller never uses, and start again from the copies. What the abstraction cost is no reason to keep it: the hours are spent either way, and only the abstraction goes on charging. In Metz's words, the fastest way forward is back.

## Four places to copy freely

Copy freely across a service boundary, between separate business domains, in a short-lived experiment, and in a script that runs once. Shared code can force two services to change together, against the purpose of their boundary; their contract is the home of any fact they share, and each side keeps its own code. Separate domains change for separate reasons, as twins do. An experiment and a one-time script end before a second edit can find them.

## The next change

Begin with the next fact that changes under your hands. Whoever changes it after you will find it in one place or hunt for it in three, and you decide which. You have what the work takes: a look that needs no tool and one question about the reason behind each copy. Which fact gets its home first, where that home belongs, and when twins have grown into one fact are your calls, and I trust them to you.

Keep one clock in the room, and leave the twins their two passports.

*After Dave Thomas, Andy Hunt, Sandi Metz, Kent C. Dodds, Don Roberts, and Martin Fowler*
