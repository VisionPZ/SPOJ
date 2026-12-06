#!/usr/bin/env python3
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ROWS = 100
MAX_COLUMNS = 100
MAX_CASES = 213
CELL_CHOICES = "BT."


def oracle_grid(grid):
    row_count = len(grid)
    column_count = len(grid[0]) if row_count else 0
    if row_count == 0 or column_count == 0:
        return 0
    values = np.array([[1 if cell == 'B' else -1 if cell == 'T' else 0 for cell in row]
                       for row in grid], dtype=np.int32)
    column_prefix = np.zeros((row_count + 1, column_count), dtype=np.int32)
    np.cumsum(values, axis=0, out=column_prefix[1:])
    best = 0
    for side in range(1, min(row_count, column_count) + 1):
        bands = column_prefix[side:] - column_prefix[:-side]
        horizontal = np.zeros((bands.shape[0], column_count + 1), dtype=np.int32)
        np.cumsum(bands, axis=1, out=horizontal[:, 1:])
        windows = horizontal[:, side:] - horizontal[:, :-side]
        current = int(windows.max())
        if current > best:
            best = current
    return best


def brute_grid(grid):
    row_count = len(grid)
    column_count = len(grid[0]) if row_count else 0
    values = [[1 if cell == 'B' else -1 if cell == 'T' else 0 for cell in row]
              for row in grid]
    best = 0
    for top in range(row_count):
        for left in range(column_count):
            for side in range(1, min(row_count - top, column_count - left) + 1):
                total = 0
                for row in range(top, top + side):
                    total += sum(values[row][left:left + side])
                if total > best:
                    best = total
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for case_number in range(1, case_count + 1):
        row_count = int(tokens[position])
        column_count = int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + row_count] if column_count else [""] * row_count
        position += row_count if column_count else 0
        answers.append(f"Case {case_number}: {oracle_grid(grid)}")
    return "\n".join(answers) + "\n"


def format_cases(grids):
    lines = [str(len(grids))]
    for grid in grids:
        row_count = len(grid)
        column_count = len(grid[0]) if row_count else 0
        lines.append(f"{row_count} {column_count}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def filled(row_count, column_count, cell):
    return [cell * column_count for _ in range(row_count)]


def checker(row_count, column_count, first="B", second="T"):
    return ["".join(first if (row + column) % 2 == 0 else second
                    for column in range(column_count))
            for row in range(row_count)]


def stripes(row_count, column_count, width, first="B", second="T"):
    return ["".join(first if (column // width) % 2 == 0 else second
                    for column in range(column_count))
            for _ in range(row_count)]


def blocks(row_count, column_count, size, first="B", second="T"):
    return ["".join(first if ((row // size) + (column // size)) % 2 == 0 else second
                    for column in range(column_count))
            for row in range(row_count)]


def single_cell(row_count, column_count, row, column, cell="B", background="T"):
    grid = filled(row_count, column_count, background)
    grid[row] = grid[row][:column] + cell + grid[row][column + 1:]
    return grid


def random_grid(rng, row_count, column_count, alphabet=CELL_CHOICES):
    return ["".join(rng.choice(alphabet) for _ in range(column_count))
            for _ in range(row_count)]


SAMPLE = """2

3 3
BBB
BBB
BBB

5 5
T.BBB
TBBBB
.BBBB
TBBBB
.BBBB
"""
SAMPLE_OUT = "Case 1: 9\nCase 2: 16\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_grid(["T"]) == 0
assert oracle_grid(["B"]) == 1
assert oracle_grid(["BBB", "BBB", "BBB"]) == 9
assert oracle_grid(filled(MAX_ROWS, MAX_COLUMNS, "B")) == 10000
assert oracle_grid(filled(MAX_ROWS, MAX_COLUMNS, "T")) == 0

for check_seed in range(120):
    check_rng = random.Random(7000 + check_seed)
    check_rows = check_rng.randint(0, 6)
    check_columns = check_rng.randint(0, 6)
    check_grid = random_grid(check_rng, check_rows, check_columns)
    assert oracle_grid(check_grid) == brute_grid(check_grid)
assert oracle_grid(filled(60, 60, "B")[:59] + [filled(1, 60, "T")[0]]) == 3481

suite = Suite("MONKK", oracle, ROOT, level=2,
              max_input_bytes=2153008, max_output_bytes=3300)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    format_cases([["B"]]),
    format_cases([["T"], ["."]]),
    format_cases([[], [""]]),
    format_cases([["BT"], ["B"], ["TB"]]),
    format_cases([["BT", "TB"], ["BBB", "BTB", "BBB"]]),
    format_cases([[""], ["B"], [""], ["T"]]),
])

suite.add_many("03_boundary", [
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, "B")]),
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, "T")]),
    format_cases([filled(1, MAX_COLUMNS, "B")]),
    format_cases([filled(MAX_ROWS, 1, "B")]),
    format_cases([filled(99, 100, "B")]),
    format_cases([filled(MAX_ROWS, 99, "B")]),
    format_cases([filled(99, 99, "B")]),
    format_cases([filled(99, 100, "B") + filled(1, 100, "T")]),
    format_cases([["B" + "." * 99] + filled(99, 100, "T")]),
])

suite.add_many("04_structured", [
    format_cases([filled(60, 60, "B")]),
    format_cases([filled(60, 60, "T")]),
    format_cases([filled(60, 60, ".")]),
    format_cases([checker(60, 60)]),
    format_cases([stripes(60, 60, 1), stripes(60, 60, 2), stripes(60, 60, 3)]),
    format_cases([blocks(60, 60, 2), blocks(60, 60, 5), blocks(60, 60, 10)]),
    format_cases([["".join("B" if row == column else "T" for column in range(60))
                   for row in range(60)]]),
    format_cases([filled(30, 60, "B") + filled(30, 60, "T")]),
    format_cases([["B" * 30 + "T" * 30 for _ in range(60)]]),
    format_cases([["B" * 60] + ["B" + "T" * 58 + "B"] * 58 + ["B" * 60]]),
    format_cases([checker(1, 6), checker(6, 1), ["B" * 40, "T" * 40, "B" * 40]]),
    format_cases([stripes(60, 60, 1, first=".", second="B"),
                  stripes(60, 60, 4, first="T", second=".")]),
])

suite.add("05_adversarial", "checker", format_cases([checker(MAX_ROWS, MAX_COLUMNS)] * MAX_CASES))
adversarial_rng = random.Random(20261203)
suite.add("05_adversarial", "random", format_cases(
    [random_grid(adversarial_rng, MAX_ROWS, MAX_COLUMNS, "BT") for _ in range(MAX_CASES)]))
suite.add("05_adversarial", "stripes", format_cases([stripes(MAX_ROWS, MAX_COLUMNS, 2)] * MAX_CASES))
suite.add("05_adversarial", "blocks", format_cases([blocks(MAX_ROWS, MAX_COLUMNS, 2)] * MAX_CASES))
suite.add("05_adversarial", "all_tax", format_cases([filled(MAX_ROWS, MAX_COLUMNS, "T")] * MAX_CASES))


def random_block(rng, case_count):
    grids = []
    for _ in range(case_count):
        if rng.random() < 0.35:
            rows = rng.randint(1, 8)
            columns = rng.randint(1, 8)
        else:
            rows = rng.randint(1, MAX_ROWS)
            columns = rng.randint(1, MAX_COLUMNS)
        alphabet = "BT." if rng.random() < 0.7 else "BT"
        grids.append(random_grid(rng, rows, columns, alphabet))
    return format_cases(grids)


suite.random_cases(random_block, seeds=32, per_seed=50)


def exhaustive_blocks():
    cell_space = "BT."
    for label, rows, columns in (("r1c3", 1, 3), ("r2c2", 2, 2)):
        total = 3 ** (rows * columns)
        for start in range(0, total, MAX_CASES):
            grids = []
            for value in range(start, min(start + MAX_CASES, total)):
                digits = []
                current = value
                for _ in range(rows * columns):
                    digits.append(cell_space[current % 3])
                    current //= 3
                grids.append(["".join(digits[row * columns:(row + 1) * columns])
                              for row in range(rows)])
            yield f"{label}_{start:04d}", format_cases(grids)
    total = 2 ** 9
    for start in range(0, total, MAX_CASES):
        grids = []
        for value in range(start, min(start + MAX_CASES, total)):
            digits = ["B" if (value >> bit) & 1 else "T" for bit in range(9)]
            grids.append(["".join(digits[row * 3:(row + 1) * 3]) for row in range(3)])
        yield f"r3c3_{start:04d}", format_cases(grids)


suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(77001)
suite.add("08_max_input", "full", format_cases(
    [random_grid(max_input_rng, MAX_ROWS, MAX_COLUMNS) for _ in range(MAX_CASES)]))
suite.add("09_max_output", "full", format_cases(
    [filled(MAX_ROWS, MAX_COLUMNS, "B") for _ in range(MAX_CASES)]))

suite.add_many("10_format", [
    "2\r\n\r\n3 3\r\nBBB\r\nBBB\r\nBBB\r\n\r\n1 1\r\nT\r\n",
    "\n\n2\n\n1 1\nB\n\n2 2\nBT\nTB\n\n",
    "2\n  1   1 \nB\n2 2\nBT\nTB\n",
    "1\n0 5\n",
    "3\n1 1\nB\n1 1\nT\n1 1\nB\n",
    "1\n5 0\n\n\n\n\n",
])

state_grid = checker(50, 50)
suite.add_many("11_state", [
    format_cases([state_grid] * 30),
    format_cases([state_grid if index % 2 == 0 else filled(1, 1, "B") for index in range(20)]),
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, "B") if index % 2 == 0 else filled(1, 1, "T")
                  for index in range(10)]),
    format_cases([[""], ["B"], [""], ["BT", "TB"], [""], ["B"]]),
    format_cases([checker(MAX_ROWS, MAX_COLUMNS)] * 5),
])

suite.add_many("12_numeric", [
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, "B"), filled(MAX_ROWS, MAX_COLUMNS, "T")]),
    format_cases([["T" + "B" * 99] + filled(99, 100, "B")]),
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, ".")]),
    format_cases([filled(50, 100, "T") + filled(50, 100, "B")]),
    format_cases([single_cell(MAX_ROWS, MAX_COLUMNS, 50, 50)]),
    format_cases([filled(MAX_ROWS, MAX_COLUMNS, "T")[:99] + ["B" * 100]]),
])

suite.add("13_long_run", "block_three", format_cases([blocks(MAX_ROWS, MAX_COLUMNS, 3)] * MAX_CASES))
suite.add("14_extreme", "full_minus_corner", format_cases(
    [["." + "B" * (MAX_COLUMNS - 1)] + filled(MAX_ROWS - 1, MAX_COLUMNS, "B")
     for _ in range(MAX_CASES)]))
suite.add("15_envelope", "no_newline", format_cases([["B"]]).rstrip("\n"), raw=True)
suite.add("15_envelope", "leading_zeros", "0001\n0001 0001\nB\n", raw=True)
suite.add("15_envelope", "tabbed", "1\n1\t1\nB\n", raw=True)
suite.add("17_memory", "max_grid_rows", format_cases(
    [checker(MAX_ROWS, MAX_COLUMNS)] * 100))
greedy_bait = [
    "BBTT",
    "BBTT",
    "BBBB",
    "BBBB",
]
suite.add("20_heuristic_trap", "biggest_solid_square", format_cases([greedy_bait]))
suite.skip("16_recursion", "The square scan uses four nested index loops over a flat prefix table; the statement has no recursion.")
suite.skip("18_precision", "Every cell value, prefix total and answer is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution indexes a dense prefix table and never builds a hash table.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
