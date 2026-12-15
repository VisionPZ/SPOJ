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

SAMPLE = "2\n1 10 2\n3 15 5\n"
LIMIT = 10 ** 15
NMAX = 10 ** 9


def distinct_primes(n):
    primes = []
    factor = 2
    while factor * factor <= n:
        if n % factor == 0:
            primes.append(factor)
            while n % factor == 0:
                n //= factor
        factor += 1
    if n > 1:
        primes.append(n)
    return primes


def count_coprime(limit, primes):
    total = 0
    for mask in range(1 << len(primes)):
        product = 1
        bits = 0
        for index, prime in enumerate(primes):
            if (mask >> index) & 1:
                bits += 1
                product *= prime
        multiples = limit // product
        total += -multiples if bits & 1 else multiples
    return total


def formula(a, b, n):
    primes = distinct_primes(n)
    return count_coprime(b, primes) - count_coprime(a - 1, primes)


def brute(a, b, n):
    return sum(1 for value in range(a, b + 1) if math.gcd(value, n) == 1)


for trial in range(300):
    generator = random.Random(4700 + trial)
    a = generator.randint(1, 60)
    b = generator.randint(a, 90)
    n = generator.randint(1, 60)
    assert formula(a, b, n) == brute(a, b, n), (a, b, n)


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for index in range(1, cases + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        n = int(tokens[position + 2])
        position += 3
        lines.append(f"Case #{index}: {formula(a, b, n)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 5\nCase #2: 10\n"


def document(cases):
    text = f"{len(cases)}\n"
    for case in cases:
        text += " ".join(map(str, case)) + "\n"
    return text


MAX_CASES = [[LIMIT, LIMIT, NMAX] for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1, LIMIT, 1] for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCPC11B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1, 1]]),
    document([[1, 1, 2]]),
    document([[1, 2, 2]]),
    document([[2, 2, 1]]),
    document([[1, 1, NMAX]]),
])
suite.add_many("03_boundary", [
    document([[LIMIT, LIMIT, NMAX]]),
    document([[1, LIMIT, 1]]),
    document([[1, LIMIT, NMAX]]),
    document([[LIMIT, LIMIT, 1]]),
    document([[1, 2, NMAX]]),
    document([[LIMIT - 1, LIMIT, 2]]),
])
suite.add_many("04_structured", [
    document([[1, LIMIT, 2]]),
    document([[1, LIMIT, 536870912]]),
    document([[1, LIMIT, 999999937]]),
    document([[500000000000000, 500000000000000, 223092870]]),
    document([[1, 1000000, 223092870]]),
])
suite.add_many("05_adversarial", [
    document([[1, LIMIT, 735134400]]),
    document([[2, LIMIT, 999999937]]),
    document([[LIMIT, LIMIT, 223092870]]),
    document([[3, LIMIT, 999999999]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        a = rng.randint(1, LIMIT)
        b = rng.randint(a, LIMIT)
        cases.append([a, b, rng.randint(1, NMAX)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b, n]
             for a in range(1, 5)
             for b in range(a, 6)
             for n in range(1, 5)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  10  2 \n 3 15 5 \n",
    "2\r\n1 10 2\r\n3 15 5\r\n",
    "2\n1\t10\t2\n3\t15\t5\n",
])
suite.add_many("11_state", [
    document([[1, 10, 2], [1, 10, 2]]),
    document([[1, 10, 2], [1, 10, 3]]),
    document([[123456789012345, 999999999999999, 223092870]] * 50),
])
suite.add_many("12_numeric", [
    document([[LIMIT, LIMIT, 999999999]]),
    document([[1, LIMIT, 999999999]]),
    document([[999999999999998, LIMIT, 2]]),
    document([[123456789012345, 987654321098765, 3]]),
])
suite.add("13_long_run", "hundred_heavy_cases",
          document([[1, LIMIT, 223092870]] * 100))
suite.add("14_extreme", "combined_maxima",
          document([[1, LIMIT, 1], [LIMIT, LIMIT, NMAX], [1, LIMIT, 223092870]]))
suite.add("15_envelope", "no_final_newline", "2\n1 10 2\n3 15 5", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0001 0010 02\n0020 0100 05\n")
suite.skip("16_recursion", "inclusion-exclusion iterates over bit masks with no recursion")
suite.skip("17_memory", "ten primes and one 64-bit accumulator are the whole state")
suite.skip("18_precision", "all arithmetic is exact integer 64-bit, with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used in this arithmetic")
suite.skip("20_heuristic_trap", "inclusion-exclusion is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
