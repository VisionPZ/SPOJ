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

SAMPLE = "1\n0\n"


def area(length):
    radius = length / math.pi
    return math.pi * radius * radius / 2


def oracle(text):
    lines = []
    for token in text.split():
        length = int(token)
        if length == 0:
            break
        lines.append(f"{area(length):.2f}")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "0.16\n"


def document(lengths):
    return "".join(f"{length}\n" for length in lengths) + "0\n"


generator = random.Random(20261210)
MAX_LENGTHS = [generator.randint(1, 100) for _ in range(2000)]
MAX_INPUT = document(MAX_LENGTHS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100] * 200)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FENCE1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([2]),
    document([1, 1]),
    document([]),
])
suite.add_many("03_boundary", [
    document([100]),
    document([4]),
    document([99, 100]),
    document([50]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document([10] * 10),
    document([100 - index for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([100] * 50),
    document([1] * 50),
    document([1, 100] * 25),
])

suite.random_cases(lambda rng, count: document([rng.randint(1, 100) for _ in range(6)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 101, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lengths", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 0 \n",
    "1\r\n2\r\n0\r\n",
    "1\n2\n0",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "maximum_length", document([100, 100]))
suite.add("13_long_run", "many_lengths", document(MAX_LENGTHS[:1000]))
suite.add("14_extreme", "combined_maxima", document([100] * 500))
suite.add("15_envelope", "no_final_newline", "1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\t2\t0\n")
suite.skip("16_recursion", "a direct formula with no recursion")
suite.skip("17_memory", "one integer of state")
suite.skip("18_precision", "a single double division then two-digit rounding; exhaustive covers it")
suite.skip("19_collision", "no hashing is used, only real arithmetic")
suite.skip("20_heuristic_trap", "the semicircle is the proven optimum, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
