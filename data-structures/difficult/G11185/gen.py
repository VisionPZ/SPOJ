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

SAMPLE_INPUT = "10\n"
SAMPLE_OUTPUT = (
    "SIN ORDENAR\n"
    "6\n5\n12\n17\n18\n37\n24\n65\n30\n101\n"
    "ORDENADO\n"
    "30\n24\n18\n12\n6\n5\n17\n37\n65\n101\n"
)


def cell_value(position):
    if position % 2 == 0:
        return position * position + 1
    return 3 * (position + 1)


def original_values(size):
    return [cell_value(position) for position in range(1, size + 1)]


def ordered_values(size):
    even_values = [3 * (position + 1) for position in range(1, size + 1, 2)]
    odd_values = [position * position + 1 for position in range(2, size + 1, 2)]
    return even_values[::-1] + odd_values


def text_lines(values):
    return [str(value) for value in values]


def oracle(text):
    size = int(text.split()[0])
    lines = ["SIN ORDENAR"] + text_lines(original_values(size))
    lines += ["ORDENADO"] + text_lines(ordered_values(size))
    return "\n".join(lines) + "\n"


def sorted_order(size):
    cells = original_values(size)
    even_values = sorted((value for value in cells if value % 2 == 0), reverse=True)
    odd_values = sorted(value for value in cells if value % 2 == 1)
    return even_values + odd_values


for small_size in range(0, 200):
    assert ordered_values(small_size) == sorted_order(small_size)
assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n") == "SIN ORDENAR\n6\nORDENADO\n6\n"
assert oracle("2\n") == "SIN ORDENAR\n6\n5\nORDENADO\n6\n5\n"
assert oracle("4\n") == "SIN ORDENAR\n6\n5\n12\n17\nORDENADO\n12\n6\n5\n17\n"
assert str(46342 * 46342 + 1) in oracle("46342\n")

if "--trace" in sys.argv:
    trace_even = [3 * (position + 1) for position in range(1, 11, 2)]
    trace_odd = [position * position + 1 for position in range(2, 11, 2)]
    print(f"cells: {original_values(10)}")
    print(f"even values descending: {trace_even[::-1]}")
    print(f"odd values ascending: {trace_odd}")
    raise SystemExit(0)

suite = Suite("G11185", oracle, ROOT, level=2,
              max_input_bytes=8, max_output_bytes=20167203 )
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [" 1 \n", "\n1\n\n", "\t0\t\n"])
suite.add_many("03_boundary", [
    "46339\n", "46340\n", "46341\n", "65535\n",
])
suite.add_many("04_structured", [
    "100\n", "101\n", "1000\n", "1001\n", "1023\n", "1024\n", "1025\n", "32768\n",
    "65537\n", "99998\n",
])
suite.add_many("05_adversarial", [
    "13\n", "14\n", "15\n", "199999\n",
])
random_serial = [0]


def random_block(rng, _count):
    serial = random_serial[0]
    random_serial[0] += 1
    return f"{1 + serial * 137 + rng.randrange(0, 137)}\n"


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    for size in range(0, 9):
        yield f"n{size}", f"{size}\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million", "1000000\n")
suite.add("09_max_output", "million_minus_one", "999999\n")
suite.add_many("10_format", [
    " 42 \r\n",
    "\n\n77\n\n",
    "000123\n",
    "0000\n",
    "\t314\t\n",
])
suite.add_many("11_state", ["11111\n", "12121\n", "10101\n", "22222\n", "121212\n"])
suite.add_many("12_numeric", ["46342\n", "46343\n", "100003\n"])
suite.add("13_long_run", "long_output", " 150000\n")
suite.add("14_extreme", "combined_maximum", "100000 \n")
suite.add("15_envelope", "no_trailing_newline", "17", raw=True)
suite.add_many("15_envelope", [
    "0000000000001000\n",
    "\r\n5\r\n",
])

suite.skip("16_recursion", "The program fills and sorts flat arrays; the statement defines no recursive structure.")
suite.skip("17_memory", "One million 64-bit cells use about eight megabytes, far below the 1536 MB limit.")
suite.skip("18_precision", "Every cell and comparator value is an exact integer, so no rounding exists.")
suite.skip("19_collision", "Values live in flat arrays addressed by position, not in a hash container.")
suite.skip("20_heuristic_trap", "Both groups are sorted exactly; the program makes no greedy or heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
