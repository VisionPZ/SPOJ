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

SAMPLE = "5 3\n1 2 3 4 5\n"


def small_kth(values, rank):
    sums = []
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total += values[end]
            sums.append(total)
    sums.sort()
    return sums[rank - 1]


def fast_kth(values, rank):
    count = len(values)
    prefix = [0]
    for value in values:
        prefix.append(prefix[-1] + value)

    def at_most(limit):
        found = 0
        left = 0
        for right in range(count):
            while prefix[right + 1] - prefix[left] > limit:
                left += 1
            found += right - left + 1
        return found

    low = 0
    high = prefix[count]
    while low < high:
        middle = (low + high) // 2
        if at_most(middle) >= rank:
            high = middle
        else:
            low = middle + 1
    return low


def kth(values, rank):
    if len(values) <= 1000:
        return small_kth(values, rank)
    return fast_kth(values, rank)


for trial in range(300):
    check = random.Random(9000 + trial)
    size = check.randint(1, 7)
    sample_values = [check.randint(0, 6) for _ in range(size)]
    for sample_rank in range(1, size * (size + 1) // 2 + 1):
        assert fast_kth(sample_values, sample_rank) == small_kth(sample_values, sample_rank), sample_values


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position < len(tokens):
        size = tokens[position]
        rank = tokens[position + 1]
        position += 2
        values = tokens[position:position + size]
        position += size
        lines.append(str(kth(values, rank)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n"


def document(cases):
    text = ""
    for values, rank in cases:
        text += f"{len(values)} {rank}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_N = 50000
MAX_RANK = MAX_N * (MAX_N + 1) // 2

generator = random.Random(20261214)
MAX_INPUT = document([
    ([generator.randint(0, 10**9) for _ in range(MAX_N)], MAX_RANK),
    ([generator.randint(0, 10**9) for _ in range(MAX_N)], 1),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CASES = []
for _ in range(10000):
    first = generator.randint(0, 10**9)
    second = generator.randint(0, 10**9)
    OUTPUT_CASES.append(([first, second], generator.randint(1, 3)))
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABA12E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

zeros = [0] * MAX_N
ones = [1] * MAX_N
maxed = [10**9] * MAX_N
ascending = list(range(1, MAX_N + 1))

suite.add_many("02_tiny", [
    document([([0], 1)]),
    document([([10**9], 1)]),
    document([([0, 0], 3)]),
    document([([5, 7], 2)]),
    document([([1, 0, 2], 4)]),
    document([([0, 0, 0, 0], 10)]),
])
suite.add_many("03_boundary", [
    document([(zeros, MAX_RANK)]),
    document([(ascending, MAX_RANK)]),
    document([([0, 10**9], 3)]),
    document([([10**9, 0], 1), ([10**9, 0], 3)]),
])
suite.add_many("04_structured", [
    document([(list(range(1000)), 500500)]),
    document([(list(range(999, -1, -1)), 500500)]),
    document([([7] * 1000, 123456)]),
    document([([index % 2 for index in range(1000)], 250000)]),
    document([([index % 3 for index in range(1000)], 100000)]),
    document([([min(index, 999 - index) for index in range(1000)], 300000)]),
])
suite.add_many("05_adversarial", [
    document([(zeros[:-1] + [10**9], MAX_RANK)]),
    document([([10**9] + zeros[:-1], 2)]),
    document([([1 << (index % 30) for index in range(MAX_N)], MAX_RANK)]),
    document([([10**9, 0] * (MAX_N // 2), MAX_RANK // 2)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 60)
        values = [rng.randint(0, 10**9) for _ in range(size)]
        cases.append((values, rng.randint(1, size * (size + 1) // 2)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    entries = []
    for size in range(1, 4):
        for values in itertools.product(range(3), repeat=size):
            for rank in range(1, size * (size + 1) // 2 + 1):
                entries.append((list(values), rank))
    for index in range(0, len(entries), 8):
        yield f"g{index:03d}", document(entries[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 3 \n 1  2  3  4  5 \n",
    "5 3\n\n1 2 3 4 5\n\n",
    "2 2\n10 20\n1 1\n5\n",
    "5 3\n1   2   3   4   5\n",
])
suite.add_many("11_state", [
    document([([1, 2], 1), ([1, 2], 3), ([1, 2], 2)]),
    document([([3, 1, 2], 6), ([1], 1), ([3, 1, 2], 1)]),
    document([([0], 1), ([5] * 100, 5000), ([0], 1)]),
    document([(maxed[:1000], 500500), (ones[:1000], 1), (maxed[:1000], 1)]),
])
suite.add_many("12_numeric", [
    document([([10**9 - 1] * MAX_N, MAX_RANK)]),
    document([([10**9] * (MAX_N - 2), (MAX_N - 2) * (MAX_N - 1) // 2)]),
    document([([0, 10**9] * (MAX_N // 2), 3)]),
])
suite.add("13_long_run", "two_full_runs", document([
    (list(range(MAX_N)), MAX_RANK),
    ([generator.randint(0, 10**9) for _ in range(MAX_N)], MAX_RANK // 3),
]))
suite.add("14_extreme", "combined_maxima", document([
    (maxed, MAX_RANK),
    (maxed, 1),
]))
suite.add("15_envelope", "no_final_newline", "1 1\n0", raw=True)
suite.add("15_envelope", "tabs", "5 3\n1\t2\t3\t4\t5\n")
suite.add("15_envelope", "crlf", "5 3\r\n1 2 3 4 5\r\n")
suite.add("15_envelope", "trailing_spaces", "5 3 \n1 2 3 4 5 \n")
suite.add("15_envelope", "leading_zeros", "5 3\n0001 0002 0003 0004 0005\n")
suite.skip("16_recursion", "the two-pointer scan and the binary search are both iterative")
suite.skip("17_memory", "the largest allocation is one 50000-element array of 64-bit values")
suite.skip("18_precision", "every sum is an integer below 5*10^13 and exact in 64-bit arithmetic")
suite.skip("19_collision", "no hashing is involved; the search compares exact integer sums")
suite.skip("20_heuristic_trap", "the binary search uses the exact monotone count, with no greedy shortcut")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
