#!/usr/bin/env python3
import itertools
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

SAMPLE = "2\n3\n2 3\n6 8\n3 5\n3\n4 5\n5 8\n3 10\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        rings = [(int(tokens[position + 2 * index]), int(tokens[position + 2 * index + 1]))
                 for index in range(count)]
        position += 2 * count
        cases.append(rings)
    return cases


def by_scan(rings):
    for index in range(len(rings)):
        if all(other == index or rings[other][1] < rings[index][0]
               for other in range(len(rings))):
            return index + 1
    return -1


def by_maximum(rings):
    largest = max(inner for inner, _ in rings)
    candidates = [index for index, (inner, _) in enumerate(rings) if inner == largest]
    if len(candidates) != 1:
        return -1
    if any(outer >= largest for index, (_, outer) in enumerate(rings)
           if index != candidates[0]):
        return -1
    return candidates[0] + 1


def oracle(text):
    return "\n".join(str(by_scan(rings) if len(rings) <= 40 else by_maximum(rings))
                     for rings in parse(text)) + "\n"


assert oracle(SAMPLE) == "2\n-1\n"

for trial in range(150):
    generator = random.Random(3100 + trial)
    count = generator.randint(2, 8)
    rings = []
    while len(rings) < count:
        inner = generator.randint(1, 20)
        outer = generator.randint(inner + 1, 25)
        rings.append((inner, outer))
    assert by_scan(rings) == by_maximum(rings), rings


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(rings)}\n" + "".join(f"{inner} {outer}\n" for inner, outer in rings)
        for rings in cases)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(20):
    rings = []
    for _ in range(1000):
        inner = generator.randint(1, 10 ** 7 - 1)
        rings.append((inner, generator.randint(inner + 1, 10 ** 7)))
    MAX_CASES.append(rings)
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(index + 1, index + 2) for index in range(999)]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BWIDOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 2), (3, 4)]]),
    document([[(3, 4), (1, 2)]]),
    document([[(1, 2), (1, 3)]]),
    document([[(1, 5), (2, 3)]]),
])
suite.add_many("03_boundary", [
    document([[(index + 1, 10 ** 7 - index) for index in range(1000)]]),
    document([[(10 ** 7 - index - 1, 10 ** 7 - index) for index in range(1000)]]),
    document([[(index + 1, index + 2) for index in range(999)] + [(1000, 1001)]]),
])
suite.add_many("04_structured", [
    document([[(index + 1, index + 2) for index in range(100)]]),
    document([[(100 - index, 200 - index) for index in range(100)]]),
    document([[(1, 2)] * 100]),
])
suite.add_many("05_adversarial", [
    document([[(5, 6), (5, 7)]]),
    document([[(5, 6), (7, 8)]]),
    document([[(1, 100), (99, 101)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(3):
        rings = []
        for _ in range(rng.randint(2, 15)):
            inner = rng.randint(1, 30)
            rings.append((inner, rng.randint(inner + 1, 35)))
        cases.append(rings)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = [(1, 2), (2, 3), (3, 4)]
    cases = []
    for chosen in itertools.product(pool, repeat=2):
        cases.append(list(chosen))
    for chosen in itertools.product(pool, repeat=3):
        cases.append(list(chosen))
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "chain_rings", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 1  2 \n 3  4 \n",
    "1\r\n2\r\n1 2\r\n3 4\r\n",
])
suite.add_many("11_state", [
    document([[(7, 8), (5, 6), (9, 10)]]),
    document([[(7, 8), (5, 6)]]),
])
suite.add("12_numeric", "maximum_radius", document([[(1, 10 ** 7), (2, 10 ** 7 - 1)]]))
suite.add("13_long_run", "many_rings", document([[(index + 11, index + 12) for index in range(1000)]]))
suite.add("14_extreme", "combined_maxima",
          document([[(10 ** 7 - index, 10 ** 7 - index + 1) if index else (10 ** 7 - 1, 10 ** 7)
                     for index in range(1000)]]))
suite.add("15_envelope", "no_final_newline", "1\n2\n1 2\n3 4", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n1\t2\n3\t4\n")
suite.skip("16_recursion", "a single linear scan")
suite.skip("17_memory", "two arrays of a thousand radii")
suite.skip("18_precision", "radii below 10^7 are exact in 32-bit integers")
suite.skip("19_collision", "rings are indexed directly by number")
suite.skip("20_heuristic_trap", "the unique-maximum argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
