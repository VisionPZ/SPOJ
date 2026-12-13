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

SAMPLE = "2\n\n5 3\n1 2 2 4 5\n1 2\n1 5\n4 5\n\n3 1\n1 1 1\n1 3\n"
SAMPLE_EXPECTED = "Case 1:\n2\n4\n2\nCase 2:\n1\n"


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        size = int(tokens[position])
        query_count = int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(size)]
        position += size
        head = [-1] * (size + 1)
        next_query = [0] * query_count
        left = [0] * query_count
        for query in range(query_count):
            start = int(tokens[position])
            finish = int(tokens[position + 1])
            position += 2
            left[query] = start
            next_query[query] = head[finish]
            head[finish] = query
        answers = [0] * query_count
        tree = [0] * (size + 1)
        last = {}
        lines.append(f"Case {case_index}:")
        for end in range(1, size + 1):
            value = values[end - 1]
            previous = last.get(value, 0)
            if previous:
                node = previous
                while node <= size:
                    tree[node] -= 1
                    node += node & -node
            node = end
            while node <= size:
                tree[node] += 1
                node += node & -node
            last[value] = end
            query = head[end]
            while query != -1:
                total = 0
                node = end
                while node > 0:
                    total += tree[node]
                    node -= node & -node
                node = left[query] - 1
                while node > 0:
                    total -= tree[node]
                    node -= node & -node
                answers[query] = total
                query = next_query[query]
        lines.extend(map(str, answers))
    return "\n".join(lines) + "\n"


def brute(values, queries):
    return [len(set(values[start - 1:finish])) for start, finish in queries]


def document(cases):
    parts = [str(len(cases))]
    for values, queries in cases:
        parts.append("")
        parts.append(f"{len(values)} {len(queries)}")
        parts.append(" ".join(map(str, values)))
        parts.extend(f"{start} {finish}" for start, finish in queries)
    return "\n".join(parts) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED

for trial in range(300):
    generator = random.Random(9000 + trial)
    cases = []
    for _ in range(generator.randint(1, 3)):
        size = generator.randint(1, 8)
        values = [generator.randint(1, 5) for _ in range(size)]
        queries = []
        for _ in range(generator.randint(1, 8)):
            start = generator.randint(1, size)
            finish = generator.randint(start, size)
            queries.append((start, finish))
        cases.append((values, queries))
    text = document(cases)
    expected = "".join(
        f"Case {index}:\n" + "\n".join(map(str, brute(values, queries))) + "\n"
        for index, (values, queries) in enumerate(cases, start=1))
    assert oracle(text) == expected, text

generator = random.Random(20261213)


def max_case(rng):
    size = 100000
    values = [rng.randint(1, 100000) for _ in range(size)]
    queries = []
    for _ in range(100000):
        start = rng.randint(1, size)
        finish = rng.randint(start, size)
        queries.append((start, finish))
    return values, queries


MAX_CASES = [max_case(generator) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(list(range(1, 100001)), [(1, 100000)] * 100000) for _ in range(3)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = "".join(
    f"Case {index}:\n" + "100000\n" * 100000 for index in range(1, 4))
assert oracle(document([([1, 2, 3], [(1, 3), (1, 1), (2, 3)])])) == "Case 1:\n3\n1\n2\n"

EXTREME_CASES = []
for _ in range(3):
    values = [generator.randint(1, 1000) for _ in range(100000)]
    seen = set()
    prefix = []
    for value in values:
        seen.add(value)
        prefix.append(len(seen))
    queries = [(1, generator.randint(1, 100000)) for _ in range(100000)]
    EXTREME_CASES.append((values, queries, prefix))
EXTREME_INPUT = document([(values, queries) for values, queries, _ in EXTREME_CASES])
EXTREME_EXPECTED = "".join(
    f"Case {index}:\n" + "\n".join(str(prefix[finish - 1]) for _, finish in queries) + "\n"
    for index, (_, queries, prefix) in enumerate(EXTREME_CASES, start=1))
SMALL_VALUES = EXTREME_CASES[0][0][:1000]
SMALL_QUERIES = [(1, min(finish, 1000)) for _, finish in EXTREME_CASES[0][1][:100]]
assert oracle(document([(SMALL_VALUES, SMALL_QUERIES)])) == \
    "Case 1:\n" + "\n".join(str(len(set(SMALL_VALUES[:finish])))
                           for _, finish in SMALL_QUERIES) + "\n"

LONG_RUN_CASES = [([7] * 100000, [(1, 100000), (1, 1), (50000, 100000)]) for _ in range(5)]
LONG_RUN_INPUT = document(LONG_RUN_CASES)
LONG_RUN_EXPECTED = "".join(f"Case {index}:\n1\n1\n1\n" for index in range(1, 6))

suite = Suite("TULIPNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([7], [(1, 1)])]),
    document([([1, 1], [(1, 1), (1, 2)])]),
    document([([5, 5], [(1, 2)])]),
    document([([1, 2, 3], [(1, 1), (2, 2), (3, 3), (1, 3)])]),
])
suite.add_many("03_boundary", [
    document([([1], [(1, 1)])]),
    document([([9] * 100000, [(1, 1), (100000, 100000), (1, 100000)])]),
    document([(list(range(1, 100001)), [(1, 100000), (50000, 50000), (50000, 100000)])]),
    document([([1, 1000000000], [(1, 2), (2, 2)])]),
])
suite.add_many("04_structured", [
    document([([1, 1, 1, 2, 2, 3, 3, 3], [(1, 8), (2, 6), (4, 5), (3, 7)])]),
    document([(list(range(50, 0, -1)), [(1, 50), (10, 40), (25, 25)])]),
    document([([4] * 500, [(1, 500), (100, 400), (250, 251)])]),
    document([([1, 2] * 500, [(1, 1000), (2, 999), (500, 501)])]),
    document([([1, 1, 2, 2, 2, 3, 4, 4], [(1, 8), (2, 7), (3, 6), (1, 1)])]),
])
suite.add_many("05_adversarial", [
    document([(list(range(1, 5001)), [(start, 5000) for start in range(2500, 0, -1)])]),
    document([([index % 2 + 1 for index in range(5000)],
               [(1 + index % 2500, 5000 - index % 2500) for index in range(2500)])]),
    document([([index % 997 + 1 for index in range(3000)], [(1, 3000)] * 1000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        size = rng.randint(1, 40)
        values = [rng.randint(1, 6) for _ in range(size)]
        queries = []
        for _ in range(rng.randint(1, 40)):
            start = rng.randint(1, size)
            finish = rng.randint(start, size)
            queries.append((start, finish))
        cases.append((values, queries))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 4):
        for values in itertools.product([1, 2], repeat=size):
            queries = [(start, finish) for start in range(1, size + 1)
                       for finish in range(start, size + 1)]
            cases.append((list(values), queries))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_distinct_full_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n\n 3  2 \n 1  2  3 \n 1  2 \n 3 3 \n\n1 1\n5\n1 1\n",
    "1\r\n\r\n3 2\r\n1 2 3\r\n1 3\r\n2 2\r\n",
    "1\n3 2\n1 2 3\n1 3\n2 2\n",
    "\n\n1\n\n\n3 2\n\n1 2 3\n\n1 3\n\n2 2\n\n",
])
suite.add_many("11_state", [
    document([([1, 2], [(1, 2)]), ([1, 2], [(1, 2)])]),
    document([([1, 2], [(1, 2)]), ([2, 1], [(1, 2)])]),
    document([([5, 5, 5], [(1, 3)]), ([1, 2, 3], [(1, 3)]), ([5, 5, 5], [(1, 3)])]),
])
suite.add_many("12_numeric", [
    document([([2147483647] * 100, [(1, 100), (50, 50)])]),
    document([([1, 2147483647] * 500, [(1, 1000), (2, 999)])]),
    document([([100000] * 1000, [(1, 1000)])]),
])
suite.add("13_long_run", "five_long_arrays", LONG_RUN_INPUT, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "three_prefix_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3\n1 3", raw=True)
suite.add_many("15_envelope", [
    "1\n\n3\t1\n1\t2\t3\n1\t3\n",
    "1\n\n3 1\n001 002 003\n1 3\n",
    "1 \n\n3 1 \n1 2 3 \n1 3 \n",
])
suite.skip("16_recursion", "the Fenwick tree is walked with iterative while loops, no recursion")
suite.skip("17_memory", "the solution holds O(N + q) 32-bit arrays, about two megabytes at the maximum")
suite.skip("18_precision", "every answer is an integer count of at most 100000, no floating point")
suite.add_many("19_collision", [
    document([([1 + index % 3 for index in range(5000)], [(1, 5000)] * 100)]),
    document([([7] * 3000 + [8] * 3000, [(1, 6000), (3000, 3001), (2999, 3002)])]),
])
suite.add_many("20_heuristic_trap", [
    document([([1, 1, 2, 2, 3, 3], [(2, 3), (2, 5), (4, 6), (1, 6)])]),
    document([([1] * 500 + [2] * 500, [(500, 501), (499, 502), (1, 1000), (500, 500)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
