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

SAMPLE = "3 4\nSWWW\nSEWN\nEEEN\n"
MOVES = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}


def parse(text):
    tokens = text.split()
    rows, columns = int(tokens[0]), int(tokens[1])
    return rows, columns, tokens[2:2 + rows]


def oracle(text):
    rows, columns, grid = parse(text)
    for row in range(rows):
        for column in range(columns):
            dr, dc = MOVES[grid[row][column]]
            assert 0 <= row + dr < rows and 0 <= column + dc < columns, \
                (rows, columns, grid, row, column)
    next_cell = []
    for row in range(rows):
        for column in range(columns):
            dr, dc = MOVES[grid[row][column]]
            next_cell.append((row + dr) * columns + (column + dc))
    color = [0] * (rows * columns)
    cycles = 0
    for start in range(rows * columns):
        if color[start]:
            continue
        node = start
        while color[node] == 0:
            color[node] = 1
            node = next_cell[node]
        if color[node] == 1:
            cycles += 1
        node = start
        while color[node] == 1:
            color[node] = 2
            node = next_cell[node]
    return f"{cycles}\n"


def walk_sets(rows, columns, grid):
    seen_cycles = set()
    for row in range(rows):
        for column in range(columns):
            visited = {}
            r, c = row, column
            step = 0
            while (r, c) not in visited:
                visited[(r, c)] = step
                dr, dc = MOVES[grid[r][c]]
                r += dr
                c += dc
                step += 1
            cycle = []
            r2, c2 = r, c
            while True:
                cycle.append((r2, c2))
                dr, dc = MOVES[grid[r2][c2]]
                r2 += dr
                c2 += dc
                if (r2, c2) == (r, c):
                    break
            seen_cycles.add(frozenset(cycle))
    return len(seen_cycles)


assert oracle(SAMPLE) == "2\n"

for trial in range(150):
    generator = random.Random(2100 + trial)
    rows, columns = generator.randint(2, 6), generator.randint(2, 6)
    grid = []
    for row in range(rows):
        line = ""
        for column in range(columns):
            options = []
            for name, (dr, dc) in MOVES.items():
                if 0 <= row + dr < rows and 0 <= column + dc < columns:
                    options.append(name)
            line += generator.choice(options)
        grid.append(line)
    text = f"{rows} {columns}\n" + "".join(line + "\n" for line in grid)
    assert int(oracle(text)) == walk_sets(rows, columns, grid), grid


def document(grids):
    text = ""
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n" + "".join(line + "\n" for line in grid)
    return text


def valid_grid(generator, rows, columns):
    grid = []
    for row in range(rows):
        line = ""
        for column in range(columns):
            options = [name for name, (dr, dc) in MOVES.items()
                       if 0 <= row + dr < rows and 0 <= column + dc < columns]
            line += generator.choice(options)
        grid.append(line)
    return grid


generator = random.Random(20261210)
MAX_GRIDS = [valid_grid(generator, 1000, 1000) for _ in range(2)]
MAX_INPUT = document(MAX_GRIDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
BLOCKED = [("S" if row % 2 == 0 else "N") * 1000 for row in range(1000)]
MAX_OUTPUT = document([BLOCKED])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HERDING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["ES", "EN"]]),
    document([["SS", "NN"]]),
    document([["EW", "EW"]]),
    document([["SW", "NN"]]),
])
suite.add_many("03_boundary", [
    document([["S" * 1000 if row < 500 else "N" * 1000 for row in range(1000)]]),
    document([["E" * 998 + "WW"] * 1000]),
    document([["E" * 999 + "W"]]),
])
suite.add_many("04_structured", [
    document([["S" * 10 if row < 5 else "N" * 10 for row in range(10)]]),
    document([["E" * 9 + "W"] * 10]),
    document([["S" * 10] * 9 + ["N" * 10]]),
])
suite.add_many("05_adversarial", [
    document([["ES", "NW"]]),
    document([["SW", "EN"]]),
    document([["SS", "NW"]]),
    document([["SW", "NW"]]),
    document([["ES", "NN"]]),
])

suite.random_cases(lambda rng, count: document(
    [valid_grid(rng, rng.randint(2, 8), rng.randint(2, 8))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for cells in itertools.product("NS", repeat=6):
        grid = ["".join(cells[2 * row:2 * row + 2]) for row in range(3)]
        valid = True
        for row in range(3):
            for column in range(2):
                dr, dc = MOVES[grid[row][column]]
                if not (0 <= row + dr < 3 and 0 <= column + dc < 2):
                    valid = False
        if valid:
            cases.append(grid)
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cycles", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n ES \n NW \n",
    "2 2\r\nES\r\nNW\r\n",
])
suite.add_many("11_state", [
    document([["ES", "EW"]]),
    document([["EW", "EN"]]),
])
suite.add("12_numeric", "single_row", document([["EEEW"]]))
suite.add("13_long_run", "wide_grid", document([["E" * 999 + "W"] * 1000]))
suite.add("14_extreme", "combined_maxima",
          document([["E" * 998 + "WW"] * 999 + ["E" * 999 + "W"]]))
suite.add("15_envelope", "no_final_newline", "2 2\nES\nNW", raw=True)
suite.add("15_envelope", "tabs", "2\t2\nES\nNW\n")
suite.skip("16_recursion", "the path following is iterative with a colour array")
suite.skip("17_memory", "two grids of a million cells")
suite.skip("18_precision", "the cycle count is an exact integer")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "counting cycles is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
