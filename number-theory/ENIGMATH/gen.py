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

SAMPLE = "1\n2 3\n"


def brute(a, b):
    x = 1
    while (a * x) % b != 0:
        x += 1
    return x, a * x // b


for first in range(1, 12):
    for second in range(1, 12):
        divisor = math.gcd(first, second)
        assert brute(first, second) == (second // divisor, first // divisor)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        divisor = math.gcd(a, b)
        lines.append(f"{b // divisor} {a // divisor}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b in cases:
        text += f"{a} {b}\n"
    return text


generator = random.Random(20261210)
MAX_INPUT = document([(generator.randint(1, 1000000000),
                        generator.randint(1, 1000000000)) for _ in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999999937, 999999937)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ENIGMATH", oracle, ROOT, level=2,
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
    document([(1, 1000000000)]),
    document([(1000000000, 1)]),
    document([(1000000000, 1000000000)]),
    document([(999999937, 1000000000)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 51)]),
    document([(index, 100) for index in range(1, 51)]),
    document([(100, index) for index in range(1, 51)]),
    document([(2 ** exponent, 2 ** (exponent + 1)) for exponent in range(1, 30)]),
])
suite.add_many("05_adversarial", [
    document([(999999937, 999999929)]),
    document([(999999937, 2)]),
    document([(536870912, 999999937)]),
    document([(1, 999999937)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        a = rng.randint(1, 1000000000)
        b = rng.randint(1, 1000000000)
        cases.append((a, b))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 9) for b in range(1, 9)]
    for index in range(0, len(cases), 16):
        yield f"g{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_pairs", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "equal_primes", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  3 \n",
    SAMPLE.replace("\n", "\r\n"),
    "2\n2\t3\n4 6\n",
])
suite.add_many("11_state", [
    document([(2, 3), (2, 3)]),
    document([(2, 3), (3, 2)]),
])
suite.add_many("12_numeric", [
    document([(1000000000, 999999937)]),
    document([(999999937, 999999937)]),
])
suite.add("13_long_run", "thousand_coprime", document(
    [(index, index + 1) for index in range(1, 1001)]))
suite.add("14_extreme", "alternating", document(
    [(1000000000, 1)] * 500 + [(1, 1000000000)] * 500))
suite.add_many("15_envelope", [
    " 1 \n 2 \t 3 \n",
    "1\n2 9",
])
suite.skip("16_recursion", "the euclid loop is iterative, not recursive")
suite.skip("17_memory", "two 64-bit values hold the whole state")
suite.skip("18_precision", "gcd is exact integer arithmetic, no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used")
suite.add_many("20_heuristic_trap", [
    document([(4, 6)]),
    document([(6, 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
