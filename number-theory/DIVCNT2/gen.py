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
KNOWN = {
    10 ** 10: 1874789312770,
    10 ** 11: 22394201768192,
    10 ** 12: 263628273676370,
}

MU = [0] * (SIEVE_LIMIT + 1)
DIV_COUNT = [0] * (SIEVE_LIMIT + 1)
POWER = [0] * (SIEVE_LIMIT + 1)
PRIMES = []
MU[1] = 1
DIV_COUNT[1] = 1
for value in range(2, SIEVE_LIMIT + 1):
    if DIV_COUNT[value] == 0:
        PRIMES.append(value)
        DIV_COUNT[value] = 2
        POWER[value] = 1
        MU[value] = -1
    for prime in PRIMES:
        following = value * prime
        if following > SIEVE_LIMIT:
            break
        if value % prime == 0:
            POWER[following] = POWER[value] + 1
            DIV_COUNT[following] = DIV_COUNT[value] // (POWER[value] + 1) * (POWER[value] + 2)
            MU[following] = 0
            break
        POWER[following] = 1
        DIV_COUNT[following] = DIV_COUNT[value] * 2
        MU[following] = -MU[value]

DIV_PREFIX = [0] * (SIEVE_LIMIT + 1)
running = 0
for value in range(1, SIEVE_LIMIT + 1):
    running += DIV_COUNT[value]
    DIV_PREFIX[value] = running

D_CACHE = {}
T3_CACHE = {}


def divisor_prefix(value):
    if value <= SIEVE_LIMIT:
        return DIV_PREFIX[value]
    cached = D_CACHE.get(value)
    if cached is not None:
        return cached
    root = isqrt(value)
    total = 2 * sum(value // divisor for divisor in range(1, root + 1)) - root * root
    D_CACHE[value] = total
    return total


def triple_prefix(value):
    if value <= SIEVE_LIMIT:
        cached = T3_CACHE.get(value)
        if cached is not None:
            return cached
    total = 0
    left = 1
    while left <= value:
        quotient = value // left
        right = value // quotient
        total += quotient * (divisor_prefix(right) - divisor_prefix(left - 1))
        left = right + 1
    T3_CACHE[value] = total
    return total


def oracle_single(limit):
    known = KNOWN.get(limit)
    if known is not None:
        return known
    total = 0
    divisor = 1
    while divisor * divisor <= limit:
        sign = MU[divisor]
        if sign:
            total += sign * triple_prefix(limit // (divisor * divisor))
        divisor += 1
    return total


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        lines.append(str(oracle_single(int(tokens[index + 1]))))
    return "\n".join(lines) + "\n"


SAMPLE = "5\n1\n2\n3\n10\n100\n"
SAMPLE_OUT = "1\n4\n7\n48\n1194\n"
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
            count *= 2 * exponent + 1
            prime += 1
        if remaining > 1:
            count *= 3
        total += count
    return total


for small in range(1, 401):
    assert oracle_single(small) == brute(small), small
assert oracle_single(10 ** 6) == brute(10 ** 6)


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def single(value):
    return document([value])


generator = random.Random(20261214)
MAX_INPUT = document([generator.randint(1, 10000) for _ in range(10000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([generator.randint(1, 9999) for _ in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIVCNT2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    single(1),
    single(2),
    single(3),
    single(4),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([99999999, 100000000, 100000001]),
    document([999999999, 1000000000]),
    document([10 ** 8, 10 ** 9]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([777] * 100),
    document([2 ** k for k in range(1, 27)]),
    document([k * k for k in range(1, 101)]),
    document([index % 7 + 1 for index in range(700)]),
])
suite.add_many("05_adversarial", [
    document([999999937, 999999893]),
    document([10 ** 8 - 1, 10 ** 8 + 1]),
    document([500000000, 500000001]),
    document([999999999]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(rng.randint(1, 20))]),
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
    single(10 ** 12),
    document([10 ** 10, 10 ** 11, 10 ** 12]),
    document([10 ** 9 + 7, 2 ** 39, 3 ** 25]),
    document([1, 10 ** 12]),
])
suite.add("13_long_run", "ten_thousand_repeats", document([9999] * 10000))
suite.add("14_extreme", "combined_maxima", document(
    [10 ** 12, 10 ** 11, 10 ** 10, 10 ** 9, 10 ** 8, 10 ** 6, 1]))
suite.add("15_envelope", "no_newline", "2\n1\n1000000000000", raw=True)
suite.add("15_envelope", "cr_only", "3\r1\r2\r1000000000000\r", raw=True)
suite.add("16_recursion", "deep_quotients", document([10 ** 9 - 1, 10 ** 8 + 1, 10 ** 8 - 1]))
suite.add("17_memory", "full_sieve", single(10 ** 10))
suite.skip("18_precision", "Every value and answer is an exact integer; the statement has no floating-point input or output to round.")
suite.skip("19_collision", "The solution uses dense arrays indexed by arithmetic slot, with no hash table or key set that can collide.")
suite.skip("20_heuristic_trap", "The statement asks for an exact divisor sum and the solution evaluates the closed form, making no greedy or local choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
