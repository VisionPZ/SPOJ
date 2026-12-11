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

SAMPLE = ("3\n2 3\n0 1 -3\n1 -2 0\n2 2\n0 1\n2 0\n3 4\n0 -2 -3 1\n-1 4 0 -2\n"
          "1 -2 -3 0\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        rows, columns = int(tokens[position]), int(tokens[position + 1])
        position += 2
        grid = []
        for _ in range(rows):
            grid.append([int(tokens[position + offset]) for offset in range(columns)])
            position += columns
        cases.append(grid)
    return cases


def oracle_one(grid):
    rows = len(grid)
    columns = len(grid[0])
    need = [[0] * columns for _ in range(rows)]
    need[rows - 1][columns - 1] = max(1, 1 - grid[rows - 1][columns - 1])
    for column in range(columns - 2, -1, -1):
        need[rows - 1][column] = max(1, need[rows - 1][column + 1] - grid[rows - 1][column])
    for row in range(rows - 2, -1, -1):
        need[row][columns - 1] = max(1, need[row + 1][columns - 1] - grid[row][columns - 1])
    for row in range(rows - 2, -1, -1):
        for column in range(columns - 2, -1, -1):
            following = min(need[row + 1][column], need[row][column + 1])
            need[row][column] = max(1, following - grid[row][column])
    return need[0][0]


def oracle(text):
    return "\n".join(str(oracle_one(grid)) for grid in parse(text)) + "\n"


def brute(grid):
    rows = len(grid)
    columns = len(grid[0])
    strength = 1
    while True:
        def walk(row, column, current):
            current += grid[row][column]
            if current <= 0:
                return False
            if row == rows - 1 and column == columns - 1:
                return True
            if row + 1 < rows and walk(row + 1, column, current):
                return True
            if column + 1 < columns and walk(row, column + 1, current):
                return True
            return False

        if walk(0, 0, strength):
            return strength
        strength += 1


assert oracle(SAMPLE) == "2\n1\n2\n"

for trial in range(120):
    generator = random.Random(7800 + trial)
    rows, columns = generator.randint(2, 4), generator.randint(2, 4)
    grid = [[generator.randint(-3, 3) for _ in range(columns)] for _ in range(rows)]
    grid[0][0] = 0
    grid[rows - 1][columns - 1] = 0
    assert oracle_one(grid) == brute(grid), grid


def document(cases):
    text = f"{len(cases)}\n"
    for grid in cases:
        text += f"{len(grid)} {len(grid[0])}\n"
        text += "".join(" ".join(map(str, row)) + "\n" for row in grid)
    return text


generator = random.Random(20261210)
MAX_CASES = [[[generator.randint(-1000, 1000) for _ in range(500)] for _ in range(500)]
             for _ in range(2)]
for grid in MAX_CASES:
    grid[0][0] = 0
    grid[-1][-1] = 0
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[0, 2], [2, 0]]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AMR11A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[0, 0], [0, 0]]]),
    document([[[0, -1], [0, 0]]]),
    document([[[0, 1], [-1, 0]]]),
    document([[[0, -5], [0, 0]]]),
    document([[[0, 0], [-5, 0]]]),
    document([[[0, 3], [0, 0]]]),
])
suite.add_many("03_boundary", [
    document([[[0] * 500 for _ in range(500)]]),
    document([[[0] + [-1000] * 499] + [[-1000] * 500 for _ in range(499)]]),
    document([[[0] + [1000] * 499] + [[1000] * 500 for _ in range(499)]]),
])
suite.add_many("04_structured", [
    document([[[0, 1, 1, 1], [-1, -1, -1, 1], [-1, -1, -1, 1], [-1, -1, -1, 0]]]),
    document([[[0, -1, -1, -1], [1, 1, 1, -1], [1, 1, 1, -1], [1, 1, 1, 0]]]),
    document([[[0, 0, 0], [0, 0, 0], [0, 0, 0]]]),
])
suite.add_many("05_adversarial", [
    document([[[0, -1000], [-1000, 0]]]),
    document([[[0, 1000], [1000, 0]]]),
    document([[[0, -1], [1, 0]]]),
])

def random_block(rng, count):
    rows = rng.randint(2, 8)
    columns = rng.randint(2, 8)
    grid = [[rng.randint(-20, 20) for _ in range(columns)] for _ in range(rows)]
    grid[0][0] = 0
    grid[rows - 1][columns - 1] = 0
    return document([grid])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([0, 0, 0, 0], [0, -1, 1, 0], [0, 1, -1, 0], [0, -2, -2, 0]):
        cases.append([[values[0], values[1]], [values[2], values[3]]])
    for index in range(0, len(cases), 4):
        yield f"g{index:03d}", document(cases[index:index + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "zero_grid", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n 0  0 \n 0  0 \n",
    "1\r\n2 2\r\n0 0\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([[[0, 0], [0, 0]], [[0, 0], [0, 0]]]),
    document([[[0, -1], [0, 0]], [[0, 1], [0, 0]]]),
])
suite.add("12_numeric", "maximum_magnitude", document([[[0, -1000], [1000, 0]]]))
suite.add("13_long_run", "large_grid", document([[[0, -1, 1, -1, 1] * 100 for _ in range(100)]]))
suite.add("14_extreme", "combined_maxima", document([[[0, 1000], [-1000, 0]] * 1]))
suite.add("15_envelope", "no_final_newline", "1\n2 2\n0 0\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\n0\t0\n0\t0\n")
suite.skip("16_recursion", "the backward table is iterative")
suite.skip("17_memory", "a five hundred by five hundred grid and its table")
suite.skip("18_precision", "required strengths are small exact integers")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "the backward minimax table is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
