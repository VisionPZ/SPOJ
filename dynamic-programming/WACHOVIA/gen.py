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

SAMPLE = ("3\n34 5\n178 12\n30 1\n13 7\n34 8\n87 6\n900 1\n900 25\n"
          "100 10\n27 16\n131 9\n132 17\n6 5\n6 23\n56 21\n100 25\n1 25\n"
          "25 25\n100 2\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        capacity, bag_count = int(tokens[position]), int(tokens[position + 1])
        position += 2
        bags = []
        for _ in range(bag_count):
            bags.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((capacity, bags))
    return cases


def oracle(text):
    lines = []
    for capacity, bags in parse(text):
        best = [0] * (capacity + 1)
        for weight, value in bags:
            for capacity_left in range(capacity, weight - 1, -1):
                best[capacity_left] = max(best[capacity_left],
                                          best[capacity_left - weight] + value)
        lines.append(f"Hey stupid robber, you can get {best[capacity]}.")
    return "\n".join(lines) + "\n"


def brute(capacity, bags):
    best = 0
    for mask in range(1 << len(bags)):
        weight = sum(bags[index][0] for index in range(len(bags)) if (mask >> index) & 1)
        value = sum(bags[index][1] for index in range(len(bags)) if (mask >> index) & 1)
        if weight <= capacity:
            best = max(best, value)
    return best


assert oracle(SAMPLE) == ("Hey stupid robber, you can get 8.\n"
                          "Hey stupid robber, you can get 25.\n"
                          "Hey stupid robber, you can get 99.\n")

for trial in range(120):
    generator = random.Random(4100 + trial)
    count = generator.randint(1, 10)
    bags = [(generator.randint(1, 20), generator.randint(1, 10)) for _ in range(count)]
    capacity = generator.randint(1, 40)
    text = f"1\n{capacity} {count}\n" + "".join(f"{a} {b}\n" for a, b in bags)
    expected = brute(capacity, bags)
    assert int(oracle(text).split("get ")[1].rstrip(".\n")) == expected, (capacity, bags)


def document(cases):
    text = f"{len(cases)}\n"
    for capacity, bags in cases:
        text += f"{capacity} {len(bags)}\n" + "".join(f"{a} {b}\n" for a, b in bags)
    return text


def random_case(generator, limit):
    capacity = generator.randint(8, 1000)
    count = generator.randint(1, limit)
    return capacity, [(generator.randint(8, 200), generator.randint(1, 25))
                      for _ in range(count)]


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 50) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(999, [(8, 25)] * 50)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WACHOVIA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(8, [(8, 1)])]),
    document([(8, [(9, 1)])]),
    document([(1000, [(8, 1)])]),
    document([(8, [(8, 25)])]),
    document([(16, [(8, 2)])]),
    document([(24, [(8, 3)])]),
])
suite.add_many("03_boundary", [
    document([(1000, [(8, 25)] * 50)]),
    document([(8, [(200, 25)])]),
    document([(1000, [(200, 25)] * 50)]),
])
suite.add_many("04_structured", [
    document([(100, [(index % 20 + 8, index % 25 + 1) for index in range(50)])]),
    document([(1000, [(8, 1)] * 50)]),
    document([(1000, [(200, 25)] * 5)]),
])
suite.add_many("05_adversarial", [
    document([(100, [(10, 25), (10, 25), (10, 1)])]),
    document([(15, [(10, 25), (10, 25)])]),
    document([(8, [(8, 1)] * 50)]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 20) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for bags in ([(8, 1)], [(8, 1), (8, 2)], [(9, 5), (8, 1)],
                 [(10, 3), (12, 4), (8, 2)]):
        for capacity in (8, 10, 20):
            cases.append((capacity, bags))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_value", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 8  1 \n 8  5 \n",
    "1\r\n8 1\r\n8 5\r\n",
])
suite.add("12_numeric", "maximum_bag", document([(1000, [(200, 25)] * 4)]))
suite.add("13_long_run", "many_bags", document([(1000, [(8 + index % 193, index % 25 + 1) for index in range(50)])]))
suite.add("14_extreme", "combined_maxima", document([(1000, [(9, 25)] * 50)] * 2))
suite.add("15_envelope", "no_final_newline", "1\n8 1\n8 5", raw=True)
suite.add("15_envelope", "tabs", "1\n8\t1\n8\t5\n")
suite.skip("11_state", "each instance restarts the knapsack table")
suite.skip("16_recursion", "the knapsack table is filled iteratively")
suite.skip("17_memory", "one array of a thousand entries")
suite.skip("18_precision", "values are small integers summed exactly")
suite.skip("19_collision", "capacities are indexed directly")
suite.skip("20_heuristic_trap", "the knapsack dynamic program is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
