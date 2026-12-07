#!/usr/bin/env python3
import heapq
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

INFINITY = 10 ** 18
MAX_SIDE = 20
MAX_HEIGHT = 1023
HUGE_HEIGHT = 10 ** 9


def grid_text(cases):
    parts = [str(len(cases))]
    for size, budget, heights in cases:
        parts.append(f"{size} {budget}")
        for row in heights:
            parts.append(" ".join(str(value) for value in row))
    return "\n".join(parts) + "\n"


def min_time(size, heights, climb_limit):
    if climb_limit < heights[0][0]:
        return INFINITY
    distance = [[INFINITY] * size for _ in range(size)]
    distance[0][0] = heights[0][0]
    queue = [(heights[0][0], 0, 0)]
    while queue:
        spent, row, col = heapq.heappop(queue)
        if spent != distance[row][col]:
            continue
        for next_row, next_col in ((row + 1, col), (row, col + 1)):
            if next_row >= size or next_col >= size:
                continue
            rise = heights[next_row][next_col] - heights[row][col]
            if rise > climb_limit:
                continue
            arrival = spent + abs(rise)
            if arrival < distance[next_row][next_col]:
                distance[next_row][next_col] = arrival
                heapq.heappush(queue, (arrival, next_row, next_col))
    return distance[size - 1][size - 1]


def climb_values(size, heights):
    values = {heights[0][0]}
    for row in range(size):
        for col in range(size):
            if row > 0:
                rise = heights[row][col] - heights[row - 1][col]
                if rise > 0:
                    values.add(rise)
            if col > 0:
                rise = heights[row][col] - heights[row][col - 1]
                if rise > 0:
                    values.add(rise)
    return sorted(values)


def solve_case(size, budget, heights):
    for climb_limit in climb_values(size, heights):
        spent = min_time(size, heights, climb_limit)
        if spent < budget:
            return f"YES : {climb_limit} {budget - spent}"
    return "NO"


def brute_case(size, budget, heights):
    paths = []

    def walk(row, col, climb, spent):
        if row == size - 1 and col == size - 1:
            paths.append((climb, spent))
            return
        if row + 1 < size:
            rise = heights[row + 1][col] - heights[row][col]
            walk(row + 1, col, max(climb, rise), spent + abs(rise))
        if col + 1 < size:
            rise = heights[row][col + 1] - heights[row][col]
            walk(row, col + 1, max(climb, rise), spent + abs(rise))

    walk(0, 0, heights[0][0], heights[0][0])
    feasible = [(climb, spent) for climb, spent in paths if spent < budget]
    if not feasible:
        return "NO"
    best_climb = min(climb for climb, spent in feasible)
    best_spent = min(spent for climb, spent in feasible if climb == best_climb)
    return f"YES : {best_climb} {budget - best_spent}"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        budget = int(tokens[cursor + 1])
        cursor += 2
        heights = []
        for _ in range(size):
            heights.append([int(value) for value in tokens[cursor:cursor + size]])
            cursor += size
        answers.append(solve_case(size, budget, heights))
    return "\n".join(answers) + "\n"


SAMPLE = """1
3 40
2 4 3
4 5 3
2 4 6
"""

CLIFF = [[0, 0, 0, 0], [0, 0, 0, 0], [100, 100, 100, 100], [0, 0, 0, 0]]
TRAP = [[0, 0, 0], [1, 5, 2], [0, 3, 6]]
TRAP_FOUR = [[2, 4, 1, 2], [2, 6, 0, 3], [1, 1, 4, 5], [0, 2, 6, 4]]

assert oracle(SAMPLE) == "YES : 2 32\n"
assert oracle(grid_text([(4, 201, CLIFF)])) == "YES : 100 1\n"
assert oracle(grid_text([(4, 200, CLIFF)])) == "NO\n"
assert oracle(grid_text([(3, 7, TRAP)])) == "YES : 4 1\n"
assert oracle(grid_text([(3, 6, TRAP)])) == "NO\n"
assert oracle(grid_text([(4, 10, TRAP_FOUR)])) == "YES : 3 2\n"
assert oracle("3\n1 1\n0\n1 5\n5\n1 6\n5\n") == "YES : 0 1\nNO\nYES : 5 1\n"

rng_check = random.Random(424242)
for _ in range(500):
    check_size = rng_check.randint(1, 5)
    check_budget = rng_check.randint(1, 30)
    check_heights = [[rng_check.choice([0, 1, 2, 3, 9, 50, 1023, HUGE_HEIGHT])
                      for _ in range(check_size)] for _ in range(check_size)]
    expected = brute_case(check_size, check_budget, check_heights)
    produced = solve_case(check_size, check_budget, check_heights)
    assert produced == expected, (check_size, check_budget, check_heights,
                                  produced, expected)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 6)
        budget = rng.randint(1, 120)
        tallest = rng.choice([2, 5, 12, MAX_HEIGHT, HUGE_HEIGHT])
        heights = [[rng.randint(0, tallest) for _ in range(size)]
                   for _ in range(size)]
        cases.append((size, budget, heights))
    return grid_text(cases)


def structured_grid(size, seed):
    return [[(row * 37 + col * 91 + seed) % (MAX_HEIGHT + 1)
             for col in range(size)] for row in range(size)]


max_input_cases = []
max_input_rng = random.Random(9001)
for _ in range(250):
    max_input_cases.append((MAX_SIDE, 100,
                            [[max_input_rng.randint(0, MAX_HEIGHT)
                              for _ in range(MAX_SIDE)]
                             for _ in range(MAX_SIDE)]))
max_input_text = grid_text(max_input_cases)

max_output_cases = []
for index in range(20000):
    max_output_cases.append((1, 1024, [[(index * 257) % (MAX_HEIGHT + 1)]]))
max_output_text = grid_text(max_output_cases)
max_output_expected = oracle(max_output_text)

suite = Suite("BAT4", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text),
              max_output_bytes=len(max_output_expected))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    grid_text([(1, 1, [[0]])]),
    grid_text([(1, 10, [[5]])]),
    grid_text([(1, 5, [[5]])]),
    grid_text([(2, 1, [[0, 0], [0, 0]])]),
    grid_text([(2, 2, [[1, 1], [1, 1]])]),
    grid_text([(2, 100, [[3, 3], [3, 3]])]),
    grid_text([(2, 4, [[1, 2], [3, 4]])]),
    grid_text([(2, 5, [[1, 2], [3, 4]])]),
    grid_text([(3, 2, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])]),
    grid_text([(1, 100, [[0]]), (1, 1, [[1]])]),
])

suite.add_many("03_boundary", [
    grid_text([(1, 1, [[MAX_HEIGHT]])]),
    grid_text([(1, 1024, [[MAX_HEIGHT]])]),
    grid_text([(1, 100, [[0]]), (1, 100, [[MAX_HEIGHT]])]),
    grid_text([(20, 1, [[0] * 20 for _ in range(20)])]),
    grid_text([(20, 100, [[MAX_HEIGHT] * 20 for _ in range(20)])]),
    grid_text([(20, 1025, [[MAX_HEIGHT] * 20 for _ in range(20)])]),
    grid_text([(2, 100, [[0, MAX_HEIGHT], [0, 0]])]),
    grid_text([(2, 100, [[MAX_HEIGHT, 0], [0, 0]])]),
    grid_text([(3, 100, [[MAX_HEIGHT, 0, MAX_HEIGHT],
                         [0, MAX_HEIGHT, 0],
                         [MAX_HEIGHT, 0, 0]])]),
])

suite.add_many("04_structured", [
    grid_text([(6, 100, [[row * 6 + col for col in range(6)]
                         for row in range(6)])]),
    grid_text([(6, 100, [[35 - (row * 6 + col) for col in range(6)]
                         for row in range(6)])]),
    grid_text([(8, 100, [[7] * 8 for _ in range(8)])]),
    grid_text([(8, 100, [[MAX_HEIGHT if (row + col) % 2 else 0
                          for col in range(8)] for row in range(8)])]),
    grid_text([(7, 100, [[0, 1, 2, 3, 4, 5, 6],
                         [6, 5, 4, 3, 2, 1, 0],
                         [0, 2, 4, 6, 0, 2, 4],
                         [6, 4, 2, 0, 6, 4, 2],
                         [1, 3, 5, 0, 2, 4, 6],
                         [5, 3, 1, 6, 4, 2, 0],
                         [0, 0, 0, 0, 0, 0, 0]])]),
    grid_text([(20, 100, structured_grid(20, 1))]),
    grid_text([(5, 30, [[10, 10, 11, 11, 12],
                        [10, 10, 11, 11, 12],
                        [9, 9, 10, 10, 11],
                        [9, 9, 10, 10, 11],
                        [8, 8, 9, 9, 10]])]),
])

suite.add_many("05_adversarial", [
    grid_text([(20, 100, [[0 if (row + col) % 2 else MAX_HEIGHT
                           for col in range(20)] for row in range(20)])]),
    grid_text([(20, 100, [[(row * 20 + col) * 51 % 1024
                           for col in range(20)] for row in range(20)])]),
    grid_text([(20, 100, [[MAX_HEIGHT - ((row * 977 + col * 613) % 1024)
                           for col in range(20)] for row in range(20)])]),
    grid_text([(3, 100, [[5, 5, 5], [5, 0, 5], [5, 5, 5]])]),
    grid_text([(4, 100, [[9, 1, 9, 1],
                         [1, 9, 1, 9],
                         [9, 1, 9, 1],
                         [1, 9, 1, 0]])]),
    grid_text([(6, 60, [[0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0],
                        [0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0],
                        [0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0]])]),
])

suite.random_cases(
    lambda rng, count: random_block(rng, count),
    seeds=40, per_seed=200)


def exhaustive_blocks():
    items = []
    budgets = [1, 4, 10, 30]
    index = 0
    for cells in itertools.product([0, 1, 2], repeat=4):
        items.append((2, budgets[index % len(budgets)],
                      [list(cells[:2]), list(cells[2:])]))
        index += 1
    for cells in itertools.product([0, 5], repeat=4):
        items.append((2, 20, [list(cells[:2]), list(cells[2:])]))
        index += 1
    for cells in itertools.product([0, 1], repeat=9):
        items.append((3, budgets[index % len(budgets)],
                      [list(cells[0:3]), list(cells[3:6]), list(cells[6:9])]))
        index += 1
    for height in range(10):
        for budget in (1, 10, 100):
            items.append((1, budget, [[height]]))
    block = []
    batch_index = 0
    for item in items:
        block.append(item)
        if len(block) == 50:
            yield f"e{batch_index:03d}", grid_text(block)
            batch_index += 1
            block = []
    if block:
        yield f"e{batch_index:03d}", grid_text(block)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "grid", max_input_text)
suite.add("09_max_output", "answers", max_output_text, expected=max_output_expected)

suite.add_many("10_format", [
    "2\r\n3 40\r\n2 4 3\r\n4 5 3\r\n2 4 6\r\n2 100\r\n5 5\r\n5 5\r\n",
    "2\n3   40\n2  4   3\n4 5 3\n2 4 6   \n\n2  100\n5 5\n5 5\n",
    "03\n002 010\n07 02\n001 001\n001 001\n000\n020 0100\n" +
    "\n".join(" ".join(["0"] * 20) for _ in range(20)) + "\n",
    "1\n3\t40\n2\t4\t3\n4\t5\t3\n2\t4\t6\n",
    "1\n4   100\n1 10 11 12\n2 10 11 12\n3 10 11 12\n1 2 3 4",
])

suite.add_many("11_state", [
    grid_text([(3, 45, [[6, 1, 6], [1, 6, 1], [6, 1, 6]])] * 40),
    grid_text([(20, 100, [[0] * 20 for _ in range(20)]),
               (1, 3, [[2]]),
               (3, 45, [[6, 1, 6], [1, 6, 1], [6, 1, 6]]),
               (1, 100, [[9]])] * 12),
    grid_text([(3, 45, [[6, 1, 6], [1, 6, 1], [6, 1, 6]])] +
              ([(1, 1, [[1]]), (2, 7, [[2, 5], [4, 1]])] * 9)),
])

suite.add_many("12_numeric", [
    grid_text([(1, 2000, [[1024]])]),
    grid_text([(1, HUGE_HEIGHT + 1, [[HUGE_HEIGHT]])]),
    grid_text([(1, HUGE_HEIGHT, [[HUGE_HEIGHT]])]),
    grid_text([(2, HUGE_HEIGHT + 1, [[0, HUGE_HEIGHT], [HUGE_HEIGHT, 0]])]),
    grid_text([(20, 100, [[HUGE_HEIGHT] * 20 for _ in range(20)])]),
    grid_text([(2, 1, [[1, 1], [1, 1]])]),
    grid_text([(3, 100, [[MAX_HEIGHT, MAX_HEIGHT - 1, MAX_HEIGHT - 2],
                         [0, 1, 2],
                         [MAX_HEIGHT, MAX_HEIGHT - 1, MAX_HEIGHT - 2]])]),
    grid_text([(1, 100, [[99]]), (1, 100, [[100]]), (1, 101, [[100]])]),
    grid_text([(20, 2000, [[MAX_HEIGHT - ((row + col) % 2)
                            for col in range(20)] for row in range(20)])]),
])

suite.add_many("13_long_run", [
    grid_text([(MAX_SIDE, 100,
                [[(row * 41 + col * 73 + case_index * 17) % 1024
                  for col in range(MAX_SIDE)] for row in range(MAX_SIDE)])
               for case_index in range(100)]),
    grid_text([(MAX_SIDE, 100,
                [[(MAX_SIDE * MAX_SIDE - 1) -
                  ((row * MAX_SIDE + col + case_index) % (MAX_SIDE * MAX_SIDE))
                  for col in range(MAX_SIDE)] for row in range(MAX_SIDE)])
               for case_index in range(100)]),
    grid_text([(MAX_SIDE, 100,
                [[(row * MAX_SIDE + col) * 3 % 1024
                  for col in range(MAX_SIDE)] for row in range(MAX_SIDE)])
               for case_index in range(100)]),
])

suite.add("14_extreme", "combined_maxima", grid_text([
    (MAX_SIDE, 100,
     [[((row * MAX_SIDE + col) * 104729 + case_index * 7919) % HUGE_HEIGHT
       for col in range(MAX_SIDE)] for row in range(MAX_SIDE)])
    for case_index in range(100)]))

suite.add_many("15_envelope", [
    ("no_trailing_newline",
     "2\n2 100\n0 0\n0 0\n1 5\n3", True),
    ("tab_separated",
     "2\n2\t100\n0\t1023\n0\t0\n1\t1024\n1023", False),
    ("leading_zeros",
     "002\n002 0100\n0007 0002\n0001 0001\n001 0100\n0099", False),
    ("trailing_spaces",
     "1\n2 100   \n5 5   \n5 5   \n", False),
    ("blank_separators",
     "\n\n2\n\n1 10\n7\n\n2 20\n3 4\n1 2\n\n\n", False),
    ("huge_token",
     "1\n1 100\n1000000000\n", False),
])

suite.skip("16_recursion",
           "The solution sweeps a flat 20 by 20 grid with two nested loops, "
           "so the statement allows no recursive structure to test.")
suite.add("17_memory", "largest_allocation", grid_text([
    (MAX_SIDE, 100,
     [[(row * 200 + col * 13 + 7) % 1024 for col in range(MAX_SIDE)]
      for row in range(MAX_SIDE)])]))
suite.skip("18_precision",
           "Every height, time and climb value is an exact integer, so the "
           "statement contains no floating point rounding boundary.")
suite.skip("19_collision",
           "Heights live in fixed integer arrays and the solution builds no "
           "hash container, so no collision case exists.")
suite.add_many("20_heuristic_trap", [
    grid_text([(3, 7, TRAP)]),
    grid_text([(3, 6, TRAP)]),
    grid_text([(4, 10, TRAP_FOUR)]),
    grid_text([(4, 201, CLIFF)]),
    grid_text([(4, 200, CLIFF)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
