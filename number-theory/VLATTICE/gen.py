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

SAMPLE = "3\n1\n2\n5\n"

TOTIENT_MEMO = {}
TRIPLES_MEMO = {}


def summatory_totient(n):
    if n in TOTIENT_MEMO:
        return TOTIENT_MEMO[n]
    total = n * (n + 1) // 2
    left = 2
    while left <= n:
        quotient = n // left
        right = n // quotient
        total -= (right - left + 1) * summatory_totient(quotient)
        left = right + 1
    TOTIENT_MEMO[n] = total
    return total


def coprime_triples(n):
    if n in TRIPLES_MEMO:
        return TRIPLES_MEMO[n]
    total = n * n * n
    left = 2
    while left <= n:
        quotient = n // left
        right = n // quotient
        total -= (right - left + 1) * coprime_triples(quotient)
        left = right + 1
    TRIPLES_MEMO[n] = total
    return total


def brute(n):
    total = 0
    for x in range(n + 1):
        for y in range(n + 1):
            for z in range(n + 1):
                if (x or y or z) and math.gcd(math.gcd(x, y), z) == 1:
                    total += 1
    return total


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        n = int(tokens[index + 1])
        lines.append(str(6 * summatory_totient(n) + coprime_triples(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "7\n19\n175\n"
for n in range(1, 41):
    assert oracle(f"1\n{n}\n") == f"{brute(n)}\n", n


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261214)
MAX_INPUT = document([1000000] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999999] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("VLATTICE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
])
suite.add_many("03_boundary", [
    document([1000000]),
    document([1, 1000000]),
    document([999999]),
    document([1, 2, 3]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(50, 0, -1))),
    document([777777] * 50),
    document([1, 1000000] * 25),
])
suite.add_many("05_adversarial", [
    document([720720] * 10),
    document([831600] * 10),
    document([982800, 997920] * 10),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) for _ in range(rng.randint(1, 6))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_maximums", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_near_maximums", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 5 \n",
    "2\n\n5\n\n100\n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([5, 2, 5, 2]),
    document([1000000, 1000000]),
])
suite.add_many("12_numeric", [
    document([1000000, 999983, 524288, 720720]),
    document([999999, 1000000]),
])
suite.add("13_long_run", "fifty_consecutive", document([1000000 - offset for offset in range(50)]))
suite.add("14_extreme", "alternating_maxima", document([1000000, 999999] * 25))
suite.add("15_envelope", "no_final_newline", "1\n1000000", raw=True)
suite.add_many("15_envelope", [
    document([1, 1000000]).replace("\n", "\t\n", 2),
    "1\n0000005\n",
    "2\r\n7\r\n8\r\n",
])
suite.add("17_memory", "reverse_alternating", document([999999, 1000000] * 25))
suite.skip("16_recursion", "the solution is an iterative sieve and quotient loop with no recursion")
suite.skip("18_precision", "all arithmetic is exact 64-bit integers, with no floating point anywhere")
suite.skip("19_collision", "the sieve and prefix table are direct arrays, with no hash container at all")
suite.skip("20_heuristic_trap", "the inclusion-exclusion formula is exact, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
