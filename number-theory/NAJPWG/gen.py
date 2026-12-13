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

LIMIT = 100000
SAMPLE = "2\n3\n4\n"

PHI = list(range(LIMIT + 1))
for prime in range(2, LIMIT + 1):
    if PHI[prime] == prime:
        for multiple in range(prime, LIMIT + 1, prime):
            PHI[multiple] -= PHI[multiple] // prime
COPRIME = [0] * (LIMIT + 1)
COPRIME[1] = 1
for value in range(2, LIMIT + 1):
    COPRIME[value] = COPRIME[value - 1] + PHI[value]


def formula(n):
    return n * (n + 1) // 2 - COPRIME[n]


def brute(n):
    count = 0
    for first in range(1, n + 1):
        for second in range(first, n + 1):
            if math.gcd(first, second) > 1:
                count += 1
    return count


for n in range(1, 121):
    assert formula(n) == brute(n), n


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(1, count + 1):
        lines.append(f"Case {index}: {formula(int(tokens[index]))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 2\nCase 2: 4\n"

generator = random.Random(20261213)
MAX_INPUT = document([LIMIT] * (LIMIT - 1) + [LIMIT - 1])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * LIMIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NAJPWG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT, LIMIT]),
    document([1] * LIMIT),
    document([LIMIT - 1, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([index % 97 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([99991] * 1000),
    document([2] * 1000),
    document([LIMIT] * 1000),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 300))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 25):
        yield f"n{start:04d}", document(list(range(start, start + 25)))
    pairs = [(a, b) for a in range(1, 13) for b in range(1, 13)]
    for index in range(0, len(pairs), 12):
        chunk = pairs[index:index + 12]
        yield f"p{index:03d}", document([a for pair in chunk for a in pair])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "maximum_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 4 \n",
    "2\r\n3\r\n4\r\n",
    "2\t\n\t3\n4\t\n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([2, 3, 2, 3]),
    document([LIMIT, 1, LIMIT, 1]),
])
suite.add_many("12_numeric", [
    document([LIMIT]),
    document([LIMIT, LIMIT, LIMIT]),
    document([65536, 99999, LIMIT]),
])
suite.add("13_long_run", "maximum_repeated", document([LIMIT - 1] * LIMIT))
suite.add("14_extreme", "combined_maxima", document([1, LIMIT] * (LIMIT // 2)))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t\n5\t\n")
suite.add("18_precision", "wide_answers", document([LIMIT, LIMIT - 1, 65535, 65536]))
suite.add("20_heuristic_trap", "primorials", document([6, 30, 210, 2310]))
suite.skip("16_recursion", "the totient sieve and the per-case loop are iterative, with no recursion")
suite.skip("17_memory", "the solution allocates two fixed arrays of 100001 entries regardless of input")
suite.skip("19_collision", "no hashing or associative container is used anywhere in the arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
