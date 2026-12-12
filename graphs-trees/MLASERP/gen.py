#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("7 8\n.......\n......C\n......*\n*****.*\n"
          "....*..\n....*..\n.C..*..\n.......\n")
ROW_STEP = (-1, 0, 1, 0)
COLUMN_STEP = (0, 1, 0, -1)
SLASH = {0: 1, 1: 0, 2: 3, 3: 2}
BACKSLASH = {0: 3, 3: 0, 1: 2, 2: 1}


def parse(text):
    tokens = text.split()
    width, height = int(tokens[0]), int(tokens[1])
    rows = tokens[2:2 + height]
    assert len(rows) == height and all(len(row) == width for row in rows), text
    return width, height, rows


def locate(height, width, rows):
    cows = [(r, c) for r in range(height) for c in range(width) if rows[r][c] == 'C']
    assert len(cows) == 2, rows
    return cows[0], cows[1]


def solve(width, height, rows):
    start, target = locate(height, width, rows)
    infinity = 10 ** 9
    distance = [[[infinity] * 4 for _ in range(width)] for _ in range(height)]
    pending = deque()
    for direction in range(4):
        distance[start[0]][start[1]][direction] = 0
        pending.append((start[0], start[1], direction))
    while pending:
        row, column, direction = pending.popleft()
        cost = distance[row][column][direction]
        next_row = row + ROW_STEP[direction]
        next_column = column + COLUMN_STEP[direction]
        if (0 <= next_row < height and 0 <= next_column < width
                and rows[next_row][next_column] != '*'):
            if distance[next_row][next_column][direction] > cost:
                distance[next_row][next_column][direction] = cost
                pending.appendleft((next_row, next_column, direction))
        for turn in (1, 3):
            other = (direction + turn) % 4
            if distance[row][column][other] > cost + 1:
                distance[row][column][other] = cost + 1
                pending.append((row, column, other))
    return min(distance[target[0]][target[1]])


def line_search(width, height, rows):
    start, target = locate(height, width, rows)
    distance = [[-1] * width for _ in range(height)]
    distance[start[0]][start[1]] = 0
    pending = deque([start])
    while pending:
        row, column = pending.popleft()
        for direction in range(4):
            next_row = row + ROW_STEP[direction]
            next_column = column + COLUMN_STEP[direction]
            while (0 <= next_row < height and 0 <= next_column < width
                   and rows[next_row][next_column] != '*'):
                if distance[next_row][next_column] < 0:
                    distance[next_row][next_column] = distance[row][column] + 1
                    pending.append((next_row, next_column))
                next_row += ROW_STEP[direction]
                next_column += COLUMN_STEP[direction]
    return distance[target[0]][target[1]] - 1


def brute(width, height, rows):
    start, target = locate(height, width, rows)
    free = [(r, c) for r in range(height) for c in range(width) if rows[r][c] == '.']
    best = None
    for placement in itertools.product((None, '/', '\\'), repeat=len(free)):
        mirrors = {cell: kind for cell, kind in zip(free, placement) if kind}
        if best is not None and len(mirrors) >= best:
            continue
        for direction in range(4):
            row, column = start
            used = set()
            count = 0
            while True:
                state = (row, column, direction)
                if state in used:
                    break
                used.add(state)
                next_row = row + ROW_STEP[direction]
                next_column = column + COLUMN_STEP[direction]
                if not (0 <= next_row < height and 0 <= next_column < width):
                    break
                if rows[next_row][next_column] == '*':
                    break
                row, column = next_row, next_column
                if (row, column) == target:
                    best = count if best is None else min(best, count)
                    break
                if (row, column) in mirrors:
                    count += 1
                    table = SLASH if mirrors[(row, column)] == '/' else BACKSLASH
                    direction = table[direction]
    return best


def oracle(text):
    width, height, rows = parse(text)
    return f"{solve(width, height, rows)}\n"


assert oracle(SAMPLE) == "3\n"


def document(width, height, rows):
    return f"{width} {height}\n" + "".join(row + "\n" for row in rows)


def open_grid(height, width, cows):
    grid = [['.'] * width for _ in range(height)]
    for row, column in cows:
        grid[row][column] = 'C'
    return ["".join(row) for row in grid]


def corridor(height, width, path):
    assert len(path) == len(set(path)), path
    grid = [['*'] * width for _ in range(height)]
    for row, column in path:
        grid[row][column] = '.'
    grid[path[0][0]][path[0][1]] = 'C'
    grid[path[-1][0]][path[-1][1]] = 'C'
    return ["".join(row) for row in grid]


def serpentine(height, width):
    path = []
    for row in range(0, height, 2):
        columns = range(width) if (row // 2) % 2 == 0 else range(width - 1, -1, -1)
        for column in columns:
            path.append((row, column))
        if row + 2 < height:
            path.append((row + 1, path[-1][1]))
    return path


def spiral(height, width):
    path = []
    top, bottom, left, right = 0, height - 1, 0, width - 1
    while top <= bottom and left <= right:
        for column in range(left, right + 1):
            path.append((top, column))
        top += 1
        for row in range(top, bottom + 1):
            path.append((row, right))
        right -= 1
        if top <= bottom:
            for column in range(right, left - 1, -1):
                path.append((bottom, column))
            bottom -= 1
        if left <= right:
            for row in range(bottom, top - 1, -1):
                path.append((row, left))
            left += 1
    return path


def staircase(height, width):
    path = [(0, 0)]
    row, column = 0, 0
    while row + 1 < height and column + 1 < width:
        column += 1
        path.append((row, column))
        row += 1
        path.append((row, column))
    return path


def stripes(height, width):
    grid = [['.'] * width for _ in range(height)]
    for row in range(2, height, 3):
        gap = 0 if (row // 3) % 2 == 1 else width - 1
        for column in range(width):
            grid[row][column] = '*' if column != gap else '.'
    grid[0][0] = 'C'
    grid[height - 1][width - 1] = 'C'
    return ["".join(row) for row in grid]


def trap(height, width):
    grid = [['.'] * width for _ in range(height)]
    for row in range(1, height - 1):
        for column in range(1, width - 1):
            grid[row][column] = '*'
    grid[0][0] = 'C'
    grid[0][width - 1] = '*'
    grid[1][width - 1] = 'C'
    return ["".join(row) for row in grid]


def comb(height, width):
    path = []
    for column in range(0, width, 2):
        rows = range(height) if (column // 2) % 2 == 0 else range(height - 1, -1, -1)
        for row in rows:
            path.append((row, column))
        if column + 2 < width:
            path.append((path[-1][0], column + 1))
    return path


def connected(grid, start, target):
    height, width = len(grid), len(grid[0])
    seen = {start}
    pending = deque([start])
    while pending:
        row, column = pending.popleft()
        if (row, column) == target:
            return True
        for direction in range(4):
            next_row = row + ROW_STEP[direction]
            next_column = column + COLUMN_STEP[direction]
            if (0 <= next_row < height and 0 <= next_column < width
                    and (next_row, next_column) not in seen
                    and grid[next_row][next_column] != '*'):
                seen.add((next_row, next_column))
                pending.append((next_row, next_column))
    return False


SEEN = set()


def unique(text):
    assert text not in SEEN, text
    SEEN.add(text)
    return text


def random_grid(rng, height, width, wall_chance):
    while True:
        grid = [['*' if rng.random() < wall_chance else '.' for _ in range(width)]
                for _ in range(height)]
        free = [(r, c) for r in range(height) for c in range(width) if grid[r][c] == '.']
        if len(free) < 2:
            continue
        start, target = rng.sample(free, 2)
        if not connected(grid, start, target):
            continue
        grid[start[0]][start[1]] = 'C'
        grid[target[0]][target[1]] = 'C'
        return ["".join(row) for row in grid]


def random_document(rng, height, width, wall_chance):
    while True:
        text = document(width, height, random_grid(rng, height, width, wall_chance))
        if text not in SEEN:
            SEEN.add(text)
            return text


generator = random.Random(20261210)
MAX_INPUT = random_document(generator, 100, 100, 0.18)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = unique(document(100, 100, corridor(100, 100, staircase(100, 100))))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXHAUSTIVE = []
for pattern in itertools.product(".*", repeat=7):
    grid = [['.'] * 3 for _ in range(3)]
    positions = [(r, c) for r in range(3) for c in range(3) if (r, c) not in ((0, 0), (2, 2))]
    for (row, column), symbol in zip(positions, pattern):
        grid[row][column] = symbol
    grid[0][0] = 'C'
    grid[2][2] = 'C'
    if not connected(grid, (0, 0), (2, 2)):
        continue
    text = document(3, 3, ["".join(row) for row in grid])
    if text in SEEN:
        continue
    SEEN.add(text)
    EXHAUSTIVE.append(text)

for text in EXHAUSTIVE:
    width, height, rows = parse(text)
    assert solve(width, height, rows) == line_search(width, height, rows), text
for text in EXHAUSTIVE[:10]:
    width, height, rows = parse(text)
    assert solve(width, height, rows) == brute(width, height, rows), text

suite = Suite("MLASERP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 2\nC\nC\n",
    "2 1\nCC\n",
    "2 2\nC.\n.C\n",
    "4 3\nC...\n.*..\n...C\n",
])
suite.add_many("03_boundary", [
    document(1, 100, open_grid(100, 1, [(0, 0), (99, 0)])),
    document(100, 1, open_grid(1, 100, [(0, 0), (0, 99)])),
    document(100, 100, open_grid(100, 100, [(0, 0), (0, 99)])),
    document(2, 2, ["CC", ".."]),
])
suite.add_many("04_structured", [
    document(100, 100, open_grid(100, 100, [(0, 0), (99, 99)])),
    document(20, 20, open_grid(20, 20, [(0, 0), (19, 19)])),
    document(20, 20, stripes(20, 20)),
])
suite.add_many("05_adversarial", [
    document(25, 25, trap(25, 25)),
    document(100, 100, corridor(100, 100, comb(100, 100))),
    random_document(generator, 40, 40, 0.42),
])

RANDOM_DOCS = []


def random_block(rng, count):
    height = rng.choice([2, 3, 4, 5, 6, 8, 10, 16])
    width = rng.choice([2, 3, 4, 5, 6, 8, 10, 16])
    wall_chance = rng.choice([0.0, 0.1, 0.25, 0.4])
    text = random_document(rng, height, width, wall_chance)
    RANDOM_DOCS.append(text)
    return text


suite.random_cases(random_block, seeds=32, per_seed=3)

for text in RANDOM_DOCS:
    width, height, rows = parse(text)
    assert solve(width, height, rows) == line_search(width, height, rows), text

suite.exhaustive_cases(
    lambda: ((f"g{index:03d}", text) for index, text in enumerate(EXHAUSTIVE)))
suite.add("08_max_input", "random_100x100", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "staircase_corridor", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7  8 \n.......\n......C\n......*\n*****.*\n....*..\n....*..\n.C..*..\n.......\n",
    "7 8\r\n.......\r\n......C\r\n......*\r\n*****.*\r\n....*..\r\n....*..\r\n.C..*..\r\n.......\r\n",
    " 2  2 \nC.\n.C\n",
])
suite.add_many("11_state", [
    document(6, 6, open_grid(6, 6, [(0, 0), (5, 5)])),
    document(6, 6, stripes(6, 6)),
])
suite.add_many("12_numeric", [
    document(100, 100, open_grid(100, 100, [(99, 0), (0, 99)])),
    document(100, 100, open_grid(100, 100, [(0, 0), (99, 0)])),
])
suite.add("13_long_run", "serpentine_corridor",
          document(100, 100, corridor(100, 100, serpentine(100, 100))))
suite.add("14_extreme", "spiral_corridor",
          document(100, 100, corridor(100, 100, spiral(100, 100))))
suite.add("15_envelope", "no_final_newline", "2 2\nC.\n.C", raw=True)
suite.add("15_envelope", "tabs", "2\t2\nC.\n.C\n")
suite.add("15_envelope", "leading_blank_lines", "\n\n2 2\nC.\n.C\n")
suite.skip("16_recursion", "the search is an iterative 0-1 breadth-first search with an explicit deque")
suite.add("17_memory", "open_100x100", document(100, 100, open_grid(100, 100, [(49, 49), (50, 50)])))
suite.skip("18_precision", "mirror counts are small exact integers with no arithmetic")
suite.skip("19_collision", "cells are indexed directly by row and column with no hashing")
suite.add("20_heuristic_trap", "straight_dead_end", document(20, 20, trap(20, 20)))


report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
