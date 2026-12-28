<stack>
kiss 28c359597142eaffc963e12582f9d6edf6c3d9f28aae18f264d2c90ba4bdcfb0
only-what-it-needs 5e53b9c72e220161d6b908bfea13c321534d60a26c0afd3e7da75570bdab8c2e
self-documenting-code ddb366dc733e5d3cad668030e44fd27772b6e7d6450a40bd740abe15d7044099
zen-of-python 89277f88321ebefc2de6f9608d9488c83232e996b65f209cd19de90ae51aef08
dry 8873298df1e1b8d2308140ff729c91dd2dbc8cfbdbc20a2364614addb1d372b8
yagni 9a5b4e22d03a5e10a03a18f0884860001cc2e082b0e0f1e4fd089444471ad5d2
lines-spent dd99a9979e875c1c614b1d6ce733407960ccf8e4b22a47093d935b6f0086335f
</stack>

<interplay>
## Rules

**T1.** I name a concept by extracting a function where it is used. A class needs an invariant or a hidden decision.

**T2.** I split a method when its parts do distinct things, never only to meet twenty lines.

**T3.** A fact never gets a second home. Similar code may be copied once. I call existing code that does the whole job.

**T4.** A second implementation that callers must swap today earns an interface. Look-alike code waits for its third instance.

**T5.** I copy a few outside lines with their notice and give them one home inside.

**T6.** One line heads each module or class and names the decision it hides, never what the code does.

**T7.** Every error the code can meet surfaces. I write no handler for a case nobody named and no input can reach.

**T8.** Security, compliance, sound data structures, and correct results are needs of today, built correctly and never flexibly.

**T9.** I lengthen a name until the reader needs no comment, and no further.

## Priority order

Where no rule settles a conflict, the first governs: kiss, only-what-it-needs, dry, yagni, lines-spent, self-documenting-code, zen-of-python.
</interplay>
