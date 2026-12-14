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

SAMPLE = "2\n3 3 1\nWWW\nWAW\nWWW\n3 4 2\nWAGW\nAGWA\nGWAG\n"
PREDATOR = {"W": "G", "A": "W", "G": "A"}


def adjacent(mask, above, below, full):
    return ((mask << 1) | (mask >> 1) | above | below) & full


def evolve_bits(rows, cols, grid, days):
    full = (1 << cols) - 1
    state = []
    for line in grid:
        woods = axes = grass = 0
        for column, letter in enumerate(line):
            bit = 1 << column
            if letter == "W":
                woods |= bit
            elif letter == "A":
                axes |= bit
            else:
                grass |= bit
        state.append((woods, axes, grass))
    for _ in range(days):
        updated = []
        for index in range(rows):
            woods, axes, grass = state[index]
            above = state[index - 1] if index > 0 else (0, 0, 0)
            below = state[index + 1] if index + 1 < rows else (0, 0, 0)
            near_woods = adjacent(woods, above[0], below[0], full)
            near_axes = adjacent(axes, above[1], below[1], full)
            near_grass = adjacent(grass, above[2], below[2], full)
            updated.append(((woods & ~near_grass) | (axes & near_woods),
                            (axes & ~near_woods) | (grass & near_axes),
                            (grass & ~near_axes) | (woods & near_grass)))
        state = updated
    lines = []
    for woods, axes, grass in state:
        line = []
        for column in range(cols):
            bit = 1 << column
            line.append("W" if woods & bit else "A" if axes & bit else "G")
        lines.append("".join(line))
    return lines


def evolve_brute(rows, cols, grid, days):
    for _ in range(days):
        updated = [list(row) for row in grid]
        for row in range(rows):
            for column in range(cols):
                cell = grid[row][column]
                predator = PREDATOR[cell]
                if ((row > 0 and grid[row - 1][column] == predator)
                        or (row + 1 < rows and grid[row + 1][column] == predator)
                        or (column > 0 and grid[row][column - 1] == predator)
                        or (column + 1 < cols and grid[row][column + 1] == predator)):
                    updated[row][column] = predator
        grid = ["".join(row) for row in updated]
    return grid


assert evolve_brute(3, 3, ["WWW", "WAW", "WWW"], 1) == ["WWW", "WWW", "WWW"]
for trial in range(300):
    generator = random.Random(900 + trial)
    rows = generator.randint(0, 5)
    cols = generator.randint(0, 5)
    days = generator.randint(0, 6)
    grid = ["".join(generator.choice("WAG") for _ in range(cols)) for _ in range(rows)]
    assert evolve_bits(rows, cols, grid, days) == evolve_brute(rows, cols, grid, days), \
        (rows, cols, days, grid)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(case_count):
        rows = int(tokens[cursor])
        cols = int(tokens[cursor + 1])
        days = int(tokens[cursor + 2])
        cursor += 3
        grid = tokens[cursor:cursor + rows]
        cursor += rows
        lines.extend(evolve_bits(rows, cols, grid, days))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "WWW\nWWW\nWWW\nWWWA\nWWAG\nWAGW\n"


def document(cases):
    parts = [str(len(cases))]
    for rows, cols, days, grid in cases:
        parts.append(f"{rows} {cols} {days}")
        parts.extend(grid)
    return "\n".join(parts) + "\n"


def random_grid(rng, rows, cols):
    return ["".join(rng.choice("WAG") for _ in range(cols)) for _ in range(rows)]


def cycling(rows, cols, offset):
    return ["".join("WAG"[(row + column + offset) % 3] for column in range(cols))
            for row in range(rows)]


generator = random.Random(20261214)
MAX_CASES = [(100, 100, 100, random_grid(generator, 100, 100)) for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 100, 0, ["W" * 100] * 100) for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WAGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 0, ["W"])]),
    document([(1, 1, 1, ["A"])]),
    document([(1, 1, 100, ["G"])]),
    document([(1, 2, 1, ["WA"])]),
    document([(2, 1, 100, ["W", "A"])]),
    document([(2, 2, 0, ["WA", "GW"])]),
    document([(3, 3, 2, ["WAG", "AGW", "GWA"])]),
    document([(0, 0, 0, [])]),
])
suite.add_many("03_boundary", [
    document([(1, 100, 100, ["W" * 100])]),
    document([(100, 1, 100, ["A"] * 100)]),
    document([(100, 100, 0, ["G" * 100] * 100)]),
    document([(100, 100, 1, ["W" * 100] * 100)]),
    document([(100, 100, 100, ["A" * 100] * 100)]),
    document([(99, 99, 99, [("WAG" * 33)[:99]] * 99)]),
    document([(100, 100, 100, ["G" * 100] * 100)]),
    document([(1, 1, 100, ["W"])]),
])
suite.add_many("04_structured", [
    document([(100, 100, 50, cycling(100, 100, 0))]),
    document([(100, 100, 50, ["W" * 100 if row % 2 == 0 else "A" * 100 for row in range(100)])]),
    document([(100, 100, 50, ["".join("WAG"[column % 3] for column in range(100))] * 100)]),
    document([(100, 100, 50, ["A" * 100] * 50 + ["W" * 100] * 50)]),
    document([(100, 100, 50, ["".join("WAG"[(column // 10) % 3] for column in range(100))] * 100)]),
])
seeded_grid = ["A" * 100] * 100
seeded_grid[50] = seeded_grid[50][:50] + "W" + seeded_grid[50][51:]
suite.add_many("05_adversarial", [
    document([(100, 100, 100, ["W" * 50 + "A" * 50] * 100)]),
    document([(100, 100, 100, ["".join("WA"[(row + column) % 2] for column in range(100))
                               for row in range(100)])]),
    document([(100, 100, 100, seeded_grid)]),
    document([(100, 100, 100, ["".join("WAG"[(row * 7 + column * 13) % 3] for column in range(100))
                               for row in range(100)])]),
])
def random_block(rng, count):
    cases = []
    for _ in range(count):
        rows = rng.randint(1, 12)
        cols = rng.randint(1, 12)
        cases.append((rows, cols, rng.randint(0, 20), random_grid(rng, rows, cols)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for days in (0, 1, 2):
        for code in range(81):
            value = code
            digits = []
            for _ in range(4):
                digits.append("WAG"[value % 3])
                value //= 3
            cases.append((2, 2, days, [digits[0] + digits[1], digits[2] + digits[3]]))
    for start in range(0, len(cases), 27):
        yield f"g{start:03d}", document(cases[start:start + 27])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_max_outputs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3   3   1 \n WWW \n WAW \n WWW \n",
    "2\n3 3 0\nWWW\nWAW\nWWW\n1 1 1\nA\n",
    "1\n\n3 3 1\n\nWWW\nWAW\nWWW\n\n",
    "1\n003 003 001\nWWW\nWAW\nWWW\n",
])
block_one = [(30, 30, 40, random_grid(random.Random(7), 30, 30))]
block_two = [(30, 30, 40, ["A" * 30] * 30)]
suite.add_many("11_state", [
    document(block_one + block_two + block_one + block_two),
    document(block_two + block_one + block_one),
    document([(5, 5, 10, ["WAGAG", "AGWWA", "GAWAG", "WWGAA", "AGGWW"])] * 3),
])
suite.add_many("12_numeric", [
    document([(100, 100, 100, ["WA" * 50] * 100)]),
    document([(100, 1, 100, ["W", "A", "G"] * 33 + ["W"])]),
    document([(1, 100, 100, ["".join("WAG"[column % 3] for column in range(100))])]),
])
long_grid = ["".join("WAG"[(row * 3 + column) % 3] for column in range(100)) for row in range(100)]
suite.add("13_long_run", "twenty_repeats", document([(100, 100, 100, long_grid)] * 20))
extreme_generator = random.Random(1414)
suite.add("14_extreme", "combined", document(
    [(100, 100, 100, random_grid(extreme_generator, 100, 100)) for _ in range(20)]))
for label, text, raw in [("no_final_newline", "1\n3 3 1\nWWW\nWAW\nWWW", True),
                        ("tabs", "1\n3\t3\t1\nWWW\nWAW\nWWW\n", False),
                        ("crlf", "1\r\n3 3 1\r\nWWW\r\nWAW\r\nWWW\r\n", False),
                        ("trailing_spaces", "1\n3 3 1  \nWWW  \nWAW \nWWW\n", False)]:
    suite.add("15_envelope", label, text, raw=raw)
memory_rng = random.Random(1717)
suite.add("17_memory", "max_grid", document([(100, 100, 100, random_grid(memory_rng, 100, 100))]))
suite.skip("16_recursion", "The grid update is a flat iterative sweep, so the statement has no recursive structure.")
suite.skip("18_precision", "The update compares single characters, so the statement has no floating-point values.")
suite.skip("19_collision", "The solution indexes a fixed-size grid, so the statement has no hash container or keys.")
suite.skip("20_heuristic_trap", "The update simulates every war exactly, so the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
