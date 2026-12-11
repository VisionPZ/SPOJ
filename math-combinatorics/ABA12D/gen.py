#!/usr/bin/env python3
import bisect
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

SAMPLE = "2\n1 5\n9 10\n"
LIMIT = 1000000

sigma = [0] * (LIMIT + 1)
for divisor in range(1, LIMIT + 1):
    for multiple in range(divisor, LIMIT + 1, divisor):
        sigma[multiple] += divisor
highest = max(sigma)
composite = bytearray([0]) * (highest + 1)
composite[0] = composite[1] = 1
value = 2
while value * value <= highest:
    if not composite[value]:
        composite[value * value::value] = b"\x01" * len(range(value * value, highest + 1, value))
    value += 1
k_numbers = [n for n in range(1, LIMIT + 1) if not composite[sigma[n]]]


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        first, second = int(tokens[2 * index + 1]), int(tokens[2 * index + 2])
        lines.append(str(bisect.bisect_right(k_numbers, second)
                         - bisect.bisect_left(k_numbers, first)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1\n"


def sigma_by_factors(value):
    total = 0
    divisor = 1
    while divisor * divisor <= value:
        if value % divisor == 0:
            total += divisor
            if divisor != value // divisor:
                total += value // divisor
        divisor += 1
    return total


for value in range(1, 2000):
    assert sigma[value] == sigma_by_factors(value), value


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


generator = random.Random(20261210)
MAX_PAIRS = []
for _ in range(10000):
    first = generator.randint(1, LIMIT)
    second = generator.randint(first, LIMIT)
    MAX_PAIRS.append((first, second))
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABA12D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(2, 2)]),
    document([(4, 4)]),
    document([(3, 3)]),
    document([(5, 5)]),
    document([(10, 10)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(1, 2)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 50)]),
    document([(1, 10 ** power) for power in range(0, 7)]),
    document([(index * 1000 + 1, index * 1000 + 1000) for index in range(0, 20)]),
])
suite.add_many("05_adversarial", [
    document([(720720, 720720)]),
    document([(1, LIMIT)] * 5),
    document([(999999, 1000000)]),
])

suite.random_cases(lambda rng, count: document(
    [tuple(sorted((rng.randint(1, LIMIT), rng.randint(1, LIMIT)))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(start, start + 19) for start in range(1, 201, 20)]
    yield "g000", document(pairs)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_range_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  5 \n",
    "1\r\n1 5\r\n",
])
suite.add_many("11_state", [
    document([(1, 5), (1, 5)]),
    document([(1, 5), (9, 10), (1, 5)]),
])
suite.add("12_numeric", "maximum_value", document([(LIMIT, LIMIT), (1, LIMIT)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:5000]))
suite.add("14_extreme", "combined_maxima", document([(1, LIMIT)] * 2000))
suite.add("15_envelope", "no_final_newline", "1\n1 5", raw=True)
suite.add("15_envelope", "tabs", "1\t1\t5\n")
suite.skip("16_recursion", "the sieve is iterative")
suite.skip("17_memory", "two arrays of a million entries")
suite.skip("18_precision", "divisor sums are exact integers below five million")
suite.skip("19_collision", "values are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "the sieve is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
