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


def oracle(text):
    tokens = [int(value) for value in text.split()]
    row_count = tokens[0]
    column_count = tokens[1]
    groups = tokens[2:]
    grid = [["0"] * column_count for _ in range(row_count)]
    failed = []
    current_row = 0
    for group_index, size in enumerate(groups):
        placed = False
        for row in range(current_row, row_count, 2):
            for start in range(column_count - size + 1):
                block = grid[row][start:start + size]
                if "1" in block:
                    continue
                if start > 0 and grid[row][start - 1] == "1":
                    continue
                if start + size < column_count and grid[row][start + size] == "1":
                    continue
                for column in range(start, start + size):
                    grid[row][column] = "1"
                current_row = row
                placed = True
                break
            if placed:
                break
        if not placed:
            failed = groups[group_index:]
            break
    lines = ["Seats:"] + ["".join(row) for row in reversed(grid)]
    if failed:
        lines.append("Failed to seat:")
        lines.extend(str(value) for value in failed)
    return "\n".join(lines) + "\n"


def block(row_count, column_count, groups):
    return f"{row_count} {column_count} " + " ".join(str(value) for value in groups) + "\n"


def random_block(rng, count):
    row_count = rng.randint(1, 20)
    column_count = rng.randint(1, 30)
    groups = [rng.randint(1, column_count + 2) for _ in range(count)]
    return block(row_count, column_count, groups)


def exhaustive_blocks():
    index = 0
    for row_count in range(1, 4):
        for column_count in range(1, 4):
            for first in range(1, column_count + 2):
                for second in range(1, column_count + 2):
                    if index % 6 == 0:
                        yield f"g{index:03d}", block(row_count, column_count, [first, second, 1])
                    index += 1


SAMPLE = "5 20 7 9 8 7 6 5 4 3 2 1 9 2 11 4 8\n"
SAMPLE_OUT = """Seats:
11111101111101111000
00000000000000000000
11111111011111110000
00000000000000000000
11111110111111111000
Failed to seat:
3
2
1
9
2
11
4
8
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 10 5 4 3 2 1\n") == "Seats:\n1110110100\n0000000000\n1111101111\n"
assert oracle("3 10 5 4 3 2 1 1 2 3 4 5\n") == "Seats:\n1110110101\n0000000000\n1111101111\nFailed to seat:\n2\n3\n4\n5\n"
assert oracle("1 1 1 1\n") == "Seats:\n1\nFailed to seat:\n1\n"

suite = Suite("CINECOVI", oracle, ROOT, level=2, max_input_bytes=10000, max_output_bytes=160000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block(1, 1, [1]),
    block(1, 1, [1, 1]),
    block(1, 2, [1, 2]),
    block(2, 2, [2, 1]),
    block(1, 10, [1] * 10),
])
suite.add_many("03_boundary", [
    block(1, 1000, [1000]),
    block(1, 1000, [1001]),
    block(200, 800, [800] * 100),
    block(200, 800, [1] * 4999),
    block(200, 800, [801] * 10),
])
suite.add_many("04_structured", [
    block(3, 10, [5, 4, 3, 2, 1]),
    block(3, 10, [1, 2, 3, 4, 5]),
    block(5, 10, [10] * 3),
    block(5, 10, [9] * 5),
    block(4, 10, [5, 5, 5, 5]),
])
suite.add_many("05_adversarial", [
    block(200, 800, [800] * 199 + [1]),
    block(200, 800, [400] * 400),
    block(200, 800, [798] * 200),
    block(200, 800, [7] * 3000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "groups", block(200, 800, [1] * 5000))
suite.add("09_max_output", "grid", block(200, 800, [800] * 200))
suite.add_many("10_format", [
    "5 20\n7 9 8 7 6 5 4 3 2 1 9 2 11 4 8\n",
    " 5   20   7 9 8 7 6 5 4 3 2 1 9 2 11 4 8 \n",
    "5 20\n\n7 9 8 7 6 5 4 3 2 1 9 2 11 4 8\n",
])
suite.add_many("11_state", [
    block(10, 20, [5, 3, 2, 8, 6, 4, 9, 1, 7] * 5),
    block(10, 20, [1] * 100),
    block(10, 20, [20, 19, 18, 17, 16, 15]),
])
suite.add_many("12_numeric", [
    block(200, 800, [797] * 200),
    block(1, 1000, [1000, 1]),
    block(200, 800, [2] * 2000),
])
suite.add_many("13_long_run", [
    block(200, 800, [1] * 40000),
    block(200, 800, [3] * 20000),
])
suite.add("14_extreme", "combined", block(200, 800, [800] * 100 + [1] * 20000))
suite.add("15_envelope", "no_nl", "5 20 7 9 8 7 6 5 4 3 2 1 9 2 11 4 8", raw=True)
suite.add("15_envelope", "crlf_tabs_zeros", "05\t020\r\n007\t09  8   7 6 5 4 3 2 1 9 2 11 4 8   \r\n", raw=True)
suite.add("15_envelope", "blank_seps", "3 10\n\n   \n\t\n5 4 3 2 1\n\n", raw=True)
suite.skip("16_recursion", "iterative row and column placement simulation uses no recursion")
suite.add("17_memory", "large_grid", block(500, 1000, [1] * 10000))
suite.skip("18_precision", "all grid sizes and group counts are positive integers without floats")
suite.skip("19_collision", "groups are placed sequentially in booking order without hash tables")
suite.add_many("20_heuristic_trap", [
    block(3, 10, [5, 6, 3, 2, 1]),
    block(5, 10, [4, 7, 3, 2, 8, 1]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
