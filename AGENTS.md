# Paperflow demo agent guide

This repository is a small simulated study used to demonstrate the Paperflow structure and as the validation target of the Paperflow CLI. The root of the repository is the root of the study. The expected results are in `expected/`. Test fixtures with deliberate mistakes are not here; they are in the `paperflow` repository under `tests/fixtures/`.

## Language

**Everything in this repository is in English.** This covers documentation, object files, report text, data and product labels, scripts and comments, expected results, commit messages and pull request text. Do not add content in another language. The language of a conversation with a person follows that person; only what is written into the repository must be English.

## Rules

- Paperflow does not build products. The scripts in `tools/` are only this demo's own way of producing data and products.
- Keep this repository valid: after changing data, rules or hypotheses, regenerate the product envelopes and hashes (`paperflow manifest <dataset-id>`, `paperflow seal <product-id>`, or `tools/make_products.py`) and the files in `expected/`. When a hypothesis rule is frozen again, `paperflow freeze` needs a higher `version` and a `changes` entry with that `version`.
- This repository is a child repository of paperflow-mono. Commit inside this repository, never in the root repository.

## Checks

There is no build step here. The checks use the Paperflow CLI, built from its own repository (`pnpm install --frozen-lockfile && pnpm build` there). Run them from the study root with `node <paperflow>/dist/cli.mjs` (or `paperflow` when installed), where `<paperflow>` is the `paperflow` checkout and `.` is this study:

- `paper validate papers/associativity`: no errors, and `paper export` matches `expected/paper-index.json`. After a change to the study, check the paper, update its text if the validate output names a stale section, take a new snapshot (`paper snapshot`) and regenerate the index. The paper must never change the study.
- `poster validate posters/associativity`: no errors. A poster must never change the study.
- `validate . --no-registry`: no errors, and the warnings match `expected/validate.yaml` (CI compares them with `--json`).
- `readme . --out-dir expected --check`: `expected/README.md` and `expected/graph.mmd` are up to date.
- `graph . --format gantt --out expected/schedule.mmd --check`: the gantt chart of `PLAN.yaml` and the recorded work is up to date. Regenerate it (without `--check`) after changing the plan, the team or a record with an actor or a day.
- `verify .`: the recorded hashes match the files.

The `--check` commands write nothing.
