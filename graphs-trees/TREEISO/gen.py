#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n4\n4 2\n4 1\n2 3\n4 2\n2 3\n4 1\n5\n3 4\n3 2\n3 5\n3 1\n3 4\n4 2\n2 5\n2 1\n"


def centers(adjacency):
    n = len(adjacency) - 1
    degree = [len(adjacency[node]) for node in range(n + 1)]
    leaves = deque(node for node in range(1, n + 1) if degree[node] <= 1)
    remaining = n
    while remaining > 2:
        layer = len(leaves)
        remaining -= layer
        for _ in range(layer):
            leaf = leaves.popleft()
            for nxt in adjacency[leaf]:
                degree[nxt] -= 1
                if degree[nxt] == 1:
                    leaves.append(nxt)
    return list(leaves)


def rooted_id(adjacency, root, ids):
    n = len(adjacency) - 1
    parent = [0] * (n + 1)
    parent[root] = -1
    order = [root]
    for node in order:
        for nxt in adjacency[node]:
            if nxt != parent[node]:
                parent[nxt] = node
                order.append(nxt)
    label = [0] * (n + 1)
    for node in reversed(order):
        children = tuple(sorted(label[nxt] for nxt in adjacency[node]
                                if parent[nxt] == node))
        if children not in ids:
            ids[children] = len(ids)
        label[node] = ids[children]
    return label[root]


def signature(adjacency, ids):
    return tuple(sorted(rooted_id(adjacency, center, ids) for center in centers(adjacency)))


def isomorphic(first, second):
    ids = {}
    return signature(first, ids) == signature(second, ids)


def string_form(adjacency, node, parent):
    children = sorted(string_form(adjacency, nxt, node)
                      for nxt in adjacency[node] if nxt != parent)
    return "(" + "".join(children) + ")"


def brute_signature(adjacency):
    return tuple(sorted(string_form(adjacency, center, 0) for center in centers(adjacency)))


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        n = int(tokens[position])
        position += 1
        first = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            first[a].append(b)
            first[b].append(a)
        second = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            second[a].append(b)
            second[b].append(a)
        lines.append("YES" if isomorphic(first, second) else "NO")
    return "\n".join(lines) + "\n"


def random_tree(rng, n):
    adjacency = [[] for _ in range(n + 1)]
    for node in range(2, n + 1):
        parent = rng.randint(1, node - 1)
        adjacency[node].append(parent)
        adjacency[parent].append(node)
    return adjacency


def relabel(rng, adjacency):
    n = len(adjacency) - 1
    order = list(range(1, n + 1))
    rng.shuffle(order)
    mapping = [0] + order
    result = [[] for _ in range(n + 1)]
    for node in range(1, n + 1):
        for nxt in adjacency[node]:
            result[mapping[node]].append(mapping[nxt])
    return result


def chain(n):
    adjacency = [[] for _ in range(n + 1)]
    for node in range(1, n):
        adjacency[node].append(node + 1)
        adjacency[node + 1].append(node)
    return adjacency


def star(n):
    adjacency = [[] for _ in range(n + 1)]
    for node in range(2, n + 1):
        adjacency[1].append(node)
        adjacency[node].append(1)
    return adjacency


def binary(n):
    adjacency = [[] for _ in range(n + 1)]
    for node in range(2, n + 1):
        parent = node // 2
        adjacency[node].append(parent)
        adjacency[parent].append(node)
    return adjacency


def caterpillar(n):
    spine = (n + 1) // 2
    adjacency = [[] for _ in range(n + 1)]
    for node in range(1, spine):
        adjacency[node].append(node + 1)
        adjacency[node + 1].append(node)
    for node in range(spine + 1, n + 1):
        host = node - spine
        adjacency[node].append(host)
        adjacency[host].append(node)
    return adjacency


def singleton():
    return [[] for _ in range(2)]


def document(cases):
    parts = [f"{len(cases)}\n"]
    for first, second in cases:
        n = len(first) - 1
        parts.append(f"{n}\n")
        for tree in (first, second):
            for node in range(1, n + 1):
                for nxt in tree[node]:
                    if node < nxt:
                        parts.append(f"{node} {nxt}\n")
    return "".join(parts)


def pair(tree):
    return (tree, tree)


for trial in range(300):
    generator = random.Random(9100 + trial)
    size = generator.randint(1, 7)
    first = random_tree(generator, size)
    if generator.random() < 0.5:
        second = relabel(generator, first)
    else:
        second = random_tree(generator, size)
    expected = brute_signature(first) == brute_signature(second)
    assert isomorphic(first, second) == expected, (first, second)


assert oracle(SAMPLE) == "YES\nNO\n"


def prufer_tree(sequence):
    n = len(sequence) + 2
    degree = [1] * (n + 1)
    for value in sequence:
        degree[value] += 1
    adjacency = [[] for _ in range(n + 1)]
    for value in sequence:
        leaf = next(node for node in range(1, n + 1) if degree[node] == 1)
        adjacency[leaf].append(value)
        adjacency[value].append(leaf)
        degree[leaf] -= 1
        degree[value] -= 1
    remaining = [node for node in range(1, n + 1) if degree[node] == 1]
    first, second = remaining
    adjacency[first].append(second)
    adjacency[second].append(first)
    return adjacency


def unlabeled_trees(max_size):
    trees = [singleton()]
    for n in range(2, max_size + 1):
        seen = set()
        for sequence in itertools.product(range(1, n + 1), repeat=n - 2):
            tree = prufer_tree(sequence)
            key = brute_signature(tree)
            if key not in seen:
                seen.add(key)
                trees.append(tree)
    return trees


MAX_INPUT_RNG = random.Random(20261214)
MAX_INPUT = document([(chain(100000), relabel(MAX_INPUT_RNG, chain(100000)))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([pair(singleton()) for _ in range(400)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN_RNG = random.Random(77)
LONG_RUN = document([(chain(250), relabel(LONG_RUN_RNG, chain(250)))
                     for _ in range(400)])
EXTREME_RNG = random.Random(99)
EXTREME = document([(chain(99601), relabel(EXTREME_RNG, chain(99601)))] +
                   [pair(singleton()) for _ in range(399)])
NUMERIC_RNG = random.Random(1234)
NUMERIC = document([(star(100000), relabel(NUMERIC_RNG, star(100000)))])

suite = Suite("TREEISO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([pair(singleton())]),
    document([pair(singleton()), (singleton(), singleton())]),
    document([pair(chain(2))]),
    document([(chain(3), star(3))]),
    document([(chain(4), star(4))]),
    document([(chain(2), chain(3))]),
])
suite.add_many("03_boundary", [
    document([(chain(100000), chain(100000))]),
    document([(chain(100000), star(100000))]),
    document([(singleton(), singleton()), pair(chain(2))]),
    document([pair(chain(2)), pair(chain(3))]),
])
suite.add_many("04_structured", [
    document([(chain(1000), relabel(random.Random(5), chain(1000)))]),
    document([(star(1000), relabel(random.Random(6), star(1000)))]),
    document([(binary(1000), relabel(random.Random(7), binary(1000)))]),
    document([(caterpillar(1000), relabel(random.Random(11), caterpillar(1000)))]),
    document([(chain(100), relabel(random.Random(8), chain(100))),
              (star(100), relabel(random.Random(9), star(100)))]),
])
suite.add_many("05_adversarial", [
    document([(chain(6), binary(6))]),
    document([(star(7), caterpillar(7))]),
    document([(binary(15), relabel(random.Random(10), binary(15)))]),
    document([(chain(10), star(10))]),
    document([(binary(31), caterpillar(31))]),
])

suite.random_cases(lambda rng, count: document([
    (random_tree(rng, size), relabel(rng, random_tree(rng, size)))
    if rng.random() < 0.5 else
    (random_tree(rng, size), random_tree(rng, size))
    for size in [rng.randint(1, 30) for _ in range(rng.randint(2, 6))]
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    by_size = {}
    for tree in unlabeled_trees(6):
        by_size.setdefault(len(tree) - 1, []).append(tree)
    pairs = [(first, second) for group in by_size.values()
             for first in group for second in group]
    for index in range(0, len(pairs), 10):
        yield f"g{index:04d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_test", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "four_hundred_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2 \n 2  3 \n 1  2 \n 2  3 \n",
    "1\r\n3\r\n1 2\r\n2 3\r\n1 3\r\n2 3\r\n",
    "2\n 1 \n 1 \n",
])
suite.add_many("11_state", [
    document([pair(chain(5)), pair(chain(5))]),
    document([pair(chain(5)), (chain(5), star(5))]),
    document([(chain(5), star(5)), pair(chain(5))]),
])
suite.add_many("12_numeric", [
    NUMERIC,
    document([(star(100000), chain(100000))]),
])
suite.add("13_long_run", "four_hundred_chains", LONG_RUN)
suite.add("14_extreme", "four_hundred_tests", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2\n2 3\n1 2\n2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\n2\t3\n1\t2\n2\t3\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n1 2\r\n2 3\r\n1 2\r\n2 3\r\n")
suite.skip("16_recursion", "the AHU labelling is iterative over a BFS order, never recursive")
suite.skip("17_memory", "two adjacency lists of 100000 nodes are the whole allocation")
suite.skip("18_precision", "answers compare exact interned integers, never fractions")
suite.skip("19_collision", "labels are interned by exact sorted child ids, no hashing")
suite.skip("20_heuristic_trap", "center plus AHU canonical form is exact, no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
