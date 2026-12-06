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
MAX_HEIGHT = 1023


def grid_text(cases):
    parts = [str(len(cases))]
    for size, budget, heights in cases:
        parts.append(f"{size} {budget}")
        for row in heights:
            parts.append(" ".join(str(value) for value in row))
    return "\n".join(parts) + "\n"


def reachable(size, heights, limit):
    seen = [[False] * size for _ in range(size)]
    seen[0][0] = True
    stack = [(0, 0)]
    while stack:
        row, col = stack.pop()
        for next_row, next_col in ((row + 1, col), (row, col + 1)):
            if next_row >= size or next_col >= size or seen[next_row][next_col]:
                continue
            if abs(heights[next_row][next_col] - heights[row][col]) <= limit:
                seen[next_row][next_col] = True
                stack.append((next_row, next_col))
    return seen[size - 1][size - 1]


def solve_case(size, budget, heights):
    if size == 1:
        worst_step = heights[0][0]
        travel_time = heights[0][0]
    else:
        candidates = set()
        for row in range(size):
            for col in range(size):
                if row > 0:
                    candidates.add(abs(heights[row][col] - heights[row - 1][col]))
                if col > 0:
                    candidates.add(abs(heights[row][col] - heights[row][col - 1]))
        ordered = sorted(candidates)
        low = 0
        high = len(ordered) - 1
        minimal = ordered[-1]
        while low <= high:
            middle = (low + high) // 2
            if reachable(size, heights, ordered[middle]):
                minimal = ordered[middle]
                high = middle - 1
            else:
                low = middle + 1
        worst_step = max(heights[0][0], minimal)
        distance = [[INFINITY] * size for _ in range(size)]
        distance[0][0] = 0
        queue = [(0, 0, 0)]
        while queue:
            spent, row, col = heapq.heappop(queue)
            if spent != distance[row][col]:
                continue
            for next_row, next_col in ((row + 1, col), (row, col + 1)):
                if next_row >= size or next_col >= size:
                    continue
                step = abs(heights[next_row][next_col] - heights[row][col])
                if step > worst_step:
                    continue
                arrival = spent + step
                if arrival < distance[next_row][next_col]:
                    distance[next_row][next_col] = arrival
                    heapq.heappush(queue, (arrival, next_row, next_col))
        travel_time = heights[0][0] + distance[size - 1][size - 1]
    if travel_time >= budget:
        return "NO"
    return f"YES : {worst_step} {budget - travel_time}"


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


def brute_case(size, budget, heights):
    paths = []
    stack = [(0, 0, 0, 0)]
    while stack:
        row, col, largest, spent = stack.pop()
        if row == size - 1 and col == size - 1:
            paths.append((largest, spent))
            continue
        if row + 1 < size:
            step = abs(heights[row + 1][col] - heights[row][col])
            stack.append((row + 1, col, max(largest, step), spent + step))
        if col + 1 < size:
            step = abs(heights[row][col + 1] - heights[row][col])
            stack.append((row, col + 1, max(largest, step), spent + step))
    worst_step = max(heights[0][0], min(largest for largest, _ in paths))
    best_cost = min(spent for largest, spent in paths if largest <= worst_step)
    if heights[0][0] + best_cost >= budget:
        return "NO"
    return f"YES : {worst_step} {budget - heights[0][0] - best_cost}"


SAMPLE = """1
3 40
2 4 3
4 5 3
2 4 6
"""

STARK = """1
4 100
1 10 11 12
2 10 11 12
3 10 11 12
1 2 3 4
"""

ROHIT = """1
4 100
1 3 2 7
5 100 100 9
5 5 5 12
100 100 100 24
"""

assert oracle(SAMPLE) == "YES : 2 32\n"
assert oracle(STARK) == "YES : 2 92\n"
assert oracle(ROHIT) == "YES : 12 76\n"
assert oracle("3\n1 1\n0\n1 5\n5\n1 6\n5\n") == "YES : 0 1\nNO\nYES : 5 1\n"

rng_check = random.Random(424242)
for _ in range(300):
    sample_size = rng_check.randint(1, 5)
    sample_budget = rng_check.randint(1, 40)
    sample_heights = [[rng_check.randint(0, 7) for _ in range(sample_size)]
                      for _ in range(sample_size)]
    expected = brute_case(sample_size, sample_budget, sample_heights)
    produced = solve_case(sample_size, sample_budget, sample_heights)
    assert produced == expected, (sample_size, sample_budget, sample_heights,
                                  produced, expected)


def random_block(rng, count, tallest):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 6)
        budget = rng.randint(1, 40)
        heights = [[rng.randint(0, tallest) for _ in range(size)]
                   for _ in range(size)]
        cases.append((size, budget, heights))
    return grid_text(cases)


def exhaustive_two_by_two(values, budgets):
    labels = []
    for index, cells in enumerate(itertools.product(values, repeat=4)):
        heights = [list(cells[:2]), list(cells[2:])]
        labels.append((2, budgets[index % len(budgets)], heights))
    return labels


def batch(items, width):
    for start in range(0, len(items), width):
        yield f"b{start // width:03d}", grid_text(items[start:start + width])


def ascending(size):
    return [[row * size + col for col in range(size)] for row in range(size)]


def descending(size):
    return [[(size * size - 1) - (row * size + col) for col in range(size)]
            for row in range(size)]


def checkerboard(size, low, high):
    return [[high if (row + col) % 2 else low for col in range(size)]
            for row in range(size)]


suite = Suite("BAT4", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    grid_text([(1, 1, [[0]])]),
    grid_text([(1, 10, [[5]])]),
    grid_text([(1, 5, [[5]])]),
    grid_text([(2, 1, [[0, 0], [0, 0]])]),
    grid_text([(2, 100, [[3, 3], [3, 3]])]),
    grid_text([(2, 4, [[1, 2], [3, 4]])]),
    grid_text([(2, 5, [[1, 2], [3, 4]])]),
    grid_text([(1, 100, [[0]]), (1, 1, [[1]])]),
])

suite.add_many("03_boundary", [
    grid_text([(1, 1, [[MAX_HEIGHT]])]),
    grid_text([(1, 100, [[0]]), (1, 100, [[MAX_HEIGHT]])]),
    grid_text([(20, 1, [[0] * 20 for _ in range(20)])]),
    grid_text([(20, 100, [[MAX_HEIGHT] * 20 for _ in range(20)])]),
    grid_text([(20, 1024, [[MAX_HEIGHT] * 20 for _ in range(20)])]),
    grid_text([(2, 100, [[0, MAX_HEIGHT], [0, 0]])]),
    grid_text([(2, 100, [[MAX_HEIGHT, 0], [0, 0]])]),
    grid_text([(3, 100, [[MAX_HEIGHT, 0, MAX_HEIGHT],
                         [0, MAX_HEIGHT, 0],
                         [MAX_HEIGHT, 0, 0]])]),
])

suite.add_many("04_structured", [
    grid_text([(6, 100, ascending(6))]),
    grid_text([(6, 100, descending(6))]),
    grid_text([(8, 100, [[7] * 8 for _ in range(8)])]),
    grid_text([(8, 100, checkerboard(8, 0, MAX_HEIGHT))]),
    grid_text([(7, 100, [[0, 1, 2, 3, 4, 5, 6],
                         [6, 5, 4, 3, 2, 1, 0],
                         [0, 2, 4, 6, 0, 2, 4],
                         [6, 4, 2, 0, 6, 4, 2],
                         [1, 3, 5, 0, 2, 4, 6],
                         [5, 3, 1, 6, 4, 2, 0],
                         [0, 0, 0, 0, 0, 0, 0]])]),
    grid_text([(20, 100, [[(row * 37 + col * 91) % (MAX_HEIGHT + 1)
                           for col in range(20)] for row in range(20)])]),
    grid_text([(5, 30, [[10, 10, 11, 11, 12],
                        [10, 10, 11, 11, 12],
                        [9, 9, 10, 10, 11],
                        [9, 9, 10, 10, 11],
                        [8, 8, 9, 9, 10]])]),
])

suite.add_many("05_adversarial", [
    STARK,
    ROHIT,
    grid_text([(2, 20, [[5, 5], [5, 5]])]),
    grid_text([(3, 100, [[5, 5, 5], [5, 0, 5], [5, 5, 5]])]),
    grid_text([(4, 100, [[9, 1, 9, 1],
                         [1, 9, 1, 9],
                         [9, 1, 9, 1],
                         [1, 9, 1, 0]])]),
    grid_text([(20, 100, [[0 if (row + col) % 2 else MAX_HEIGHT
                           for col in range(20)] for row in range(20)])]),
    grid_text([(6, 60, [[0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0],
                        [0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0],
                        [0, 40, 0, 40, 0, 40],
                        [40, 0, 40, 0, 40, 0]])]),
])

suite.random_cases(
    lambda rng, count: random_block(rng, count, rng.choice([3, 12, MAX_HEIGHT])),
    seeds=18, per_seed=60)

suite.exhaustive_cases(lambda: batch(exhaustive_two_by_two([0, 1, 2], [1, 4, 10]), 27))
suite.exhaustive_cases(lambda: [("zero_five", grid_text(
    exhaustive_two_by_two([0, 5], [20])))])
suite.exhaustive_cases(lambda: [("single", grid_text(
    [(1, budget, [[height]]) for height in range(10) for budget in (1, 10)]))])

max_input_rng = random.Random(9001)
max_input_cases = []
for _ in range(200):
    max_input_cases.append((20, 100, [[max_input_rng.randint(0, MAX_HEIGHT)
                                       for _ in range(20)] for _ in range(20)]))
suite.add("08_max_input", "grid", grid_text(max_input_cases))

max_output_cases = []
for index in range(20000):
    height = (index * 257) % (MAX_HEIGHT + 1)
    max_output_cases.append((1, 100, [[height]]))
suite.add("09_max_output", "answers", grid_text(max_output_cases))

spaced = """2
3   40
2  4   3
4 5 3
2 4 6   

2  100
5 5
5 5
"""
suite.add_many("10_format", [
    spaced,
    "3\n\n1 10\n7\n\n2 20\n3 4\n1 2\n\n20 100\n" +
    "\n".join(" ".join(["0"] * 20) for _ in range(20)) + "\n",
    "1\n4   100\n1 10 11 12\n2 10 11 12\n3 10 11 12\n1 2 3 4",
])

state_case = grid_text([(3, 45, [[6, 1, 6], [1, 6, 1], [6, 1, 6]])])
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
    grid_text([(20, 1, checkerboard(20, 0, MAX_HEIGHT))]),
    grid_text([(20, 100, checkerboard(20, 0, MAX_HEIGHT))]),
    grid_text([(2, 100, [[0, MAX_HEIGHT], [MAX_HEIGHT, 0]])]),
    grid_text([(3, 100, [[MAX_HEIGHT, MAX_HEIGHT - 1, MAX_HEIGHT - 2],
                         [0, 1, 2],
                         [MAX_HEIGHT, MAX_HEIGHT - 1, MAX_HEIGHT - 2]])]),
    grid_text([(1, 100, [[99]]), (1, 100, [[100]]), (1, 101, [[100]])]),
    grid_text([(20, 2000, [[MAX_HEIGHT - ((row + col) % 2) for col in range(20)]
                           for row in range(20)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
