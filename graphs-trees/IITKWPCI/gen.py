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

SAMPLE = """2
3 1
3 2 1
2 3
4 2
2 4 3 1
1 3
3 4
"""


def solve_case(values, pairs):
    count = len(values)
    parent = list(range(count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for first, second in pairs:
        firstRoot = find(first - 1)
        secondRoot = find(second - 1)
        if firstRoot != secondRoot:
            parent[firstRoot] = secondRoot
    groups = {}
    for index in range(count):
        groups.setdefault(find(index), []).append(index)
    answer = [0] * count
    for positions in groups.values():
        ordered = sorted(values[position] for position in positions)
        for position, value in zip(sorted(positions), ordered):
            answer[position] = value
    return answer


def brute_case(values, pairs):
    start = tuple(values)
    seen = {start}
    pending = [start]
    best = start
    while pending:
        state = pending.pop()
        if state < best:
            best = state
        for first, second in pairs:
            following = list(state)
            following[first - 1], following[second - 1] = following[second - 1], following[first - 1]
            following = tuple(following)
            if following not in seen:
                seen.add(following)
                pending.append(following)
    return list(best)


for trial in range(150):
    generator = random.Random(4300 + trial)
    count = generator.randint(1, 5)
    values = [generator.randint(1, 4) for _ in range(count)]
    all_pairs = [(i, j) for i in range(1, count + 1) for j in range(i + 1, count + 1)]
    pairs = [pair for pair in all_pairs if generator.random() < 0.5]
    assert solve_case(values, pairs) == brute_case(values, pairs), (values, pairs)


def oracle(text):
    tokens = text.split()
    position = 0
    caseTotal = int(tokens[position])
    position += 1
    lines = []
    for _ in range(caseTotal):
        count = int(tokens[position])
        pairCount = int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        pairs = []
        for _ in range(pairCount):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        lines.append(" ".join(str(value) for value in solve_case(values, pairs)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 1 2\n1 4 2 3\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for values, pairs in cases:
        parts.append(f"{len(values)} {len(pairs)}\n")
        parts.append(" ".join(str(value) for value in values) + "\n")
        for first, second in pairs:
            parts.append(f"{first} {second}\n")
    return "".join(parts)


generator = random.Random(20261214)
MAX_INPUT_CASES = []
for _ in range(10):
    values = [generator.randint(1, 1000000) for _ in range(1000)]
    pairs = []
    for _ in range(100000):
        first = generator.randint(1, 1000)
        second = generator.randint(1, 999)
        if second >= first:
            second += 1
        pairs.append((first, second))
    MAX_INPUT_CASES.append((values, pairs))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [([1000000] * 1000, []) for _ in range(10)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], [])]),
    document([([1000000], [])]),
    document([([2, 1], [])]),
    document([([2, 1], [(1, 2)])]),
    document([([5, 5], [(1, 2)])]),
])
suite.add_many("03_boundary", [
    document([([1] * 1000, [])]),
    document([([1000000] * 1000, [(1, 1000)])]),
    document([([1, 1000000], [(1, 2)])]),
    document([([1000] * 1000, [(index, index + 1) for index in range(1, 1000)])]),
    document([([1], [])] * 10),
])
suite.add_many("04_structured", [
    document([(list(range(1, 1001)), [])]),
    document([(list(range(1000, 0, -1)), [])]),
    document([([7] * 1000, [(1, 500), (500, 1000), (2, 998)])]),
    document([([1 if index % 2 == 0 else 1000000 for index in range(1000)],
               [(index, index + 1) for index in range(1, 1000, 3)])]),
    document([([index % 7 for index in range(1000)],
               [(index, 1001 - index) for index in range(1, 501)])]),
])
suite.add_many("05_adversarial", [
    document([(list(range(1000, 0, -1)),
               [(index, 1000) for index in range(1, 1000)])]),
    document([([1000000 - index for index in range(1000)],
               [(index, index + 1) for index in range(1, 1000) if index % 2 == 1])]),
    document([([5, 4, 3, 2, 1, 0],
               [(1, 2), (3, 4), (5, 6), (1, 3), (1, 5)])]),
    document([([9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
               [(1, 6), (2, 7), (3, 8), (4, 9), (5, 10)])]),
])

def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 12)
        values = []
        for _ in range(size):
            if rng.random() < 0.4:
                values.append(rng.choice([1, 2, 3, 5, 1000000]))
            else:
                values.append(rng.randint(1, 1000000))
        pairs = [pair for pair in itertools.combinations(range(1, size + 1), 2)
                 if rng.random() < 0.35]
        cases.append((values, pairs))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    cases = []
    for count in range(1, 4):
        all_pairs = [(i, j) for i in range(1, count + 1) for j in range(i + 1, count + 1)]
        for values in itertools.product(range(1, 3), repeat=count):
            for mask in range(1 << len(all_pairs)):
                pairs = [pair for index, pair in enumerate(all_pairs) if mask >> index & 1]
                cases.append((list(values), pairs))
    fixed = [1, 2, 3, 4]
    all_pairs = [(i, j) for i in range(1, 5) for j in range(i + 1, 5)]
    for mask in range(1 << len(all_pairs)):
        pairs = [pair for index, pair in enumerate(all_pairs) if mask >> index & 1]
        cases.append((fixed, pairs))
    for start in range(0, len(cases), 10):
        yield f"g{start:04d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_seven_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3   1 \n 3  2  1 \n 2   3 \n",
    "1\n4 2\n2\t4\t3\t1\n1\t3\n3\t4\n",
    "1\n\n3 1\n\n3 2 1\n\n2 3\n\n",
    ("carriage_returns", "1\r\n3 1\r\n3 2 1\r\n2 3\r\n", ""),
])
suite.add_many("11_state", [
    document([([3, 1, 2], [(1, 2)]), ([3, 1, 2], [(1, 2)])]),
    document([([3, 1, 2], [(1, 2)]), ([3, 1, 2], [])]),
    document([([1000000] * 1000, [(1, 1000)]), ([1, 2], [(1, 2)])]),
])
suite.add_many("12_numeric", [
    document([([1000000, 999999, 1], [(1, 2), (2, 3)])]),
    document([([1000000] * 1000, [(1, 2)])]),
])
suite.add("13_long_run", "ten_identity_cases",
          document([(list(range(1000, 0, -1)), []) for _ in range(10)]))
suite.add("14_extreme", "ten_max_cycles", document([
    ([1000000] * 1000, [(index, index % 1000 + 1) for index in range(1, 1001)])
    for _ in range(10)
]))
suite.add_many("15_envelope", [
    "1\n2 1\n000007 000003\n1 2\n",
    "1\n2 1\n7 3\n1 2\t \n",
])
suite.add("15_envelope", "no_final_newline", "1\n3 1\n3 2 1\n2 3", raw=True)
suite.add("16_recursion", "chain_reversed",
          document([(list(range(1000, 0, -1)),
                     [(index, index + 1) for index in range(1, 1000)])]))
suite.skip("17_memory", "the whole state is one 1000-entry parent array plus its sizes")
suite.skip("18_precision", "all values are integers at most 10^6, so no rounding exists")
suite.skip("19_collision", "the algorithm hashes nothing; it indexes arrays and sorts values")
suite.add("20_heuristic_trap", "interleaved_cycles",
          document([([5, 6, 4, 1, 2, 3], [(1, 4), (2, 5), (3, 6)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
