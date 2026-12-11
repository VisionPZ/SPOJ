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

MOD = 1000000007
SAMPLE = "2 3\n128 32\n0 0\n"


def formula(n, l):
    if n == 1:
        return l % MOD
    return n % MOD * (pow(n, l, MOD) - 1) % MOD * pow(n - 1, MOD - 2, MOD) % MOD


def brute(n, l):
    total = 0
    term = 1
    for _ in range(l):
        term = term * n % MOD
        total = (total + term) % MOD
    return total


for n in range(1, 8):
    for l in range(1, 8):
        assert formula(n, l) == brute(n, l), (n, l)


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 1 < len(tokens):
        n = int(tokens[index])
        l = int(tokens[index + 1])
        index += 2
        if n == 0 and l == 0:
            break
        lines.append(str(formula(n, l)))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "14\n792805767\n"


def document(pairs):
    return "".join(f"{n} {l}\n" for n, l in pairs) + "0 0\n"


MAX_INPUT = document([(65535, 100000)] * 80000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


MAX_OUTPUT = document(
    [(65535, 100000), (65534, 99999), (46341, 100000), (2, 99999), (1, 100000)]
    * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UCV2013A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(65535, 1)]),
    document([]),
])
suite.add_many("03_boundary", [
    document([(1, 100000)]),
    document([(65535, 100000)]),
    document([(65535, 99999)]),
    document([(2, 100000)]),
    document([(65534, 100000)]),
    document([(2, 99999)]),
])
suite.add_many("04_structured", [
    document([(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]),
    document([(5, 5), (4, 4), (3, 3), (2, 2), (1, 1)]),
    document([(7, 100000)] * 10),
    document([(2, 3)] * 5),
    document([(1, 100000), (65535, 1)] * 4),
])
suite.add_many("05_adversarial", [
    document([(65535, 100000)] * 500),
    document([(1, 100000)] * 500),
    document([(2, 100000)] * 300 + [(1, 1)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 65535), rng.randint(1, 100000))
     for _ in range(rng.randint(3, 12))]),
    seeds=32, per_seed=8)


def exhaustive_blocks():
    pairs = [(n, l) for n in range(1, 5) for l in range(1, 5)]
    for index in range(0, len(pairs), 5):
        yield f"g{index:03d}", document(pairs[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "eighty_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_thousand_long", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  3 \n 128 32 \n 0 0 \n",
    "\n\n2 4\n\n128 33\n\n0 0\n\n",
    "2\t3\n128\t32\n0\t0\n",
])
suite.add_many("11_state", [
    document([(2, 3), (2, 3)]),
    document([(1, 100000), (65535, 100000)]),
    document([(2, 3), (1, 1), (2, 3)]),
])
suite.add_many("12_numeric", [
    document([(65535, 100000), (1, 100000)]),
    document([(2, 100000), (3, 99999)]),
    document([(46341, 99999)]),
    document([(65535, 65535)]),
])
suite.add("13_long_run", "twenty_thousand_max", document([(2, 100000)] * 20000))
suite.add("14_extreme", "combined_maxima",
          document([(65535, 100000), (65535, 99999), (1, 100000)]))
suite.add("15_envelope", "no_final_newline", "2 3", raw=True)
suite.add("15_envelope", "tabs", "2\t3\n0 0\n")
suite.add("15_envelope", "crlf", "2 3\r\n128 32\r\n0 0\r\n")
suite.add("15_envelope", "leading_zeros", "00002 00003\n000128 00032\n0 0\n")
suite.add("15_envelope", "spaces", "  2   3  \n 128  32 \n 0 0 \n")
suite.skip("16_recursion", "there is no recursion: fast exponentiation is a loop")
suite.skip("17_memory", "one 64-bit accumulator is the whole working state")
suite.add_many("18_precision", [
    document([(3, 100000), (5, 99999), (7, 99997)]),
    document([(65535, 100000), (65534, 100000)]),
])
suite.skip("19_collision", "no hashing is used: the state is a modular integer")
suite.skip("20_heuristic_trap", "there is no greedy choice: the geometric sum is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
