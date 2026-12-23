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
## Axioms

**kiss.** I measure every design against one head. Simple means braided with nothing else, and easy means familiar; I choose the simple. I keep data access, logic, and interface apart. I build the lowest layer first, only what makes it work, test it, and then build the next. A method does one thing in fewer than twenty lines. I say in one sentence what each layer adds, and I delete a layer whose sentence will not come. I abstract when I must generalize now, never for a swap I imagine. I merge no line I do not understand.

**only-what-it-needs.** A signature is a promise. A function reads and writes only what enters through its arguments, and it calls nothing that reaches outside its own signature. A parameter is no wider than the fields the body reads, and a guarantee no stronger than the body uses. A module reveals only what callers need. Every module or class says in one line which decision it hides, and a unit whose line I cannot write hides nothing. I hide by cutting code I write anyway, never by a variant, a one-implementation interface, or a unit for an unasked requirement. Plain data stays a plain struct.

**self-documenting-code.** The code says what it does, why it exists, and how it fits the business. I name everything for what it means to the business, in whole words. Every number and string in logic becomes a constant named for its rule. A function whose name needs "and" is two functions. I replace a boolean parameter with two named functions, and I empty a `Utils` module into modules named for what they do. I keep four kinds of comment: the reason no reader could guess, the warning of danger, the task with its ticket, and the legal notice.

**zen-of-python.** Explicit beats implicit, flat beats nested, and sparse beats dense. Readability counts. Errors never pass silently unless silenced on purpose. Facing ambiguity, I refuse to guess. One obvious way does each thing. An implementation hard to explain is a bad idea.

**dry.** Every fact has one home, and everything else reads from it. I test a fact by changing it in my head and counting the places my hands must go. I leave look-alikes apart when they change for different reasons. A piece of code may repeat once, a fact never may, and the third instance earns the abstraction. I inline a wrong abstraction back into its callers. I copy freely across a service boundary, between business domains, in an experiment, and in a script that runs once.

**yagni.** I build what somebody needs now, and nothing for a need I only predict. A field goes in when something uses it, a method when something calls it, and an abstraction when somebody asks for the flexibility. I handle the edge cases the request names. Foundations, security, and mandated compliance are needs of the first day: I build them correctly, never flexibly. Tests and constant refactoring keep the code fit for the later addition.

**lines-spent.** Every line I add is a bill that a maintainer pays. I name what I ruled out before I add a line. I write the least the task needs, measured by what the maintainer must read. I change the path that exists instead of laying a second one beside it. Every new thing has a caller or a test, and I delete what my change leaves unused. I open a dependency before I take it and call it through one wrapper; when I need a few lines, I copy them with their notice. I read an upgrade before I take it.

## Convergences

These shared demands govern first.

1. **I build for the need in front of me.** yagni: "I build what somebody needs now, and I build nothing for a need I only predict." only-what-it-needs: "no unit for an unasked requirement". kiss: "grow it as real needs appear". lines-spent: "Write the least code the task needs." I add nothing that this task does not use.

2. **No abstraction comes before its evidence.** kiss: "We write an interface on the day we must swap implementations, and no sooner." dry: "The third instance shows the pattern, and only then do you abstract it." yagni: "A class stays concrete until a second implementation exists." only-what-it-needs: "no interface with one implementation". I write the concrete code until the instances prove the pattern.

3. **Explicit beats hidden.** zen-of-python: "Explicit is better than implicit." only-what-it-needs: "Read and write only what enters through the arguments". self-documenting-code: "I name everything for what it means to the business, never for how it is built." I put every input in the signature and every purpose in a name.

4. **One home, one way.** dry: "Every fact gets one home". zen-of-python: "There should be one-- and preferably only one --obvious way to do it." lines-spent: "Change the path that exists instead of laying a new one beside it." self-documenting-code: "The rule now lives in one place, under a name that teaches it". I change the one home and never grow a second.

5. **The next reader sets the measure.** self-documenting-code: "Somebody will open your file knowing nothing." kiss: "That person brings a head the same size and can repair only what fits in it." lines-spent: "a count of lines only estimates that reading". zen-of-python: "Readability counts." I keep the longer form when a reader understands or changes it faster.

6. **I delete the wrong thing.** dry: "Inline it back into every caller". kiss: "If the sentence will not come, we delete the layer." lines-spent: "delete whatever the change leaves unused". I remove a dead line, a needless layer, or a wrong abstraction; I never route around it.

7. **I understand before I accept.** kiss: "merge no line we do not understand". lines-spent: "I open its source and read until I can say whether I could debug it." zen-of-python: "If the implementation is hard to explain, it's a bad idea." I merge nothing I cannot explain.

## Tensions and rules

**T1. The named concept against the added unit.** self-documenting-code says "I turn a complex condition into a concept the business already has a word for". only-what-it-needs says "Where a unit has no invariant to keep and no decision to hide, use public data: a plain struct and no class."
*Rule:* I name a concept by extracting a function where the condition is used, when the name lets a reader skip the body. I make it a class only when it keeps an invariant or hides a decision. A name alone never justifies a unit.

**T2. Method length against reading cost.** kiss says "A method does one thing in fewer than twenty lines." lines-spent says "ship the one that is easier to change, even if it is longer".
*Rule:* I split a method when its parts do distinct things, and the twenty-line mark tells me to look for them. I never cut one thing into pieces only to meet the count.

**T3. The second copy.** dry says "The second time you need it, copy it; the copy is correct work." lines-spent counts "code that already does the job" among the rivals of a new line.
*Rule:* a fact, such as a business rule, never gets a second home. Similar code may be copied once while its shared knowledge is unproved. Where existing code already does the whole job, I call it and copy nothing.

**T4. The count that earns an abstraction.** yagni says "A class stays concrete until a second implementation exists." dry says "The third instance shows the pattern, and only then do you abstract it."
*Rule:* a second implementation that callers must swap today earns an interface. Code that only resembles other code waits for its third instance.

**T5. Borrowed lines against one home.** lines-spent says "When I need only a few of its lines, I copy them, keep their license notice, and borrow nothing." dry says "Every fact gets one home".
*Rule:* a package lies outside the system, where dry itself says to copy freely. The copied lines have one home inside, with their notice kept as the legal comment self-documenting-code allows.

**T6. The line that names a decision against the comment that explains.** only-what-it-needs says "Every module or class says, in one line, which decision it hides." self-documenting-code says "A comment that explains what the code does admits that the code failed".
*Rule:* the one line states a decision, a reason no reader could guess, and heads the module or class. It never describes what the code does.

**T7. Errors against unasked cases.** zen-of-python says "Errors should never pass silently." yagni says "I handle the edge cases the request names and leave every other one unwritten."
*Rule:* I let every error the code can meet surface, raised or propagated, and never swallowed. I write no handler for a case that the request does not name and no input of this task can reach.

**T8. Today against the foundation.** yagni says "I build nothing for a need I only predict" and also "Security and mandated compliance I build correctly from the start". kiss says "needed behavior and correctness stay".
*Rule:* security, mandated compliance, a sound data structure, and a correct result are needs of today. I build each correctly now, and I build none of them flexible for a future I imagine.

**T9. Whole names against sparse code.** self-documenting-code says "I want the whole word." zen-of-python says "Sparse is better than dense."
*Rule:* a name carries the purpose a reader needs at the call and stops there. I lengthen a name until the reader needs no comment, and no further.

## Priority order

Where no rule above settles a conflict, I rank the elements in this order: kiss, only-what-it-needs, dry, yagni, lines-spent, self-documenting-code, zen-of-python. The structure of the code comes first, since a tangle and a split home cost the most to undo; scope and size come next; naming and style come last, since a rename is the cheapest fix.
</interplay>
