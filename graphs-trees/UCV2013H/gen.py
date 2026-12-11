#!/usr/bin/env python3
import random
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("10 10\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 0 0 0 0 0 0\n1 1 1 0 0 0 0 1 1 1\n"
          "1 1 0 0 1 0 0 1 1 1\n1 0 1 0 0 1 1 0 0 0\n0 0 0 0 0 0 0 0 0 0\n"
          "0 0 0 0 0 0 0 0 0 0\n1 1 1 1 1 1 1 1 1 1\n0 0 0 0 0 0 0 0 0 0\n"
          "1 1 1 1 1 1 1 1 1 1\n0 0\n")


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        rows, columns = int(tokens[position]), int(tokens[position + 1])
        position += 2
        if rows == 0 and columns == 0:
            break
        grid = []
        for _ in range(rows):
            grid.append([int(tokens[position + offset]) for offset in range(columns)])
            position += columns
        cases.append(grid)
    return cases


def union_find_sizes(grid):
    rows = len(grid)
    columns = len(grid[0])
    parent = list(range(rows * columns))
    active = [0] * (rows * columns)

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for row in range(rows):
        for column in range(columns):
            if not grid[row][column]:
                continue
            identifier = row * columns + column
            active[identifier] = 1
            for nr, nc in ((row - 1, column), (row, column - 1)):
                if 0 <= nr < rows and 0 <= nc < columns and grid[nr][nc]:
                    first, second = find(identifier), find(nr * columns + nc)
                    if first != second:
                        parent[first] = second
    counts = Counter()
    for identifier in range(rows * columns):
        if active[identifier]:
            counts[find(identifier)] += 1
    return sorted(counts.values())


def oracle(text):
    lines = []
    for grid in parse(text):
        sizes = union_find_sizes(grid)
        lines.append(str(len(sizes)))
        for size, times in sorted(Counter(sizes).items()):
            lines.append(f"{size} {times}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "7\n1 2\n2 1\n6 1\n10 2\n20 1\n"


def document(cases):
    return "".join(
        f"{len(grid)} {len(grid[0])}\n" + "".join(" ".join(map(str, row)) + "\n"
                                                   for row in grid)
        for grid in cases) + "0 0\n"


def random_grid(generator, rows, columns, density=0.5):
    return [[1 if generator.random() < density else 0 for _ in range(columns)]
            for _ in range(rows)]


generator = random.Random(20261210)
MAX_CASES = [random_grid(generator, 250, 250, density)
             for density in (0.5, 0.2, 0.8, 0.5, 0.5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[1] * 250 for _ in range(249)] + [[0] * 249 + [1]]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UCV2013H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[1]]]),
    document([[[0]]]),
    document([[[1, 0], [0, 1]]]),
    document([[[1, 1], [1, 1]]]),
])
suite.add_many("03_boundary", [
    document([[[1] * 250 for _ in range(250)]]),
    document([[[0] * 250 for _ in range(250)]]),
    document([[[1] * 250 for _ in range(1)]]),
])
suite.add_many("04_structured", [
    document([[[index % 2 for index in range(250)] for _ in range(250)]]),
    document([[[1 if index % 3 == 0 else 0 for index in range(250)] for _ in range(250)]]),
    document([[[1 if (row + column) % 2 == 0 else 0 for column in range(250)]
               for row in range(250)]]),
])
suite.add_many("05_adversarial", [
    document([[[1] * 250 for _ in range(249)] + [[0] * 250]]),
    document([[[1 if index % 7 == 0 else 0 for index in range(250)] for _ in range(250)]]),
])


def random_block(rng, count):
    grids = []
    for _ in range(2):
        rows, columns = rng.randint(1, 12), rng.randint(1, 12)
        grids.append(random_grid(rng, rows, columns, rng.choice([0.2, 0.5, 0.8])))
    return document(grids)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    grids = []
    for cells in itertools.product((0, 1), repeat=4):
        grids.append([list(cells[:2]), list(cells[2:])])
    for index in range(0, len(grids), 4):
        yield f"g{index:03d}", document(grids[index:index + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_images", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_slick", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n 1  0 \n 0  1 \n 0 0 \n",
    "2 2\r\n1 0\r\n0 1\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([[[1, 1], [1, 1]], [[1, 1], [1, 1]]]),
    document([[[1, 1], [1, 1]], [[1, 0], [0, 1]]]),
])
suite.add("12_numeric", "checker_large",
          document([[[1 if (row + column) % 2 == 0 else 0 for column in range(249)]
                     for row in range(250)]]))
suite.add("13_long_run", "many_images",
          document([random_grid(generator, 50, 50) for _ in range(20)]))
suite.add("14_extreme", "combined_maxima",
          document([random_grid(generator, 250, 250, 0.9)]))
suite.add("15_envelope", "no_final_newline", "1 1\n1\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n1\n0 0\n")
suite.skip("16_recursion", "the flood fill uses an explicit stack")
suite.skip("17_memory", "a 250 by 250 grid and its stack")
suite.skip("18_precision", "component sizes are exact integers")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "the flood fill is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
