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

SAMPLE = "2 2\n3\n1 0\n4 0\n7 0\n4\n0 0 1\n3 0 7\n5 0 9\n8 0 1\n"
SAMPLE2 = ("2 2\n3\n-2 0\n0 1\n3 0\n8\n-3 1 1\n-3 0 1\n-3 -1 1\n"
           "-2 -1 1\n0 0 3\n0 2 1\n2 1 3\n4 0 2\n")
SAMPLE3 = ("3 3\n5\n0 0\n1 6\n2 3\n6 6\n7 2\n8\n0 1 2\n0 5 3\n"
           "0 6 1\n1 0 1\n3 2 3\n3 6 2\n6 2 4\n8 6 3\n")


def document(restaurant_count, radius, locations, solitaires):
    lines = [f"{restaurant_count} {radius}", str(len(locations))]
    lines.extend(f"{x} {y}" for x, y in locations)
    lines.append(str(len(solitaires)))
    lines.extend(f"{x} {y} {people}" for x, y, people in solitaires)
    return "\n".join(lines) + "\n"


def parse(text):
    tokens = [int(token) for token in text.split()]
    position = 0

    def take():
        nonlocal position
        value = tokens[position]
        position += 1
        return value

    restaurant_count = take()
    radius = take()
    location_count = take()
    locations = [(take(), take()) for _ in range(location_count)]
    solitaire_count = take()
    solitaires = [(take(), take(), take()) for _ in range(solitaire_count)]
    return restaurant_count, radius, locations, solitaires


def oracle(text):
    restaurant_count, radius, locations, solitaires = parse(text)
    masks = []
    for x, y in locations:
        mask = 0
        for index, (sx, sy, _) in enumerate(solitaires):
            if (x - sx) ** 2 + (y - sy) ** 2 <= radius * radius:
                mask |= 1 << index
        masks.append(mask)
    people = [entry[2] for entry in solitaires]
    location_count = len(masks)
    unions = [0] * (1 << location_count)
    for mask in range(1, 1 << location_count):
        lowest = mask & -mask
        unions[mask] = unions[mask ^ lowest] | masks[lowest.bit_length() - 1]
    sums = {}
    best = 0
    combination = (1 << restaurant_count) - 1
    limit = 1 << location_count
    while combination < limit:
        union = unions[combination]
        if union not in sums:
            sums[union] = sum(value for index, value in enumerate(people)
                              if union >> index & 1)
        if sums[union] > best:
            best = sums[union]
        lowest = combination & -combination
        following = combination + lowest
        combination = (((following ^ combination) >> 2) // lowest) | following
    return f"{best}\n"


def reference(text):
    restaurant_count, radius, locations, solitaires = parse(text)
    best = 0
    for chosen in itertools.combinations(range(len(locations)), restaurant_count):
        covered = set()
        for index in chosen:
            x, y = locations[index]
            for other, (sx, sy, _) in enumerate(solitaires):
                if (x - sx) ** 2 + (y - sy) ** 2 <= radius * radius:
                    covered.add(other)
        best = max(best, sum(solitaires[other][2] for other in covered))
    return f"{best}\n"


assert oracle(SAMPLE) == "18\n"
assert oracle(SAMPLE2) == "12\n"
assert oracle(SAMPLE3) == "17\n"

for trial in range(200):
    generator = random.Random(9100 + trial)
    restaurant_count = generator.randint(1, 3)
    location_count = generator.randint(restaurant_count, 6)
    locations = set()
    while len(locations) < location_count:
        locations.add((generator.randint(-6, 6), generator.randint(-6, 6)))
    solitaires = [(generator.randint(-6, 6), generator.randint(-6, 6),
                   generator.randint(1, 100))
                  for _ in range(generator.randint(1, 8))]
    text = document(restaurant_count, generator.randint(1, 6),
                    sorted(locations), solitaires)
    assert oracle(text) == reference(text), text


def random_document(rng):
    restaurant_count = rng.randint(1, 4)
    location_count = rng.randint(restaurant_count, 8)
    locations = set()
    while len(locations) < location_count:
        locations.add((rng.randint(-40, 40), rng.randint(-40, 40)))
    return document(
        restaurant_count,
        rng.randint(1, 80),
        sorted(locations),
        [(rng.randint(-40, 40), rng.randint(-40, 40), rng.randint(1, 100))
         for _ in range(rng.randint(1, 20))])


MAX_INPUT = document(10, 500, [(-1000, -1000 + index) for index in range(20)],
                     [(-1000, -1000, 100)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1, 500, [(0, 0)], [(0, 0, 100)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "10000\n"

LONG_RUN = document(10, 500, [(index * 50 - 500, 0) for index in range(20)],
                    [(index * 10 - 500, 0, 100) for index in range(100)])

EXTREME = document(10, 500, [(-1000 + index * 100, 1000) for index in range(20)],
                   [(1000 - index * 20, -1000, 100) for index in range(100)])

GREEDY_TRAP = document(2, 10, [(0, 0), (1, 0), (100, 0)],
                       [(0, 0, 100), (100, 0, 99)])

OVERLAP_TRAP = document(2, 10, [(0, 0), (0, 1), (1, 0)],
                        [(0, 0, 60), (1, 0, 50), (0, 1, 40)])

COUNT_TRAP = document(1, 10, [(0, 0), (100, 0)],
                      [(0, 0, 1), (1, 0, 1), (2, 0, 1), (100, 0, 100)])

suite = Suite("PIZZALOC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add("01_sample", "sample3", SAMPLE3)
suite.add_many("02_tiny", [
    document(1, 1, [(0, 0)], [(0, 0, 1)]),
    document(1, 1, [(0, 0)], [(2, 0, 1)]),
    document(1, 1, [(0, 0)], [(1, 0, 100)]),
    document(1, 1, [(0, 0)], [(-1, 0, 1)]),
])
suite.add_many("03_boundary", [
    document(1, 500, [(0, 0)], [(500, 0, 7), (501, 0, 9)]),
    document(1, 1, [(1000, 1000)], [(-1000, -1000, 100)]),
    document(10, 500, [(-1000, -1000 + index) for index in range(20)],
             [(-1000, -1000, 1)]),
])
suite.add_many("04_structured", [
    document(2, 3, [(0, 0), (1, 0), (2, 0), (3, 0)],
             [(0, 0, 5), (1, 0, 4), (2, 0, 3), (3, 0, 2), (4, 0, 1)]),
    document(2, 3, [(3, 0), (2, 0), (1, 0), (0, 0)],
             [(4, 0, 1), (3, 0, 2), (2, 0, 3), (1, 0, 4), (0, 0, 5)]),
    document(3, 2, [(-2, 0), (0, 0), (2, 0)],
             [(0, 0, 100), (2, 0, 100), (4, 0, 100)]),
])
suite.add_many("05_adversarial", [
    GREEDY_TRAP,
    OVERLAP_TRAP,
    document(10, 400, [(index * 100 - 950, 300) for index in range(20)],
             [(index * 20 - 1000, -300 + index * 11 % 700, 100)
              for index in range(100)]),
])

suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            yield (f"g{dx + 2}{dy + 2}",
                   document(1, 1, [(0, 0)], [(dx, 0, 3), (0, dy, 5)]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_size", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_covered", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  2 \n3\n1 0\n4 0\n7 0\n4\n0 0 1\n3 0 7\n5 0 9\n8 0 1\n",
    "2 2\r\n3\r\n-2 0\r\n0 1\r\n3 0\r\n8\r\n-3 1 1\r\n-3 0 1\r\n"
    "-3 -1 1\r\n-2 -1 1\r\n0 0 3\r\n0 2 1\r\n2 1 3\r\n4 0 2\r\n",
    "1\t2\n2\n0 0\n0 5\n2\n0 0 4\n0 4 6\n",
])
suite.skip("11_state", "a single test case per input file, with no repeated cases")
suite.add_many("12_numeric", [
    document(1, 500, [(0, 0)], [(300, 400, 7), (301, 400, 9)]),
    document(10, 500, [(index - 10, index * 7 - 70) for index in range(20)],
             [(0, 0, 100)] * 100),
    document(2, 500, [(-1000, -1000), (1000, 1000)],
             [(-1000, 1000, 100), (1000, -1000, 100)]),
])
suite.add("13_long_run", "hundred_solitaires", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline",
          document(1, 2, [(0, 0)], [(1, 0, 5), (2, 0, 6)])[:-1], raw=True)
suite.add("15_envelope", "tabs_and_zeros",
          "01\t02\n02\n00 00\n00 05\n02\n00 00 04\n00 04 06\n")
suite.skip("16_recursion", "the subset enumeration is an iterative loop")
suite.skip("17_memory", "the whole state is a few fixed arrays under one kilobyte")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer arithmetic")
suite.skip("19_collision", "no hashing is used anywhere in the solution")
suite.add("20_heuristic_trap", "count_over_people", COUNT_TRAP)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
