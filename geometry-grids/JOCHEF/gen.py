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

SAMPLE = (
    "9 10 1\n"
    "CHCHHHCCCC\n"
    "CCHCHCHHHC\n"
    "CCHCHHCCCC\n"
    "CHHHHHCHHH\n"
    "CHCHHHCCCH\n"
    "CCCCHHHCHH\n"
    "HHHCCHCCCC\n"
    "HCHHHHCCCH\n"
    "CHHCCCCHHC\n"
    "0 0\n"
)


def histogram_best(heights, columns):
    stack_height = [0] * columns
    stack_start = [0] * columns
    top = 0
    best = 0
    for index in range(columns):
        current = heights[index]
        left = index
        while top > 0 and stack_height[top - 1] >= current:
            top -= 1
            area = stack_height[top] * (index - stack_start[top])
            if area > best:
                best = area
            left = stack_start[top]
        stack_height[top] = current
        stack_start[top] = left
        top += 1
    while top > 0:
        top -= 1
        area = stack_height[top] * (columns - stack_start[top])
        if area > best:
            best = area
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        position += 2
        if rows == 0 and columns == 0:
            break
        factor = int(tokens[position])
        position += 1
        heights = [0] * columns
        best = 0
        for _ in range(rows):
            line = tokens[position]
            position += 1
            assert len(line) == columns, (rows, columns, len(line))
            heights = [height + 1 if cell == "H" else 0
                       for height, cell in zip(heights, line)]
            area = histogram_best(heights, columns)
            if area > best:
                best = area
        lines.append(str(best * factor))
    return "\n".join(lines) + ("\n" if lines else "")


def document(cases, terminator=True):
    parts = []
    for rows, columns, factor, grid in cases:
        parts.append(f"{rows} {columns} {factor}")
        parts.extend(grid)
    if terminator:
        parts.append("0 0")
    return "\n".join(parts) + "\n"


def brute(rows, columns, grid, factor):
    best = 0
    for top in range(rows):
        for bottom in range(top, rows):
            for left in range(columns):
                for right in range(left, columns):
                    area = (bottom - top + 1) * (right - left + 1)
                    if area <= best:
                        continue
                    if all("C" not in grid[row][left:right + 1]
                           for row in range(top, bottom + 1)):
                        best = area
    return best * factor


assert oracle(SAMPLE) == "8\n"

for trial in range(200):
    generator = random.Random(9100 + trial)
    rows = generator.randint(1, 4)
    columns = generator.randint(1, 5)
    grid = ["".join(generator.choice("HC") for _ in range(columns))
            for _ in range(rows)]
    factor = generator.choice([0, 1, 2, 7])
    text = document([(rows, columns, factor, grid)])
    assert oracle(text) == f"{brute(rows, columns, grid, factor)}\n", text


def mixed_grid(rows, columns, seed):
    rng = random.Random(seed)
    band = 37
    base = "".join("H" if rng.random() < 0.72 else "C" for _ in range(band))
    grid = []
    for row in range(rows):
        shift = (row * 13) % band
        line = (base[shift:] + base[:shift]) * (columns // band + 1)
        grid.append(line[:columns])
    return grid


MAX_INPUT = document([(4000, 4000, 1000000, mixed_grid(4000, 4000, 717))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(4000, 4000, 1000000, ["H" * 4000] * 4000)])
MAX_OUTPUT_EXPECTED = f"{4000 * 4000 * 1000000}\n"

suite = Suite("JOCHEF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1, ["H"])]),
    document([(1, 1, 1, ["C"])]),
    document([(1, 1, 0, ["H"])]),
    document([(1, 1, 1000000, ["H"])]),
    document([(1, 2, 1, ["HC"])]),
    document([(2, 1, 1, ["H", "C"])]),
    document([(2, 2, 1, ["HH", "HH"])]),
    document([(2, 2, 1, ["CC", "CC"])]),
    document([(2, 2, 1, ["HC", "CH"])]),
    document([(2, 2, 3, ["HH", "CH"])]),
])
suite.add_many("03_boundary", [
    document([(1, 4000, 1000000, ["H" * 4000])]),
    document([(4000, 1, 1000000, ["H"] * 4000)]),
    document([(4000, 1, 7, ["H" if index % 3 else "C" for index in range(4000)])]),
    document([(1, 4000, 7, ["".join("H" if index % 3 else "C" for index in range(4000))])]),
    document([(1, 4000, 0, ["H" * 4000])]),
    document([(2, 2, 1000000, ["HH", "HH"])]),
])
suite.add_many("04_structured", [
    document([(200, 200, 1, ["H" * 200] * 200)]),
    document([(200, 200, 1, ["C" * 200] * 200)]),
    document([(200, 200, 1, ["".join("H" if (row + column) % 2 == 0 else "C"
                                    for column in range(200))
                          for row in range(200)])]),
    document([(200, 200, 1, [("H" if row % 2 == 0 else "C") * 200
                             for row in range(200)])]),
    document([(200, 200, 1, ["".join("H" if column % 2 == 0 else "C"
                                    for column in range(200))
                          for row in range(200)])]),
    document([(200, 200, 1, ["H" * (row + 1) + "C" * (199 - row)
                             for row in range(200)])]),
    document([(200, 200, 1, ["C" * (row + 1) + "H" * (199 - row)
                             for row in range(200)])]),
    document([(300, 300, 2, ["H" * 300] * 300)]),
])
suite.add_many("05_adversarial", [
    document([(3, 6, 1, ["HHCCCC", "HHCCCC", "HHHHHH"])]),
    document([(5, 8, 1, ["HHHHHHHH", "HHHHHHHH", "HHCCCCCC", "HHCCCCCC", "HHCCCCCC"])]),
    document([(100, 100, 1, ["".join("C" if (row * 7 + column * 3) % 23 == 0 else "H"
                                   for column in range(100))
                          for row in range(100)])]),
    document([(100, 100, 1, ["".join("C" if column == row else "H"
                                   for column in range(100))
                          for row in range(100)])]),
    document([(100, 100, 1, ["".join("H" if (column // 7 + row) % 5 else "C"
                                   for column in range(100))
                          for row in range(100)])]),
    document([(120, 120, 1, ["H" * (index % 120 + 1) + "C" * (119 - index % 120)
                             for index in range(120)])]),
])

suite.random_cases(lambda rng, count: document([
    (rows, columns,
     rng.choice([0, 1, 2, 1000, 999999, 1000000, rng.randint(0, 1000000)]),
     ["".join("H" if rng.random() < density else "C"
              for _ in range(columns)) for _ in range(rows)])
    for rows, columns, density in [(rng.randint(1, 50), rng.randint(1, 50),
                                    rng.choice([0.2, 0.5, 0.8]))
                                   for _ in range(rng.randint(3, max(4, count // 4)))]
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for rows, columns in ((1, 2), (2, 2), (2, 3), (3, 3)):
        for mask in range(1 << (rows * columns)):
            grid = ["".join("H" if (mask >> (row * columns + column)) & 1 else "C"
                            for column in range(columns))
                    for row in range(rows)]
            cases.append((rows, columns, 1, grid))
    for index in range(0, len(cases), 32):
        yield f"g{index:03d}", document(cases[index:index + 32])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_hay", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  1  1 \n H \n 0 0 \n",
    "1\t1\t1\nH\n0 0\n",
    "\n2 3 1\n\nHHH\nCCC\n\n0 0\n\n",
    "2 3 1\nHHH CCC\n0 0\n",
    "2 2 1\r\nHH\r\nHH\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([(2, 2, 1, ["HH", "HH"]), (2, 2, 1, ["HC", "CC"])]),
    document([(2, 2, 5, ["HH", "HH"]), (2, 2, 2, ["HH", "HH"])]),
    document([(100, 100, 1, ["H" * 100] * 100), (1, 1, 1, ["C"]),
              (100, 100, 1, ["H" * 100] * 100)]),
    document([(50, 50, 1000000, ["H" * 50] * 50), (1, 1, 1, ["H"])]),
])
suite.add_many("12_numeric", [
    document([(500, 500, 1000000, ["H" * 500] * 500)]),
    document([(1, 1, 0, ["C"])]),
])
suite.add("13_long_run", "repeated_blocks", document([
    (400, 400, index + 1, mixed_grid(400, 400, 2000 + index))
    for index in range(10)]))
suite.add("14_extreme", "wide_full", document([
    (1000, 4000, 1000000, mixed_grid(1000, 4000, 555))]))
suite.add("15_envelope", "no_terminator", "2 2 1\nHH\nHH", raw=True)
suite.add("15_envelope", "crlf", "2 3 1\r\nHHH\r\nHCH\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 1 1\nH\n0 0   \n", raw=True)
suite.add("15_envelope", "leading_zeros", "01 01 1\nH\n00 00\n", raw=True)
suite.add("15_envelope", "tabs", "2\t2\t1\nHH\nHC\n0 0\n", raw=True)
suite.add("15_envelope", "no_final_newline", "1 2 1\nHH\n0 0", raw=True)
suite.skip("16_recursion", "the algorithm keeps an explicit stack of at most 4000 column entries, so recursion depth is constant")
suite.skip("17_memory", "the working set is four 4000-element arrays plus a 1 MiB input buffer, independent of the grid content")
suite.add_many("18_precision", [
    document([(2000, 2000, 1000000, ["H" * 2000] * 2000)]),
    document([(1000, 1000, 1000000, ["H" * 1000] * 1000)]),
    document([(1000, 3000, 1000000, mixed_grid(1000, 3000, 909))]),
])
suite.skip("19_collision", "no hashing or string keys are used: the map is scanned as bytes into integer height arrays")
suite.add_many("20_heuristic_trap", [
    document([(3, 6, 1, ["HHHHCC", "HHHHCC", "HHHHHH"])]),
    document([(4, 4, 1, ["HHCC", "HHCC", "HHHH", "HHHH"])]),
    document([(6, 6, 1, ["HHHCCC", "HHHCCC", "HHHCCC", "HHHHHH", "HHHHHH", "HHHHHH"])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
