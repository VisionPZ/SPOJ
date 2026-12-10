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

SAMPLE = "19\n204\n"


def broken(value):
    total = 0
    while value:
        digit = value % 10
        total += digit * digit
        value //= 10
    return total


def floyd_steps(value):
    if value == 1:
        return 0
    slow = value
    fast = value
    while True:
        slow = broken(slow)
        fast = broken(broken(fast))
        if slow == fast:
            break
    if slow != 1:
        return -1
    count = 0
    current = value
    while current != 1:
        current = broken(current)
        count += 1
    return count


def oracle(text):
    return "\n".join(str(floyd_steps(int(token))) for token in text.split()) + "\n"


assert oracle(SAMPLE) == "4\n-1\n"

for value in range(2, 2001):
    seen = []
    current = value
    expected = -1
    while current not in seen:
        if current == 1:
            expected = len(seen)
            break
        seen.append(current)
        current = broken(current)
    assert floyd_steps(value) == expected, value


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(2, 2147483647) for _ in range(32)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([19, 204] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HPYNOS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([7]),
])
suite.add_many("03_boundary", [
    document([2147483647]),
    document([5]),
    document([999999999]),
    document([1000000000]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(1, 10)]),
    document([int('9' * length) for length in range(1, 10)]),
    document([int('1' + '0' * length) for length in range(0, 9)]),
])
suite.add_many("05_adversarial", [
    document([4, 16, 37, 58, 89, 145, 42, 20]),
    document([19] * 10),
    document([2147483647] * 10),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 2147483647) for _ in range(4)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(2, 302, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_two_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 19 \n",
    "19\r\n",
    "19",
])
suite.add_many("11_state", [
    document([19, 19, 19]),
    document([19, 204, 19]),
])
suite.add("12_numeric", "largest_value", document([2147483647, 2147483646]))
suite.add("13_long_run", "many_values", document(MAX_VALUES * 10))
suite.add("14_extreme", "combined_maxima", document(list(range(2000000000, 2000000100))))
suite.add("15_envelope", "no_final_newline", "19", raw=True)
suite.add("15_envelope", "tabs", "19\t204\n")
suite.skip("16_recursion", "the iteration is a loop with no recursion")
suite.skip("17_memory", "a set of at most a few hundred small values")
suite.skip("18_precision", "all sums are small exact integers")
suite.skip("19_collision", "values are exact integers in a set, not a numeric hash")
suite.skip("20_heuristic_trap", "the iteration terminates only at 1 or a repeat, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
