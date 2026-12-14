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

MODULUS = 10000
LIMIT = 1000000
SAMPLE = "2\n3\n13\n"

WAYS = [1, 1, 2]
for length in range(3, LIMIT + 1):
    WAYS.append((2 * WAYS[length - 1] + WAYS[length - 3]) % MODULUS)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    return "\n".join(str(WAYS[int(tokens[1 + index])])
                     for index in range(case_count)) + "\n"


assert oracle(SAMPLE) == "5\n3465\n"
assert oracle("1\n1\n") == "1\n"
assert oracle("1\n2\n") == "2\n"
assert oracle("1\n13\n") == "3465\n"


def document(lengths):
    return f"{len(lengths)}\n" + "".join(f"{value}\n" for value in lengths)


MAX_INPUT = document([LIMIT] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

four_digit = [n for n in range(1, LIMIT + 1) if WAYS[n] >= 1000][:100]
MAX_OUTPUT = document(four_digit)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 500

zeroes = []
maxima = []
halves = []
for n in range(1, LIMIT + 1):
    if WAYS[n] == 0 and len(zeroes) < 3:
        zeroes.append(n)
    if WAYS[n] == 9999 and len(maxima) < 3:
        maxima.append(n)
    if WAYS[n] == 5000 and len(halves) < 3:
        halves.append(n)
assert zeroes and maxima and halves

suite = Suite("BYTESH1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([1, 2, 3, 4, 5]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 1, LIMIT]),
    document([2, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 100),
    document([index % 4 + 1 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document(zeroes),
    document(maxima),
    document(halves),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_four_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n13\r\n",
    "2\n\n3\n\n13\n",
])
suite.add_many("11_state", [
    document([3, 13, 3, 13]),
    document([13, 3]),
    document([LIMIT, 1, LIMIT, 1]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT, LIMIT]))
suite.add("13_long_run", "hundred_near_max", document([LIMIT - 1] * 100))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 99 + [1]))
suite.add("15_envelope", "no_final_newline", "2\n3\n13", raw=True)
suite.add("15_envelope", "tabs", "2\n\t3\n13\n")
suite.add("15_envelope", "leading_zero_length", "1\n00013\n")
suite.skip("16_recursion", "the solution is an iterative table, there is no recursion")
suite.skip("17_memory", "the only allocation is one int table of a million entries")
suite.skip("18_precision", "all arithmetic is exact integers below 30000, no rounding")
suite.skip("19_collision", "no hashing is used, only an array indexed by length")
suite.skip("20_heuristic_trap", "the linear recurrence is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
