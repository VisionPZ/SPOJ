#!/usr/bin/env python3
import bisect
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

LIMIT = 10 ** 6

is_prime = bytearray([1]) * (LIMIT + 1)
is_prime[0] = is_prime[1] = 0
value = 2
while value * value <= LIMIT:
    if is_prime[value]:
        is_prime[value * value:LIMIT + 1:value] = bytearray(
            (LIMIT - value * value) // value + 1)
    value += 1
factor_sum = [0] * (LIMIT + 1)
for prime in range(2, LIMIT + 1):
    if not is_prime[prime]:
        continue
    for multiple in range(prime, LIMIT + 1, prime):
        factor_sum[multiple] += prime
order = [0] * (LIMIT + 1)
for number in range(2, LIMIT + 1):
    order[number] = 1 if factor_sum[number] == number else order[factor_sum[number]] + 1
MAX_ORDER = max(order)
POSITIONS = [[] for _ in range(MAX_ORDER + 1)]
for number in range(2, LIMIT + 1):
    POSITIONS[order[number]].append(number)


def formula(low, high, wanted):
    if wanted < 1 or wanted > MAX_ORDER:
        return 0
    values = POSITIONS[wanted]
    return bisect.bisect_right(values, high) - bisect.bisect_left(values, low)


SAMPLE = "1\n90 90 3\n"
SECOND_SAMPLE = ("5\n2 9 1\n2 9 2\n800 810 4\n999999 1000000 2\n"
                 "100000 1000000 1000000\n")


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        wanted = int(tokens[position + 2])
        position += 3
        lines.append(str(formula(low, high, wanted)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n"
assert oracle(SECOND_SAMPLE) == "4\n4\n5\n2\n0\n"


def document(queries):
    text = f"{len(queries)}\n"
    for low, high, wanted in queries:
        text += f"{low} {high} {wanted}\n"
    return text


MAX_QUERIES = 100000
MAX_INPUT = document([(1000000, 1000000, 1000000)] * MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_ORDER = max(range(1, MAX_ORDER + 1), key=lambda wanted: len(POSITIONS[wanted]))
MAX_OUTPUT = document([(2, 1000000, MAX_OUTPUT_ORDER)] * MAX_QUERIES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2013H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2, 1)]),
    document([(2, 2, 2)]),
    document([(3, 3, 1)]),
    document([(4, 4, 2)]),
    document([(2, 10, 1)]),
])
suite.add_many("03_boundary", [
    document([(2, 1000000, 1)]),
    document([(2, 1000000, MAX_ORDER)]),
    document([(1000000, 1000000, 2)]),
    document([(999983, 1000000, 1)]),
])
suite.add_many("04_structured", [
    document([(2, 1000, wanted) for wanted in range(1, MAX_ORDER + 2)]),
    document([(1000000 - 1000, 1000000, wanted) for wanted in range(1, MAX_ORDER + 1)]),
    document([(2, 1000000, wanted) for wanted in range(1, MAX_ORDER + 1)]),
    document([(low, high, 1) for low in range(2, 500, 97) for high in (low, 1000000)]),
])
suite.add_many("05_adversarial", [
    document([(2, 1000000, 1000000), (2, 1000000, MAX_ORDER + 1)]),
    document([(999999, 1000000, 1), (999999, 1000000, 2)]),
    document([(2, 3, MAX_ORDER), (4, 4, 1), (6, 6, 1)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(2, 1000000), rng.randint(2, 1000000), rng.randint(1, MAX_ORDER + 2))
     for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    queries = [(low, high, wanted)
               for low in range(2, 9) for high in range(low, 9)
               for wanted in range(1, MAX_ORDER + 2)]
    for index in range(0, len(queries), 15):
        yield f"g{index:03d}", document(queries[index:index + 15])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_order", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  9  1 \n",
    "1\r\n90 90 3\r\n",
    "\n\n2\n\n2 9 1\n\n9 9 12\n\n",
    "2\n2\t9\t1\n999999\t1000000\t2\n",
])
suite.add_many("11_state", [
    document([(90, 90, 3), (90, 90, 3), (90, 90, 3)]),
    document([(2, 9, 1), (2, 9, 2), (2, 9, 1)]),
])
suite.add_many("12_numeric", [
    document([(1000000, 1000000, MAX_ORDER), (1000000, 1000000, 1)]),
    document([(2, 1000000, MAX_ORDER), (2, 1000000, MAX_OUTPUT_ORDER)]),
])
suite.add("13_long_run", "many_full_range", document(
    [(2, 1000000, wanted % MAX_ORDER + 1) for wanted in range(50000)]))
suite.add("14_extreme", "combined_maxima", document(
    [(2, 1000000, wanted) for wanted in
     [MAX_OUTPUT_ORDER, MAX_ORDER, 1, 1000000] * 25000]))
suite.add("15_envelope", "no_final_newline",
          "2\n2\t9\t1\n999999\t1000000\t2", raw=True)
suite.add("15_envelope", "leading_zeros",
          "2\n000002 000009 000001\n999999 1000000 000002\n")
suite.skip("16_recursion", "the game chain is computed iteratively from a sieve over n <= 10^6")
suite.skip("17_memory", "the largest allocation is a few arrays of 10^6 integers, far below any judge limit")
suite.skip("18_precision", "all counts are integers below 10^6, exact in 64-bit arithmetic with no rounding")
suite.skip("19_collision", "the algorithm uses sorted position lists and binary search, with no hashing")
suite.skip("20_heuristic_trap", "the order is computed exactly for every n by dynamic programming, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
