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

MASK = (1 << 64) - 1
SIEVE_LIMIT = 1000000

PRIMES = []
_SIEVE = bytearray(SIEVE_LIMIT + 1)
for _value in range(2, SIEVE_LIMIT + 1):
    if not _SIEVE[_value]:
        PRIMES.append(_value)
        for _multiple in range(_value * _value, SIEVE_LIMIT + 1, _value):
            _SIEVE[_multiple] = 1

TABLE_CACHE = {}
ANSWER_CACHE = {}


def prime_table(bound):
    cached = TABLE_CACHE.get(bound)
    if cached is not None:
        return cached
    root = isqrt(bound)
    values = []
    left = 1
    while left <= bound:
        right = bound // (bound // left)
        values.append(bound // left)
        left = right + 1
    count = len(values)
    prime_count = [value - 1 for value in values]

    def slot(value):
        if value <= root:
            return count - value
        return bound // value - 1

    for prime in PRIMES:
        square = prime * prime
        if square > bound:
            break
        before = prime_count[slot(prime - 1)]
        last = count - square + 1 if square <= root else bound // square
        for index in range(last):
            quotient = values[index] // prime
            prime_count[index] -= prime_count[slot(quotient)] - before
    TABLE_CACHE[bound] = (prime_count, slot)
    return TABLE_CACHE[bound]


def oracle_single(bound, factor):
    assert 1 <= bound <= 10 ** 10, bound
    assert 1 <= factor <= 10 ** 10, factor
    key = (bound, factor)
    cached = ANSWER_CACHE.get(key)
    if cached is not None:
        return cached
    if bound == 1:
        ANSWER_CACHE[key] = 1
        return 1
    prime_count, slot = prime_table(bound)
    prime_total = len(PRIMES)

    def sum_above(value, excluded):
        if excluded < prime_total and PRIMES[excluded] > value:
            return 0
        result = ((factor + 1) * (prime_count[slot(value)] - excluded)) & MASK
        index = excluded
        while index < prime_total:
            prime = PRIMES[index]
            if prime * prime > value:
                break
            result = (result + (factor + 1) *
                      sum_above(value // prime, index + 1)) & MASK
            power = prime * prime
            exponent = 2
            while power <= value:
                result = (result + (exponent * factor + 1) *
                          (1 + sum_above(value // power, index + 1))) & MASK
                if power > value // prime:
                    break
                power *= prime
                exponent += 1
            index += 1
        return result

    answer = (1 + sum_above(bound, 0)) & MASK
    ANSWER_CACHE[key] = answer
    return answer


def oracle(text):
    tokens = text.split()
    lines = []
    for case in range(int(tokens[0])):
        bound = int(tokens[2 * case + 1])
        factor = int(tokens[2 * case + 2])
        lines.append(str(oracle_single(bound, factor)))
    return "\n".join(lines) + "\n"


def brute(bound, factor):
    total = 0
    for value in range(1, bound + 1):
        remaining = value
        count = 1
        prime = 2
        while prime * prime <= remaining:
            exponent = 0
            while remaining % prime == 0:
                remaining //= prime
                exponent += 1
            if exponent:
                count *= exponent * factor + 1
            prime += 1
        if remaining > 1:
            count *= factor + 1
        total = (total + count) & MASK
    return total


for small in range(1, 121):
    for scale in (1, 2, 3, 10, 10 ** 10):
        assert oracle_single(small, scale) == brute(small, scale), (small, scale)
assert oracle_single(200000, 2) == brute(200000, 2)
assert oracle_single(10 ** 9, 10 ** 10) == 11871981402603516416
assert oracle_single(10 ** 10, 10 ** 10) == 14767338426208006144

SAMPLE = "5\n1 3\n2 3\n3 3\n10 3\n100 3\n"
assert oracle(SAMPLE) == "1\n5\n9\n73\n2302\n"


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{n} {k}\n" for n, k in pairs)


def single(n, k):
    return document([(n, k)])


generator = random.Random(20261214)
MAX_INPUT = document([(generator.randint(1, 10000),
                       generator.randint(1, 10 ** 10)) for _ in range(10000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10000, generator.randint(1, 10 ** 10))
                       for _ in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIVCNTK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    single(1, 1),
    single(1, 10 ** 10),
    document([(1, 1), (1, 2)]),
    document([(1, 1), (2, 1), (3, 1)]),
])
suite.add_many("03_boundary", [
    single(10 ** 10, 10 ** 10),
    single(10 ** 10 - 1, 10 ** 10 - 1),
    document([(10 ** 10 - 1, 5), (10 ** 10, 5)]),
    document([(99999, 1), (100000, 1), (100001, 1)]),
])
suite.add_many("04_structured", [
    document([(value, 1) for value in range(1, 101)]),
    document([(value, 3) for value in range(100, 0, -1)]),
    document([(777, factor) for factor in range(1, 101)]),
    document([(2 ** exponent, exponent) for exponent in range(1, 34)]),
    document([(value * value, value) for value in range(1, 101)]),
    document([(index % 7 + 1, 10 ** 10 - index) for index in range(700)]),
])
suite.add_many("05_adversarial", [
    single(9999999967, 9999999967),
    single(2 ** 33, 2 ** 33),
    single(735134400, 735134400),
    single(10 ** 10 - 1, 12345),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 10 ** 5), rng.randint(1, 10 ** 10)) for _ in range(20)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 301))
    for index in range(0, len(values), 10):
        block = values[index:index + 10]
        yield f"g{index:03d}", document([(value, value % 5 + 1) for value in block])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)


def format_variants():
    base = "3\n1 3\n2 3\n10000000000 5\n"
    yield "crlf", base.replace("\n", "\r\n")
    yield "tabs", "2\n1\t3\t\n10000000000\t5\t\n"
    yield "spare_spaces", "  2  \n 1  3   2 4 \n"
    yield "leading_zeros", f"2\n0001 0000000003\n0{10 ** 10} 0000000005\n"
    yield "blank_runs", "\n\n2\n\n1 3\n\n10000000000 5\n\n"
    yield "no_final_newline", base.rstrip("\n")


for label, text in format_variants():
    suite.add("10_format", label, text, raw=True)

suite.add_many("11_state", [
    document([(12345, 7)] * 20),
    document([(1, 1), (2, 3), (10, 100)] * 20),
    document([(100000, 99999)] * 20),
])
suite.add_many("12_numeric", [
    single(10 ** 10, 1),
    document([(10 ** 9 + 7, 2 ** 30), (2 ** 30, 3 ** 20)]),
    document([(1, 10 ** 10), (10 ** 10, 10 ** 10 - 1)]),
])
suite.add("13_long_run", "five_max_queries", document([(10 ** 10, 10 ** 10)] * 5))
suite.add("14_extreme", "combined_maxima", document(
    [(10 ** 10, 10 ** 10), (10 ** 10 - 1, 10 ** 10 - 1),
     (10 ** 9, 10 ** 9), (10 ** 8, 10 ** 8), (10 ** 7, 10 ** 7)]))
suite.add("15_envelope", "no_newline", "2\n1 3\n10000000000 5", raw=True)
suite.add("15_envelope", "cr_only", "3\r1 3\r2 3\r10000000000 5\r", raw=True)
suite.add("15_envelope", "leading_zero_token", f"1\n0{10 ** 10} 0000000005\n", raw=True)
suite.add("15_envelope", "tabs_everywhere", "2\n\t1\t3\t\n\t2\t4\t\n", raw=True)
suite.add_many("16_recursion", [
    single(223092870, 3),
    document([(2 ** 33, 5), (3 ** 20, 7)]),
])
suite.add("17_memory", "full_slot_table", document(
    [(10 ** 10, 10 ** 10), (10 ** 10, 10 ** 10 - 2)]))
suite.skip("18_precision", "The statement asks for an exact integer answer modulo 2^64, with no floating-point input, output or tolerance to round.")
suite.skip("19_collision", "The solution uses dense arrays indexed by arithmetic slot, with no hash table or key set that can collide.")
suite.skip("20_heuristic_trap", "The statement asks for an exact divisor sum and the solution evaluates the multiplicative recursion exactly, making no greedy or local choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
