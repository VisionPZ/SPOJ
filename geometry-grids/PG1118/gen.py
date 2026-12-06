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

SAMPLE_THREE_INPUT = "3\n"
SAMPLE_THREE_OUTPUT = "15\n2 7 6\n9 5 1\n4 3 8\n"
SAMPLE_FIVE_OUTPUT = (
    "65\n"
    "9 3 22 16 15\n"
    "2 21 20 14 8\n"
    "25 19 13 7 1\n"
    "18 12 6 5 24\n"
    "11 10 4 23 17\n"
)
BOUNDARY_ORDER = 999
ADVERSARIAL_ORDER = 1501
MAX_INPUT_ORDER = 1201
MAX_OUTPUT_ORDER = 2001
NUMERIC_ORDER = 1627
MAX_INPUT_BYTES = 4096
SUITE_BYTE_CAP = 96 * 1024 * 1024


def step_count_square(order):
    grid = [[0] * order for _ in range(order)]
    row, col = order // 2, order - 1
    for value in range(1, order * order + 1):
        grid[row][col] = value
        if value % order == 0:
            col = (col - 1) % order
        else:
            row = (row - 1) % order
            col = (col + 1) % order
    return grid


def occupancy_square(order):
    grid = [[0] * order for _ in range(order)]
    row, col = order // 2, order - 1
    for value in range(1, order * order + 1):
        grid[row][col] = value
        next_row, next_col = (row - 1) % order, (col + 1) % order
        if grid[next_row][next_col] != 0:
            col = (col - 1) % order
        else:
            row, col = next_row, next_col
    return grid


def oracle(text):
    tokens = text.split()
    order = int(tokens[0])
    grid = step_count_square(order)
    magic_constant = order * (order * order + 1) // 2
    lines = [str(magic_constant)]
    lines.extend(" ".join(str(value) for value in row) for row in grid)
    return "\n".join(lines) + "\n"


def trace_example():
    order = 3
    row, col = order // 2, order - 1
    for value in range(1, 10):
        print("place %d at row %d col %d" % (value, row, col))
        if value % order == 0:
            col = (col - 1) % order
            print("  next step sideways to col %d" % col)
        else:
            row, col = (row - 1) % order, (col + 1) % order


assert oracle(SAMPLE_THREE_INPUT) == SAMPLE_THREE_OUTPUT
assert oracle("5\n") == SAMPLE_FIVE_OUTPUT
assert oracle("1\n") == "1\n1\n"
assert step_count_square(7)[0] == [20, 12, 4, 45, 37, 29, 28]
for odd_order in range(1, 32, 2):
    grid = step_count_square(odd_order)
    assert grid == occupancy_square(odd_order)
    assert sorted(value for row in grid for value in row) == list(
        range(1, odd_order * odd_order + 1))
    magic_constant = odd_order * (odd_order * odd_order + 1) // 2
    for row in grid:
        assert sum(row) == magic_constant
    for col in range(odd_order):
        assert sum(grid[row][col] for row in range(odd_order)) == magic_constant
    assert sum(grid[index][index] for index in range(odd_order)) == magic_constant
    assert sum(grid[index][odd_order - 1 - index] for index in range(odd_order)) == magic_constant

random_orders = random.Random(20261203).sample(range(101, 200, 2), 16)
random_order_index = [0]


def random_block(rng, count):
    order = random_orders[random_order_index[0] % len(random_orders)]
    random_order_index[0] += 1
    return "%d\n" % order


def exhaustive_orders():
    for order in range(33, 64, 2):
        yield "odd_%03d" % order, "%d\n" % order


suite = Suite("PG1118", oracle, ROOT, max_total_bytes=SUITE_BYTE_CAP)
suite.sample(SAMPLE_THREE_INPUT)
suite.add("01_sample", "order_five", "5\n")
suite.add("01_sample", "order_seven", "7\n")
suite.add_many("02_tiny", [
    "1\n",
])
suite.add_many("03_boundary", [
    "%d\n" % BOUNDARY_ORDER,
])
suite.add_many("04_structured", [
    "%d\n" % order for order in range(65, 90, 2)
])
suite.add_many("05_adversarial", [
    "9\n",
    "%d\n" % ADVERSARIAL_ORDER,
])
suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_orders)
suite.add("08_max_input", "padded", " " * (MAX_INPUT_BYTES - len("%d\n" % MAX_INPUT_ORDER)) + "%d\n" % MAX_INPUT_ORDER)
suite.add("09_max_output", "largest", "%d\n" % MAX_OUTPUT_ORDER)
suite.add_many("10_format", [
    "  91  \n",
    "93\r\n",
    "95",
    "\n\n97\n\n",
    "\t99\t\n",
])
suite.add_many("11_state", [
    "201\n201\n201\n",
    "203\n203\n203\n203\n",
    "205\n" * 10,
    "207\n209\n211\n",
])
suite.add_many("12_numeric", [
    "%d\n" % NUMERIC_ORDER,
])

if "--trace" in sys.argv:
    trace_example()
else:
    report = suite.write()
    print("%d cases across %d classes" % (
        report["case_count"],
        len(set(case["class"] for case in report["cases"]))))
