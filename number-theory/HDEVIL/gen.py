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

SAMPLE = "2\n6 5\n100 45\n"
MAX_N = 10 ** 9
MAX_M = 10 ** 8

LIMIT = 31623
sieve = bytearray([1]) * (LIMIT + 1)
sieve[0] = sieve[1] = 0
for start in range(2, int(LIMIT ** 0.5) + 1):
    if sieve[start]:
        sieve[start * start::start] = bytearray(len(sieve[start * start::start]))
PRIMES = [value for value in range(2, LIMIT + 1) if sieve[value]]


def proper_sum(n):
    if n <= 1:
        return 1
    sigma = 1
    left = n
    for prime in PRIMES:
        if prime * prime > left:
            break
        if left % prime == 0:
            term = 1
            power = 1
            while left % prime == 0:
                left //= prime
                power *= prime
                term += power
            sigma *= term
    if left > 1:
        sigma *= 1 + left
    return sigma - n


def divisor_count(n):
    total = 1
    left = n
    for prime in PRIMES:
        if prime * prime > left:
            break
        if left % prime == 0:
            exponent = 0
            while left % prime == 0:
                left //= prime
                exponent += 1
            total *= exponent + 1
    if left > 1:
        total *= 2
    return total


def proper_count(n):
    if n <= 1:
        return 1
    return divisor_count(n) - 1


def is_fibonacci(n):
    current, following = 0, 1
    while current < n:
        current, following = following, current + following
    return current == n


def brute_proper_sum(n):
    return sum(divisor for divisor in range(1, n) if n % divisor == 0) or 1


def brute_proper_count(n):
    if n == 0:
        return 1
    return max(1, sum(1 for divisor in range(1, n) if n % divisor == 0))


for value in range(2, 300):
    assert proper_sum(value) == brute_proper_sum(value), value
for value in range(0, 200):
    assert proper_count(value) == brute_proper_count(value), value
for value in range(0, 100):
    assert is_fibonacci(value) == (value in {0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89}), value


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    lines = []
    position = 1
    for index in range(1, int(tokens[0]) + 1):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        reduced = proper_sum(n) % m
        count = proper_count(reduced)
        lines.append(f"Case #{index} : {'YES' if is_fibonacci(count) else 'NO'}.")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "Case #1 : YES.\nCase #2 : YES.\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, m in cases:
        text += f"{n} {m}\n"
    return text


MAX_INPUT = document([(MAX_N, MAX_M)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2, 1)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 2104
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1592

suite = Suite("HDEVIL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 1)]),
    document([(2, 2)]),
    document([(3, 2)]),
    document([(4, 3)]),
    document([(5, 4)]),
    document([(2, MAX_M)]),
    document([]),
])
suite.add_many("03_boundary", [
    document([(MAX_N, 1)]),
    document([(MAX_N, MAX_M)]),
    document([(3, MAX_M)]),
    document([(MAX_N, MAX_M - 1)]),
    document([(MAX_N - 1, MAX_M)]),
    document([(MAX_N, 2)]),
])
suite.add_many("04_structured", [
    document([(n, 100) for n in range(2, 102)]),
    document([(n, 100) for n in range(101, 1, -1)]),
    document([(k * k, MAX_M) for k in range(2, 102)]),
    document([(1000 + i, 2 if i % 2 == 0 else 99999989) for i in range(100)]),
    document([(735134400, MAX_M), (735134400, MAX_M),
              (963460800, MAX_M), (963460800, MAX_M)]),
    document([(999999937, MAX_M)]),
])
suite.add_many("05_adversarial", [
    document([(999999937, 99999989)]),
    document([(999999893, 99999989)]),
    document([(999999999, 1)]),
    document([(n, n) for n in (6, 28, 496, 8128, 33550336)]),
    document([(m, m) for m in (2, 3, 5, 7, 11, 13, 17, 19)]),
    document([(MAX_N, MAX_M), (MAX_N, MAX_M - 1)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(2, MAX_N), rng.randint(1, MAX_M)) for _ in range(count)]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    cases = [(n, m) for n in range(2, 32) for m in range(1, 11)]
    for index in range(0, len(cases), 100):
        yield f"g{index:03d}", document(cases[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 6  5 \n 100\t45 \n",
    "2\r\n6 5\r\n100 45\r\n",
    "2\n\n6 5\n\n100 45\n",
    "2\n006 05\n0100 045\n",
])
suite.add_many("11_state", [
    document([(6, 5), (6, 5), (100, 45), (100, 45)]),
    document([(100, 45), (6, 5)]),
    document([(2, 1), (2, 2), (2, 1), (2, 2)]),
])
suite.add_many("12_numeric", [
    document([(963460800, MAX_M)]),
    document([(735134400, 1)]),
    document([(999999999, 99999989)]),
    document([(536870912, MAX_M - 1)]),
    document([(387420489, 2)]),
    document([(MAX_N, MAX_M), (MAX_N, MAX_M - 1), (MAX_N - 1, MAX_M)]),
])
suite.add("13_long_run", "prime_repeated", document([(999999937, 99999989)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(MAX_N, MAX_M)] * 99 + [(MAX_N - 1, MAX_M - 1)]))
suite.add("15_envelope", "no_final_newline", "1\n6 5", raw=True)
suite.add("15_envelope", "tabs", "1\n6\t5\n")
suite.add("15_envelope", "mixed_crlf", "1\n100 45\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n6 5   \n")
suite.skip("16_recursion", "the solution only uses bounded loops, there is no recursion")
suite.skip("17_memory", "only a few 64-bit scalars are stored, memory does not grow")
suite.skip("18_precision", "everything is exact 64-bit integer arithmetic, no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used, divisors come from trial division")
suite.skip("20_heuristic_trap", "the divisor count and the Fibonacci test are exact, no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
