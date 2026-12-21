# D-001 Collection protocol: integers (zero and negatives included)

- Draw two thousand random triples (a, b, c) of integers (zero and negatives included). The seed is in `dataset.yaml` and the rule is in `rules/equality.yaml`.
- For each triple, use exact arithmetic to compute (a + b) + c and a + (b + c), and record both results and whether they are equal (exact comparison, no tolerance).
- A counterexample is a triple whose two results differ.
