#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    candidate = ancestor / "skills" / "spoj" / "tools"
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
SAMPLE_SEVEN_OUTPUT = (
    "175\n"
    "20 12 4 45 37 29 28\n"
    "11 3 44 36 35 27 19\n"
    "2 43 42 34 26 18 10\n"
    "49 41 33 25 17 9 1\n"
    "40 32 24 16 8 7 48\n"
    "31 23 15 14 6 47 39\n"
    "22 21 13 5 46 38 30\n"
)
MAX_INPUT_BYTES = 4096
MAX_OUTPUT_ORDER = 901
SUITE_BYTE_CAP = 64 * 1024 * 1024


def output_length(order):
    maximum_value = order * order
    total_digits = 0
    lower = 1
    while lower <= maximum_value:
        upper = min(lower * 10 - 1, maximum_value)
        total_digits += (upper - lower + 1) * len(str(lower))
        lower *= 10
    constant = order * (order * order + 1) // 2
    return total_digits + order * order + len(str(constant)) + 1


MAX_OUTPUT_BYTES = output_length(MAX_OUTPUT_ORDER)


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


BLOCK_CACHE = {}


def square_block(order):
    cached = BLOCK_CACHE.get(order)
    if cached is not None:
        return cached
    grid = step_count_square(order)
    constant = order * (order * order + 1) // 2
    lines = [str(constant)]
    lines.extend(" ".join(str(value) for value in row) for row in grid)
    block = "\n".join(lines) + "\n"
    BLOCK_CACHE[order] = block
    return block


def oracle(text):
    blocks = []
    for token in text.split():
        order = int(token)
        if order <= 0:
            break
        blocks.append(square_block(order))
    return "".join(blocks)


def trace_example():
    order = 3
    row, col = order // 2, order - 1
    for value in range(1, order * order + 1):
        print("place %d at row %d col %d" % (value, row, col))
        if value == order * order:
            break
        if value % order == 0:
            col = (col - 1) % order
            print("  next step sideways to col %d" % col)
        else:
            row, col = (row - 1) % order, (col + 1) % order


assert oracle(SAMPLE_THREE_INPUT) == SAMPLE_THREE_OUTPUT
assert oracle("5\n") == SAMPLE_FIVE_OUTPUT
assert oracle("7\n") == SAMPLE_SEVEN_OUTPUT
assert oracle("1\n") == "1\n1\n"
assert oracle("3\n5\n") == SAMPLE_THREE_OUTPUT + SAMPLE_FIVE_OUTPUT
assert oracle("3\n0\n5\n") == SAMPLE_THREE_OUTPUT
assert oracle("") == ""
assert output_length(3) == len(SAMPLE_THREE_OUTPUT)
assert output_length(5) == len(SAMPLE_FIVE_OUTPUT)
assert output_length(7) == len(SAMPLE_SEVEN_OUTPUT)
for odd_order in range(1, 40, 2):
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
    assert sum(grid[index][odd_order - 1 - index]
               for index in range(odd_order)) == magic_constant

checking_rng = random.Random(20261207)
for _ in range(24):
    odd_order = checking_rng.randrange(3, 90, 2)
    assert step_count_square(odd_order) == occupancy_square(odd_order)

random_pool = list(range(101, 300, 2))
random.Random(20261207).shuffle(random_pool)
random_position = [0]


def random_block(rng, count):
    order = random_pool[random_position[0] % len(random_pool)]
    random_position[0] += 1
    return "%d\n" % order


def exhaustive_orders():
    for order in range(33, 64, 2):
        yield "odd_%03d" % order, "%d\n" % order


suite = Suite("PG1118", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=SUITE_BYTE_CAP)
suite.sample(SAMPLE_THREE_INPUT)
suite.add("01_sample", "order_five", "5\n")
suite.add("01_sample", "order_seven", "7\n")
suite.add_many("02_tiny", [
    "1\n",
])
suite.add_many("03_boundary", [
    "899\n",
])
suite.add_many("04_structured", [
    "%d\n" % order for order in range(65, 90, 2)
])
suite.add_many("05_adversarial", [
    "9\n",
    "333\n",
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_orders)
suite.add("08_max_input", "padded", " " * (MAX_INPUT_BYTES - 2) + "3\n")
suite.add("09_max_output", "largest", "%d\n" % MAX_OUTPUT_ORDER)
suite.add_many("10_format", [
    "  81  \n",
    "83\r\n",
    "\n\n87\n\n",
    "\t89\t\n",
    "91 \r\n",
])
suite.add_many("11_state", [
    "201\n201\n201\n",
    "203\n203\n203\n",
    "205\n205\n",
    "207\n209\n211\n",
])
suite.add("12_numeric", "index_beyond_16_bit", "331\n")
suite.add("13_long_run", "repeat_401", "401\n" * 3)
suite.add("14_extreme", "padded_897", " " * (MAX_INPUT_BYTES - 4) + "897\n")
suite.add("15_envelope", "spaces_around", "  93  \n")
suite.add("15_envelope", "crlf", "95\r\n")
suite.add("15_envelope", "no_trailing_newline", "97", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n99\n\n")
suite.add("15_envelope", "tabs", "\t101\t\n")
suite.add("15_envelope", "zero_sentinel", "5\n0\n9\n")
suite.add("15_envelope", "leading_zeros", "00003\n")
suite.add("15_envelope", "multi_without_newline", "7\n11", raw=True)
suite.skip("16_recursion",
           "The placement rule is a flat iterative loop with no recursion, so "
           "no recursion depth exists to exercise.")
suite.skip("17_memory",
           "Storage is one flat grid of order squared cells, and the order "
           "901 case already exercises the largest allocation.")
suite.skip("18_precision",
           "Every computed value is an exact integer, so the program has no "
           "floating point rounding boundary to stress.")
suite.skip("19_collision",
           "Values live in one flat array addressed by position, so there is "
           "no hash table or keyed container to collide.")
suite.skip("20_heuristic_trap",
           "The placement rule is fully fixed by the statement, so no case "
           "can make a greedy shortcut diverge.")

if "--trace" in sys.argv:
    trace_example()
else:
    report = suite.write()
    print("%d cases across %d classes, %d input bytes, %d output bytes" % (
        report["case_count"],
        len(set(case["class"] for case in report["cases"])),
        report["total_input_bytes"],
        report["total_output_bytes"]))
