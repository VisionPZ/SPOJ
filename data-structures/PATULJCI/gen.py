#!/usr/bin/env python3
import itertools
import random
import sys
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "10 3\n1 2 1 2 1 2 3 2 3 3\n8\n1 2\n1 3\n1 4\n1 5\n2 5\n2 6\n6 9\n7 10\n"
SAMPLE_OUTPUT = "no\nyes 1\nno\nyes 1\nno\nyes 2\nno\nyes 3\n"


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    colors = int(tokens[position + 1])
    position += 2
    hats = [int(tokens[position + index]) for index in range(count)]
    position += count
    query_count = int(tokens[position])
    position += 1
    queries = []
    for _ in range(query_count):
        queries.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return hats, colors, queries


def naive_answers(hats, queries):
    lines = []
    for left, right in queries:
        counts = Counter(hats[left - 1:right])
        length = right - left + 1
        winner = -1
        for value, times in counts.items():
            if times * 2 > length:
                winner = value
                break
        lines.append(f"yes {winner}" if winner != -1 else "no")
    return lines


def position_table(hats):
    table = {}
    for index, value in enumerate(hats):
        table.setdefault(value, []).append(index)
    return table


def wavelet_index(hats):
    values = sorted(set(hats))
    rank = {value: index for index, value in enumerate(values)}
    sequence = [rank[value] for value in hats]
    depth = max(1, (len(values) - 1).bit_length())
    levels = []
    zero_totals = []
    current = sequence
    for bit in range(depth - 1, -1, -1):
        prefix = array("i", [0])
        left = []
        right = []
        zeros = 0
        for value in current:
            if (value >> bit) & 1:
                right.append(value)
            else:
                left.append(value)
                zeros += 1
            prefix.append(zeros)
        levels.append(prefix)
        zero_totals.append(len(left))
        current = left + right
    return values, depth, levels, zero_totals


def wavelet_answers(hats, queries):
    values, depth, levels, zero_totals = wavelet_index(hats)
    table = position_table(hats)
    lines = []
    for left, right in queries:
        candidate = -1
        low = left - 1
        high = right
        leaf = 0
        for level in range(depth):
            prefix = levels[level]
            zeros = prefix[high] - prefix[low]
            total = high - low
            if zeros * 2 > total:
                leaf *= 2
                low, high = prefix[low], prefix[high]
            elif (total - zeros) * 2 > total:
                leaf = leaf * 2 + 1
                low = zero_totals[level] + low - prefix[low]
                high = zero_totals[level] + high - prefix[high]
            else:
                break
        else:
            if leaf < len(values):
                candidate = values[leaf]
        if candidate != -1:
            positions = table[candidate]
            times = bisect_right(positions, right - 1) - bisect_left(positions, left - 1)
            if times * 2 <= right - left + 1:
                candidate = -1
        lines.append(f"yes {candidate}" if candidate != -1 else "no")
    return lines


NAIVE_LIMIT = 2000000


def oracle(text):
    hats, colors, queries = parse(text)
    span = sum(right - left + 1 for left, right in queries)
    if span <= NAIVE_LIMIT:
        lines = naive_answers(hats, queries)
    else:
        lines = wavelet_answers(hats, queries)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT

for trial in range(150):
    generator = random.Random(3100 + trial)
    size = generator.randint(3, 45)
    colors = generator.randint(1, 6)
    hats = [generator.randint(1, colors) for _ in range(size)]
    if generator.random() < 0.5:
        target = generator.randint(1, colors)
        for index in range(size // 2 + 1):
            hats[index] = target
        generator.shuffle(hats)
    queries = []
    for _ in range(12):
        left = generator.randint(1, size)
        right = generator.randint(left, size)
        queries.append((left, right))
    assert naive_answers(hats, queries) == wavelet_answers(hats, queries), (hats, queries)


def document(hats, queries, color_count=None):
    if color_count is None:
        color_count = max(hats) if hats else 1
    text = f"{len(hats)} {color_count}\n" + " ".join(map(str, hats)) + "\n" + f"{len(queries)}\n"
    for left, right in queries:
        text += f"{left} {right}\n"
    return text


generator = random.Random(20261213)
MAX_HATS = [generator.randint(1, 100000) for _ in range(300000)]
MAX_QUERIES = []
for _ in range(100000):
    left = generator.randint(1, 300000)
    right = generator.randint(left, 300000)
    MAX_QUERIES.append((left, right))
MAX_INPUT = document(MAX_HATS, MAX_QUERIES, 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([100000] * 300000,
                      [(index, index) for index in range(1, 100001)], 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PATULJCI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1, 1, 1], [(1, 2), (2, 3), (1, 3), (1, 1)], 1),
    document([1, 2, 3], [(1, 3), (1, 1), (2, 3), (2, 2)], 3),
    document([1, 2, 1], [(1, 3), (2, 3), (1, 2), (2, 2)], 2),
    document([2, 1, 2], [(1, 2), (2, 3), (1, 3)], 2),
    document([3, 2, 3], [(1, 3), (1, 2), (2, 3)], 3),
])
suite.add_many("03_boundary", [
    document([1] * 300000, [(1, 300000), (1, 1), (300000, 300000), (1, 2), (299999, 300000)], 1),
    document([1] * 150001 + [2] * 149999, [(1, 300000), (1, 2), (2, 300000)], 2),
    document([1] * 150000 + [2] * 150000, [(1, 300000), (1, 2), (1, 299999)], 2),
    document([1, 2, 3], [(1, 3), (1, 1), (3, 3)], 3),
])
suite.add_many("04_structured", [
    document([index % 100 + 1 for index in range(100000)],
             [(1, 100000), (1, 99999), (50000, 100000)], 100),
    document([100 - index % 100 for index in range(100000)],
             [(1, 100000), (1, 50000), (50001, 100000)], 100),
    document([1, 2] * 50000, [(1, 100000), (1, 99999), (2, 100000)], 2),
    document([7] * 100000, [(1, 100000), (12345, 67890)], 7),
    document([1] * 500 + [2] * 500 + [3] * 500,
             [(1, 1500), (501, 1500), (1, 1000)], 3),
])
suite.add_many("05_adversarial", [
    document([1, 2] * 50000, [(1, 100000), (1, 2), (1, 99998), (2, 100000)], 2),
    document([1, 2] * 50000 + [1], [(1, 100001), (1, 100000)], 2),
    document([index % 3 + 1 for index in range(99999)] + [1],
             [(1, 100000), (1, 99999), (2, 100000)], 3),
    document([1] * 100000 + [2] * 100000, [(1, 200000), (1, 100001), (100000, 200000)], 2),
    document([1] * 50000 + [2, 3, 4, 5] * 12500, [(1, 100000), (1, 50001)], 5),
])


def random_block(rng, count):
    color_count = rng.randint(1, 25)
    size = rng.randint(3, 500)
    hats = [rng.randint(1, color_count) for _ in range(size)]
    if rng.random() < 0.5:
        target = rng.randint(1, color_count)
        for index in range(size // 2 + 1):
            hats[index] = target
        rng.shuffle(hats)
    queries = []
    for _ in range(count):
        left = rng.randint(1, size)
        right = rng.randint(left, size)
        queries.append((left, right))
    return document(hats, queries, color_count)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for seed, hats in enumerate(itertools.product(range(1, 3), repeat=3)):
        queries = [(1, 3), (1, 1), (2, 3), (1, 2), (2, 2), (3, 3)]
        yield f"len3_{seed:02d}", document(list(hats), queries, 2)
    for seed, hats in enumerate(itertools.product(range(1, 3), repeat=4)):
        queries = [(1, 4), (1, 2), (3, 4), (2, 3), (1, 3), (2, 4)]
        yield f"len4_{seed:02d}", document(list(hats), queries, 2)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "every_picture_pretty", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 3 \n 1 2 1 2 1 2 3 2 3 3 \n 2 \n 1 2 \n 2 5 \n",
    "10 3\r\n1 2 1 2 1 2 3 2 3 3\r\n2\r\n1 2\r\n2 5\r\n",
    "10\t3\n1\t2\t1\t2\t1\t2\t3\t2\t3\t3\n2\n1\t2\n2\t5\n",
])
suite.add("10_format", "no_final_newline",
          "10 3\n1 2 1 2 1 2 3 2 3 3\n2\n1 2\n2 5", raw=True)
suite.add_many("11_state", [
    document([1, 2, 1, 2, 1, 2], [(1, 6)] * 6 + [(2, 5)] * 4, 2),
    document([1, 2, 3, 1, 2, 3], [(1, 6), (1, 3), (4, 6)] * 5, 3),
    document([5, 5, 1, 5], [(1, 4), (1, 4), (2, 3), (2, 3)], 5),
])
suite.add_many("12_numeric", [
    document([100000] * 300000,
             [(1, 300000), (1, 299999), (2, 300000), (150000, 150001)], 100000),
    document([99999] * 150000 + [100000] * 150000, [(1, 300000), (1, 299999)], 100000),
    document([99999] * 150001 + [100000] * 149999, [(1, 300000)], 100000),
])
suite.add("13_long_run", "same_color_max",
          document([7] * 300000,
                   [(1, 300000)] * 1000 + [(index, index + 999) for index in range(1, 1000)], 7))
suite.add("14_extreme", "combined_maxima",
          document(MAX_HATS,
                   [(1, 300000)] * 50000
                   + [(index, 300001 - index) for index in range(1, 50001)], 100000))
suite.add_many("15_envelope", [
    "3 1\n1 1 1\n1\n1 3\n",
    "3 3\n1 2 3\n2\n1 3\n2 2\n",
    "0003 0001\n0001 0001 0001\n0002\n0001 0002\n0002 0003\n",
])
suite.add("15_envelope", "no_final_newline", "3 1\n1 1 1\n2\n1 2\n2 3", raw=True)
suite.skip("16_recursion", "the segment tree and the wavelet oracle descents are both iterative")
suite.add("17_memory", "distinct_colors",
          document([index % 100000 + 1 for index in range(300000)],
                   [(1, 300000), (1, 150000), (150000, 300000), (100, 200000)], 100000))
suite.skip("18_precision", "counts are exact integers bounded by 300000, with no floating point")
suite.skip("19_collision", "colors address flat arrays directly, with no hashing anywhere")
suite.add_many("20_heuristic_trap", [
    document([1, 2, 1, 2, 1, 2], [(1, 6), (1, 5), (2, 6), (1, 4)], 2),
    document([1, 2, 3, 1, 2, 3, 1, 2], [(1, 8), (1, 7), (3, 8)], 3),
    document([1, 2, 1, 3, 1, 4, 1, 5], [(1, 8), (1, 7), (2, 8)], 5),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
