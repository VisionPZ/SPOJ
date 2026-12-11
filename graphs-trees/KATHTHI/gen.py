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

SAMPLE = "4\n2 2\naa\naa\n2 3\nabc\ndef\n6 6\nakaccc\naaacfc\namdfcc\naokhdd\nzyxwdp\nzyxwdd\n5 5\nabbbc\nabacc\naaacc\naefci\ncdgdd\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        rows, columns = int(tokens[position]), int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        cases.append((rows, columns, grid))
    return cases


def dijkstra(rows, columns, grid):
    infinity = 10 ** 9
    best = [[infinity] * columns for _ in range(rows)]
    best[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        cost, row, column = heapq.heappop(heap)
        if cost != best[row][column]:
            continue
        if row == rows - 1 and column == columns - 1:
            return cost
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = row + dr, column + dc
            if not (0 <= nr < rows and 0 <= nc < columns):
                continue
            step = 0 if grid[nr][nc] == grid[row][column] else 1
            candidate = cost + step
            if candidate < best[nr][nc]:
                best[nr][nc] = candidate
                heapq.heappush(heap, (candidate, nr, nc))
    return best[rows - 1][columns - 1]


def zero_one_bfs(rows, columns, grid):
    infinity = 10 ** 9
    best = [[infinity] * columns for _ in range(rows)]
    best[0][0] = 0
    pending = deque([(0, 0)])
    while pending:
        row, column = pending.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = row + dr, column + dc
            if not (0 <= nr < rows and 0 <= nc < columns):
                continue
            step = 0 if grid[nr][nc] == grid[row][column] else 1
            candidate = best[row][column] + step
            if candidate < best[nr][nc]:
                best[nr][nc] = candidate
                if step == 0:
                    pending.appendleft((nr, nc))
                else:
                    pending.append((nr, nc))
    return best[rows - 1][columns - 1]


def oracle(text):
    lines = []
    for rows, columns, grid in parse(text):
        value = (dijkstra(rows, columns, grid) if rows * columns <= 20000
                 else zero_one_bfs(rows, columns, grid))
        lines.append(str(value))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n3\n2\n2\n"

for trial in range(120):
    generator = random.Random(1200 + trial)
    rows, columns = generator.randint(2, 6), generator.randint(2, 6)
    grid = ["".join(generator.choice("abcd") for _ in range(columns)) for _ in range(rows)]
    assert dijkstra(rows, columns, grid) == zero_one_bfs(rows, columns, grid), grid


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{rows} {columns}\n" + "".join(row + "\n" for row in grid)
        for rows, columns, grid in cases)


def random_grid(generator, rows, columns, alphabet="abc"):
    return ["".join(generator.choice(alphabet) for _ in range(columns)) for _ in range(rows)]


generator = random.Random(20261210)
MAX_CASES = [(1000, 1000, random_grid(generator, 1000, 1000, "abcdefghij")),
             (1000, 1000, ["a" * 1000] * 1000),
             (100, 100, random_grid(generator, 100, 100))]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, 1000, ["z" * 1000] * 1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KATHTHI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2, ["aa", "aa"])]),
    document([(2, 2, ["ab", "ba"])]),
    document([(2, 2, ["ab", "cd"])]),
    document([(3, 3, ["abc", "def", "ghi"])]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000, ["a" * 1000] * 1000)]),
    document([(2, 1000, ["ab" * 500, "ba" * 500])]),
    document([(1000, 2, ["ab"] * 500 + ["ba"] * 500)]),
])
suite.add_many("04_structured", [
    document([(100, 100, ["".join("ab"[(row + column) % 2] for column in range(100))
                           for row in range(100)])]),
    document([(100, 100, ["a" * 100] * 50 + ["b" * 100] * 50)]),
    document([(100, 100, [str((row % 9) + 1) * 100 for row in range(100)])]),
])
suite.add_many("05_adversarial", [
    document([(10, 10, ["a" * 10] * 10)]),
    document([(10, 10, ["ab" * 5] * 10)]),
    document([(2, 2, ["az", "za"])]),
])


def random_block(rng, count):
    rows, columns = rng.randint(2, 10), rng.randint(2, 10)
    return document([(rows, columns, random_grid(rng, rows, columns))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for cells in itertools.product("ab", repeat=6):
        cases.append((2, 3, ["".join(cells[:3]), "".join(cells[3:])]))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "uniform_grid", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n ab \n ba \n",
    "1\r\n2 2\r\nab\r\nba\r\n",
])
suite.add_many("11_state", [
    document([(2, 2, ["aa", "aa"]), (2, 2, ["aa", "aa"])]),
    document([(2, 2, ["aa", "aa"]), (2, 2, ["ab", "ba"])]),
])
suite.add("12_numeric", "single_letter_grids",
          document([(2, 2, ["az", "za"]), (3, 3, ["a" * 3] * 3)]))
suite.add("13_long_run", "uniform_large", document([(1000, 1000, ["b" * 1000] * 1000)]))
suite.add("14_extreme", "alternating_large",
          document([(1000, 1000, ["ab" * 500] * 1000)]))
suite.add("15_envelope", "no_final_newline", "1\n2 2\nab\nba", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\nab\nba\n")
suite.skip("16_recursion", "the 0-1 breadth-first search is iterative")
suite.skip("17_memory", "a thousand by thousand distance grid")
suite.skip("18_precision", "guard counts are small exact integers")
suite.skip("19_collision", "cells are indexed directly by row and column")
suite.skip("20_heuristic_trap", "the 0-1 breadth-first search is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
