#!/usr/bin/env python3
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n1 2\n1 -1\n"


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        first, second = int(tokens[2 * index + 1]), int(tokens[2 * index + 2])
        lines.append(str(abs(first - second) // math.gcd(abs(first), abs(second))))
    return "\n".join(lines) + "\n"


def brute(first, second):
    difference = abs(first - second)
    return len({Fraction(first * step, difference) % 1 for step in range(difference)})


assert oracle(SAMPLE) == "1\n2\n"

for first in range(-6, 7):
    for second in range(-6, 7):
        if first == 0 or second == 0 or first == second:
            continue
        formula = abs(first - second) // math.gcd(abs(first), abs(second))
        assert brute(first, second) == formula, (first, second)


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


generator = random.Random(20261210)
LIMIT = 2147483647
MAX_PAIRS = []
for _ in range(2000):
    first = generator.randint(-LIMIT, LIMIT) or 1
    second = generator.randint(-LIMIT, LIMIT) or -1
    if first == second:
        second = first + 1
    MAX_PAIRS.append((first, second))
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2 * index, index) for index in range(1, 2001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SPEED", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, -1)]),
    document([(2, 4)]),
    document([(2, 5)]),
    document([(3, 5)]),
    document([(4, 6)]),
    document([(-4, 6)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, -LIMIT)]),
    document([(LIMIT, LIMIT - 1)]),
    document([(-LIMIT, 1)]),
])
suite.add_many("04_structured", [
    document([(1, index) for index in range(2, 22)]),
    document([(-1, index) for index in range(2, 22)]),
    document([(index, -index) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(6, 10), (10, 6), (12, 18)]),
    document([(-6, 10), (6, -10)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(-1000, 1000) or 1, rng.randint(-1000, 1000) or 2) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 7) for second in range(first + 1, 7)]
    for index in range(0, len(pairs), 6):
        yield f"g{index:03d}", document(pairs[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "shared_factor", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 2 \n",
    "1\r\n1 2\r\n",
])
suite.add("12_numeric", "thirty_two_bit_extremes",
          document([(LIMIT, -LIMIT), (LIMIT, 1), (-LIMIT, -LIMIT + 1)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:1000]))
suite.add("14_extreme", "combined_maxima", document([(LIMIT, -LIMIT)] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\t1\t2\n")
suite.skip("11_state", "each pair is independent arithmetic")
suite.skip("16_recursion", "closed form with no recursion")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "differences use 64 bits so 32-bit extremes cannot overflow")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the lattice count is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
