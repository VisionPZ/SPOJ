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
    ("06_random", "seeded random, at least 32 seeds"),
    ("07_exhaustive", "every input in a small exhaustive space"),
    ("08_max_input", "legal maximum input size"),
    ("09_max_output", "legal maximum output size"),
    ("10_format", "blank lines, spare spaces, case layout"),
    ("11_state", "repeated cases that expose leaked state"),
    ("12_numeric", "numeric extremes and overflow boundaries"),
    ("13_long_run", "legal maximum repeated many times"),
    ("14_extreme", "combined maxima in one legal case"),
    ("15_envelope", "EOF, leading zeros, tabs, CRLF, trailing spaces"),
    ("16_recursion", "deepest legal recursion or chain"),
    ("17_memory", "largest legal allocation"),
    ("18_precision", "rounding boundaries and long arithmetic chains"),
    ("19_collision", "anti-hash and clustered keys"),
    ("20_heuristic_trap", "legal case where a greedy choice is wrong"),
)
BASE_CLASSES = tuple(name for name, _ in CASE_CLASSES[:12])
EXTENDED_CLASSES = tuple(name for name, _ in CASE_CLASSES[12:])
MANDATORY_EXTENDED = ("13_long_run", "14_extreme", "15_envelope")
OPTIONAL_EXTENDED = ("16_recursion", "17_memory", "18_precision",
                     "19_collision", "20_heuristic_trap")
REQUIRED = tuple(name for name, _ in CASE_CLASSES)
MAX_TOTAL_BYTES = 64 * 1024 * 1024
GENERIC_SKIP_REASONS = {"n/a", "na", "none", "not applicable", "no", "skip"}


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalized(text):
    if not text:
        return ""
    return text if text.endswith("\n") else text + "\n"


def _valid_skip_reason(reason):
    if not isinstance(reason, str):
        return False
    cleaned = reason.strip().lower()
    return len(cleaned) >= 20 and cleaned not in GENERIC_SKIP_REASONS


class Suite:
    def __init__(self, code, oracle, root, min_random_seeds=None,
                 max_total_bytes=MAX_TOTAL_BYTES, level=1,
                 max_input_bytes=None, max_output_bytes=None):
        if level not in (1, 2):
            raise ValueError(f"{code}: suite level must be 1 or 2")
        self.code = code
        self.oracle = oracle
        self.root = Path(root)
        self.level = level
        self.max_total_bytes = max_total_bytes
        self.max_input_bytes = max_input_bytes
        self.max_output_bytes = max_output_bytes
        if min_random_seeds is None:
            min_random_seeds = 32 if level == 2 else 16
        self.min_random_seeds = min_random_seeds
        self.cases = []
        self.skips = {}
        self.input_hashes = {}

    def required_classes(self):
        return REQUIRED if self.level == 2 else BASE_CLASSES

    def skip(self, cls, reason):
        if cls not in REQUIRED:
            raise ValueError(f"unknown class {cls}")
        if cls not in self.required_classes():
            raise ValueError(f"{self.code}: class {cls} is not part of level {self.level}")
        if cls in MANDATORY_EXTENDED:
            raise ValueError(f"{self.code}: class {cls} cannot be skipped")
        if not _valid_skip_reason(reason):
            raise ValueError(
                f"{self.code}: skip reason for {cls} must be at least 20 "
                "characters and name the statement feature making it impossible")
        self.skips[cls] = reason.strip()

    def add(self, cls, label, text, seed="", expected=None, raw=False):
        if cls not in REQUIRED:
            raise ValueError(f"unknown class {cls}")
        if cls not in self.required_classes():
            raise ValueError(
                f"{self.code}: class {cls} needs suite level 2, not level {self.level}")
        if cls in self.skips:
            raise ValueError(f"class {cls} is skipped and cannot take cases")
        body = text if raw else normalized(text)
        expected_text = self.oracle(body) if expected is None else expected
        if not raw:
            expected_text = normalized(expected_text)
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
            "expected": expected_text,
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

    def random_cases(self, make_block, seeds=None, per_seed=50):
        if seeds is None:
            seeds = self.min_random_seeds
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
        missing = [cls for cls in self.required_classes()
                   if cls not in present and cls not in self.skips]
        return present, missing

    def random_seed_count(self):
        seeds = {case["seed"] for case in self.cases
                 if case["class"] == "06_random" and case["seed"]}
        return len(seeds)

    def _check_level_two(self):
        if self.level != 2:
            return
        if self.max_input_bytes is None or self.max_input_bytes <= 0:
            raise ValueError(f"{self.code}: level 2 needs max_input_bytes")
        if self.max_output_bytes is None or self.max_output_bytes <= 0:
            raise ValueError(f"{self.code}: level 2 needs max_output_bytes")
        present = {case["class"] for case in self.cases}
        for cls in MANDATORY_EXTENDED:
            if cls not in present:
                raise ValueError(f"{self.code}: mandatory class {cls} is missing")
        for cls in OPTIONAL_EXTENDED:
            if cls not in present and cls not in self.skips:
                raise ValueError(f"{self.code}: class {cls} is neither present nor skipped")
        seeds = self.random_seed_count()
        if seeds < 32:
            raise ValueError(
                f"{self.code}: {seeds} random seeds, level 2 needs at least 32")
        random_cases = sum(1 for case in self.cases if case["class"] == "06_random")
        if random_cases < 32:
            raise ValueError(
                f"{self.code}: {random_cases} random cases, level 2 needs at least 32")
        if len(self.cases) < 60:
            raise ValueError(
                f"{self.code}: {len(self.cases)} cases, level 2 needs at least 60")
        max_input = max((len(case["text"].encode("utf-8")) for case in self.cases),
                        default=0)
        max_output = max((len(case["expected"].encode("utf-8")) for case in self.cases),
                         default=0)
        if max_input * 10 < self.max_input_bytes * 9:
            raise ValueError(
                f"{self.code}: largest input {max_input} bytes is below 90% of "
                f"the {self.max_input_bytes} byte target")
        if max_output * 10 < self.max_output_bytes * 9:
            raise ValueError(
                f"{self.code}: largest output {max_output} bytes is below 90% of "
                f"the {self.max_output_bytes} byte target")

    def write(self):
        self._check_level_two()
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
        max_input = max((row["bytes"] for row in rows), default=0)
        max_output = max((row["output_bytes"] for row in rows), default=0)
        report = {
            "code": self.code,
            "generator": "bin/spoj_hardcases.py",
            "suite_level": self.level,
            "random_seed_count": self.random_seed_count(),
            "classes": [{"name": name, "purpose": purpose} for name, purpose in CASE_CLASSES],
            "skips": self.skips,
            "case_count": len(rows),
            "unique_inputs": len(self.input_hashes),
            "total_input_bytes": total_in,
            "total_output_bytes": total_out,
            "max_input_bytes": max_input,
            "max_output_bytes": max_output,
            "max_input_target": self.max_input_bytes,
            "max_output_target": self.max_output_bytes,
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
          min_max_input=4096, min_max_output=1024,
          require_extended=False, min_random_seeds=16):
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
    level = report.get("suite_level", 1)
    extended = require_extended or level >= 2
    covered = present | set(skips)
    required_classes = CASE_CLASSES if extended else CASE_CLASSES[:12]
    missing = [cls for cls, _ in required_classes
               if cls not in present and cls not in skips]
    if len(covered if extended else present) < min_classes:
        errors.append(f"only {len(covered if extended else present)} classes, need {min_classes}")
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
    if require_extended:
        if level < 2:
            errors.append(f"suite level {level}, need level 2")
        for cls in MANDATORY_EXTENDED:
            if cls not in present:
                errors.append(f"mandatory class {cls} is missing")
        for cls in OPTIONAL_EXTENDED:
            if cls not in present:
                reason = skips.get(cls, "")
                if not _valid_skip_reason(reason):
                    errors.append(f"class {cls} is missing without a specific skip reason")
        seeds = report.get("random_seed_count")
        if seeds is None:
            seeds = len({case.get("seed") for case in report.get("cases", [])
                         if case.get("class") == "06_random" and case.get("seed")})
        if seeds < max(32, min_random_seeds):
            errors.append(f"only {seeds} random seeds, need 32")
        target_in = report.get("max_input_target")
        target_out = report.get("max_output_target")
        if target_in and max_input * 10 < target_in * 9:
            errors.append(
                f"largest input {max_input} bytes is below 90% of the {target_in} target")
        if target_out and max_output * 10 < target_out * 9:
            errors.append(
                f"largest output {max_output} bytes is below 90% of the {target_out} target")
    if not quiet:
        covered = len(present) + len([cls for cls in skips if cls not in present])
        print(f"manifest level={level} classes={len(present)} "
              f"covered={covered} cases={len(report.get('cases', []))} "
              f"unique={len(seen)} seeds={report.get('random_seed_count', 0)} "
              f"in={report.get('total_input_bytes', 0)}B "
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
