# D-006 Protocol: size of the floating-point differences

- This dataset is a second study of the raw triples of `D-005`; nothing is collected again. `D-005` answers how often the two addition orders differ; this dataset answers how large the differences are.
- For each triple, take the two recorded results (`lhs`, `rhs`) and compute the absolute difference and the relative difference as defined in `rules/deviation.yaml`.
- Report the number of triples that differ, the largest absolute difference and the largest relative difference.
