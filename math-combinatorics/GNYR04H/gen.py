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

SAMPLE = """1
30
5
1 1 1 1 1
3
3 2 1
4
5 3 3 1
5
6 5 4 3 2
2
15 15
0
"""


def shape_answer(lengths):
    ordered = sorted(lengths, reverse=True)
    hooks = 1
    for row, length in enumerate(ordered):
        for column in range(length):
            column_height = sum(1 for other in ordered if other > column)
            hooks *= (length - column) + column_height - row - 1
    return math.factorial(sum(ordered)) // hooks


assert shape_answer([30]) == 1
assert shape_answer([3, 2, 1]) == 16
assert shape_answer([5, 3, 3, 1]) == 4158
assert shape_answer([6, 5, 4, 3, 2]) == 141892608
assert shape_answer([15, 15]) == 9694845


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        row_count = int(tokens[position])
        position += 1
        if row_count == 0:
            break
        lengths = [int(tokens[position + offset]) for offset in range(row_count)]
        position += row_count
        lines.append(str(shape_answer(lengths)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "1\n1\n16\n4158\n141892608\n9694845\n"


def document(cases):
    return "".join(f"{len(case)}\n{' '.join(map(str, case))}\n" for case in cases) + "0\n"


def all_shapes():
    shapes = []

    def walk(prefix, parts_left, remaining):
        if prefix:
            shapes.append(tuple(prefix))
        if parts_left == 0:
            return
        ceiling = min(remaining, prefix[-1] if prefix else remaining)
        for length in range(ceiling, 0, -1):
            walk(prefix + [length], parts_left - 1, remaining - length)

    walk([], 5, 30)
    return shapes


SHAPES = all_shapes()
LEGAL = [shape for shape in SHAPES if shape_answer(shape) < 2 ** 32]
BY_ROWS = {}
for shape in LEGAL:
    BY_ROWS.setdefault(len(shape), []).append(shape)
MAX_ROW_SHAPES = [shape for shape in BY_ROWS[5] if sum(shape) == 30]
LARGEST = max(LEGAL, key=shape_answer)

generator = random.Random(20261213)
MAX_INPUT = document([generator.choice(MAX_ROW_SHAPES) for _ in range(1200)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LARGEST for _ in range(1600)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GNYR04H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(1,)]),
    document([(1, 1)]),
    document([(1, 1, 1, 1, 1)]),
    document([(2,), (1,), (1, 1), (2, 1)]),
])
suite.add_many("03_boundary", [
    document([(30,)]),
    document([(15, 15)]),
    document([(6, 6, 6, 6, 5)]),
])
suite.add_many("04_structured", [
    document([(3, 2, 1), (1, 2, 3)]),
    document([(5, 5, 5, 5, 5)]),
    document([(10, 10), (10, 10)]),
    document([(4, 3, 2, 1), (1, 2, 3, 4)]),
])
suite.add_many("05_adversarial", [
    document([MAX_ROW_SHAPES[index % len(MAX_ROW_SHAPES)] for index in range(24)]),
    document([(6, 6, 6, 6, 6), (6, 6, 6, 6, 6)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.choice(BY_ROWS[rng.randint(1, 5)]) for _ in range(20)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    small = [shape for shape in SHAPES if sum(shape) <= 8]
    for index in range(0, len(small), 12):
        yield f"g{index:03d}", document(small[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twelve_hundred", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 30 \n 0 \n",
    "1\r\n30\r\n0\r\n",
    "2\n3\t2\n0\n",
    "1\n\n\n30\n0\n",
])
suite.add_many("11_state", [
    document([(3, 2, 1)] * 3),
    document([(1, 1, 1), (3, 2, 1), (1, 1, 1), (3, 2, 1)]),
    document([(5, 3, 3, 1)] * 2 + [(15, 15)] * 2),
])
suite.add_many("12_numeric", [
    document([(6, 6, 6, 6, 6)]),
    document([(7, 7, 7, 6, 3), (6, 6, 6, 6, 6)]),
    document([(30,), (29, 1), (28, 2)]),
])
suite.add("13_long_run", "max_shape_repeated",
          document([MAX_ROW_SHAPES[0]] * 400))
suite.add("14_extreme", "combined_maxima",
          document([MAX_ROW_SHAPES[index % len(MAX_ROW_SHAPES)] for index in range(160)]
                   + [LARGEST] * 160))
suite.add("15_envelope", "no_final_newline", "1\n5\n1 1 1 1 1\n0", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n03 02\n0\n")
suite.add("15_envelope", "tabs_everywhere", "\t1\t\n30\t\n\t0\t\n")
suite.skip("16_recursion", "the dynamic program fills a flat table iteratively, with no recursion")
suite.skip("17_memory", "the largest table is 16807 counters of eight bytes each")
suite.skip("18_precision", "all arithmetic is exact integer arithmetic in unsigned 64-bit")
suite.skip("19_collision", "the table is indexed by direct arithmetic, with no hashing")
suite.skip("20_heuristic_trap", "the count is an exact dynamic program, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
