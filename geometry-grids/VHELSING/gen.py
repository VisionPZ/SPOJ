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

SAMPLE = "2\n0\n1\n"


def simpson(func, lower, upper):
    middle = (lower + upper) / 2
    return (upper - lower) / 6 * (func(lower) + 4 * func(middle) + func(upper))


def adaptive(func, lower, upper, tolerance, depth):
    middle = (lower + upper) / 2
    whole = simpson(func, lower, upper)
    left = simpson(func, lower, middle)
    right = simpson(func, middle, upper)
    if depth <= 0 or abs(left + right - whole) <= 15 * tolerance:
        return left + right + (left + right - whole) / 15
    return (adaptive(func, lower, middle, tolerance / 2, depth - 1)
            + adaptive(func, middle, upper, tolerance / 2, depth - 1))


def integrated_volume(radius):
    def profile(angle):
        sine = math.sin(angle)
        cosine = math.cos(angle)
        return cosine * cosine * min(sine, cosine)
    quarter = math.pi / 2
    half = quarter / 2
    integral = (adaptive(profile, 0.0, half, 1e-14, 30)
                + adaptive(profile, half, quarter, 1e-14, 30))
    return 16.0 * radius ** 3 * integral


getcontext().prec = 50
SQRT2 = Decimal(2).sqrt()
EXACT_FACTOR = 8 * (2 - SQRT2)

for radius in range(0, 101):
    numeric = integrated_volume(radius)
    exact = EXACT_FACTOR * radius ** 3
    assert abs(Decimal(numeric) - exact) < Decimal("1e-6") * max(Decimal(1), exact), radius
    assert f"{numeric:.4f}" == str(exact.quantize(Decimal("0.0001"))), radius

VOLUMES = [integrated_volume(radius) for radius in range(101)]
assert f"{VOLUMES[0]:.4f}" == "0.0000"
assert f"{VOLUMES[1]:.4f}" == "4.6863"
assert f"{VOLUMES[2]:.4f}" == "37.4903"
assert f"{VOLUMES[100]:.4f}" == "4686291.5010"


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        radius = int(tokens[position])
        position += 1
        lines.append(f"{VOLUMES[radius]:.4f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.0000\n4.6863\n"


def document(radii):
    return f"{len(radii)}\n" + "".join(f"{radius}\n" for radius in radii)


MAX_INPUT = document([100] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([100] * 99 + [99])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 404
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1300

suite = Suite("VHELSING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([0, 0]),
    document([1, 0]),
])
suite.add_many("03_boundary", [
    document([97]),
    document([98]),
    document([0] * 100),
    document([1] * 100),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([index % 2 for index in range(100)]),
    document([index % 3 * 50 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([100, 0] * 50),
    document([0, 100] * 50),
    document([50] * 100),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 100) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for chunk in ([list(range(0, 50)), list(range(50, 100)), [100]]):
        yield f"e{chunk[0]:03d}", document(chunk)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 0 \n 1 \n",
    "2\r\n0\r\n1\r\n",
    "2\t0\t1\t\n",
])
suite.add_many("11_state", [
    document([1, 1, 1]),
    document([0, 100, 0, 100]),
    document([100, 0, 100, 0]),
])
suite.add_many("12_numeric", [
    document([100, 100, 100]),
    document([100, 0]),
    document([100, 0, 100, 0, 0, 100]),
])
suite.add("13_long_run", "long_case", document([99] * 100))
suite.add("14_extreme", "combined_maxima", document([100, 99] * 50))
suite.add("15_envelope", "no_final_newline", "2\n0\n1", raw=True)
suite.add_many("15_envelope", [
    "2\n007\n000\n",
    " 1 \n 5 \n",
    "1\r\n100\r\n",
])
suite.skip("16_recursion", "the program is one flat loop with no recursion or nesting")
suite.skip("17_memory", "it holds one integer and one double, with no table or allocation")
boundary_radii = sorted(range(1, 101),
                        key=lambda radius: abs((VOLUMES[radius] * 10000) % 1 - 0.5))[:3]
suite.add("18_precision", "rounding", document(boundary_radii + boundary_radii[:1]))
suite.skip("19_collision", "no hash container or keyed lookup appears anywhere")
suite.skip("20_heuristic_trap", "the volume is a closed formula, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
