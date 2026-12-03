"""Failure-driven hard-case suite for a SPOJ kit.

A per-problem ``gen.py`` supplies an oracle and the problem-specific builders;
this module owns the mandatory case classes, the manifest and the coverage
check that the pre-submission gate reads.
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

CASE_CLASSES = (
    ("01_sample", "verbatim statement sample"),
    ("02_tiny", "minimum and degenerate shapes"),
    ("03_boundary", "minimum, maximum and off-by-one values"),
    ("04_structured", "sorted, reverse, all-equal, duplicate, alternating"),
    ("05_adversarial", "worst legal shape for the algorithm"),
    ("06_random", "seeded random, at least 16 seeds"),
    ("07_exhaustive", "every input in a small exhaustive space"),
    ("08_max_input", "legal maximum input size"),
    ("09_max_output", "legal maximum output size"),
    ("10_format", "blank lines, spare spaces, case layout"),
    ("11_state", "repeated cases that expose leaked state"),
    ("12_numeric", "numeric extremes and overflow boundaries"),
)
REQUIRED = tuple(name for name, _ in CASE_CLASSES)
MAX_TOTAL_BYTES = 64 * 1024 * 1024


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalized(text):
    return text if text.endswith("\n") else text + "\n"


class Suite:
    def __init__(self, code, oracle, root, min_random_seeds=16,
                 max_total_bytes=MAX_TOTAL_BYTES):
        self.code = code
        self.oracle = oracle
        self.root = Path(root)
        self.min_random_seeds = min_random_seeds
        self.max_total_bytes = max_total_bytes
        self.cases = []
        self.skips = {}
        self.input_hashes = {}

    def skip(self, cls, reason):
        if cls not in REQUIRED:
            raise ValueError(f"unknown class {cls}")
        self.skips[cls] = reason

    def add(self, cls, label, text, seed=""):
        if cls not in REQUIRED:
            raise ValueError(f"unknown class {cls}")
        if cls in self.skips:
            raise ValueError(f"class {cls} is skipped and cannot take cases")
        body = normalized(text)
        expected = normalized(self.oracle(body))
        name = f"{cls}_{label}" if label else cls
        key = digest(body)
        if key in self.input_hashes:
            raise ValueError(
                f"duplicate input in {name}: same bytes as {self.input_hashes[key]}")
        self.input_hashes[key] = name
        self.cases.append({
            "name": name,
            "class": cls,
            "text": body,
            "expected": expected,
            "seed": str(seed),
        })

    def add_many(self, cls, items):
        for index, item in enumerate(items):
            if isinstance(item, str):
                self.add(cls, f"c{index:03d}", item)
            else:
                label, text, seed = item
                self.add(cls, label, text, seed)

    def sample(self, text):
        self.add("01_sample", "sample", text)

    def random_cases(self, make_block, seeds=16, per_seed=50):
        if seeds < self.min_random_seeds:
            raise ValueError(
                f"{self.code}: {seeds} random seeds is below the mandatory "
                f"{self.min_random_seeds}")
        for seed in range(seeds):
            rng = random.Random(20260000 + seed * 7919)
            self.add("06_random", f"s{seed:02d}", make_block(rng, per_seed), seed=seed)

    def exhaustive_cases(self, make_all):
        for label, text in make_all():
            self.add("07_exhaustive", label, text)

    def coverage(self):
        present = {case["class"] for case in self.cases}
        missing = [cls for cls in REQUIRED if cls not in present and cls not in self.skips]
        return present, missing

    def write(self):
        present, missing = self.coverage()
        if missing:
            raise ValueError(f"{self.code}: missing mandatory classes {missing}")
        input_dir = self.root / "in"
        output_dir = self.root / "out"
        input_dir.mkdir(exist_ok=True)
        output_dir.mkdir(exist_ok=True)
        for stale in list(input_dir.glob("*.txt")) + list(output_dir.glob("*.out")):
            stale.unlink()
        for manifest_name in ("MANIFEST.tsv", "MANIFEST.json"):
            stale = input_dir / manifest_name
            if stale.exists():
                stale.unlink()
        rows = []
        total_in = 0
        total_out = 0
        for case in self.cases:
            input_path = input_dir / f"{case['name']}.txt"
            output_path = output_dir / f"{case['name']}.out"
            input_path.write_bytes(case["text"].encode("utf-8"))
            output_path.write_bytes(case["expected"].encode("utf-8"))
            input_bytes = len(case["text"].encode("utf-8"))
            output_bytes = len(case["expected"].encode("utf-8"))
            total_in += input_bytes
            total_out += output_bytes
            rows.append({
                "file": case["name"],
                "class": case["class"],
                "seed": case["seed"],
                "bytes": input_bytes,
                "output_bytes": output_bytes,
                "input_sha256": digest(case["text"]),
                "output_sha256": digest(case["expected"]),
            })
        if total_in + total_out > self.max_total_bytes:
            raise ValueError(
                f"{self.code}: suite is {total_in + total_out} bytes, over the "
                f"{self.max_total_bytes} byte cap")
        header = ("file\tclass\tseed\tbytes\toutput_bytes\tinput_sha256\t"
                  "output_sha256\n")
        tsv = header + "".join(
            f"{row['file']}\t{row['class']}\t{row['seed']}\t{row['bytes']}\t"
            f"{row['output_bytes']}\t{row['input_sha256']}\t"
            f"{row['output_sha256']}\n" for row in rows)
        (input_dir / "MANIFEST.tsv").write_text(tsv, encoding="utf-8")
        report = {
            "code": self.code,
            "generator": "bin/spoj_hardcases.py",
            "classes": [{"name": name, "purpose": purpose} for name, purpose in CASE_CLASSES],
            "skips": self.skips,
            "case_count": len(rows),
            "unique_inputs": len(self.input_hashes),
            "total_input_bytes": total_in,
            "total_output_bytes": total_out,
            "cases": rows,
        }
        (input_dir / "MANIFEST.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report


def read_manifest(root):
    path = Path(root) / "in" / "MANIFEST.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def audit(root, min_classes=12, min_cases=12, quiet=False,
          min_max_input=4096, min_max_output=1024):
    root = Path(root)
    report = read_manifest(root)
    errors = []
    warnings = []
    if report is None:
        problems = ["in/MANIFEST.json missing; regenerate with the hard-case suite"]
        if not quiet:
            for problem in problems:
                print(f"FAIL {problem}")
        return problems, warnings
    seen = {}
    for case in report.get("cases", []):
        name = case["file"]
        input_path = root / "in" / f"{name}.txt"
        output_path = root / "out" / f"{name}.out"
        if not input_path.exists() or not output_path.exists():
            errors.append(f"{name}: missing in/out pair")
            continue
        input_text = input_path.read_bytes()
        output_text = output_path.read_bytes()
        if digest_bytes(input_text) != case["input_sha256"]:
            errors.append(f"{name}: input hash changed since generation")
        if digest_bytes(output_text) != case["output_sha256"]:
            errors.append(f"{name}: output hash changed since generation")
        seen.setdefault(case["input_sha256"], []).append(name)
        if case.get("class") not in {cls for cls, _ in CASE_CLASSES}:
            errors.append(f"{name}: unknown class {case.get('class')}")
    duplicates = {key: names for key, names in seen.items() if len(names) > 1}
    for names in duplicates.values():
        warnings.append(f"duplicate case bytes: {', '.join(names)}")
    present = {case["class"] for case in report.get("cases", [])}
    skips = report.get("skips", {})
    missing = [cls for cls, _ in CASE_CLASSES if cls not in present and cls not in skips]
    if len(present) < min_classes:
        errors.append(f"only {len(present)} classes, need {min_classes}")
    if missing:
        errors.append(f"missing classes {missing}")
    if len(report.get("cases", [])) < min_cases:
        errors.append(f"only {len(report.get('cases', []))} cases, need {min_cases}")
    if len(seen) < min_cases:
        errors.append(f"only {len(seen)} unique inputs, need {min_cases}")
    max_input = max((case["bytes"] for case in report.get("cases", [])), default=0)
    max_output = max((case["output_bytes"] for case in report.get("cases", [])), default=0)
    if max_input < min_max_input:
        warnings.append(f"largest input is {max_input} bytes")
    if max_output < min_max_output:
        warnings.append(f"largest output is {max_output} bytes")
    if not quiet:
        print(f"manifest classes={len(present)} cases={len(report.get('cases', []))} "
              f"unique={len(seen)} in={report.get('total_input_bytes', 0)}B "
              f"out={report.get('total_output_bytes', 0)}B")
        for warning in warnings:
            print(f"WARN {warning}")
        for error in errors:
            print(f"FAIL {error}")
        if not errors:
            print("manifest OK")
    return errors, warnings


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hard-case suite library")
    parser.add_argument("root", nargs="?")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    if not args.root:
        parser.print_help()
        raise SystemExit(2)
    problems, _ = audit(args.root, quiet=args.quiet)
    raise SystemExit(1 if problems else 0)
