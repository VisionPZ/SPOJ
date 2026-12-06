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

MAXIMUM_LIMIT = 10_000_000
MAXIMUM_STEP = 100
PRIME_BOUND = math.isqrt(MAXIMUM_LIMIT)
TAU_CACHE = {}


def build_small_primes(bound):
    flags = bytearray(b"\x01") * (bound + 1)
    flags[0:2] = b"\x00\x00"
    for candidate in range(2, math.isqrt(bound) + 1):
        if flags[candidate]:
            flags[candidate * candidate::candidate] = b"\x00" * (
                (bound - candidate * candidate) // candidate + 1)
    return [value for value in range(2, bound + 1) if flags[value]]


SMALL_PRIMES = build_small_primes(PRIME_BOUND)


def divisor_count(value):
    cached = TAU_CACHE.get(value)
    if cached is not None:
        return cached
    remaining = value
    total = 1
    for prime in SMALL_PRIMES:
        if prime * prime > remaining:
            break
        if remaining % prime == 0:
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            total *= exponent + 1
    if remaining > 1:
        total *= 2
    TAU_CACHE[value] = total
    return total


def brute_divisor_count(value):
    total = 0
    candidate = 1
    while candidate * candidate <= value:
        if value % candidate == 0:
            total += 1 if candidate * candidate == value else 2
        candidate += 1
    return total


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_total = tokens[0]
    number_limits = []
    progression_steps = []
    cursor = 1
    for _ in range(case_total):
        number_limits.append(tokens[cursor])
        progression_steps.append(tokens[cursor + 1])
        cursor += 2
    groups = {}
    for index in range(case_total):
        groups.setdefault(progression_steps[index], []).append(index)
    answers = [None] * case_total
    for step, indexes in groups.items():
        indexes.sort(key=lambda index: number_limits[index])
        term_index = 0
        best_value = 0
        best_count = 0
        position = 0
        while position < len(indexes):
            limit = number_limits[indexes[position]]
            while True:
                value = 1 + term_index * step + term_index * (term_index + 1) // 2
                if value > limit:
                    break
                count = divisor_count(value)
                if count > best_count:
                    best_count = count
                    best_value = value
                term_index += 1
            while position < len(indexes) and number_limits[indexes[position]] <= limit:
                answers[indexes[position]] = (best_value, best_count)
                position += 1
    lines = [f"Scenario #{index + 1}: {answers[index][0]} {answers[index][1]}"
             for index in range(case_total)]
    return "\n".join(lines) + "\n"


SAMPLE = """4
4 0
28 1
2 2
78 3
"""
SAMPLE_OUT = """Scenario #1: 4 3
Scenario #2: 28 6
Scenario #3: 1 1
Scenario #4: 40 8
"""


def block(cases):
    return str(len(cases)) + "\n" + "".join(f"{limit} {step}\n" for limit, step in cases)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        style = rng.randrange(4)
        if style == 0:
            limit = rng.randint(1, MAXIMUM_LIMIT)
        elif style == 1:
            limit = rng.randint(1, 1000)
        elif style == 2:
            limit = rng.randint(9_000_000, MAXIMUM_LIMIT)
        else:
            limit = rng.randint(1, 100_000)
        cases.append((limit, rng.randint(0, MAXIMUM_STEP)))
    return block(cases)


def exhaustive_blocks():
    yield "small_n", block([(limit, step) for limit in range(1, 31)
                            for step in range(0, 6)])
    yield "small_k", block([(limit, step) for limit in range(1, 13)
                            for step in range(6, 13)])
    yield "all_steps", block([(limit, step) for limit in range(1, 6)
                              for step in range(0, MAXIMUM_STEP + 1)])


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n100 0\n") == "Scenario #1: 56 8\n"
assert oracle("1\n28 1\n") == "Scenario #1: 28 6\n"
assert oracle("1\n78 3\n") == "Scenario #1: 40 8\n"
assert divisor_count(1) == 1
assert divisor_count(8648640) == 448
for small_value in range(1, 2001):
    assert divisor_count(small_value) == brute_divisor_count(small_value)

suite = Suite("VPL0_C", oracle, ROOT, level=2,
              max_input_bytes=2382177, max_output_bytes=5817607)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([(1, 0)]),
    block([(1, 100)]),
    block([(2, 0)]),
    block([(2, 1)]),
    block([(3, 0)]),
    block([(3, 100)]),
    block([(1, 0), (2, 0)]),
    block([(1, 0), (1, 1), (1, 100)]),
    block([(6, 2)]),
    block([(7, 0)]),
])
suite.add_many("03_boundary", [
    block([(MAXIMUM_LIMIT, 0)]),
    block([(MAXIMUM_LIMIT, 100)]),
    block([(MAXIMUM_LIMIT, 50)]),
    block([(MAXIMUM_LIMIT - 1, 0)]),
    block([(MAXIMUM_LIMIT, 1)]),
    block([(1, 0), (MAXIMUM_LIMIT, 0)]),
    block([(9_999_999, 37), (MAXIMUM_LIMIT, 0)]),
    block([(9_999_991, 100), (9_999_990, 100)]),
    block([(2, 0), (MAXIMUM_LIMIT, 100)]),
    block([(999_999, 100), (1_000_000, 0), (1_000_001, 100)]),
])
suite.add_many("04_structured", [
    block([(MAXIMUM_LIMIT, 0)] * 101),
    block([(MAXIMUM_LIMIT, step) for step in range(0, MAXIMUM_STEP + 1)]),
    block([(12_345, step) for step in range(0, MAXIMUM_STEP + 1)]),
    block([(limit, 7) for limit in range(1, 201)]),
    block([(limit, 7) for limit in range(200, 0, -1)]),
    block([(777_777, 42)] * 50),
    block([(MAXIMUM_LIMIT - index, 100) for index in range(50)]),
    block([(500_000 + (index % 3), index % 7) for index in range(120)]),
])
suite.add_many("05_adversarial", [
    block([(MAXIMUM_LIMIT, 0)] * 200_000),
    block([(MAXIMUM_LIMIT, index % (MAXIMUM_STEP + 1)) for index in range(200_000)]),
])
suite.random_cases(random_block, seeds=32, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "varied", block(
    [(MAXIMUM_LIMIT - (index % 1000), index % (MAXIMUM_STEP + 1))
     for index in range(200_000)]))
suite.add("09_max_output", "wide", block(
    [(MAXIMUM_LIMIT if index % 2 == 0 else MAXIMUM_LIMIT - 1, (index * 37) % (MAXIMUM_STEP + 1))
     for index in range(200_000)]))
suite.add_many("10_format", [
    "2\n\n5 2\n\n100 7\n\n",
    "2\n  5   2  \n 100    7 \n",
    "2\r\n5 2\r\n100 7\r\n",
    "2\n5\t2\n100\t7\n",
    "3\n5 2\n\n\n100 7\n1 0\n",
])
suite.add_many("11_state", [
    block([(1_000_000, 50)] * 30),
    block([(1_000_000, 50), (1, 0)] * 15),
    block([(MAXIMUM_LIMIT, 0), (MAXIMUM_LIMIT, 100)] * 10),
    block([(5, 0), (100_000, 7)] * 20),
    block([(9_999_999, 13), (10, 13)] * 12),
])
suite.add_many("12_numeric", [
    block([(MAXIMUM_LIMIT, 0), (9_999_999, 1), (8_648_640, 2), (7_207_200, 3)]),
    block([(MAXIMUM_LIMIT, 100), (MAXIMUM_LIMIT, 99), (MAXIMUM_LIMIT - 10, 100)]),
    block([(8_648_640, 0)]),
    block([(8_648_640 - index, 0) for index in range(50)]),
    block([(8_648_640, step) for step in range(0, 51)]),
])

suite.add("13_long_run", "max_step_repeated",
          block([(MAXIMUM_LIMIT, MAXIMUM_STEP)] * 100_000))
suite.add("14_extreme", "two_steps_repeated",
          block([(MAXIMUM_LIMIT, MAXIMUM_STEP - (index % 2)) for index in range(150_000)]))
suite.add("15_envelope", "no_newline", "2\n5 2\n100 7", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002\n0000000005 0002\n0000100 0007\n", raw=True)
suite.add("15_envelope", "crlf", "3\r\n5 2\r\n100 7\r\n1 0\r\n", raw=True)
suite.add("15_envelope", "tabs", "3\n5\t2\n100\t7\n1\t0\n", raw=True)
suite.add("17_memory", "sieve_table",
          block([(MAXIMUM_LIMIT, index % 101) for index in range(20_000)]))
suite.skip("16_recursion", "The chain is enumerated by a counting loop and a binary search; the statement has no recursive structure.")
suite.skip("18_precision", "Every bound, term and divisor count is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution indexes a dense smallest-prime-factor array and never builds a hash table.")
suite.skip("20_heuristic_trap", "The statement asks for the exact maximum divisor count; the solution scans every chain term and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
