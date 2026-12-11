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

SAMPLE = "5\n5 1 2 3 4\n3\n2 4 1\n4 4 4\n1 5 2\n"


def oracle(text):
    tokens = text.split()
    position = 0
    size = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(size)]
    position += size
    query_count = int(tokens[position])
    position += 1
    queries = []
    for index in range(query_count):
        left = int(tokens[position])
        right = int(tokens[position + 1])
        threshold = int(tokens[position + 2])
        position += 3
        queries.append((threshold, left, right, index))
    order = sorted(range(size), key=lambda index: -values[index])
    queries.sort(reverse=True)
    tree = [0] * (size + 1)
    answers = [0] * query_count
    pointer = 0
    for threshold, left, right, index in queries:
        while pointer < size and values[order[pointer]] > threshold:
            node = order[pointer] + 1
            while node <= size:
                tree[node] += 1
                node += node & -node
            pointer += 1
        total = 0
        node = right
        while node > 0:
            total += tree[node]
            node -= node & -node
        node = left - 1
        while node > 0:
            total -= tree[node]
            node -= node & -node
        answers[index] = total
    return "\n".join(map(str, answers)) + "\n"


def brute(values, queries):
    return [sum(1 for value in values[left - 1:right] if value > threshold)
            for left, right, threshold in queries]


def document(values, queries):
    text = f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    text += f"{len(queries)}\n"
    for left, right, threshold in queries:
        text += f"{left} {right} {threshold}\n"
    return text


for trial in range(150):
    generator = random.Random(7700 + trial)
    size = generator.randint(1, 8)
    values = [generator.randint(1, 5) for _ in range(size)]
    queries = []
    for _ in range(generator.randint(1, 8)):
        left = generator.randint(1, size)
        right = generator.randint(left, size)
        queries.append((left, right, generator.randint(0, 6)))
    text = document(values, queries)
    assert oracle(text) == "\n".join(map(str, brute(values, queries))) + "\n"

assert oracle(SAMPLE) == "2\n0\n3\n"

generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, 1000000000) for _ in range(30000)]
MAX_QUERIES = []
for _ in range(200000):
    left = generator.randint(1, 30000)
    right = generator.randint(left, 30000)
    MAX_QUERIES.append((left, right, generator.randint(1, 1000000000)))
MAX_INPUT = document(MAX_VALUES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000000] * 30000,
                      [(1, 30000, 1)] * 200000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KQUERY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([7], [(1, 1, 6)]),
    document([7], [(1, 1, 7)]),
    document([1, 2], [(1, 2, 1)]),
    document([2, 1], [(1, 2, 1)]),
])
suite.add_many("03_boundary", [
    document([1000000000] * 30000, [(1, 30000, 1)]),
    document([1] * 30000, [(1, 30000, 1000000000)]),
    document([1] * 30000, [(1, 30000, 1)]),
    document(list(range(1, 30001)), [(1, 30000, 15000)]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101)), [(1, 100, 50)]),
    document(list(range(100, 0, -1)), [(1, 100, 50)]),
    document([5] * 100, [(1, 100, 5)]),
    document([5] * 100, [(1, 100, 4)]),
    document([1, 2] * 50, [(1, 100, 1)]),
])
suite.add_many("05_adversarial", [
    document([1, 1000000000] * 15000, [(index, 30000, 500000000)
                                       for index in range(1, 6)]),
    document([1000000000] * 29999 + [1],
             [(1, 30000, 1), (1, 29999, 1), (30000, 30000, 1)]),
])


def random_block(rng, count):
    size = rng.randint(1, 30)
    values = [rng.randint(1, 20) for _ in range(size)]
    queries = []
    for _ in range(rng.randint(1, 30)):
        left = rng.randint(1, size)
        right = rng.randint(left, size)
        queries.append((left, right, rng.randint(1, 20)))
    return document(values, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(1, 4):
        for second in range(1, 4):
            values = [first, second, 2]
            queries = [(left, right, threshold)
                       for left in range(1, 4)
                       for right in range(left, 4)
                       for threshold in (1, 2, 3)]
            cases.append(document(values, queries))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_counted", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 5  1 2 3 4 \n 3 \n 2 4 1 \n 4 4 4 \n 1 5 2 \n",
    SAMPLE.replace("\n", "\r\n"),
    "2\n1 2\n2\n1 1 0\n1 2\t1\n",
])
suite.add_many("11_state", [
    document([3, 1], [(1, 2, 1), (1, 2, 1)]),
    document([3, 1], [(1, 2, 1), (2, 1, 1)]),
])
suite.add_many("12_numeric", [
    document([1, 1000000000], [(1, 2, 1), (1, 2, 1000000000)]),
    document([1000000000] * 5, [(1, 5, 999999999)]),
])
suite.add("13_long_run", "many_thresholds", document(
    list(range(1, 1001)), [(1, 1000, threshold) for threshold in range(1000)]))
suite.add("14_extreme", "half_split", document(
    [1] * 15000 + [1000000000] * 15000,
    [(1, 30000, 500000000)] * 200000))
suite.add_many("15_envelope", [
    " 1 \n 9 \n 1 \n 1 1 8 \n",
    "1\n9\n1\n1 1 8",
])
suite.skip("16_recursion", "the offline sweep is a flat loop over queries")
suite.skip("17_memory", "the fenwick tree and query vector are fixed arrays")
suite.skip("18_precision", "answers are integer counts, no arithmetic rounding")
suite.add_many("19_collision", [
    document([7] * 50 + [8] * 50, [(1, 100, 7)]),
    document([7] * 50 + [8] * 50, [(1, 100, 8)]),
])
suite.add_many("20_heuristic_trap", [
    document([5, 5, 5], [(1, 3, 5)]),
    document([6, 5, 6], [(1, 3, 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
