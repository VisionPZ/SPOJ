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

SAMPLE = "3\n10 2\n20 7\n10 4\n"
SAMPLE_OUTPUT = "2 2\n2 1\n2 1\n"

PRIMES = []
for value in range(2, 100001):
    if value == 2 or (value % 2 and all(
            value % divisor for divisor in range(3, int(value ** 0.5) + 1, 2))):
        PRIMES.append(value)


def formula(n, k):
    upper = math.isqrt(n)
    lower = min(math.isqrt(k), upper)
    total = bisect.bisect_right(PRIMES, upper)
    liked = total - bisect.bisect_right(PRIMES, lower)
    return total, liked


def divisor_count(value):
    return sum(1 for divisor in range(1, value + 1) if value % divisor == 0)


def brute(n, k):
    total = 0
    liked = 0
    for value in range(1, n + 1):
        if divisor_count(value) == 3:
            total += 1
            if value > k:
                liked += 1
    return total, liked


for check_n in range(1, 300):
    for check_k in (1, 2, 3, 4, 8, 9, 10, 16, 25, 100, 299):
        assert formula(check_n, check_k) == brute(check_n, check_k), (check_n, check_k)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        total, liked = formula(n, k)
        lines.append(f"{total} {liked}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k}\n"
    return text


MAX_N = 9999999999
MAX_K = 10000000000
MAX_INPUT = document([(MAX_N, MAX_K)] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(MAX_N, 1)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NGIRL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(2, 1)]),
    document([(3, 3)]),
    document([(4, 2)]),
    document([(1, MAX_K)]),
    document([(2, MAX_K)]),
])
suite.add_many("03_boundary", [
    document([(4, 1)]),
    document([(4, 3)]),
    document([(4, 4)]),
    document([(8, 1)]),
    document([(9, 4)]),
    document([(9, 8)]),
    document([(9, 9)]),
    document([(24, 24)]),
    document([(25, 1)]),
    document([(25, 24)]),
    document([(MAX_N, MAX_N)]),
    document([(MAX_N, MAX_K)]),
])
suite.add_many("04_structured", [
    document([(square, square) for square in
              [1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144]]),
    document([(square, square) for square in
              [144, 121, 100, 81, 64, 49, 36, 25, 16, 9, 4, 1]]),
    document([(500, 500)] * 20),
    document([(1, MAX_K), (MAX_N, 1)] * 10),
    document([(12345, 678), (12345, 678)]),
    document([(index * index, index * index - 1) for index in range(1, 31)]),
])
suite.add_many("05_adversarial", [
    document([(9998200081, 9998200080)] * 1000),
    document([(MAX_N, MAX_N)] * 1000),
])
def random_pair(rng):
    root = rng.randint(1, 100000)
    mode = rng.randint(0, 2)
    if mode == 0:
        return rng.randint(1, MAX_N), rng.randint(1, MAX_K)
    if mode == 1:
        n = rng.randint(1, MAX_N)
        return n, rng.randint(1, n)
    n = max(1, min(root * root + rng.randint(-1, 1), MAX_N))
    k = max(1, min(root * root + rng.randint(-1, 1), MAX_K))
    return n, k


def random_block(rng, count):
    return document([random_pair(rng) for _ in range(rng.randint(1, 100))])


suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(lambda: (
    (f"g{start:04d}", document([(n, k) for n in range(1, 41) for k in range(1, 41)][start:start + 50]))
    for start in range(0, 1600, 50)
))
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_document", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 10  2 \n20\t7\n 10 4 \n",
    "3\r\n10 2\r\n20 7\r\n10 4\r\n",
    "\n\n1\n\n5 2\n\n",
    "1\n5 2   \n",
])
suite.add_many("11_state", [
    document([(100, 50), (100, 50), (100, 50)]),
    document([(10, 2), (20, 7), (10, 2), (20, 7)]),
    document([(MAX_N, 1), (MAX_N, MAX_K), (MAX_N, 1)]),
])
suite.add_many("12_numeric", [
    document([(2147483647, 2147483647)]),
    document([(2147483648, 1)]),
    document([(4294967295, 4294967296)]),
    document([(4294967296, 4294967295)]),
    document([(MAX_N, MAX_K), (MAX_N - 1, MAX_N)]),
    document([(MAX_N, 1)]),
])
suite.add("13_long_run", "thousand_cases", document([(MAX_N, 2)] * 1000))
suite.add("14_extreme", "alternating_maxima",
          document([(MAX_N, MAX_K) if index % 2 == 0 else (MAX_N, 1) for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n5 2", raw=True)
suite.add("15_envelope", "tabs", "2\n5\t2\n100\t50\n")
suite.add("15_envelope", "leading_zeros", "1\n0005 002\n")
suite.skip("16_recursion", "the sieve and the integer square root are iterative loops with no recursion")
suite.skip("17_memory", "the only allocation is a 100001 entry sieve, far below any memory limit")
suite.skip("18_precision", "the integer square root is an exact binary search over 64-bit integers")
suite.skip("19_collision", "no hashing or keyed structure is used, only an index over the sieve")
suite.skip("20_heuristic_trap", "prime counting is exact, so no greedy or heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
