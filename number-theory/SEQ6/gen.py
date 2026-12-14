#!/usr/bin/env python3
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 10 ** 7
BEST = 6891885
SAMPLE = "500\n0\n"

ODD_DIVISORS = array("H", bytes(2 * (LIMIT // 2 + 1)))
for divisor in range(1, LIMIT + 1, 2):
    for multiple in range(divisor, LIMIT + 1, 2 * divisor):
        ODD_DIVISORS[multiple >> 1] += 1


def formula(number):
    odd_part = number
    while odd_part % 2 == 0:
        odd_part //= 2
    return 2 * ODD_DIVISORS[odd_part >> 1]


def brute(number):
    total = 0
    for start in range(-number, number + 1):
        running = 0
        value = start
        while running < number:
            running += value
            value += 1
        if running == number:
            total += 1
    return total


for small in range(1, 301):
    assert formula(small) == brute(small), small
assert formula(BEST) == 2 * max(ODD_DIVISORS)


def oracle(text):
    lines = []
    for token in text.split():
        number = int(token)
        if number == 0:
            break
        lines.append(str(formula(number)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "8\n"


def document(numbers):
    return "".join(f"{number}\n" for number in numbers) + "0\n"


generator = random.Random(20261214)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BEST] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SEQ6", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 2]),
    document([2, 3]),
    document([4, 8]),
    "0\n",
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([2]),
    document([1 << 23]),
    document([LIMIT] * 1000),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([1000] * 1000),
    document([index % 2 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([BEST] * 1000),
    document([9999991] * 1000),
    document([1 << 23] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_to_five", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "best_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 500 \n 0 \n",
    "500\r\n0\r\n",
    "500\n\n\n0\n",
    "1 2 3\n0\n",
])
suite.add_many("11_state", [
    document([500, 500]),
    document([500, 8, 500]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT, BEST, 9999991, 1]))
suite.add("13_long_run", "max_value_repeated", document([LIMIT] * 100000))
suite.add("14_extreme", "combined_maxima", document([BEST] * 99999 + [LIMIT]))
suite.add("15_envelope", "no_final_newline", "500\n8", raw=True)
suite.add("15_envelope", "tabs", "500\t8\t0\n")
suite.add("15_envelope", "leading_zeros", "0500\n0\n")
suite.skip("16_recursion", "The solution is a flat iterative loop with no recursion or chain state.")
suite.skip("17_memory", "Only one dynamic table of 16-bit counters is allocated, sized by the input.")
suite.skip("18_precision", "All arithmetic is exact integer division and small products, with no floating point.")
suite.skip("19_collision", "No hashing or keyed containers appear anywhere in the solution.")
suite.skip("20_heuristic_trap", "The divisor-count formula is exact, so there is no greedy or heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
