#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n2\n10\n20\n"


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x = y = 2
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(x - y, n)
        if d != n:
            return d
        c += 1


def factor_into(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = pollard(n)
    factor_into(d, out)
    factor_into(n // d, out)


@lru_cache(maxsize=None)
def proper_divisor_sum(n):
    primes = []
    factor_into(n, primes)
    primes.sort()
    sigma = 1
    i = 0
    while i < len(primes):
        j = i
        while j < len(primes) and primes[j] == primes[i]:
            j += 1
        term = sum(primes[i] ** e for e in range(j - i + 1))
        sigma *= term
        i = j
    return sigma - n


def brute(n):
    return sum(d for d in range(1, n) if n % d == 0)


for value in range(1, 500):
    assert proper_divisor_sum(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        lines.append(str(proper_divisor_sum(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n8\n22\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def largest_prime_at_most(bound):
    value = bound
    while not is_prime(value):
        value -= 1
    return value


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(10**15, 10**16) for _ in range(500)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUT_VALUE = 304250263527210 * 32
MAX_OUTPUT = document([MAX_OUT_VALUE] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

P1 = largest_prime_at_most(10**8)
P2 = largest_prime_at_most(P1 - 1)
P3 = largest_prime_at_most(P2 - 1)
LONG_PRIME = largest_prime_at_most(10**16)

suite = Suite("DIVSUM2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([10**16]),
    document([10**16 - 1]),
    document([10**16 - 2]),
    document([999999999999999]),
])
suite.add_many("04_structured", [
    document([2**k for k in range(1, 54)]),
    document(list(range(500, 0, -1))),
    document([100] * 50),
    document([6, 12, 18, 24, 30]),
])
suite.add_many("05_adversarial", [
    document([P1 * P2]),
    document([P1 * P3]),
    document([P1 * P1]),
    document([P1 * P2, P1 * P3]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10**16) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 10):
        yield f"e{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "abundant", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2 \n 10 \n 20 \n",
    "3\r\n2\r\n10\r\n20\r\n",
    "3\n\t2\n10\t\n20\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([7]),
    document([12, 7]),
    document([7, 12]),
])
suite.add("12_numeric", "largest_values",
          document([10**16, 10**16 - 1, 2**53 + 1]))
suite.add("13_long_run", "prime_repeated", document([LONG_PRIME] * 500))
suite.add("14_extreme", "combined_maxima",
          document([10**16] * 250 + [P1 * P2] * 250))
suite.add("15_envelope", "no_final_newline", "3\n2\n10\n20", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000000000000002\n")
suite.add("15_envelope", "tabs", "2\n\t10\n20\t\n")
suite.add("15_envelope", "crlf", "2\r\n6\r\n28\r\n", raw=True)
suite.add_many("18_precision", [
    document([P2 * P2]),
    document([(10**8 - 1) ** 2]),
    document([10**16 - 3]),
])
suite.add_many("20_heuristic_trap", [
    document([36, 100, 10000]),
    document([isqrt(10**16) ** 2, 36]),
    document([P3 * P3, P3]),
])
suite.skip("16_recursion",
           "n at most 1e16 has under 60 prime factors, so recursion depth is trivial")
suite.skip("17_memory",
           "the state is a few 64-bit scalars, so no large allocation exists for n at most 1e16")
suite.skip("19_collision",
           "no hashing or table lookup is used, so there is nothing to collide")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
