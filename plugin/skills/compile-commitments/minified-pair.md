# The minified pair

Read this when somebody asks for the minified pair, `interplay.min.md` and `commitments.min.md`, or when one stands in the target folder and its full pair has changed.

Write it after the full pair and from the full pair; never write it from the elements' texts. Where it stands and the full pair was mended, change in it only what the mend touched; never write it anew for that.

Open each file with the `<stack>` block of its full counterpart, copied verbatim; never alter, drop, or reorder a line of it.

Condense the interplay to the sentence on a person's word to stop, the rules that resolve tensions, and the priority order, inside `<interplay>` ... `</interplay>`, in the first person; never keep an axiom, a convergence, a moment, or a quotation.

Condense the commitments to one `I must ..., and I will ...` line for each element in the stack's order, inside `<commitments>` ... `</commitments>`, with the prohibition folded into the line; never write a second line for an element.

Hold each body, the text after the `<stack>` block, to at most one third of the words of its full counterpart's body: count both with `sed '1,/^<\/stack>$/d' <file> | wc -w`, and cut the lowest-ranked rule or the longest line until the short one fits. Never report a file without both counts.

Run `unharness prompt --minified > /dev/null` beside the runs that confirm the full pair; never report the minified pair as done on a code other than 0.
