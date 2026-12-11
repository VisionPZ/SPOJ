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

SAMPLE = ("6\n4 4\n####\n#...\n#.##\n#.##\n5 5\n#.###\n#..##\n##..#\n#.#.#\n###.#\n"
          "1 1\n.\n5 1\n#\n#\n.\n.\n#\n2 2\n#.\n.#\n3 4\n#..#\n#.##\n#.##\n")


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


def dsu_verdict(rows, columns, grid):
    openings = [(row, column) for row in range(rows) for column in range(columns)
                if grid[row][column] == '.'
                and (row == 0 or row == rows - 1 or column == 0 or column == columns - 1)]
    if len(openings) != 2:
        return "invalid"
    parent = {}

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for row in range(rows):
        for column in range(columns):
            if grid[row][column] == '.':
                parent[(row, column)] = (row, column)
    for (row, column) in list(parent):
        for dr, dc in ((1, 0), (0, 1)):
            other = (row + dr, column + dc)
            if other in parent:
                first, second = find((row, column)), find(other)
                if first != second:
                    parent[first] = second
    return "valid" if find(openings[0]) == find(openings[1]) else "invalid"


def oracle(text):
    return "\n".join(dsu_verdict(*case) for case in parse(text)) + "\n"


assert oracle(SAMPLE) == "valid\nvalid\ninvalid\nvalid\ninvalid\ninvalid\n"


def document(cases):
    text = f"{len(cases)}\n"
    for rows, columns, grid in cases:
        text += f"{rows} {columns}\n" + "".join(row + "\n" for row in grid)
    return text


def random_grid(generator, rows, columns, wall_chance=0.4):
    return ["".join('#' if generator.random() < wall_chance else '.'
                    for _ in range(columns)) for _ in range(rows)]


generator = random.Random(20261210)
MAX_CASES = [(20, 20, random_grid(generator, 20, 20)) for _ in range(10000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(20, 20, ["." * 20] * 20)] * 3000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAKEMAZE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, ["."])]),
    document([(1, 1, ["#"])]),
    document([(1, 2, [".."])]),
    document([(2, 1, [".", "."])]),
    document([(2, 2, ["..", ".."])]),
    document([(3, 2, ["..", "..", ".."])]),
    document([(2, 3, ["...", "..."])]),
])
suite.add_many("03_boundary", [
    document([(20, 20, ["." * 20] * 20)]),
    document([(20, 20, ["#" * 20] * 20)]),
    document([(20, 20, ["#" * 20] * 19 + ["." * 20])]),
])
suite.add_many("04_structured", [
    document([(5, 5, ["#...#", "#.#.#", "#.#.#", "#.#.#", "#...#"])]),
    document([(5, 5, ["#.###", "#...#", "#.#.#", "#.#.#", "#.#.#"])]),
    document([(4, 4, ["#.##", "#..#", "#.#.", "#.##"])]),
])
suite.add_many("05_adversarial", [
    document([(3, 3, ["...", "...", "..."])]),
    document([(3, 3, ["#.#", "#.#", "#.#"])]),
    document([(5, 5, ["#.#.#", ".....", "#.#.#", ".....", "#.#.#"])]),
])

def random_block(generator, count):
    cases = []
    for _ in range(2):
        rows = generator.randint(1, 8)
        columns = generator.randint(1, 8)
        cases.append((rows, columns, random_grid(generator, rows, columns)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for characters in itertools.product("#.", repeat=4):
        cases.append((2, 2, [''.join(characters[:2]), ''.join(characters[2:])]))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_mazes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "open_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n #. \n .# \n",
    "1\r\n2 2\r\n#.\r\n.#\r\n",
])
suite.add("12_numeric", "single_cells",
          document([(1, 1, ["."]), (1, 1, ["#"]), (1, 1, ["."])]))
suite.add("13_long_run", "many_open", document([(20, 20, ["." * 20] * 20)] * 500))
suite.add("14_extreme", "combined_maxima",
          document([(20, 20, ["." * 20] * 20)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n2 2\n..\n..", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\n..\n..\n")
suite.skip("11_state", "each maze is processed with freshly reset arrays")
suite.skip("16_recursion", "the breadth-first search uses an explicit queue")
suite.skip("17_memory", "a twenty by twenty grid")
suite.skip("18_precision", "there is no arithmetic at all")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "the breadth-first search is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
