#!/usr/bin/env python3
import math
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

LIMIT = 1000000
SAMPLE = "2\n5\n8\n"


def build_happy():
    happy = [False] * LIMIT
    composite = [False] * LIMIT
    for value in range(2, LIMIT):
        if composite[value]:
            continue
        if value % 4 == 1:
            for multiple in range(value, LIMIT, value):
                happy[multiple] = True
        for multiple in range(value * value, LIMIT, value):
            composite[multiple] = True
    return happy


HAPPY = build_happy()


def is_happy(value):
    return 0 <= value < LIMIT and HAPPY[value]


def brute(value):
    for half_base in range(1, value):
        height_squared = value * value - half_base * half_base
        height = math.isqrt(height_squared)
        if height >= 1 and height * height == height_squared:
            return True
    return False


for checked in range(0, 300):
    assert is_happy(checked) == brute(checked), checked


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        lines.append("YES" if is_happy(int(tokens[index + 1])) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nNO\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([999999] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([5] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "YES\n" * 10000

suite = Suite("TRIISO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([999999]),
    document([999998]),
    document([999997]),
    document([999996]),
    document([1, 999999]),
    document([999999, 1]),
])
suite.add_many("04_structured", [
    document(list(range(0, 50))),
    document(list(range(49, -1, -1))),
    document([index % 2 for index in range(40)]),
    document([7] * 40),
    document([13, 5, 17, 29, 37, 41]),
])
suite.add_many("05_adversarial", [
    document([1849]),
    document([2209]),
    document([3 * 7 * 11 * 19 * 23]),
    document([21, 9, 25, 65]),
    document([999999, 999993]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 999999) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(0, 1000))
    for index in range(0, len(values), 100):
        yield f"g{index:03d}", document(values[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_maxima", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5 \n 8 \n",
    "2\r\n5\r\n8\r\n",
    "2\n5\t8\n",
])
suite.add_many("11_state", [
    document([65, 65, 65]),
    document([65, 25, 65]),
    document([25, 65, 25]),
])
suite.add_many("12_numeric", [
    document([999999, 999998, 999997]),
    document([999983, 999979, 999961]),
    document([4, 8, 16, 32]),
])
suite.add("13_long_run", "ten_thousand_counts", document(list(range(10000))))
suite.add("14_extreme", "alternating_maxima", document(
    [999999 if index % 2 == 0 else 5 for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "2\n5\n8", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n5   \n8   \n")
suite.add("15_envelope", "blank_lines", "2\n\n5\n\n8\n\n")
suite.skip("16_recursion", "the sieve and the per-case lookups are flat loops, with no recursion")
suite.skip("17_memory", "the whole state is two fixed boolean arrays of one million entries")
suite.skip("18_precision", "every value is an exact integer below ten to the twelfth, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.add("20_heuristic_trap", "mod_four_is_not_enough", document([21, 9, 33, 25, 65, 45, 10]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
