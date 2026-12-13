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

LIMIT = 100000
SAMPLES = [
    ("4\n1 4\n3 7\n1 6\n2 6\n", "0\n1\n1\n2\n"),
    ("5\n1 3\n3 5\n3 9\n2 4\n3 8\n", "0\n0\n0\n3\n2\n"),
]


def fast(plants):
    size = LIMIT + 1
    bit = [0] * (size + 1)
    had = [0] * (size + 1)
    answers = []

    def add(index, value):
        while index <= size:
            bit[index] += value
            index += index & -index

    def query(index):
        total = 0
        while index > 0:
            total += bit[index]
            index -= index & -index
        return total

    for left, right in plants:
        at_left = query(left)
        at_right = query(right)
        answers.append(at_left - had[left] + at_right - had[right])
        had[left] = at_left
        had[right] = at_right
        add(left + 1, 1)
        add(right, -1)
    return answers


def brute(plants):
    segments = []
    had = {}
    answers = []
    for left, right in plants:
        total = 0
        for x in (left, right):
            cover = sum(1 for a, b in segments if a < x < b)
            total += cover - had.get(x, 0)
            had[x] = cover
        answers.append(total)
        segments.append((left, right))
    return answers


for trial in range(300):
    generator = random.Random(9150 + trial)
    plants = []
    for _ in range(generator.randint(1, 8)):
        a = generator.randint(1, 12)
        b = generator.randint(1, 12)
        if a == b:
            b = a % 12 + 1
        plants.append((min(a, b), max(a, b)))
    assert fast(plants) == brute(plants), plants


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    plants = [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index]))
              for index in range(count)]
    return "".join(f"{answer}\n" for answer in fast(plants))


for sample, expected in SAMPLES:
    assert oracle(sample) == expected, (sample, oracle(sample))


def document(plants):
    return f"{len(plants)}\n" + "".join(f"{left} {right}\n" for left, right in plants)


MAX_INPUT = document([(LIMIT - 1, LIMIT)] * LIMIT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_PLANTS = [(1, LIMIT)] * 50000
MAX_OUTPUT_PLANTS += [(x, x + 1) for x in range(2, LIMIT, 2)][:LIMIT - 50000]
MAX_OUTPUT_PLANTS += [(1, 2)]
MAX_OUTPUT = document(MAX_OUTPUT_PLANTS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CVJETICI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLES[0][0])
suite.add("01_sample", "sample2", SAMPLES[1][0])
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(5, 6)]),
])
suite.add_many("03_boundary", [
    document([(1, 2)] * 5),
    document([(1, LIMIT)] * 1000),
    document([(LIMIT - 1, LIMIT)] * 1000),
    document([(1, 2), (LIMIT - 1, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(7, 9)] * 100),
    document([(index, LIMIT) for index in range(1, 101)]),
    document([(LIMIT - index, LIMIT) for index in range(1, 101)]),
    document([(3, 8), (3, 8), (8, 12), (3, 12)] * 25),
    document([(1, LIMIT), (2, LIMIT - 1)] * 50),
])
suite.add_many("05_adversarial", [
    document([(index, LIMIT + 1 - index) for index in range(1, 50001)]),
    document([(1, LIMIT)] * 50000 + [(2, LIMIT - 1)] * 50000),
    document([(1, 10), (3, 8), (3, 8), (5, 6), (5, 6), (2, 9)]),
])


def random_block(rng, count):
    plants = []
    for _ in range(rng.randint(1, count)):
        left = rng.randint(1, LIMIT - 1)
        right = rng.randint(left + 1, LIMIT)
        plants.append((left, right))
    return document(plants)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [(a, b) for a in range(1, 6) for b in range(a + 1, 6)]
    cases = [[first, second] for first in singles for second in singles]
    for index in range(0, len(cases), 10):
        chunk = cases[index:index + 10]
        yield f"g{index:03d}", document([plant for pair in chunk for plant in pair])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "worst_bytes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_flowers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  2 \n",
    "1\r\n1 2\r\n",
    "2\n00001 00002\n00003 00004\n",
    "1\n1\t2\n",
])
suite.add_many("11_state", [
    document([(1, 10), (3, 8), (1, 10), (3, 8)]),
    document([(3, 8), (1, 10), (3, 8), (1, 10)]),
    document([(5, 6)] * 10),
])
suite.add_many("12_numeric", [
    document([(1, LIMIT)] * 100 + [(2, LIMIT - 1)] * 100),
    document([(LIMIT - 2, LIMIT - 1), (LIMIT - 1, LIMIT)] * 100),
    document([(1, LIMIT)] * 1000 + [(50000, 50001)]),
])
suite.add("13_long_run", "same_segment", document([(1, LIMIT)] * LIMIT))
suite.add("14_extreme", "alternating_edges",
          document([(1, LIMIT), (LIMIT - 1, LIMIT)] * 50000))
suite.add("15_envelope", "no_final_newline", "1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t5\n2\t7\n")
suite.add("15_envelope", "leading_zeros", "1\n00005 00009\n")
suite.add("15_envelope", "trailing_spaces", "1\n1 2   \n\n\n")
suite.skip("16_recursion", "the solution is iterative, a Fenwick loop of at most 17 steps")
suite.add("17_memory", "full_arrays", document([(2, LIMIT - 1)] * LIMIT))
suite.skip("18_precision", "all counts are exact integers below 2*10^5, with no floating point")
suite.skip("19_collision", "the Fenwick tree indexes coordinates directly and uses no hashing")
suite.add_many("20_heuristic_trap", [
    document([(1, 10), (3, 8)]),
    document([(1, 10), (3, 8), (3, 8)]),
    document([(1, 10), (3, 8), (2, 9), (4, 7)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
