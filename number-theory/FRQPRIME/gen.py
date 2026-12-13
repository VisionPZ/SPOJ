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

MAX_N = 100000

is_prime = [True] * (MAX_N + 1)
is_prime[0] = is_prime[1] = False
for value in range(2, int(MAX_N ** 0.5) + 1):
    if is_prime[value]:
        for multiple in range(value * value, MAX_N + 1, value):
            is_prime[multiple] = False
PRIMES = [value for value in range(2, MAX_N + 1) if is_prime[value]]
PREFIX = [0] * (MAX_N + 1)
for value in range(1, MAX_N + 1):
    PREFIX[value] = PREFIX[value - 1] + (1 if is_prime[value] else 0)
PRIME_TOTAL = len(PRIMES)

SAMPLE = "4\n2 1\n5 2\n5 1\n9 3\n"


def count_ranges(limit, needed):
    if needed == 0:
        return (limit - 1) * limit // 2
    total_primes = PREFIX[limit]
    if needed > total_primes:
        return 0
    total = 0
    for index in range(needed - 1, total_primes):
        left = PRIMES[index - needed + 1]
        if index + 1 < total_primes:
            length = PRIMES[index + 1] - PRIMES[index]
        else:
            length = limit - PRIMES[index] + 1
        total += (left - 1) * length
    return total


def brute(limit, needed):
    total = 0
    for low in range(2, limit + 1):
        primes = 0
        for high in range(low, limit + 1):
            if is_prime[high]:
                primes += 1
            if primes >= needed:
                total += 1
    return total


for limit in range(2, 30):
    for needed in range(0, 9):
        assert count_ranges(limit, needed) == brute(limit, needed), (limit, needed)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        limit = int(tokens[position])
        needed = int(tokens[position + 1])
        position += 2
        lines.append(str(count_ranges(limit, needed)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n4\n9\n8\n"


def document(cases):
    text = f"{len(cases)}\n"
    for limit, needed in cases:
        text += f"{limit} {needed}\n"
    return text


MAX_INPUT = document([(MAX_N, 10000)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(MAX_N, 0)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FRQPRIME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 0)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(3, 0)]),
    document([(2, 0), (2, 1), (3, 1)]),
])
suite.add_many("03_boundary", [
    document([(MAX_N, 0)]),
    document([(MAX_N, 1)]),
    document([(MAX_N, PRIME_TOTAL)]),
    document([(MAX_N, PRIME_TOTAL + 1)]),
    document([(MAX_N, 10000)]),
    document([(2, 10000)]),
    document([(99991, PRIME_TOTAL)]),
])
suite.add_many("04_structured", [
    document([(MAX_N, PRIME_TOTAL)] * 100),
    document([(value, 1) for value in range(2, 102)]),
    document([(50000, 4800)] * 100),
    document([(value, 0) for value in range(100000, 99900, -1)]),
])
suite.add_many("05_adversarial", [
    document([(MAX_N, PRIME_TOTAL - 1)]),
    document([(MAX_N, 2)]),
    document([(99991, PRIME_TOTAL - 1)]),
    document([(100000, 5000)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(2, MAX_N), rng.choice([
        rng.randint(0, 20),
        rng.randint(0, 10000),
        rng.randint(9000, 10000),
        PRIME_TOTAL - rng.randint(0, 3),
    ])) for _ in range(count)]),
    seeds=32, per_seed=6)


def exhaustive_blocks():
    cases = [(limit, needed) for limit in range(2, 16) for needed in range(0, 6)]
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_full_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 2 1 \n 5 2 \n 5 1 \n 9 3 \n",
    "1\r\n5 2\r\n",
    "1\n5\t2\n",
    "2\n\n5 2\n\n2 1\n",
])
suite.add_many("11_state", [
    document([(5, 2), (5, 2)]),
    document([(MAX_N, 0), (2, 1), (MAX_N, 0), (2, 1)]),
    document([(2, 1), (MAX_N, 0)]),
])
suite.add_many("12_numeric", [
    document([(MAX_N, 0), (MAX_N, 0)]),
    document([(MAX_N, 0), (MAX_N, 1), (MAX_N, 10000), (2, 0)]),
    document([(MAX_N, 1), (MAX_N, 2), (MAX_N, 3)]),
])
suite.add("13_long_run", "repeated_prime_dense", document([(99991, 4800)] * 100))
suite.add("14_extreme", "mixed_maxima",
          document([(MAX_N, 0)] * 50 + [(MAX_N, 10000)] * 50))
suite.add("15_envelope", "no_final_newline", "1\n5 2", raw=True)
suite.add_many("15_envelope", [
    ("trailing_spaces", "1\n5 2 \n", ""),
    ("tabs_everywhere", "2\n5\t2\n9\t3\n", ""),
])
suite.skip("16_recursion", "the statement is a flat range count with no recursive structure")
suite.add("17_memory", "half_dense", document([(MAX_N, 5000)] * 50 + [(MAX_N, 5001)] * 50))
suite.add("18_precision", "int32_overflow",
          document([(65535, 0), (65536, 0), (65537, 0), (92681, 0), (92682, 0), (92683, 0)]))
suite.skip("19_collision", "no hashing or key comparison is used, only integer arithmetic")
suite.add("20_heuristic_trap", "exactly_k_vs_at_least_k", document([(10, 2), (10, 1), (100, 25)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
