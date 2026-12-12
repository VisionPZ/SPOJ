#!/usr/bin/env python3
import itertools
import sys
from math import factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n2\n4\n"
DIRECTIONS = ((1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1))
MAX_STEPS = 14
MAX_INPUT_CASES = 200000
MAX_OUTPUT_CASES = 100000


def closed_walks(steps):
    total = 0
    for prefix in itertools.product(range(steps + 1), repeat=5):
        used = sum(prefix)
        if used > steps:
            continue
        counts = prefix + (steps - used,)
        x = sum(count * direction[0] for count, direction in zip(counts, DIRECTIONS))
        y = sum(count * direction[1] for count, direction in zip(counts, DIRECTIONS))
        if x != 0 or y != 0:
            continue
        ways = factorial(steps)
        for count in counts:
            ways //= factorial(count)
        total += ways
    return total


WALKS = [closed_walks(steps) for steps in range(MAX_STEPS + 1)]

assert WALKS[2] == 6
assert WALKS[4] == 90
assert WALKS[3] == 12


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        steps = int(tokens[position])
        position += 1
        lines.append(str(WALKS[steps]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n90\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{steps}\n" for steps in cases)


MAX_INPUT = document([index % MAX_STEPS + 1 for index in range(MAX_INPUT_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_STEPS] * MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MBEEWALK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2]),
])
suite.add_many("03_boundary", [
    document([14]),
    document([1, 14]),
    document([1] * 14),
])
suite.add_many("04_structured", [
    document(list(range(1, MAX_STEPS + 1))),
    document(list(range(MAX_STEPS, 0, -1))),
    document([7] * 20),
    document(list(range(1, MAX_STEPS + 1)) * 3),
])
suite.add_many("05_adversarial", [
    document([14] * 1000),
    document([13, 14] * 500),
    document([1] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_STEPS) for _ in range(rng.randint(1, 1000))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [[first, second] for first in range(1, MAX_STEPS + 1)
             for second in range(1, MAX_STEPS + 1)]
    for index in range(0, len(pairs), 25):
        values = [steps for pair in pairs[index:index + 25] for steps in pair]
        yield f"g{index:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 4 \n",
    "2\r\n2\r\n4\r\n",
])
suite.add_many("11_state", [
    document([2, 4, 2, 4]),
    document([14, 1, 14, 1]),
    document([5, 5, 5, 5]),
])
suite.add_many("12_numeric", [
    document([14] * 100),
    document([14, 1, 13, 2]),
])
suite.add_many("13_long_run", [
    document([14] * 50000),
    document([14, 1] * 25000),
])
suite.add("14_extreme", "combined_maxima", document([14] * 99999 + [1]))
suite.add("15_envelope", "no_final_newline", "1\n14", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t4\n")
suite.add("15_envelope", "leading_zeros", "1\n014\n")
suite.add("15_envelope", "spaces_and_crlf", " 1 \r\n 14 \r\n")
suite.skip("16_recursion", "the walk table is a fixed 29x29 grid filled iteratively")
suite.skip("17_memory", "the walk table is a fixed 29x29 grid, far below the memory limit")
suite.skip("18_precision", "every count is an exact 64-bit integer, with no fractions")
suite.skip("19_collision", "no hashing is used; walks are indexed by coordinates")
suite.skip("20_heuristic_trap", "the walk count is exact dynamic programming, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
