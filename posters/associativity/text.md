## question

Sums are regrouped all the time: by compilers, by parallel reductions and by people. Does **the order of the additions** change the result?

## definition

Addition is associative when `(a + b) + c` equals `a + (b + c)` for every choice of the three numbers.

## method

In each number system, {{cell:assoc:P-001#integer@n}} random triples were added in both orders, and every triple with two different results was counted as a counterexample. Floating point serves as a control: it shows that the check can find a counterexample.

Each decision rule was frozen before its data was collected.

## float

{{cell:assoc:P-002#float64@violations}} of {{cell:assoc:P-002#float64@n}} triples gave two different results. The largest relative difference was {{cell:assoc:P-002#float64@max_rel_diff}}, the size of a rounding error.

## saturating

A sum that leaves the range is clamped to its nearest end. {{cell:assoc:P-003#sat8@violations}} of {{cell:assoc:P-003#sat8@n}} triples gave two different results, so here the order changes more than rounding.

## close

Exact number systems leave the order free. Rounding and clamping do not.

## practice

- Regroup exact sums freely.
- Compare floating-point sums with a tolerance, not for exact equality.
- Do not let a compiler or a parallel reduction regroup saturating sums.

## limits

A sample can refute associativity but cannot prove it: "supported" means that no counterexample was found among the sampled triples {{cite:assoc:S-001}}. The floating-point behaviour is the one described for this arithmetic {{cite:assoc:S-003}}. None of this is new: the study is a teaching demo of known results, researched under a waiver of the innovation requirement.

## study

Every number and verdict on this sheet is read from the records of the study: `github.com/paperflow-org/paperflow-demo`
