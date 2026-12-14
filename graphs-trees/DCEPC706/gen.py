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

SAMPLE = "1\n4 4\n#...\n.2#.\n..#3\n1..#\n"
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def answer(grid, ring=1):
    row_count = len(grid)
    column_count = len(grid[0])
    rows = row_count + 2 * ring
    columns = column_count + 2 * ring
    open_cell = [[True] * columns for _ in range(rows)]
    houses = []
    for row in range(row_count):
        for column in range(column_count):
            value = grid[row][column]
            open_cell[row + ring][column + ring] = value != '#'
            if value in '123':
                houses.append((row + ring, column + ring))
    assert len(houses) == 3
    distances = []
    for start_row, start_column in houses:
        distance = [[-1] * columns for _ in range(rows)]
        distance[start_row][start_column] = 0
        pending = deque([(start_row, start_column)])
        while pending:
            row, column = pending.popleft()
            step = distance[row][column] + 1
            for row_step, column_step in DIRECTIONS:
                next_row = row + row_step
                next_column = column + column_step
                if 0 <= next_row < rows and 0 <= next_column < columns:
                    if open_cell[next_row][next_column] and distance[next_row][next_column] < 0:
                        distance[next_row][next_column] = step
                        pending.append((next_row, next_column))
        distances.append(distance)
    best = None
    for row in range(rows):
        for column in range(columns):
            if not open_cell[row][column]:
                continue
            meeting = 0
            for distance in distances:
                value = distance[row][column]
                if value < 0:
                    meeting = -1
                    break
                if value > meeting:
                    meeting = value
            if meeting >= 0 and (best is None or meeting < best):
                best = meeting
    return best


def document(grids):
    text = f"{len(grids)}\n"
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n"
        text += "\n".join(grid) + "\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        rows = int(tokens[position])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        lines.append(str(answer(grid)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n"

for trial in range(150):
    generator = random.Random(6800 + trial)
    rows = generator.randint(1, 5)
    columns = generator.randint(1, 5)
    if rows * columns < 3:
        continue
    wall_chance = generator.choice([0.0, 0.2, 0.4])
    cells = [['#' if generator.random() < wall_chance else '.' for _ in range(columns)]
             for _ in range(rows)]
    open_cells = [(row, column) for row in range(rows) for column in range(columns)
                  if cells[row][column] == '.']
    if len(open_cells) < 3:
        continue
    for value, (row, column) in zip("123", generator.sample(open_cells, 3)):
        cells[row][column] = value
    small = ["".join(row) for row in cells]
    if answer(small) is None:
        continue
    assert answer(small, 1) == answer(small, 4), (trial, small)


def open_grid(rows, columns, houses):
    cells = [['.'] * columns for _ in range(rows)]
    for value, (row, column) in zip("123", houses):
        cells[row][column] = value
    return ["".join(row) for row in cells]


def with_houses(grid, positions):
    cells = [list(row) for row in grid]
    for value, (row, column) in zip("123", positions):
        assert cells[row][column] == '.', (row, column)
        cells[row][column] = value
    return ["".join(row) for row in cells]


def spread_houses(grid):
    open_cells = [(row, column) for row in range(len(grid)) for column in range(len(grid[0]))
                  if grid[row][column] == '.']
    assert len(open_cells) >= 3
    return with_houses(grid, [open_cells[0], open_cells[len(open_cells) // 2], open_cells[-1]])


def fallback_grid(rows, columns):
    if rows == 1:
        return open_grid(rows, columns, [(0, 0), (0, 1), (0, 2)])
    if columns == 1:
        return open_grid(rows, columns, [(0, 0), (1, 0), (2, 0)])
    return open_grid(rows, columns, [(0, 0), (0, columns - 1), (rows - 1, columns - 1)])


def random_grid(generator, rows, columns, wall_chance):
    for _ in range(300):
        cells = [['#' if generator.random() < wall_chance else '.' for _ in range(columns)]
                 for _ in range(rows)]
        open_cells = [(row, column) for row in range(rows) for column in range(columns)
                      if cells[row][column] == '.']
        if len(open_cells) < 3:
            continue
        for value, (row, column) in zip("123", generator.sample(open_cells, 3)):
            cells[row][column] = value
        grid = ["".join(row) for row in cells]
        if answer(grid) is not None:
            return grid
    return fallback_grid(rows, columns)


def transposed(grid):
    return ["".join(row[column] for row in grid) for column in range(len(grid[0]))]


def snake_grid(rows, columns, phase, house_shift):
    cells = [['#'] * columns for _ in range(rows)]
    path = []
    for row in range(0, rows, 2):
        forward = (row // 2 + phase) % 2 == 0
        order = range(columns) if forward else range(columns - 1, -1, -1)
        for column in order:
            cells[row][column] = '.'
            path.append((row, column))
        if row + 2 < rows:
            connector = columns - 1 if forward else 0
            cells[row + 1][connector] = '.'
            path.append((row + 1, connector))
    count = len(path)
    positions = [(house_shift) % count, (count // 2 + house_shift) % count,
                 (count - 1 - house_shift) % count]
    return with_houses(["".join(row) for row in cells], [path[position] for position in positions])


def enclosed_snake(rows, columns, house_shift):
    cells = [['#'] * columns for _ in range(rows)]
    path = []
    for index, row in enumerate(range(1, rows - 1, 2)):
        forward = index % 2 == 0
        order = range(1, columns - 1) if forward else range(columns - 2, 0, -1)
        for column in order:
            cells[row][column] = '.'
            path.append((row, column))
        if row + 2 <= rows - 2:
            connector = columns - 2 if forward else 1
            cells[row + 1][connector] = '.'
            path.append((row + 1, connector))
    cells[0][1] = '.'
    count = len(path)
    positions = [house_shift % count, (count // 2 + house_shift) % count,
                 (count - 1 - house_shift) % count]
    return with_houses(["".join(row) for row in cells], [path[position] for position in positions])


def spiral_grid(rows, columns):
    cells = [['#'] * columns for _ in range(rows)]
    path = []
    top, bottom, left, right = 0, rows - 1, 0, columns - 1
    while top <= bottom and left <= right:
        for column in range(left, right + 1):
            cells[top][column] = '.'
            path.append((top, column))
        top += 1
        for row in range(top, bottom + 1):
            cells[row][right] = '.'
            path.append((row, right))
        right -= 1
        if top <= bottom:
            for column in range(right, left - 1, -1):
                cells[bottom][column] = '.'
                path.append((bottom, column))
            bottom -= 1
        if left <= right:
            for row in range(bottom, top - 1, -1):
                cells[row][left] = '.'
                path.append((row, left))
            left += 1
    picks = [path[0], path[len(path) // 2], path[-1]]
    return with_houses(["".join(row) for row in cells], picks)


def stripe_grid(rows, columns, vertical):
    cells = []
    for row in range(rows):
        line = []
        for column in range(columns):
            keep = column % 2 == 0 if vertical else row % 2 == 0
            line.append('.' if keep else '#')
        cells.append("".join(line))
    return spread_houses(cells)


def pocket_grid():
    return ["1#2", "###", "3#."]


def trap_grid():
    return [
        "1....#....",
        ".....#....",
        ".....#....",
        ".....#....",
        ".....#....",
        ".....#....",
        ".....#....",
        ".....#...3",
        ".....#....",
        "2.........",
    ]


generator = random.Random(20261214)
MAX_CASES = [random_grid(generator, 200, 200, 0.3) for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 402083

MAX_OUTPUT_CASES = []
for index in range(10):
    grid = enclosed_snake(200, 200, index % 3)
    if index % 3 == 2:
        grid = transposed(grid)
    MAX_OUTPUT_CASES.append(grid)
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert all(len(value) == 4 for value in MAX_OUTPUT_EXPECTED.split())

LONG_RUN_CASES = []
for index in range(10):
    grid = enclosed_snake(200, 200, (index + 1) % 3)
    if index % 3 == 1:
        grid = transposed(grid)
    LONG_RUN_CASES.append(grid)
LONG_RUN = document(LONG_RUN_CASES)
LONG_RUN_EXPECTED = oracle(LONG_RUN)

EXTREME_CASES = [enclosed_snake(200, 200, index % 3) for index in range(5)]
EXTREME_CASES += [open_grid(200, 200, [(0, index * 20), (199, 199 - index * 20), (199, index * 20)])
                  for index in range(5)]
EXTREME = document(EXTREME_CASES)
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("DCEPC706", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["123"]]),
    document([["1", "2", "3"]]),
    document([["1.", "23"]]),
    document([["1#", "23"]]),
    document([["1.23"]]),
    document([["12", "..", "3#"]]),
])
suite.add_many("03_boundary", [
    document([open_grid(200, 200, [(0, 0), (100, 100), (199, 199)])]),
    document([open_grid(1, 200, [(0, 0), (0, 100), (0, 199)])]),
    document([open_grid(200, 1, [(0, 0), (100, 0), (199, 0)])]),
    document([open_grid(1, 5, [(0, 0), (0, 3), (0, 4)])]),
    document([["1#", "#2", "3."]]),
])
suite.add_many("04_structured", [
    document([open_grid(200, 200, [(0, 0), (0, 199), (199, 0)])]),
    document([stripe_grid(60, 61, True)]),
    document([stripe_grid(61, 60, False)]),
    document([spiral_grid(40, 41)]),
    document([transposed(spiral_grid(41, 40))]),
])
suite.add_many("05_adversarial", [
    document([snake_grid(199, 200, 0, 0)]),
    document([snake_grid(200, 199, 1, 0)]),
    document([pocket_grid()]),
    document([trap_grid()]),
])


def random_block(generator, count):
    grids = []
    for _ in range(generator.randint(1, 4)):
        rows = generator.randint(1, 12)
        columns = generator.randint(1, 12)
        while rows * columns < 3:
            if rows <= columns:
                rows += 1
            else:
                columns += 1
        wall_chance = generator.choice([0.0, 0.1, 0.25, 0.4])
        grids.append(random_grid(generator, rows, columns, wall_chance))
    return document(grids)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    permutations = ["".join(order) for order in itertools.permutations("123")]
    for index in range(0, len(permutations), 2):
        yield f"row{index:02d}", document(permutations[index:index + 2])
    cells = [(row, column) for row in range(2) for column in range(2)]
    blocks = []
    for blocked in cells:
        free = [cell for cell in cells if cell != blocked]
        for chosen in itertools.permutations(free):
            rows = [["#"] * 2 for _ in range(2)]
            for value, (row, column) in zip("123", chosen):
                rows[row][column] = value
            blocks.append(["".join(row) for row in rows])
    for index in range(0, len(blocks), 4):
        yield f"square{index:02d}", document(blocks[index:index + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4   4 \n#...\n.2#.\n..#3\n1..#\n",
    "\n\n1\n\n4 4\n\n#...\n.2#.\n..#3\n1..#\n\n",
    "1\n4 4\n#... \n.2#.\n..#3\n1..#\n",
])
suite.add_many("11_state", [
    document([["#...", ".2#.", "..#3", "1..#"], ["#...", ".2#.", "..#3", "1..#"]]),
    document([["#...", ".2#.", "..#3", "1..#"], ["123", "...", "..."], ["#...", ".2#.", "..#3", "1..#"]]),
    document([["123", "...", "..."], ["#...", ".2#.", "..#3", "1..#"]]),
])
suite.add_many("12_numeric", [
    document([open_grid(200, 200, [(0, 0), (0, 199), (199, 199)])]),
    document([enclosed_snake(200, 200, 0)]),
    document([open_grid(2, 200, [(0, 0), (0, 199), (1, 199)])]),
])
suite.add("13_long_run", "ten_snake_cases", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "crlf", "1\r\n4 4\r\n#...\r\n.2#.\r\n..#3\r\n1..#\r\n")
suite.add("15_envelope", "tabs", "1\n4\t4\n#...\n.2#.\n..#3\n1..#\n")
suite.add("15_envelope", "no_final_newline", "1\n4 4\n#...\n.2#.\n..#3\n1..#", raw=True)
suite.skip("16_recursion", "the shortest paths come from an iterative BFS queue, never recursion")
suite.add("17_memory", "largest_allocation", document([open_grid(200, 200, [(199, 0), (100, 199), (0, 199)])]))
suite.skip("18_precision", "all distances are small integers, exact in 32-bit arithmetic")
suite.skip("19_collision", "the solver hashes nothing; arrays are indexed by cell position")
suite.add("20_heuristic_trap", "outside_beats_centroid", document([pocket_grid(), trap_grid()]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
