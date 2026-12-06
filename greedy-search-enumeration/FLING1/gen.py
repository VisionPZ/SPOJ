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

DIRECTIONS = ((-1, 0), (0, -1), (0, 1), (1, 0))


def parse_cases(text):
    tokens = text.split()
    index = 0
    case_count = int(tokens[index])
    index += 1
    cases = []
    for _ in range(case_count):
        rows = int(tokens[index])
        columns = int(tokens[index + 1])
        index += 2
        lines = []
        for _ in range(rows):
            lines.append(tokens[index])
            index += 1
        cases.append((rows, columns, lines))
    return cases


def ball_cells(rows, columns, lines):
    cells = set()
    for row in range(rows):
        for column in range(columns):
            if lines[row][column] == "B":
                cells.add((row, column))
    return frozenset(cells)


def fling(rows, columns, balls, cell, direction):
    row_step, column_step = direction
    row, column = cell
    neighbor_row = row + row_step
    neighbor_column = column + column_step
    if not (0 <= neighbor_row < rows and 0 <= neighbor_column < columns):
        return None
    if (neighbor_row, neighbor_column) in balls:
        return None
    ray = []
    scan_row = row + 2 * row_step
    scan_column = column + 2 * column_step
    while 0 <= scan_row < rows and 0 <= scan_column < columns:
        if (scan_row, scan_column) in balls:
            ray.append((scan_row, scan_column))
        scan_row += row_step
        scan_column += column_step
    if not ray:
        return None
    result = set(balls)
    result.discard(cell)
    for ball_row, ball_column in ray:
        result.discard((ball_row, ball_column))
        result.add((ball_row - row_step, ball_column - column_step))
    return frozenset(result)


def solvable(rows, columns, balls):
    if len(balls) == 1:
        return True
    if not balls:
        return False
    start = frozenset(balls)
    queue = deque([start])
    seen = {start}
    while queue:
        state = queue.popleft()
        for cell in state:
            for direction in DIRECTIONS:
                neighbor_state = fling(rows, columns, state, cell, direction)
                if neighbor_state is None:
                    continue
                if len(neighbor_state) == 1:
                    return True
                if neighbor_state not in seen:
                    seen.add(neighbor_state)
                    queue.append(neighbor_state)
    return False


def oracle(text):
    answers = []
    for rows, columns, lines in parse_cases(text):
        balls = ball_cells(rows, columns, lines)
        answers.append("Yes" if solvable(rows, columns, balls) else "No")
    return "\n".join(answers) + "\n"


def board_lines(rows, columns, balls):
    grid = [["." for _ in range(columns)] for _ in range(rows)]
    for row, column in balls:
        grid[row][column] = "B"
    return ["".join(line) for line in grid]


def block(cases):
    lines = [str(len(cases))]
    for rows, columns, balls in cases:
        lines.append(f"{rows} {columns}")
        lines.extend(board_lines(rows, columns, balls))
    return "\n".join(lines) + "\n"


def exhaustive_blocks():
    for rows, columns in [(1, 1), (1, 2), (2, 2), (1, 3), (3, 3), (2, 3),
                          (1, 4), (2, 4), (1, 10), (2, 5)]:
        cells = [(row, column) for row in range(rows) for column in range(columns)]
        boards = []
        for mask in range(1 << len(cells)):
            balls = [cells[index] for index in range(len(cells)) if mask >> index & 1]
            boards.append((rows, columns, balls))
        for start in range(0, len(boards), 100):
            chunk = boards[start:start + 100]
            yield f"{rows}x{columns}_{start // 100:02d}", block(chunk)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        rows = rng.randint(1, 7)
        columns = rng.randint(1, 7)
        cells = rows * columns
        ball_count = rng.randint(0, min(cells, 6))
        positions = rng.sample(range(cells), ball_count)
        balls = [(position // columns, position % columns) for position in positions]
        cases.append((rows, columns, balls))
    return block(cases)


def max_input_block():
    rng = random.Random(8081)
    cases = []
    for _ in range(100):
        cells = [(row, column) for row in range(10) for column in range(10)]
        balls = rng.sample(cells, 10)
        cases.append((10, 10, balls))
    return block(cases)


def alternate_block():
    yes_board = (5, 5, [(2, 2), (4, 1), (4, 4)])
    no_board = (5, 5, [(0, 0), (0, 1), (4, 4)])
    cases = []
    for _ in range(25):
        cases.append(yes_board)
        cases.append(no_board)
    return block(cases)


def mixed_block():
    cases = []
    shapes = [
        (1, 1, [(0, 0)]),
        (10, 10, [(0, 0), (0, 9), (9, 0), (9, 9)]),
        (1, 10, [(0, 0), (0, 2), (0, 4)]),
        (10, 1, [(0, 0), (2, 0), (4, 0)]),
        (3, 3, [(0, 0), (1, 1), (2, 2)]),
        (2, 2, []),
    ]
    for _ in range(10):
        cases.extend(shapes)
    return block(cases)


def numeric_block():
    cases = []
    full = [(row, column) for row in range(10) for column in range(10)]
    for _ in range(50):
        cases.append((10, 10, full))
        cases.append((10, 10, full[:-1]))
    return block(cases)


def numeric_rows_block():
    cases = []
    for _ in range(50):
        cases.append((1, 10, [(0, column) for column in range(10)]))
        cases.append((10, 1, [(row, 0) for row in range(10)]))
    return block(cases)


SAMPLE_TEXT = """4
5 5
.....
.....
..B..
.....
.B..B
5 4
....
B...
B...
....
B...
3 4
BB..
....
.B..
1 1
B
"""
SAMPLE_OUT = "Yes\nYes\nNo\nYes\n"

assert oracle(SAMPLE_TEXT) == SAMPLE_OUT
assert oracle("1\n1 1\nB\n") == "Yes\n"
assert oracle("1\n1 1\n.\n") == "No\n"
assert oracle("1\n1 3\nB.B\n") == "Yes\n"
assert oracle("1\n1 4\nBB..\n") == "No\n"
assert oracle("1\n2 2\nB.\n.B\n") == "No\n"

suite = Suite("FLING1", oracle, ROOT)
suite.sample(SAMPLE_TEXT)
suite.add("02_tiny", "edges", block([
    (1, 1, []),
    (1, 1, [(0, 0)]),
    (1, 2, [(0, 0)]),
    (1, 2, [(0, 0), (0, 1)]),
    (2, 2, [(0, 0)]),
    (2, 2, [(0, 0), (1, 1)]),
    (1, 3, [(0, 0), (0, 2)]),
    (2, 1, [(0, 0), (1, 0)]),
    (3, 1, [(0, 0), (2, 0)]),
    (2, 2, []),
    (1, 3, []),
    (2, 3, []),
]))
suite.add("03_boundary", "extreme", block([
    (1, 10, [(0, 0), (0, 9)]),
    (10, 1, [(0, 0), (9, 0)]),
    (1, 10, [(0, 0), (0, 1)]),
    (10, 1, [(0, 0), (1, 0)]),
    (10, 10, [(0, 0)]),
    (10, 10, [(9, 9)]),
    (10, 10, [(0, 9)]),
    (10, 10, [(0, 0), (9, 9)]),
    (10, 10, [(0, 0), (0, 9)]),
    (10, 10, [(0, 0), (9, 0)]),
    (1, 10, [(0, 0), (0, 2), (0, 9)]),
    (10, 1, [(0, 0), (2, 0), (9, 0)]),
]))
suite.add("04_structured", "lines", block([
    (1, 10, [(0, column) for column in range(10)]),
    (1, 10, [(0, column) for column in range(0, 10, 2)]),
    (10, 1, [(row, 0) for row in range(10)]),
    (10, 1, [(row, 0) for row in range(0, 10, 2)]),
    (10, 10, [(index, index) for index in range(10)]),
    (10, 10, [(index, 9 - index) for index in range(10)]),
    (10, 10, [(row, column) for row in range(3) for column in range(3)]),
    (10, 10, [(0, 0), (0, 1), (1, 0), (1, 1)]),
    (10, 10, [(row, 0) for row in range(0, 10, 2)] + [(row, 9) for row in range(0, 10, 2)]),
    (10, 10, [(0, column) for column in range(0, 10, 2)] + [(9, column) for column in range(0, 10, 2)]),
]))
suite.add("05_adversarial", "empty", block([
    (1, 1, []),
    (2, 2, []),
    (3, 3, []),
    (1, 10, []),
    (10, 1, []),
    (10, 10, []),
]))
suite.add("05_adversarial", "chains", block([
    (1, 10, [(0, 0), (0, 2), (0, 3), (0, 5), (0, 6), (0, 7)]),
    (10, 1, [(0, 0), (2, 0), (3, 0), (5, 0), (6, 0), (7, 0)]),
    (1, 10, [(0, 0), (0, 2), (0, 4), (0, 6), (0, 8)]),
    (10, 1, [(0, 0), (2, 0), (4, 0), (6, 0), (8, 0)]),
    (1, 10, [(0, 1), (0, 4), (0, 5), (0, 8)]),
    (10, 10, [(row, row) for row in range(0, 10, 2)]),
    (10, 10, [(0, column) for column in range(0, 10, 2)] + [(9, column) for column in range(1, 10, 2)]),
]))
suite.add("05_adversarial", "dense", block([
    (10, 10, [(1, 0), (3, 2), (3, 5), (4, 0), (5, 2), (5, 8), (7, 0), (8, 3), (8, 4), (9, 0)]),
    (10, 10, [(0, 3), (1, 7), (2, 1), (3, 9), (4, 4), (5, 0), (6, 6), (7, 2), (8, 8), (9, 5)]),
    (10, 10, [(0, 0), (1, 4), (2, 8), (3, 2), (4, 6), (5, 1), (6, 9), (7, 3), (8, 7), (9, 5)]),
    (10, 10, [(0, 9), (1, 5), (2, 0), (3, 7), (4, 3), (5, 8), (6, 2), (7, 6), (8, 1), (9, 4)]),
    (10, 10, [(0, 1), (1, 3), (2, 5), (3, 7), (4, 9), (5, 0), (6, 2), (7, 4), (8, 6), (9, 8)]),
    (10, 10, [(0, 8), (1, 6), (2, 4), (3, 2), (4, 0), (5, 9), (6, 7), (7, 5), (8, 3), (9, 1)]),
]))
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", max_input_block())
suite.add("09_max_output", "answers", block([(1, 1, [(0, 0)])] * 100))
suite.add("10_format", "crlf", "2\r\n1 1\r\nB\r\n1 1\r\n.\r\n")
suite.add("10_format", "spacing", "3\n1   1\nB\n\n1  3\nB.B\n\n2 2\nB.\n.B\n")
suite.add("11_state", "repeat", block([(5, 5, [(2, 2), (4, 1), (4, 4)])] * 30))
suite.add("11_state", "alternate", alternate_block())
suite.add("11_state", "mixed", mixed_block())
suite.add("12_numeric", "full", numeric_block())
suite.add("12_numeric", "rows", numeric_rows_block())

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
