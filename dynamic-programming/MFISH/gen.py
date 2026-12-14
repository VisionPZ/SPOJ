#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

NEG = -(1 << 60)

SAMPLE = "11\n2 5 3 4 7 6 2 1 3 8 5\n2\n8 3\n3 2\n"
SAMPLE2 = "13\n3 2 4 7 2 1 3 6 1 2 6 4 1\n2\n5 7\n11 4\n"
SAMPLE3 = "11\n1 1 6 4 4 1 1 3 10 1 1\n3\n2 3\n6 4\n10 2\n"


def parse(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    fish = [int(tokens[position + offset]) for offset in range(n)]
    position += n
    m = int(tokens[position])
    position += 1
    ships = []
    for _ in range(m):
        ships.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return n, fish, ships


def document(n, fish, ships):
    text = f"{n}\n" + " ".join(map(str, fish)) + "\n" + f"{len(ships)}\n"
    for anchor, length in ships:
        text += f"{anchor} {length}\n"
    return text


def solve(text):
    n, fish, ships = parse(text)
    ships.sort()
    prefix = [0] * (n + 1)
    for index in range(1, n + 1):
        prefix[index] = prefix[index - 1] + fish[index - 1]
    starts = [0, n + 1]
    values = [0, 0]

    def split(position):
        index = bisect_left(starts, position)
        if index == len(starts) or starts[index] != position:
            starts.insert(index, position)
            values.insert(index, values[index - 1])
        return index

    def query(position):
        return values[bisect_right(starts, position) - 1]

    def assign(left, right, value):
        if left > right:
            return
        first = split(left)
        last = split(right + 1)
        del starts[first:last]
        del values[first:last]
        starts.insert(first, left)
        values.insert(first, value)

    for anchor, length in ships:
        first_end = max(anchor, length)
        last_end = min(n, anchor + length - 1)
        best = NEG
        for end in range(first_end, last_end + 1):
            previous = query(end - length)
            if previous > NEG // 2:
                best = max(best, previous + prefix[end] - prefix[end - length])
            assign(end, end, best)
        assign(0, first_end - 1, NEG)
        assign(last_end + 1, n, best)
    return query(n)


def brute(text):
    n, fish, ships = parse(text)
    prefix = [0] * (n + 1)
    for index in range(1, n + 1):
        prefix[index] = prefix[index - 1] + fish[index - 1]
    ranges = []
    for anchor, length in ships:
        low = max(1, anchor - length + 1)
        high = min(anchor, n - length + 1)
        ranges.append(range(low, high + 1))
    best = NEG
    for choice in itertools.product(*ranges):
        intervals = sorted((start, start + ship[1] - 1)
                           for start, ship in zip(choice, ships))
        if all(intervals[index][1] < intervals[index + 1][0]
               for index in range(len(intervals) - 1)):
            total = sum(prefix[end] - prefix[start - 1] for start, end in intervals)
            best = max(best, total)
    return best


def solvable(text):
    return solve(text) > NEG // 2


def oracle(text):
    return f"{solve(text)}\n"


assert oracle(SAMPLE) == "20\n"
assert oracle(SAMPLE2) == "38\n"
assert oracle(SAMPLE3) == "31\n"

for trial in range(300):
    generator = random.Random(5100 + trial)
    n = generator.randint(1, 7)
    fish = [generator.randint(1, 9) for _ in range(n)]
    lengths = []
    free = n
    while free > 0 and len(lengths) < 3 and generator.random() < 0.75:
        length = generator.randint(1, min(free, 4))
        lengths.append(length)
        free -= length
    if not lengths:
        lengths = [1]
    slots = len(lengths) + 1
    gaps = [0] * slots
    for _ in range(n - sum(lengths)):
        gaps[generator.randrange(slots)] += 1
    position = gaps[0]
    ships = []
    for index, length in enumerate(lengths):
        ships.append((generator.randint(position + 1, position + length), length))
        position += length + gaps[index + 1]
    generator.shuffle(ships)
    text = document(n, fish, ships)
    assert solve(text) == brute(text), text


def random_instance(generator):
    n = generator.randint(1, 30)
    fish = [generator.randint(1, 100) for _ in range(n)]
    lengths = []
    free = n
    while free > 0 and len(lengths) < 6 and generator.random() < 0.7:
        length = generator.randint(1, min(free, 8))
        lengths.append(length)
        free -= length
    if not lengths:
        lengths = [1]
    slots = len(lengths) + 1
    gaps = [0] * slots
    for _ in range(n - sum(lengths)):
        gaps[generator.randrange(slots)] += 1
    position = gaps[0]
    ships = []
    for index, length in enumerate(lengths):
        ships.append((generator.randint(position + 1, position + length), length))
        position += length + gaps[index + 1]
    generator.shuffle(ships)
    return document(n, fish, ships)


MAX_N = 100000
MAX_INPUT = document(MAX_N, [100] * MAX_N, [(index, 1) for index in range(1, MAX_N + 1)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document(MAX_N, [100] * MAX_N, [(50000, MAX_N)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
assert MAX_INPUT_EXPECTED == "10000000\n"
assert MAX_OUTPUT_EXPECTED == "10000000\n"

suite = Suite("MFISH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [1], [(1, 1)]),
    document(1, [100], [(1, 1)]),
    document(2, [5, 7], [(1, 1), (2, 1)]),
    document(3, [1, 2, 3], [(2, 2)]),
])
suite.add_many("03_boundary", [
    document(5, [1, 2, 3, 4, 5], [(3, 5)]),
    document(5, [1, 2, 3, 4, 5], [(1, 5)]),
    document(5, [1, 2, 3, 4, 5], [(5, 5)]),
    document(5, [9, 1, 1, 1, 9], [(1, 1), (5, 1)]),
    document(2, [100, 100], [(2, 1)]),
])
suite.add_many("04_structured", [
    SAMPLE2,
    SAMPLE3,
    document(8, [3, 1, 4, 1, 5, 9, 2, 6], [(1, 2), (4, 2), (7, 2)]),
    document(8, [3, 1, 4, 1, 5, 9, 2, 6], [(7, 2), (4, 2), (1, 2)]),
    document(8, [5, 5, 5, 5, 5, 5, 5, 5], [(2, 3), (6, 3)]),
])
suite.add_many("05_adversarial", [
    document(10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [(2, 4), (7, 4)]),
    document(10, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1], [(3, 5), (8, 3)]),
    document(9, [1, 1, 1, 100, 100, 100, 1, 1, 1], [(3, 3), (7, 3)]),
])
exhaustive = [
    document(4, [1, 2, 3, 4], [(anchor, length)])
    for anchor in range(1, 5) for length in range(1, 5)
]
exhaustive += [
    text for text in (
        document(5, [2, 1, 4, 3, 5], [(first, 2), (second, 2)])
        for first in range(1, 6) for second in range(first + 1, 6))
    if solvable(text)
]
suite.add_many("07_exhaustive", exhaustive)
suite.add("08_max_input", "all_ships_length_one", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "whole_river", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 11 \n 2 5 3 4 7 6 2 1 3 8 5 \n 2 \n 8 3 \n 3 2 \n",
    "11\n2\t5\t3\t4\t7\t6\t2\t1\t3\t8\t5\n2\n8\t3\n3\t2\n",
    "11\r\n2 5 3 4 7 6 2 1 3 8 5\r\n2\r\n8 3\r\n3 2\r\n",
])
suite.add("15_envelope", "no_final_newline",
          "11\n2 5 3 4 7 6 2 1 3 8 5\n2\n8 3\n3 2", raw=True)
suite.add_many("11_state", [
    document(9, [4, 8, 1, 2, 9, 3, 7, 5, 6], [(5, 3), (2, 2)]),
    document(9, [4, 8, 1, 2, 9, 3, 7, 5, 6], [(2, 2), (5, 3)]),
])
suite.add_many("12_numeric", [
    document(MAX_N, [100] * MAX_N, [(100000, 1)]),
    document(99999, [100] * 99999, [(50000, 99999)]),
])
suite.add("13_long_run", "two_half_river_ships",
           document(MAX_N, [index % 100 + 1 for index in range(MAX_N)],
                    [(25000, 50000), (75000, 50000)]))
suite.add("14_extreme", "two_ships_cover_all",
           document(MAX_N, [100] * MAX_N, [(25000, 50000), (75000, 50000)]))
suite.add("17_memory", "fifty_thousand_pairs",
           document(MAX_N, [100] * MAX_N,
                    [(2 * index, 2) for index in range(1, 50001)]))
suite.skip("16_recursion", "the dynamic program is iterative over the ships, with no recursion")
suite.skip("18_precision", "all arithmetic is exact integer addition on 64-bit values")
suite.skip("19_collision", "the state is keyed by field position in an ordered map, without hashing")
suite.add_many("20_heuristic_trap", [
    document(5, [1, 1, 1, 100, 100], [(3, 3), (4, 1)]),
    document(7, [2, 50, 2, 50, 2, 50, 2], [(2, 3), (5, 3)]),
])

suite.random_cases(lambda rng, count: random_instance(rng), seeds=32, per_seed=20)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
