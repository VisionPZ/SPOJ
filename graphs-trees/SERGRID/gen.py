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

SAMPLE = "5 4\n2120\n1203\n3113\n1120\n1110\n"


def parse(text):
    tokens = text.split()
    rows, cols = int(tokens[0]), int(tokens[1])
    digits = "".join(tokens[2:])
    return rows, cols, [int(ch) for ch in digits[:rows * cols]]


def moves(grid, rows, cols, cell):
    row, col = divmod(cell, cols)
    step = grid[cell]
    if step == 0:
        return
    for nextRow, nextCol in ((row - step, col), (row + step, col),
                             (row, col - step), (row, col + step)):
        if 0 <= nextRow < rows and 0 <= nextCol < cols:
            yield nextRow * cols + nextCol


def bfs(text):
    rows, cols, grid = parse(text)
    count = rows * cols
    distance = [-1] * count
    distance[0] = 0
    pending = deque([0])
    while pending:
        cell = pending.popleft()
        for nxt in moves(grid, rows, cols, cell):
            if distance[nxt] < 0:
                distance[nxt] = distance[cell] + 1
                pending.append(nxt)
    witness = [False] * count
    for cell, dist in enumerate(distance):
        if dist < 0:
            continue
        for nxt in moves(grid, rows, cols, cell):
            assert distance[nxt] <= dist + 1
            if distance[nxt] == dist + 1:
                witness[nxt] = True
    for cell, dist in enumerate(distance):
        assert dist <= 0 or witness[cell]
    return distance[count - 1]


def dijkstra(text):
    rows, cols, grid = parse(text)
    count = rows * cols
    best = [None] * count
    best[0] = 0
    pending = [(0, 0)]
    while pending:
        dist, cell = heapq.heappop(pending)
        if dist != best[cell]:
            continue
        for nxt in moves(grid, rows, cols, cell):
            if best[nxt] is None or dist + 1 < best[nxt]:
                best[nxt] = dist + 1
                heapq.heappush(pending, (dist + 1, nxt))
    return -1 if best[count - 1] is None else best[count - 1]


def oracle(text):
    return f"{bfs(text)}\n"


def render(rowsOfDigits):
    rows = len(rowsOfDigits)
    cols = len(rowsOfDigits[0])
    return f"{rows} {cols}\n" + "\n".join(rowsOfDigits) + "\n"


def uniform(rows, cols, digit):
    return render([str(digit) * cols for _ in range(rows)])


def random_rows(rng, rows, cols, digits):
    return ["".join(str(rng.choice(digits)) for _ in range(cols))
            for _ in range(rows)]


def horizontal_snake(rows, cols, wall="0"):
    grid = [[wall] * cols for _ in range(rows)]
    grid[0][0] = "1"
    for row in range(1, rows):
        if row % 2 == 1:
            grid[row] = ["1"] * cols
        else:
            connect = cols - 1 if (row // 2) % 2 == 1 else 0
            grid[row][connect] = "1"
    return ["".join(row) for row in grid]


def transpose(rowsOfDigits):
    return ["".join(rowsOfDigits[r][c] for r in range(len(rowsOfDigits)))
            for c in range(len(rowsOfDigits[0]))]


assert oracle(SAMPLE) == "6\n"
for trial in range(120):
    rng = random.Random(4100 + trial)
    rows = rng.randint(1, 5)
    cols = rng.randint(1, 5)
    if rows * cols == 1:
        cols = 2
    text = render(random_rows(rng, rows, cols, list(range(10))))
    assert bfs(text) == dijkstra(text), text
    assert oracle(text) == f"{dijkstra(text)}\n"

rng = random.Random(20261213)
MAX_INPUT = render(random_rows(rng, 500, 500, list(range(10))))
SNAKE_INPUT = render(horizontal_snake(500, 500))
MAX_OUTPUT_EXPECTED = oracle(SNAKE_INPUT)

suite = Suite("SERGRID", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1 2\n12\n",
    "1 2\n21\n",
    "2 1\n1\n2\n",
    "2 1\n2\n1\n",
    "1 2\n10\n",
    "2 2\n19\n91\n",
    "2 2\n90\n09\n",
    "3 1\n1\n1\n1\n",
])

suite.add_many("03_boundary", [
    uniform(500, 500, 0),
    uniform(500, 500, 9),
    uniform(1, 500, 1),
    uniform(500, 1, 1),
    "1 2\n99\n",
    "2 2\n30\n03\n",
])

suite.add_many("04_structured", [
    uniform(500, 500, 2),
    uniform(500, 500, 3),
    render([str(row % 10) * 50 for row in range(50)]),
    render([str(9 - row % 10) * 50 for row in range(50)]),
    render(["".join(str((row + col) % 2 + 1) for col in range(100))
            for row in range(100)]),
    render(["1234567890" * 9 for _ in range(7)]),
])

blocked = [["1"] * 500 for _ in range(500)]
for row in range(500):
    blocked[row][250] = "0"
suite.add_many("05_adversarial", [
    render(transpose(horizontal_snake(500, 500))),
    render(["".join(row) for row in blocked]),
    uniform(499, 500, 1),
])

suite.random_cases(lambda rng, count: render(
    random_rows(rng, rng.randint(1, 30),
                rng.choice([2, 3, 5, 10, 30]),
                rng.choice([list(range(10)), [0, 1, 1, 1, 2],
                            [1, 1, 1, 2, 3, 9]]))),
    seeds=32, per_seed=20)


def exhaustive_cases():
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    yield f"d{a}{b}{c}{d}", f"2 2\n{a}{b}\n{c}{d}\n"


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "random_500", MAX_INPUT)
suite.add("09_max_output", "snake", SNAKE_INPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "  5 4\n  2120\n 1203\n3113\n1120\n1110\n",
    SAMPLE.replace("\n", "\r\n"),
    "2 3\n1\t1\t1\n1 1 1\n",
    "3 3\n111 \n111 \n111 \n",
    "\n\n2 2\n33\n33\n",
])

stateRows = ["1" * 300 for _ in range(300)]
blockedTarget = list(stateRows)
blockedTarget[-1] = "1" * 299 + "0"
emptyRows = ["0" * 300 for _ in range(300)]
emptyRows[0] = "1" + "0" * 299
suite.add_many("11_state", [
    render(stateRows),
    render(blockedTarget),
    render(emptyRows),
])

suite.add_many("12_numeric", [
    uniform(9, 9, 9),
    uniform(10, 10, 9),
    uniform(496, 1, 9),
    uniform(1, 496, 9),
    "3 3\n000\n010\n000\n",
])

suite.add("13_long_run", "all_ones", uniform(500, 500, 1))
suite.add("14_extreme", "alternating_max",
          render([("9" if row % 2 == 0 else "1") * 500 for row in range(500)]))

suite.add("15_envelope", "no_final_newline", "2 2\n33\n33", raw=True)
suite.add("15_envelope", "tabs_crlf", "2 2\r\n\t1\t1\r\n1\t1\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "4 4\n1111 \n1111 \n1111 \n1111 \n")
suite.add("15_envelope", "blank_separators", "2 2\n\n1 1\n\n1 1\n\n")

rng = random.Random(777001)
suite.add("17_memory", "random_500_memory",
          render(random_rows(rng, 500, 500, list(range(10)))))

suite.add_many("20_heuristic_trap", [
    "5 5\n11110\n10000\n10000\n10000\n11111\n",
    "3 3\n191\n111\n111\n",
    "7 7\n1000000\n1000000\n1111110\n0000010\n0000010\n0000010\n0000010\n",
])

suite.skip("16_recursion",
           "the shortest-path search is an iterative queue, so no recursion occurs")
suite.skip("18_precision",
           "every distance is a small integer, so no rounding is involved")
suite.skip("19_collision",
           "no hash container is used, distances sit in one flat array")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
