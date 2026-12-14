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

SAMPLE = "1 2 1.5\n9033.66 29752.4 1.56382\n0 0 0\n"
SAMPLE_OUTPUT = "0.313\n8852.956\n"
EPS = 1e-9


def optimal(h, w, f):
    height = (f * f - 1.0) * w * w / (16.0 * h)
    if height < 0.0:
        height = 0.0
    if height > h:
        height = h
    return height


def oracle(text):
    tokens = text.split()
    answers = []
    cursor = 0
    while cursor + 2 < len(tokens):
        h = float(tokens[cursor])
        w = float(tokens[cursor + 1])
        f = float(tokens[cursor + 2])
        cursor += 3
        if h == 0.0 and w == 0.0 and f == 0.0:
            break
        answers.append("%.3f" % (optimal(h, w, f) + EPS))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def road_and_tunnel_cost(s, h, w, f):
    half = w / 2.0
    slope = 2.0 * h
    integral = 0.5 * s * math.sqrt(half * half + slope * slope * s * s)
    integral += (half * half / (2.0 * slope)) * math.asinh(slope * s / half)
    return 2.0 * integral + f * w * (1.0 - s)


def numeric_optimum(h, w, f):
    low, high = 0.0, 1.0
    for _ in range(200):
        first = low + (high - low) / 3.0
        second = high - (high - low) / 3.0
        if road_and_tunnel_cost(first, h, w, f) < road_and_tunnel_cost(second, h, w, f):
            high = second
        else:
            low = first
    s = (low + high) / 2.0
    return h * s * s


check = random.Random(20261214)
for _ in range(50):
    h = 10.0 ** check.uniform(-2, 3)
    w = 10.0 ** check.uniform(-2, 3)
    f = 1.0 + check.uniform(0.01, 3.0)
    expected = optimal(h, w, f)
    if expected < h * 0.999:
        found = numeric_optimum(h, w, f)
        assert abs(found - expected) <= 1e-5 * max(1.0, expected), (h, w, f, found, expected)
for _ in range(20):
    h = 10.0 ** check.uniform(-2, 3)
    w = 10.0 ** check.uniform(-2, 3)
    f = check.uniform(0.01, 0.99)
    assert optimal(h, w, f) == 0.0


def doc(cases, terminator=True):
    text = "\n".join(f"{h} {w} {f}" for h, w, f in cases)
    if terminator:
        text += "\n0 0 0"
    return text + "\n"


MAX_INPUT = doc([
    (float(f"{123456789.123456789 + index * 0.000001:.6f}"),
     float(f"{987654321.987654321 - index * 0.000001:.6f}"),
     float(f"{1.000000001 + index * 1e-13:.9f}"))
    for index in range(45000)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = doc([
    (1.0e18 - index * 1.0e9, 2.19e18, 2.0)
    for index in range(40000)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CIVIL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    doc([(1, 1, 1)]),
    doc([(0.001, 0.001, 2)]),
    doc([(1, 0.001, 1.5)]),
    doc([(1e6, 1e6, 1.000001)]),
])
suite.add_many("03_boundary", [
    doc([(2, 3, 1)]),
    doc([(2, 3, 1.0000001)]),
    doc([(1, 1, 4.1212)]),
    doc([(1e9, 1e-6, 1.0000001)]),
])
suite.add_many("04_structured", [
    doc([(100, 200, 1.5)] * 10),
    doc([(1, 2, 1.5), (2, 2, 1.5), (4, 2, 1.5), (8, 2, 1.5)]),
    doc([(5, 5, 3), (5, 5, 2), (5, 5, 1.5), (5, 5, 1.1)]),
    doc([(7, 1, 2), (7, 100, 2), (7, 1, 2), (7, 100, 2)]),
])
suite.add_many("05_adversarial", [
    doc([(2, 2, 1.5)]),
    doc([(1, 1, 4)]),
    doc([(1, 1, 3.9), (1, 1, 3.99), (1, 1, 3.999)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        h = 10.0 ** rng.uniform(-3, 6)
        f = 1.0 + 10.0 ** rng.uniform(-4, 1)
        w = 10.0 ** rng.uniform(-3, 6)
        s2 = (f * f - 1.0) * w * w / (16.0 * h * h)
        if s2 >= 0.98:
            w = math.sqrt(0.97 * 16.0 * h * h / (f * f - 1.0))
        cases.append((h, w, f))
    return doc(cases)


suite.random_cases(lambda rng, count: random_block(rng, rng.randint(3, 12)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for h in (1, 2, 3):
        for w in (1, 2, 3):
            for f in (1.0, 1.25, 1.5, 2.0):
                if (f * f - 1.0) * w * w < 15.2 * h * h:
                    cases.append((h, w, f))
    for index in range(0, len(cases), 6):
        yield f"g{index:02d}", doc(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "stress", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_outputs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  1   2   1.5  \n0 0 0\n",
    "1\t2\t1.5\n0 0 0\n",
    "1 2 1.5\r\n0 0 0\r\n",
    "1 2 1.5\n\n\n0 0 0\n",
])
suite.add_many("11_state", [
    doc([(1, 2, 1.5), (1, 2, 1.5)]),
    doc([(1, 2, 1.5), (9033.66, 29752.4, 1.56382), (1, 2, 1.5)]),
])
suite.add_many("12_numeric", [
    doc([(1e9, 1e9, 2)]),
    doc([(1e18, 2e18, 2)]),
    doc([(1e18, 1e18, 1.000001)]),
    doc([(1, 1e-9, 2)]),
])
suite.add("13_long_run", "repeated", doc([(100, 200, 1.5)] * 20000))
suite.add("14_extreme", "combined", doc([
    (1e18, 2.19e18, 2), (1e-3, 1e-3, 2), (1e9, 1e9, 3.9), (1e9, 1e9, 1.0000001),
]))
suite.add("15_envelope", "no_final_newline", "1 2 1.5\n0 0 0", raw=True)
suite.add("15_envelope", "eof_without_terminator", "1 2 1.5", raw=True)
suite.add("15_envelope", "leading_zeros", "0001 0002 01.5\n0 0 0\n")
suite.add("15_envelope", "plus_signs", "+1 +2 +1.5\n0 0 0\n")
suite.add("15_envelope", "dot_forms", "10 5. 1.5\n1 .5 .5\n0 0 0\n")
suite.add("15_envelope", "trailing_spaces", "1 2 1.5   \n0 0 0   \n")
suite.add_many("18_precision", [
    doc([(2, 2, 1.5), (4, 2, 1.5), (8, 2, 1.5), (16, 2, 1.5)]),
    doc([(1, 1, 2), (2, 1, 2), (1, 2, 2), (2, 2, 2)]),
])
suite.skip("16_recursion", "the solution is a closed-form expression with no recursion")
suite.skip("17_memory", "constant memory: three doubles and no data structures")
suite.skip("19_collision", "no hashing, keys or lookup tables are used")
suite.add("20_heuristic_trap", "fractional_factor_clamps", doc([(1, 2, 0.5)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
