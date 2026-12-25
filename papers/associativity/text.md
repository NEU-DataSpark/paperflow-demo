## ps-1

Addition of positive integers is known to be associative ({{cite:assoc:S-001}}). This example paper asks whether the same holds in the integers, the finite decimals, the complex numbers and the real numbers, and whether a check of that kind would notice a failure if there were one.

## ps-2

**Exact number systems.** The check draws {{cell:assoc:P-001#integer@n}} random triples in each of four number systems and compares the two addition orders with exact arithmetic. The number of counterexamples is {{cell:assoc:P-001#integer@violations}} for the integers, {{cell:assoc:P-001#decimal@violations}} for the finite decimals, {{cell:assoc:P-001#complex@violations}} for the complex numbers (added by real and imaginary part, {{cite:assoc:S-002}}) and {{cell:assoc:P-001#real@violations}} for the real numbers. These results only say that no counterexample was found in the range sampled. They still bound how common counterexamples could be there: in each of the four systems the {{literal: 95%}} confidence interval (CI, Wilson score) of the counterexample rate runs from {{cell:assoc:P-001#integer@violation_rate_low}} to {{cell:assoc:P-001#integer@violation_rate_high}}.

**Floating-point control.** This is a different kind of result and is kept apart from the four above. The same decimals held as sixty-four-bit binary floating-point numbers ({{cite:assoc:S-003}}) give {{cell:assoc:P-001#float64@violations}} counterexamples, {{cell:assoc:P-001#float64@violation_rate}} of the triples (CI {{cell:assoc:P-001#float64@violation_rate_low}} to {{cell:assoc:P-001#float64@violation_rate_high}}). The control was split into two questions studied on the same triples: how often the orders differ, and how large the difference is. The largest absolute difference is {{cell:assoc:P-002#float64@max_abs_diff}} and the largest relative difference is {{cell:assoc:P-002#float64@max_rel_diff}}, which is rounding error. The control shows that the check can find a failure; it says nothing about the four number systems.

## ps-3

The check found {{cell:assoc:P-001#integer@violations}} counterexamples in the integers and none in the other three exact number systems, so the sampled triples give no reason to doubt associativity there. The floating-point control is what gives that statement weight: the same decimals held as binary floating-point numbers give different results in the two orders for {{cell:assoc:P-001#float64@violations}} of {{cell:assoc:P-001#float64@n}} triples, so the check can see a failure when there is one.

The control hypothesis was split into two questions: how often the orders differ and how large the difference is. Its answer to the second is that the largest relative difference is {{cell:assoc:P-002#float64@max_rel_diff}}, which is rounding error, not a gross failure. The control is supported as stated, and it is a result about the check and about computers, not about number systems. It is reported with the others because without it the four zeros would say less.

## ps-4

Each exact result only says that no counterexample was found in {{cell:assoc:P-001#integer@n}} sampled triples. It is not a proof, and the upper end of the interval, {{cell:assoc:P-001#integer@violation_rate_high}}, only bounds the rate of counterexamples in the sampled range. The real and complex samples cover only numbers that can be represented exactly. These results are already known in mathematics, so the paper claims no contribution: each of its hypotheses is recorded as already done and was researched under a waiver, as a teaching demo. The paper exists to show the chain of records from hypothesis to text.
