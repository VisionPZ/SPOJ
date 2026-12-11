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

SAMPLE = "3\n1\n2\n5\n"
LIMIT = 1000000


def direct(value):
    return sum(value * other // math.gcd(value, other) for other in range(1, value + 1))


phi_table = list(range(LIMIT + 1))
for value in range(2, LIMIT + 1):
    if phi_table[value] == value:
        for multiple in range(value, LIMIT + 1, value):
            phi_table[multiple] -= phi_table[multiple] // value

weighted_table = [0] * (LIMIT + 1)
for divisor in range(2, LIMIT + 1):
    contribution = divisor * phi_table[divisor]
    for multiple in range(divisor, LIMIT + 1, divisor):
        weighted_table[multiple] += contribution

answers = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    answers[value] = value * (1 + weighted_table[value] // 2)


def oracle(text):
    tokens = text.split()
    return "\n".join(str(answers[int(tokens[index + 1])])
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "1\n4\n55\n"

for value in range(1, 301):
    assert direct(value) == answers[value], value


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(300000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(1, 300001)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCMSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([6]),
    document([12]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(0, 20)]),
    document([720720, 831600, 942480, 982800]),
    document(list(range(1, 101))),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 100),
    document(list(range(LIMIT, LIMIT - 100, -1))),
    document([1] * 100),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 25):
        yield f"g{start:03d}", document(list(range(start, start + 25)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "three_hundred_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 5 \n",
    "3\r\n1\r\n2\r\n5\r\n",
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT, LIMIT]))
suite.add("13_long_run", "many_queries", document([LIMIT] * 100000 + [999983] * 100000))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 300000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n")
suite.skip("11_state", "the sieve is computed once and queries never mutate it")
suite.skip("16_recursion", "the totient sieve is iterative")
suite.skip("17_memory", "three arrays of a million entries")
suite.skip("18_precision", "the answer stays below 2^63; the halving is exact because the sum is even")
suite.skip("19_collision", "divisors are visited directly by the sieve, never hashed")
suite.skip("20_heuristic_trap", "the divisor identity is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
