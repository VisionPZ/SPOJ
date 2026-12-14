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

SAMPLE = "2\n5 2\n10 10\n"

N_MAX = 10**18
K_MAX = 10**12
BIG_PRIMES = [999999999989, 999999999961, 999999999959, 999999999937,
              999999999899, 999999999877, 999999999863, 999999999857]

LIMIT = 10**6
_sieve = bytearray(b"\x01") * (LIMIT + 1)
_sieve[0] = _sieve[1] = 0
_i = 2
while _i * _i <= LIMIT:
    if _sieve[_i]:
        _sieve[_i * _i::_i] = bytearray(len(range(_i * _i, LIMIT + 1, _i)))
    _i += 1
PRIMES = [p for p in range(2, LIMIT + 1) if _sieve[p]]


def legendre(n, p):
    total = 0
    while n:
        n //= p
        total += n
    return total


def formula(n, k):
    best = None
    remaining = k
    for p in PRIMES:
        if p * p > remaining:
            break
        if remaining % p:
            continue
        a = 0
        while remaining % p == 0:
            remaining //= p
            a += 1
        c = legendre(n, p) // a
        if best is None or c < best:
            best = c
    if remaining > 1:
        c = legendre(n, remaining)
        if best is None or c < best:
            best = c
    return 0 if best is None else best


def brute(n, k):
    f = math.factorial(n)
    i = 0
    while f % k == 0:
        f //= k
        i += 1
    return i


for n in range(2, 15):
    for k in range(2, 40):
        assert formula(n, k) == brute(n, k), (n, k)
for n in (2, 3, 5, 10, 20):
    for k in (2, 4, 6, 8, 9, 12, 16, 25, 27, 32, 36):
        assert formula(n, k) == brute(n, k), (n, k)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(n, k)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k}\n"
    return text


MAX_INPUT = document([(N_MAX, K_MAX)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(N_MAX, 2)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCPC11A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2)]),
    document([(2, 3)]),
    document([(2, 4)]),
    document([(3, 2)]),
    document([(3, 3)]),
    document([(2, BIG_PRIMES[0])]),
    document([(3, 2), (2, 3)]),
])
suite.add_many("03_boundary", [
    document([(N_MAX, 2)]),
    document([(N_MAX, K_MAX)]),
    document([(2, K_MAX)]),
    document([(N_MAX, BIG_PRIMES[0])]),
    document([(N_MAX, K_MAX), (2, 2)]),
    document([(N_MAX - 1, K_MAX)]),
    document([(N_MAX, K_MAX - 1)]),
])
suite.add_many("04_structured", [
    document([(n, 2) for n in range(2, 102)]),
    document([(n, n) for n in range(2, 102)]),
    document([(N_MAX, p) for p in (2, 3, 5, 7, 11, 13)]),
    document([(10**6 - i, 2 + i % 7) for i in range(100)]),
])
suite.add("05_adversarial", "hundred_large_primes",
          document([(N_MAX, BIG_PRIMES[i % len(BIG_PRIMES)]) for i in range(100)]))
suite.add("05_adversarial", "prime_powers", document([
    (N_MAX, 2**39), (N_MAX, 3**25), (N_MAX, K_MAX),
    (N_MAX, BIG_PRIMES[0]), (N_MAX, 2 * 500000000003),
]))


def random_block(rng, count):
    cases = []
    for _ in range(count):
        mode = rng.randrange(4)
        if mode == 0:
            n = rng.randint(2, 1000)
            k = rng.randint(2, 1000)
        elif mode == 1:
            n = rng.randint(2, N_MAX)
            k = rng.randint(2, 100)
        elif mode == 2:
            n = rng.randint(2, N_MAX)
            k = rng.randint(2, K_MAX)
        else:
            n = rng.choice([N_MAX, N_MAX - rng.randint(0, 1000), rng.randint(2, 10)])
            k = rng.choice([K_MAX, K_MAX - rng.randint(0, 1000), rng.randint(2, 10**6)])
        cases.append((n, k))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(n, k) for n in range(2, 13) for k in range(2, 13)]
    for index in range(0, len(pairs), 20):
        yield f"g{index:03d}", document(pairs[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5  2 \n 10 10 \n",
    "2\n5\t2\n10\t10\n",
    "2\n\n5 2\n\n10 10\n",
    "1\n5 2\n\n",
])
suite.add_many("11_state", [
    document([(N_MAX, 2), (N_MAX, 2)]),
    document([(N_MAX, 2), (N_MAX, K_MAX), (N_MAX, 2), (N_MAX, K_MAX)]),
    document([(N_MAX, BIG_PRIMES[0]), (N_MAX, BIG_PRIMES[1]), (N_MAX, BIG_PRIMES[0])]),
])
suite.add_many("12_numeric", [
    document([(N_MAX, 2**39)]),
    document([(N_MAX, 3**25)]),
    document([(N_MAX, K_MAX - 13)]),
    document([(N_MAX - 1, BIG_PRIMES[1])]),
    document([(N_MAX, 123456789012)]),
])
suite.add("13_long_run", "hundred_repeats", document([(N_MAX, 6)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(N_MAX, K_MAX) if i % 3 else (N_MAX, 2) for i in range(100)]))
suite.add("15_envelope", "crlf", "2\r\n5 2\r\n10 10\r\n")
suite.add("15_envelope", "no_final_newline", "1\n5 2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0005 0002\n")
suite.skip("16_recursion", "the algorithm is a loop over prime factors with no recursion")
suite.skip("17_memory", "only a few 64-bit scalars are stored, with no allocation at all")
suite.add("18_precision", "beyond_double", document([(N_MAX, 2), (N_MAX - 7, 4)]))
suite.skip("19_collision", "no hashing or keyed lookup exists anywhere in the algorithm")
suite.add_many("20_heuristic_trap", [
    document([(1010, 2**10 * 1009)]),
    document([(999999937 + 1, 3 * 999999937)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
