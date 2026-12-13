#!/usr/bin/env python3
import bisect
import itertools
import math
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

SAMPLE = "4 6\n3\n4\n1\n7\nC 2 4 4\nM 4 1\nC 2 4 4\nC 1 4 5\nM 2 10\nC 1 3 9\n"
SAMPLE_EXPECTED = "2\n3\n4\n2\n"


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    query_count = int(tokens[position + 1])
    position += 2
    values = [int(token) for token in tokens[position:position + count]]
    position += count
    operations = []
    for _ in range(query_count):
        kind = tokens[position]
        position += 1
        if kind == "M":
            operations.append(("M", int(tokens[position]) - 1, int(tokens[position + 1])))
            position += 2
        else:
            operations.append(("C", int(tokens[position]) - 1,
                               int(tokens[position + 1]) - 1, int(tokens[position + 2])))
            position += 3
    return values, operations


def brute(values, operations):
    current = values[:]
    lines = []
    for operation in operations:
        if operation[0] == "M":
            current[operation[1]] = operation[2]
        else:
            _, left, right, limit = operation
            lines.append(str(sum(1 for value in current[left:right + 1] if value <= limit)))
    return lines


def prefix_count(tree, index, limit):
    total = 0
    while index > 0:
        total += bisect.bisect_right(tree[index], limit)
        index -= index & -index
    return total


def fenwick(values, operations):
    count = len(values)
    tree = [[] for _ in range(count + 1)]
    for index in range(1, count + 1):
        position = index
        while position <= count:
            tree[position].append(values[index - 1])
            position += position & -position
    for node in tree:
        node.sort()
    current = values[:]
    lines = []
    for operation in operations:
        if operation[0] == "M":
            index, value = operation[1] + 1, operation[2]
            old = current[index - 1]
            current[index - 1] = value
            if old == value:
                continue
            position = index
            while position <= count:
                node = tree[position]
                node.pop(bisect.bisect_left(node, old))
                bisect.insort(node, value)
                position += position & -position
        else:
            _, left, right, limit = operation
            lines.append(str(prefix_count(tree, right + 1, limit) -
                             prefix_count(tree, left, limit)))
    return lines


def blocks(values, operations):
    count = len(values)
    size = max(64, int(math.sqrt(count * math.log2(max(count, 2)) / 2)))
    raw = values[:]
    sorted_blocks = [sorted(raw[block * size:(block + 1) * size])
                     for block in range((count + size - 1) // size)]
    lines = []
    for operation in operations:
        if operation[0] == "M":
            index, value = operation[1], operation[2]
            block = sorted_blocks[index // size]
            block.pop(bisect.bisect_left(block, raw[index]))
            bisect.insort(block, value)
            raw[index] = value
        else:
            _, left, right, limit = operation
            left_block = left // size
            right_block = right // size
            if left_block == right_block:
                total = sum(1 for index in range(left, right + 1) if raw[index] <= limit)
            else:
                total = sum(1 for index in range(left, (left_block + 1) * size)
                            if raw[index] <= limit)
                for block in range(left_block + 1, right_block):
                    total += bisect.bisect_right(sorted_blocks[block], limit)
                total += sum(1 for index in range(right_block * size, right + 1)
                             if raw[index] <= limit)
            lines.append(str(total))
    return lines


def oracle(text):
    values, operations = parse(text)
    queries = sum(1 for operation in operations if operation[0] == "C")
    updates = len(operations) - queries
    if queries == 0:
        return ""
    if len(values) * queries <= 4000000:
        lines = brute(values, operations)
    elif updates <= 4000:
        lines = fenwick(values, operations)
    else:
        lines = blocks(values, operations)
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(values, operations):
    lines = [f"{len(values)} {len(operations)}"]
    lines.extend(str(value) for value in values)
    for operation in operations:
        if operation[0] == "M":
            lines.append(f"M {operation[1] + 1} {operation[2]}")
        else:
            lines.append(f"C {operation[1] + 1} {operation[2] + 1} {operation[3]}")
    return "\n".join(lines) + "\n"


def random_document(rng, count, query_count):
    pool = [1, 2, 3, 10, 1000, 1000000000]
    values = [rng.choice(pool) if rng.random() < 0.5 else rng.randint(1, 1000000000)
              for _ in range(count)]
    operations = []
    for _ in range(query_count):
        if rng.random() < 0.4:
            operations.append(("M", rng.randrange(count),
                               rng.choice([1, 2, 1000000000, rng.randint(1, 1000000000)])))
        else:
            left = rng.randrange(count)
            right = rng.randrange(left, count)
            limit = rng.choice([0, 1, 2, 3, 10, 1000000000, rng.randint(0, 1000000000)])
            operations.append(("C", left, right, limit))
    return document(values, operations)


MAX_INPUT_VALUES = [1000000000] * 100000
MAX_INPUT_OPERATIONS = [("C", 99999, 99999, 1000000000) for _ in range(50000)]
MAX_INPUT = document(MAX_INPUT_VALUES, MAX_INPUT_OPERATIONS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_VALUES = [1] * 100000
MAX_OUTPUT_OPERATIONS = [("C", 0, 99999, 1000000000) for _ in range(50000)]
MAX_OUTPUT = document(MAX_OUTPUT_VALUES, MAX_OUTPUT_OPERATIONS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RACETIME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1], [("C", 0, 0, 0)]),
    document([1], [("C", 0, 0, 1000000000)]),
    document([2, 1], [("C", 0, 1, 1), ("M", 0, 1000000000), ("C", 0, 1, 1000000000)]),
    document([1000000000], [("M", 0, 1), ("C", 0, 0, 1)]),
])
suite.add_many("03_boundary", [
    document([1], [("C", 0, 0, 0), ("C", 0, 0, 1), ("M", 0, 1000000000), ("C", 0, 0, 1000000000)]),
    document([1, 1000000000], [("C", 0, 0, 1), ("C", 1, 1, 1000000000), ("C", 0, 1, 999999999)]),
    document([7] * 700 + [3] * 700, [("C", 699, 700, 3), ("C", 700, 1399, 7), ("M", 699, 3), ("C", 699, 700, 3)]),
])
suite.add_many("04_structured", [
    document(list(range(1, 65)), [("C", 0, 63, 32), ("C", 0, 63, 64), ("C", 0, 63, 0)]),
    document(list(range(64, 0, -1)), [("C", 0, 63, 32), ("M", 0, 1), ("C", 0, 63, 1)]),
    document([5] * 64, [("C", 0, 63, 4), ("C", 0, 63, 5), ("M", 31, 6), ("C", 0, 63, 5)]),
    document([index % 7 + 1 for index in range(64)], [("C", 3, 60, 4), ("C", 0, 63, 7)]),
    document([1, 1000000000] * 32, [("C", 0, 63, 999999999), ("C", 1, 62, 1)]),
])
suite.add_many("05_adversarial", [
    document([(index * 7919) % 1000000000 + 1 for index in range(100000)],
             [("M", (index * 104729) % 100000, (index * 15485863) % 1000000000 + 1)
              for index in range(50000)]),
    document([(index * 1000003) % 1000000000 + 1 for index in range(100000)],
             [("M", index * 37 % 100000, index + 1) if index % 2 == 0
              else ("C", 0, 99999, index * 1000003 % 1000000000) for index in range(5000)]),
    document([index % 3 + 1 for index in range(1400)],
             [("C", 699, 700, 2), ("C", 0, 1399, 1), ("M", 700, 1000000000), ("C", 699, 700, 2)]),
])
suite.random_cases(lambda rng, count: random_document(rng, rng.randint(1, 250), rng.randint(1, 400)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for count in (1, 2, 3):
        for values in itertools.product((1, 2), repeat=count):
            operations = [("C", 0, count - 1, 0), ("C", 0, count - 1, 2),
                          ("M", 0, 3), ("C", 0, count - 1, 3)]
            yield f"e{index:03d}", document(list(values), operations)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_shape", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_answers_100000", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  6 \n 3 \n4\n1\n7\nC  2  4  4\nM 4 1\nC 2 4  4 \nC 1 4 5\nM 2 10\nC 1 3 9\n",
    "4\t6\n3\t4\t1\t7\nC\t2\t4\t4\nM\t4\t1\nC\t2\t4\t4\nC\t1\t4\t5\nM\t2\t10\nC\t1\t3\t9\n",
    "0004 0006\r\n3\r\n4\r\n1\r\n7\r\nC 2 4 4\r\nM 4 1\r\nC 2 4 4\r\nC 1 4 5\r\nM 2 10\r\nC 1 3 9\r\n",
])
suite.add_many("11_state", [
    document([5], [("M", 0, 7), ("C", 0, 0, 7), ("M", 0, 5), ("C", 0, 0, 7), ("C", 0, 0, 5)]),
    document([5, 5], [("M", 0, 7), ("C", 0, 1, 7), ("M", 0, 5), ("C", 0, 1, 7), ("C", 1, 1, 5)]),
])
suite.add_many("12_numeric", [
    document([1000000000] * 50, [("C", 0, 49, 0), ("C", 0, 49, 1000000000), ("M", 25, 1), ("C", 25, 25, 1)]),
    document([1] * 50, [("M", 0, 1000000000), ("C", 0, 0, 999999999), ("C", 0, 49, 1)]),
])
suite.add("13_long_run", "full_range_midpoint",
          document([(index * 65537) % 1000000000 + 1 for index in range(100000)],
                   [("C", 0, 99999, 500000000) for _ in range(50000)]))
suite.add("14_extreme", "combined_maxima",
          document([1 if index % 2 == 0 else 1000000000 for index in range(100000)],
                   [("C", 0, 99999, 0) if index % 4 == 0 else
                    ("C", 0, 99999, 1000000000) if index % 4 == 1 else
                    ("M", 0 if index % 8 == 2 else 99999, 1 if index % 16 == 2 else 1000000000) if index % 40 == 2 else
                    ("C", index % 100000, 99999, 500000000) for index in range(50000)]))
suite.add("15_envelope", "no_final_newline",
          "4 6\n3\n4\n1\n7\nC 2 4 4\nM 4 1\nC 2 4 4\nC 1 4 5\nM 2 10\nC 1 3 9", raw=True)
suite.add_many("15_envelope", [
    "4 6 \n3 \n4 \n1 \n7 \nC 2 4 4 \nM 4 1 \nC 2 4 4 \nC 1 4 5 \nM 2 10 \nC 1 3 9 \n",
])
suite.skip("16_recursion", "the solution is iterative with no recursive call anywhere")
suite.skip("17_memory", "the working set is a few arrays of N integers, far below the limit")
suite.skip("18_precision", "all counts are exact integers bounded by N with no floating point")
suite.skip("19_collision", "no hashing is used; block elements are compared by value")
suite.skip("20_heuristic_trap", "the block decomposition is exact with no heuristic to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
