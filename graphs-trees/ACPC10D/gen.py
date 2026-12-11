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

SAMPLE = "4\n13 7 5\n7 13 6\n14 3 12\n15 6 16\n0\n"
INFINITE = 10 ** 18


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        rows = int(tokens[position])
        position += 1
        if rows == 0:
            break
        grid = []
        for _ in range(rows):
            grid.append([int(tokens[position + offset]) for offset in range(3)])
            position += 3
        cases.append(grid)
    return cases


def dag_dp(grid):
    rows = len(grid)
    previous = [INFINITE, grid[0][1], INFINITE]
    previous[2] = previous[1] + grid[0][2]
    for row in range(1, rows):
        current = [0, 0, 0]
        for column in range(3):
            current[column] = min(previous[max(0, column - 1):column + 2]) + grid[row][column]
        for column in range(1, 3):
            current[column] = min(current[column], current[column - 1] + grid[row][column])
        previous = current
    return previous[1]


def bellman_ford(grid):
    rows = len(grid)
    best = [[INFINITE] * 3 for _ in range(rows)]
    best[0][1] = grid[0][1]
    for _ in range(rows * 3):
        changed = False
        for row in range(rows):
            for column in range(3):
                if best[row][column] == INFINITE:
                    continue
                for next_row, next_column in ((row, column + 1), (row + 1, column - 1),
                                              (row + 1, column), (row + 1, column + 1)):
                    if not (0 <= next_row < rows and 0 <= next_column < 3):
                        continue
                    candidate = best[row][column] + grid[next_row][next_column]
                    if candidate < best[next_row][next_column]:
                        best[next_row][next_column] = candidate
                        changed = True
        if not changed:
            break
    return best[rows - 1][1]


def oracle(text):
    return "\n".join(f"{index + 1}. {dag_dp(grid)}"
                     for index, grid in enumerate(parse(text))) + "\n"


assert oracle(SAMPLE) == "1. 22\n"


for trial in range(150):
    generator = random.Random(2600 + trial)
    rows = generator.randint(2, 8)
    grid = [[generator.randint(-20, 20) for _ in range(3)] for _ in range(rows)]
    assert bellman_ford(grid) == dag_dp(grid), grid


def document(cases):
    return "".join(f"{len(grid)}\n" + "".join(
        " ".join(map(str, row)) + "\n" for row in grid) for grid in cases) + "0\n"


def random_case(generator, limit):
    rows = generator.randint(2, limit)
    return [[generator.randint(-999, 999) for _ in range(3)] for _ in range(rows)]


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000) for _ in range(2)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[997, 998, 999] for _ in range(100000)]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ACPC10D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[1, 2, 3], [4, 5, 6]]]),
    document([[[0, 0, 0], [0, 0, 0]]]),
    document([[[-1, -2, -3], [-4, -5, -6]]]),
    document([[[5, 1, 5], [1, 5, 1], [5, 1, 5]]]),
    document([[[1, 1, 1], [1, 1, 1], [1, 1, 1]]]),
])
suite.add_many("03_boundary", [
    document([[[999, 999, 999] for _ in range(100000)]]),
    document([[[-999, -999, -999] for _ in range(100000)]]),
    document([[[1, 1, 1], [1, 1, 1]]]),
])
suite.add_many("04_structured", [
    document([[[index, index * 2, index * 3] for index in range(100)]]),
    document([[[index % 7 - 3 for _ in range(3)] for index in range(100)]]),
    document([[[100 if column == 1 else -100 for column in range(3)] for _ in range(100)]]),
])
suite.add_many("05_adversarial", [
    document([[[-1000, 1000, -1000], [1000, -1000, 1000], [-1000, 1000, -1000]]]),
    document([[[1000, -1000, 1000], [-1000, 1000, -1000]]]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 10) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([0, 0, 0, 0, 0, 0], [1, 2, 3, 4, 5, 6], [-1, -2, -3, -4, -5, -6],
                   [1, -1, 1, -1, 1, -1]):
        cases.append([values[0:3], values[3:6]])
    for start in range(0, len(cases), 2):
        yield f"g{start:03d}", document(cases[start:start + 2])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_rows", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  2 \n 1 2 \n 3 4 \n 0 \n",
    "2\r\n2 2\r\n1 2\r\n3 4\r\n0\r\n",
    "2\n2 2\n1 2\n3 4\n0",
])
suite.add_many("11_state", [
    document([[[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]]]),
    document([[[1, 2, 3], [4, 5, 6]], [[0, 0, 0], [0, 0, 0]]]),
])
suite.add("12_numeric", "extreme_costs",
          document([[[999, 999, 999], [-999, -999, -999], [999, -999, 999]]]))
suite.add("13_long_run", "many_rows", document([[[index % 999, -(index % 999), index % 999]
                                                 for index in range(100000)]]))
suite.add("14_extreme", "combined_maxima", document([random_case(generator, 100000)] * 2))
suite.add("15_envelope", "no_final_newline", "2\n1 2 3\n4 5 6\n0", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\t3\n4\t5\t6\n0\n")
suite.skip("16_recursion", "the row dynamic program is iterative")
suite.skip("17_memory", "only the previous and current row of three values")
suite.skip("18_precision", "costs are below a thousand and totals fit 64 bits")
suite.skip("19_collision", "there is no hashing, only direct grid positions")
suite.skip("20_heuristic_trap", "the row order is a topological order, so the DP is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
