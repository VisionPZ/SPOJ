#!/usr/bin/env python3
import itertools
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

SAMPLE = "2\n3 6\n7 10\n"
LIMIT = 100000


def sieve(limit):
    prime = [True] * (limit + 1)
    prime[0] = False
    prime[1] = False
    for p in range(2, int(limit ** 0.5) + 1):
        if prime[p]:
            for multiple in range(p * p, limit + 1, p):
                prime[multiple] = False
    return prime


IS_PRIME = sieve(LIMIT)


def strictly_not_prime(n):
    digits = str(n)
    for length in range(1, len(digits) + 1):
        for combo in itertools.combinations(digits, length):
            if IS_PRIME[int("".join(combo))]:
                return False
    return True


def trial_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def slow_strictly_not_prime(n):
    digits = str(n)
    for length in range(1, len(digits) + 1):
        for combo in itertools.combinations(digits, length):
            if trial_prime(int("".join(combo))):
                return False
    return True


for value in range(1, 1001):
    assert strictly_not_prime(value) == slow_strictly_not_prime(value), value

PREFIX = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    PREFIX[value] = PREFIX[value - 1] + (1 if strictly_not_prime(value) else 0)


def count_between(low, high):
    if low > high:
        low, high = high, low
    return PREFIX[high] - PREFIX[low - 1]


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        position += 2
        lines.append(str(count_between(low, high)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for low, high in cases:
        text += f"{low} {high}\n"
    return text


MAX_INPUT = document([(100000, 100000)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 100000)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN111", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 2)]),
    document([(1, 10)]),
])
suite.add_many("03_boundary", [
    document([(1, 100000)]),
    document([(99999, 100000)]),
    document([(100000, 100000)]),
])
suite.add_many("04_structured", [
    document([(value, value) for value in range(1, 101)]),
    document([(value, value) for value in range(100000, 99900, -1)]),
    document([(1, value) for value in range(1, 101)]),
])
suite.add_many("05_adversarial", [
    document([(1, 100000)] * 7),
    document([(41, 149)]),
    document([(409, 409)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 50)):
        first = rng.randint(1, 100000)
        second = rng.randint(1, 100000)
        cases.append((min(first, second), max(first, second)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 21) for second in range(1, 21)]
    for index in range(0, len(pairs), 40):
        yield f"g{index:04d}", document(pairs[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  6 \n",
    "2\n\n3 6\n\n7 10\n\n",
])
suite.add_many("11_state", [
    document([(3, 6), (7, 10), (3, 6)]),
    document([(7, 10)] * 3),
])
suite.add("12_numeric", "extremes", document([(1, 1), (100000, 100000), (99999, 99999)]))
suite.add("13_long_run", "repeated_max_pair", document([(77777, 88888)] * 100000))
suite.add("14_extreme", "combined_maxima", document(
    [(1, 1), (100000, 100000), (1, 100000), (49999, 50001), (2, 99999)] * 20000))
suite.add("15_envelope", "no_final_newline", "1\n3 6", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t6\n")
suite.add("15_envelope", "crlf", "1\r\n3 6\r\n")
suite.add("15_envelope", "leading_zeros", "1\n0003 0006   \n")
suite.skip("16_recursion", "the algorithm is a flat loop over digits with no recursive call")
suite.skip("17_memory", "the whole state is a 100001-entry prefix table of 32-bit counts")
suite.skip("18_precision", "answers are exact integer counts below 100001, with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup appears anywhere in the algorithm")
suite.add("20_heuristic_trap", "non_contiguous_prime",
          document([(481, 481), (681, 681), (9481, 9481)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
