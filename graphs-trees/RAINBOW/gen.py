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

SAMPLE = """5 200
50 50 50 50 50
1 2
1 3
0
1 5
1 4

3 200
100 100 100
1 2
1 3
1 1

0 0
"""


def solve_case(n, capacity, weights, likes):
    parent = list(range(n))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for i, row in enumerate(likes):
        for j in row:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    groups = {}
    for i in range(n):
        root = find(i)
        weight, size = groups.get(root, (0, 0))
        groups[root] = (weight + weights[i], size + 1)
    multiplicities = {}
    for pair in groups.values():
        multiplicities[pair] = multiplicities.get(pair, 0) + 1
    batches = []
    for (weight, size), multiplicity in multiplicities.items():
        power = 1
        while multiplicity:
            chunk = min(power, multiplicity)
            batches.append((weight * chunk, size * chunk))
            multiplicity -= chunk
            power <<= 1
    best = [-1] * (capacity + 1)
    best[0] = 0
    for weight, size in batches:
        for cap in range(capacity, weight - 1, -1):
            if best[cap - weight] >= 0 and best[cap - weight] + size > best[cap]:
                best[cap] = best[cap - weight] + size
    return max(best)


def brute(n, capacity, weights, likes):
    back = [[] for _ in range(n)]
    for i, row in enumerate(likes):
        for j in row:
            back[j].append(i)
    result = 0
    for mask in range(1 << n):
        if sum(weights[i] for i in range(n) if mask >> i & 1) > capacity:
            continue
        ok = True
        for i in range(n):
            if not (mask >> i & 1):
                continue
            for j in likes[i] + back[i]:
                if not (mask >> j & 1):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            result = max(result, bin(mask).count("1"))
    return result


for trial in range(400):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 8)
    limit = generator.randint(0, 12)
    values = [generator.randint(1, 6) for _ in range(count)]
    edges = [[j for j in range(count) if generator.random() < 0.25]
             for _ in range(count)]
    assert solve_case(count, limit, values, edges) == brute(count, limit, values, edges), (
        count, limit, values, edges)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        n = int(tokens[position])
        capacity = int(tokens[position + 1])
        position += 2
        if n == 0 and capacity == 0:
            break
        weights = [int(tokens[position + i]) for i in range(n)]
        position += n
        likes = []
        for _ in range(n):
            count = int(tokens[position])
            position += 1
            likes.append([int(tokens[position + i]) - 1 for i in range(count)])
            position += count
        lines.append(str(solve_case(n, capacity, weights, likes)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n0\n"


def document(cases, terminator=True):
    text = ""
    for n, capacity, weights, likes in cases:
        text += f"{n} {capacity}\n"
        text += " ".join(map(str, weights)) + "\n"
        for row in likes:
            text += " ".join(map(str, [len(row)] + [j + 1 for j in row])) + "\n"
        text += "\n"
    if terminator:
        text += "0 0\n"
    return text


def chain(n):
    return [[i + 1] if i + 1 < n else [] for i in range(n)]


def cycle(n):
    return [[(i + 1) % n] for i in range(n)]


def star(n):
    return [[0] if i else list(range(1, n)) for i in range(n)]


def complete(n):
    return [[j for j in range(n) if j != i] for i in range(n)]


def empty(n):
    return [[] for _ in range(n)]


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(50):
    weights = [generator.randint(1, 200) for _ in range(1000)]
    likes = []
    for i in range(1000):
        count = generator.randint(0, 6)
        likes.append([generator.randrange(1000) for _ in range(count)])
    MAX_CASES.append((1000, 1000, weights, likes))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(1000, 1000, [1] * 1000, empty(1000)) for _ in range(50)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RAINBOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0, [1], [[]])]),
    document([(1, 200, [200], [[]])]),
    document([(1, 1000, [200], [[]])]),
    document([(2, 0, [1, 1], [[], []])]),
    document([(2, 5, [1, 2], [[1], []])]),
    document([(2, 5, [1, 2], [[1], [0]])]),
    document([(2, 3, [2, 2], [[], []])]),
])
suite.add_many("03_boundary", [
    document([(1000, 0, [1] * 1000, empty(1000))]),
    document([(1000, 1000, [200] * 1000, empty(1000))]),
    document([(1, 0, [200], [[]])]),
    document([(1000, 1000, [1] * 1000, empty(1000))]),
    document([(1000, 999, [1] * 1000, empty(1000))]),
])
suite.add_many("04_structured", [
    document([(1000, 1000, [1] * 1000, chain(1000))]),
    document([(1000, 1000, [1] * 1000, cycle(1000))]),
    document([(1000, 1000, [1] * 1000, star(1000))]),
    document([(100, 1000, [1] * 100, complete(100))]),
    document([(1000, 1000, list(range(1, 1001)), empty(1000))]),
    document([(1000, 1000, list(range(1000, 0, -1)), empty(1000))]),
    document([(1000, 500, [1] * 1000, [[1] if i % 2 == 0 else [i - 1] for i in range(1000)])]),
])
suite.add_many("05_adversarial", [
    document([(7, 10, [2, 2, 2, 2, 3, 2, 3],
               [[1], [2], [], [4], [], [6], []])]),
    document([(5, 1000, [250, 250, 250, 250, 1000], empty(5))]),
    document([(4, 7, [4, 4, 3, 3], [[1], [], [3], []])]),
    document([(1000, 1000, [1] * 500 + [2] * 500, empty(1000))]),
])
suite.add_many("10_format", [
    "  2   5 \n1 2\n0\n0\n\n0 0\n",
    "1\t3\n2\n0\n0 0\n",
    "2 3\r\n1 1\r\n1 2\r\n1 1\r\n\r\n0 0\r\n",
    "2 5\n\n1 2\n\n0\n\n0\n\n0 0\n",
])
repeating = (3, 5, [2, 2, 2], [[1], [2], []])
suite.add_many("11_state", [
    document([repeating, repeating]),
    document([(1, 5, [2], [[]]), (1, 5, [3], [[]]), (1, 5, [2], [[]])]),
])
suite.add_many("12_numeric", [
    document([(1000, 1000, [200] * 999 + [1], empty(1000))]),
    document([(1000, 1000, [1] * 999 + [200], empty(1000))]),
    document([(5, 1000, [200] * 5, complete(5))]),
])
suite.add("13_long_run", "chain_five_times",
          document([(1000, 1000, [1] * 1000, chain(1000))] * 5))
suite.add("14_extreme", "chain_and_dense", document([
    (1000, 1000, [1] * 1000, chain(1000)),
    (1000, 1000, [1] * 1000,
     [[(i + step) % 1000 for step in range(1, 101)] for i in range(1000)]),
]))
suite.add("15_envelope", "no_final_newline", "1 5\n3\n0", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 5 \n3 \n0 \n0 0 \n")
suite.add("15_envelope", "tabs", "1\t5\n3\n0\n0 0\n")
suite.add("20_heuristic_trap", "ratio_greedy_wrong",
          document([(9, 10, [2, 2, 2, 2, 2, 1, 2, 2, 1],
                     [[1], [2], [], [4], [5], [], [7], [8], []])]))


def random_document(generator, count):
    cases = []
    for _ in range(count):
        n = generator.randint(1, 8)
        capacity = generator.randint(0, 40)
        weights = [generator.randint(1, 20) for _ in range(n)]
        likes = [[j for j in range(n) if generator.random() < 0.3]
                 for _ in range(n)]
        cases.append((n, capacity, weights, likes))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in (0, 1):
        for second in (0, 1):
            for weight_one in (1, 2):
                for weight_two in (1, 2):
                    for capacity in range(0, 4):
                        likes = [[], []]
                        if first:
                            likes[0].append(1)
                        if second:
                            likes[1].append(0)
                        cases.append((2, capacity, [weight_one, weight_two], likes))
    patterns = [
        [[], [], []],
        [[1], [], []],
        [[2], [], []],
        [[], [2], []],
        [[1], [2], []],
    ]
    for likes in patterns:
        for capacity in range(0, 5):
            cases.append((3, capacity, [1, 2, 2], [list(row) for row in likes]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_full", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "no recursion: components come from an iterative disjoint-set forest")
suite.skip("17_memory", "the whole state is a 1001-entry table and a 1000-node parent array")
suite.skip("18_precision", "all arithmetic is integer and the largest component weight is 200000")
suite.skip("19_collision", "no hashing is used; disjoint-set indices are dense and ordered")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
