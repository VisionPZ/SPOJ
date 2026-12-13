#!/usr/bin/env python3
import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5\n1 2\n1 3\n2 2\n2 5\n1 4\n"


def formula(heights):
    stack = [0]
    count = 0
    for height in heights:
        while stack[-1] > height:
            stack.pop()
        if stack[-1] < height:
            stack.append(height)
            count += 1
    return count


def brute(heights):
    cells = [(column, row) for column, height in enumerate(heights) for row in range(height)]
    if not cells:
        return 0
    position = {cell: index for index, cell in enumerate(cells)}
    rectangles = []
    for left in range(len(heights)):
        ceiling = None
        for right in range(left, len(heights)):
            ceiling = heights[right] if ceiling is None else min(ceiling, heights[right])
            for bottom in range(ceiling):
                for upper in range(bottom, ceiling):
                    mask = 0
                    for column in range(left, right + 1):
                        for row in range(bottom, upper + 1):
                            mask |= 1 << position[(column, row)]
                    rectangles.append(mask)
    full = (1 << len(cells)) - 1

    @lru_cache(maxsize=None)
    def solve(mask):
        if mask == 0:
            return 0
        lowest = mask & -mask
        best = len(cells)
        for rectangle in rectangles:
            if rectangle & lowest and rectangle & mask == rectangle:
                candidate = 1 + solve(mask & ~rectangle)
                if candidate < best:
                    best = candidate
        return best

    return solve(full)


for trial in range(40):
    generator = random.Random(9100 + trial)
    buildings = [(generator.randint(1, 2), generator.randint(1, 3))
                 for _ in range(generator.randint(1, 2))]
    heights = [height for width, height in buildings for _ in range(width)]
    assert formula(heights) == brute(heights), buildings


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    heights = [int(tokens[2 + 2 * index]) for index in range(count)]
    return str(formula(heights)) + "\n"


assert oracle(SAMPLE) == "4\n"


def document(buildings):
    text = f"{len(buildings)}\n"
    for width, height in buildings:
        text += f"{width} {height}\n"
    return text


MAX_INPUT = document([(1000000000, 1000000000)] * 250000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, index + 1) for index in range(250000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("POSTERIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 1000000000)]),
    document([(1000000000, 1)]),
    document([(2, 1), (3, 1)]),
])
suite.add_many("03_boundary", [
    document([(1, 1)] * 250000),
    document([(1, 999999999), (1, 1000000000)]),
    document([(1000000000, 1), (1000000000, 1)]),
])
suite.add_many("04_structured", [
    document([(1, index + 1) for index in range(1000)]),
    document([(1, 1000 - index) for index in range(1000)]),
    document([(1, 500)] * 1000),
    document([(1, index % 2 + 1) for index in range(1000)]),
    document([(3, 5), (1, 5), (2, 1), (4, 5), (1, 2)]),
])
suite.add_many("05_adversarial", [
    document([(1, index + 1) for index in range(500)]
             + [(1, index + 1) for index in range(499, 0, -1)]),
    document([(1, min(index, 1000 - index) + 1) for index in range(1001)]),
    document([(1, (index * 37) % 1000 + 1) for index in range(1000)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000000000), rng.randint(1, 1000000000))
     for _ in range(rng.randint(1, 200))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in (2, 3):
        for values in itertools.product((1, 2, 3), repeat=length):
            yield (f"e{length}_{''.join(str(value) for value in values)}",
                   document([(1, height) for height in values]))
    for values in itertools.product((1, 2), repeat=4):
        yield (f"e4_{''.join(str(value) for value in values)}",
               document([(1, height) for height in values]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "equal_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "strict_increase", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1  2 \n 1   3 \n 2 2 \n 2 5 \n 1 4 \n",
    "5\n\n1 2\n\n1 3\n2 2\n2 5\n1 4\n\n",
])
suite.skip("11_state", "each judge file holds exactly one independent case, so no state can leak between cases")
suite.add_many("12_numeric", [
    document([(1, 1000000000), (1, 999999999), (1, 1000000000)]),
    document([(1000000000, 1000000000)]),
])
suite.add("13_long_run", "max_height_run", document([(1, 1000000000)] * 250000))
suite.add("14_extreme", "combined_maxima", document(
    [(1000000000, 1000000000) if index % 2 == 0 else (1000000000, 1)
     for index in range(250000)]))
suite.add("15_envelope", "no_final_newline", "5\n1 2\n1 3\n2 2\n2 5\n1 4", raw=True)
suite.add("15_envelope", "leading_zeros", "05\n01 02\n01 03\n02 02\n02 05\n01 04\n")
suite.add("15_envelope", "tabs", "5\n1\t2\n1\t3\n2\t2\n2\t5\n1\t4\n")
suite.add("15_envelope", "crlf", "5\r\n1 2\r\n1 3\r\n2 2\r\n2 5\r\n1 4\r\n")
suite.add("15_envelope", "trailing_spaces", "5 \n1 2 \n1 3 \n2 2 \n2 5 \n1 4 \n")
suite.skip("16_recursion", "the solution keeps an explicit height stack, so the input never drives recursion depth")
suite.add("17_memory", "deep_stack", document(
    [(1, index + 1) for index in range(249999)] + [(1, 1)]))
suite.add("18_precision", "adjacent_maxima", document(
    [(1, 1000000000), (1, 999999999), (1, 999999998), (1, 1000000000)]))
suite.skip("19_collision", "heights are compared as plain integers, with no hashing or key clustering anywhere")
suite.skip("20_heuristic_trap", "the stack criterion is exact, so there is no heuristic choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
