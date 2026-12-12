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

SAMPLE = "3\n2\n3\n4\n"
LIMIT = 50000
MODULUS = 1000000007


def smallest_prime_factors(bound):
    factors = list(range(bound + 1))
    for value in range(2, int(bound ** 0.5) + 1):
        if factors[value] == value:
            for multiple in range(value * value, bound + 1, value):
                if factors[multiple] == multiple:
                    factors[multiple] = value
    return factors


SPF = smallest_prime_factors(LIMIT)


def exact_divisor_count(value):
    factorial = math.factorial(value)
    primes = []
    candidate = 2
    while candidate * candidate <= factorial and candidate <= value:
        if factorial % candidate == 0:
            primes.append(candidate)
        candidate += 1
    total = 1
    remaining = factorial
    for prime in primes:
        exponent = 0
        while remaining % prime == 0:
            remaining //= prime
            exponent += 1
        total *= exponent + 1
    if remaining > 1:
        total *= 2
    return total


def oracle_answer(value):
    exponents = {}
    for number in range(2, value + 1):
        remaining = number
        while remaining > 1:
            prime = SPF[remaining]
            count = 0
            while remaining % prime == 0:
                remaining //= prime
                count += 1
            exponents[prime] = exponents.get(prime, 0) + count
    total = 1
    for exponent in exponents.values():
        total = total * (exponent + 1) % MODULUS
    return total


for value in range(0, 31):
    assert oracle_answer(value) == exact_divisor_count(value), value


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    cache = {}
    lines = []
    for index in range(count):
        value = int(tokens[1 + index])
        if value not in cache:
            cache[value] = oracle_answer(value)
        lines.append(str(cache[value]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n4\n8\n"

generator = random.Random(20261217)
MAX_INPUT = document([generator.randint(0, LIMIT) for _ in range(500)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIVFACT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2, 3]),
    document([4, 5, 6]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([49993]),
    document([2, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 201))),
    document(list(range(200, 0, -1))),
    document([value * value for value in range(1, 224) if value * value <= LIMIT]),
    document([2 ** power for power in range(0, 16)]),
])
suite.add_many("05_adversarial", [
    document([49993, 49991, 49957]),
    document([32768, 32768]),
    document([46349]),
    document([LIMIT] * 3),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(0, LIMIT) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "small_all", document(list(range(0, 201)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 3 \n",
    "2\r\n2\r\n3\r\n",
    "2\n2\t3\n",
])
suite.add_many("11_state", [
    document([12, 12]),
    document([12, 18]),
    document([18, 12]),
])
suite.add_many("12_numeric", [
    document([LIMIT, 0, 1]),
    document([49999, 49998]),
])
suite.add("13_long_run", "max_repeated_many", document([LIMIT] * 499 + [LIMIT - 1]))
suite.add("14_extreme", "mixed_maxima", document(
    [LIMIT - index % 50 for index in range(500)]))
suite.add("15_envelope", "no_final_newline", "3\n2\n3\n4", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0002\n00003\n")
suite.add("15_envelope", "blank_lines", "\n2\n\n2\n\n3\n\n")
suite.skip("16_recursion", "the Legendre loop is iterative, with no recursion at all")
suite.skip("17_memory", "the sieve is fixed at 50000 entries, already exercised by 08_max_input")
suite.skip("18_precision", "all arithmetic is integer modulo 10^9+7, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the exponent sum is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
