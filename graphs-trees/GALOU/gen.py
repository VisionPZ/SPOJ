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

SAMPLE = """4 3
...
.*.
.I.
...
4 4
....
.**.
.I..
..*.
0 0
"""

SAMPLE_EXPECTED = "\n...\n.).\n.(.\n...\n\n....\n.BB.\n.B..\n..F.\n"

NEIGHBORS = ((-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0))


def fast(grid):
    rows = len(grid)
    cols = len(grid[0])
    parity = [[-1] * cols for _ in range(rows)]
    result = [["."] * cols for _ in range(rows)]
    for sr in range(rows):
        for sc in range(cols):
            if grid[sr][sc] == "." or parity[sr][sc] != -1:
                continue
            parity[sr][sc] = 0
            component = [(sr, sc)]
            pending = [(sr, sc)]
            anchor = -1
            conflict = False
            while pending:
                r, c = pending.pop()
                if grid[r][c] == "I":
                    if anchor == -1:
                        anchor = parity[r][c]
                    elif anchor != parity[r][c]:
                        conflict = True
                for dr, dc in NEIGHBORS:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        continue
                    if grid[nr][nc] == ".":
                        continue
                    if parity[nr][nc] == -1:
                        parity[nr][nc] = parity[r][c] ^ 1
                        component.append((nr, nc))
                        pending.append((nr, nc))
                    elif parity[nr][nc] == parity[r][c]:
                        conflict = True
            for r, c in component:
                if anchor == -1:
                    result[r][c] = "F"
                elif conflict:
                    result[r][c] = "B"
                else:
                    result[r][c] = "(" if parity[r][c] == anchor else ")"
    return ["".join(row) for row in result]


def simulate(grid):
    rows = len(grid)
    cols = len(grid[0])
    tries = [[0] * cols for _ in range(rows)]
    pending = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "I":
                tries[r][c] = 1
                pending.append((r, c))
    while pending:
        r, c = pending.popleft()
        mask = tries[r][c]
        flipped = ((mask & 1) << 1) | ((mask >> 1) & 1)
        for dr, dc in NEIGHBORS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] == ".":
                continue
            merged = tries[nr][nc] | flipped
            if merged != tries[nr][nc]:
                tries[nr][nc] = merged
                pending.append((nr, nc))
    result = []
    for r in range(rows):
        row = ""
        for c in range(cols):
            if grid[r][c] == ".":
                row += "."
            elif tries[r][c] == 3:
                row += "B"
            elif tries[r][c] == 0:
                row += "F"
            elif tries[r][c] == 1:
                row += "("
            else:
                row += ")"
        result.append(row)
    return result


for trial in range(600):
    generator = random.Random(9100 + trial)
    rows = generator.randint(1, 5)
    cols = generator.randint(1, 5)
    grid = ["".join(generator.choice("..***I") for _ in range(cols)) for _ in range(rows)]
    assert fast(grid) == simulate(grid), grid


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        if rows == 0 and cols == 0:
            break
        grid = tokens[position:position + rows]
        position += rows
        lines.append("")
        lines.extend(simulate(grid))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = ""
    for grid in cases:
        text += f"{len(grid)} {len(grid[0])}\n"
        text += "\n".join(grid) + "\n"
    return text + "0 0\n"


def solid(rows, cols, char):
    return [char * cols for _ in range(rows)]


def put(grid, r, c, char):
    grid[r] = grid[r][:c] + char + grid[r][c + 1:]


def random_grid(rng, max_rows=100, max_cols=100, gear_chance=0.7, initial_chance=0.03):
    rows = rng.randint(1, max_rows)
    cols = rng.randint(1, max_cols)
    grid = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            if rng.random() >= gear_chance:
                row.append(".")
            elif rng.random() < initial_chance:
                row.append("I")
            else:
                row.append("*")
        grid.append("".join(row))
    return grid


generator = random.Random(20261215)
MAX_INPUT_CASES = [random_grid(generator, 100, 100, 0.85, 0.02) for _ in range(60)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

generator = random.Random(20261216)
MAX_OUTPUT_CASES = []
for _ in range(61):
    MAX_OUTPUT_CASES.append([
        "".join("I" if generator.random() < 0.01 else "*" for _ in range(100))
        for _ in range(100)
    ])
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GALOU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([["."]]),
    document([["*"]]),
    document([["I"]]),
    document(["I*"]),
    document(["I", "*"]),
    document(["I.*"]),
    document([["*"], ["I"]]),
])

suite.add_many("03_boundary", [
    document([["." * 100]]),
    document([solid(100, 1, "*")]),
    document([solid(100, 100, ".")]),
    document([solid(100, 100, "*")]),
    document([["I" + "*" * 99]]),
    document([["*" * 99 + "I"]]),
])

square = solid(2, 2, "*")
put(square, 0, 0, "I")
checker = ["".join("*" if (r + c) % 2 == 0 else "." for c in range(100)) for r in range(100)]
put(checker, 0, 0, "I")
centered = solid(100, 100, "*")
put(centered, 50, 50, "I")
stripes = ["".join("*" if c % 3 else "." for c in range(100)) for r in range(100)]
put(stripes, 10, 10, "I")
suite.add_many("04_structured", [
    document([square]),
    document([checker]),
    document([centered]),
    document([stripes]),
    document([solid(100, 100, "I")]),
])

triangle = solid(2, 2, ".")
put(triangle, 0, 0, "I")
put(triangle, 0, 1, "*")
put(triangle, 1, 0, "*")
ring = solid(5, 5, ".")
for r in range(5):
    for c in range(5):
        if r in (0, 4) or c in (0, 4):
            put(ring, r, c, "*")
put(ring, 0, 0, "I")
tail = solid(3, 12, "*")
put(tail, 1, 0, "I")
put(tail, 2, 1, ".")
put(tail, 2, 2, ".")
put(tail, 1, 1, ".")
put(tail, 0, 1, ".")
put(tail, 1, 2, ".")
put(tail, 2, 3, ".")
put(tail, 1, 3, ".")
put(tail, 0, 3, ".")
suite.add_many("05_adversarial", [
    document([triangle]),
    document([ring]),
    document([tail]),
    document([["II"]]),
    document([["I*I"]]),
    document([["I**I"]]),
    document([["I" * 100]]),
])

suite.random_cases(lambda rng, count: document(
    [random_grid(rng) for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=4)


def exhaustive_blocks():
    items = ["".join(chars) for chars in itertools.product(".*I", repeat=3)]
    for index in range(0, len(items), 9):
        yield f"row3_{index:02d}", document([[item] for item in items[index:index + 9]])
    items = ["".join(chars) for chars in itertools.product(".*", repeat=4)]
    for index in range(0, len(items), 8):
        yield f"square_{index:02d}", document(
            [[item[:2], item[2:]] for item in items[index:index + 8]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_dense_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "sixty_one_full_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4   3 \n...\n.*.\n.I.\n...\n0 0\n",
    "4 3\r\n...\r\n.*.\r\n.I.\r\n...\r\n0 0\r\n",
    "\n\n4 3\n...\n.*.\n.I.\n...\n\n0 0\n",
])
suite.add_many("11_state", [
    document([["I*"], ["I*"]]),
    document([solid(100, 100, "I"), ["I"]]),
    document([["I"], solid(100, 100, "I")]),
])
corner = solid(100, 100, ".")
put(corner, 99, 99, "I")
corner_max = solid(100, 100, "*")
put(corner_max, 99, 99, "I")
suite.add_many("12_numeric", [
    document([corner]),
    document([corner_max]),
    document([solid(100, 1, "I")]),
])
long_run = solid(50, 50, "*")
put(long_run, 0, 0, "I")
put(long_run, 49, 49, "I")
suite.add("13_long_run", "hundred_copies", document([long_run] * 100))
extreme = solid(100, 100, "*")
for r, c in ((0, 0), (0, 99), (99, 0), (99, 99), (50, 50)):
    put(extreme, r, c, "I")
suite.add("14_extreme", "combined_maxima", document([extreme]))
suite.add("15_envelope", "no_terminator", "1 1\nI\n", raw=True)
suite.add("15_envelope", "tabs", "1\t1\nI\n0\t0\n", raw=True)
suite.add("15_envelope", "crlf", "1 1\r\nI\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 1 \nI  \n0 0 \n", raw=True)
suite.add("15_envelope", "leading_zeros", "01 01\nI\n00 00\n", raw=True)
snake = solid(100, 100, "*")
put(snake, 0, 0, "I")
suite.add("16_recursion", "full_snake", document([snake]))
memory_cases = []
generator = random.Random(7717)
for _ in range(20):
    memory_cases.append(random_grid(generator, 100, 100, 0.9, 0.01))
suite.add("17_memory", "twenty_full_grids", document(memory_cases))
suite.skip("18_precision", "the algorithm only tracks parity bits and grid indices, with no numeric arithmetic")
suite.skip("19_collision", "no hashing or keyed containers are used; states live in fixed grid arrays")
even_square = solid(2, 2, "*")
put(even_square, 1, 1, "I")
trap_tail = solid(4, 20, "*")
put(trap_tail, 0, 0, "I")
put(trap_tail, 2, 1, ".")
put(trap_tail, 2, 2, ".")
put(trap_tail, 1, 1, ".")
put(trap_tail, 0, 1, ".")
put(trap_tail, 1, 2, ".")
put(trap_tail, 2, 3, ".")
put(trap_tail, 1, 3, ".")
put(trap_tail, 0, 3, ".")
suite.add_many("20_heuristic_trap", [
    document([even_square]),
    document([["I", "*", "I"]]),
    document([["I", "I"]]),
    document([trap_tail]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
