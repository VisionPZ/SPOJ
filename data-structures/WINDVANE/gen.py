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

DIRECTIONS = "NESW"

SAMPLE = """5 5
ESWNE
NWWWN
EEESE
SSWSN
SNWEN
5
C 2 1 4 1 1
D 3 1
D 3 3
C 2 1 5 2 0
D 3 1
"""


def rotate(cell, steps):
    return DIRECTIONS[(DIRECTIONS.index(cell) + steps) % 4]


def matrix_chars(tokens, position, count):
    chars = []
    while len(chars) < count:
        chars.extend(tokens[position])
        position += 1
    return chars, position


def brute(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    cells, position = matrix_chars(tokens, 2, rows * cols)
    grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
    command_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(command_count):
        command = tokens[position]
        position += 1
        if command == "C":
            x1 = int(tokens[position])
            y1 = int(tokens[position + 1])
            x2 = int(tokens[position + 2])
            y2 = int(tokens[position + 3])
            direction = int(tokens[position + 4])
            position += 5
            steps = 1 if direction == 0 else -1
            for row in range(x1 - 1, x2):
                for col in range(y1 - 1, y2):
                    grid[row][col] = rotate(grid[row][col], steps)
        else:
            x = int(tokens[position])
            y = int(tokens[position + 1])
            position += 2
            lines.append(grid[x - 1][y - 1])
    return "\n".join(lines) + ("\n" if lines else "")


def oracle(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    initial, position = matrix_chars(tokens, 2, rows * cols)
    command_count = int(tokens[position])
    position += 1
    stride = cols + 2
    tree = [0] * ((rows + 2) * stride)
    lines = []

    def add(x, y, delta):
        i = x
        while i <= rows + 1:
            base = i * stride
            j = y
            while j <= cols + 1:
                tree[base + j] += delta
                j += j & -j
            i += i & -i

    def query(x, y):
        total = 0
        i = x
        while i > 0:
            base = i * stride
            j = y
            while j > 0:
                total += tree[base + j]
                j -= j & -j
            i -= i & -i
        return total

    for _ in range(command_count):
        command = tokens[position]
        position += 1
        if command == "C":
            x1 = int(tokens[position])
            y1 = int(tokens[position + 1])
            x2 = int(tokens[position + 2])
            y2 = int(tokens[position + 3])
            direction = int(tokens[position + 4])
            position += 5
            delta = 1 if direction == 0 else -1
            add(x1, y1, delta)
            add(x1, y2 + 1, -delta)
            add(x2 + 1, y1, -delta)
            add(x2 + 1, y2 + 1, delta)
        else:
            x = int(tokens[position])
            y = int(tokens[position + 1])
            position += 2
            shift = query(x, y) % 4
            base = DIRECTIONS.index(initial[(x - 1) * cols + (y - 1)])
            lines.append(DIRECTIONS[(base + shift) % 4])
    return "\n".join(lines) + ("\n" if lines else "")


for trial in range(200):
    generator = random.Random(9700 + trial)
    rows = generator.randint(1, 5)
    cols = generator.randint(1, 5)
    grid = ["".join(generator.choice(DIRECTIONS) for _ in range(cols)) for _ in range(rows)]
    commands = []
    for _ in range(generator.randint(1, 12)):
        if generator.random() < 0.5:
            x1 = generator.randint(1, rows)
            x2 = generator.randint(x1, rows)
            y1 = generator.randint(1, cols)
            y2 = generator.randint(y1, cols)
            commands.append(f"C {x1} {y1} {x2} {y2} {generator.randint(0, 1)}")
        else:
            commands.append(f"D {generator.randint(1, rows)} {generator.randint(1, cols)}")
    text = (f"{rows} {cols}\n" + "".join(row + "\n" for row in grid)
            + f"{len(commands)}\n" + "".join(command + "\n" for command in commands))
    assert oracle(text) == brute(text), text

assert oracle(SAMPLE) == "N\nE\nE\n"


def document(rows, cols, grid, commands):
    text = f"{rows} {cols}\n"
    for row in grid:
        text += row + "\n"
    text += f"{len(commands)}\n"
    for command in commands:
        text += command + "\n"
    return text


def random_grid(generator, rows, cols):
    return ["".join(generator.choice(DIRECTIONS) for _ in range(cols)) for _ in range(rows)]


generator = random.Random(20261214)
MAX_GRID = random_grid(generator, 1000, 1000)
MAX_COMMANDS = ["C 1000 1000 1000 1000 0" for _ in range(10000)]
MAX_INPUT = document(1000, 1000, MAX_GRID, MAX_COMMANDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

QUERY_GRID = ["N" * 1000 for _ in range(1000)]
MAX_OUT_COMMANDS = [f"D {1000 - index % 1000} {1 + index % 1000}" for index in range(10000)]
MAX_OUTPUT = document(1000, 1000, QUERY_GRID, MAX_OUT_COMMANDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WINDVANE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(1, 1, ["N"], ["D 1 1"]),
    document(1, 1, ["S"], ["C 1 1 1 1 0", "D 1 1"]),
    document(1, 1, ["W"], ["C 1 1 1 1 1", "D 1 1"]),
    document(1, 2, ["NE"], ["C 1 1 1 2 0", "D 1 1", "D 1 2"]),
    document(2, 1, ["S", "N"], ["C 1 1 2 1 1", "D 1 1", "D 2 1"]),
])

suite.add_many("03_boundary", [
    document(1000, 1000, ["E" * 1000 for _ in range(1000)],
             ["C 1 1 1000 1000 0", "D 1 1", "D 1000 1000", "D 1 1000", "D 1000 1"]),
    document(1, 1000, ["NSEW" * 250], ["D 1 1", "D 1 1000", "C 1 1 1 1000 1", "D 1 500"]),
    document(1000, 1, ["N" for _ in range(1000)], ["D 1000 1", "C 1 1 1000 1 0", "D 500 1"]),
    document(2, 2, ["NS", "EW"], ["C 1 1 2 2 0", "C 2 2 2 2 1", "D 1 1", "D 2 2"]),
])

suite.add_many("04_structured", [
    document(10, 10, ["N" * 10 for _ in range(10)],
             [f"C {row} 1 {row} 10 0" for row in range(1, 11)] + ["D 5 5", "D 10 10"]),
    document(6, 6, ["NESW" * 1 + "NE" if row % 2 == 0 else "SWNE" * 1 + "SW" for row in range(6)],
             ["C 1 1 6 6 1", "D 1 1", "D 6 6"]),
    document(8, 8, ["N" * 8 for _ in range(8)],
             [f"C {index} {index} {index} {index} 0" for index in range(1, 9)] + ["D 8 8"]),
    document(5, 5, ["S" * 5 for _ in range(5)],
             ["C 1 1 5 5 1", "C 1 1 5 5 1", "D 3 3", "C 2 2 4 4 0", "D 3 3"]),
])

suite.add_many("05_adversarial", [
    document(1000, 1000, ["W" * 1000 for _ in range(1000)],
             ["C 1 1 1000 1000 0", "C 1 1 1000 1000 0", "C 1 1 1000 1000 0",
              "D 1 1", "D 1000 1000", "D 500 500"]),
    document(1000, 1000, ["N" * 1000 for _ in range(1000)],
             ["C 1 1 1 1 0", "C 1000 1000 1000 1000 1", "D 1 1", "D 1000 1000"]),
    document(7, 9, ["E" * 9 for _ in range(7)],
             ["C 1 1 7 9 0", "C 2 2 6 8 1", "C 3 3 5 7 0", "C 4 4 4 6 1", "D 4 4", "D 1 1", "D 7 9"]),
    document(1000, 1000, ["S" * 1000 for _ in range(1000)],
             ["C 1 1000 1000 1000 0", "C 1000 1 1000 1000 1", "D 1000 1000", "D 1 1"]),
])


def random_block(rng, count):
    rows = rng.randint(1, 8)
    cols = rng.randint(1, 8)
    grid = random_grid(rng, rows, cols)
    commands = []
    for _ in range(rng.randint(1, count)):
        if rng.random() < 0.6:
            x1 = rng.randint(1, rows)
            x2 = rng.randint(x1, rows)
            y1 = rng.randint(1, cols)
            y2 = rng.randint(y1, cols)
            commands.append(f"C {x1} {y1} {x2} {y2} {rng.randint(0, 1)}")
        else:
            commands.append(f"D {rng.randint(1, rows)} {rng.randint(1, cols)}")
    return document(rows, cols, grid, commands)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for cell in DIRECTIONS:
        for first in (0, 1):
            for second in (0, 1):
                cases.append(document(1, 1, [cell],
                                      [f"C 1 1 1 1 {first}", f"C 1 1 1 1 {second}",
                                       "D 1 1", "D 1 1"]))
    for row in range(1, 4):
        for col in range(1, 4):
            cases.append(document(3, 3, ["N" * 3 for _ in range(3)],
                                  [f"C 1 1 {row} {col} 0", f"D {row} {col}"]))
    for index, case in enumerate(cases):
        yield f"g{index:03d}", case


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_grid_changes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "2 2\n N E \n S W \n2\n D 1 1 \n C 1 1 2 2 0 \n",
    "1 1\r\nN\r\n1\r\nD 1 1\r\n",
    " 1  1 \n\tN\n 1 \n\tD\t1\t1\n",
    "1 1\nE\n2\nC 1 1 1 1 0\nD 1 1\n\n\n",
])
suite.add_many("11_state", [
    document(4, 4, ["N" * 4 for _ in range(4)],
             ["C 1 1 4 4 0", "C 1 1 4 4 0", "C 1 1 4 4 0", "C 1 1 4 4 0", "D 1 1", "D 4 4"]),
    document(4, 4, ["N" * 4 for _ in range(4)],
             ["C 1 1 4 4 1", "C 1 1 4 4 0", "D 2 2", "C 2 2 2 2 1", "D 2 2"]),
    document(3, 3, ["E" * 3 for _ in range(3)],
             ["C 1 1 2 2 0", "D 2 1", "C 1 1 2 2 1", "D 2 1"]),
])
suite.add_many("12_numeric", [
    document(1000, 1000, ["S" * 1000 for _ in range(1000)],
             ["C 1000 1000 1000 1000 1", "D 1000 1000", "C 1 1 1000 1000 0", "D 1 1"]),
    document(1000, 1000, ["W" * 1000 for _ in range(1000)],
             ["C 1 1000 1000 1000 1", "D 1000 1000", "D 500 500"]),
    document(1, 1, ["E"], ["C 1 1 1 1 1", "C 1 1 1 1 1", "D 1 1"]),
])
suite.add("13_long_run", "full_grid_changes",
          document(1000, 1000, ["N" * 1000 for _ in range(1000)],
                   [f"C 1 1 1000 1000 {index % 2}" for index in range(10000)]))

extreme_commands = []
for index in range(10000):
    if index % 2 == 0:
        extreme_commands.append(f"C {1 + index % 1000} 1 1000 1000 {index % 2}")
    else:
        extreme_commands.append(f"D {1 + index % 1000} {1000 - index % 1000}")
suite.add("14_extreme", "combined_maxima",
          document(1000, 1000, ["E" * 1000 for _ in range(1000)], extreme_commands))

suite.add("15_envelope", "no_final_newline",
          document(2, 2, ["NE", "SW"], ["C 1 1 2 2 0", "D 2 2"]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "2\t2\nN\tE\nS\tW\n1\nD\t2\t2\n")
suite.add("15_envelope", "trailing_spaces", "1 1 \nN \n1 \nD 1 1 \n")

suite.skip("16_recursion", "no recursive structure: updates and queries are iterative loops")
suite.skip("17_memory", "the whole state is a 1000x1000 grid, already at its legal maximum in 08")
suite.skip("18_precision", "directions are exact mod-4 counts, with no floating point arithmetic")
suite.skip("19_collision", "no hashing is used; directions are indexed in a fixed four-letter table")
suite.skip("20_heuristic_trap", "the algorithm is exact range counting, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
