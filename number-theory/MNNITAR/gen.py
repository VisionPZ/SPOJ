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
EXP_MOD = MOD - 1
SAMPLE = "2\n3\n5\n"


def fib_mod(n, m):
    def pair(k):
        if k == 0:
            return (0, 1 % m)
        a, b = pair(k >> 1)
        c = (a * ((2 * b - a) % m)) % m
        d = (a * a + b * b) % m
        if k & 1:
            return (d, (c + d) % m)
        return (c, d)

    return pair(n)[0]


def answer(n):
    return pow(2, fib_mod(n, EXP_MOD), MOD)


def direct(n):
    if n == 0:
        return 1
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return pow(2, a, MOD)


for trial in range(500):
    assert answer(trial) == direct(trial), trial


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    lines = []
    for index in range(case_count):
        lines.append(str(answer(int(tokens[1 + index]))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n32\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{n}\n" for n in cases)


MAX_INPUT = document([10**15] * 2000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999999999999999] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MNNITAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([0, 0, 1]),
])
suite.add_many("03_boundary", [
    document([10**15]),
    document([10**15 - 1]),
    document([10**15 - 2]),
    document([2**49]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([1 << k for k in range(1, 51)]),
])
suite.add_many("05_adversarial", [
    document([10**15 - k for k in range(50)]),
    document([10**15 - 10**6 + k for k in range(50)]),
    document([(10**15 // 2) + k for k in range(50)]),
])


def random_block(rng, count):
    values = []
    for _ in range(count):
        pick = rng.random()
        if pick < 0.25:
            values.append(rng.randint(0, 1000))
        elif pick < 0.5:
            values.append(rng.randint(0, 10**9))
        elif pick < 0.75:
            values.append(rng.randint(10**14, 10**15))
        else:
            values.append(rng.randint(0, 10**15))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1000))
    for index in range(0, len(values), 20):
        yield f"g{index:04d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_maxima", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_near_maxima", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  2 \n\n 3 \n 5 \n",
    "2\r\n3\r\n5\r\n",
    "2\n3\n\n5\n",
])
suite.add_many("11_state", [
    document([3, 3, 3]),
    document([5, 3, 5]),
])
suite.add_many("12_numeric", [
    document([999999999999937]),
    document([10**15 - 1, 10**15 - 3]),
])
suite.add("13_long_run", "repeated_mid_value", document([123456789012345] * 2000))
suite.add("14_extreme", "alternating_maxima",
          document([10**15 if k % 2 == 0 else 10**15 - 1 for k in range(2000)]))
suite.add("15_envelope", "no_final_newline", "2\n3\n5", raw=True)
suite.add("15_envelope", "tabs", "2\n3\t5\n")
suite.add("15_envelope", "leading_zeros", "2\n0000000000000003\n0000000000000005\n")
suite.add("15_envelope", "trailing_spaces", "2 \n3 \n5 \n")
suite.add("16_recursion", "deep_doubling", document([10**15, 10**15 - 1]))
suite.skip("17_memory", "the solution keeps only a few 64-bit values on a 50-frame stack")
suite.add("18_precision", "exponent_boundary", document([44, 45, 46]))
suite.skip("19_collision", "no hashing or keyed container is used, only integer arithmetic")
suite.add("20_heuristic_trap", "wrong_exponent_modulus", document([5, 6, 7, 50, 51, 1000]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
