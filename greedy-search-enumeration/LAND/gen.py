#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ANSWER_LIMIT = 2 ** 63

CACHE = {}


def solve(block_count):
    if block_count in CACHE:
        return CACHE[block_count]
    doubled_area = 2 * block_count
    root_area = isqrt(doubled_area)
    if root_area * root_area == doubled_area:
        pair = (root_area, 1)
    else:
        side = root_area + 1
        block_side = 1
        residue = side * side - doubled_area
        while residue != 1:
            if residue == -1:
                side, block_side = side * side + doubled_area * block_side * block_side, 2 * side * block_side
                break
            step = abs(residue)
            first_multiplier = (-side * pow(block_side, -1, step)) % step
            target_root = isqrt(doubled_area)
            base = (target_root - first_multiplier) // step
            best = None
            for offset in (base - 1, base, base + 1):
                multiplier = first_multiplier + offset * step
                if multiplier <= 0:
                    continue
                gap = abs(multiplier * multiplier - doubled_area)
                if best is None or gap < best[0] or (gap == best[0] and multiplier < best[1]):
                    best = (gap, multiplier)
            multiplier = best[1]
            side, block_side, residue = (
                (side * multiplier + doubled_area * block_side) // residue,
                (side + block_side * multiplier) // residue,
                (multiplier * multiplier - doubled_area) // residue,
            )
        pair = (abs(side), abs(block_side))
    CACHE[block_count] = pair
    return pair


def oracle(text):
    counts = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        counts.append(value)
    lines = []
    for number, count in enumerate(counts, 1):
        side, block_side = solve(count)
        lines.append(f"Case {number}: {side} {block_side}")
    return "\n".join(lines) + "\n" if lines else ""


def block_counts(counts):
    return "".join(f"{value}\n" for value in counts) + "0\n"


def fits_signed_64(count):
    return solve(count)[0] < ANSWER_LIMIT and solve(count)[1] < ANSWER_LIMIT


LEGAL = [value for value in range(1, 10001) if fits_signed_64(value)]
ADVERSARIAL = [302, 359, 362, 674, 788, 838, 907, 917, 971, 1018, 6621]

SAMPLE_IN = "1\n2\n0\n"
SAMPLE_OUT = "Case 1: 3 2\nCase 2: 2 1\n"

assert solve(1) == (3, 2)
assert solve(3) == (5, 2)
assert solve(302) == (5972991296311683199, 243037569063951720)
assert solve(6621) == (8987289718054858751, 78100164792027200)
assert len(LEGAL) == 6921 and 10000 not in LEGAL
assert oracle(SAMPLE_IN) == SAMPLE_OUT


def random_block(rng, count):
    return block_counts([rng.choice(LEGAL) for _ in range(count)])


def exhaustive_blocks():
    for start in range(1, 65, 8):
        yield f"n{start:02d}", block_counts(list(range(start, start + 8)))


suite = Suite("LAND", oracle, ROOT)
suite.sample(SAMPLE_IN)
suite.add_many("02_tiny", [
    block_counts([1]),
    block_counts([2]),
    block_counts([3]),
    block_counts([4]),
    block_counts([5]),
    block_counts([1, 2, 3]),
])
suite.add_many("03_boundary", [
    block_counts([1, 9999]),
    block_counts([9999, 1]),
    block_counts([9997, 9999]),
    block_counts([8, 9999, 6621]),
    block_counts([6621]),
    block_counts([359]),
    block_counts([2, 8, 18, 32, 50, 72, 98, 128]),
])
suite.add_many("04_structured", [
    block_counts(list(range(1, 51))),
    block_counts(list(range(50, 0, -1))),
    block_counts([7] * 30),
    block_counts([3, 9] * 15),
    block_counts(list(range(298, 307))),
    block_counts([2, 4, 6, 8, 10, 12, 14, 16] * 2),
])
suite.add_many("05_adversarial", [
    block_counts([302]),
    block_counts([359, 302]),
    block_counts(ADVERSARIAL),
    block_counts(sorted(ADVERSARIAL, reverse=True)),
    block_counts([6621, 302]),
    block_counts([6621] * 3),
])
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "legal_all", block_counts(LEGAL))
suite.add("09_max_output", "legal_reverse", block_counts(sorted(LEGAL, reverse=True)))
suite.add_many("10_format", [
    "1\r\n302\r\n0\r\n",
    " 1 \n\t302\t\n 0 \n",
    "9999\n  0\n",
])
suite.add_many("11_state", [
    block_counts([302] * 20),
    block_counts([6621, 302] * 10),
    block_counts([1, 9999, 2, 9997] * 10),
    block_counts([359, 6621, 359, 6621, 302, 302] * 5),
])
suite.add_many("12_numeric", [
    block_counts([6621, 359, 302]),
    block_counts([359, 6621]),
    block_counts([302, 359]),
    block_counts([9996, 9997, 9999, 6621]),
])

LEGAL_SET = set(LEGAL)
for case in suite.cases:
    for token in case["text"].split():
        value = int(token)
        if value != 0:
            assert value in LEGAL_SET, (case["name"], value)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
