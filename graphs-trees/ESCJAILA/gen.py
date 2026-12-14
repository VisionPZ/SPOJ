#!/usr/bin/env python3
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

SAMPLE = (
    "5 8\n"
    "WWWWWWW.\n"
    "WHDC...D\n"
    "W.WW.WCW\n"
    "W.OW..OW\n"
    ".WWWWWWW\n"
    "3 3\n"
    "ODO\n"
    "DHD\n"
    "ODO\n"
    "3 7\n"
    "WWWWWWW\n"
    "DH..OCD\n"
    "WWWWWWW\n"
    "4 1\n"
    "W\n"
    "H\n"
    "O\n"
    "W\n"
    "1 13\n"
    "HOW.DO.COW.DO\n"
    "-1 -1\n"
)

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
CACHE = {}


def escape_steps(grid):
    key = tuple(grid)
    if key in CACHE:
        return CACHE[key]
    rows = len(grid)
    columns = len(grid[0])
    start = (0, 0)
    for row in range(rows):
        for column in range(columns):
            if grid[row][column] == "H":
                start = (row, column)
    answer = -1
    seen = {(start[0], start[1], 0)}
    pending = deque([(start[0], start[1], 0, 0)])
    while pending:
        row, column, doors, steps = pending.popleft()
        if row == 0 or row == rows - 1 or column == 0 or column == columns - 1:
            answer = steps + 1
            break
        for delta_row, delta_column in DIRECTIONS:
            next_row = row + delta_row
            next_column = column + delta_column
            if next_row < 0 or next_row >= rows or next_column < 0 or next_column >= columns:
                continue
            cell = grid[next_row][next_column]
            if cell == "W":
                continue
            if cell == "D" and doors == 0:
                continue
            next_doors = doors
            if cell == "O":
                next_doors = 1
            elif cell == "C":
                next_doors = 0
            state = (next_row, next_column, next_doors)
            if state in seen:
                continue
            seen.add(state)
            pending.append((next_row, next_column, next_doors, steps + 1))
    CACHE[key] = answer
    return answer


def escape_steps_relaxed(grid):
    rows = len(grid)
    columns = len(grid[0])
    infinity = 10 ** 9
    dist = [[[infinity, infinity] for _ in range(columns)] for _ in range(rows)]
    start = (0, 0)
    for row in range(rows):
        for column in range(columns):
            if grid[row][column] == "H":
                start = (row, column)
    dist[start[0]][start[1]][0] = 0
    changed = True
    while changed:
        changed = False
        for row in range(rows):
            for column in range(columns):
                if grid[row][column] == "W":
                    continue
                for doors in range(2):
                    steps = dist[row][column][doors]
                    if steps == infinity:
                        continue
                    for delta_row, delta_column in DIRECTIONS:
                        next_row = row + delta_row
                        next_column = column + delta_column
                        if (next_row < 0 or next_row >= rows
                                or next_column < 0 or next_column >= columns):
                            continue
                        cell = grid[next_row][next_column]
                        if cell == "W":
                            continue
                        if cell == "D" and doors == 0:
                            continue
                        next_doors = doors
                        if cell == "O":
                            next_doors = 1
                        elif cell == "C":
                            next_doors = 0
                        if dist[next_row][next_column][next_doors] > steps + 1:
                            dist[next_row][next_column][next_doors] = steps + 1
                            changed = True
    answer = infinity
    for row in range(rows):
        for column in range(columns):
            if row == 0 or row == rows - 1 or column == 0 or column == columns - 1:
                for doors in range(2):
                    answer = min(answer, dist[row][column][doors] + 1)
    return -1 if answer >= infinity else answer


def random_grid(generator, max_side=100):
    shapes = [(1, 1), (1, 2), (2, 1), (3, 3), (10, 10), (100, 100)]
    shapes = [shape for shape in shapes if shape[0] <= max_side and shape[1] <= max_side]
    if shapes and generator.random() < 0.4:
        rows, columns = generator.choice(shapes)
    else:
        rows = generator.randint(1, max_side)
        columns = generator.randint(1, max_side)
    alphabet = ".WDOC"
    weights = [55, 20, 8, 8, 9]
    grid = ["".join(generator.choices(alphabet, weights=weights, k=columns))
            for _ in range(rows)]
    start_row = generator.randrange(rows)
    start_column = generator.randrange(columns)
    row = list(grid[start_row])
    row[start_column] = "H"
    grid[start_row] = "".join(row)
    return grid


for trial in range(300):
    checker = random.Random(9100 + trial)
    small = random_grid(checker, max_side=6)
    assert escape_steps(small) == escape_steps_relaxed(small), small


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        position += 2
        if rows == -1 and columns == -1:
            break
        grid = tokens[position:position + rows]
        position += rows
        lines.append(str(escape_steps(grid)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "21\n-1\n8\n1\n1\n"


def document(cases):
    text = ""
    for grid in cases:
        text += f"{len(grid)} {len(grid[0])}\n" + "\n".join(grid) + "\n"
    return text + "-1 -1\n"


def open_grid(start_row, start_column, rows=100, columns=100):
    grid = [["." for _ in range(columns)] for _ in range(rows)]
    grid[start_row][start_column] = "H"
    return ["".join(row) for row in grid]


def snake_maze(variant=0):
    rows = 100
    columns = 100
    grid = [["." for _ in range(columns)] for _ in range(rows)]
    for column in range(columns):
        grid[0][column] = "W"
        grid[rows - 1][column] = "W"
    for row in range(rows):
        grid[row][0] = "W"
        grid[row][columns - 1] = "W"
    for row in range(1, rows - 1):
        if row % 2 == 1:
            for column in range(1, columns - 1):
                grid[row][column] = "W"
            gap = 1 if ((row - 1) // 2) % 2 == 0 else columns - 2
            grid[row][gap] = "."
    grid[rows - 2][0] = "."
    grid[1][1] = "H"
    if variant >= 1:
        grid[2][1] = "O"
        grid[2][2] = "D"
    if variant >= 2:
        grid[4][1] = "C"
        grid[4][2] = "O"
    return ["".join(row) for row in grid]


def door_border():
    grid = [["." for _ in range(100)] for _ in range(100)]
    for column in range(100):
        grid[0][column] = "D"
        grid[99][column] = "D"
    for row in range(100):
        grid[row][0] = "D"
        grid[row][99] = "D"
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def all_buttons():
    grid = [["O" for _ in range(100)] for _ in range(100)]
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def alternating_buttons():
    grid = [["O" if (row + column) % 2 == 0 else "C" for column in range(100)]
            for row in range(100)]
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def button_columns():
    grid = [["O" if column % 2 == 0 else "C" for column in range(100)]
            for row in range(100)]
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def checkerboard():
    grid = [["W" if (row + column) % 2 == 1 else "." for column in range(100)]
            for row in range(100)]
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def door_wall():
    grid = [["D" for _ in range(100)] for _ in range(100)]
    grid[50][50] = "H"
    return ["".join(row) for row in grid]


def heuristic_trap():
    rows = 5
    columns = 12
    grid = [["W"] * columns for _ in range(rows)]
    for column in range(1, columns - 1):
        grid[1][column] = "."
        grid[3][column] = "."
    grid[1][1] = "H"
    grid[1][3] = "C"
    grid[1][5] = "D"
    grid[1][11] = "."
    grid[2][1] = "."
    grid[2][4] = "."
    grid[3][2] = "O"
    return ["".join(row) for row in grid]


MAX_INPUT = document([snake_maze(0)] * 300)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([snake_maze(1)] * 300)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ESCJAILA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["H"]]),
    document([["HW"]]),
    document([["H", "W"]]),
    document(["WWW", "WHW", "WWW"]),
    document(["...", ".H.", "..."]),
    document(["ODO", "DHD", "ODO"]),
])
suite.add_many("03_boundary", [
    document([["H" + "." * 99]]),
    document([["H"] + ["."] * 99]),
    document([open_grid(50, 50)]),
    document([door_wall()]),
    document([open_grid(0, 0)]),
    document([open_grid(1, 1, rows=5, columns=5)]),
    document([open_grid(2, 2, rows=5, columns=5)]),
])
suite.add_many("04_structured", [
    document([all_buttons()]),
    document([alternating_buttons()]),
    document([checkerboard()]),
    document([open_grid(99, 0)]),
    document([open_grid(25, 25, rows=50, columns=50), open_grid(25, 25, rows=50, columns=50)]),
])
suite.add_many("05_adversarial", [
    document([snake_maze(0)]),
    document([door_border()]),
    document([button_columns()]),
])
suite.random_cases(lambda generator, count: document(
    [random_grid(generator) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cells = [(row, column) for row in range(3) for column in range(3)
             if (row, column) != (1, 1)]
    block = []
    index = 0
    for mask in range(256):
        grid = [["." for _ in range(3)] for _ in range(3)]
        grid[1][1] = "H"
        for offset, (row, column) in enumerate(cells):
            if mask >> offset & 1:
                grid[row][column] = "W"
        block.append(["".join(row) for row in grid])
        if len(block) == 20:
            yield f"g{index:03d}", document(block)
            index += 1
            block = []
    if block:
        yield f"g{index:03d}", document(block)
    block = []
    index = 0
    for door_row, door_column in cells:
        for open_row, open_column in cells:
            if (door_row, door_column) == (open_row, open_column):
                continue
            grid = [["." for _ in range(3)] for _ in range(3)]
            grid[1][1] = "H"
            grid[door_row][door_column] = "D"
            grid[open_row][open_column] = "O"
            block.append(["".join(row) for row in grid])
            if len(block) == 20:
                yield f"d{index:03d}", document(block)
                index += 1
                block = []
    if block:
        yield f"d{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "snake_repeated", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  13 \nHOW.DO.COW.DO\n-1 -1\n",
    "\n\n3 3\nODO\nDHD\nODO\n\n-1 -1\n\n",
    "1\t13\nHOW.DO.COW.DO\n-1 -1\n",
    "5 8\r\nWWWWWWW.\r\nWHDC...D\r\nW.WW.WCW\r\nW.OW..OW\r\n.WWWWWWW\r\n-1 -1\r\n",
])
suite.add_many("11_state", [
    document([["W.W", "WHO", "W.W"], ["WDW", "WHW", "WDW"]]),
    document([["WDW", "WHW", "WDW"], ["WDW", "WHW", "WDW"]]),
    document([open_grid(10, 10, rows=20, columns=20), open_grid(10, 10, rows=20, columns=20)]),
])
suite.add_many("12_numeric", [
    document([all_buttons(), ["H"]]),
    document([open_grid(0, 99)]),
    document([snake_maze(1)]),
])
suite.add("13_long_run", "open_repeated", document([open_grid(50, 50)] * 100))
suite.add("14_extreme", "snake_buttons_doors", document([snake_maze(2)]))
suite.add("15_envelope", "no_final_newline", "1 13\nHOW.DO.COW.DO\n-1 -1", raw=True)
suite.add("15_envelope", "leading_zeros", "001 013\nHOW.DO.COW.DO\n-1 -1\n")
suite.add("15_envelope", "trailing_spaces", "1 13 \nHOW.DO.COW.DO \n-1 -1 \n")
suite.add("15_envelope", "eof_without_terminator", "3 3\nODO\nDHD\nODO\n")
suite.add("15_envelope", "crlf", "3 3\r\nODO\r\nDHD\r\nODO\r\n-1 -1\r\n")
suite.add("20_heuristic_trap", "close_before_door", document([heuristic_trap()]))
suite.skip("16_recursion", "the search uses an iterative queue, so no recursion depth exists")
suite.skip("17_memory", "the fixed 100x100 grid and 20000-state table are the whole allocation")
suite.skip("18_precision", "every distance is an exact small integer, with no arithmetic beyond +1")
suite.skip("19_collision", "the visited table is indexed directly by cell and door state, with no hashing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
