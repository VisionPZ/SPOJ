#!/usr/bin/env python3
import sys
from array import array
from functools import lru_cache
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1\n1000\n100000000000000\n"

_mu_limit = 0
_mu_prefix = [0]


def ensure(limit):
    global _mu_limit, _mu_prefix
    if limit <= _mu_limit:
        return
    mu = [0] * (limit + 1)
    mu[1] = 1
    primes = []
    comp = bytearray(limit + 1)
    for i in range(2, limit + 1):
        if not comp[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            v = i * p
            if v > limit:
                break
            comp[v] = 1
            if i % p == 0:
                mu[v] = 0
                break
            mu[v] = -mu[i]
    prefix = array("i", [0]) * (limit + 1)
    total = 0
    for i in range(1, limit + 1):
        total += mu[i]
        prefix[i] = total
    _mu_limit = limit
    _mu_prefix = prefix


@lru_cache(maxsize=None)
def squarefree(n):
    ensure(isqrt(n))
    prefix = _mu_prefix
    root = isqrt(n)
    total = 0
    d = 1
    while d <= root:
        block = n // (d * d)
        r = isqrt(n // block)
        if r > root:
            r = root
        total += block * (prefix[r] - prefix[d - 1])
        d = r + 1
    return total


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(squarefree(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n608\n60792710185947\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX = 10 ** 14
MAX_INPUT = document([MAX] * 100)
MAX_OUTPUT = document([MAX - 1] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SQFREE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([MAX]),
    document([MAX - 1]),
    document([10 ** 8]),
    document([10 ** 7]),
    document([99999980000001]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([1] * 100),
    document([i * i for i in range(1, 101)]),
    document([i % 7 + 1 for i in range(100)]),
])
suite.add_many("05_adversarial", [
    document([MAX - 3] * 100),
    document([MAX, MAX - 1] * 50),
    document([MAX - k for k in range(1, 101)]),
    document([MAX - 2, MAX - 4] * 50),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    values = list(range(1, 61))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])
    squares = [k * k + delta for k in range(2, 12) for delta in (-1, 0, 1)]
    yield "squares", document(squares)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_nines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "\n\n2\n\t5\t\n6\n\n",
])
suite.add_many("11_state", [
    document([42, 42]),
    document([100000, 100000, 100000]),
    document([MAX, 1, MAX, 1]),
])
suite.add_many("12_numeric", [
    document([MAX, MAX - 1, MAX - 2, 99999999999999, 10 ** 13]),
    document([99999999999999, 100000000000000]),
])
suite.add("13_long_run", "same_value", document([12345678901234] * 100))
suite.add("14_extreme", "combined", document([MAX, MAX - 1, 99999999999999, 1] * 25))
suite.add_many("15_envelope", [
    ("tabs", "1\n3\n1\t2\t3\n", ""),
    ("leading_zeros", "1\n000000000000005\n", ""),
    ("crlf", "2\r\n7\r\n8\r\n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True,
          expected=oracle("1\n3\n1 2 3"))
suite.skip("16_recursion", "the Mobius sum is iterative, with no recursion anywhere")
suite.add("17_memory", "full_sieve", document([MAX] * 99 + [MAX - 5]))
suite.add_many("18_precision", [
    document([k * k - 1 for k in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7)]),
    document([k * k for k in (9999999, 10000000)]),
])
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.add("20_heuristic_trap", "naive_scan_dies", document([MAX - 2]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
