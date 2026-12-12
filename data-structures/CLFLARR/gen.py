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

SAMPLE = ("4 3\n1 3 2\n2 4 6\n2 3 7\n")
SAMPLE_TWO = ("10 5\n3 9 13\n1 4 9\n2 10 14\n2 7 10\n6 9 44\n")


def brute_colors(size, queries):
    colors = [0] * (size + 1)
    for left, right, color in queries:
        for position in range(left, right + 1):
            colors[position] = color
    return colors[1:]


def oracle_colors(size, queries):
    width = 1
    while width < size:
        width *= 2
    tag = [-1] * (2 * width)

    def push(node):
        if tag[node] != -1:
            tag[2 * node] = tag[node]
            tag[2 * node + 1] = tag[node]
            tag[node] = -1

    def update(node, left, right, query_left, query_right, color):
        if query_right < left or right < query_left:
            return
        if query_left <= left and right <= query_right:
            tag[node] = color
            return
        push(node)
        middle = (left + right) // 2
        update(2 * node, left, middle, query_left, query_right, color)
        update(2 * node + 1, middle + 1, right, query_left, query_right, color)

    for left, right, color in queries:
        update(1, 1, width, left, right, color)
    colors = []
    for index in range(1, size + 1):
        node = 1
        left = 1
        right = width
        while left < right:
            push(node)
            middle = (left + right) // 2
            if index <= middle:
                node = 2 * node
                right = middle
            else:
                node = 2 * node + 1
                left = middle + 1
        colors.append(tag[node] if tag[node] != -1 else 0)
    return colors


checker = random.Random(424242)
for _ in range(500):
    size = checker.randint(1, 8)
    count = checker.randint(1, 6)
    queries = [(checker.randint(1, size), checker.randint(1, size), checker.randint(1, 3))
               for _ in range(count)]
    queries = [(min(a, b), max(a, b), c) for a, b, c in queries]
    assert oracle_colors(size, queries) == brute_colors(size, queries), (size, queries)


def document(size, queries):
    return f"{size} {len(queries)}\n" + "".join(
        f"{left} {right} {color}\n" for left, right, color in queries)


def oracle(text):
    tokens = list(map(int, text.split()))
    size = tokens[0]
    count = tokens[1]
    queries = []
    position = 2
    for _ in range(count):
        queries.append((tokens[position], tokens[position + 1], tokens[position + 2]))
        position += 3
    return "".join(f"{color}\n" for color in oracle_colors(size, queries))


assert oracle(SAMPLE) == "2\n7\n7\n6\n"
assert oracle(SAMPLE_TWO) == "9\n10\n10\n10\n10\n44\n44\n44\n44\n14\n"

generator = random.Random(20261220)
MAX_INPUT = document(200000, [(min(a, b), max(a, b), c) for a, b, c in
                              [(generator.randint(1, 200000), generator.randint(1, 200000),
                                generator.randint(1, 1000000000)) for _ in range(200000)]])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(200000, [(index, index, 1000000000 - index)
                               for index in range(1, 200001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CLFLARR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [(1, 1, 5)]),
    document(1, [(1, 1, 1), (1, 1, 2)]),
    document(2, [(1, 2, 7)]),
    document(5, [(3, 3, 9)]),
])
suite.add_many("03_boundary", [
    document(200000, [(1, 200000, 1000000000)]),
    document(1, [(1, 1, index) for index in range(1, 51)]),
    document(200000, [(200000, 200000, 1)]),
    document(2, [(1, 2, 1), (2, 2, 2), (1, 1, 3)]),
])
suite.add_many("04_structured", [
    document(10, [(index, index + 4, index) for index in range(1, 7)]),
    document(10, [(1, 10, 1), (2, 9, 2), (3, 8, 3), (4, 7, 4), (5, 6, 5)]),
    document(10, [(index, 10, index) for index in range(1, 11)]),
    document(10, [(1, index, index) for index in range(1, 11)]),
])
suite.add_many("05_adversarial", [
    document(200000, [(index, index, index) for index in range(1, 200001)]),
    document(200000, [(index, 200000, index) for index in range(1, 200001)]),
    document(200000, [(1, index, index) for index in range(1, 200001)]),
])
def random_block(rng, count):
    size = rng.randint(1, 20)
    queries = []
    for _ in range(count):
        first = rng.randint(1, size)
        second = rng.randint(1, size)
        queries.append((min(first, second), max(first, second), rng.randint(1, 5)))
    return document(size, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    options = [(left, right, color) for left in range(1, 4) for right in range(left, 4)
               for color in (1, 2)]
    sequences = list(itertools.product(options, repeat=2))
    for index in range(0, len(sequences), 24):
        block = sequences[index:index + 24]
        yield f"g{index:03d}", document(3, [query for sequence in block for query in sequence])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "distinct_colors", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  3 \n 1 3 2 \n 2 4 6 \n 2 3 7 \n",
    "4 3\r\n1 3 2\r\n2 4 6\r\n2 3 7\r\n",
    "4\t3\n1\t3\t2\n2\t4\t6\n2\t3\t7\n",
])
suite.add_many("11_state", [
    document(3, [(1, 2, 1), (1, 2, 1)]),
    document(3, [(1, 2, 1), (2, 3, 2)]),
    document(3, [(2, 3, 2), (1, 2, 1)]),
])
suite.add_many("12_numeric", [
    document(200000, [(2, 199999, 999999999)]),
    document(200000, [(index, index, 1000000000) for index in range(1, 200001)]),
])
suite.add("13_long_run", "full_range_many", document(
    200000, [(generator.randint(1, 200000), 200000, generator.randint(1, 1000000000))
             for _ in range(200000)]))
suite.add("14_extreme", "combined_maxima", document(
    200000, [(1, 200000, 1000000000 - index) for index in range(200000)]))
suite.add("15_envelope", "no_final_newline", "4 3\n1 3 2\n2 4 6\n2 3 7", raw=True)
suite.add("15_envelope", "blank_lines", "\n4 3\n\n1 3 2\n\n2 4 6\n2 3 7\n\n")
suite.add("15_envelope", "trailing_spaces", "4 3 \n1 3 2 \n2 4 6 \n2 3 7 \n")
suite.skip("16_recursion", "the union-find walk is iterative, with no recursion at all")
suite.skip("17_memory", "the only table is the n-sized parent array, exercised by 08_max_input")
suite.skip("18_precision", "all values are integers below 10^9, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the reverse paint is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
