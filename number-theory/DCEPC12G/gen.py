#!/usr/bin/env python3
import bisect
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

MOD = 10 ** 9 + 7
SAMPLE = "1\n2\n"

_sieve_limit = 1
_sieve = bytearray(b"\x00\x00")
_primes = []
_factorials = [1]


def ensure_sieve(limit):
    global _sieve_limit, _sieve, _primes
    if limit <= _sieve_limit:
        return
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0
    for value in range(2, math.isqrt(limit) + 1):
        if sieve[value]:
            start = value * value
            sieve[start::value] = b"\x00" * (((limit - start) // value) + 1)
    _sieve_limit = limit
    _sieve = sieve
    _primes = [value for value in range(2, limit + 1) if sieve[value]]


def totient(value):
    result = value
    remaining = value
    for prime in _primes:
        if prime * prime > remaining:
            break
        if remaining % prime:
            continue
        result -= result // prime
        while remaining % prime == 0:
            remaining //= prime
    if remaining > 1:
        result -= result // remaining
    return result


def factorial_mod(index):
    while len(_factorials) <= index:
        _factorials.append(_factorials[-1] * len(_factorials) % (MOD - 1))
    return _factorials[index]


def formula(value):
    ensure_sieve(value)
    prime_count = bisect.bisect_right(_primes, value)
    phi = totient(value)
    return pow(phi, factorial_mod(max(0, prime_count - phi)), MOD)


def brute(value):
    prime_count = sum(
        1 for candidate in range(2, value + 1)
        if all(candidate % divisor for divisor in range(2, math.isqrt(candidate) + 1)))
    phi = sum(1 for candidate in range(1, value + 1) if math.gcd(candidate, value) == 1)
    return pow(phi, math.factorial(max(0, prime_count - phi)), MOD)


for checked in range(1, 301):
    assert formula(checked) == brute(checked), checked


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        value = int(tokens[position])
        position += 1
        lines.append(str(formula(value)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n"


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([10 ** 7] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
ensure_sieve(10 ** 7)
MAX_OUTPUT = document([_primes[-1]] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC12G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([12]),
])
suite.add_many("03_boundary", [
    document([10 ** 7 - 1]),
    document([10 ** 7 - 2]),
    document([2 ** 23]),
    document([10 ** 6]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 100),
    document([2 + index % 2 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([510510, 9699690]),
    document([2 ** exponent for exponent in range(1, 24)]),
    document([9999991, 9999973, 9999967]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10 ** 7) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_maxima", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_primes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n 1  2  3  4  5 \n",
    "2\r\n30\r\n90\r\n",
])
suite.add_many("11_state", [
    document([30, 30, 90, 90]),
    document([90, 30]),
])
suite.add_many("12_numeric", [
    document([10 ** 7, 10 ** 7 - 1, 9999991]),
    document([5, 6, 12, 18, 24, 30]),
])
suite.add("13_long_run", "hundred_near_max", document([9999998] * 100))
suite.add("14_extreme", "mixed_maxima",
          document([10 ** 7] * 50 + [9999991] * 50))
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n30", ""),
    ("tabs", "2\n\t30\t 90 \n", ""),
    ("leading_zeros", "1\n000030\n", ""),
])
suite.add("17_memory", "single_maximum", document([10 ** 7]))
suite.skip("16_recursion", "the computation is an iterative sieve with no recursion")
suite.skip("18_precision", "every value is an exact integer, with no floating point")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")
suite.skip("20_heuristic_trap", "the totient and prime count are exact, not heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
