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

SAMPLE = "4 3\n2 2\n4 4\n1 1\n"
SAMPLE_SECOND = "5 8\n2 2\n3 2\n4 2\n2 4\n3 4\n4 4\n2 3\n2 3\n"


def document(side, coordinates):
    lines = [f"{side} {len(coordinates)}"]
    lines.extend(f"{row} {column}" for row, column in coordinates)
    return "\n".join(lines) + "\n"


def formula(text):
    tokens = text.split()
    side = int(tokens[0])
    cubes = int(tokens[1])
    grid = [[0] * side for _ in range(side)]
    position = 2
    for _ in range(cubes):
        grid[int(tokens[position]) - 1][int(tokens[position + 1]) - 1] = 1
        position += 2
    row_prefix = []
    for row in grid:
        running = [0]
        for value in row:
            running.append(running[-1] + value)
        row_prefix.append(running)
    best = cubes
    for height in range(1, side + 1):
        if cubes % height:
            continue
        width = cubes // height
        if width > side:
            continue
        for top in range(side - height + 1):
            for left in range(side - width + 1):
                inside = 0
                for row in range(top, top + height):
                    inside += row_prefix[row][left + width] - row_prefix[row][left]
                best = min(best, cubes - inside)
    return str(best) + "\n"


def brute(text):
    tokens = text.split()
    side = int(tokens[0])
    cubes = int(tokens[1])
    state = [0] * (side * side)
    position = 2
    for _ in range(cubes):
        state[(int(tokens[position]) - 1) * side + int(tokens[position + 1]) - 1] += 1
        position += 2
    start = tuple(state)

    def goal(values):
        occupied = [index for index, value in enumerate(values) if value]
        if not occupied or any(value > 1 for value in values):
            return False
        rows = [index // side for index in occupied]
        columns = [index % side for index in occupied]
        top, bottom = min(rows), max(rows)
        left, right = min(columns), max(columns)
        if len(occupied) != (bottom - top + 1) * (right - left + 1):
            return False
        return all(values[row * side + column] == 1
                   for row in range(top, bottom + 1)
                   for column in range(left, right + 1))

    if goal(start):
        return "0\n"
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        values, distance = pending.popleft()
        for source in range(len(values)):
            if not values[source]:
                continue
            for target in range(len(values)):
                if target == source:
                    continue
                following = list(values)
                following[source] -= 1
                following[target] += 1
                following = tuple(following)
                if following in seen:
                    continue
                if goal(following):
                    return f"{distance + 1}\n"
                seen.add(following)
                pending.append((following, distance + 1))
    raise AssertionError("no rectangle reachable")


def all_multisets(cells, count):
    if count == 0:
        yield ()
        return
    for index, cell in enumerate(cells):
        for rest in all_multisets(cells[index:], count - 1):
            yield (cell,) + rest


def fits(side, cubes):
    return any(cubes % height == 0 and cubes // height <= side
               for height in range(1, side + 1))


for side in (1, 2, 3):
    cells = [(row, column) for row in range(1, side + 1) for column in range(1, side + 1)]
    for cubes in range(1, side * side + 1):
        if side == 3 and cubes > 2:
            continue
        if not fits(side, cubes):
            continue
        for combination in all_multisets(cells, cubes):
            text = document(side, combination)
            assert formula(text) == brute(text), text

generator = random.Random(20261214)
cells = [(row, column) for row in range(1, 4) for column in range(1, 4)]
for _ in range(40):
    combination = tuple(generator.choice(cells) for _ in range(generator.randint(3, 4)))
    text = document(3, combination)
    assert formula(text) == brute(text), text

assert formula(SAMPLE) == "2\n"
assert formula(SAMPLE_SECOND) == "3\n"

MAX_INPUT = document(100, [(100, 100)] * 10000)
MAX_INPUT_EXPECTED = formula(MAX_INPUT)
MAX_OUTPUT = document(100, [(1, 1)] * 1200)
MAX_OUTPUT_EXPECTED = formula(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1199\n"

suite = Suite("MNERED", formula, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE_SECOND)

suite.add_many("02_tiny", [
    "4 1\n4 4\n",
    "5 2\n1 1\n1 1\n",
    "5 2\n1 1\n5 5\n",
    "6 3\n6 6\n6 6\n6 6\n",
])

suite.add_many("03_boundary", [
    "1 1\n1 1\n",
    "100 1\n100 100\n",
    document(100, [(100, 100)] * 100),
    document(100, [(row, column) for row in range(1, 101) for column in range(1, 101)]),
    document(100, [(100, 100)] * 9801),
    document(100, [(50, 50)] * 99),
])

suite.add_many("04_structured", [
    document(100, [(row, column) for row in range(1, 6) for column in range(1, 101)]),
    document(100, [(row, column) for row in range(5, 0, -1) for column in range(100, 0, -1)]),
    document(100, [(50, 50)] * 64),
    document(100, [(index, index) for index in range(1, 101)]),
    document(100, [(row, column) for row in range(10, 25) for column in range(10, 25)]),
    document(100, [(row, column) for row in (1, 3) for column in range(1, 101)]),
    document(100, [(7, 7)] * 1200),
])

suite.add_many("05_adversarial", [
    document(100, [(1, 1)] * 9604),
    document(100, [(100, column) for column in range(1, 101)]),
    document(100, [(row, column) for row in range(1, 85) for column in range(1, 91)]),
])

suite.random_cases(lambda rng, count: document(
    side := rng.randint(7, 10),
    [(rng.randint(1, side), rng.randint(1, side))
     for _ in range(rng.randint(1, side) * rng.randint(1, side))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for side in (2, 3):
        cells = [(row, column) for row in range(1, side + 1) for column in range(1, side + 1)]
        for cubes in range(1, side * side + 1):
            if side == 3 and cubes > 2:
                continue
            if not fits(side, cubes):
                continue
            for combination in all_multisets(cells, cubes):
                yield f"g{index:03d}", document(side, combination)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "all_cubes_on_last_square", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "stack_of_1200", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "  4   3 \n 2  2\n4 4\n1 1\n",
    "4 3\r\n2 2\r\n4 4\r\n1 1\r\n",
    "4 3\n\n2 2\n\n4 4\n1 1\n\n",
    "4\t3\n2\t2\n4\t4\n1\t1\n",
])

suite.add_many("11_state", [
    document(10, [(1, 1), (2, 2), (3, 3), (4, 4)] * 3),
    document(10, [(1, 1), (2, 2), (3, 3), (4, 4), (4, 4), (3, 3), (2, 2), (1, 1),
                  (5, 5), (6, 6), (6, 6), (5, 5)]),
])

suite.add_many("12_numeric", [
    document(100, [(generator.randint(1, 100), generator.randint(1, 100)) for _ in range(10000)]),
    document(100, [(row, column) for row in range(1, 100) for column in range(1, 100)]),
    document(100, [(1, 1)] * 10000),
])

suite.add("13_long_run", "full_grid_shuffled",
         document(100, [(1 + (index * 37) % 99, 1 + (index * 91) % 99) for index in range(10000)]))
suite.add("14_extreme", "full_grid_wide",
         document(100, [(1 + (index * 53) % 100, 1 + (index * 71) % 100) for index in range(10000)]))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    "004 003\n002 002\n004 004\n001 001\n",
    "4 3  \n2 2 \n4 4\t\n1 1\n",
    "5 8\r\n2 2\r\n3 2\r\n4 2\r\n2 4\r\n3 4\r\n4 4\r\n2 3\r\n2 3\r\n",
])

suite.add("17_memory", "column_major",
         document(100, [(row, column) for column in range(1, 101) for row in range(1, 101)]))

suite.add("20_heuristic_trap", "two_rows_of_six",
         document(10, [(row, column) for row in (1, 2) for column in range(1, 7)]))

suite.skip("16_recursion", "the solution scans the grid iteratively, with no recursive call")
suite.skip("18_precision", "all arithmetic is exact integer counting, with no division or floats")
suite.skip("19_collision", "no hash container is used; the grid is a fixed integer table")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
