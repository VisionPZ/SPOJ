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

SAMPLE = """4 4
1 1
100 55 10 2
20 10 90 1
60 20 22 4
1 30 70 5
"""


def solve(n, m, x, y, grid):
    best = [[None] * (m + 1) for _ in range(n + 1)]
    best[x][y] = grid[x - 1][y - 1]
    for row in range(x, n + 1):
        for column in range(y, m + 1):
            if row == x and column == y:
                continue
            candidates = []
            if row > x:
                candidates.append(best[row - 1][column])
            if column > y:
                candidates.append(best[row][column - 1])
            candidates = [value for value in candidates if value is not None]
            if not candidates:
                continue
            best[row][column] = max(candidates) - grid[row - 1][column - 1]
    value = best[n][m]
    return f"Y {value}" if value is not None and value >= 0 else "N"


def brute(n, m, x, y, grid):
    results = []

    def walk(row, column, power):
        if row == n - 1 and column == m - 1:
            results.append(power)
            return
        if row + 1 < n:
            walk(row + 1, column, power - grid[row + 1][column])
        if column + 1 < m:
            walk(row, column + 1, power - grid[row][column + 1])

    walk(x - 1, y - 1, grid[x - 1][y - 1])
    return max(results)


for trial in range(300):
    generator = random.Random(3100 + trial)
    rows = generator.randint(2, 4)
    columns = generator.randint(2, 4)
    start_row = generator.randint(1, rows)
    start_column = generator.randint(1, columns)
    values = [[generator.randint(1, 9) for _ in range(columns)] for _ in range(rows)]
    exact = solve(rows, columns, start_row, start_column, values)
    best = brute(rows, columns, start_row, start_column, values)
    expected = f"Y {best}" if best >= 0 else "N"
    assert exact == expected, (rows, columns, start_row, start_column, values)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 4 <= len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        x = int(tokens[position + 2])
        y = int(tokens[position + 3])
        position += 4
        if position + n * m > len(tokens):
            break
        grid = []
        for row in range(n):
            grid.append([int(tokens[position + row * m + column])
                         for column in range(m)])
        position += n * m
        lines.append(solve(n, m, x, y, grid))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Y 23\n"
assert oracle("2 2\n1 1\n1 55\n20 10\n") == "N\n"


def document(n, m, x, y, grid):
    lines = [f"{n} {m}", f"{x} {y}"]
    for row in grid:
        lines.append(" ".join(map(str, row)))
    return "\n".join(lines) + "\n"


def flat(size, value):
    return [[value] * size for _ in range(size)]


BASE = random.Random(20261211)
MAX_GRID = [[BASE.randint(90, 99) for _ in range(20)] for _ in range(20)]
MAX_INPUT = document(20, 20, 1, 1, MAX_GRID)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_GRID = flat(20, 1)
OUTPUT_GRID[18][19] = 99
MAX_OUTPUT = document(20, 20, 19, 20, OUTPUT_GRID)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "Y 98\n"

GREEDY_TRAP = [
    [10, 1, 99],
    [2, 99, 99],
    [1, 1, 1],
]

TRAP_CORRIDOR = [
    [50, 1, 1, 1],
    [3, 90, 90, 90],
    [2, 90, 90, 90],
    [1, 1, 1, 1],
]


def random_block(rng, count):
    rows = rng.randint(2, 20)
    columns = rng.randint(2, 20)
    start_row = rng.randint(1, rows)
    start_column = rng.randint(1, columns)
    values = [[rng.randint(1, 99) for _ in range(columns)] for _ in range(rows)]
    return document(rows, columns, start_row, start_column, values)


def exhaustive_documents():
    index = 0
    for a in (2, 3):
        for b in (2, 3):
            for c in (2, 3):
                for d in (2, 3):
                    grid = [[a, b], [c, d]]
                    for start_row in (1, 2):
                        for start_column in (1, 2):
                            yield f"g{index:03d}", document(
                                2, 2, start_row, start_column, grid)
                            index += 1


suite = Suite("TRIKA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "2 2\n1 1\n1 55\n20 10\n",
    "2 2\n2 2\n1 1\n1 5\n",
    "2 2\n1 2\n3 4\n5 6\n",
    "2 2\n2 1\n3 4\n5 6\n",
    document(20, 20, 20, 20, flat(20, 99)),
])
suite.add_many("03_boundary", [
    document(2, 2, 1, 1, flat(2, 1)),
    document(2, 2, 1, 1, flat(2, 99)),
    document(20, 20, 1, 1, flat(20, 1)),
    document(20, 20, 1, 1, flat(20, 99)),
    document(20, 20, 1, 20, flat(20, 99)),
    document(20, 20, 20, 1, flat(20, 99)),
])
suite.add_many("04_structured", [
    document(5, 5, 1, 1, flat(5, 7)),
    document(5, 5, 1, 1, [[row * 10 + column for column in range(1, 6)]
                         for row in range(1, 6)]),
    document(5, 5, 1, 1, [[(6 - row) * 10 + (6 - column) for column in range(1, 6)]
                         for row in range(1, 6)]),
    document(6, 6, 2, 3, [[1 if (row + column) % 2 else 50 for column in range(6)]
                         for row in range(6)]),
    document(7, 7, 1, 1, [[1 + (row + column) % 5 for column in range(7)]
                         for row in range(7)]),
    document(4, 8, 2, 2, [[5 if row == 1 or column == 3 else 1 for column in range(8)]
                         for row in range(4)]),
])
suite.add_many("05_adversarial", [
    document(3, 3, 1, 1, GREEDY_TRAP),
    document(5, 5, 1, 1, [[1 if row == 4 else 99 for column in range(5)]
                         for row in range(5)]),
    document(5, 5, 1, 1, [[1 if column == 4 else 99 for column in range(5)]
                         for row in range(5)]),
])

suite.random_cases(random_block, seeds=32, per_seed=1)
suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "max_grid", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ninety_eight", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  4 \n 1  1 \n 100 55 10 2\n 20 10 90 1\n 60 20 22 4\n 1 30 70 5 \n",
    "4\t4\n1\t1\n100\t55\t10\t2\n20\t10\t90\t1\n60\t20\t22\t4\n1\t30\t70\t5\n",
    "2 2\r\n1 1\r\n1 55\r\n20 10\r\n",
    "3 3 1 1 10 1 99 2 99 99 1 1 1\n",
])
suite.add_many("11_state", [
    document(3, 3, 1, 1, TRAP_CORRIDOR),
    document(3, 3, 2, 2, TRAP_CORRIDOR),
    document(3, 3, 3, 3, TRAP_CORRIDOR),
])
suite.add_many("12_numeric", [
    document(20, 20, 10, 10, flat(20, 99)),
    document(20, 20, 20, 20, flat(20, 1)),
    document(2, 2, 2, 2, flat(2, 99)),
])
suite.add("13_long_run", "snake", document(
    20, 20, 1, 1, [[1 + (row * 20 + column) % 7 for column in range(20)]
                  for row in range(20)]))
suite.add("14_extreme", "combined_maxima", document(
    20, 20, 1, 1, [[1 if (row * 20 + column) % 2 else 99 for column in range(20)]
                  for row in range(20)]))
suite.add("15_envelope", "no_final_newline", "2 2\n1 1\n1 55\n20 10", raw=True)
suite.add("15_envelope", "leading_zeros", "02 02\n01 01\n01 55\n20 10\n")
suite.skip("16_recursion", "the grid dynamic programme is an iterative loop with no recursive call")
suite.skip("17_memory", "the whole state is a 22 by 22 integer grid of a few kilobytes")
suite.skip("18_precision", "every value is an exact integer below 5000, so no rounding happens")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the solution")
suite.add("20_heuristic_trap", "greedy_corridor", document(4, 4, 1, 1, TRAP_CORRIDOR))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
