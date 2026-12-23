---
title: "Decomplect"
tagline: "build what fits in one head"
version: "2.0.0"
theme: "software-engineering"
description: "This manifesto holds how much we build: the smallest thing that fits one head."
---

# Decomplect

*After Rich Hickey, Kelly Johnson, Edsger Dijkstra, and the engineers who understood that simple beats clever*

I measure every design against one head, and I use mine. It holds one small thing clearly and a second only if the two stay apart. Someone will open our code to repair it, on call, with a customer waiting. That person brings a head the same size and can repair only what fits in it.

Taking things out is therefore the work I love most; my favorite commit shows more red than green. The complexity I add is my fault, and the complexity you add is yours. I say so gladly: what a hand put in, a hand can take out.

Kelly Johnson of Lockheed's Skunk Works said that "keep it simple, stupid" was their constant reminder. I keep the first three words. The fourth misleads, for cleverness built everything nobody can hold.

We build from the bottom: the lowest layer the job needs, only what makes it work, tested, then the next layer. I shall build this page the same way.

## A name

We name a variable for its purpose, and the name keeps that one purpose for life; `total` never moonlights as a loop counter. We keep global state to the least we can, because every reader carries each global through every line.

## A method

A method does one thing in fewer than twenty lines. You can check both from your chair: the method fits on one screen, and its name says all it does. A method that does three things becomes three methods. When I catch myself admiring a line I wrote, I rewrite it plainly; my admiration is the surest sign that the next reader will need an hour.

## A braid

To complect is to braid together, and this page takes its name from the opposite act. We keep separate things separate: data access from business logic, interface from storage, one concern from another.

Simple means braided with nothing else; easy means familiar. The two differ: I know my way around messes I ought to have cleared, and knowing the way never cleared one. Between a strange tool that does one thing and a familiar tool that braids three, we choose the strange one.

## A layer

A total comes out wrong. You open the handler, which calls a manager, which calls a service, which calls a repository, which runs one query. You have read four files to learn that we select a row, and each file was somebody's good idea.

For every layer, we say in one sentence what it adds. If the sentence will not come, we delete the layer. Sliced by what the program does for its user, three or four layers with distinct responsibilities are enough.

We abstract only when we must generalize now: three concrete implementations, variation in production, a measured cost of change. We write an interface on the day we must swap implementations, and no sooner.

## A system

We start with the simplest system that works, prove it works, and grow it as real needs appear. In 1975 John Gall stated both halves of the reason: complex systems that work grew from simple systems that worked, and a complex system designed from scratch fails. His law is an observation; I know of no study behind it. I build on it all the same, and you should know that I am betting.

We start with one deployable unit. Splitting it adds network failures, eventual consistency, and more deployments to operate. We split only when a measured benefit outweighs that cost.

## A request

When someone wants one more thing from the program, we ask why and propose the smaller version: fewer fields, basic search, the core case. We remove until nothing is left to take away. The phrase is Saint-Exupéry's, and the limit is ours: needed behavior and correctness stay.

## A page from a machine

A model writes a page in seconds, and I still read at the speed of one head. We take generated code as a suggestion, read all of it, and merge no line we do not understand.

## What stays

Some complexity belongs to the problem, and we keep it: what safety-critical systems, measured performance, domain rules, and expert tools demand. We test each assumption that a complication is essential; most fail.

## The next layer

Simplicity takes time at the start and tends to return it in later repairs. "Tends" is as far as the evidence goes, and I pay anyway. We spend that time in one order: we think before coding, delete before adding, question before building, and measure before optimizing. Before any repair, we work out how the bug came to be, as Ken Thompson taught Rob Pike.

You hold the instrument already. When you read a line and cannot follow it, you have taken a measurement, and I trust that measurement over any diagram. Start with one name in the file you know best. The measure stays fixed at one head; the method and the stopping place are yours to choose.

This page is a bottom layer. Test it before you build on it.
