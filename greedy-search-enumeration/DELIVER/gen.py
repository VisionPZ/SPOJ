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

MAX_COORDINATE = 1000000
SAMPLE = """4
2 2
2 4
2 1
1 3
"""


def render(farms):
    lines = [str(len(farms))]
    lines.extend(f"{point_x} {point_y}" for point_x, point_y in farms)
    return "\n".join(lines) + "\n"


def leg_distance(farms, start, end):
    if start == end:
        return 0
    blocked = {farms[index] for index in range(len(farms)) if index not in (start, end)}
    min_x = min(point[0] for point in farms) - 3
    max_x = max(point[0] for point in farms) + 3
    min_y = min(point[1] for point in farms) - 3
    max_y = max(point[1] for point in farms) + 3
    queue = deque()
    start_point = farms[start]
    end_point = farms[end]
    queue.append((start_point[0], start_point[1], 0))
    seen = {(start_point[0], start_point[1])}
    while queue:
        current_x, current_y, steps = queue.popleft()
        if (current_x, current_y) == end_point:
            return steps
        for delta_x, delta_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_x = current_x + delta_x
            next_y = current_y + delta_y
            if next_x < min_x or next_x > max_x or next_y < min_y or next_y > max_y:
                continue
            if (next_x, next_y) in blocked or (next_x, next_y) in seen:
                continue
            seen.add((next_x, next_y))
            queue.append((next_x, next_y, steps + 1))
    return -1


def oracle_case(farms):
    total = 0
    for index in range(len(farms)):
        distance = leg_distance(farms, index, (index + 1) % len(farms))
        if distance < 0:
            return -1
        total += distance
    return total


def oracle(text):
    tokens = [int(value) for value in text.split()]
    farm_count = tokens[0]
    farms = [(tokens[1 + 2 * index], tokens[2 + 2 * index]) for index in range(farm_count)]
    return str(oracle_case(farms)) + "\n"


def line_answer(farms):
    total = 0
    for index in range(len(farms)):
        current = farms[index]
        following = farms[(index + 1) % len(farms)]
        total += abs(current[0] - following[0]) + abs(current[1] - following[1])
    return total


def random_farms(rng, count, low, high):
    used = set()
    farms = []
    while len(farms) < count:
        point = (rng.randint(low, high), rng.randint(low, high))
        if point not in used:
            used.add(point)
            farms.append(point)
    return farms


assert oracle(SAMPLE) == "12\n"
assert oracle("1\n7 9\n") == "0\n"
assert oracle("2\n1 1\n1 3\n") == "4\n"
assert oracle("6\n1 1\n2 2\n1 2\n3 2\n2 1\n2 3\n") == "-1\n"
assert oracle("3\n5 5\n5 8\n9 5\n") == "14\n"

max_farms = []
for index in range(100):
    coordinate = MAX_COORDINATE - index * 10000
    max_farms.append((coordinate, coordinate))
max_input_text = render(max_farms)
max_input_answer = str(line_answer(max_farms)) + "\n"

suite = Suite("DELIVER", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=8)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(50, 50)]),
    render([(1, 1), (1, 2)]),
    render([(1, 1), (1, 3)]),
    render([(1, 1), (2, 1), (4, 1)]),
    render([(1, 1), (4, 1), (2, 3)]),
    render([(1, 1), (2, 2), (1, 3)]),
])
boundary_cases = [
    (render([(1, 1)]), "0\n"),
    (render([(1, 1), (MAX_COORDINATE, MAX_COORDINATE)]), "3999996\n"),
    (render([(1, MAX_COORDINATE), (MAX_COORDINATE, 1)]), "3999996\n"),
    (render([(1, 1), (1, MAX_COORDINATE), (MAX_COORDINATE, MAX_COORDINATE)]), "3999996\n"),
    (render([(MAX_COORDINATE, MAX_COORDINATE)]), "0\n"),
]
for index, (boundary_text, boundary_answer) in enumerate(boundary_cases):
    suite.add("03_boundary", f"edge{index}", boundary_text, expected=boundary_answer)
structured = [
    [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)],
    [(5, 5), (4, 4), (3, 3), (2, 2), (1, 1)],
    [(1, 5), (2, 5), (3, 5), (4, 5), (5, 5)],
    [(5, 1), (5, 2), (5, 3), (5, 4), (5, 5)],
    [(1, 1), (2, 2), (3, 1), (4, 2), (5, 1)],
    [(1, 1), (1, 2), (2, 1), (2, 2), (3, 3)],
]
for index, farms in enumerate(structured):
    suite.add("04_structured", f"shape{index}", render(farms))
adversarial = [
    [(1, 1), (1, 3), (3, 1), (3, 3), (2, 2)],
    [(2, 2), (2, 4), (2, 6), (2, 1), (2, 3), (2, 5)],
    [(1, 1), (1, 2), (2, 1), (2, 2), (3, 1), (3, 2)],
    [(2, 2), (1, 1), (3, 1), (1, 3), (3, 3)],
    [(1, 1), (1, 4), (4, 1), (4, 4), (2, 2), (2, 3), (3, 2)],
]
for index, farms in enumerate(adversarial):
    suite.add("05_adversarial", f"block{index}", render(farms))
suite.random_cases(
    lambda rng, per_seed: render(random_farms(rng, rng.randint(2, 9), 1, 12)),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    grid = [(x, y) for x in range(1, 4) for y in range(1, 3)]
    counter = 0
    for ordered in itertools.permutations(grid, 3):
        yield f"triple{counter:03d}", render(list(ordered))
        counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "line_max_coordinates", max_input_text,
          expected=max_input_answer)
suite.add("09_max_output", "widest_number", render([(1, 1), (MAX_COORDINATE, 1)]),
          expected="1999998\n")

format_rng = random.Random(8001)
format_farms = random_farms(format_rng, 7, 1, 40)
format_text = render(format_farms)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0004\n0002 0002\n0002 0004\n0002 0001\n0001 0003\n", raw=True,
          expected="12\n")
numeric_cases = [
    (render([(2, 2), (MAX_COORDINATE, MAX_COORDINATE)]), "3999992\n"),
    (render([(2, MAX_COORDINATE), (MAX_COORDINATE, 2)]), "3999992\n"),
    (render([(MAX_COORDINATE, 2), (MAX_COORDINATE, MAX_COORDINATE)]), "1999996\n"),
    (render([(1, 1), (2, 2), (MAX_COORDINATE, MAX_COORDINATE)]), "3999996\n"),
]
for index, (numeric_text, numeric_answer) in enumerate(numeric_cases):
    suite.add("12_numeric", f"limit{index}", numeric_text, expected=numeric_answer)

dense_rng = random.Random(8002)
dense_farms = random_farms(dense_rng, 100, 1, 60)
suite.add("13_long_run", "dense_hundred", render(dense_farms))

extreme_farms = [(MAX_COORDINATE - index * 10000, MAX_COORDINATE) for index in range(100)]
suite.add("14_extreme", "horizontal_max", render(extreme_farms),
          expected="1980002\n")

envelope_rng = random.Random(8003)
envelope_farms = random_farms(envelope_rng, 6, 1, 30)
envelope_text = render(envelope_farms)
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n", raw=True,
          expected=envelope_answer)

memory_farms = [(index * 10000 + 10000, index * 10000 + 10000) for index in range(100)]
suite.add("17_memory", "max_nodes", render(memory_farms),
          expected=str(line_answer(memory_farms)) + "\n")

suite.skip("11_state", "The statement gives one farm list per file, so there are no repeated cases between which state could leak.")
suite.skip("16_recursion", "The graph search is an iterative Dijkstra over flat arrays; the statement has no recursive structure.")
suite.skip("18_precision", "Every coordinate and route length is an integer; the statement has no floating-point data.")
suite.skip("19_collision", "The sorted farm-code array is searched by binary comparison, never by hashing, so no key set collides.")
suite.skip("20_heuristic_trap", "The route is an exact shortest path in a graph; the algorithm makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
