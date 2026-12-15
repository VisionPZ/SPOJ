#!/usr/bin/env python3
import random
import sys
from itertools import combinations_with_replacement
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 1000000007

SAMPLE = (
    "2\n"
    "4 1\n35 46\n29 13\n44 0\n27 17\n"
    "3 18\n18 0\n11 17\n2 31\n"
)


def street_cost(first, second, price):
    dx = first[0] - second[0]
    dy = first[1] - second[1]
    value = price * price * (dx * dx + dy * dy)
    root = isqrt(value)
    return root if root * root == value else root + 1


def scenario_cost(points, price):
    count = len(points)
    infinity = 1 << 62
    cheapest = [infinity] * count
    joined = [False] * count
    cheapest[0] = 0
    total = 0
    for _ in range(count):
        chosen = -1
        for index in range(count):
            if not joined[index] and (chosen < 0 or cheapest[index] < cheapest[chosen]):
                chosen = index
        joined[chosen] = True
        total += cheapest[chosen]
        for index in range(count):
            if joined[index]:
                continue
            cost = street_cost(points[chosen], points[index], price)
            if cost < cheapest[index]:
                cheapest[index] = cost
    return total % MODULUS


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(int(tokens[0])):
        count = int(tokens[position])
        price = int(tokens[position + 1])
        position += 2
        points = []
        for _ in range(count):
            points.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        lines.append(f"Scenario #{case + 1}: {scenario_cost(points, price)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Scenario #1: 56\nScenario #2: 631\n"


def document(cases):
    text = f"{len(cases)}\n"
    for points, price in cases:
        text += f"{len(points)} {price}\n"
        text += "".join(f"{x} {y}\n" for x, y in points)
    return text


def corners():
    return [(-1000, -1000), (-1000, 1000), (1000, -1000), (1000, 1000)]


def grid(width, height, step):
    return [(x * step, y * step) for x in range(width) for y in range(height)]


generator = random.Random(20261215)

MAX_INPUT_CASES = []
for index, price in enumerate([1, 1000, 997, 500]):
    points = [(generator.randint(-1000, 1000), generator.randint(-1000, 1000))
              for _ in range(1000)]
    MAX_INPUT_CASES.append((points, price))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = []
for index in range(400):
    points = [(generator.choice([-1000, -999, 0, 999, 1000]),
               generator.choice([-1000, -999, 0, 999, 1000])) for _ in range(8)]
    MAX_OUTPUT_CASES.append((points, 1000))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DAVIDG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([(0, 0)], 1)]),
    document([([(1000, 1000)], 1000)]),
    document([([(5, 5), (5, 5)], 7)]),
    document([([(0, 0), (1, 0)], 1)]),
    document([([(3, 4), (3, 4), (3, 4)], 1000)]),
])
suite.add_many("03_boundary", [
    document([([(-1000, -1000), (1000, 1000)], 1)]),
    document([([(-1000, 1000), (1000, -1000)], 1000)]),
    document([([(-1000, 0), (1000, 0)], 1000)]),
    document([(corners() * 250, 1000)]),
    document([(grid(31, 31, 32), 1)]),
])
suite.add_many("04_structured", [
    document([([(x, 0) for x in range(-500, 500)], 3)]),
    document([([(x, 0) for x in range(500, -500, -1)], 3)]),
    document([([(0, 0)] * 1000, 1000)]),
    document([(grid(32, 31, 31), 7)]),
    document([([(index % 2 * 1000, index % 3 * 500) for index in range(600)], 11)]),
])
circle = [(isqrt(1000 * 1000 - y * y), y) for y in range(-999, 1000, 2)]
suite.add_many("05_adversarial", [
    document([([(-1000, -1000)] * 500 + [(1000, 1000)] * 500, 1000)]),
    document([(circle, 999)]),
    document([(grid(30, 30, 33), 1)]),
    document([([(1000, 1000)] + [(-1000, -1000)] * 999, 500)]),
])

suite.random_cases(lambda rng, count: document([
    ([(rng.randint(-1000, 1000), rng.randint(-1000, 1000))
      for _ in range(rng.randint(1, 40))], rng.randint(1, 1000))
    for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pair_points = [(0, 0), (1, 0), (0, 1), (2, 2)]
    pairs = [(first, second) for first in pair_points for second in pair_points]
    cases = [([first, second], price) for first, second in pairs for price in (1, 2)]
    for index in range(0, len(cases), 5):
        yield f"p{index:03d}", document(cases[index:index + 5])
    triple_points = [(0, 0), (1, 0), (0, 1), (1, 1)]
    triples = list(combinations_with_replacement(triple_points, 3))
    cases = [(list(triple), 3) for triple in triples]
    for index in range(0, len(cases), 5):
        yield f"t{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "four_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_scenarios", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 5 \n 0 0 \n 3 4 \n 1 1 \n -1 -1 \n",
    "2\r\n2 5\r\n0 0\r\n3 4\r\n1 1\r\n-1 -1\r\n",
    "1\n\n1 9\n\n7 -7\n",
])
suite.add_many("11_state", [
    document([([(0, 0), (3, 4)], 3), ([(0, 0), (3, 4)], 3)]),
    document([([(0, 0), (1000, 1000)], 1000), ([(0, 0)], 1),
              ([(0, 0), (1000, 1000)], 1000)]),
])
suite.add_many("12_numeric", [
    document([([(-1000, -1000), (1000, 1000)], 1000)]),
    document([([(-1000, 1000), (1000, -1000), (-1000, -1000), (1000, 1000)], 999)]),
    document([([(0, 0), (1000, 999)], 1000)]),
])
long_run_cases = []
for index in range(3):
    points = [(generator.randint(-1000, 1000), generator.randint(-1000, 1000))
              for _ in range(1000)]
    long_run_cases.append((points, 1000 - index))
suite.add("13_long_run", "three_blocks", document(long_run_cases))
extreme_points = corners() * 249 + [(0, 0)] * 4
suite.add("14_extreme", "all_maxima", document([(extreme_points, 1000)]))
suite.add("15_envelope", "no_final_newline", "1\n2 5\n0 0\n3 4", raw=True)
suite.add_many("15_envelope", [
    "1\n2\t5\n0\t0\n3\t4\n",
    "1\n2 5\n000 000\n003 004\n",
    "  1 \n 2  5 \n 0 0 \n 3 4 \n",
])
suite.skip("16_recursion", "the solver is iterative; Prim scans flat arrays with no recursion")
suite.skip("17_memory", "the state is two arrays of N points and one of N costs, far below the cap")
suite.add_many("18_precision", [
    document([([(0, 0), (300, 400)], 3)]),
    document([([(0, 0), (300, 400)], 7)]),
    document([([(0, 0), (600, 800), (-600, 800)], 1000)]),
    document([([(0, 0), (1, 1), (2, 3), (5, 8), (13, 21)], 999)]),
    document([([(-999, -1000), (1000, 999), (999, -1000)], 1000)]),
])
suite.skip("19_collision", "there is no hashing; coordinates are compared numerically")
suite.add_many("20_heuristic_trap", [
    document([([(0, 0), (1, 1), (1, 0)], 1)]),
    document([([(0, 0), (1, 1), (1, 0)], 3)]),
    document([([(0, 0), (10, 0), (5, 5), (5, 6)], 1)]),
    document([([(0, 0), (7, 0), (3, 4), (4, 4)], 1000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
