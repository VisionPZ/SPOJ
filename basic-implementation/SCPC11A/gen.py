#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "3 50\n100\n0\n100\n"
    "3 50\n100\n100\n50\n"
    "10 10\n1\n2\n3\n4\n5\n16\n17\n18\n29\n30\n"
    "0 0\n"
)


def histogram(values, w):
    intervals = max(values) // w + 1
    counts = [0] * intervals
    for value in values:
        counts[value // w] += 1
    return counts, intervals


def ink_value(values, w):
    counts, intervals = histogram(values, w)
    peak = max(counts)
    total = 0.01
    for index, count in enumerate(counts):
        total += count / peak * (intervals - 1 - index) / (intervals - 1)
    return total


def ink(values, w):
    return f"{ink_value(values, w):.6f}"


def exact_ink(values, w):
    counts, intervals = histogram(values, w)
    peak = max(counts)
    total = Fraction(1, 100)
    for index, count in enumerate(counts):
        total += Fraction(count * (intervals - 1 - index), peak * (intervals - 1))
    return total


for trial in range(400):
    rng = random.Random(7200 + trial)
    width = rng.randint(10, 50)
    count = rng.randint(1, 30)
    values = [rng.randint(0, 100) for _ in range(count)]
    values[rng.randrange(count)] = rng.randint(width, 100)
    assert abs(ink_value(values, width) - float(exact_ink(values, width))) < 1e-9, (values, width)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while True:
        n = int(tokens[position])
        w = int(tokens[position + 1])
        position += 2
        if n == 0 and w == 0:
            break
        values = [int(token) for token in tokens[position:position + n]]
        position += n
        lines.append(ink(values, w))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.510000\n0.260000\n1.476667\n"


def document(cases):
    text = ""
    for values, w in cases:
        text += f"{len(values)} {w}\n" + "".join(f"{value}\n" for value in values)
    return text + "0 0\n"


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(500):
    values = [generator.randint(0, 100) for _ in range(100)]
    values[generator.randrange(100)] = 100
    MAX_CASES.append((values, 10))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

BALANCED = [10 * index for index in range(11) for _ in range(9)]
MAX_OUTPUT = document([(BALANCED, 10)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SCPC11A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([10], 10)]),
    document([([50, 50], 50)]),
    document([([0, 10], 10)]),
    document([([10, 10], 10)]),
])
suite.add_many("03_boundary", [
    document([([100], 10)]),
    document([([0] * 99 + [100], 10)]),
    document([([100], 50)]),
    document([([50], 50)]),
    document([([0, 100], 50)]),
])
suite.add_many("04_structured", [
    document([(list(range(100)), 10)]),
    document([(list(range(100, 0, -1)), 10)]),
    document([([42] * 100, 10)]),
    document([([0, 100] * 50, 10)]),
    document([([10, 20] * 50, 10)]),
])
suite.add_many("05_adversarial", [
    document([([0] * 99 + [10], 10)]),
    document([([100] * 99 + [0], 10)]),
    document([([0] * 99 + [50], 50)]),
    document([([100] * 50 + [0] * 50, 10)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        width = rng.randint(10, 50)
        length = rng.randint(1, 100)
        values = [rng.randint(0, 100) for _ in range(length)]
        values[rng.randrange(length)] = rng.randint(width, 100)
        cases.append((values, width))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(4):
        for second in range(4):
            values = [first * 10, second * 10]
            if max(values) >= 10:
                cases.append((values, 10))
    for first in range(3):
        for second in range(3):
            values = [first * 50, second * 50]
            if max(values) >= 50:
                cases.append((values, 50))
    cases += [([first * 10, second * 10, third * 10], 10)
              for first in range(3) for second in range(3) for third in range(3)
              if max(first, second, third) >= 1]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_datasets", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "balanced_bars", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10 \n 15 \n 0  0 \n",
    "1\r\n10\r\n15\r\n0 0\r\n",
    "01 010\n015\n0 0\n",
])
suite.add_many("11_state", [
    document([([10, 20], 10), ([10, 20], 10)]),
    document([([5, 15], 10), ([15, 5], 10)]),
    document([([30, 40], 10), ([10, 20], 10)]),
])
suite.add("12_numeric", "all_hundred", document([([100] * 100, 10)]))
suite.add("13_long_run", "hundred_max_datasets", document([([100] * 100, 10)] * 100))
suite.add("14_extreme", "fifty_spread_datasets", document([(list(range(100)), 50)] * 50))
suite.add("15_envelope", "no_final_newline", "1 10\n15\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n15\n0\t0\n")
suite.add("18_precision", "half_at_sixth_decimal", document([([0] * 64 + [10, 25], 10)]))
suite.add("18_precision", "even_denominator", document([([0] * 8 + [10, 20], 10)]))
suite.skip("16_recursion", "the scan loop is iterative, with no recursion anywhere")
suite.skip("17_memory", "counts hold at most 12 integers, far below any memory limit")
suite.skip("19_collision", "no hash table or hashing is used anywhere in the solution")
suite.skip("20_heuristic_trap", "the ink total is a closed-form sum, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
