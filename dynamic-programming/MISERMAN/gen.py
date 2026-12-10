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

SAMPLE = "5 5\n1 3 1 2 6\n10 2 5 4 15\n10 9 6 7 1\n2 7 1 5 3\n8 2 6 1 9\n"
INFINITE = 10 ** 9


def parse(text):
    tokens = text.split()
    rows, columns = int(tokens[0]), int(tokens[1])
    grid = []
    position = 2
    for _ in range(rows):
        grid.append([int(tokens[position + offset]) for offset in range(columns)])
        position += columns
    return grid


def oracle(text):
    grid = parse(text)
    rows = len(grid)
    columns = len(grid[0])
    best = grid[0][:]
    for row in range(1, rows):
        following = []
        for bus in range(columns):
            previous = min(best[max(0, bus - 1):bus + 2])
            following.append(grid[row][bus] + previous)
        best = following
    return f"{min(best)}\n"


def brute(grid):
    rows = len(grid)
    columns = len(grid[0])
    best = INFINITE

    def walk(row, bus, total):
        nonlocal best
        if total >= best:
            return
        if row == rows:
            best = min(best, total)
            return
        for next_bus in range(columns):
            if abs(next_bus - bus) <= 1 or bus < 0:
                walk(row + 1, next_bus, total + grid[row][next_bus])

    walk(0, -1, 0)
    return best


assert oracle(SAMPLE) == "10\n"

for trial in range(100):
    generator = random.Random(5200 + trial)
    rows = generator.randint(1, 5)
    columns = generator.randint(1, 5)
    grid = [[generator.randint(1, 9) for _ in range(columns)] for _ in range(rows)]
    text = f"{rows} {columns}\n" + "".join(" ".join(map(str, row)) + "\n" for row in grid)
    assert int(oracle(text)) == brute(grid), (grid, oracle(text), brute(grid))


def document(grid):
    rows = len(grid)
    columns = len(grid[0])
    return f"{rows} {columns}\n" + "".join(" ".join(map(str, row)) + "\n" for row in grid)


generator = random.Random(20261210)
MAX_GRID = [[generator.randint(1, 100) for _ in range(100)] for _ in range(100)]
MAX_INPUT = document(MAX_GRID)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[50] * 100 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MISERMAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[5]]),
    document([[1, 2]]),
    document([[2], [3]]),
    document([[1, 2], [3, 4]]),
])
suite.add_many("03_boundary", [
    document([[100] * 100 for _ in range(100)]),
    document([[1] * 100 for _ in range(100)]),
    document([[ (index * 7) % 100 + 1 for index in range(100)] for _ in range(100)]),
])
suite.add_many("04_structured", [
    document([[index + 1 for index in range(100)] for _ in range(100)]),
    document([[100 - index for index in range(100)] for _ in range(100)]),
    document([[1 if (x + y) % 2 else 100 for x in range(100)] for y in range(100)]),
])
suite.add_many("05_adversarial", [
    document([[1, 100, 1] for _ in range(10)]),
    document([[100 if x == 50 else 1 for x in range(100)] for _ in range(100)]),
])

def random_block(generator, count):
    rows = generator.randint(1, 12)
    columns = generator.randint(1, 12)
    return document([[generator.randint(1, 100) for _ in range(columns)]
                     for _ in range(rows)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for rows in (1, 2, 3):
        for columns in (1, 2, 3):
            grid = [[10 + (row * 3 + column) % 7 for column in range(columns)]
                    for row in range(rows)]
            yield f"g{rows}{columns}", document(grid)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_by_hundred", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_hundreds", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n 1 2 \n 3 4 \n",
    "2 2\r\n1 2\r\n3 4\r\n",
    "2 2\n5 6\n7 8",
])
suite.add("12_numeric", "maximum_fare",
          document([[100 if (row + column) % 2 else 99 for column in range(100)]
                    for row in range(100)]))
suite.add("13_long_run", "many_cities", document([[index % 97 + 1 for index in range(100)] for _ in range(100)]))
suite.add("14_extreme", "combined_maxima", document([[ (index * 13) % 100 + 1 for index in range(100)] for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", "1 1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t2\n3\t4\n")
suite.skip("11_state", "each run reads one grid into freshly initialized arrays")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "a hundred by hundred integer grid")
suite.skip("18_precision", "fares are small integers and the sums are exact")
suite.skip("19_collision", "buses are indexed directly by position")
suite.skip("20_heuristic_trap", "the row dynamic program is exact for every switch choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
