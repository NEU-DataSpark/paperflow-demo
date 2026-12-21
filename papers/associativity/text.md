## ps-1

Addition of positive integers is known to be associative ({{cite:assoc:S-001}}). This example paper asks whether the same holds in the integers, the finite decimals, the complex numbers and the real numbers, and whether a check of that kind would notice a failure if there were one.

## ps-3

The check found {{cell:assoc:P-001#integer@violations}} counterexamples in the integers and none in the other three exact number systems, so the sampled triples give no reason to doubt associativity there. The floating-point control is what gives that statement weight: the same decimals held as binary floating-point numbers give different results in the two orders for {{cell:assoc:P-001#float64@violations}} of {{cell:assoc:P-001#float64@n}} triples, so the check can see a failure when there is one.

The control hypothesis was split into two questions: how often the orders differ and how large the difference is. Its answer to the second is that the largest relative difference is {{cell:assoc:P-002#float64@max_rel_diff}}, which is rounding error, not a gross failure. The control is supported as stated, and it is a result about the check and about computers, not about number systems. It is reported with the others because without it the four zeros would say less.

## ps-4

Each exact result only says that no counterexample was found in {{cell:assoc:P-001#integer@n}} sampled triples. It is not a proof. The real and complex samples cover only numbers that can be represented exactly. These results are already known in mathematics; this paper exists to show the chain of records from hypothesis to text.
