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

SAMPLE = "1\n4\n"


def answer(side_count):
    questions = 1
    covered = 1
    while covered < side_count:
        covered <<= 1
        questions += 1
    return questions


for side_count in range(1, 5000):
    naive = 1
    while (1 << (naive - 1)) < side_count:
        naive += 1
    assert answer(side_count) == naive


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(answer(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n"


def document(sides):
    return f"{len(sides)}\n" + "".join(f"{side}\n" for side in sides)


MAX_INPUT = document([1000000] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([524289] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "21\n" * 100

suite = Suite("ADV04J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([5]),
    document([6]),
])
suite.add_many("03_boundary", [
    document([3, 1000000]),
    document([524287, 524288]),
    document([524288, 524289]),
])
suite.add_many("04_structured", [
    document(list(range(3, 23))),
    document(list(range(1000000, 999980, -1))),
    document([1000] * 20),
    document([7, 7, 7, 8, 8, 8, 9, 9, 9]),
])
suite.add_many("05_adversarial", [
    document([(1 << power) - 1 for power in range(2, 20)]),
    document([(1 << power) + 1 for power in range(2, 20)]),
    document([1 << power for power in range(2, 20)]),
])


def random_block(rng, count):
    return document([rng.randint(3, 1000000) for _ in range(rng.randint(1, 10))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(3, 43))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_sides", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4 \n",
    "1\r\n4\r\n",
    "2\n4\n5\n",
    "1\n\t4\n",
])
suite.add_many("11_state", [
    document([4, 4]),
    document([4, 5, 4]),
    document([1000000, 3, 1000000]),
])
suite.add_many("12_numeric", [
    document([1000000]),
    document([999999]),
    document([524288]),
])
suite.add("13_long_run", "hundred_near_max", document([999999] * 100))
suite.add("14_extreme", "alternating_maxima", document(
    [1000000 if index % 2 == 0 else 999999 for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n4", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n4   \n")
suite.skip("16_recursion", "the closed formula has no recursion or chain to deepen")
suite.skip("17_memory", "nothing is allocated beyond two integer counters")
suite.skip("18_precision", "powers of two are exact integers, no floating point")
suite.skip("19_collision", "no hashing or key clustering exists in the formula")
suite.add("20_heuristic_trap", "floor_would_be_wrong", document([9, 17, 33, 1000000]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
