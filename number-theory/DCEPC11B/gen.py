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

SAMPLE = "3\n2 5\n5 11\n21 71\n"
BIG = 1999999973


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


assert is_prime(BIG)


def query(n, p):
    if n >= p:
        return 0
    product = 1
    for k in range(n + 1, p):
        product = product * k % p
    return (p - pow(product, p - 2, p)) % p


for p in (2, 3, 5, 7, 11, 13):
    for n in range(1, p + 3):
        assert query(n, p) == math.factorial(n) % p, (n, p)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        n = int(tokens[1 + 2 * index])
        p = int(tokens[2 + 2 * index])
        lines.append(str(query(n, p)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n10\n6\n"


def document(queries):
    return f"{len(queries)}\n" + "".join(f"{n} {p}\n" for n, p in queries)


MAX_INPUT = document([(BIG, BIG)] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(BIG - 1, BIG)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC11B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, 3)]),
    document([(2, 2)]),
    document([(2, 3)]),
])
suite.add_many("03_boundary", [
    document([(1, 2), (2, 2), (3, 2)]),
    document([(4, 5), (5, 5), (6, 5)]),
    document([(BIG - 1, BIG)]),
    document([(BIG - 1000, BIG)]),
])
suite.add_many("04_structured", [
    document([(n, 97) for n in range(90, 100)]),
    document([(n, 97) for n in range(99, 89, -1)]),
    document([(n, 7) for n in range(1, 10)]),
])
suite.add_many("05_adversarial", [
    document([(BIG - 1, BIG), (BIG - 2, BIG), (BIG - 999, BIG)]),
    document([(BIG - 1000, BIG), (BIG, BIG), (BIG + 1, BIG)]),
    document([(p - 1, p) for p in (101, 1009, 10007)]),
])
def random_block(rng, count):
    queries = []
    for _ in range(count):
        p = rng.choice([2, 3, 5, 7, 11, 13, 97, 1009, 99991, BIG])
        if p > 2000:
            n = max(1, p - rng.randint(0, 1002))
        else:
            n = rng.randint(1, p + 2)
        queries.append((n, p))
    return document(queries)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for p in [q for q in range(2, 32) if is_prime(q)]:
        for n in range(1, p + 3):
            cases.append((n, p))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2 5 \n 5 11 \n 21 71 \n",
    "3\r\n2 5\r\n5 11\r\n21 71\r\n",
    "\n3\n\n2 5\n\n5 11\n\n21 71\n\n",
])
suite.add_many("11_state", [
    document([(21, 71), (21, 71), (21, 71)]),
    document([(9, 11), (9, 11), (10, 11), (9, 11)]),
])
suite.add("12_numeric", "smallest_n_big_p", document([(BIG - 1000, BIG), (BIG, BIG)]))
suite.add("13_long_run", "repeat_wilson",
         document([(10006, 10007)] * 1000))
suite.add("14_extreme", "combined_maxima",
         document([(BIG - 1, BIG)] * 500 + [(BIG, BIG)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n21 71", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t5\n21\t71\n")
suite.skip("16_recursion", "modular power is a loop over the exponent bits")
suite.skip("17_memory", "each query holds a few 64-bit numbers, no tables")
suite.skip("18_precision", "products stay below 4e18 and fit exactly in 64 bits")
suite.skip("19_collision", "no hashing or keyed container is used")
suite.add("20_heuristic_trap", "n_equals_p_is_zero",
         document([(7, 7), (8, 7), (6, 7)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
