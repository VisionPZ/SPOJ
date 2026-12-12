#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, ROUND_HALF_UP, getcontext
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 50
SQRT3 = Decimal(3).sqrt()
SAMPLE = "1\n3 4 5\n"


def angle_sum(first, second, third, side):
    total = 0.0
    for left, right in ((first, second), (second, third), (third, first)):
        cosine = (left * left + right * right - side * side) / (2.0 * left * right)
        total += math.acos(max(-1.0, min(1.0, cosine)))
    return total


def valid_triple(first, second, third):
    if first + second <= third or second + third <= first or third + first <= second:
        return False
    low = max(abs(first - second), abs(second - third), abs(third - first))
    high = min(first + second, second + third, third + first)
    return angle_sum(first, second, third, low) < 2 * math.pi < angle_sum(first, second, third, high)


def area_decimal(first, second, third):
    sideA, sideB, sideC = Decimal(first), Decimal(second), Decimal(third)
    halfPerimeter = (sideA + sideB + sideC) / 2
    roadArea = (halfPerimeter * (halfPerimeter - sideA) * (halfPerimeter - sideB)
                * (halfPerimeter - sideC)).sqrt()
    squareSum = sideA * sideA + sideB * sideB + sideC * sideC
    return SQRT3 / 8 * squareSum + Decimal(3) / 2 * roadArea


@lru_cache(maxsize=None)
def area_bisect(first, second, third):
    low = max(abs(first - second), abs(second - third), abs(third - first))
    high = min(first + second, second + third, third + first)
    assert angle_sum(first, second, third, low) < 2 * math.pi
    assert angle_sum(first, second, third, high) > 2 * math.pi
    for _ in range(200):
        middle = (low + high) / 2
        if angle_sum(first, second, third, middle) < 2 * math.pi:
            low = middle
        else:
            high = middle
    return math.sqrt(3) / 4 * ((low + high) / 2) ** 2


def format_area(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        third = int(tokens[position + 2])
        position += 3
        assert valid_triple(first, second, third), (first, second, third)
        exact = area_decimal(first, second, third)
        numeric = area_bisect(first, second, third)
        assert abs(Decimal(numeric) - exact) < Decimal("1e-6"), (first, second, third)
        lines.append(format_area(exact))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "19.83\n"
assert oracle("1\n1 1 1\n") == "1.30\n"


def document(triples):
    return f"{len(triples)}\n" + "".join(
        f"{first} {second} {third}\n" for first, second, third in triples)


def random_triple(rng, maximum=1000):
    while True:
        triple = (rng.randint(1, maximum), rng.randint(1, maximum), rng.randint(1, maximum))
        if valid_triple(*triple):
            return triple


def random_document(rng, count):
    return document([random_triple(rng) for _ in range(count)])


MAX_INPUT = document([(1000, 1000, 1000)] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, 999, 998)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def boundary_candidates():
    generator = random.Random(20261211)
    closest = []
    for _ in range(40000):
        triple = random_triple(generator)
        value = area_decimal(*triple) * 100
        distance = abs(value - value.to_integral_value(rounding="ROUND_FLOOR") - Decimal("0.5"))
        if distance > Decimal("1e-7"):
            closest.append((distance, triple))
    closest.sort()
    return [triple for _, triple in closest[:20]]


suite = Suite("GARDENAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(2, 2, 2)]),
    document([(1, 2, 2)]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000, 1000)]),
    document([(1, 1000, 1000)]),
    document([(1000, 1, 1000)]),
    document([(1000, 1000, 1)]),
])
suite.add_many("04_structured", [
    document([(4, 5, 6)]),
    document([(6, 5, 4)]),
    document([(7, 7, 7)]),
    document([(5, 5, 8)] * 10),
    document([(3, 4, 5), (5, 4, 3)]),
])
suite.add_many("05_adversarial", [
    document([(1, 999, 999)]),
    document([(999, 999, 1)]),
    document([(2, 1000, 999)]),
    document([(1000, 999, 2)]),
])
suite.random_cases(lambda rng, count: random_document(rng, count), seeds=32, per_seed=200)


def exhaustive_blocks():
    triples = [(first, second, third)
               for first in range(1, 11) for second in range(1, 11) for third in range(1, 11)
               if valid_triple(first, second, third)]
    for index in range(0, len(triples), 200):
        yield f"block{index:04d}", document(triples[index:index + 200])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_wide", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 4 5 \n",
    "1\r\n3 4 5\r\n",
    "1\t3\t4\t5\t",
    "1\n\n3 4 5\n",
    "001\n0003 0004 0005\n",
])
suite.add_many("11_state", [
    document([(3, 4, 5), (3, 4, 5)]),
    document([(5, 4, 3), (3, 4, 5)]),
    document([(1, 1, 1), (3, 4, 5), (1, 1, 1)]),
])
suite.add_many("12_numeric", [
    document([(1000, 1000, 1000), (1, 1, 1)]),
    document([(999, 1000, 1000), (1000, 999, 1000), (1000, 1000, 999)]),
    document([(500, 500, 500)]),
])
suite.add("13_long_run", "thousand_repeats", document([(333, 333, 333)] * 1000))
suite.add("14_extreme", "cycling_maxima", document(
    [(1000, 1000, 1000), (999, 1000, 1000), (1000, 999, 1000), (1000, 1000, 999)] * 250))
suite.add("15_envelope", "no_final_newline", "1\n3 4 5", raw=True)
suite.add_many("15_envelope", [
    "1\t3 4 5\n",
    "1 \n3 4 5 \n",
    "1\n0003 0004 0005\n",
])
suite.add("18_precision", "rounding_boundaries", document(boundary_candidates()))
suite.skip("16_recursion", "the program is a flat loop over the test cases, with no recursion")
suite.skip("17_memory", "the program keeps a few scalars, so memory is constant")
suite.skip("19_collision", "no hash container is used, only floating-point arithmetic")
suite.skip("20_heuristic_trap", "the area is a closed formula, so there is no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
