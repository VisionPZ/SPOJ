#!/usr/bin/env python3
import heapq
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

MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))
WALL = '#'
MAX_DOTS = 100


def oracle_case(height, width, rows):
    cell_of = {}
    player = None
    exit_cell = None
    boxes = []
    buttons = []
    for row in range(height):
        for column in range(width):
            character = rows[row][column]
            if character != WALL:
                index = len(cell_of)
                cell_of[(row, column)] = index
                if character == 'S':
                    player = index
                elif character == 'E':
                    exit_cell = index
                elif character == 'X':
                    boxes.append(index)
                elif character == 'B':
                    buttons.append(index)
    if len(buttons) > len(boxes):
        return None
    cell_count = len(cell_of)
    neighbor = [[-1] * 4 for _ in range(cell_count)]
    for (row, column), index in cell_of.items():
        for direction, (row_step, column_step) in enumerate(MOVES):
            neighbor[index][direction] = cell_of.get(
                (row + row_step, column + column_step), -1)

    def player_distances(start, box_set):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for direction in range(4):
                nxt = neighbor[current][direction]
                if nxt < 0 or nxt in box_set or nxt in distance:
                    continue
                distance[nxt] = distance[current] + 1
                queue.append(nxt)
        return distance

    button_set = set(buttons)
    start_state = (tuple(sorted(boxes)), player)
    best = {start_state: 0}
    heap = [(0, start_state)]
    answer = None
    while heap:
        cost, (box_tuple, position) = heapq.heappop(heap)
        if cost > best[(box_tuple, position)]:
            continue
        box_set = set(box_tuple)
        reachable = player_distances(position, box_set)
        if button_set <= box_set and exit_cell in reachable:
            candidate = cost + reachable[exit_cell]
            if answer is None or candidate < answer:
                answer = candidate
        for box in box_tuple:
            for direction in range(4):
                behind = neighbor[box][direction ^ 1]
                beyond = neighbor[box][direction]
                if behind < 0 or beyond < 0:
                    continue
                if behind not in reachable or beyond in box_set:
                    continue
                new_boxes = tuple(sorted((box_set - {box}) | {beyond}))
                new_state = (new_boxes, box)
                new_cost = cost + reachable[behind] + 1
                if new_state not in best or new_cost < best[new_state]:
                    best[new_state] = new_cost
                    heapq.heappush(heap, (new_cost, new_state))
    return answer


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        height = int(tokens[cursor]); width = int(tokens[cursor + 1]); cursor += 2
        rows = tokens[cursor:cursor + height]; cursor += height
        answer = oracle_case(height, width, rows)
        answers.append('impossible' if answer is None else str(answer))
    return '\n'.join(answers) + '\n'


def render(height, width, exit_cell, player, boxes, buttons, dots):
    special = {exit_cell, player} | set(boxes) | set(buttons)
    grid = [[WALL] * width for _ in range(height)]
    grid[exit_cell[0]][exit_cell[1]] = 'E'
    grid[player[0]][player[1]] = 'S'
    for box in boxes:
        grid[box[0]][box[1]] = 'X'
    for button in buttons:
        grid[button[0]][button[1]] = 'B'
    for dot in dots:
        if dot in special:
            continue
        grid[dot[0]][dot[1]] = '.'
    return [''.join(row) for row in grid]


def case_text(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows) + "\n"


def one_case(rows):
    return "1\n" + case_text(rows)


def batch_text(cases):
    return str(len(cases)) + "\n" + "".join(cases)


def edge_cells(height, width):
    cells = []
    for column in range(1, width - 1):
        cells.append((0, column))
        cells.append((height - 1, column))
    for row in range(1, height - 1):
        cells.append((row, 0))
        cells.append((row, width - 1))
    return cells


def random_maze(rng, height, width):
    exit_cell = rng.choice(edge_cells(height, width))
    interior = [(row, column) for row in range(1, height - 1)
                for column in range(1, width - 1)]
    rng.shuffle(interior)
    player = interior[0]
    cursor = 1
    box_count = rng.randint(0, min(2, len(interior) - cursor))
    boxes = interior[cursor:cursor + box_count]; cursor += box_count
    button_count = rng.randint(0, min(2, len(interior) - cursor))
    buttons = interior[cursor:cursor + button_count]; cursor += button_count
    dot_count = rng.randint(0, min(MAX_DOTS, len(interior) - cursor))
    dots = interior[cursor:cursor + dot_count]
    return render(height, width, exit_cell, player, boxes, buttons, dots)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        height = rng.randint(3, 7)
        width = rng.randint(3, 7)
        cases.append(case_text(random_maze(rng, height, width)))
    return batch_text(cases)


def large_maze(rng, boxed):
    height = width = 50
    exit_cell = (0, rng.randint(1, width - 2))
    start = (rng.randint(8, height - 9), rng.randint(8, width - 9))
    carved = set()
    row, column = start
    while row != exit_cell[0]:
        carved.add((row, column))
        row += -1 if row > exit_cell[0] else 1
    while column != exit_cell[1]:
        carved.add((row, column))
        column += -1 if column > exit_cell[1] else 1
    carved.add((row, column))
    pocket = [(start[0] + row_step, start[1] + column_step)
              for row_step in range(-2, 3) for column_step in range(-2, 3)]
    pocket = [cell for cell in pocket
              if cell != start and 1 <= cell[0] < height - 1 and 1 <= cell[1] < width - 1]
    boxes = []
    buttons = []
    if boxed:
        boxes = [pocket[0]]
        buttons = [pocket[1]]
        carved.update(pocket[2:14])
    carved = {cell for cell in carved
              if cell != start and cell != exit_cell
              and cell not in boxes and cell not in buttons}
    return render(height, width, exit_cell, start, boxes, buttons, sorted(carved))


def dense_maze(rng, dot_count=100):
    height = width = 50
    exit_cell = (0, rng.randint(1, width - 2))
    top = rng.randint(6, 20)
    left = rng.randint(6, 20)
    blob = [(row, column) for row in range(top, top + 9)
            for column in range(left, left + 12)]
    rng.shuffle(blob)
    player = blob[0]
    boxes = blob[1:3]
    buttons = blob[3:5]
    remaining = [cell for cell in blob[5:] if cell != player]
    dots = remaining[:dot_count]
    carved = set(dots) | {player} | set(boxes) | set(buttons)
    connector = min(carved, key=lambda cell: abs(cell[0] - exit_cell[0]) + abs(cell[1] - exit_cell[1]))
    row, column = connector
    while row != exit_cell[0]:
        carved.add((row, column))
        row += -1 if row > exit_cell[0] else 1
    while column != exit_cell[1]:
        carved.add((row, column))
        column += -1 if column > exit_cell[1] else 1
    carved.add((row, column))
    carved = {cell for cell in carved
              if cell != player and cell != exit_cell
              and cell not in boxes and cell not in buttons}
    dots = sorted(carved)[:dot_count]
    return render(height, width, exit_cell, player, boxes, buttons, dots)


def snake_maze(start_offset=0):
    height = width = 50
    path = []
    for row in range(1, height - 1, 2):
        columns = range(1, width - 1) if (row // 2) % 2 == 0 else range(width - 2, 0, -1)
        path.extend((row, column) for column in columns)
        if row + 1 < height - 1:
            path.append((row + 1, path[-1][1]))
    path = path[start_offset:start_offset + MAX_DOTS]
    exit_cell = (0, path[-1][1])
    player = path[0]
    dots = [cell for cell in path[1:] if cell != exit_cell]
    return render(height, width, exit_cell, player, [], [], dots)


SAMPLE = "\n".join([
    "3",
    "7 8",
    "########",
    "#..S...#",
    "#.####.#",
    "#.#.XB.#",
    "#.####.#",
    "#......E",
    "########",
    "7 8",
    "########",
    "#..S...#",
    "#.####.#",
    "#.#.BX.#",
    "#.####.#",
    "#......E",
    "########",
    "4 8",
    "##E#####",
    "#...####",
    "#SX.XBB#",
    "########",
]) + "\n"

assert oracle(SAMPLE) == "impossible\n10\n19\n"
assert oracle("1\n3 3\n###\n#S#\n#E#\n") == "1\n"
assert oracle("1\n3 3\n###\n#S#\n##E\n") == "impossible\n"

EXHAUSTIVE_ALPHABET = ('.', 'S', 'X', 'B', '#')


def exhaustive_blocks():
    exits = [(0, 1), (0, 2), (2, 1), (2, 2), (1, 0), (1, 3)]
    mazes = []
    for first in EXHAUSTIVE_ALPHABET:
        for second in EXHAUSTIVE_ALPHABET:
            if [first, second].count('S') != 1:
                continue
            for exit_cell in exits:
                grid = [[WALL] * 4 for _ in range(3)]
                grid[exit_cell[0]][exit_cell[1]] = 'E'
                grid[1][1] = first
                grid[1][2] = second
                mazes.append(case_text([''.join(row) for row in grid]))
    for start in range(0, len(mazes), 24):
        yield f"e{start:03d}", batch_text(mazes[start:start + 24])


rng = random.Random(20261222)

suite = Suite("CURSE", oracle, ROOT, level=2,
              max_input_bytes=120000, max_output_bytes=2000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n3 3\n###\n#S#\n#E#\n",
    "1\n3 3\n###\n#S#\n##E\n",
    "1\n3 3\n#E#\n#S#\n###\n",
    "1\n3 4\n####\n#S.#\n#XBE\n",
    "1\n4 4\n####\n#S.#\n#X.#\n#BE#\n",
])
suite.add_many("03_boundary", [
    one_case(render(50, 50, (0, 25), (25, 25), [], [], [])),
    one_case(render(50, 50, (49, 25), (25, 25), [(24, 24)], [(25, 24)],
                    [(row, column) for row in range(21, 31) for column in range(21, 31)
                     if (row, column) not in {(24, 24), (25, 24), (25, 25)}])),
    one_case(render(3, 50, (0, 25), (1, 25), [], [], [])),
    one_case(render(50, 3, (25, 0), (25, 1), [], [], [])),
    batch_text([case_text(render(3, 3, (0, 1), (1, 1), [], [], []))] * 2),
])
suite.add_many("04_structured", [
    one_case(render(5, 5, (0, 2), (1, 1), [], [], [(1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)])),
    one_case(render(5, 25, (0, 12), (2, 12), [], [], [(2, column) for column in range(1, 24)])),
    one_case(render(25, 5, (12, 0), (12, 2), [], [], [(row, 2) for row in range(1, 24)])),
    one_case(render(9, 9, (4, 0), (4, 4), [], [], [(4, column) for column in range(1, 8)])),
    batch_text([
        case_text(render(6, 6, (0, 3), (3, 3), [(3, 4)], [(3, 5)], [(row, column) for row in range(1, 5) for column in range(1, 5)])),
        case_text(render(6, 6, (0, 3), (3, 3), [(3, 5)], [(3, 4)], [(row, column) for row in range(1, 5) for column in range(1, 5)])),
    ]),
])
suite.add_many("05_adversarial", [
    batch_text([case_text(dense_maze(rng)) for _ in range(3)]),
    one_case(render(50, 50, (0, 25), (25, 25), [(24, 24), (26, 26)], [(24, 26), (26, 24)],
                    [(row, column) for row in range(22, 29) for column in range(22, 29)
                     if (row, column) not in {(24, 24), (26, 26), (24, 26), (26, 24), (25, 25)}])),
    one_case(snake_maze(0)),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "wall_heavy", batch_text(
    [case_text(large_maze(rng, boxed=(index % 5 == 0))) for index in range(48)]))

suite.add("09_max_output", "many_impossible", batch_text(
    ["3 3\n###\n#S#\n##E\n"] * 200))

suite.add_many("10_format", [
    "1\n\n3 3\n###\n#S#\n#E#\n",
    "1\n  3 3  \n###\n#S#\n#E#\n",
    "2\n3 3\n###\n#S#\n#E#\n3 3\n###\n#S#\n##E\n",
    "1\r\n3 4\r\n####\r\n#S.#\r\n##E#\r\n",
    "3\n3 3\n###\n#S#\n#E#\n3 3\n###\n#S#\n#E#\n3 3\n###\n#S#\n#E#\n",
])
suite.add_many("11_state", [
    batch_text([case_text(render(5, 5, (0, 2), (2, 2), [(2, 3)], [(3, 2)],
                               [(row, column) for row in range(1, 4)
                                for column in range(1, 4)]))] * 40),
    batch_text([case_text(dense_maze(rng)) if index % 2 == 0
                else case_text(render(3, 3, (0, 1), (1, 1), [], [], []))
                for index in range(10)]),
])
suite.add_many("12_numeric", [
    one_case(dense_maze(rng)),
    one_case(render(50, 50, (49, 25), (1, 1), [], [], [(row, column) for row in range(1, 11) for column in range(1, 11)])),
    batch_text([case_text(render(3, 3, (0, 1), (1, 1), [], [], []))] * 500),
])
suite.add("13_long_run", "dense_repeat", batch_text(
    [case_text(dense_maze(rng)) for _ in range(3)] + [case_text(snake_maze(3))]))
suite.add("14_extreme", "combined", batch_text(
    [case_text(large_maze(rng, boxed=True)) for _ in range(24)]
    + [case_text(dense_maze(rng))]
    + [case_text(render(3, 3, (0, 1), (1, 1), [], [], []))] * 50))
suite.add("15_envelope", "no_newline", "1\n3 3\n###\n#S#\n#E#", raw=True)
suite.add("15_envelope", "crlf", "1\r\n4 3\r\n###\r\n#S#\r\n#E#\r\n###\r\n", raw=True)
suite.add("15_envelope", "tabs_zeros", "1\n003\t003\n###\n#S#\n#E#\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n3 3   \n###   \n#S# \n#E#\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n1\n\n3 3\n\n###\n#S#\n#E#\n\n", raw=True)
suite.add("16_recursion", "snake_chain", one_case(snake_maze(7)))
suite.add("17_memory", "max_state_space", one_case(dense_maze(rng)))
suite.skip("18_precision", "The answer is an exact integer step count; the statement has no floating-point values.")
suite.skip("19_collision", "The search stores states in a flat index array, not a hash container, so key collisions cannot occur.")
suite.add("20_heuristic_trap", "order_matters", one_case(render(
    7, 9, (0, 4), (3, 1), [(3, 3), (3, 5)], [(3, 6), (1, 3)],
    [(row, column) for row in range(1, 6) for column in range(1, 8)
     if (row, column) not in {(3, 1), (3, 3), (3, 5), (3, 6), (1, 3)}])))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
