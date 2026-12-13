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

SAMPLE = "1\n3\n1 2 3\n6\n"


def has_triple(values, target):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    distinct = list(counts)
    for first_index, first in enumerate(distinct):
        for second in distinct[first_index:]:
            if first == second and counts[first] < 2:
                continue
            third = target - first - second
            if third not in counts:
                continue
            required = {}
            for value in (first, second, third):
                required[value] = required.get(value, 0) + 1
            if all(counts[value] >= need for value, need in required.items()):
                return True
    return False


def brute(values, target):
    for first in range(len(values)):
        for second in range(first + 1, len(values)):
            for third in range(second + 1, len(values)):
                if values[first] + values[second] + values[third] == target:
                    return True
    return False


for trial in range(400):
    rng = random.Random(314159 + trial)
    size = rng.randint(3, 8)
    values = [rng.randint(1, 6) for _ in range(size)]
    target = rng.randint(1, 20)
    assert has_triple(values, target) == brute(values, target), (values, target)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 1
    lines = []
    for _ in range(tokens[0]):
        size = tokens[position]
        position += 1
        values = tokens[position:position + size]
        position += size
        target = tokens[position]
        position += 1
        lines.append("YES" if has_triple(values, target) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\n"
assert oracle("1\n3\n1 2 3\n7\n") == "NO\n"
assert oracle("1\n3\n2 2 2\n6\n") == "YES\n"
assert oracle("1\n4\n5 5 5 1\n11\n") == "YES\n"


def document(cases):
    blocks = [str(len(cases))]
    for values, target in cases:
        blocks.append(str(len(values)))
        blocks.append(" ".join(str(value) for value in values))
        blocks.append(str(target))
    return "\n".join(blocks) + "\n"


generator = random.Random(20261213)
MAX_CASES = []
for _ in range(15):
    MAX_CASES.append(([generator.randint(1, 10**9) for _ in range(1000)],
                      generator.randint(3, 3 * 10**9)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([1, 1, 1], 3)] * 15)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "YES\n" * 15

suite = Suite("PIHU1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1, 1, 1], 3)]),
    document([([3, 2, 1], 6)]),
    document([([1, 2, 3], 7)]),
    document([([1, 2, 4], 7)]),
])
suite.add_many("03_boundary", [
    document([([1, 1, 2], 3)]),
    document([([10**9] * 3, 3 * 10**9)]),
    document([([10**9] * 3, 3 * 10**9 - 1)]),
    document([([1, 10**9, 10**9], 2 * 10**9 + 1)]),
    document([([1, 10**9, 10**9], 3 * 10**9)]),
    document([([1, 1, 1], 2)]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 101)), 6)]),
    document([(list(range(100, 0, -1)), 297)]),
    document([([7] * 50, 21)]),
    document([([7] * 50, 22)]),
    document([([5] * 500 + [1] * 500, 11)]),
    document([([1, 100] * 500, 102)]),
    document([([1, 100] * 500, 201)]),
    document([([1, 100] * 500, 202)]),
])
suite.add_many("05_adversarial", [
    document([([10**9] * 1000, 3 * 10**9 - 1)]),
    document([(list(range(1, 1001)), 2998)]),
    document([(list(range(1, 1001)), 2994)]),
    document([([1] * 999 + [2], 5)]),
    document([([500] * 1000, 1501)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(3, 40)
        values = [rng.randint(1, 10**9) for _ in range(size)]
        if rng.random() < 0.5:
            first, second, third = rng.sample(values, 3)
            target = first + second + third
        else:
            target = rng.randint(3, 3 * 10**9)
        cases.append((values, target))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in (1, 2, 3):
        for second in (1, 2, 3):
            for third in (1, 2, 3):
                if first <= second <= third:
                    for target in range(3, 10):
                        cases.append(([first, second, third], target))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifteen_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n 6 \n",
    "1\r\n3\r\n1 2 3\r\n6\r\n",
    "\n1\n\n3\n\n1 2 3\n\n6\n\n",
    "1\n3\n1 2 3 \n6 \n",
])
suite.add_many("11_state", [
    document([([1, 2, 3], 6), ([1, 2, 3], 6)]),
    document([([1, 2, 3], 6), ([3, 2, 1], 7)]),
    document([([2, 2, 2], 6), ([2, 2, 2], 7), ([2, 2, 2], 6)]),
])
suite.add_many("12_numeric", [
    document([([1, 2, 3], 2147483647)]),
    document([([10**9, 10**9, 147483647], 2147483647)]),
    document([([10**9, 10**9, 147483648], 2147483648)]),
    document([([10**9, 999999999, 999999998], 2999999997)]),
    document([([10**9, 10**9, 999999998], 2999999999)]),
    document([([10**9, 1, 1], 1000000002)]),
    document([([10**9] * 1000, 2999999998)]),
])
LONG_CASES = [([1] * 1000, 3 if index % 2 == 0 else 4) for index in range(15)]
suite.add("13_long_run", "max_cases_all_equal", document(LONG_CASES))
EXTREME_CASES = []
for index in range(15):
    values = [10**9 if offset % 2 == 0 else 1 for offset in range(1000)]
    target = 3 * 10**9 if index % 2 == 0 else 3 * 10**9 - 1
    EXTREME_CASES.append((values, target))
suite.add("14_extreme", "combined_maxima", document(EXTREME_CASES))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3\n6", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n7\n")
suite.add("15_envelope", "leading_zeros", "1\n3\n001 002 003\n006\n")
suite.add("15_envelope", "crlf_trailing_spaces", "1 \r\n3 \r\n1 2 3 \r\n6 \r\n")
suite.add("15_envelope", "long_zero_padded", "1\n3\n0000000000000000001 2 3\n6\n")
suite.add("15_envelope", "blank_lines", "\n\n1\n\n3\n\n1 2 3\n\n6\n\n")
suite.skip("16_recursion", "the solution scans iteratively with two pointers and never recurses")
suite.skip("17_memory", "the only allocation is a vector of at most 1000 values per case")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer addition with no floating point")
suite.skip("19_collision", "the algorithm sorts and scans with no hash container at all")
suite.add_many("20_heuristic_trap", [
    document([([2, 2, 2], 6)]),
    document([([3, 3, 4, 4], 10)]),
    document([([5, 5, 5, 1], 11)]),
    document([([1, 1, 2, 2], 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
