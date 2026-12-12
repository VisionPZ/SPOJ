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

SAMPLE = "5\n2 5\n3 8\n1 10\n7 14\n2 5\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])) for index in range(count)]


def dynamic(rectangles):
    end_short, end_long = rectangles[0]
    previous_short, previous_long = rectangles[0][1], rectangles[0][0]
    for first, second in rectangles[1:]:
        short_from_short = end_short + abs(second - previous_short)
        short_from_long = end_long + abs(second - previous_long)
        long_from_short = end_short + abs(first - previous_short)
        long_from_long = end_long + abs(first - previous_long)
        end_short = first + max(short_from_short, short_from_long)
        end_long = second + max(long_from_short, long_from_long)
        previous_short, previous_long = second, first
    return max(end_short, end_long)


def brute(rectangles):
    best = 0
    for choices in itertools.product((0, 1), repeat=len(rectangles)):
        widths = []
        heights = []
        for choice, (first, second) in zip(choices, rectangles):
            widths.append(first if choice == 0 else second)
            heights.append(second if choice == 0 else first)
        total = sum(widths) + sum(abs(heights[index] - heights[index - 1])
                                  for index in range(1, len(heights)))
        best = max(best, total)
    return best


def oracle(text):
    return f"{dynamic(parse(text))}\n"


assert oracle(SAMPLE) == "68\n"

for trial in range(150):
    generator = random.Random(5500 + trial)
    rectangles = []
    for _ in range(generator.randint(1, 10)):
        first = generator.randint(1, 50)
        second = generator.randint(first + 1, 60)
        rectangles.append((first, second))
    assert dynamic(rectangles) == brute(rectangles), rectangles


def document(rectangles):
    return f"{len(rectangles)}\n" + "".join(f"{a} {b}\n" for a, b in rectangles)


generator = random.Random(20261210)
MAX_RECTANGLES = [(generator.randint(1, 998), generator.randint(999, 1000))
                  for _ in range(999)]
MAX_INPUT = document(MAX_RECTANGLES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1000)] * 998)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MMAXPER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, 2), (3, 4)]),
    document([(1, 100)]),
    document([(1, 2), (1, 100)]),
])
suite.add_many("03_boundary", [
    document([(1, 1000)] * 999),
    document([(999, 1000)] * 999),
    document([(index % 999 + 1, 1000) for index in range(999)]),
])
suite.add_many("04_structured", [
    document([(index + 1, index + 2) for index in range(100)]),
    document([(100 - index, 200 - index) for index in range(100)]),
    document([(1, 2)] * 100),
])
suite.add_many("05_adversarial", [
    document([(1, 100), (1, 100)]),
    document([(1, 100), (99, 100)]),
    document([(1, 2), (999, 1000)]),
])


def random_block(rng, count):
    rectangles = []
    for _ in range(rng.randint(1, 12)):
        first = rng.randint(1, 50)
        rectangles.append((first, rng.randint(first + 1, 60)))
    return document(rectangles)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in ((1, 2), (1, 3), (2, 3)):
        for second in ((1, 2), (1, 3), (2, 3)):
            cases.append([first, second])
    for index, case in enumerate(cases):
        yield f"g{index:03d}", document(case)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_rectangles", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thin_rectangles", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n 3  4 \n",
    "2\r\n1 2\r\n3 4\r\n",
])
suite.add_many("11_state", [
    document([(5, 6), (7, 8)]),
    document([(3, 4), (1, 2)]),
])
suite.add("12_numeric", "large_sides", document([(999, 1000), (1, 1000), (999, 1000)]))
suite.add("13_long_run", "thousand_rectangles", document([(index % 998 + 1, 1000) for index in range(999)]))
suite.add("14_extreme", "combined_maxima", document([(1, 1000)] * 998 + [(999, 1000)]))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n3 4", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\n3\t4\n")
suite.skip("16_recursion", "the two-state table is iterative")
suite.skip("17_memory", "two 64-bit values are the whole state")
suite.skip("18_precision", "widths and heights are small and exact")
suite.skip("19_collision", "there is no hashing, only two orientations")
suite.skip("20_heuristic_trap", "the two-state DP considers both orientations exactly")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
