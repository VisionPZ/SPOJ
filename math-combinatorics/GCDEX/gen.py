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

SAMPLE = "10\n100\n200000\n0\n"
LIMIT = 200000

phi = list(range(LIMIT + 1))
for value in range(2, LIMIT + 1):
    if phi[value] == value:
        for multiple in range(value, LIMIT + 1, value):
            phi[multiple] -= phi[multiple] // value
prefix = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    prefix[value] = prefix[value - 1] + phi[value]
answers = [0] * (LIMIT + 1)
difference = [0] * (LIMIT + 2)
for divisor in range(1, LIMIT + 1):
    for quotient in range(2, LIMIT // divisor + 1):
        contribution = divisor * (prefix[quotient] - 1)
        start = divisor * quotient
        end = min(LIMIT, start + divisor - 1)
        difference[start] += contribution
        difference[end + 1] -= contribution
running = 0
for value in range(1, LIMIT + 1):
    running += difference[value]
    answers[value] = running


def direct(value):
    total = 0
    for first in range(1, value):
        for second in range(first + 1, value + 1):
            total += math.gcd(first, second)
    return total


for value in range(2, 101):
    assert answers[value] == direct(value), value


def oracle(text):
    return "\n".join(str(answers[int(token)]) for token in text.split() if int(token) != 0) + "\n"


assert oracle(SAMPLE) == "67\n13015\n143295493160\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(2, LIMIT) for _ in range(20000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCDEX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([5]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([7]),
    document([LIMIT - 1]),
    document([99998]),
])
suite.add_many("04_structured", [
    document([value for value in range(2, 102)]),
    document([2 ** power for power in range(1, 17)]),
    document([index for index in range(LIMIT, LIMIT - 100, -1)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 10),
    document([720720 % LIMIT + 2] * 10),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(2, 202, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "repeated_limit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 \n 100 \n 0 \n",
    "10\r\n100\r\n0\r\n",
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:5000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 2000))
suite.add("15_envelope", "no_final_newline", "10\n100\n0", raw=True)
suite.add("15_envelope", "tabs", "10\t100\t0\n")
suite.skip("11_state", "the prefix table is built once and queries never change it")
suite.skip("16_recursion", "the totient sieve is iterative")
suite.skip("17_memory", "two arrays of a million 64-bit entries")
suite.skip("18_precision", "G fits a signed 64-bit integer per the statement")
suite.skip("19_collision", "quotients index arrays directly, never hashed")
suite.skip("20_heuristic_trap", "the divisor identity is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
