#!/usr/bin/env python3
import itertools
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

SAMPLE = "1\n1\n"


def compositions(total, parts, minimum):
    if parts == 1:
        if total >= minimum:
            yield (total,)
        return
    for first in range(minimum, total - minimum * (parts - 1) + 1):
        for rest in compositions(total - first, parts - 1, minimum):
            yield (first,) + rest


def best_probability(n):
    best = Fraction(0)
    for whites in compositions(n, n, 0):
        for blacks in compositions(n, n, 0):
            if any(whites[index] + blacks[index] == 0 for index in range(n)):
                continue
            total = sum(Fraction(whites[index], whites[index] + blacks[index])
                        for index in range(n))
            best = max(best, total / n)
    return best


for n in (1, 2, 3):
    assert best_probability(n) == Fraction(n, n + 1), (n, best_probability(n))


def oracle(text):
    return "\n".join(f"{int(token) / (int(token) + 1):.8f}" for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "0.50000000\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, 1000) for _ in range(20)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IEEEBGAM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([9]),
    document([999]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(0, 4)]),
    document(list(range(1, 21))),
    document(list(range(981, 1001))),
])
suite.add_many("05_adversarial", [
    document([1000] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 1001, 50):
        yield f"g{start:04d}", document(list(range(start, start + 50)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "largest_value", document([1000, 999]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[::-1]))
suite.add("14_extreme", "combined_maxima", document([998] * 20))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n")
suite.skip("16_recursion", "a closed formula with no recursion")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "the ratio is computed in double and printed with 8 decimals")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the optimal arrangement is proven, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
