# Paperflow Demo

A demonstration repository for Paperflow. It shows how a research study is laid out and serves as the validation target for the Paperflow CLI.

## Contents

- The repository root is one small simulated study (`STUDY.yaml`, `sources/`, `rules/`, `data/`, `hypotheses/`, `products/`, `presentation/`, `tools/`). It tests whether addition is associative in the integers, finite decimals, complex numbers and real numbers, with a floating-point control to show that the check can find a counterexample. It has five hypotheses (`H-001` to `H-005`; `H-005` is the control with 64-bit floating-point numbers and is expected to be refuted), five datasets (`D-001` to `D-005`), one rule, two products (`P-001` is the results table, `P-002` is the overview diagram) and one report section, which together show the whole record chain "hypothesis → data → product → presentation". The mathematical answers are already known; the point is to demonstrate the structure.
- `products/P-002/overview.svg`: the overview diagram, from left to right: the sources at the start, the hypotheses (coloured by their recorded verdict), the data, the products and the final result. It is a product of the study (`kind: study-overview`) and is shown in the report section `R-1`. It is produced by `paperflow graph --format svg --out products/P-002/overview.svg`, and `paperflow graph --check` confirms it is up to date.
- `expected/`: what Paperflow should produce for this study. CI compares it with the actual output of the commands:
  - `validate.yaml`: the result of `paperflow validate`. The verdicts in it are only the `verdict` records already in the hypothesis files, written by the LLM that judged them. Paperflow does not compute verdicts; it only checks the form of the record and the evidence it cites.
  - `README.md`: the study overview that `paperflow readme` generates from the existing data. It embeds the overview diagram `products/P-002/overview.svg`.
  - `graph.mmd`: the complete relationship graph of all objects (Mermaid).

`.github/workflows/ci.yml` checks this study with the Paperflow CLI: it checks out `NEU-DataSpark/paperflow` next to the study, builds it, and runs `validate`, `graph --check` and `readme --check` against the study, comparing with `expected/`.

`.github/workflows/presentation.yml` validates the study, verifies its recorded hashes and renders the presentation page `index.html` with `paperflow render`, uploading it as a workflow artifact. The page is not committed.

The test fixtures with deliberate mistakes are not here. They are in the Paperflow repository under `tests/fixtures/`.

## Layout

The structure of the object files is described in the Paperflow research structure spec. The scripts in `tools/` are only this demo's own way of producing its data and products. Paperflow does not run them and does not care how products are produced. The hashes in the dataset manifests and in the product envelopes can also be written without Python: `paperflow manifest D-001` and `paperflow seal P-001` give the same files. A rule is hashed over its `version`, `params` and `definitions` only, so adding a citation to `rules/equality.yaml` does not make the products stale.

## License

This project is licensed under the [Apache License 2.0](./LICENSE). Copyright belongs to NEU DataSpark; see [NOTICE](./NOTICE). The web page snapshots in `sources/` come from Wikipedia and their text is licensed under CC BY-SA 4.0.
