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

SAMPLE = "2 3\n1 2\n0 0\n"


def search(width, height):
    side = 1
    while side % width or side % height:
        side += 1
    return (side // width) * (side // height)


def formula(width, height):
    common = math.gcd(width, height)
    return (width // common) * (height // common)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens), 2):
        width, height = int(tokens[index]), int(tokens[index + 1])
        if width == 0 and height == 0:
            break
        lines.append(str(formula(width, height)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n2\n"

for width in range(1, 60):
    for height in range(1, 60):
        assert search(width, height) == formula(width, height), (width, height)


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs) + "0 0\n"


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(1, 999999), generator.randint(1, 999999)) for _ in range(2000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999983, 999979)] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC09B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
])
suite.add_many("03_boundary", [
    document([(1, 999999)]),
    document([(999999, 1)]),
    document([(999983, 999979)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 50)]),
    document([(index, 2 * index) for index in range(1, 50)]),
    document([(6, index) for index in range(1, 50)]),
])
suite.add_many("05_adversarial", [
    document([(999999, 999998)]),
    document([(2 * 3 * 5 * 7 * 11 * 13, 17 * 19 * 23)]),
    document([(1, 1)] * 10),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 999999), rng.randint(1, 999999)) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(1, 11) for b in range(1, 11)]
    for start in range(0, len(pairs), 10):
        yield f"g{start:03d}", document(pairs[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_large_primes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  3 \n 1  2 \n 0 0 \n",
    "2 3\r\n1 2\r\n0 0\r\n",
])
suite.add("12_numeric", "maximum_product", document([(999983, 999979), (999999, 999998)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:1000]))
suite.add("14_extreme", "combined_maxima", document([(999983, 999979)] * 500))
suite.add("15_envelope", "no_final_newline", "2 3\n0 0", raw=True)
suite.add("15_envelope", "tabs", "2\t3\n0 0\n")
suite.skip("11_state", "each pair is independent arithmetic")
suite.skip("16_recursion", "the Euclid gcd is iterative with no recursion")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "the tile count stays below 10^12 in 64 bits")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the lcm formula is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
