#!/usr/bin/env python3
import bisect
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

SAMPLE = "1\n5\n1 5 3 6 4\n"
LIMIT = 1000000


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def naive(values):
    total = 0
    for index, value in enumerate(values):
        total += sum(other for other in values[:index] if other < value)
    return total


def sorted_running(values):
    ordered = []
    prefix = [0]
    total = 0
    for value in values:
        position = bisect.bisect_left(ordered, value)
        total += prefix[position]
        ordered.insert(position, value)
        prefix.insert(position + 1, prefix[position] + value)
        for index in range(position + 2, len(prefix)):
            prefix[index] += value
    return total


def oracle(text):
    lines = []
    for values in parse(text):
        lines.append(str(naive(values) if len(values) <= 500 else
                          fenwick(values)))
    return "\n".join(lines) + "\n"


def fenwick(values):
    size = max(values) + 2 if values else 2
    tree = [0] * (size + 1)
    total = 0

    def prefix(position):
        amount = 0
        while position > 0:
            amount += tree[position]
            position -= position & -position
        return amount

    def add(position, value):
        while position <= size:
            tree[position] += value
            position += position & -position

    for value in values:
        total += prefix(value)
        add(value + 1, value)
    return total


assert oracle(SAMPLE) == "15\n"

for trial in range(120):
    generator = random.Random(6700 + trial)
    values = [generator.randint(0, 30) for _ in range(generator.randint(1, 14))]
    assert naive(values) == fenwick(values), values


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(values)}\n" + " ".join(map(str, values)) + "\n" for values in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(0, LIMIT) for _ in range(100000)] for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[LIMIT - 1] * 100000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC206", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[1, 0]]),
    document([[0, 1]]),
])
suite.add_many("03_boundary", [
    document([[LIMIT] * 100000]),
    document([[0] * 100000]),
    document([list(range(100000))]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(1000, 0, -1))]),
    document([[index % 7 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[LIMIT, 0]]),
    document([[0, LIMIT]]),
    document([[5, 5, 5, 5]]),
])


def random_block(rng, count):
    return document([[rng.randint(0, 50) for _ in range(rng.randint(1, 40))]])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for values in itertools.product((0, 1, 2), repeat=3):
        cases.append(list(values))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  5  3 \n",
    "1\r\n3\r\n1 5 3\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
])
suite.add("12_numeric", "extreme_values", document([[LIMIT, 0, LIMIT, 0]]))
suite.add("13_long_run", "many_stairs", document([[index % 1000 for index in range(50000)]]))
suite.add("14_extreme", "combined_maxima", document([[index % LIMIT for index in range(99999)] + [LIMIT]]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 5 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t5\t3\n")
suite.skip("16_recursion", "the Fenwick tree is iterative")
suite.skip("17_memory", "an array of a million 64-bit sums")
suite.skip("18_precision", "the total is below 10^17 and exact in 64 bits")
suite.skip("19_collision", "values index the tree directly")
suite.skip("20_heuristic_trap", "the exact prefix sums leave no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
