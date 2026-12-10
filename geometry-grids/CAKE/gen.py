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

SAMPLE = "1\n100\n2\n"
INFINITE = 10 ** 9

MIN_VOLUME = [0] * 11
MIN_SIDE = [0] * 11
for count in range(1, 11):
    MIN_VOLUME[count] = MIN_VOLUME[count - 1] + count ** 3
    MIN_SIDE[count] = MIN_SIDE[count - 1] + 2 * count * count


def solve(volume, layers):
    best = [INFINITE]

    def search(remaining, volume_left, area, max_radius, max_height):
        if remaining == 0:
            if volume_left == 0 and area < best[0]:
                best[0] = area
            return
        if volume_left < MIN_VOLUME[remaining]:
            return
        if area + MIN_SIDE[remaining] >= best[0]:
            return
        if 2 * volume_left // max_radius + area >= best[0]:
            return
        radius_limit = min(max_radius - 1, math.isqrt(volume_left))
        for radius in range(radius_limit, remaining - 1, -1):
            base_area = radius * radius if remaining == layers else 0
            height_limit = min(max_height - 1, volume_left // (radius * radius))
            for height in range(height_limit, remaining - 1, -1):
                search(remaining - 1, volume_left - radius * radius * height,
                       area + base_area + 2 * radius * height, radius, height)

    search(layers, volume, 0, 100000, 100000)
    return best[0] if best[0] < INFINITE else 0


def brute(volume, layers):
    best = [INFINITE]

    def search(remaining, volume_left, area, max_radius, max_height):
        if remaining == 0:
            if volume_left == 0 and area < best[0]:
                best[0] = area
            return
        for radius in range(min(max_radius - 1, math.isqrt(volume_left)), 0, -1):
            base_area = radius * radius if remaining == layers else 0
            for height in range(min(max_height - 1, volume_left // (radius * radius)), 0, -1):
                search(remaining - 1, volume_left - radius * radius * height,
                       area + base_area + 2 * radius * height, radius, height)

    search(layers, volume, 0, 100000, 100000)
    return best[0] if best[0] < INFINITE else 0


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        cases.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return cases


def oracle(text):
    return "\n".join(str(solve(volume, layers)) for volume, layers in parse(text)) + "\n"


assert oracle(SAMPLE) == "68\n"

for trial in range(60):
    generator = random.Random(300 + trial)
    layers = generator.randint(1, 3)
    volume = generator.randint(MIN_VOLUME[layers], 80)
    assert solve(volume, layers) == brute(volume, layers), (volume, layers)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{volume}\n{layers}\n" for volume, layers in cases)


def random_case(generator):
    layers = generator.randint(1, 10)
    volume = generator.randint(MIN_VOLUME[layers], 10000)
    return volume, layers


def random_block(generator, count):
    return document([random_case(generator) for _ in range(3)])


generator = random.Random(20261210)
MAX_CASES = [(10000, 10), (9999, 9), (10000, 1), (3025, 10), (9998, 10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [(generator.randint(MIN_VOLUME[index % 10 + 1], 10000), index % 10 + 1)
              for index in range(200)]
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CAKE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(5, 1)]),
    document([(9, 2)]),
    document([(10, 1), (10, 2)]),
    document([(36, 3)]),
])
suite.add_many("03_boundary", [
    document([(10000, 10)]),
    document([(3025, 10)]),
    document([(10000, 1)]),
    document([(2, 1)]),
    document([(3026, 10)]),
])
suite.add_many("04_structured", [
    document([(index * index, 1) for index in range(1, 21)]),
    document([(index ** 3, index) for index in range(1, 5)]),
    document([(400, 2), (400, 3), (400, 4)]),
])
suite.add_many("05_adversarial", [
    document([(3025, 10), (3026, 10), (3027, 10), (3030, 10), (3040, 10)]),
    document([(10000, 10), (10000, 9), (10000, 8)]),
    document([(9999, 10), (9998, 10), (9997, 10)]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(volume, layers) for layers in (1, 2, 3)
             for volume in range(MIN_VOLUME[layers], 61)]
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_hundred_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n\n100\n\n2\n",
    " 1 \n 100 \n 2 \n",
    "1\r\n100\r\n2\r\n",
])
suite.add_many("11_state", [
    document([(100, 2), (100, 2)]),
    document([(100, 2), (1000, 3), (100, 2)]),
    document([(3025, 10), (10, 2)]),
])
suite.add("12_numeric", "overflow_free_max",
          document([(10000, 10), (9999, 10), (10000, 9)]))
suite.add("13_long_run", "twenty_max_cases", document(MAX_CASES * 20))
suite.add("14_extreme", "combined_maxima",
          document([(10000, 10), (3025, 10), (10000, 1), (9999, 9), (10000, 10)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n100\t2\n")
suite.add("16_recursion", "deepest_legal_layers", document([(10000, 10), (9998, 10)]))
suite.skip("17_memory", "the search keeps only ten layers of scalars on the stack")
suite.skip("18_precision", "all lengths are integers and the area is an exact integer sum")
suite.skip("19_collision", "there is no hashing, only a branch-and-bound recursion")
suite.skip("20_heuristic_trap",
           "the search is exhaustive branch and bound, so no greedy choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
