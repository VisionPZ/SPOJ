#!/usr/bin/env python3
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

SAMPLE = "10 3\n7 3\n8 8\n4 6\n"
BIG_CAPACITY = 20000


def parse(text):
    tokens = text.split()
    capacity, count = int(tokens[0]), int(tokens[1])
    items = [(int(tokens[2 + 2 * index]), int(tokens[3 + 2 * index])) for index in range(count)]
    return capacity, items


def oracle(text):
    capacity, items = parse(text)
    best = [0] * (capacity + 1)
    for value, weight in items:
        if weight > capacity:
            continue
        for current in range(capacity, weight - 1, -1):
            candidate = best[current - weight] + value
            if candidate > best[current]:
                best[current] = candidate
    return f"{max(best)}\n"


def brute(capacity, items):
    best = 0
    for mask in range(1 << len(items)):
        weight = sum(items[index][1] for index in range(len(items)) if (mask >> index) & 1)
        if weight <= capacity:
            value = sum(items[index][0] for index in range(len(items)) if (mask >> index) & 1)
            best = max(best, value)
    return best


assert oracle(SAMPLE) == "11\n"

for trial in range(120):
    generator = random.Random(2100 + trial)
    items = [(generator.randint(1, 20), generator.randint(1, 15))
             for _ in range(generator.randint(1, 10))]
    capacity = generator.randint(1, 40)
    text = f"{capacity} {len(items)}\n" + "".join(f"{v} {w}\n" for v, w in items)
    assert int(oracle(text)) == brute(capacity, items), (capacity, items)


def document(capacity, items):
    return f"{capacity} {len(items)}\n" + "".join(f"{v} {w}\n" for v, w in items)


generator = random.Random(20261210)
MAX_ITEMS = [(generator.randint(1, 4000000), generator.randint(1, 10 ** 7)) for _ in range(500)]
MAX_INPUT = document(BIG_CAPACITY, MAX_ITEMS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(BIG_CAPACITY, [(10 ** 6, 2)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LKS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [(1, 1)]),
    document(1, [(1, 2)]),
    document(5, [(3, 2), (4, 3)]),
    document(0, [(1, 1)]),
    document(50, [(index, 1) for index in range(1, 51)]),
    document(50, [(1, index) for index in range(1, 51)]),
])
suite.add_many("03_boundary", [
    document(BIG_CAPACITY, [(10 ** 7, 10 ** 7)] * 500),
    document(BIG_CAPACITY, [(1, 10 ** 7)] * 500),
    document(BIG_CAPACITY, [(10 ** 6, 1)] * 500),
])
suite.add_many("04_structured", [
    document(100, [(index, index) for index in range(1, 101)]),
    document(100, [(100 - index, index + 1) for index in range(100)]),
    document(1000, [(1, 1)] * 500),
])
suite.add_many("05_adversarial", [
    document(10, [(5, 10), (6, 10)]),
    document(10, [(100, 1), (1, 10)]),
    document(10000, [(index % 100 + 1, 100) for index in range(100)]),
])


def random_block(rng, count):
    items = [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(rng.randint(1, 20))]
    return document(rng.randint(1, 500), items)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for capacity in (1, 3, 5):
        for items in ([(1, 1)], [(2, 1), (3, 2)], [(1, 3), (4, 2)]):
            cases.append((capacity, items))
    for index in range(0, len(cases), 3):
        yield f"g{index:03d}", "".join(document(c, i) for c, i in cases[index:index + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_items", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_light_items", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10  3 \n 7  3 \n 8  8 \n 4  6 \n",
    "10 3\r\n7 3\r\n8 8\r\n4 6\r\n",
])
suite.add("12_numeric", "large_values", document(BIG_CAPACITY, [(10 ** 7, 1)]))
suite.add("13_long_run", "many_items", document(BIG_CAPACITY, [(index % 100 + 1, index % 50 + 1) for index in range(500)]))
suite.add("14_extreme", "combined_maxima", document(BIG_CAPACITY, [(10 ** 6, 40)] * 500))
suite.add("15_envelope", "no_final_newline", "10 1\n7 3", raw=True)
suite.add("15_envelope", "tabs", "10\t1\n7\t3\n")
suite.skip("11_state", "one knapsack per run with a fresh table")
suite.skip("16_recursion", "the knapsack table is filled iteratively")
suite.skip("17_memory", "one array of the capacity")
suite.skip("18_precision", "the answer fits a signed 32-bit integer per the statement")
suite.skip("19_collision", "capacities are indexed directly")
suite.skip("20_heuristic_trap", "the exact knapsack table leaves no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
