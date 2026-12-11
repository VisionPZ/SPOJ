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

SAMPLE = "1\n3 4 4\n1 4\n2 3\n3 2\n3 1\n"
EAST = 1000
WEST = 1000


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(count):
        east_cities = int(tokens[position])
        west_cities = int(tokens[position + 1])
        roads = int(tokens[position + 2])
        position += 3
        pairs = []
        for _ in range(roads):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((east_cities, west_cities, pairs))
    return cases


def naive(pairs):
    total = 0
    for index, (east, west) in enumerate(pairs):
        for other_east, other_west in pairs[:index]:
            if (east < other_east and west > other_west) or (
                    east > other_east and west < other_west):
                total += 1
    return total


def fenwick(pairs, west_cities):
    tree = [0] * (west_cities + 1)
    total = 0
    for index, (_, west) in enumerate(sorted(pairs)):
        not_greater = 0
        cursor = west
        while cursor > 0:
            not_greater += tree[cursor]
            cursor -= cursor & -cursor
        total += index - not_greater
        cursor = west
        while cursor <= west_cities:
            tree[cursor] += 1
            cursor += cursor & -cursor
    return total


def oracle(text):
    lines = []
    for case_index, (_, west_cities, pairs) in enumerate(parse(text), 1):
        value = naive(pairs) if len(pairs) <= 400 else fenwick(pairs, west_cities)
        lines.append(f"Test case {case_index}: {value}")
    return "\n".join(lines) + "\n"


def document(cases):
    lines = [str(len(cases))]
    for east_cities, west_cities, pairs in cases:
        lines.append(f"{east_cities} {west_cities} {len(pairs)}")
        lines.extend(f"{east} {west}" for east, west in pairs)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Test case 1: 5\n"

for trial in range(300):
    generator = random.Random(9000 + trial)
    east_cities = generator.randint(1, 6)
    west_cities = generator.randint(1, 6)
    pairs = [(generator.randint(1, east_cities), generator.randint(1, west_cities))
             for _ in range(generator.randint(0, 14))]
    assert naive(pairs) == fenwick(pairs, west_cities), (
        east_cities, west_cities, pairs)

generator = random.Random(20261211)
MAX_CASES = []
for _ in range(2):
    pairs = [(generator.randint(1, EAST), generator.randint(1, WEST))
             for _ in range(500000)]
    MAX_CASES.append((EAST, WEST, pairs))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(3, 3, [(1, 3), (2, 2), (3, 1)])] * 300)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MSE06H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, [])]),
    document([(1, 1, [(1, 1)])]),
    document([(2, 1, [(1, 1), (2, 1)])]),
    document([(1, 2, [(1, 1), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(EAST, WEST, [(1, 1), (1, WEST), (EAST, 1), (EAST, WEST)])]),
    document([(1, WEST, [(1, west) for west in (1, WEST)])]),
    document([(EAST, 1, [(east, 1) for east in (1, EAST)])]),
])
suite.add_many("04_structured", [
    document([(EAST, WEST, [(index, index) for index in range(1, WEST + 1)])]),
    document([(EAST, WEST, [(index, WEST + 1 - index) for index in range(1, WEST + 1)])]),
    document([(EAST, WEST, [(index, (index * 7) % WEST + 1) for index in range(1, EAST + 1)])]),
])
suite.add_many("05_adversarial", [
    document([(EAST, WEST, [(index, WEST) for index in range(1, EAST + 1)])]),
    document([(EAST, WEST, [(EAST, WEST), (EAST, WEST), (1, 1), (1, 1)])]),
    document([(EAST, WEST, [(index, WEST if index % 2 else 1) for index in range(1, EAST + 1)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        east_cities = rng.randint(1, 9)
        west_cities = rng.randint(1, 9)
        pairs = [(rng.randint(1, east_cities), rng.randint(1, west_cities))
                 for _ in range(rng.randint(0, count))]
        cases.append((east_cities, west_cities, pairs))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    roads = [(east, west) for east in (1, 2) for west in (1, 2)]
    cases = []
    for length in range(3):
        for sequence in itertools.product(roads, repeat=length):
            cases.append((2, 2, list(sequence)))
    for start in range(0, len(cases), 7):
        yield f"g{start:03d}", document(cases[start:start + 7])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  4  4 \n 1  4 \n 2 3\n3 2\n3 1 \n",
    "1\r\n3\r\n4\r\n4\r\n1 4\r\n2 3\r\n3 2\r\n3 1\r\n",
    "1\n3\t4\t4\n1\t4\n2\t3\n3\t2\n3\t1\n",
    "01\n0003 04 04\n01 04\n2 03\n03 2\n3 01\n",
])
suite.add_many("11_state", [
    document([(EAST, WEST, [(1, WEST), (2, WEST - 1)])] * 2),
    document([(3, 3, [(1, 3), (2, 2), (3, 1)]), (3, 3, [(3, 1), (2, 2), (1, 3)])]),
])
left = [(east, west) for east in range(1, 257) for west in range(745, 1001)]
right = [(east, west) for east in range(745, 1001) for west in range(1, 257)]
suite.add("12_numeric", "wide_answer", document([(EAST, WEST, left + right)]))


def long_run():
    rng = random.Random(1313)
    cases = []
    for _ in range(10):
        pairs = [(rng.randint(1, EAST), rng.randint(1, WEST)) for _ in range(10000)]
        cases.append((EAST, WEST, pairs))
    return document(cases)


suite.add("13_long_run", "ten_cases", long_run())
suite.add("14_extreme", "combined_maxima", document([
    (EAST, WEST, [((index * 31) % EAST + 1, (index * 17) % WEST + 1)
                  for index in range(500000)])]))
suite.add("15_envelope", "no_final_newline", "1\n3 4 4\n1 4\n2 3\n3 2\n3 1", raw=True)
suite.add("15_envelope", "tabs", "1\n3 4 4\n1\t4\n2\t3\n3\t2\n3\t1\n")
suite.skip("16_recursion", "the Fenwick tree is iterative and never recurses")
suite.add("17_memory", "largest_allocation", document([
    (EAST, WEST, [((index * 13) % EAST + 1, (index * 29) % WEST + 1)
                  for index in range(500000)])]))
suite.add("18_precision", "above_thirty_two_bits", document([
    (EAST, WEST, [(index // 500 + 1, WEST - index % 500) for index in range(100000)])]))
suite.add("19_collision", "clustered_west", document([
    (EAST, WEST, [((index * 7) % EAST + 1, index % 3 + 1) for index in range(1000)])]))
suite.add("20_heuristic_trap", "equal_east_descending",
          document([(EAST, WEST, [(1, WEST), (1, 1), (2, WEST), (2, 1)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
