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

SAMPLE = """2
1 5
..#..
0 0 1 0 0
0 0
0 4
3 3
.##
##.
##.
0 1 2
3 4 0
6 7 0
0 0
2 2
"""


def parse_cases(text):
    tokens = text.split()
    position = 0

    def take_int():
        nonlocal position
        value = int(tokens[position])
        position += 1
        return value

    cases = []
    for _ in range(take_int()):
        rows = take_int()
        cols = take_int()
        letters = []
        while len(letters) < rows * cols:
            letters.extend(tokens[position])
            position += 1
        grid = ["".join(letters[r * cols:(r + 1) * cols]) for r in range(rows)]
        times = [[take_int() for _ in range(cols)] for _ in range(rows)]
        start = (take_int(), take_int())
        target = (take_int(), take_int())
        cases.append((rows, cols, grid, times, start, target))
    return cases


def solve_case(rows, cols, times, start, target):
    best = [[None] * cols for _ in range(rows)]
    best[start[0]][start[1]] = 0
    pending = [(0, start[0], start[1])]
    while pending:
        arrival, row, col = heapq.heappop(pending)
        if arrival != best[row][col]:
            continue
        if (row, col) == target:
            return arrival
        for step_row, step_col in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_row = row + step_row
            next_col = col + step_col
            if next_row < 0 or next_row >= rows or next_col < 0 or next_col >= cols:
                continue
            next_arrival = max(arrival + 1, times[next_row][next_col])
            if best[next_row][next_col] is None or next_arrival < best[next_row][next_col]:
                best[next_row][next_col] = next_arrival
                heapq.heappush(pending, (next_arrival, next_row, next_col))
    return None


def brute(rows, cols, times, start, target, horizon):
    seen = {(start, 0)}
    pending = deque([(start, 0)])
    while pending:
        (row, col), moment = pending.popleft()
        if (row, col) == target:
            return moment
        if moment >= horizon:
            continue
        for step_row, step_col in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_row = row + step_row
            next_col = col + step_col
            if next_row < 0 or next_row >= rows or next_col < 0 or next_col >= cols:
                continue
            if moment + 1 < times[next_row][next_col]:
                continue
            state = ((next_row, next_col), moment + 1)
            if state not in seen:
                seen.add(state)
                pending.append(state)
        state = ((row, col), moment + 1)
        if state not in seen:
            seen.add(state)
            pending.append(state)
    return None


for trial in range(300):
    generator = random.Random(9100 + trial)
    rows = generator.randint(1, 4)
    cols = generator.randint(1, 4)
    times = [[generator.choice([0, 0, 0, 1, 2, 3, 5]) for _ in range(cols)]
             for _ in range(rows)]
    start = (generator.randrange(rows), generator.randrange(cols))
    target = (generator.randrange(rows), generator.randrange(cols))
    times[start[0]][start[1]] = 0
    times[target[0]][target[1]] = 0
    assert solve_case(rows, cols, times, start, target) == brute(
        rows, cols, times, start, target, 60), (rows, cols, times, start, target)


def oracle(text):
    lines = []
    for rows, cols, grid, times, start, target in parse_cases(text):
        lines.append(str(solve_case(rows, cols, times, start, target)))
    return "\n".join(lines) + "\n"


def render(cases):
    lines = [str(len(cases))]
    for rows, cols, grid, times, start, target in cases:
        lines.append(f"{rows} {cols}")
        lines.extend(grid)
        for row in times:
            lines.append(" ".join(str(value) for value in row))
        lines.append(f"{start[0]} {start[1]}")
        lines.append(f"{target[0]} {target[1]}")
    return "\n".join(lines) + "\n"


def block(times, start, target, grid=None):
    rows = len(times)
    cols = len(times[0])
    if grid is None:
        grid = ["".join("." if value == 0 else "#" for value in row) for row in times]
    return (rows, cols, grid, times, start, target)


def huge_case(start, target, size=200, fill=10000):
    times = [[fill] * size for _ in range(size)]
    letters = [["#"] * size for _ in range(size)]
    for row, col in (start, target):
        times[row][col] = 0
        letters[row][col] = "."
    return block(times, start, target, grid=["".join(row) for row in letters])


def snake_case(size=200):
    times = [[10000] * size for _ in range(size)]
    letters = [["#"] * size for _ in range(size)]
    for row in range(size):
        if row % 2 == 0:
            columns = range(size)
        else:
            columns = [size - 1 if ((row - 1) // 2) % 2 == 0 else 0]
        for col in columns:
            times[row][col] = 0
            letters[row][col] = "."
    target_col = size - 1 if ((size - 2) // 2) % 2 == 0 else 0
    return block(times, (0, 0), (size - 1, target_col),
                 grid=["".join(row) for row in letters])


MAX_INPUT = render([huge_case((0, 0), (199, 198)) for _ in range(10)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = render([huge_case((0, 0), (199, 199)) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "10397\n" * 10, MAX_OUTPUT_EXPECTED

assert oracle(SAMPLE) == "4\n4\n"

suite = Suite("DCEPC701", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([block([[0]], (0, 0), (0, 0))]),
    render([block([[0, 0]], (0, 0), (0, 1))]),
    render([block([[0], [0]], (1, 0), (0, 0))]),
    render([block([[0, 5, 0]], (0, 0), (0, 2))]),
    render([block([[0, 1], [1, 0]], (0, 0), (1, 1))]),
])

suite.add_many("03_boundary", [
    render([block([[0, 10000, 0]], (0, 0), (0, 2))]),
    render([block([[0, 1, 0]], (0, 0), (0, 2))]),
    render([block([[0] * 200 for _ in range(200)], (0, 0), (199, 199))]),
    render([huge_case((0, 0), (1, 1))]),
    render([block([[0, 10000], [10000, 0]], (0, 0), (1, 1))]),
])

suite.add_many("04_structured", [
    render([block([[0, 1, 2, 3, 4]], (0, 0), (0, 4))]),
    render([block([[0, 4, 3, 2, 1]], (0, 4), (0, 0))]),
    render([block([[0, 7, 7], [7, 0, 7], [7, 7, 0]], (0, 0), (2, 2))]),
    render([block([[0, 3, 0, 3], [3, 0, 3, 0], [0, 3, 0, 3], [3, 0, 3, 0]], (0, 0), (3, 3))]),
    render([block([[0, 9, 0, 9, 0, 9, 0]], (0, 0), (0, 6))]),
    render([block([[0 if (r + c) % 2 == 0 else 2 for c in range(10)] for r in range(10)],
                  (0, 0), (9, 9))]),
])

plus_times = [[0] * 5 for _ in range(5)]
for r in range(1, 4):
    plus_times[r][2] = 10000
for c in range(1, 4):
    plus_times[2][c] = 10000

suite.add_many("05_adversarial", [
    render([block(plus_times, (0, 0), (4, 4))]),
    render([block([[0] + [10000] * 198 + [0]], (0, 0), (0, 199))]),
    render([block([[0, 100], [100, 0], [100, 0]], (0, 0), (2, 0))]),
    render([block([[0, 2, 0], [2, 0, 2], [0, 2, 0]], (0, 0), (2, 2))]),
])


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        rows = rng.randint(1, 8)
        cols = rng.randint(1, 8)
        times = [[rng.choice([0, 0, 0, 1, 2, 3, 5, 8]) for _ in range(cols)]
                 for _ in range(rows)]
        start = (rng.randrange(rows), rng.randrange(cols))
        target = (rng.randrange(rows), rng.randrange(cols))
        times[start[0]][start[1]] = 0
        times[target[0]][target[1]] = 0
        cases.append(block(times, start, target))
    return render(cases)


suite.random_cases(lambda rng, count: random_block(rng, count), seeds=32, per_seed=4)


def exhaustive_blocks():
    cases = []
    for first in range(4):
        for second in range(4):
            cases.append(block([[0, first], [second, 0]], (0, 0), (1, 1)))
    for early in range(3):
        for late in range(3):
            cases.append(block([[0, early, late, 0]], (0, 0), (0, 3)))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", render(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  3 \n . # . \n 0  5  0 \n 0  0 \n 0  2 \n",
    "1\r\n\r\n1 3\r\n.#.\r\n0 5 0\r\n0 0\r\n0 2\r\n",
    "1\n\n1\t3\n.\t#\t.\n0\t5\t0\n0\t0\n0\t2\n\n",
    "1\n1 3\n. # .\n0 5 0\n00 00\n0 2\n",
])


def state_case(value):
    return block([[0, value], [value, 0]], (0, 0), (1, 1))


suite.add_many("11_state", [
    render([state_case(3), state_case(3)]),
    render([state_case(3), state_case(5), state_case(3)]),
    render([state_case(0), state_case(9), state_case(0)]),
])

suite.add_many("12_numeric", [
    render([block([[0] * 199 for _ in range(199)], (198, 198), (0, 0))]),
    render([block([[0 if r == c else 10000 for c in range(50)] for r in range(50)],
                  (0, 0), (49, 49))]),
    render([block([[0, 10000], [10000, 0]], (1, 1), (0, 0))]),
])
suite.add("13_long_run", "snake", render([snake_case()]))


def extreme_case(index):
    size = 200
    times = [[10000 - ((r + c + index) % 2) for c in range(size)] for r in range(size)]
    start = (index, (index * 7) % size)
    target = (size - 1 - index, size - 1 - (index * 7) % size)
    times[start[0]][start[1]] = 0
    times[target[0]][target[1]] = 0
    return block(times, start, target)


suite.add("14_extreme", "ten_max_cases", render([extreme_case(index) for index in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n1 3\n.#.\n0 5 0\n0 0\n0 2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t3\n.\t#\t.\n0\t5\t0\n0\t0\n0\t2\n")
suite.add("15_envelope", "crlf", "1\r\n1 3\r\n.#.\r\n0 5 0\r\n0 0\r\n0 2\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n1 3 \n. # . \n0 5 0 \n0 0 \n0 2 \n")
suite.skip("16_recursion", "the shortest path search uses an explicit priority queue, never recursion")
suite.skip("17_memory", "the largest allocation is a 200 by 200 integer grid, a few hundred kilobytes")
suite.skip("18_precision", "all arrival times are small exact integers, far below any rounding boundary")
suite.skip("19_collision", "no hashing is used; the priority queue orders plain integer pairs")
suite.add("20_heuristic_trap", "wait_or_detour",
          render([block([[0, 100, 0, 0], [0, 0, 0, 0]], (0, 0), (0, 3))]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
