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
from spoj_hardcases import Suite, digest

SAMPLE = "5 3\n1 2\n2 3\n5 4\n"


def document(survivors, pairs):
    text = f"{survivors} {len(pairs)}\n"
    for first, second in pairs:
        text += f"{first} {second}\n"
    return text


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    survivors = int(tokens[position])
    position += 1
    queries = int(tokens[position])
    position += 1
    parent = list(range(survivors + 1))
    size = [1] * (survivors + 1)
    freq = [0] * (survivors + 2)
    for index in range(1, survivors + 1):
        freq[1] += 1
    low = 1
    high = 1
    lines = []

    def find(node):
        root = node
        while parent[root] != root:
            root = parent[root]
        while parent[node] != root:
            parent[node], node = root, parent[node]
        return root

    for _ in range(queries):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            first_size = size[first_root]
            second_size = size[second_root]
            freq[first_size] -= 1
            freq[second_size] -= 1
            freq[first_size + second_size] += 1
            if first_size < second_size:
                first_root, second_root = second_root, first_root
            parent[second_root] = first_root
            size[first_root] = first_size + second_size
            if first_size + second_size > high:
                high = first_size + second_size
        while freq[low] == 0:
            low += 1
        while freq[high] == 0:
            high -= 1
        lines.append(str(high - low))
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    survivors = int(tokens[position])
    position += 1
    queries = int(tokens[position])
    position += 1
    owner = list(range(survivors + 1))
    groups = {index: 1 for index in range(1, survivors + 1)}
    lines = []
    for _ in range(queries):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        left = owner[first]
        right = owner[second]
        if left != right:
            groups[left] += groups[right]
            del groups[right]
            for member in range(1, survivors + 1):
                if owner[member] == right:
                    owner[member] = left
        values = list(groups.values())
        lines.append(str(max(values) - min(values)))
    return "\n".join(lines) + "\n"


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 9)
    query_count = generator.randint(1, 15)
    pairs = [(generator.randint(1, count), generator.randint(1, count))
             for _ in range(query_count)]
    sample_text = document(count, pairs)
    assert oracle(sample_text) == brute(sample_text), sample_text


assert oracle(SAMPLE) == "1\n2\n1\n"

MAX_INPUT = document(100000, [(100000, 100000)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_PAIRS = [(1, value) for value in range(2, 10001)]
MAX_OUTPUT_PAIRS.append((1, 10001))
MAX_OUTPUT_PAIRS.extend((1, value) for value in range(10002, 10002 + 89998))
MAX_OUTPUT_PAIRS.extend([(1, 2)] * 2)
MAX_OUTPUT = document(100000, MAX_OUTPUT_PAIRS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LOSTNSURVIVED", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(1, [(1, 1)]),
    document(2, [(1, 2)]),
    document(2, [(1, 1), (2, 2), (1, 2)]),
    document(3, [(1, 2), (1, 1)]),
])

suite.add_many("03_boundary", [
    document(1, [(1, 1)] * 100000),
    document(100000, [(1, 100000)]),
    document(100000, [(99999, 100000)]),
])

suite.add_many("04_structured", [
    document(1000, [(index, index + 1) for index in range(1, 1000)]),
    document(1000, [(index + 1, index) for index in range(1, 1000)]),
    document(7, [(3, 3)] * 20),
    document(10, [(1, 2), (2, 1), (1, 2), (2, 1)]),
    document(16, [(index, 16 - index + 1) for index in range(1, 8)]),
])

suite.add_many("05_adversarial", [
    document(100000, [(2 * index + 1, 2 * index + 2) for index in range(50000)] +
             [(4 * index + 1, 4 * index + 3) for index in range(25000)]),
    document(64, [(1, 64), (2, 63), (3, 62), (4, 61), (1, 2), (3, 4), (1, 3), (1, 1)]),
    document(10, [(index, index) for index in range(1, 11)]),
    document(99999, [(1, 99999), (1, 99998), (1, 99997)]),
])


random_seen = set()


def random_block(rng, count):
    while True:
        survivors = rng.choice([2, 3, 5, 10, 100, 1000, 100000])
        query_count = rng.randint(1, count)
        pairs = [(rng.randint(1, survivors), rng.randint(1, survivors))
                 for _ in range(query_count)]
        text = document(survivors, pairs)
        key = digest(text)
        if key not in suite.input_hashes and key not in random_seen:
            random_seen.add(key)
            return text


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    small = [(first, second) for first in range(1, 3) for second in range(1, 3)]
    for first in small:
        for second in small:
            cases.append(document(2, [first, second]))
    for first in range(1, 4):
        for second in range(1, 4):
            cases.append(document(3, [(first, second)]))
    for index, text in enumerate(cases):
        if digest(text) in suite.input_hashes:
            continue
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 3 \n 1  2 \n 2  3 \n 5  4 \n",
    "5\t3\n1\t2\n2\t3\n5\t4\n",
    "5 3\r\n1 2\r\n2 3\r\n5 4\r\n",
])
suite.add_many("11_state", [
    document(5, [(1, 2), (1, 2), (2, 1), (2, 1)]),
    document(5, [(1, 1), (2, 2), (3, 3)]),
    document(3, [(1, 2), (2, 3), (3, 1), (1, 3)]),
])
suite.add_many("12_numeric", [
    document(100000, [(1, 100000), (100000, 1)]),
    document(100000, [(100000, 100000)]),
    document(100000, [(99999, 100000), (1, 99999)]),
])
suite.add("13_long_run", "chain_forward",
          document(100000, [(index, index + 1) for index in range(1, 100000)]))
suite.add("14_extreme", "crossed_maxima",
          document(100000, [(index + 1, 100000 - index) for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "5 3\n1 2\n2 3\n5 4", raw=True)
suite.add("15_envelope", "crlf", "9 4\r\n1 2\r\n3 4\r\n5 6\r\n7 8\r\n")
suite.add("15_envelope", "leading_zeros", "00005 0003\n0001 0002\n0002 0003\n0005 0004\n")
suite.add("16_recursion", "chain_reverse",
          document(100000, [(index + 1, index) for index in range(1, 100000)]))
suite.add("17_memory", "largest_allocation",
          document(100000, [(index, index + 1) for index in range(1, 100000)] + [(1, 100000)]))
suite.skip("18_precision",
           "group sizes are exact integers at most 100000, so no rounding ever occurs")
suite.add("19_collision", "equal_sizes",
          document(100000, [(2 * index + 1, 2 * index + 2) for index in range(50000)] +
                   [(2 * index + 1, 2 * index + 3) for index in range(0, 50000, 2)] +
                   [(1, 1)]))
suite.skip("20_heuristic_trap",
           "every union is forced by the query, so the algorithm makes no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
