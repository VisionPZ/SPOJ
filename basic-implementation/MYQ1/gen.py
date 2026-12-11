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

SAMPLE = "3\n1\n2\n3\n"
POSITIONS = ["W", "A", "A", "M", "W"]
DIRECTIONS = ["L", "L", "R", "R", "R"]


def seat(n):
    if n == 1:
        return "poor conductor"
    index = n - 2
    row = index // 5 + 1
    slot = index % 5
    physical = slot if row % 2 == 1 else 4 - slot
    return f"{row} {POSITIONS[physical]} {DIRECTIONS[physical]}"


def simulated(limit_rows):
    table = {}
    for row in range(1, limit_rows + 1):
        start = 2 + (row - 1) * 5
        numbers = list(range(start, start + 5)) if row % 2 == 1 \
            else list(range(start + 4, start - 1, -1))
        for physical, number in enumerate(numbers):
            table[number] = (row, POSITIONS[physical], DIRECTIONS[physical])
    return table


for number, (row, position, direction) in simulated(200).items():
    assert seat(number) == f"{row} {position} {direction}", number
assert seat(1) == "poor conductor"


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        lines.append(seat(int(tokens[index])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "poor conductor\n1 W L\n1 A L\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_COUNT = 100000
MAX_INPUT = document([1000000000] * MAX_COUNT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999999999] * MAX_COUNT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MYQ1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([6]),
    document([7]),
])
suite.add_many("03_boundary", [
    document([1, 2]),
    document([5, 6]),
    document([6, 7]),
    document([1000000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(50, 0, -1))),
    document([2, 7, 12, 17, 22, 27]),
])
suite.add_many("05_adversarial", [
    document([1000000000, 999999999, 999999998]),
    document([999999997, 999999996, 999999995]),
    document([2, 7, 12, 17]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000000) for _ in range(count)]), seeds=32, per_seed=50)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 3 \n",
    "3\r\n1\r\n2\r\n3\r\n",
    "\n3\n\n1\n\n2\n\n3\n\n",
])
suite.add_many("11_state", [
    document([2, 2, 2]),
    document([7, 8, 7, 8]),
])
suite.add("12_numeric", "largest_seat", document([1000000000, 1, 1000000000]))
suite.add("13_long_run", "repeat_row_pattern",
         document([2, 3, 4, 5, 6] * 2000))
suite.add("14_extreme", "combined_maxima",
         document([1000000000] * (MAX_COUNT // 2) + [1] * (MAX_COUNT // 2)))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n3", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t\n2\t\n3\t\n")
suite.skip("16_recursion", "the answer is constant-time arithmetic on the seat number")
suite.skip("17_memory", "no array is stored; each case is answered from its number")
suite.skip("18_precision", "row and slot come from exact integer division and remainder")
suite.skip("19_collision", "no hashing, map or keyed container is used")
suite.add("20_heuristic_trap", "row_direction_reverses", document([7, 11, 17, 21]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
