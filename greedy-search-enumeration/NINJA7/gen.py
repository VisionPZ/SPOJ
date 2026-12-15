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

SAMPLE = "1\n3\n100 100 5\n2 2 1000\n"
MAX_VALUE = 10000000
MAX_COUNT = 100000


def formula(pairs):
    differences = sorted((a - b for a, b in pairs), reverse=True)
    total = 0
    taken = 0
    for difference in differences:
        total += difference
        if total < 0:
            break
        taken += 1
    return taken


def brute(pairs):
    best = 0
    for mask in range(1 << len(pairs)):
        size = 0
        balance = 0
        for index, (a, b) in enumerate(pairs):
            if mask >> index & 1:
                size += 1
                balance += a - b
        if balance >= 0 and size > best:
            best = size
    return best


for trial in range(300):
    generator = random.Random(7700 + trial)
    count = generator.randint(1, 10)
    pairs = [(generator.randint(0, 12), generator.randint(0, 12)) for _ in range(count)]
    assert formula(pairs) == brute(pairs), pairs


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        first = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        second = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(list(zip(first, second)))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for first, second in cases:
        text += f"{len(first)}\n" + " ".join(map(str, first)) + "\n" + " ".join(map(str, second)) + "\n"
    return text


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(3):
    MAX_CASES.append(([generator.randint(0, MAX_VALUE) for _ in range(MAX_COUNT)],
                      [generator.randint(0, MAX_VALUE) for _ in range(MAX_COUNT)]))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([MAX_VALUE], [0])] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NINJA7", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1\n0\n0\n",
    "1\n1\n0\n1\n",
    "1\n1\n1\n0\n",
    "1\n2\n0 0\n0 0\n",
    "1\n2\n0 0\n1 1\n",
])
suite.add_many("03_boundary", [
    document([([0], [MAX_VALUE])]),
    document([([MAX_VALUE], [0])]),
    document([([MAX_VALUE], [MAX_VALUE])]),
    document([([MAX_VALUE - 1], [MAX_VALUE])]),
    document([([0] * MAX_COUNT, [0] * MAX_COUNT)]),
    document([([MAX_VALUE] * 2, [0, MAX_VALUE])]),
])
suite.add_many("04_structured", [
    document([(list(range(1000)), list(range(1000, 0, -1)))]),
    document([(list(range(1000, 0, -1)), list(range(1000)))]),
    document([([7] * 1000, [7] * 1000)]),
    document([([index % 5 for index in range(1000)], [4 - index % 5 for index in range(1000)])]),
    document([([5 if index % 2 else 0 for index in range(1000)],
               [0 if index % 2 else 5 for index in range(1000)])]),
])
suite.add_many("05_adversarial", [
    document([([1] * 1000 + [0], [0] * 1000 + [1000])]),
    document([([1000] + [0] * 1000, [0] + [1] * 1000)]),
    document([([0] * 1000 + [1000], [1] * 1000 + [0])]),
    document([([3, 0, 0], [0, 2, 2])]),
])


def random_block(rng, count):
    ceiling = rng.choice([3, 10, 1000, MAX_VALUE])
    cases = []
    for _ in range(count):
        size = rng.randint(1, 60)
        cases.append(([rng.randint(0, ceiling) for _ in range(size)],
                      [rng.randint(0, ceiling) for _ in range(size)]))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for a0 in range(3):
        for a1 in range(3):
            for b0 in range(3):
                for b1 in range(3):
                    cases.append(([a0, a1], [b0, b1]))
    for index in range(0, len(cases), 10):
        block = cases[index:index + 10]
        text = document(block)
        assert oracle(text) == "".join(
            f"{brute(list(zip(first, second)))}\n" for first, second in block)
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 100 100 5 \n 2  2  1000 \n",
    "1\n\n3\n\n100 100 5\n\n2 2 1000\n\n",
    "1 3 100 100 5 2 2 1000\n",
    document([([4, 4], [1, 5]), ([5], [5])]),
])
suite.add_many("11_state", [
    document([([9, 1], [8, 0]), ([1], [2])]),
    document([([1], [2]), ([9, 1], [8, 0])]),
])
suite.add_many("12_numeric", [
    document([([MAX_VALUE] * 1000, [MAX_VALUE] * 1000)]),
    document([([0] * 1000, [MAX_VALUE] * 1000)]),
    document([([MAX_VALUE] * 1000, [0] * 1000)]),
    document([([MAX_VALUE if index % 2 else 0 for index in range(1000)],
               [0 if index % 2 else MAX_VALUE for index in range(1000)])]),
])
suite.add("13_long_run", "two_max_cases", document([
    ([MAX_VALUE] * MAX_COUNT, [MAX_VALUE - 1] * MAX_COUNT),
    ([MAX_VALUE] * MAX_COUNT, [MAX_VALUE] * MAX_COUNT),
]))
suite.add("14_extreme", "alternating_maxima", document([
    ([MAX_VALUE if index % 2 == 0 else 0 for index in range(MAX_COUNT)],
     [0 if index % 2 == 0 else MAX_VALUE for index in range(MAX_COUNT)]),
]))
suite.add("15_envelope", "no_final_newline", "1\n3\n100 100 5\n2 2 1000", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n100\t100\t5\n2\t2\t1000\n")
suite.add("15_envelope", "leading_zeros", "1\n3\n0100 0100 05\n02 002 1000\n")
suite.add("15_envelope", "trailing_spaces", "1 \n3 \n100 100 5 \n2 2 1000 \n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n100 100 5\r\n2 2 1000\r\n")
suite.add_many("20_heuristic_trap", [
    document([([100, 3, 3], [101, 1, 1])]),
    document([([0, 10, 10, 10], [5, 6, 6, 6])]),
])
suite.skip("16_recursion", "the solution only scans and sorts, with no recursion or call chain")
suite.skip("17_memory", "the only allocation is one vector of at most 100000 64-bit values")
suite.skip("18_precision", "all arithmetic is exact integer sums below 10^12 held in 64 bits")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
