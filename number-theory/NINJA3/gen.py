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

LIMIT = 10 ** 18
MAX_G = 1000000
SAMPLE = "1\n123 2 3\n"


def formula(n, a, b):
    return str(n) * math.gcd(a, b)


def brute(n, a, b):
    return str(math.gcd(int(str(n) * a), int(str(n) * b)))


for n in range(1, 40):
    for a in range(1, 6):
        for b in range(1, 6):
            assert formula(n, a, b) == brute(n, a, b), (n, a, b)

probe = random.Random(31337)
for _ in range(80):
    n = probe.randint(1, 12345)
    a = probe.randint(1, 7)
    b = probe.randint(1, 7)
    assert formula(n, a, b) == brute(n, a, b), (n, a, b)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        a = int(tokens[position + 1])
        b = int(tokens[position + 2])
        position += 3
        lines.append(formula(n, a, b))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "123\n"


def document(cases):
    for n, a, b in cases:
        assert 1 <= n <= LIMIT and 1 <= a <= LIMIT and 1 <= b <= LIMIT, (n, a, b)
        assert math.gcd(a, b) <= MAX_G, (n, a, b)
    text = f"{len(cases)}\n"
    for n, a, b in cases:
        text += f"{n} {a} {b}\n"
    return text


def exact_pair(g, x, y):
    assert math.gcd(x, y) == 1
    a, b = g * x, g * y
    assert a <= LIMIT and b <= LIMIT, (g, x, y)
    return a, b


MAX_INPUT_CASES = []
for index in range(100):
    n = LIMIT - index * 13
    a = LIMIT - index * 7
    b = a - (index % 89 + 1)
    MAX_INPUT_CASES.append((n, a, b))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(LIMIT, 220000, 440000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NINJA3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 5, 5)]),
    document([(9, 1, 3)]),
    document([(7, 4, 4)]),
    document([(10, 1, 1)]),
    document([(1, 2, 4), (10, 3, 9)]),
])

suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT, LIMIT - 1)]),
    document([(LIMIT, LIMIT - 1, LIMIT)]),
    document([(LIMIT, LIMIT, LIMIT - 2)]),
    document([(1, LIMIT, LIMIT - 2)]),
])

suite.add_many("04_structured", [
    document([(123, 7, 7)]),
    document([(45, 12, 3)]),
    document([(45, 3, 12)]),
    document([(12, 2, 3), (12, 4, 6), (12, 6, 9)]),
    document([(999999999999999999, 4, 6)]),
])

suite.add_many("05_adversarial", [
    document([(3, 400000, 800000)]),
    document([(LIMIT, 100000, 200000)]),
    document([(123456789, 999983, 999979)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        g = rng.choice([1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 25,
                        36, 49, 64, 81, 100, 121, 144, 1000])
        x = rng.randint(1, LIMIT // g)
        y = rng.randint(1, LIMIT // g)
        while math.gcd(x, y) != 1 or x == y:
            x = rng.randint(1, LIMIT // g)
            y = rng.randint(1, LIMIT // g)
        n = rng.choice([rng.randint(1, LIMIT), rng.randint(1, 9),
                        10 ** rng.randint(1, 18)])
        cases.append((n, g * x, g * y))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    for n in (1, 7, 123):
        cases = [(n, a, b) for a in range(1, 7) for b in range(1, 7)]
        yield f"n{n}", document(cases)
    big = [(LIMIT - k, a, b) for k in range(3)
           for a in range(1, 5) for b in range(1, 5)]
    yield "near_limit", document(big)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_repeat", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 123 \n 4  6 \n",
    "1\r\n123 4 6\r\n",
    "2\n1 2 3\n4 5 6\n",
    "1\n7\t2\t4\n",
])

suite.add_many("11_state", [
    document([(12, 4, 6), (12, 4, 6)]),
    document([(12, 4, 6), (12, 6, 4)]),
    document([(5, 7, 3), (7, 5, 3)]),
])

suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT - 1, LIMIT - 2)]),
    document([(LIMIT - 1, LIMIT - 3, LIMIT - 5)]),
    document([(LIMIT, 1024, 2048)]),
])

suite.add("13_long_run", "hundred_repeats",
          document([(987654321012345678, 144, 180)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(LIMIT - 1, 200000, 100000)]))

suite.add("15_envelope", "no_final_newline", "1\n123 4 6", raw=True)
suite.add("15_envelope", "tabs", "1\n123\t4\t6\n")
suite.add("15_envelope", "trailing_spaces", "1\n123 4 6   \n")
suite.add("15_envelope", "leading_zeros", "1\n000123 04 06\n")

suite.skip("16_recursion", "the Euclidean gcd loop is iterative and the output loop is flat")
suite.skip("17_memory", "the solution streams through a fixed one megabyte buffer")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")

suite.add("18_precision", "euclid_chain",
          document([(LIMIT, 679891637638612258, 420196140727489673)]))
suite.add("20_heuristic_trap", "gcd_is_not_min",
          document([(12, 6, 4), (99, 51, 34), (LIMIT, 6, 10)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
