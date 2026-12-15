#!/usr/bin/env python3
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n1 100\n"
LIMIT = 10 ** 18
DIVS = [d for d in range(1, 2521) if 2520 % d == 0]
IDX = {d: i for i, d in enumerate(DIVS)}
GO = [[IDX[d // gcd(d, digit) * digit] if digit else IDX[d] for d in DIVS]
      for digit in range(10)]


def build_layers():
    layers = [[[0] * 48 for _ in range(2520)] for _ in range(19)]
    for rem in range(2520):
        row = layers[0][rem]
        for l in range(48):
            row[l] = 1 if rem % DIVS[l] == 0 else 0
    for ln in range(1, 19):
        prev = layers[ln - 1]
        cur = layers[ln]
        for rem in range(2520):
            rows = [prev[(rem * 10 + d) % 2520] for d in range(10)]
            crow = cur[rem]
            for l in range(48):
                s = 0
                for d in range(10):
                    s += rows[d][GO[d][l]]
                crow[l] = s
    return layers


LAYERS = build_layers()
CACHE = {}


def upto(x):
    if x in CACHE:
        return CACHE[x]
    digits = [int(c) for c in str(x)]
    rem = 0
    lcm = 0
    total = 0
    for i, limit_digit in enumerate(digits):
        left = len(digits) - 1 - i
        for d in range(limit_digit):
            total += LAYERS[left][(rem * 10 + d) % 2520][GO[d][lcm]]
        rem = (rem * 10 + limit_digit) % 2520
        lcm = GO[limit_digit][lcm]
    total += 1 if rem % DIVS[lcm] == 0 else 0
    CACHE[x] = total
    return total


def beautiful(n):
    return all(c == "0" or n % int(c) == 0 for c in str(n))


def brute(a, b):
    return sum(1 for n in range(a, b + 1) if beautiful(n))


def oracle(text):
    tokens = [int(t) for t in text.split()]
    position = 1
    lines = []
    for _ in range(tokens[0]):
        l = tokens[position]
        r = tokens[position + 1]
        position += 2
        lines.append(str(upto(r) - upto(l - 1)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "33\n"
checker = random.Random(97531)
for _ in range(300):
    a = checker.randint(1, 5000)
    b = checker.randint(a, a + 300)
    assert upto(b) - upto(a - 1) == brute(a, b), (a, b)


def document(queries):
    return f"{len(queries)}\n" + "".join(f"{a} {b}\n" for a, b in queries)


MAX_INPUT = document([(LIMIT, LIMIT)] * 25000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 25000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("JZPEXT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 9)]),
    document([(9, 10)]),
    document([(10, 10)]),
    document([(1, 2520)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(1, LIMIT - 1)]),
    document([(2520, 2520)]),
    document([(999999999, 1000000000)]),
])
suite.add_many("04_structured", [
    document([(i, i) for i in range(1, 31)]),
    document([(i, i) for i in range(30, 0, -1)]),
    document([(7, 7)] * 40),
    document([(i, 100 - i) for i in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT), (LIMIT, LIMIT), (1, 1)]),
    document([(1, 999999999999999999), (999999999999999999, LIMIT)]),
    document([(2520, 2520000), (5040, 5040000)]),
    document([(123456789, 987654321), (987654321, 1234567890)]),
])


def random_block(rng, count):
    queries = []
    for _ in range(count):
        a = rng.randint(1, LIMIT)
        b = rng.randint(a, LIMIT)
        queries.append((a, b))
    return document(queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    queries = [(a, b) for a in range(1, 21) for b in range(a, 21)]
    for index in range(0, len(queries), 30):
        yield f"g{index:03d}", document(queries[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "widest_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 1   100 \n 5 6 \n",
    "1\r\n1 100\r\n",
    "1\n1\t100\n",
    "2\n1 10\n10 100\n\n",
])
suite.add("10_format", "no_final_newline", "1\n1 100", raw=True)
suite.add_many("11_state", [
    document([(1, 1000000), (1, 1000000)]),
    document([(1, 1000000), (1000000, 1000000), (1, 1000000)]),
    document([(5000, 500000), (1, 100000)]),
    document([(1, 100000), (5000, 500000)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT - 1)]),
    document([(1, 1), (LIMIT, LIMIT), (LIMIT, LIMIT)]),
    document([(999999999999999998, LIMIT)]),
])
suite.add("13_long_run", "max_repeats", document([(1, 10 ** 17)] * 25000))
suite.add("14_extreme", "all_maxima", document([
    (1, LIMIT), (LIMIT, LIMIT), (LIMIT - 1, LIMIT), (1, 1), (2520, LIMIT),
]))
suite.add_many("15_envelope", [
    "1\n01 0100\n",
    "1\n1 100 \n",
    "1\r\n2\r\n1 9\r\n",
    "1\n0000000000000000001 0000000000000000100\n",
])
suite.skip("16_recursion", "the digit DP runs as flat loops over 19 positions, with no recursion")
suite.skip("17_memory", "the oracle keeps one fixed 19 by 2520 by 48 table, independent of input")
suite.skip("18_precision", "all counts are exact integers below 10^18, held in exact 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed container influences the count, only integer remainders")
suite.skip("20_heuristic_trap", "the digit DP enumerates every prefix exactly, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
print(f"max input {report['max_input_bytes']} bytes, "
      f"max output {report['max_output_bytes']} bytes")
