#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SIEVE_LIMIT = 1000000

LEAST = [0] * (SIEVE_LIMIT + 1)
EXPO = [0] * (SIEVE_LIMIT + 1)
REST = [0] * (SIEVE_LIMIT + 1)
CUBE_DIV = [0] * (SIEVE_LIMIT + 1)
PRIMES = []
CUBE_DIV[1] = 1
for value in range(2, SIEVE_LIMIT + 1):
    if LEAST[value] == 0:
        PRIMES.append(value)
        LEAST[value] = value
        EXPO[value] = 1
        REST[value] = 1
        CUBE_DIV[value] = 4
    for prime in PRIMES:
        following = value * prime
        if following > SIEVE_LIMIT:
            break
        LEAST[following] = prime
        if prime == LEAST[value]:
            EXPO[following] = EXPO[value] + 1
            REST[following] = REST[value]
            CUBE_DIV[following] = CUBE_DIV[REST[value]] * (3 * EXPO[following] + 1)
            break
        EXPO[following] = 1
        REST[following] = value
        CUBE_DIV[following] = CUBE_DIV[value] * 4
PREFIX = [0] * (SIEVE_LIMIT + 1)
running = 0
for value in range(1, SIEVE_LIMIT + 1):
    running += CUBE_DIV[value]
    PREFIX[value] = running

PRIME_TOTAL = len(PRIMES)
SINGLE_CACHE = {}


def oracle_single(bound):
    cached = SINGLE_CACHE.get(bound)
    if cached is not None:
        return cached
    if bound <= SIEVE_LIMIT:
        SINGLE_CACHE[bound] = PREFIX[bound]
        return PREFIX[bound]
    root = isqrt(bound)
    values = []
    left = 1
    while left <= bound:
        right = bound // (bound // left)
        values.append(bound // left)
        left = right + 1
    count = len(values)
    prime_count = [value - 1 for value in values]
    for prime in PRIMES:
        square = prime * prime
        if square > bound:
            break
        if prime - 1 <= root:
            before = prime_count[count - prime + 1]
        else:
            before = prime_count[bound // (prime - 1) - 1]
        last = count - square + 1 if square <= root else bound // square
        for index in range(last):
            quotient = values[index] // prime
            if quotient <= root:
                slot = count - quotient
            else:
                slot = bound // quotient - 1
            prime_count[index] -= prime_count[slot] - before

    def slot(value):
        if value <= root:
            return count - value
        return bound // value - 1

    def sum_above(value, excluded):
        if excluded >= PRIME_TOTAL or PRIMES[excluded] > value:
            return 0
        result = 4 * (prime_count[slot(value)] - excluded)
        index = excluded
        while index < PRIME_TOTAL:
            prime = PRIMES[index]
            if prime * prime > value:
                break
            result += 4 * sum_above(value // prime, index + 1)
            power = prime * prime
            exponent = 2
            while power <= value:
                result += (3 * exponent + 1) * (1 + sum_above(value // power, index + 1))
                if power > value // prime:
                    break
                power *= prime
                exponent += 1
            index += 1
        return result

    answer = 1 + sum_above(bound, 0)
    SINGLE_CACHE[bound] = answer
    return answer


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        lines.append(str(oracle_single(int(tokens[index + 1]))))
    return "\n".join(lines) + "\n"


SAMPLE = "5\n1\n2\n3\n10\n100\n"
SAMPLE_OUT = "1\n5\n9\n73\n2302\n"
assert oracle(SAMPLE) == SAMPLE_OUT


def brute(limit):
    total = 0
    for value in range(1, limit + 1):
        remaining = value
        count = 1
        prime = 2
        while prime * prime <= remaining:
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            count *= 3 * exponent + 1
            prime += 1
        if remaining > 1:
            count *= 4
        total += count
    return total


for small in range(1, 301):
    assert oracle_single(small) == brute(small), small
assert oracle_single(10 ** 5) == brute(10 ** 5)
assert oracle_single(10 ** 6) == PREFIX[10 ** 6]
assert oracle_single(10 ** 9) == 703273558660
assert oracle_single(10 ** 10) == 9234718778104
assert oracle_single(10 ** 11) == 118492036173307


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def single(value):
    return document([value])


generator = random.Random(20261214)
MAX_INPUT = document([generator.randint(1, 10000) for _ in range(10000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([generator.randint(990000, 1000000) for _ in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIVCNT3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    single(1),
    single(2),
    document([1, 1]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    single(10 ** 11),
    single(10 ** 11 - 1),
    document([10 ** 11 - 1, 10 ** 11]),
    document([999999, 1000000, 1000001]),
    document([10 ** 6, 10 ** 6 + 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([777] * 100),
    document([2 ** k for k in range(1, 28)]),
    document([k * k for k in range(1, 101)]),
    document([index % 7 + 1 for index in range(700)]),
])
suite.add_many("05_adversarial", [
    single(99999999977),
    single(2 ** 36),
    single(735134400),
    single(10 ** 10 - 1),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) if index < 15 else rng.randint(1, 100000000)
     for index in range(20)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 301))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)


def format_variants():
    base = "5\n1\n2\n3\n10\n100\n"
    yield "crlf", base.replace("\n", "\r\n")
    yield "tabs", "5\n1\t2\t3\t10\t100\n"
    yield "spare_spaces", "  5  \n 1  2 3   10 100 \n"
    yield "leading_zeros", "0005\n0001\n0002\n0003\n0010\n0100\n"
    yield "blank_runs", "\n\n5\n\n1\n\n2\n\n3\n\n10\n\n100\n\n"
    yield "no_final_newline", base.rstrip("\n")


for label, text in format_variants():
    suite.add("10_format", label, text, raw=True)

suite.add_many("11_state", [
    document([12345] * 20),
    document([1, 2, 3, 10, 100] * 20),
    document([100000, 99999] * 20),
])
suite.add_many("12_numeric", [
    single(10 ** 10),
    document([10 ** 10, 10 ** 9, 10 ** 8]),
    document([10 ** 9 + 7, 2 ** 30, 3 ** 20]),
    document([1, 10 ** 11]),
])
suite.add("13_long_run", "hundred_max_queries", document([10 ** 11] * 100))
suite.add("14_extreme", "combined_maxima", document(
    [10 ** 11, 10 ** 10, 10 ** 9, 10 ** 8, 10 ** 6, 1]))
suite.add("15_envelope", "no_newline", "2\n1\n100000000000", raw=True)
suite.add("15_envelope", "cr_only", "3\r1\r2\r100000000000\r", raw=True)
suite.add("15_envelope", "leading_zero_token", "1\n0100000000000\n", raw=True)
suite.add("15_envelope", "tabs_everywhere", "2\n\t1\t\n\t2\t\n", raw=True)
suite.add_many("16_recursion", [
    single(223092870),
    document([2 ** 30, 3 ** 20]),
])
suite.add("17_memory", "full_slot_table", document([10 ** 11, 10 ** 11]))
suite.skip("18_precision", "The statement asks for an exact integer divisor sum with no floating-point input, output or tolerance to round.")
suite.skip("19_collision", "The solution uses dense arrays indexed by arithmetic slot, with no hash table or key set that can collide.")
suite.skip("20_heuristic_trap", "The statement asks for an exact divisor sum and the solution evaluates the multiplicative recursion exactly, making no greedy or local choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
