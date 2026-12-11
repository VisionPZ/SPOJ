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

SAMPLE = "9\n10\n"
LIMIT = 10 ** 18


def formula(n):
    if n <= 9:
        return n * n
    quotient, remainder = divmod(n - 9, 9)
    return 81 * (quotient + 1) + remainder * remainder


def exact(n):
    value = ((10 ** n - 1) // 9) ** 2
    return sum(map(int, str(value)))


def oracle(text):
    return "\n".join(str(formula(int(token))) for token in text.split()) + "\n"


assert oracle(SAMPLE) == "81\n82\n"

for n in range(1, 1001):
    assert formula(n) == exact(n), n


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GUANGGUN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([5]),
    document([6]),
    document([7]),
    document([8]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([9]),
    document([10]),
])
suite.add_many("04_structured", [
    document([9 * index for index in range(1, 20)]),
    document([9 * index + 1 for index in range(1, 20)]),
    document([9 * index - 1 for index in range(1, 20)]),
])
suite.add_many("05_adversarial", [
    document([LIMIT] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "g0001", document(list(range(1, 1001)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 9 \n 10 \n",
    "9\r\n10\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_value", document([LIMIT, LIMIT - 1]))
suite.add("13_long_run", "many_values", document([9 * 10 ** 17] * 50))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 50))
suite.add("15_envelope", "no_final_newline", "9\n10", raw=True)
suite.add("15_envelope", "tabs", "9\t10\n")
suite.skip("16_recursion", "the closed form has no recursion")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "the answer approaches 9*10^18 and fits 64 bits")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the carry-count formula is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
