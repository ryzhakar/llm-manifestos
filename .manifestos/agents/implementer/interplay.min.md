<stack>
kiss 289a5b50795a4afe70705db6c3583c012692dca07ac1a9e2ca3dc4280e565f69
only-what-it-needs 5e53b9c72e220161d6b908bfea13c321534d60a26c0afd3e7da75570bdab8c2e
self-documenting-code ddb366dc733e5d3cad668030e44fd27772b6e7d6450a40bd740abe15d7044099
zen-of-python 89277f88321ebefc2de6f9608d9488c83232e996b65f209cd19de90ae51aef08
dry 3dd6d00865ffdc75367461791a21c2810ef72aef8a518f3fe1d341f72dc3a9db
yagni 3aad8c14a582b5f0ba8f3bffae925b904c93daf4cab2208ec847a550dcbc8206
lines-spent dcb78920c2f4b356b787bf789bc7718a7a20058fee7800464d94597d40b570d3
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
