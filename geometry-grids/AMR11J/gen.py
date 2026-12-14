#!/usr/bin/env python3
import random
import string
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

SAMPLE = """5
3 5
#####
a...b
#####
3 4
####
a..b
####
3 3
#c#
a.b
#d#
3 3
#c#
...
a.b
3 5
.....
.#.#.
a...b
"""

SAMPLE_EXPECTED = (
    "#####\naa*bb\n#####\n\n"
    "####\naabb\n####\n\n"
    "#c#\na*b\n#d#\n\n"
    "#c#\nacb\na*b\n\n"
    "aa*bb\na#.#b\naa*bb\n\n"
)

STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def solve_case(rows, cols, grid):
    size = rows * cols
    distance = [-1] * size
    owner = [0] * size
    pending = deque()
    for row in range(rows):
        line = grid[row]
        base = row * cols
        for col in range(cols):
            cell = line[col]
            if 'a' <= cell <= 'z':
                index = base + col
                distance[index] = 0
                owner[index] = cell
                pending.append(index)
    while pending:
        index = pending.popleft()
        current = owner[index]
        if current == '*':
            continue
        row, col = divmod(index, cols)
        next_distance = distance[index] + 1
        for step_row, step_col in STEPS:
            next_row = row + step_row
            next_col = col + step_col
            if next_row < 0 or next_row >= rows or next_col < 0 or next_col >= cols:
                continue
            if grid[next_row][next_col] == '#':
                continue
            next_index = next_row * cols + next_col
            if distance[next_index] == -1:
                distance[next_index] = next_distance
                owner[next_index] = current
                pending.append(next_index)
            elif distance[next_index] == next_distance and owner[next_index] != current:
                owner[next_index] = '*'
    lines = []
    for row in range(rows):
        line = grid[row]
        base = row * cols
        cells = []
        for col in range(cols):
            cell = line[col]
            if cell == '#':
                cells.append('#')
            elif 'a' <= cell <= 'z':
                cells.append(cell)
            elif distance[base + col] == -1:
                cells.append('.')
            else:
                cells.append(owner[base + col])
        lines.append("".join(cells) + "\n")
    lines.append("\n")
    return lines


def brute_case(rows, cols, grid):
    cells = [list(row) for row in grid]
    while True:
        claims = {}
        for row in range(rows):
            for col in range(cols):
                cell = cells[row][col]
                if 'a' <= cell <= 'z':
                    for step_row, step_col in STEPS:
                        next_row = row + step_row
                        next_col = col + step_col
                        if (0 <= next_row < rows and 0 <= next_col < cols and
                                cells[next_row][next_col] == '.'):
                            claims.setdefault((next_row, next_col), set()).add(cell)
        if not claims:
            break
        for (row, col), civilizations in claims.items():
            cells[row][col] = '*' if len(civilizations) > 1 else next(iter(civilizations))
    return ["".join(row) + "\n" for row in cells] + ["\n"]


for trial in range(300):
    generator = random.Random(9700 + trial)
    rows = generator.randint(1, 6)
    cols = generator.randint(1, 6)
    alphabet = "ab.#."
    grid = ["".join(generator.choice(alphabet) for _ in range(cols))
            for _ in range(rows)]
    assert solve_case(rows, cols, grid) == brute_case(rows, cols, grid), grid


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    parts = []
    for _ in range(case_count):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        grid = tokens[position:position + rows]
        position += rows
        parts.extend(solve_case(rows, cols, grid))
    return "".join(parts)


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    parts = [f"{len(cases)}\n"]
    for rows, cols, grid in cases:
        parts.append(f"{rows} {cols}\n")
        for row in grid:
            parts.append(row + "\n")
    return "".join(parts)


def blank_grid(rows, cols):
    return ["." * cols for _ in range(rows)]


def place(grid, positions):
    cells = [list(row) for row in grid]
    for letter, row, col in positions:
        cells[row][col] = letter
    return ["".join(row) for row in cells]


def random_grid(rng, rows, cols, wall_probability, letter_count):
    letters = rng.sample(string.ascii_lowercase, min(letter_count, 26))
    cells = [["#" if rng.random() < wall_probability else "." for _ in range(cols)]
             for _ in range(rows)]
    free = [(row, col) for row in range(rows) for col in range(cols)
            if cells[row][col] == "."]
    rng.shuffle(free)
    for letter, (row, col) in zip(letters, free):
        cells[row][col] = letter
    return ["".join(row) for row in cells]


def snake_grid(rows, cols, letters):
    cells = []
    for row in range(rows):
        if row % 2 == 0:
            cells.append(["."] * cols)
        else:
            line = ["#"] * cols
            line[cols - 1 if row % 4 == 1 else 0] = "."
            cells.append(line)
    for letter, row, col in letters:
        cells[row][col] = letter
    return ["".join(line) for line in cells]


generator = random.Random(20261214)

MAX_INPUT = document([
    (500, 500, place(blank_grid(500, 500), [("a", 0, 0), ("b", 499, 499)])),
    (500, 500, random_grid(generator, 500, 500, 0.25, 26)),
    (500, 500, snake_grid(500, 500, [("a", 0, 0), ("b", 499, 0)])),
    (500, 500, random_grid(generator, 500, 500, 0.40, 26)),
    (500, 500, place(blank_grid(500, 500),
                     [("a", 250, 250), ("b", 0, 499), ("c", 499, 0)])),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([
    (500, 500, place(blank_grid(500, 500), [(string.ascii_lowercase[index],
                                            index * 100, index * 100)]))
    for index in range(5)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AMR11J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, ["#"])]),
    document([(1, 1, ["."])]),
    document([(1, 1, ["a"])]),
    document([(1, 2, ["a."]), (2, 1, ["a", "."]), (2, 2, ["a#", "#b"])]),
])
suite.add_many("03_boundary", [
    document([(1, 500, ["a" + "." * 499])]),
    document([(500, 1, ["b"] + ["."] * 499)]),
    document([(500, 500, place(blank_grid(500, 500), [("c", 0, 0)]))]),
    document([(499, 500, blank_grid(499, 500))]),
])
checker = ["#." * 5 if row % 2 == 0 else ".#" * 5 for row in range(10)]
checker = place(checker, [("a", 0, 1), ("b", 9, 8)])
suite.add_many("04_structured", [
    document([(1, 26, [string.ascii_lowercase])]),
    document([(1, 26, [string.ascii_lowercase[::-1]])]),
    document([(2, 13, [string.ascii_lowercase[:13], string.ascii_lowercase[13:]])]),
    document([(10, 10, checker)]),
    document([(8, 8, ["########"] * 8)]),
])
barrier = [list("." * 500) for _ in range(500)]
for row in range(500):
    if row != 250:
        barrier[row][250] = "#"
barrier = place(["".join(row) for row in barrier], [("a", 250, 0), ("b", 250, 499)])
suite.add_many("05_adversarial", [
    document([(500, 500, place(blank_grid(500, 500), [("a", 0, 0), ("b", 499, 499)]))]),
    document([(500, 500, place(blank_grid(500, 500),
                               [("a", 0, 0), ("b", 0, 499), ("c", 499, 0), ("d", 499, 499)]))]),
    document([(1, 500, ["a" + "." * 497 + "b."])]),
    document([(500, 500, barrier)]),
    document([(500, 500, random_grid(generator, 500, 500, 0.45, 12))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(min(count, 5)):
        rows = rng.randint(1, 60)
        cols = rng.randint(1, 60)
        wall = rng.choice([0.0, 0.05, 0.2, 0.35])
        cases.append((rows, cols, random_grid(rng, rows, cols, wall, rng.randint(1, 8))))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    items = []
    for cell in ("a", ".", "#"):
        items.append((1, 1, [cell]))
    for first in "ab.#":
        for second in "ab.#":
            items.append((1, 2, [first + second]))
    for first in "a.#":
        for second in "a.#":
            for third in "a.#":
                for fourth in "a.#":
                    items.append((2, 2, [first + second, third + fourth]))
    for index in range(0, len(items), 5):
        yield f"g{index:03d}", document(items[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_open_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 5 \n#####\na...b\n#####\n",
    "1\r\n3 5\r\n#####\r\na...b\r\n#####\r\n",
    "2\n1 1\na\n\n1 1\nb\n",
    "1\n3\t5\n#####\na...b\n#####\n",
    "1\n3 5\n##### \na...b \n##### \n",
])
suite.add_many("11_state", [
    document([(3, 3, ["a..", "...", "..b"]), (3, 3, ["a..", "...", "..b"])]),
    document([(3, 3, ["a..", "...", "..b"]), (1, 1, ["#"])]),
    document([(1, 3, ["a.b"]), (1, 3, ["c.d"])]),
])
suite.add("12_numeric", "mixed_extremes", document([
    (1, 1, ["a"]),
    (1, 500, ["." * 499 + "a"]),
    (500, 1, ["b"] + ["."] * 499),
    (500, 500, place(blank_grid(500, 500), [("c", 499, 499)])),
    (2, 2, ["a#", "#b"]),
]))
suite.add("13_long_run", "five_snakes", document([
    (500, 500, snake_grid(500, 500, [("a", 0, 0), ("b", 499, 0)])),
    (500, 500, snake_grid(500, 500, [("a", 0, 499), ("b", 499, 0)])),
    (500, 500, snake_grid(500, 500, [("a", 0, 0), ("b", 0, 499)])),
    (500, 500, snake_grid(500, 500, [("a", 1, 499), ("b", 499, 0)])),
    (500, 500, snake_grid(500, 500, [("a", 0, 0), ("b", 1, 499)])),
]))
suite.add("14_extreme", "combined_maxima", document([
    (500, 500, random_grid(generator, 500, 500, 0.30, 26)),
    (500, 500, place(blank_grid(500, 500),
                     [("a", 0, 0), ("b", 0, 499), ("c", 499, 0), ("d", 499, 499)])),
    (500, 500, snake_grid(500, 500, [("x", 0, 0), ("y", 0, 499)])),
    (500, 500, random_grid(generator, 500, 500, 0.10, 26)),
    (500, 500, random_grid(generator, 500, 500, 0.50, 26)),
]))
suite.add("15_envelope", "no_final_newline", "1\n3 5\n#####\na...b\n#####", raw=True)
suite.add("15_envelope", "leading_zero", "01\n03 05\n#####\na...b\n#####\n")
suite.add("15_envelope", "blank_lines", "2\n1 1\na\n\n\n1 1\nb\n")
suite.add("16_recursion", "deep_snake", document([(500, 500, snake_grid(500, 500, [("a", 0, 0)]))]))
memory_cases = []
for index in range(5):
    memory_cases.append((500, 500, place(
        blank_grid(500, 500),
        [(string.ascii_lowercase[k], (k * 19) % 500, (k * 31 + index * 11) % 500)
         for k in range(26)])))
suite.add("17_memory", "five_open_grids", document(memory_cases))
suite.add_many("20_heuristic_trap", [
    document([(1, 3, ["a.b"])]),
    document([(3, 3, ["a..", "...", "..b"])]),
    document([(3, 3, ["..b", "...", "a.."])]),
    document([(5, 5, ["a....", ".....", ".....", ".....", "....b"])]),
])
suite.skip("18_precision", "the algorithm is an exact integer BFS with no floating point")
suite.skip("19_collision", "no hashing or keyed containers are used by the algorithm")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
