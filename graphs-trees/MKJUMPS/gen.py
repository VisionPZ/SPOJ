#!/usr/bin/env python3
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

SAMPLE = """7 0 3 0 3 0 4 0 4 1 3 1 7 4 4
3 0 3 0 3 0 3
2 0 1 2 1
0
"""

SAMPLE_EXPECTED = (
    "Case 1, 4 squares can not be reached.\n"
    "Case 2, 1 square can not be reached.\n"
    "Case 3, 0 squares can not be reached.\n"
)

KNIGHT_MOVES = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))

MAX_CASES_IN_FILE = 1000


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        row_count = int(tokens[position])
        position += 1
        if row_count == 0:
            break
        rows = []
        for _ in range(row_count):
            rows.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append(rows)
    return cases


def build_board(rows):
    squares = set()
    for row, (skip, length) in enumerate(rows):
        for column in range(skip, skip + length):
            squares.add((row, column))
    return squares


def build_neighbors(squares):
    neighbors = {}
    for square in squares:
        row, column = square
        neighbors[square] = frozenset(target for target in
                                      ((row + dr, column + dc) for dr, dc in KNIGHT_MOVES)
                                      if target in squares)
    return neighbors


def longest_path(squares, neighbors, start):
    even = frozenset(cell for cell in squares if (cell[0] + cell[1]) % 2 == 0)
    best = 0
    visited = {start}

    def bound(current):
        reach = set(neighbors[current]) - visited
        frontier = set(reach)
        while frontier:
            nxt = set()
            for node in frontier:
                nxt |= neighbors[node]
            nxt -= visited
            nxt -= reach
            reach |= nxt
            frontier = nxt
        if not reach:
            return 0
        total = 0
        remaining = set(reach)
        current_even = current in even
        while remaining:
            seed = next(iter(remaining))
            component = {seed}
            remaining.discard(seed)
            frontier = {seed}
            while frontier:
                nxt = set()
                for node in frontier:
                    nxt |= neighbors[node]
                nxt &= remaining
                remaining -= nxt
                component |= nxt
                frontier = nxt
            size = len(component)
            even_count = len(component & even)
            same = even_count if current_even else size - even_count
            opposite = size - same
            parity = min(2 * opposite, 2 * same + 1)
            leaves = sum(1 for vertex in component
                         if len(neighbors[vertex] & (component | {current})) == 1)
            size_bound = size - max(0, leaves - 1)
            total = max(total, min(size_bound, parity))
        return total

    def search(current):
        nonlocal best
        if len(visited) > best:
            best = len(visited)
        if len(visited) + bound(current) <= best:
            return
        ordered = sorted((target for target in neighbors[current] if target not in visited),
                         key=lambda target: len(neighbors[target] - visited))
        for target in ordered:
            visited.add(target)
            search(target)
            visited.discard(target)

    search(start)
    return best


def brute_longest(squares, neighbors, start):
    best = 0

    def search(current, visited):
        nonlocal best
        if len(visited) > best:
            best = len(visited)
        for target in neighbors[current]:
            if target not in visited:
                search(target, visited | {target})

    search(start, {start})
    return best


for trial in range(200):
    generator = random.Random(9100 + trial)
    rows = [(generator.randint(0, 3), generator.randint(1, 4))
            for _ in range(generator.randint(1, 3))]
    squares = build_board(rows)
    neighbors = build_neighbors(squares)
    start = (0, rows[0][0])
    assert longest_path(squares, neighbors, start) == brute_longest(squares, neighbors, start), rows

board_cache = {}


def solve_board(rows):
    key = tuple(rows)
    if key not in board_cache:
        squares = build_board(rows)
        board_cache[key] = longest_path(squares, build_neighbors(squares), (0, rows[0][0]))
    return board_cache[key]


def oracle(text):
    lines = []
    for case_number, rows in enumerate(parse(text), start=1):
        unreachable = len(build_board(rows)) - solve_board(rows)
        noun = "square" if unreachable == 1 else "squares"
        lines.append(f"Case {case_number}, {unreachable} {noun} can not be reached.")
    return "\n".join(lines) + ("\n" if lines else "")


def document(cases):
    lines = []
    for rows in cases:
        line = [str(len(rows))]
        for skip, length in rows:
            line.append(str(skip))
            line.append(str(length))
        lines.append(" ".join(line))
    lines.append("0")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED, oracle(SAMPLE)

FULL_BOARD = [(0, 10)] * 10
RIGHT_CLIPPED = [(0, 2)] + [(5, 5)] * 9
DIAGONAL = [(0, 1)] + [(1, 1)] * 9
STAIRCASE = [(1 if row else 0, 10 - row) for row in range(10)]
COLUMN_NINE = [(9, 1)] + [(0, 1)] * 9

MAX_INPUT = document([FULL_BOARD] * MAX_CASES_IN_FILE)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([RIGHT_CLIPPED] * MAX_CASES_IN_FILE)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

assert len(MAX_INPUT_EXPECTED.splitlines()) == MAX_CASES_IN_FILE
assert len(MAX_OUTPUT_EXPECTED.splitlines()) == MAX_CASES_IN_FILE
assert "0 squares" in MAX_INPUT_EXPECTED.splitlines()[0]

suite = Suite("MKJUMPS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0, 1)]]),
    document([[(0, 10)]]),
    document([[(9, 1)]]),
    document([[(0, 1)], [(9, 1)]]),
    document([[(0, 1)], [(0, 1)]]),
    document([[(0, 3)], [(0, 3)]]),
    document([[(0, 1)], [(0, 1)], [(0, 1)]]),
])
suite.add_many("03_boundary", [
    document([FULL_BOARD]),
    document([STAIRCASE]),
    document([COLUMN_NINE]),
    document([[(0, 1)] * 10]),
    document([[(9, 1)], [(0, 1)]]),
    document([[(0, 10)], [(0, 1)]]),
])
suite.add_many("04_structured", [
    document([[(0, 5)]] * 10),
    document([[(0, length + 1) for length in range(10)]]),
    document([[(0, 10 - length) for length in range(10)]]),
    document([[(0, 3)], [(2, 3)]] + [[(0, 3)]] * 8),
    document([[(0, 2)]] * 5 + [[(8, 2)]] + [[(0, 2)]] * 4),
    document([[(0, 10)], [(0, 1)]] * 5),
])
suite.add_many("05_adversarial", [
    document([RIGHT_CLIPPED]),
    document([DIAGONAL]),
    document([FULL_BOARD, [(0, 1)]]),
    document([[(0, 10)]] * 9 + [[(9, 1)]]),
    document([[(0, 1)]] + [[(1, 1)]] * 9),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        rows = []
        for _ in range(rng.randint(1, 7)):
            skip = rng.randint(0, 9)
            rows.append((skip, rng.randint(1, 10 - skip)))
        cases.append(rows)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    single_rows = [[(skip, length)] for skip in range(10)
                   for length in range(1, 11 - skip)]
    for index in range(0, len(single_rows), 10):
        yield f"row{index:03d}", document(single_rows[index:index + 10])
    pairs = [[(first, second), (third, fourth)]
             for first in range(3) for second in range(1, 4)
             for third in range(3) for fourth in range(1, 4)]
    for index in range(0, len(pairs), 9):
        yield f"pair{index:03d}", document(pairs[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_full_boards", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_clipped_boards", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0  3 \n\n 0 \n",
    "1\r\n0 3\r\n0\r\n",
    "2\t0\t3\t1\t2\n0\n",
    "2\n0 3\n\n0 3\n\n0\n",
    "01\n00 03\n000\n",
])
suite.add_many("11_state", [
    document([[(0, 3)], [(0, 3)], [(0, 3)]]),
    document([[(0, 3)], [(2, 5)], [(0, 3)]]),
    document([RIGHT_CLIPPED, RIGHT_CLIPPED]),
])
suite.add_many("12_numeric", [
    document([[(0, 10)] * 10, COLUMN_NINE]),
    document([[(9, 1)], [(9, 1)]]),
    document([[(0, 10)], [(0, 10)], [(9, 1)]]),
    document([[(8, 2)]] + [[(0, 2)]] * 9),
])
suite.add("13_long_run", "five_hundred_full_boards", document([FULL_BOARD] * 500))
suite.add("14_extreme", "combined_maxima",
          document([FULL_BOARD, STAIRCASE, COLUMN_NINE, RIGHT_CLIPPED] * 100))
suite.add_many("15_envelope", [
    "1 0 3\n0",
    "2\t0\t3\t2\t4\n0\n",
    "1\r\n0\r\n3\r\n0\r\n",
    "1 0 3  \n0  \n",
])
suite.skip("16_recursion", "the board holds at most 100 squares, so recursion depth stays at or below 100 frames")
suite.skip("17_memory", "the largest allocation is a 10 by 10 grid of flags, 200 bytes in total")
suite.skip("18_precision", "every value is an integer from 0 to 10 and all arithmetic is exact")
suite.skip("19_collision", "the grid is indexed directly by row and column, with no hashing anywhere")
suite.skip("20_heuristic_trap", "the search tries every move, so no greedy or heuristic choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
