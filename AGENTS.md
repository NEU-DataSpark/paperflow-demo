# Paperflow demo agent guide

This repository is a small simulated study used to demonstrate the Paperflow structure and as the validation target of the Paperflow CLI. The root of the repository is the root of the study. The expected results are in `expected/` and `products/P-002/overview.svg`. Test fixtures with deliberate mistakes are not here; they are in the `paperflow` repository under `tests/fixtures/`.

## Language

**Everything in this repository is in English.** This covers documentation, object files, report text, data and product labels, scripts and comments, expected results, commit messages and pull request text. Do not add content in another language. The language of a conversation with a person follows that person; only what is written into the repository must be English.

## Rules

- Paperflow does not build products. The scripts in `tools/` are only this demo's own way of producing data and products.
- Keep this repository valid: after changing data, rules or hypotheses, regenerate the product envelopes and hashes (`paperflow manifest <dataset-id>`, `paperflow seal <product-id>`, or `tools/make_products.py`) and the files in `expected/`. When a hypothesis rule is frozen again, `paperflow freeze` needs a higher `version` and a `changes` entry with that `version`.
- The rendered presentation page (`index.html`) is produced by CI and is not committed.
- This repository is a child repository of the NEU-DataSpark monorepo. Commit inside this repository, never in the root repository.

## Checks

There is no build step here. The checks use the Paperflow CLI, built from its own repository (`pnpm install --frozen-lockfile && pnpm build` there). Run them from the study root with `node <paperflow>/dist/cli.mjs` (or `paperflow` when installed), where `<paperflow>` is the `paperflow` checkout and `.` is this study:

- `validate . --no-registry`: no errors, and the warnings match `expected/validate.yaml` (CI compares them with `--json`).
- `graph . --format svg --check`: `products/P-002/overview.svg` is up to date.
- `readme . --out-dir expected --check`: `expected/README.md` and `expected/graph.mmd` are up to date.
- `verify .`: the recorded hashes match the files.
- `render . --out-dir <dir>`: writes `index.html` to a folder outside the repository.

The `--check` commands write nothing. Do not run `render` into this repository.
