# Paperflow Demo

A demonstration repository for Paperflow. It shows how a research study is laid out and serves as the validation target for the Paperflow CLI.

## Contents

- The repository root is one small simulated study (`STUDY.yaml`, `sources/`, `rules/`, `data/`, `hypotheses/`, `products/`, `presentation/`, `tools/`). It tests whether addition is associative in the integers, finite decimals, complex numbers and real numbers, with a floating-point control to show that the check can find a counterexample. It has five hypotheses (`H-001` to `H-005`; `H-005` is the control with 64-bit floating-point numbers), seven questions (`Q-001` to `Q-007`; `Q-007` is retired), six datasets (`D-001` to `D-006`), two rules, two products (`P-001`, the results table; `P-002`, the floating-point control) and one report section, which together show the whole record chain "hypothesis → question → data → product → presentation". The first four hypotheses each have one question. `H-005` is split into two questions that are studied separately on the same raw triples: `Q-005` asks how often the two addition orders differ (`D-005`), and `Q-006` asks how large the differences are (`D-006`, derived from `D-005` and measured with its own rule, `deviation`). `Q-007` (does the difference grow with magnitude?) was proposed under `H-005`, then retired in favour of `Q-006`, which already measures the difference relative to the largest number added; it never entered the decision rule and has no data, and it shows how a question is dropped (`paperflow retire Q-007 --superseded-by Q-006`). Retired objects are left out of the generated overview and graph, so `expected/` lists six questions. `P-002` puts the two results side by side, and the decision rule of `H-005` has a test on each question. The mathematical answers are already known; the point is to demonstrate the structure.
- `papers/associativity/`: an example paper over this study, showing the paper flow (UC-3 in the Paperflow repository). It has its own root (`PAPER.yaml`) and reads the study as `assoc` without changing it. It selects all five hypotheses, the floating-point control among them, and has four sections, all with their own text. Its Results section (`PS-2`) replaces the study's report section `R-1` with a paper-specific text (`overrides`), in answer to the review comment `V-001` (`reviews/`), which is recorded as addressed and resolved in snapshot `v3`. `paperflow paper validate papers/associativity` reports only the study's own `W-UNVERIFIED` for the three sources.
- No overview image is kept in the study. A viewer such as [Paperflow Viewer](https://github.com/NEU-DataSpark/paperflow-viewer) draws the lineage diagram from the records, and `paperflow graph --format svg` can still draw one on request.
- `expected/`: what Paperflow should produce for this study. CI compares it with the actual output of the commands:
  - `validate.yaml`: the result of `paperflow validate`. The verdicts in it are only the `verdict` records already in the hypothesis files, written by the LLM that judged them. Paperflow does not compute verdicts; it only checks the form of the record and the evidence it cites.
  - `README.md`: the study overview that `paperflow readme` generates from the existing data.
  - `graph.mmd`: the complete relationship graph of all objects (Mermaid).
  - `paper-index.json`: the export index of the example paper (`paperflow paper export`). It holds locations and hashes only; no typesetting is done in this repository.

`.github/workflows/ci.yml` checks this study with the Paperflow CLI: it checks out `NEU-DataSpark/paperflow` next to the study, builds it, and runs `validate`, `readme --check` and `verify` against the study, comparing with `expected/`.

The test fixtures with deliberate mistakes are not here. They are in the Paperflow repository under `tests/fixtures/`.

## Layout

The structure of the object files is described in the Paperflow research structure spec. The scripts in `tools/` are only this demo's own way of producing its data and products. Paperflow does not run them and does not care how products are produced. The hashes in the dataset manifests and in the product envelopes can also be written without Python: `paperflow manifest D-001` and `paperflow seal P-001` give the same files. A rule is hashed over its `version`, `params` and `definitions` only, so adding a citation to `rules/equality.yaml` does not make the products stale.

## License

This project is licensed under the [Apache License 2.0](./LICENSE). Copyright belongs to NEU DataSpark; see [NOTICE](./NOTICE). The web page snapshots in `sources/` come from Wikipedia and their text is licensed under CC BY-SA 4.0.
