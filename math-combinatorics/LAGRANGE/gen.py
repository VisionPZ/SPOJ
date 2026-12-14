#!/usr/bin/env python3
import itertools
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

LIMIT = 1 << 15
MAX_NUMBER = LIMIT - 1

SAMPLE = "1\n25\n2003\n211\n20007\n0\n"


def build_counts():
    counts = [0] * LIMIT
    a = 1
    while a * a < LIMIT:
        square_a = a * a
        counts[square_a] += 1
        b = a
        while square_a + b * b < LIMIT:
            sum_b = square_a + b * b
            counts[sum_b] += 1
            c = b
            while sum_b + c * c < LIMIT:
                sum_c = sum_b + c * c
                counts[sum_c] += 1
                d = c
                while sum_c + d * d < LIMIT:
                    counts[sum_c + d * d] += 1
                    d += 1
                c += 1
            b += 1
        a += 1
    return counts


COUNTS = build_counts()


def brute(value):
    squares = [root * root for root in range(1, int(value ** 0.5) + 1)]
    total = 0
    for size in range(1, 5):
        for combo in itertools.combinations_with_replacement(squares, size):
            if sum(combo) == value:
                total += 1
    return total


for trial in range(1, 121):
    assert COUNTS[trial] == brute(trial), trial


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(COUNTS[value]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n48\n7\n738\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, MAX_NUMBER) for _ in range(255)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
DENSEST = max(range(1, LIMIT), key=lambda value: COUNTS[value])
MAX_OUTPUT = document([DENSEST] * 255)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LAGRANGE", oracle, ROOT, level=2,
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
    document([MAX_NUMBER]),
    document([MAX_NUMBER - 1]),
    document([1, MAX_NUMBER]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([value % 7 + 1 for value in range(100)]),
])
suite.add_many("05_adversarial", [
    document([7, 15, 23, 28, 31, 39, 47, 55]),
    document([DENSEST, DENSEST - 1, DENSEST + 1]),
    document([4 ** power * (8 * offset + 7)
              for power in range(3) for offset in range(6)]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_NUMBER) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "densest_number", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 25 \n 2003 \n 0 \n",
    "1\r\n25\r\n2003\r\n0\r\n",
    "1\t25\t2003\t0\n",
])
suite.add_many("11_state", [
    document([25, 25]),
    document([2003, 25, 2003]),
])
suite.add_many("12_numeric", [
    document([MAX_NUMBER] * 10),
    document([16384, 16385, 32767]),
])
suite.add("13_long_run", "every_small_number", document(list(range(1, 256))))
suite.add("14_extreme", "combined_maxima", document([MAX_NUMBER] * 254 + [1]))
suite.add("15_envelope", "no_final_newline", "1\n25\n0", raw=True)
suite.add("15_envelope", "leading_zeros", "0001\n0025\n0000\n")
suite.add("15_envelope", "trailing_spaces", "1   \n25   \n0   \n")
suite.skip("16_recursion", "four nested loops with fixed bounds, no recursion anywhere")
suite.skip("17_memory", "a fixed 128 KiB static table, independent of the input")
suite.skip("18_precision", "all arithmetic is exact integer addition below 2^15")
suite.skip("19_collision", "the table is indexed directly by the number, no hashing")
suite.add("20_heuristic_trap", "greedy_largest_square", document([23, 28, 31, 12, 15]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
