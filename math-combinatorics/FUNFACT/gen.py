#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n1\n7\n"
MAX_X = 10 ** 9
EXACT_LIMIT = 400

getcontext().prec = 80
LN10 = Decimal(10).ln()
LN2PI = (Decimal(2) * Decimal(
    "3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679")).ln()

EXACT = [0] * (EXACT_LIMIT + 1)


def build_exact():
    fact = 1
    n = 0
    limit = 1
    for x in range(1, EXACT_LIMIT + 1):
        limit *= 10
        while True:
            following = fact * (n + 1)
            if following <= limit - 1:
                fact = following
                n += 1
            else:
                break
        EXACT[x] = n


def stirling(n):
    v = Decimal(n)
    ln_n = v.ln()
    value = v * ln_n - v + Decimal("0.5") * (LN2PI + ln_n)
    inv = Decimal(1) / v
    inv2 = inv * inv
    value += inv / 12
    value -= inv * inv2 / 360
    value += inv * inv2 * inv2 / 1260
    value -= inv * inv2 * inv2 * inv2 / 1680
    value += inv * inv2 * inv2 * inv2 * inv2 / 1188
    return value / LN10


CACHE = {}


def double_answer(x):
    lo, hi = 1, 200000000
    target = float(x)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if math.lgamma(mid + 1) / math.log(10.0) < target:
            lo = mid
        else:
            hi = mid
    return lo


def answer(x):
    if x <= EXACT_LIMIT:
        return EXACT[x]
    if x not in CACHE:
        guess = double_answer(x)
        lo, hi = max(1, guess - 8), guess + 8
        target = Decimal(x)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if stirling(mid) < target:
                lo = mid
            else:
                hi = mid
        CACHE[x] = lo
    return CACHE[x]


def digits_of_factorial(n):
    return int(stirling(n)) + 1


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        lines.append(str(answer(int(tokens[index + 1]))))
    return "\n".join(lines) + "\n"


build_exact()

for probe in (300, 350, 399, 400):
    lo, hi = 1, 200000000
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if stirling(mid) < Decimal(probe):
            lo = mid
        else:
            hi = mid
    assert lo == EXACT[probe], (probe, lo, EXACT[probe])

assert oracle(SAMPLE) == "3\n10\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def unique_document(label, values):
    text = document(values)
    assert text not in SEEN, (label, text[:40])
    SEEN.add(text)
    return text


SEEN = set()

generator = random.Random(20261214)
MAX_INPUT_VALUES = [MAX_X] * 100000
MAX_INPUT = document(MAX_INPUT_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_VALUES = [MAX_X if index % 2 == 0 else MAX_X - 1 for index in range(100000)]
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.splitlines()[0]) == 9

suite = Suite("FUNFACT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    unique_document("tiny_1", [1]),
    unique_document("tiny_2", [2]),
    unique_document("tiny_3", [3]),
    unique_document("tiny_10", [10]),
])
suite.add_many("03_boundary", [
    unique_document("boundary_19", [19]),
    unique_document("boundary_20", [20]),
    unique_document("boundary_21", [21]),
    unique_document("boundary_max_minus_one", [MAX_X - 1]),
])
suite.add_many("04_structured", [
    unique_document("ascending", list(range(1, 400))),
    unique_document("descending", list(range(399, 0, -1))),
    unique_document("all_equal", [500000000] * 200),
    unique_document("alternating", [1, MAX_X] * 100),
    unique_document("duplicates", [7] * 50 + [8] * 50 + [7] * 50),
])

BOUNDARY_N = [21, 22, 25, 50, 100, 1000, 10000, 100000, 1000000,
              10000000, 50000000, 100000000, 130000000]
adversarial = []
for n in BOUNDARY_N:
    digits = digits_of_factorial(n)
    for x in (digits - 1, digits, digits + 1):
        if 1 <= x <= MAX_X:
            adversarial.append(x)
suite.add_many("05_adversarial", [
    unique_document("digit_boundaries_a", adversarial[:15]),
    unique_document("digit_boundaries_b", adversarial[15:30]),
    unique_document("digit_boundaries_c", adversarial[30:]),
])

suite.random_cases(lambda rng, count: unique_document(
    "random", [rng.randint(1, MAX_X) for _ in range(20)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 301))
    for index in range(0, len(values), 30):
        block = values[index:index + 30]
        yield f"g{index:03d}", unique_document("exhaustive", block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "descending_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 7 \n",
    "2\r\n1\r\n7\r\n",
    "2\n0001\n0007\n",
    "2\n\n1\n\n7\n\n",
])
suite.add_many("11_state", [
    unique_document("repeat_max_min", [MAX_X, 1, MAX_X, 1]),
    unique_document("repeat_same", [7, 7, 7, 7]),
    unique_document("repeat_many", [MAX_X] * 50),
])
suite.add_many("12_numeric", [
    unique_document("largest", [MAX_X]),
    unique_document("largest_prime", [999999937]),
    unique_document("power_of_two", [536870912]),
])
suite.add("13_long_run", "middle_run", document([500000000] * 100000))
suite.add("14_extreme", "alternating_maxima", document([MAX_X, 1] * 50000))
suite.add("15_envelope", "no_final_newline", "2\n1\n7", raw=True)
suite.add("15_envelope", "tabs", "2\t1\t7\n")
suite.add("15_envelope", "trailing_spaces", "2 \n1 \n7 \n")
suite.skip("16_recursion", "the search is an iterative binary search with no recursion")
suite.skip("17_memory", "the solution keeps only two scalars per test case")
suite.skip("19_collision", "no hash table or keyed container is used")
suite.skip("20_heuristic_trap", "a closed-form Stirling estimate can be off by one, so the code binary-searches instead of guessing")

precision = []
for n in (21, 22, 30, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000):
    digits = digits_of_factorial(n)
    precision.extend([digits, digits - 1])
suite.add_many("18_precision", [
    unique_document("precision_a", precision[:10]),
    unique_document("precision_b", precision[10:]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
