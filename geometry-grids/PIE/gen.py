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

SAMPLE = "3\n3 3\n4 3 3\n1 24\n5\n10 5\n1 4 2 3 4 5 6 5 4 2\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        pie_count, friend_count = int(tokens[position]), int(tokens[position + 1])
        position += 2
        radii = [int(tokens[position + offset]) for offset in range(pie_count)]
        position += pie_count
        cases.append((radii, friend_count + 1))
    return cases


def exact(radii, needed):
    areas = [math.pi * radius * radius for radius in radii]
    best = 0.0
    for area in areas:
        for pieces in range(1, needed + 1):
            candidate = area / pieces
            if sum(int(other / candidate + 1e-9) for other in areas) >= needed:
                best = max(best, candidate)
    return best


def bisect_best(radii, needed):
    areas = [math.pi * radius * radius for radius in radii]
    low, high = 0.0, max(areas)
    for _ in range(100):
        middle = (low + high) / 2
        if sum(int(area / middle) for area in areas) >= needed:
            low = middle
        else:
            high = middle
    return low


def oracle(text):
    lines = []
    for radii, needed in parse(text):
        value = exact(radii, needed) if len(radii) <= 6 and needed <= 12 else bisect_best(radii, needed)
        lines.append(f"{value:.4f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "25.1327\n3.1416\n50.2655\n"

for trial in range(150):
    generator = random.Random(3100 + trial)
    count = generator.randint(1, 6)
    radii = [generator.randint(1, 10) for _ in range(count)]
    needed = generator.randint(1, 12)
    assert abs(exact(radii, needed) - bisect_best(radii, needed)) < 1e-3, (radii, needed)


def document(cases):
    text = f"{len(cases)}\n"
    for radii, needed in cases:
        text += f"{len(radii)} {needed - 1}\n" + " ".join(map(str, radii)) + "\n"
    return text


def random_case(generator, limit):
    count = generator.randint(1, limit)
    return [generator.randint(1, 10000) for _ in range(count)], generator.randint(1, limit) + 1


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 10000) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([10000] * 10000, 10001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PIE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([1], 2)]),
    document([([2], 1)]),
    document([([1, 1], 3)]),
    document([([5], 2)]),
    document([([2, 3, 4], 4)]),
    document([([9], 3)]),
])
suite.add_many("03_boundary", [
    document([([10000], 10000)]),
    document([([1], 10000)]),
    document([([10000] * 10000, 10000)]),
])
suite.add_many("04_structured", [
    document([([index + 1 for index in range(50)], 50)]),
    document([([50 - index for index in range(50)], 50)]),
    document([([1] * 100, 100)]),
])
suite.add_many("05_adversarial", [
    document([([1, 100], 50)]),
    document([([1] * 10 + [1000], 5)]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 50) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for radii in ([1], [1, 1], [1, 2], [2, 1], [3, 3, 3]):
        for needed in (1, 2, 3):
            cases.append((radii, needed))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_pieces", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  0 \n 5 \n",
    "1\r\n1 0\r\n5\r\n",
])
suite.add("12_numeric", "large_radius", document([([10000], 1)]))
suite.add("13_long_run", "many_pies", document([([index % 10000 + 1 for index in range(10000)], 10000)]))
suite.add("14_extreme", "combined_maxima", document([([10000] * 10000, 5000)]))
suite.add("15_envelope", "no_final_newline", "1\n1 0\n5", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t0\n5\n")
suite.skip("11_state", "each run is one multi-case input with fresh arrays")
suite.skip("16_recursion", "bisection is an iterative loop")
suite.skip("17_memory", "an array of ten thousand areas")
suite.skip("18_precision", "a hundred bisections leave the answer well within 1e-3")
suite.skip("19_collision", "no hashing is used, only floating point ratios")
suite.skip("20_heuristic_trap", "the bisection is exact up to tolerance, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
