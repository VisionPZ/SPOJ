#!/usr/bin/env python3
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

SAMPLE = "05e0\n01e1\n42e0\n66e6\n00e0\n"


def encode(persons):
    zeros = 0
    remaining = persons
    while remaining % 10 == 0 and remaining >= 100:
        remaining //= 10
        zeros += 1
    return f"{remaining // 10}{remaining % 10}e{zeros}"


def simulate(persons):
    circle = list(range(1, persons + 1))
    position = 0
    while len(circle) > 1:
        position = (position + 1) % len(circle)
        circle.pop(position)
    return circle[0]


def survivor(persons):
    highest = 1
    while highest * 2 <= persons:
        highest *= 2
    return 2 * (persons - highest) + 1


def oracle(text):
    lines = []
    for token in text.split():
        first, second = int(token[0]), int(token[1])
        zeros = int(token[3:])
        if first == 0 and second == 0 and zeros == 0:
            break
        lines.append(str(survivor((first * 10 + second) * 10 ** zeros)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n5\n21\n64891137\n"

for persons in range(1, 200):
    assert survivor(persons) == simulate(persons), persons


def document(values):
    return "".join(encode(value) + "\n" for value in values) + "00e0\n"


generator = random.Random(20261210)
MAX_VALUES = [(generator.randint(1, 99)) * 10 ** generator.randint(0, 6) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([99 * 10 ** 6] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DANGER", oracle, ROOT, level=2,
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
    document([1, 99 * 10 ** 6]),
    document([10 ** 6]),
    document([10 ** 5]),
    document([89 * 10 ** 5]),
])
suite.add_many("04_structured", [
    document([2, 4, 8, 16, 32, 64, 100, 200, 400, 800]),
    document([10 ** power for power in range(0, 7)] + [12, 24, 48, 96]),
    document([2 ** power - 1 for power in range(1, 7)] + [2 ** power + 1 for power in range(1, 7)]),
])
suite.add_many("05_adversarial", [
    document([5, 10, 20, 40, 80]),
    document([99 * 10 ** 6, 98 * 10 ** 6]),
    document([6, 66, 6600]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 99) * 10 ** rng.randint(0, 6) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [persons for persons in range(1, 101)]
    for start in range(0, len(cases), 10):
        yield f"g{start:03d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_hundred_values", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 05e0 \n 01e1 \n 00e0 \n",
    "05e0\r\n01e1\r\n00e0\r\n",
    "05e0\n01e1\n00e0",
])
suite.add("12_numeric", "largest_input", document([99 * 10 ** 6, 90 * 10 ** 6]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([98 * 10 ** 6] * 500))
suite.add("15_envelope", "no_final_newline", "05e0\n00e0", raw=True)
suite.add("15_envelope", "tabs", "05e0\t01e1\t00e0\n")
suite.skip("11_state", "each run is one token stream with fresh variables")
suite.skip("16_recursion", "the bit scan is iterative")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "values below 10^8 are exact in 64-bit integers")
suite.skip("19_collision", "no hashing is used, only decimal arithmetic")
suite.skip("20_heuristic_trap", "the power-of-two formula is exact for the second-person game")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
