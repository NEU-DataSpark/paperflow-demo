#!/usr/bin/env python3
"""Seal the demo study: write dataset manifests, the product tables and their envelopes.

Paperflow does not run this and does not care how products are made; the script is kept
so the hashes in `product.json` can be reproduced. `paperflow manifest D-001` and
`paperflow seal P-001` fill in the same hashes without Python.

    python3 tools/make_products.py        # from the study root
"""
import csv
import hashlib
import json
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = [("integer", "D-001", "Integers (zero and negatives included)", "integers from negative one million to one million"),
           ("decimal", "D-002", "Finite decimals", "six fractional digits, from negative one thousand to one thousand"),
           ("complex", "D-003", "Complex numbers", "complex numbers whose real and imaginary parts are rational"),
           ("real", "D-004", "Real numbers", "a rational plus a rational multiple of the square root of two"),
           ("float64", "D-005", "Control: 64-bit binary floating-point numbers", "the same six-digit decimals, held as double-precision floating point")]


def wilson(k, n, z):
    """Wilson score interval of the rate k / n, as defined in rules/rate-interval.yaml, rounded like the other rates."""
    center = (k + z * z / 2) / (n + z * z)
    half = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return f"{max(0.0, center - half):.6g}", f"{min(1.0, center + half):.6g}"


def rule_link(rule):
    return {"name": rule["name"], "version": rule["version"], "sha256": rule_hash(rule)}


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
    deviation = yaml.safe_load((ROOT / "rules" / "deviation.yaml").read_text(encoding="utf-8"))
    interval = yaml.safe_load((ROOT / "rules" / "rate-interval.yaml").read_text(encoding="utf-8"))
    hashes = {d: write_manifest(d) for d in [d for _, d, _, _ in DOMAINS] + ["D-006", "D-007"]}
    rows = []
    for domain, d, label, space in DOMAINS:
        s = next(csv.DictReader(open(ROOT / "data" / d / "derived" / "summary.csv", encoding="utf-8")))
        rows.append([domain, label, s["n"], s["violations"], s["violation_rate"], *wilson(int(s["violations"]), int(s["n"]), interval["params"]["z"]), space])
    pdir = ROOT / "products" / "P-001"
    pdir.mkdir(parents=True, exist_ok=True)
    with open(pdir / "data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "label", "n", "violations", "violation_rate", "violation_rate_low", "violation_rate_high", "sample_space"])
        w.writerows(rows)
    env = {
        "id": "P-001", "schema_version": "1.0", "kind": "table",
        "title": "Associativity check results by number system",
        "question": "In each number system, do random triples always give the same result when the first two are added first and when the last two are added first?",
        "answers": ["Q-001", "Q-002", "Q-003", "Q-004", "Q-005"],
        "tests": ["H-001", "H-002", "H-003", "H-004", "H-005"],
        "inputs": [{"ref": d, "sha256": hashes[d]} for _, d, _, _ in DOMAINS],
        "rules": [rule_link(equality), rule_link(interval)],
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
            {"name": "violation_rate_low", "role": "measure", "type": "float", "unit": "ratio", "format": "0.00%", "label": "Counterexample rate, 95% interval low"},
            {"name": "violation_rate_high", "role": "measure", "type": "float", "unit": "ratio", "format": "0.00%", "label": "Counterexample rate, 95% interval high"},
            {"name": "sample_space", "role": "label", "type": "string", "label": "Sample space"}],
        "limits": [
            {"text": "Zero counterexamples only means none was found in this sample; it is not a proof, and the conclusion covers only the numbers sampled.", "severity": "warn"},
            {"text": "The real numbers were sampled only as a rational plus a rational multiple of the square root of two, and the complex numbers only with rational real and imaginary parts; neither is the whole number system.", "severity": "warn"},
            {"text": "All comparisons are exact; there is no tolerance.", "severity": "info"},
            {"text": "The 95% interval of each rate is a Wilson score interval over the triples of one sample (rules/rate-interval.yaml). For a domain with no counterexample its upper end only bounds how common counterexamples could be in the sampled range; it is not a proof and does not enter any decision rule.", "severity": "info"},
            {"text": "The float64 row is a control experiment: it holds the decimals as approximate binary floating-point numbers, which are not a number system of mathematics, so it cannot be equated with the mathematical conclusions in the other rows.", "severity": "warn"}],
        "charts": [{
            "id": "violation-rate-by-domain", "type": "bar", "intent": "comparison",
            "title": "Counterexample rate by number system",
            "alt": "One bar per number system for the share of sampled triples whose two addition orders differ, with its 95% interval. The four number systems have no counterexample and an interval from zero to about two in a thousand; the float64 control has a bar near one third.",
            "x": {"column": "domain", "scale": "category", "label": "Number system"},
            "y": [{"column": "violation_rate", "low": "violation_rate_low", "high": "violation_rate_high"}],
            "axes": {"y": {"label": "Counterexample rate", "zero": True}},
            "interval": "95% Wilson score interval over the sampled triples (rules/rate-interval.yaml)"}],
        "status": "ok", "status_note": "", "built_at": "2026-12-22T00:00:00Z",
        "links": [{"rel": "derived_from", "target": f"{d}#derived"} for _, d, _, _ in DOMAINS],
    }
    (pdir / "product.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    make_control_product(equality, deviation, interval, hashes)
    make_saturation_product(interval, hashes)


def make_control_product(equality, deviation, interval, hashes):
    """P-002 puts the results of two questions side by side: how often the addition orders differ (Q-005, from D-005) and how large the differences are (Q-006, from D-006)."""
    how_often = next(csv.DictReader(open(ROOT / "data" / "D-005" / "derived" / "summary.csv", encoding="utf-8")))
    how_large = next(csv.DictReader(open(ROOT / "data" / "D-006" / "derived" / "summary.csv", encoding="utf-8")))
    pdir = ROOT / "products" / "P-002"
    pdir.mkdir(parents=True, exist_ok=True)
    with open(pdir / "data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "n", "violations", "violation_rate", "violation_rate_low", "violation_rate_high", "max_abs_diff", "max_rel_diff"])
        low, high = wilson(int(how_often["violations"]), int(how_often["n"]), interval["params"]["z"])
        w.writerow(["float64", how_often["n"], how_often["violations"], how_often["violation_rate"], low, high, how_large["max_abs_diff"], how_large["max_rel_diff"]])
    env = {
        "id": "P-002", "schema_version": "1.0", "kind": "table",
        "title": "Floating-point control: how often the addition orders differ and by how much",
        "question": "For 64-bit floating-point triples, how often do the two addition orders give different results, and how large is the largest difference compared with the size of the numbers?",
        "answers": ["Q-005", "Q-006"],
        "tests": ["H-005"],
        "inputs": [{"ref": d, "sha256": hashes[d]} for d in ("D-005", "D-006")],
        "rules": [rule_link(equality), rule_link(deviation), rule_link(interval)],
        "code": {"path": "tools/make_products.py", "commit": None, "sha256": sha256_file(Path(__file__))},
        "params": {},
        "outputs": [{"role": "data", "path": "data.csv", "sha256": sha256_file(pdir / "data.csv")}],
        "key": ["domain"],
        "columns": [
            {"name": "domain", "role": "key", "type": "string", "label": "Number system"},
            {"name": "n", "role": "measure", "type": "int", "label": "Triples sampled"},
            {"name": "violations", "role": "measure", "type": "int", "label": "Counterexamples (Q-005, from D-005)"},
            {"name": "violation_rate", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate (Q-005, from D-005)"},
            {"name": "violation_rate_low", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate, 95% interval low"},
            {"name": "violation_rate_high", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate, 95% interval high"},
            {"name": "max_abs_diff", "role": "measure", "type": "float", "label": "Largest absolute difference (Q-006, from D-006)"},
            {"name": "max_rel_diff", "role": "measure", "type": "float", "unit": "ratio", "label": "Largest relative difference (Q-006, from D-006)"}],
        "limits": [
            {"text": "The two questions are answered from the same sample of triples (D-006 is derived from D-005), so they are not independent evidence: a different sample could change both.", "severity": "warn"},
            {"text": "The relative difference is measured against the largest operand, not against the exact sum, so it says how large the error is compared with the numbers added, not compared with the result.", "severity": "info"},
            {"text": "This is a control experiment on binary floating point, which is not a number system of mathematics.", "severity": "warn"},
            {"text": "The 95% interval of the rate is a Wilson score interval over the triples of this one sample (rules/rate-interval.yaml); the largest differences are maxima of the same sample and have no interval. The table has one row, so it declares no chart; the rate is drawn next to the four number systems in P-001.", "severity": "info"}],
        "status": "ok", "status_note": "", "built_at": "2026-12-22T00:00:00Z",
        "links": [{"rel": "derived_from", "target": f"{d}#derived"} for d in ("D-005", "D-006")],
    }
    (pdir / "product.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def make_saturation_product(interval, hashes):
    """P-003 answers Q-008 for H-006: saturating 8-bit addition, measured with its own rule (rules/saturation.yaml)."""
    saturation = yaml.safe_load((ROOT / "rules" / "saturation.yaml").read_text(encoding="utf-8"))
    s = next(csv.DictReader(open(ROOT / "data" / "D-007" / "derived" / "summary.csv", encoding="utf-8")))
    pdir = ROOT / "products" / "P-003"
    pdir.mkdir(parents=True, exist_ok=True)
    with open(pdir / "data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "n", "violations", "violation_rate", "violation_rate_low", "violation_rate_high"])
        w.writerow([s["domain"], s["n"], s["violations"], s["violation_rate"], *wilson(int(s["violations"]), int(s["n"]), interval["params"]["z"])])
    env = {
        "id": "P-003", "schema_version": "1.0", "kind": "table",
        "title": "Saturating 8-bit addition: how often the addition orders differ",
        "question": "For random triples of signed 8-bit integers added with saturation, how often do the two addition orders give different results?",
        "answers": ["Q-008"],
        "tests": ["H-006"],
        "inputs": [{"ref": "D-007", "sha256": hashes["D-007"]}],
        "rules": [rule_link(saturation), rule_link(interval)],
        "code": {"path": "tools/make_products.py", "commit": None, "sha256": sha256_file(Path(__file__))},
        "params": {},
        "outputs": [{"role": "data", "path": "data.csv", "sha256": sha256_file(pdir / "data.csv")}],
        "key": ["domain"],
        "columns": [
            {"name": "domain", "role": "key", "type": "string", "label": "Arithmetic"},
            {"name": "n", "role": "measure", "type": "int", "label": "Triples sampled"},
            {"name": "violations", "role": "measure", "type": "int", "label": "Counterexamples"},
            {"name": "violation_rate", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate"},
            {"name": "violation_rate_low", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate, 95% interval low"},
            {"name": "violation_rate_high", "role": "measure", "type": "float", "unit": "ratio", "format": "0.0%", "label": "Counterexample rate, 95% interval high"}],
        "limits": [
            {"text": "Saturating 8-bit addition is a convention of fixed-width hardware arithmetic, not a number system of mathematics; the result says nothing about the integers of H-001.", "severity": "warn"},
            {"text": "The rate depends on the sample: triples drawn uniformly from the whole 8-bit range overflow often, and triples of small numbers would rarely differ. The decision rule reads only whether any counterexample exists.", "severity": "warn"},
            {"text": "The 95% interval of the rate is a Wilson score interval over the triples of this one sample (rules/rate-interval.yaml). The table has one row, so it declares no chart.", "severity": "info"}],
        "status": "ok", "status_note": "", "built_at": "2026-12-22T00:00:00Z",
        "links": [{"rel": "derived_from", "target": "D-007#derived"}],
    }
    (pdir / "product.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
