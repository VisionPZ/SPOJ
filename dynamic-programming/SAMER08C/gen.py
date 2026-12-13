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

SAMPLE = """5 5
1 8 2 1 9
1 7 3 5 2
1 2 10 3 10
8 4 7 9 1
7 1 3 1 6
4 4
10 1 1 10
1 1 1 1
1 1 1 1
10 1 1 10
2 4
9 10 2 7
5 1 1 5
0 0
"""


def solve_grid(grid):
    best_two = 0
    best_one = 0
    for row in grid:
        skip_two = 0
        skip_one = 0
        for value in row:
            skip_two, skip_one = skip_one, max(skip_one, skip_two + value)
        best_two, best_one = best_one, max(best_one, best_two + skip_one)
    return best_one


def legal(chosen):
    for index in range(len(chosen)):
        for other in range(index + 1, len(chosen)):
            first_row, first_col = chosen[index]
            second_row, second_col = chosen[other]
            if abs(first_row - second_row) == 1:
                return False
            if first_row == second_row and abs(first_col - second_col) == 1:
                return False
    return True


def brute(grid):
    cells = [(row, col) for row in range(len(grid)) for col in range(len(grid[0]))]
    best = 0
    for mask in range(1 << len(cells)):
        chosen = [cells[index] for index in range(len(cells)) if mask >> index & 1]
        if not legal(chosen):
            continue
        total = sum(grid[row][col] for row, col in chosen)
        best = max(best, total)
    return best


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    answers = []
    while position < len(tokens):
        rows = tokens[position]
        cols = tokens[position + 1]
        position += 2
        if rows == 0 and cols == 0:
            break
        grid = []
        for _ in range(rows):
            grid.append(tokens[position:position + cols])
            position += cols
        answers.append(str(solve_grid(grid)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "54\n40\n17\n"
for trial in range(150):
    generator = random.Random(7100 + trial)
    rows = generator.randint(1, 3)
    cols = generator.randint(1, 3)
    grid = [[generator.randint(1, 9) for _ in range(cols)] for _ in range(rows)]
    assert solve_grid(grid) == brute(grid), grid


def document(grids):
    lines = []
    for grid in grids:
        lines.append(f"{len(grid)} {len(grid[0])}")
        for row in grid:
            lines.append(" ".join(map(str, row)))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def grid_of(rows, cols, value):
    return [[value] * cols for _ in range(rows)]


def random_grid(generator, rows, cols):
    return [[generator.randint(1, 1000) for _ in range(cols)] for _ in range(rows)]


generator = random.Random(20261213)
MAX_INPUT = document([
    random_grid(generator, 316, 316),
    grid_of(1, 100000, 1000),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[1000, 1000]] for _ in range(5000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SAMER08C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[7]]]),
    document([[[3, 4]]]),
    document([[[3], [4]]]),
    document([[[1, 2], [3, 4]]]),
    document([[[5, 1, 5]]]),
    document([[[5], [1], [5]]]),
])
suite.add_many("03_boundary", [
    document([[[1]]]),
    document([[[1000]]]),
    document([grid_of(1, 100000, 1000)]),
    document([grid_of(100000, 1, 1000)]),
    document([grid_of(1, 99999, 1000)]),
    document([grid_of(1000, 100, 1000)]),
])
suite.add_many("04_structured", [
    document([[list(range(1, 1001))]]),
    document([[list(range(1000, 0, -1))]]),
    document([[[value] for value in range(1, 1001)]]),
    document([grid_of(100, 100, 7)]),
    document([[[7 if (row + col) % 2 else 3 for col in range(200)] for row in range(50)]]),
    document([grid_of(50, 200, 1000)]),
])
suite.add_many("05_adversarial", [
    document([[[60, 1, 60], [100, 1, 1]]]),
    document([[[100], [1], [100]]]),
    document([[[10, 100, 10, 100]]]),
    document([[[5], [1000], [5], [1000], [5]]]),
    document([[[1, 1000, 1], [1000, 1, 1000]]]),
])
suite.random_cases(lambda rng, count: document([
    random_grid(rng, rng.randint(1, 6), rng.randint(1, 6)) for _ in range(count)
]), seeds=32, per_seed=4)


def exhaustive_blocks():
    cases = []
    for cols in range(2, 5):
        for values in itertools.product((1, 2), repeat=cols):
            cases.append([list(values)])
    for first, second, third, fourth in itertools.product((1, 2), repeat=4):
        cases.append([[first, second], [third, fourth]])
    for index in range(0, len(cases), 11):
        yield f"g{index:03d}", document(cases[index:index + 11])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  3 \n1  2  3 \n0  0\n",
    "2 2\r\n1 2\r\n3 4\r\n0 0\r\n",
    "\n1 2\n\n5 6\n\n0 0\n\n",
    "1\t2\n7\t8\n0 0\n",
])
suite.add_many("11_state", [
    document([[[1, 2, 3]], [[1, 2, 3]]]),
    document([[[1, 2, 3]], [[100, 200, 300]], [[1, 2, 3]]]),
    document([grid_of(2, 2, 5), grid_of(2, 2, 5)]),
])
suite.add("12_numeric", "max_area_all_max", document([grid_of(316, 316, 1000)]))
suite.add("12_numeric", "alternating_max",
          document([[[1000 if index % 2 == 0 else 1 for index in range(100000)]]]))
suite.add("13_long_run", "max_area_repeated",
          document([grid_of(1, 99999, 999) for _ in range(3)]))
suite.add("14_extreme", "combined_maxima", document([
    grid_of(1, 100000, 999),
    grid_of(100000, 1, 999),
]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\t2\n7\t8\n0\t0\n")
suite.add("15_envelope", "leading_zeros", "01 02\n0007 0008\n0 0\n")
suite.add("15_envelope", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "trailing_spaces", "1 2 \n7 8 \n0 0 \n")
suite.skip("16_recursion", "the dynamic program is two nested loops over rows and columns, with no recursion")
suite.add("17_memory", "max_rows_streamed", document([grid_of(100000, 1, 1)]))
suite.skip("18_precision", "candy sums are exact integers in 64 bits, with no division or rounding")
suite.skip("19_collision", "the solution uses no hashing, only sequential scans of the grid")
suite.add("20_heuristic_trap", "greedy_cell_and_column_lose",
          document([[[500, 500], [900, 1]], [[5, 6, 5, 6, 5]]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
