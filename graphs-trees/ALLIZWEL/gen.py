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

SAMPLE = ("5\n3 6\nAWE.QX\nLLL.EO\nIZZWLL\n1 10\nALLIZZWELL\n"
          "2 9\nA.L.Z.E..\n.L.I.W.L.\n3 3\nAEL\nLWZ\nLIZ\n1 10\nLLEWZZILLA\n")
TARGET = "ALLIZZWELL"
STEPS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        rows, columns = int(tokens[position]), int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        cases.append((rows, columns, grid))
    return cases


def exists(rows, columns, grid):
    visited = [[False] * columns for _ in range(rows)]

    def search(row, column, position):
        if position == len(TARGET):
            return True
        for dr, dc in STEPS:
            nr, nc = row + dr, column + dc
            if not (0 <= nr < rows and 0 <= nc < columns):
                continue
            if visited[nr][nc] or grid[nr][nc] != TARGET[position]:
                continue
            visited[nr][nc] = True
            if search(nr, nc, position + 1):
                return True
            visited[nr][nc] = False
        return False

    for row in range(rows):
        for column in range(columns):
            if grid[row][column] != 'A':
                continue
            visited[row][column] = True
            if search(row, column, 1):
                return True
            visited[row][column] = False
    return False


def oracle(text):
    return "\n".join("YES" if exists(rows, columns, grid) else "NO"
                     for rows, columns, grid in parse(text)) + "\n"


assert oracle(SAMPLE) == "YES\nYES\nNO\nNO\nYES\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{rows} {columns}\n" + "".join(row + "\n" for row in grid)
        for rows, columns, grid in cases)


def random_grid(generator, rows, columns, alphabet):
    return ["".join(generator.choice(alphabet) for _ in range(columns))
            for _ in range(rows)]


def planted_grid(generator, rows, columns):
    grid = [['.'] * columns for _ in range(rows)]
    position = (generator.randrange(rows), generator.randrange(columns))
    grid[position[0]][position[1]] = TARGET[0]
    current = position
    for character in TARGET[1:]:
        options = [(current[0] + dr, current[1] + dc) for dr, dc in STEPS
                   if 0 <= current[0] + dr < rows and 0 <= current[1] + dc < columns
                   and grid[current[0] + dr][current[1] + dc] == '.']
        current = generator.choice(options)
        grid[current[0]][current[1]] = character
    return ["".join(row) for row in grid]


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(10):
    MAX_CASES.append((100, 100, random_grid(generator, 100, 100, "ALIZWE.")))
MAX_CASES.append((100, 100, planted_grid(generator, 100, 100)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 100, planted_grid(generator, 100, 100))] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ALLIZWEL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, ["A"])]),
    document([(1, 10, [TARGET])]),
    document([(1, 10, [TARGET[::-1]])]),
    document([(2, 4, ["ALLI", "ZZWL"])]),
])
suite.add_many("03_boundary", [
    document([(1, 10, [TARGET[:-1] + "."])]),
    document([(100, 100, ["A" * 100 for _ in range(100)])]),
    document([(1, 100, ["A" * 100])]),
])
suite.add_many("04_structured", [
    document([(5, 5, ["AAAAA", "LLLLL", "IIIII", "ZZZZZ", "WWEEE"])]),
    document([(3, 4, ["ALLI", "ZZWE", "LL.."])]),
    document([(10, 10, [TARGET if index == 0 else "." * 10 for index in range(10)])]),
])
suite.add_many("05_adversarial", [
    document([(2, 5, ["ALLIZ", "ZWEL."])]),
    document([(2, 5, ["ALLIZ", "ZWELL"])]),
    document([(4, 4, ["ALLL", "LIZZ", "ZWEE", "LL.."])]),
])

def random_block(generator, count):
    cases = []
    for _ in range(2):
        rows = generator.randint(1, 6)
        columns = generator.randint(1, 6)
        cases.append((rows, columns, random_grid(generator, rows, columns, "ALIZWE.")))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for rows in (1, 2):
        for columns in (2, 3, 5):
            for characters in itertools.product("AL", repeat=rows * columns):
                grid = [''.join(characters[index * columns:(index + 1) * columns])
                        for index in range(rows)]
                cases.append((rows, columns, grid))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "eleven_max_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_planted", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  2 \n AL \n",
    "1\r\n1 2\r\nAL\r\n",
])
suite.add("12_numeric", "single_row", document([(1, 10, [TARGET]), (1, 10, [TARGET[:-1] + "X"])]))
suite.add("13_long_run", "many_cases", document([(100, 100, ["A" * 100 for _ in range(100)])] * 3))
suite.add("14_extreme", "combined_maxima",
          document([(100, 100, planted_grid(generator, 100, 100))] * 3))
suite.add("15_envelope", "no_final_newline", "1\n1 2\nAL", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t2\nAL\n")
suite.skip("11_state", "the visited grid is cleared per test case")
suite.skip("16_recursion", "the depth is bounded by the ten-letter target")
suite.skip("17_memory", "a hundred by hundred character grid")
suite.skip("18_precision", "there is no arithmetic at all")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "the backtracking is exhaustive, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
