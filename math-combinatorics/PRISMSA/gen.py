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

SAMPLE = "5\n10\n5\n100\n245\n5421\n"
SQRT3 = math.sqrt(3.0)


def closed(volume):
    return 3 * SQRT3 / 2 * (4 * volume) ** (2 / 3)


def numeric(volume):
    best = None
    side = 0.001
    while side <= 200:
        height = 2 * volume / (side * side * SQRT3 / 2)
        surface = side * side * SQRT3 / 2 + 3 * side * height
        if best is None or surface < best:
            best = surface
        side *= 1.0005
    return best


def oracle(text):
    return "\n".join(f"{closed(int(token)):.10f}" for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE).split()[0] == "30.3872837089"
for volume in range(1, 2000):
    assert abs(closed(volume) - numeric(volume)) <= 1e-2 * closed(volume), volume


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, 100000) for _ in range(2000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100000] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PRISMSA", oracle, ROOT, level=2,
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
    document([100000]),
    document([37]),
    document([99999]),
])
suite.add_many("04_structured", [
    document([index ** 3 for index in range(1, 47)]),
    document([10 ** power for power in range(0, 6)]),
    document(list(range(1, 101))),
])
suite.add_many("05_adversarial", [
    document([100000] * 20),
    document([1] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(101, 2101, 100):
        yield f"g{start:04d}", document(list(range(start, start + 100)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10 \n",
    "1\r\n10\r\n",
])
suite.add("12_numeric", "largest_volume", document([100000, 99999]))
suite.add("13_long_run", "many_values", document(MAX_VALUES[:1000]))
suite.add("14_extreme", "combined_maxima", document([100000] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n10", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n")
suite.skip("11_state", "each volume is an independent formula")
suite.skip("16_recursion", "the closed form has no recursion")
suite.skip("17_memory", "a few floating point scalars")
suite.skip("18_precision", "the judge allows a relative error of 10^-2, far above double error")
suite.skip("19_collision", "no hashing is used anywhere in this formula")
suite.skip("20_heuristic_trap", "the derivative optimum is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
