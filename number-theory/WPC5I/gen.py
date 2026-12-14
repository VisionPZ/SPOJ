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

SAMPLE = "1\n3 4\n"


def formula(m, n):
    g = math.gcd(m, n)
    u = m // g
    v = n // g
    uv = u * v
    w = 1
    rest = g
    while True:
        e = math.gcd(rest, uv)
        if e == 1:
            break
        w *= e
        rest //= e
    return u * v * w


def brute(m, n):
    k = 1
    while math.lcm(m, k) % n != 0 or math.lcm(n, k) % m != 0:
        k += 1
    return k


for first in range(1, 31):
    for second in range(1, 31):
        assert formula(first, second) == brute(first, second), (first, second)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        m = int(tokens[position])
        n = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(m, n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "12\n"


def document(cases):
    text = f"{len(cases)}\n"
    for m, n in cases:
        text += f"{m} {n}\n"
    return text


MAX_INPUT = document([(2000000000 - 2 * index, 1999999999 - 2 * index)
                      for index in range(2000)])
MAX_OUTPUT = document([(1900000000 - 2 * index, 1899999999 - 2 * index)
                       for index in range(2000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WPC5I", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
])
suite.add_many("03_boundary", [
    document([(2147483647, 2147483647)]),
    document([(1, 2147483647)]),
    document([(2147483647, 1)]),
])
suite.add_many("04_structured", [
    document([(index, index + 1) for index in range(1, 11)]),
    document([(index + 1, index) for index in range(1, 11)]),
    document([(7, 7)] * 5),
])
suite.add_many("05_adversarial", [
    document([(2147483647, 2147483646), (2147483646, 2147483645),
              (2147483645, 2147483644)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 2147483647), rng.randint(1, 2147483647))
     for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 9) for b in range(1, 9)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lines", MAX_INPUT)
suite.add("09_max_output", "longest_lcms", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  4 \n",
    "1\r\n3 4\r\n",
])
suite.add_many("11_state", [
    document([(6, 10), (6, 10)]),
    document([(6, 10), (10, 6)]),
])
suite.add("12_numeric", "largest_values",
          document([(2147483646, 2147483647), (2147483647, 2147483647),
                    (1073741824, 1073741824), (2, 2147483647)]))
suite.add("13_long_run", "thousand_pairs", document(
    [(index % 97 + 1, index * 31 % 89 + 1) for index in range(2000)]))
suite.add("14_extreme", "combined_maxima", document(
    [(2147483647 - index % 2, 2147483646 + index % 2) for index in range(2000)]))
suite.add("15_envelope", "no_final_newline", "1\n3 4", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t4\n")
suite.add("15_envelope", "leading_zeros", "1\n003 0004\n")
suite.add("20_heuristic_trap", "answers_below_lcm",
          document([(4, 2), (6, 10), (12, 18), (2147483646, 2147483646)]))
suite.skip("16_recursion",
           "no recursion or search depth exists; the answer is a closed-form gcd computation")
suite.skip("17_memory",
           "the algorithm keeps a handful of 64-bit integers and allocates nothing")
suite.skip("18_precision",
           "every intermediate product stays below 2^63, so 64-bit integers are exact")
suite.skip("19_collision",
           "no hashing or keyed containers are used anywhere in the algorithm")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
