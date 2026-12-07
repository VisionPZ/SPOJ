#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    tools = ancestor / "skills" / "spoj" / "tools"
    if (tools / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tools))
        break
from spoj_hardcases import Suite

DIRECTION_ROWS = (-1, 0, 0, 1)
DIRECTION_COLUMNS = (0, -1, 1, 0)
MAX_INPUT_BYTES = 11604
MAX_OUTPUT_BYTES = 400
GEOMETRY_CACHE = {}


def geometry_for(rows, columns):
    key = (rows, columns)
    cached = GEOMETRY_CACHE.get(key)
    if cached is not None:
        return cached
    total = rows * columns
    adjacent = [[-1, -1, -1, -1] for _ in range(total)]
    rays = [[() for _ in range(4)] for _ in range(total)]
    for cell in range(total):
        row = cell // columns
        column = cell % columns
        for direction in range(4):
            row_step = DIRECTION_ROWS[direction]
            column_step = DIRECTION_COLUMNS[direction]
            next_row = row + row_step
            next_column = column + column_step
            if 0 <= next_row < rows and 0 <= next_column < columns:
                adjacent[cell][direction] = next_row * columns + next_column
            collected = []
            scan_row = row + 2 * row_step
            scan_column = column + 2 * column_step
            while 0 <= scan_row < rows and 0 <= scan_column < columns:
                collected.append(scan_row * columns + scan_column)
                scan_row += row_step
                scan_column += column_step
            rays[cell][direction] = tuple(collected)
    offsets = tuple(DIRECTION_ROWS[direction] * columns + DIRECTION_COLUMNS[direction]
                    for direction in range(4))
    prepared = (adjacent, rays, offsets)
    GEOMETRY_CACHE[key] = prepared
    return prepared


def cascade_state(state, cell, direction, geometry):
    adjacent, rays, offsets = geometry
    neighbor = adjacent[cell][direction]
    if neighbor < 0 or neighbor in state:
        return None
    ordered = [ball for ball in rays[cell][direction] if ball in state]
    if not ordered:
        return None
    offset = offsets[direction]
    next_state = set(state)
    next_state.discard(cell)
    for ball in ordered:
        next_state.discard(ball)
    next_state.add(ordered[0] - offset)
    for index in range(len(ordered) - 1):
        if ordered[index + 1] - ordered[index] > 1:
            next_state.add(ordered[index + 1] - offset)
        else:
            next_state.add(ordered[index])
    return frozenset(next_state)


def solvable(rows, columns, balls):
    if len(balls) == 0:
        return False
    if len(balls) == 1:
        return True
    geometry = geometry_for(rows, columns)
    start = frozenset(balls)
    frontier = deque([start])
    discovered = {start}
    while frontier:
        state = frontier.popleft()
        for cell in state:
            for direction in range(4):
                next_state = cascade_state(state, cell, direction, geometry)
                if next_state is None:
                    continue
                if len(next_state) == 1:
                    return True
                if next_state not in discovered:
                    discovered.add(next_state)
                    frontier.append(next_state)
    return False


def reference_fling(rows, columns, balls, cell, direction):
    row_step = DIRECTION_ROWS[direction]
    column_step = DIRECTION_COLUMNS[direction]
    row = cell // columns
    column = cell % columns
    neighbor_row = row + row_step
    neighbor_column = column + column_step
    if not (0 <= neighbor_row < rows and 0 <= neighbor_column < columns):
        return None
    if neighbor_row * columns + neighbor_column in balls:
        return None
    ray = []
    scan_row = row + 2 * row_step
    scan_column = column + 2 * column_step
    while 0 <= scan_row < rows and 0 <= scan_column < columns:
        if scan_row * columns + scan_column in balls:
            ray.append(scan_row * columns + scan_column)
        scan_row += row_step
        scan_column += column_step
    if not ray:
        return None
    shift = row_step * columns + column_step
    result = set(balls)
    result.discard(cell)
    for ball in ray:
        result.discard(ball)
        result.add(ball - shift)
    return frozenset(result)


def reference_solvable(rows, columns, balls):
    if len(balls) == 0:
        return False
    if len(balls) == 1:
        return True
    start = frozenset(balls)
    frontier = deque([start])
    discovered = {start}
    while frontier:
        state = frontier.popleft()
        for cell in state:
            for direction in range(4):
                next_state = reference_fling(rows, columns, state, cell, direction)
                if next_state is None:
                    continue
                if len(next_state) == 1:
                    return True
                if next_state not in discovered:
                    discovered.add(next_state)
                    frontier.append(next_state)
    return False


def parse_cases(text):
    tokens = text.split()
    position = 0
    case_total = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_total):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        position += 2
        balls = []
        for row in range(rows):
            line = tokens[position]
            position += 1
            for column, symbol in enumerate(line):
                if symbol == "B":
                    balls.append(row * columns + column)
        cases.append((rows, columns, balls))
    return cases


def oracle(text):
    answers = []
    for rows, columns, balls in parse_cases(text):
        answers.append("Yes" if solvable(rows, columns, balls) else "No")
    return "\n".join(answers) + "\n"


def board_lines(rows, columns, balls):
    grid = [["." for _ in range(columns)] for _ in range(rows)]
    for cell in balls:
        grid[cell // columns][cell % columns] = "B"
    return ["".join(line) for line in grid]


def block(cases):
    lines = [str(len(cases))]
    for rows, columns, balls in cases:
        lines.append(f"{rows} {columns}")
        lines.extend(board_lines(rows, columns, balls))
    return "\n".join(lines) + "\n"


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
assert oracle("1\n1 3\nBB.\n") == "No\n"
assert oracle("1\n1 4\nBB..\n") == "No\n"
assert oracle("1\n1 5\nBBB.B\n") == "Yes\n"
assert oracle("1\n2 2\nB.\n.B\n") == "No\n"
assert oracle("1\n3 3\nB.B\n...\nB.B\n") == "Yes\n"

for check_rows, check_columns in ((1, 1), (1, 2), (2, 2), (1, 3), (2, 3), (1, 4), (3, 3)):
    total_cells = check_rows * check_columns
    for mask in range(1 << total_cells):
        check_balls = [cell for cell in range(total_cells) if mask >> cell & 1]
        assert solvable(check_rows, check_columns, check_balls) == \
            reference_solvable(check_rows, check_columns, check_balls)

def random_block(rng, count):
    cases = []
    for _ in range(count):
        rows = rng.randint(1, 7)
        columns = rng.randint(1, 7)
        ball_limit = min(rows * columns, 6)
        ball_total = rng.randint(0, ball_limit)
        positions = rng.sample(range(rows * columns), ball_total)
        cases.append((rows, columns, sorted(positions)))
    return block(cases)


def exhaustive_blocks():
    for rows, columns in ((1, 1), (1, 2), (2, 2), (1, 3), (3, 3), (2, 3),
                          (1, 4), (2, 4), (1, 10), (2, 5)):
        total_cells = rows * columns
        boards = []
        for mask in range(1 << total_cells):
            boards.append((rows, columns, [cell for cell in range(total_cells)
                                           if mask >> cell & 1]))
        for start in range(0, len(boards), 100):
            yield f"{rows}x{columns}_{start // 100:02d}", block(boards[start:start + 100])


def max_input_block():
    rng = random.Random(8081)
    cases = []
    for _ in range(100):
        cases.append((10, 10, sorted(rng.sample(range(100), 10))))
    return block(cases)


def alternate_block():
    cases = []
    for _ in range(25):
        cases.append((5, 5, [12, 21, 24]))
        cases.append((5, 5, [0, 1, 24]))
    return block(cases)


def mixed_block():
    shapes = [
        (1, 1, [0]),
        (10, 10, [0, 9, 90, 99]),
        (1, 10, [0, 2, 4]),
        (10, 1, [0, 2, 4]),
        (3, 3, [0, 4, 8]),
        (2, 2, []),
        (7, 3, [1, 5, 11]),
        (4, 6, [2, 9, 14, 23]),
    ]
    cases = []
    for _ in range(10):
        cases.extend(shapes)
    return block(cases)


def numeric_block():
    full_board = list(range(100))
    cases = []
    for _ in range(50):
        cases.append((10, 10, full_board))
        cases.append((10, 10, full_board[:-1]))
    return block(cases)


def numeric_rows_block():
    cases = []
    for _ in range(50):
        cases.append((1, 10, list(range(10))))
        cases.append((10, 1, list(range(10))))
    return block(cases)


def long_run_block():
    board = (6, 6, [0, 8, 15, 22, 29, 35])
    return block([board] * 100)


def extreme_block():
    cases = []
    for shift in range(100):
        balls = []
        for row in range(5):
            first_column = (row + shift) % 10
            second_column = (first_column + 5) % 10
            balls.append(row * 10 + first_column)
            balls.append(row * 10 + second_column)
        cases.append((10, 10, sorted(balls)))
    return block(cases)


def recursion_block():
    cases = [
        (1, 10, [0, 2, 4, 6, 8]),
        (10, 1, [0, 2, 4, 6, 8]),
        (10, 10, [0, 2, 4, 60, 62, 64]),
        (10, 10, [0, 11, 22, 33, 44]),
        (10, 10, [4, 5, 6, 14, 24, 34]),
    ]
    return block(cases)


def memory_block():
    board = (10, 10, [row * 10 + column for row in range(5) for column in range(10)])
    return block([board] * 100)


def collision_block():
    cases = []
    for row in range(10):
        for shift in range(10):
            cases.append((10, 10, [row * 10 + (shift + column) % 10 for column in range(10)]))
    return block(cases[:100])


def failing_move_exists(rows, columns, balls):
    geometry = geometry_for(rows, columns)
    state = frozenset(balls)
    for cell in state:
        for direction in range(4):
            next_state = cascade_state(state, cell, direction, geometry)
            if next_state is None:
                continue
            if not solvable(rows, columns, next_state):
                return True
    return False


def heuristic_trap_block():
    rng = random.Random(20261207)
    traps = []
    attempts = 0
    while len(traps) < 8 and attempts < 4000:
        attempts += 1
        rows = rng.choice((3, 4, 4, 5))
        columns = rng.choice((3, 4, 5))
        ball_total = rng.randint(3, min(6, rows * columns))
        balls = sorted(rng.sample(range(rows * columns), ball_total))
        if not solvable(rows, columns, balls):
            continue
        if failing_move_exists(rows, columns, balls):
            traps.append((rows, columns, balls))
    return block(traps)


suite = Suite("FLING1", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_TEXT)

suite.add("02_tiny", "degenerate", block([
    (1, 1, []),
    (1, 1, [0]),
    (1, 2, [0]),
    (1, 2, [0, 1]),
    (2, 1, [0]),
    (2, 1, [0, 1]),
    (2, 2, []),
    (2, 2, [0]),
    (2, 2, [0, 3]),
    (2, 2, [0, 1]),
    (1, 3, [0, 2]),
    (3, 1, [0, 2]),
    (1, 3, [0, 1, 2]),
    (2, 3, []),
    (3, 2, [0, 5]),
]))

suite.add("03_boundary", "edges", block([
    (1, 10, [0, 9]),
    (10, 1, [0, 9]),
    (1, 10, [0, 1]),
    (10, 1, [0, 1]),
    (1, 10, [0, 1, 9]),
    (10, 1, [0, 8, 9]),
    (10, 10, [0]),
    (10, 10, [99]),
    (10, 10, [9]),
    (10, 10, [90]),
    (10, 10, [0, 9]),
    (10, 10, [0, 90]),
    (10, 10, [0, 99]),
    (10, 10, [9, 90]),
    (10, 10, [0, 9, 90, 99]),
    (1, 10, [0, 2, 9]),
    (10, 1, [0, 2, 9]),
]))

suite.add("04_structured", "lines", block([
    (1, 10, list(range(10))),
    (1, 10, list(range(0, 10, 2))),
    (10, 1, list(range(10))),
    (10, 1, list(range(0, 10, 2))),
    (10, 10, [index * 11 for index in range(10)]),
    (10, 10, [index * 9 for index in range(4)]),
    (10, 10, [row * 10 + column for row in range(3) for column in range(3)]),
    (10, 10, [0, 1, 10, 11]),
    (10, 10, [row * 10 for row in range(0, 10, 2)] + [row * 10 + 9 for row in range(0, 10, 2)]),
    (10, 10, list(range(0, 10, 2)) + [90 + column for column in range(0, 10, 2)]),
    (10, 10, [row * 10 + (9 - row) for row in range(10)]),
    (10, 10, [row * 10 + row // 2 for row in range(5)]),
]))

suite.add("05_adversarial", "empty", block([
    (1, 1, []),
    (2, 2, []),
    (3, 3, []),
    (4, 7, []),
    (1, 10, []),
    (10, 1, []),
    (10, 10, []),
]))
suite.add("05_adversarial", "chains", block([
    (1, 10, [0, 2, 3, 5, 6, 7]),
    (10, 1, [0, 2, 3, 5, 6, 7]),
    (1, 10, [0, 2, 4, 6, 8]),
    (10, 1, [0, 2, 4, 6, 8]),
    (1, 10, [1, 4, 5, 8]),
    (10, 10, [row * 11 for row in range(0, 10, 2)]),
    (10, 10, [row * 10 + row for row in range(10)]),
    (10, 10, [0, 1, 2, 10, 11, 12, 20, 21, 22]),
]))
suite.add("05_adversarial", "dense", block([
    (10, 10, [10, 32, 35, 40, 52, 58, 70, 83, 84, 90]),
    (10, 10, [3, 17, 21, 39, 44, 50, 66, 72, 88, 95]),
    (10, 10, [0, 14, 28, 32, 46, 51, 69, 73, 87, 95]),
    (10, 10, [9, 15, 20, 37, 43, 58, 62, 76, 81, 94]),
    (10, 10, [1, 13, 25, 37, 49, 50, 62, 74, 86, 98]),
]))

suite.random_cases(lambda rng, count: random_block(rng, count), seeds=32, per_seed=100)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", max_input_block())
suite.add("09_max_output", "answers", block([(1, 1, [0])] * 100))
suite.add("10_format", "crlf", "2\r\n1 1\r\nB\r\n1 1\r\n.\r\n")
suite.add("10_format", "spacing", "3\n1   1\nB\n\n1  3\nB.B\n\n2 2\nB.\n.B\n")
suite.add("10_format", "tabs", "2\n\t1\t1\n\tB\n\t2\t2\n\tB.\n\t.B\n")
suite.add("11_state", "repeat", block([(5, 5, [12, 21, 24])] * 30))
suite.add("11_state", "alternate", alternate_block())
suite.add("11_state", "mixed", mixed_block())
suite.add("12_numeric", "full", numeric_block())
suite.add("12_numeric", "rows", numeric_rows_block())
suite.add("13_long_run", "repeat", long_run_block())
suite.add("14_extreme", "combined", extreme_block())
suite.add("15_envelope", "no_newline", "4\n1 1\nB\n1 1\n.\n1 3\nB.B\n2 2\nB.\n.B", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n01 03\nB.B\n001 001\nB\n")
suite.add("15_envelope", "trailing", "2\n1 2\nB.   \n1 2\n.B   \n")
suite.add("16_recursion", "chain", recursion_block())
suite.add("17_memory", "wide", memory_block())
suite.skip("18_precision", "The statement prints only Yes or No tokens, so rounding, decimals and precision never occur.")
suite.add("19_collision", "clustered", collision_block())
suite.add("20_heuristic_trap", "greedy", heuristic_trap_block())

report = suite.write()
print(f"{report['case_count']} cases, {report['unique_inputs']} unique, "
      f"{report['total_input_bytes']} input bytes, {report['total_output_bytes']} output bytes")
