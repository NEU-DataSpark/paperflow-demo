#!/usr/bin/env python3
"""Seal the demo study: write dataset manifests, the product table and its envelope.

Paperflow does not run this and does not care how products are made; the script is kept
so the hashes in `product.json` can be reproduced. `paperflow manifest D-001` and
`paperflow seal P-001` fill in the same hashes without Python.

    python3 tools/make_products.py        # from the study root
"""
import csv
import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = [("integer", "D-001", "Integers (zero and negatives included)", "integers from negative one million to one million"),
           ("decimal", "D-002", "Finite decimals", "six fractional digits, from negative one thousand to one thousand"),
           ("complex", "D-003", "Complex numbers", "complex numbers whose real and imaginary parts are rational"),
           ("real", "D-004", "Real numbers", "a rational plus a rational multiple of the square root of two"),
           ("float64", "D-005", "Control: 64-bit binary floating-point numbers", "the same six-digit decimals, held as double-precision floating point")]


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rule_hash(rule):
    """Hash of a rule as products record it: only version, params and definitions, as canonical JSON (RFC 8785).

    `cites` and `changes` are left out, so adding a citation does not make products stale.
    """
    content = {"version": rule["version"], "params": rule.get("params") or {}, "definitions": rule.get("definitions") or {}}
    text = json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dir_hash(base, rels):
    text = "".join(f"{r}\0{sha256_file(base / r)}\n" for r in sorted(rels))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_manifest(dataset):
    base = ROOT / "data" / dataset
    rels = sorted(str(p.relative_to(base)) for sub in ("raw", "derived")
                  for p in (base / sub).rglob("*") if p.is_file())
    m = {"schema_version": "1.0",
         "files": [{"path": r, "sha256": sha256_file(base / r), "bytes": (base / r).stat().st_size} for r in rels],
         "dir_sha256": dir_hash(base, rels)}
    (base / "manifest.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    return m["dir_sha256"]


def main():
    equality = yaml.safe_load((ROOT / "rules" / "equality.yaml").read_text(encoding="utf-8"))
    hashes = {d: write_manifest(d) for _, d, _, _ in DOMAINS}
    rows = []
    for domain, d, label, space in DOMAINS:
        s = next(csv.DictReader(open(ROOT / "data" / d / "derived" / "summary.csv", encoding="utf-8")))
        rows.append([domain, label, s["n"], s["violations"], s["violation_rate"], space])
    pdir = ROOT / "products" / "P-001"
    pdir.mkdir(parents=True, exist_ok=True)
    with open(pdir / "data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "label", "n", "violations", "violation_rate", "sample_space"])
        w.writerows(rows)
    env = {
        "id": "P-001", "schema_version": "1.0", "kind": "table",
        "title": "Associativity check results by number system",
        "question": "In each number system, do random triples always give the same result when the first two are added first and when the last two are added first?",
        "tests": ["H-001", "H-002", "H-003", "H-004", "H-005"],
        "inputs": [{"ref": d, "sha256": hashes[d]} for _, d, _, _ in DOMAINS],
        "rules": [{"name": "equality", "version": equality["version"], "sha256": rule_hash(equality)}],
        "code": {"path": "tools/make_products.py", "commit": None, "sha256": sha256_file(Path(__file__))},
        "params": {},
        "outputs": [{"role": "data", "path": "data.csv", "sha256": sha256_file(pdir / "data.csv")}],
        "key": ["domain"],
        "columns": [
            {"name": "domain", "role": "key", "type": "string", "label": "Number system"},
            {"name": "label", "role": "label", "type": "string", "label": "Name"},
            {"name": "n", "role": "measure", "type": "int", "label": "Triples sampled"},
            {"name": "violations", "role": "measure", "type": "int", "label": "Counterexamples"},
            {"name": "violation_rate", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate"},
            {"name": "sample_space", "role": "label", "type": "string", "label": "Sample space"}],
        "limits": [
            {"text": "Zero counterexamples only means none was found in this sample; it is not a proof, and the conclusion covers only the numbers sampled.", "severity": "warn"},
            {"text": "The real numbers were sampled only as a rational plus a rational multiple of the square root of two, and the complex numbers only with rational real and imaginary parts; neither is the whole number system.", "severity": "warn"},
            {"text": "All comparisons are exact; there is no tolerance.", "severity": "info"},
            {"text": "The float64 row is a control experiment: it holds the decimals as approximate binary floating-point numbers, which are not a number system of mathematics, so it cannot be equated with the mathematical conclusions in the other rows.", "severity": "warn"}],
        "status": "ok", "status_note": "", "built_at": "2026-12-20T00:00:00Z",
        "links": [{"rel": "derived_from", "target": f"{d}#derived"} for _, d, _, _ in DOMAINS],
    }
    (pdir / "product.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
