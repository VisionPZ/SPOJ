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

INF = 10 ** 9
INT_MAX = 2 ** 31 - 1
SAMPLE = """2
4 3 
2 3 2
2 5 1
5 3 1
3 1 1
4 2 15
2 2
1 2
1 1
2 2 2
"""
SAMPLE_OUT = "YES\n4\nNO\n"


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        rows = tokens[cursor]
        cols = tokens[cursor + 1]
        cursor += 2
        guard_times = tokens[cursor:cursor + rows * cols]
        cursor += rows * cols
        target_row = tokens[cursor]
        target_col = tokens[cursor + 1]
        bomb_time = tokens[cursor + 2]
        cursor += 3
        cases.append((rows, cols, guard_times, target_row, target_col, bomb_time))
    return cases


def shortest_path(rows, cols, guard_times, target_row, target_col):
    node_count = rows * cols
    distances = [INF] * node_count
    queued = [False] * node_count
    distances[0] = guard_times[0]
    queue = deque([0])
    queued[0] = True
    while queue:
        node = queue.popleft()
        queued[node] = False
        row = node // cols
        col = node % cols
        for next_row, next_col in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
            if next_row < 0 or next_row >= rows or next_col < 0 or next_col >= cols:
                continue
            neighbor = next_row * cols + next_col
            candidate = distances[node] + guard_times[neighbor]
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                if not queued[neighbor]:
                    queue.append(neighbor)
                    queued[neighbor] = True
    return distances[(target_row - 1) * cols + (target_col - 1)]


def oracle(text):
    lines = []
    for rows, cols, guard_times, target_row, target_col, bomb_time in parse(text):
        needed = shortest_path(rows, cols, guard_times, target_row, target_col)
        if needed <= bomb_time:
            lines.append("YES")
            lines.append(str(bomb_time - needed))
        else:
            lines.append("NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1\n7\n1 1 7\n") == "YES\n0\n"
assert oracle("1\n1 2\n2 3\n1 2 5\n") == "YES\n0\n"
assert oracle("1\n2 2\n9 9 9 9\n2 2 10\n") == "NO\n"
assert shortest_path(4, 3, [2, 3, 2, 2, 5, 1, 5, 3, 1, 3, 1, 1], 4, 2) == 11


def render(cases):
    lines = [str(len(cases))]
    for rows, cols, guard_times, target_row, target_col, bomb_time in cases:
        lines.append(f"{rows} {cols}")
        for row in range(rows):
            lines.append(" ".join(str(value) for value in guard_times[row * cols:(row + 1) * cols]))
        lines.append(f"{target_row} {target_col} {bomb_time}")
    return "\n".join(lines) + "\n"


def block(rows, cols, guard_times, target_row, target_col, bomb_time):
    return (rows, cols, guard_times, target_row, target_col, bomb_time)


generator = random.Random(20261211)
MAX_CASES = []
for _ in range(20):
    guard = [generator.randint(0, 9) for _ in range(100 * 100)]
    MAX_CASES.append(block(100, 100, guard, generator.randint(1, 100),
                           generator.randint(1, 100), generator.randint(0, 20000)))
MAX_INPUT = render(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = render([block(100, 100, [0] * 10000, 100, 100, INT_MAX) for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BYTESE1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n0\n1 1 0\n",
    "1\n1 1\n9\n1 1 8\n",
    "1\n1 2\n0 0\n1 2 0\n",
    "1\n2 1\n1 2\n2 1 3\n",
    "1\n2 2\n1 2\n3 4\n2 2 7\n",
])
suite.add_many("03_boundary", [
    render([block(100, 100, [9] * 10000, 100, 100, 0)]),
    render([block(100, 100, [9] * 10000, 1, 1, 9)]),
    render([block(100, 100, [0] * 10000, 100, 100, 0)]),
    render([block(1, 1, [9], 1, 1, 9)]),
])
ascending = [(row * 100 + col) % 10 for row in range(100) for col in range(100)]
checkerboard = [9 if (row + col) % 2 else 0 for row in range(100) for col in range(100)]
suite.add_many("04_structured", [
    render([block(100, 100, ascending, 100, 100, 1000)]),
    render([block(100, 100, list(reversed(ascending)), 100, 100, 1000)]),
    render([block(100, 100, checkerboard, 50, 50, 500)]),
    render([block(100, 100, [5] * 10000, 50, 50, 5000)]),
])
barrier = [9 if col == 50 and row != 0 else 1 for row in range(100) for col in range(100)]
anti_dijkstra = [9 if (row * 7 + col * 13) % 3 else 1 for row in range(100) for col in range(100)]
suite.add_many("05_adversarial", [
    render([block(100, 100, barrier, 100, 100, 199)]),
    render([block(100, 100, anti_dijkstra, 100, 100, 900)]),
    render([block(100, 100, [9] * 10000, 100, 100, 1791)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        rows = rng.randint(1, 12)
        cols = rng.randint(1, 12)
        guard = [rng.randint(0, 9) for _ in range(rows * cols)]
        cases.append(block(rows, cols, guard, rng.randint(1, rows),
                           rng.randint(1, cols), rng.randint(0, rows * cols * 9)))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(10):
        for second in range(10):
            for bomb in (first + second - 1, first + second, first + second + 1):
                cases.append(block(1, 2, [first, second], 1, 2, max(0, bomb)))
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", render(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_huge_spares", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 3 \n 1  2  3 \n 1 3 10 \n",
    "1\r\n2 2\r\n1 2\r\n1 1\r\n2 2 10\r\n",
    "1\n1 3\n2\t2\t2\n1\t3\t6\n",
    "1 \n2 2 \n1 2 \n3 4 \n2 2 7 \n",
])
suite.add_many("11_state", [
    "2\n2 2\n1 2\n3 4\n2 2 7\n2 2\n1 2\n3 4\n2 2 100\n",
    "3\n1 1\n5\n1 1 5\n1 2\n5 5\n1 2 10\n1 1\n5\n1 1 5\n",
])
suite.add_many("12_numeric", [
    render([block(100, 100, [9] * 10000, 100, 100, INT_MAX)]),
    render([block(1, 1, [9], 1, 1, INT_MAX)]),
])
long_rng = random.Random(20261212)
LONG_CASES = []
for _ in range(20):
    guard = [long_rng.randint(0, 9) for _ in range(10000)]
    LONG_CASES.append(block(100, 100, guard, long_rng.randint(1, 100),
                            long_rng.randint(1, 100), long_rng.randint(0, 3000)))
suite.add("13_long_run", "twenty_full_cases", render(LONG_CASES))
suite.add("14_extreme", "combined_maxima", render(
    [block(100, 100, [value] * 10000, 100, 100, INT_MAX) for value in range(10) for _ in range(2)]))
suite.add("15_envelope", "no_final_newline", "1\n2 2\n1 2\n3 4\n2 2 7", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\n1\t2\n3\t4\n2\t2\t7\n")
suite.add("15_envelope", "leading_zeros", "1\n1 1\n0009\n001 001 0009\n")
suite.skip("16_recursion", "the heap-based Dijkstra is iterative, so no recursion depth exists")
suite.add("17_memory", "max_grid", render([block(100, 100, [8] * 10000, 50, 50, 1000)]))
suite.skip("18_precision", "all arithmetic is integer and the largest route sum is 90000")
suite.skip("19_collision", "no hash container is used; the heap orders plain integer pairs")
suite.add_many("20_heuristic_trap", [
    render([block(2, 3, [1, 9, 1, 1, 1, 1], 1, 3, 5)]),
    render([block(3, 3, [1, 9, 1, 1, 1, 1, 9, 9, 9], 1, 3, 6)]),
    render([block(2, 3, [1, 9, 1, 1, 1, 1], 1, 3, 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
