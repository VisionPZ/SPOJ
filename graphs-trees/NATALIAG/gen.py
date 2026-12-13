#!/usr/bin/env python3
import heapq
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

SAMPLE = "2\n3 3\n$OO\n***\nOO#\n3 3\n$*#\nO*O\nOOO\n"
WALL = "*"
START = "$"
GOAL = "#"
NEIGHBORS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def shortest_steps(grid):
    rows = len(grid)
    cols = len(grid[0])
    start = None
    goal = None
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == START:
                start = (row, col)
            elif grid[row][col] == GOAL:
                goal = (row, col)
    if start is None or goal is None:
        return -1
    distance = [[None] * cols for _ in range(rows)]
    distance[start[0]][start[1]] = 0
    heap = [(0, start[0], start[1])]
    while heap:
        steps, row, col = heapq.heappop(heap)
        if (row, col) == goal:
            return steps
        if steps > distance[row][col]:
            continue
        for row_step, col_step in NEIGHBORS:
            next_row = row + row_step
            next_col = col + col_step
            if next_row < 0 or next_row >= rows or next_col < 0 or next_col >= cols:
                continue
            if grid[next_row][next_col] == WALL:
                continue
            candidate = steps + 1
            known = distance[next_row][next_col]
            if known is None or candidate < known:
                distance[next_row][next_col] = candidate
                heapq.heappush(heap, (candidate, next_row, next_col))
    return -1


def brute_steps(grid):
    rows = len(grid)
    cols = len(grid[0])
    start = None
    goal = None
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == START:
                start = (row, col)
            elif grid[row][col] == GOAL:
                goal = (row, col)
    if start is None or goal is None:
        return -1
    distance = {start: 0}
    pending = deque([start])
    while pending:
        row, col = pending.popleft()
        if (row, col) == goal:
            return distance[(row, col)]
        for row_step, col_step in NEIGHBORS:
            next_row = row + row_step
            next_col = col + col_step
            if not (0 <= next_row < rows and 0 <= next_col < cols):
                continue
            if grid[next_row][next_col] == WALL:
                continue
            if (next_row, next_col) in distance:
                continue
            distance[(next_row, next_col)] = distance[(row, col)] + 1
            pending.append((next_row, next_col))
    return -1


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        assert len(grid) == rows and all(len(row) == cols for row in grid)
        answers.append(str(shortest_steps(grid)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "-1\n6\n"

for trial in range(300):
    generator = random.Random(9100 + trial)
    rows = generator.randint(1, 5)
    cols = generator.randint(2, 5)
    cells = [[generator.choice("O*O*O") for _ in range(cols)] for _ in range(rows)]
    start = (generator.randrange(rows), generator.randrange(cols))
    goal = (generator.randrange(rows), generator.randrange(cols))
    if start == goal:
        continue
    cells[start[0]][start[1]] = START
    cells[goal[0]][goal[1]] = GOAL
    grid = ["".join(row) for row in cells]
    assert shortest_steps(grid) == brute_steps(grid), grid


def document(grids):
    text = f"{len(grids)}\n"
    for grid in grids:
        text += f"{len(grid)} {len(grid[0])}\n" + "\n".join(grid) + "\n"
    return text


def open_grid(rows, cols, start=(0, 0), goal=None):
    if goal is None:
        goal = (rows - 1, cols - 1)
    grid = [["O"] * cols for _ in range(rows)]
    grid[start[0]][start[1]] = START
    grid[goal[0]][goal[1]] = GOAL
    return ["".join(row) for row in grid]


def corridor_grid(rows, cols):
    grid = [[WALL] * cols for _ in range(rows)]
    path = []
    for row in range(rows):
        if row % 2 == 0:
            columns = range(cols) if (row // 2) % 2 == 0 else range(cols - 1, -1, -1)
        else:
            columns = [path[-1][1]]
        for col in columns:
            grid[row][col] = "O"
            path.append((row, col))
    grid[path[0][0]][path[0][1]] = START
    grid[path[-1][0]][path[-1][1]] = GOAL
    return ["".join(row) for row in grid]


def stripe_grid(rows, cols, vertical):
    grid = [["O"] * cols for _ in range(rows)]
    for row in range(rows):
        for col in range(cols):
            blocked = col % 2 == 1 if vertical else row % 2 == 1
            if blocked and (row if vertical else col) != (rows - 1 if vertical else cols - 1):
                grid[row][col] = WALL
    grid[0][0] = START
    grid[0][cols - 1] = GOAL
    return ["".join(row) for row in grid]


def checker_grid(rows, cols):
    grid = [["O" if (row + col) % 2 == 0 else WALL for col in range(cols)]
            for row in range(rows)]
    grid[0][0] = START
    grid[rows - 1][cols - 1] = GOAL
    return ["".join(row) for row in grid]


def sealed_goal_grid(rows, cols):
    center_row = rows // 2
    center_col = cols // 2
    grid = [list(row) for row in open_grid(rows, cols, start=(0, 0),
                                           goal=(center_row, center_col))]
    for row_step, col_step in NEIGHBORS:
        grid[center_row + row_step][center_col + col_step] = WALL
    return ["".join(row) for row in grid]


def random_grid(generator, rows, cols, wall_percent, force_path):
    grid = [[WALL if generator.randrange(100) < wall_percent else "O"
             for _ in range(cols)] for _ in range(rows)]
    start = (generator.randrange(rows), generator.randrange(cols))
    goal = (generator.randrange(rows), generator.randrange(cols))
    while goal == start:
        goal = (generator.randrange(rows), generator.randrange(cols))
    if force_path:
        row, col = start
        while row != goal[0]:
            row += 1 if goal[0] > row else -1
            grid[row][col] = "O"
        while col != goal[1]:
            col += 1 if goal[1] > col else -1
            grid[row][col] = "O"
    grid[start[0]][start[1]] = START
    grid[goal[0]][goal[1]] = GOAL
    return ["".join(row) for row in grid]


generator = random.Random(20261210)
CORRIDOR = corridor_grid(100, 100)
MAX_INPUT = document([open_grid(100, 100, start=(0, 0), goal=(99, 99)) for _ in range(50)]
                     + [open_grid(100, 100, start=(99, 0), goal=(0, 99)) for _ in range(50)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([CORRIDOR] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document([open_grid(100, 100, start=(0, 50), goal=(99, 50)) for _ in range(100)])
LONG_RUN_EXPECTED = oracle(LONG_RUN)
EXTREME_GRIDS = []
for index in range(100):
    if index % 4 == 0:
        EXTREME_GRIDS.append(CORRIDOR)
    elif index % 4 == 1:
        EXTREME_GRIDS.append(open_grid(100, 100, start=(index % 100, 0), goal=(99, 99)))
    elif index % 4 == 2:
        EXTREME_GRIDS.append(checker_grid(100, 100))
    else:
        EXTREME_GRIDS.append(random_grid(generator, 100, 100, 30, True))
EXTREME = document(EXTREME_GRIDS)
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("NATALIAG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["$#"], ["#$"]]),
    document([["$#", "OO"], ["$O", "O#"], ["$*", "*#"]]),
])
suite.add_many("03_boundary", [
    document([open_grid(1, 100)]),
    document([open_grid(100, 2)]),
    document([open_grid(100, 100)]),
    document([open_grid(2, 2, start=(0, 1), goal=(1, 0))]),
])
suite.add_many("04_structured", [
    document([open_grid(30, 30)]),
    document([open_grid(30, 30, start=(0, 0), goal=(0, 29))]),
    document([open_grid(30, 30, start=(29, 29), goal=(0, 0))]),
    document([stripe_grid(20, 20, True)]),
    document([stripe_grid(20, 20, False)]),
])
suite.add_many("05_adversarial", [
    document([CORRIDOR]),
    document([open_grid(50, 50)]),
    document([sealed_goal_grid(30, 30)]),
    document([checker_grid(20, 20)]),
])


def random_block(rng, count):
    grids = []
    for _ in range(max(1, count // 4)):
        if rng.randrange(5) == 0:
            rows = rng.randint(1, 100)
            cols = rng.randint(2, 100)
        else:
            rows = rng.randint(1, 12)
            cols = rng.randint(2, 12)
        grids.append(random_grid(rng, rows, cols, rng.randrange(0, 60),
                                 rng.randrange(2) == 0))
    return document(grids)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    layouts = []
    for extra in itertools.product("O*", repeat=2):
        layouts.append(["$" + extra[0], extra[1] + "#"])
    for extra in itertools.product("O*", repeat=4):
        layouts.append(["$" + extra[0] + extra[1], extra[2] + extra[3] + "#"])
    for extra in itertools.product("O*", repeat=7):
        layouts.append(["$" + extra[0] + extra[1],
                        extra[2] + extra[3] + extra[4],
                        extra[5] + extra[6] + "#"])
    for index in range(0, len(layouts), 10):
        yield f"g{index:03d}", document(layouts[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_mazes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_corridors", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 3 \n$OO\n***\nOO#\n3 3\n$*#\nO*O\nOOO\n",
    "2\r\n3 3\r\n$OO\r\n***\r\nOO#\r\n3 3\r\n$*#\r\nO*O\r\nOOO\r\n",
    "2\n\n3 3\n\n$OO\n\n***\n\nOO#\n\n3 3\n$*#\nO*O\nOOO\n",
])
suite.add_many("11_state", [
    document([open_grid(7, 7), open_grid(7, 7)]),
    document([open_grid(7, 7), corridor_grid(7, 7), open_grid(7, 7)]),
])
suite.add_many("12_numeric", [
    document([open_grid(100, 100, start=(99, 99), goal=(0, 0))]),
    document([open_grid(100, 100, start=(0, 0), goal=(0, 99))]),
    document([open_grid(1, 100, start=(0, 99), goal=(0, 0))]),
])
suite.add("13_long_run", "hundred_full_floods", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs",
          "2\n3\t3\n$OO\n***\nOO#\n3\t3\n$*#\nO*O\nOOO\n")
suite.add("15_envelope", "leading_zeros",
          "2\n003 003\n$OO\n***\nOO#\n003 003\n$*#\nO*O\nOOO\n")
suite.skip("16_recursion", "the search is an iterative loop over an explicit queue, so no call depth depends on the input")
suite.skip("17_memory", "the solution keeps two 105x105 arrays and an 11025-slot queue, a few hundred kilobytes against the 1536 MB limit")
suite.skip("18_precision", "every distance is an exact integer step count, with no floating point anywhere")
suite.skip("19_collision", "the solution uses plain arrays and no hash container")
suite.skip("20_heuristic_trap", "breadth-first search is exact on an unweighted grid, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
