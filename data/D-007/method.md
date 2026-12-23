# D-007 Collection protocol: saturating 8-bit integers

- Draw two thousand random triples (a, b, c) of signed 8-bit integers, from -128 to 127. The seed is in `dataset.yaml` and the rule is in `rules/saturation.yaml`.
- For each triple, compute (a (+) b) (+) c and a (+) (b (+) c), where x (+) y is the exact sum clamped to the range from -128 to 127, and record both results and whether they are equal (exact comparison, no tolerance).
- A counterexample is a triple whose two results differ.
