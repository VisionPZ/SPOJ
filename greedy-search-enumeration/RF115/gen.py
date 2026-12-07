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

SAMPLE_IN = "5 1\n"
SAMPLE_OUT = "-1 0 1 2 3\n0 1 2 3 4\n1 2 3 4 5\n2 3 4 5 6\n3 4 5 6 7\n75\n7\n-1\n"

DIMENSION_LIMIT = 1500
INT_MIN = -2147483648
INT_MAX = 2147483647


def matrix_block(dimension, category):
    if dimension <= 0:
        return ""
    rows = [
        " ".join(str(rowIndex + columnIndex - category) for columnIndex in range(dimension))
        for rowIndex in range(dimension)
    ]
    total = dimension * dimension * (dimension - 1 - category)
    largest = 2 * (dimension - 1) - category
    smallest = -category
    return "\n".join(rows) + "\n%d\n%d\n%d\n" % (total, largest, smallest)


def oracle(text):
    tokens = text.split()
    if len(tokens) < 2:
        return ""
    dimension = int(tokens[0])
    category = int(tokens[1])
    if dimension <= 0:
        return ""
    return matrix_block(dimension, category)


def case_text(dimension, category):
    return "%d %d\n" % (dimension, category)


def brute_matrix(dimension, category):
    return [rowIndex + columnIndex - category
            for rowIndex in range(dimension)
            for columnIndex in range(dimension)]


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1 20\n") == "-20\n-20\n-20\n-20\n"
assert oracle("4 2\n") == "-2 -1 0 1\n-1 0 1 2\n0 1 2 3\n1 2 3 4\n16\n4\n-2\n"
for trialDimension in range(1, 9):
    for trialCategory in range(-4, 10):
        values = brute_matrix(trialDimension, trialCategory)
        assert trialDimension * trialDimension * (trialDimension - 1 - trialCategory) == sum(values)
        assert 2 * (trialDimension - 1) - trialCategory == max(values)
        assert -trialCategory == min(values)
assert matrix_block(2, INT_MIN).splitlines()[-3:] == [
    str(4 * (1 - INT_MIN)), str(2 - INT_MIN), str(-INT_MIN)]


def trace_example():
    for dimension, category in ((5, 1), (1, 20), (4, 2)):
        values = brute_matrix(dimension, category)
        print("d=%d k=%d sum=%d max=%d min=%d" % (
            dimension, category, sum(values), max(values), min(values)))


suite = Suite("RF115", oracle, ROOT, level=2,
              max_input_bytes=16, max_output_bytes=27000042)
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    case_text(1, 100),
    case_text(2, 100),
    case_text(3, 100),
    case_text(1, -100),
    case_text(2, -100),
    case_text(6, 0),
    case_text(6, -6),
    case_text(6, 6),
])
suite.add_many("03_boundary", [
    case_text(1, INT_MIN),
    case_text(1, INT_MAX),
    case_text(2, INT_MIN),
    case_text(2, INT_MAX),
    case_text(100, INT_MIN),
    case_text(100, INT_MAX),
])
suite.add_many("04_structured", [
    case_text(10, 0),
    case_text(20, 0),
    case_text(10, 9),
    case_text(10, -9),
    case_text(50, 1),
    case_text(50, -1),
    case_text(100, 99),
    case_text(100, -99),
])
suite.add_many("05_adversarial", [
    case_text(400, -1),
    case_text(350, 1),
    case_text(300, INT_MIN),
    case_text(250, INT_MAX),
])
suite.random_cases(lambda rng, count: case_text(
    rng.randint(6, 40),
    rng.choice([rng.randint(-1000, 1000),
                rng.randint(INT_MIN, INT_MAX)])), seeds=32, per_seed=1)
suite.exhaustive_cases(
    lambda: (("d%dk%d" % (dimension, category),
              case_text(dimension, category))
             for dimension in range(1, 6)
             for category in range(-5, 8)
             if (dimension, category) != (5, 1)))
suite.add("08_max_input", "long_category", case_text(500, INT_MIN))
suite.add("09_max_output", "full_matrix", case_text(1500, INT_MAX))
suite.add_many("10_format", [
    "5 1\r\n",
    "  5\t1  \n",
    "\n\n5 1\n\n",
    " 5   1 \r\n",
])
suite.add_many("11_state", [
    case_text(100, 0),
    case_text(120, 10),
    case_text(80, -10),
])
suite.add_many("12_numeric", [
    case_text(200, INT_MIN),
    case_text(200, INT_MAX),
    case_text(3, INT_MIN),
    case_text(3, INT_MAX),
])
suite.add("13_long_run", "many_rows", case_text(1200, -500000))
suite.add("14_extreme", "max_cells_max_category", case_text(1500, -100000))
suite.add("15_envelope", "no_final_newline", "5 1", raw=True)
suite.add("15_envelope", "tab_no_final_newline", "5\t1", raw=True)
suite.add("15_envelope", "trailing_spaces", "  5 1   ", raw=True)
suite.skip("16_recursion", "the program runs two flat loops over rows and columns with no recursive call")
suite.skip("17_memory", "no table is stored; the only allocation is the output buffer already tested by 09")
suite.skip("18_precision", "all values are exact integers and the program performs no floating-point arithmetic")
suite.skip("19_collision", "the statement has no hash container and the program uses two integer variables")
suite.skip("20_heuristic_trap", "every cell follows the stated formula, so the program makes no greedy choice")

if __name__ == "__main__":
    if "--trace" in sys.argv:
        trace_example()
    else:
        report = suite.write()
        print("%d cases across %d classes" % (
            report["case_count"],
            len(set(case["class"] for case in report["cases"]))))
