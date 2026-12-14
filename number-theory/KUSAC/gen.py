#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ["2 6\n", "3 4\n", "6 2\n"]


def answer(sausages, tasters):
    return tasters - math.gcd(sausages, tasters)


def oracle(text):
    tokens = text.split()
    return f"{answer(int(tokens[0]), int(tokens[1]))}\n"


assert oracle(SAMPLE[0]) == "4\n"
assert oracle(SAMPLE[1]) == "3\n"
assert oracle(SAMPLE[2]) == "0\n"

PLAN = [
    ("01_sample", [(2, 6), (3, 4), (6, 2)]),
    ("02_tiny", [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2)]),
    ("03_boundary", [(99, 100), (100, 99), (99, 99), (100, 98), (98, 100)]),
    ("04_structured", [(50, 50), (25, 100), (100, 25), (20, 80), (80, 20), (75, 75)]),
    ("05_adversarial", [(97, 100), (100, 97), (97, 89), (89, 97), (3, 100), (100, 3)]),
    ("08_max_input", [(100, 100)]),
    ("09_max_output", [(93, 100)]),
    ("12_numeric", [(1, 100), (100, 1)]),
    ("20_heuristic_trap", [(8, 12), (12, 8)]),
]
FIXED_PAIRS = [pair for _, pairs in PLAN for pair in pairs]
assert len(FIXED_PAIRS) == len(set(FIXED_PAIRS))

MAX_INPUT = "100 100\n"
MAX_OUTPUT_INPUT = "93 100\n"
assert len(MAX_INPUT) == 8
assert oracle(MAX_OUTPUT_INPUT) == "99\n"

suite = Suite("KUSAC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT),
              max_output_bytes=len(oracle(MAX_OUTPUT_INPUT)))

used = set(FIXED_PAIRS)


def pair_document(pair):
    used.add(pair)
    return f"{pair[0]} {pair[1]}\n"


for cls, pairs in PLAN:
    suite.add_many(cls, [pair_document(pair) for pair in pairs])


def random_block(rng, _count):
    while True:
        pair = (rng.randint(1, 100), rng.randint(1, 100))
        if pair not in used:
            return pair_document(pair)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    for sausages in range(1, 11):
        for tasters in range(1, 11):
            if (sausages, tasters) in used:
                continue
            used.add((sausages, tasters))
            yield f"n{sausages:02d}m{tasters:02d}", f"{sausages} {tasters}\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("10_format", [
    " 1  2 \n",
    "1 2\r\n",
    "1\n2\n",
])
suite.add("13_long_run", "maximum_values_tab", "97\t100\n")
suite.add("14_extreme", "combined_maxima", "100 100", raw=True)
suite.add_many("15_envelope", [
    "01 02\n",
    "3\t7\n",
    "5 9   \n",
])
suite.add("15_envelope", "no_final_newline", "8 12", raw=True)
suite.skip("11_state", "single-case input: the statement defines one line per run, so no repeated case can leak state")
suite.skip("16_recursion", "one gcd call has no recursive structure or chain to deepen")
suite.skip("17_memory", "the program keeps two integers, so there is no allocation to size")
suite.skip("18_precision", "all values are exact integers below 10000, so no rounding boundary exists")
suite.skip("19_collision", "the solution uses no hashing, map or keyed container")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
