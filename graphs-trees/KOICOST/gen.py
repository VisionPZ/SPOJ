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

MODULUS = 10 ** 9
SAMPLE = "6 7\n1 2 10\n2 3 2\n4 3 5\n6 3 15\n3 5 4\n4 5 3\n2 6 6\n"


def parse(text):
    tokens = text.split()
    node_count = int(tokens[0])
    edge_count = int(tokens[1])
    edges = []
    position = 2
    for _ in range(edge_count):
        edges.append((int(tokens[position]), int(tokens[position + 1]),
                      int(tokens[position + 2])))
        position += 3
    return node_count, edges


def connected(node_count, edges, source, target):
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second, _ in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    seen = [False] * (node_count + 1)
    seen[source] = True
    stack = [source]
    while stack:
        node = stack.pop()
        if node == target:
            return True
        for neighbor in adjacency[node]:
            if not seen[neighbor]:
                seen[neighbor] = True
                stack.append(neighbor)
    return False


def brute(text):
    node_count, edges = parse(text)
    ordered = sorted(edges, key=lambda edge: edge[2])
    total = 0
    for first in range(1, node_count + 1):
        for second in range(first + 1, node_count + 1):
            remaining = list(ordered)
            while connected(node_count, remaining, first, second):
                total += remaining[0][2]
                remaining = remaining[1:]
    return str(total % MODULUS) + "\n"


def oracle(text):
    node_count, edges = parse(text)
    ordered = sorted(edges, key=lambda edge: edge[2])
    prefix = []
    running = 0
    for _, _, weight in ordered:
        running = (running + weight) % MODULUS
        prefix.append(running)
    parent = list(range(node_count + 1))
    size = [1] * (node_count + 1)

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    answer = 0
    for index in range(len(ordered) - 1, -1, -1):
        first, second, _ = ordered[index]
        first_root = find(first)
        second_root = find(second)
        if first_root == second_root:
            continue
        pairs = size[first_root] * size[second_root]
        answer = (answer + pairs % MODULUS * prefix[index]) % MODULUS
        if size[first_root] < size[second_root]:
            first_root, second_root = second_root, first_root
        parent[second_root] = first_root
        size[first_root] += size[second_root]
    return str(answer) + "\n"


for trial in range(200):
    generator = random.Random(9100 + trial)
    node_count = generator.randint(1, 6)
    possible = [(first, second) for first in range(1, node_count + 1)
                for second in range(first, node_count + 1)]
    edge_count = generator.randint(0, 8)
    pairs = [generator.choice(possible) for _ in range(edge_count)]
    weights = generator.sample(range(1, 60), edge_count)
    edges = [(first, second, weight) for (first, second), weight in zip(pairs, weights)]
    text = f"{node_count} {edge_count}\n" + "".join(
        f"{first} {second} {weight}\n" for first, second, weight in edges)
    assert brute(text) == oracle(text), text


def document(node_count, edges):
    lines = [f"{node_count} {len(edges)}"]
    lines.extend(f"{first} {second} {weight}" for first, second, weight in edges)
    return "\n".join(lines) + "\n"


def random_graph(generator, node_count, edge_count, upper=100000):
    pairs = []
    if node_count > 1 and edge_count >= node_count - 1:
        pairs = [(generator.randint(1, node - 1), node) for node in range(2, node_count + 1)]
    while len(pairs) < edge_count:
        pairs.append((generator.randint(1, node_count), generator.randint(1, node_count)))
    pairs = pairs[:edge_count]
    weights = generator.sample(range(1, upper + 1), len(pairs))
    edges = [(first, second, weight) for (first, second), weight in zip(pairs, weights)]
    generator.shuffle(edges)
    return edges


def path_edges(node_count, ascending):
    weights = list(range(1, node_count))
    if not ascending:
        weights.reverse()
    return [(index, index + 1, weight) for index, weight in enumerate(weights, start=1)]


def star_edges(node_count, weights):
    return [(1, node, weight) for node, weight in zip(range(2, node_count + 1), weights)]


generator = random.Random(20261213)
MAX_INPUT = document(100000, random_graph(generator, 100000, 100000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def find_max_output():
    best = None
    for trial in range(300):
        generator = random.Random(5200 + trial)
        node_count = generator.randint(2, 60)
        edge_count = generator.randint(0, min(120, node_count * 3))
        text = document(node_count, random_graph(generator, node_count, edge_count))
        expected = oracle(text)
        if best is None or len(expected) > len(best[1]):
            best = (text, expected)
        if len(expected.strip()) == 9:
            return text, expected
    return best


MAX_OUTPUT, MAX_OUTPUT_EXPECTED = find_max_output()

suite = Suite("KOICOST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 0\n",
    "2 1\n1 2 5\n",
    "3 2\n1 2 1\n2 3 2\n",
    "3 3\n1 2 1\n2 3 2\n1 3 3\n",
    "3 2\n1 1 4\n1 2 1\n",
    "2 2\n1 2 1\n1 2 2\n",
])
suite.add_many("03_boundary", [
    "2 1\n1 2 100000\n",
    "2 1\n2 1 99999\n",
    "100000 0\n",
    "3 1\n1 1 1\n",
    "1 1\n1 1 100000\n",
])
suite.add_many("04_structured", [
    document(6, path_edges(6, True)),
    document(6, path_edges(6, False)),
    document(7, star_edges(7, [1, 2, 3, 4, 5, 6])),
    document(6, [(1, 2, 9), (2, 3, 1), (3, 4, 8), (4, 5, 2), (5, 6, 7), (6, 1, 3)]),
    document(6, [(1, 2, 5), (2, 3, 1), (3, 4, 6), (4, 5, 2), (5, 6, 7)]),
])
suite.add_many("05_adversarial", [
    document(4, [(1, 4, 1), (1, 2, 9), (2, 3, 9), (3, 4, 9)]),
    document(3, [(1, 2, 10), (2, 3, 1), (1, 3, 5)]),
    document(5, [(1, 2, 100), (2, 3, 100), (3, 4, 100), (4, 5, 100), (1, 5, 1)]),
    document(4, [(1, 2, 1), (1, 2, 2), (1, 2, 3), (2, 3, 4)]),
])

def random_document(generator, size):
    node_count = generator.randint(1, size * 3)
    edge_count = generator.randint(0, min(200, node_count * 3))
    return document(node_count, random_graph(generator, node_count, edge_count))


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    for node_count in range(2, 5):
        pairs = [(first, second) for first in range(1, node_count + 1)
                 for second in range(first + 1, node_count + 1)]
        for mask in range(1 << len(pairs)):
            edges = [(first, second, position + 1)
                     for position, (first, second) in enumerate(pairs)
                     if mask >> position & 1]
            yield f"n{node_count}m{mask:02d}", document(node_count, edges)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_graph", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 6  7 \n 1  2  10 \n2 3 2\n4 3 5\n6 3 15\n3 5 4\n4 5 3\n2 6 6\n",
    SAMPLE.replace("\n", "\r\n"),
    "3\t2\n1\t2\t3\n2\t3\t4\n",
    "0003 0002\n001 002 0003\n002 003 0004\n",
])
suite.add_many("11_state", [
    "6 7\n2 6 6\n3 5 4\n4 5 3\n6 3 15\n4 3 5\n2 3 2\n1 2 10\n",
    "6 7\n2 1 10\n3 2 2\n3 4 5\n3 6 15\n5 3 4\n5 4 3\n6 2 6\n",
])
suite.add_many("12_numeric", [
    document(1000, star_edges(1000, list(range(99001, 100001)))),
    "100000 1\n1 100000 100000\n",
])
suite.add("13_long_run", "increasing_path", document(100000, path_edges(100000, True)))
generator = random.Random(20261214)
suite.add("14_extreme", "reversed_max", document(100000, random_graph(generator, 100000, 100000)))
for label, text, seed, expected in [
    ("no_final_newline", SAMPLE.rstrip("\n"), "", None),
    ("tabs", "3 2\n1\t2\t3\n2\t3\t4\n", "", None),
    ("leading_zeros", "0004 0003\n001 002 0007\n002 003 0005\n003 004 0009\n", "", None),
    ("trailing_spaces", "3 2 \n1 2 3 \n2 3 4 \n", "", None),
    ("crlf", "3 2\r\n1 2 3\r\n2 3 4\r\n", "", None),
]:
    suite.add("15_envelope", label, text, seed=seed, expected=expected, raw=True)
suite.add("16_recursion", "decreasing_path", document(100000, path_edges(100000, False)))
suite.add("18_precision", "permuted_star", document(
    100000, star_edges(100000, random.Random(20261215).sample(range(1, 100001), 99999))))
suite.add("20_heuristic_trap", "widest_not_shortest", document(
    5, [(1, 5, 2), (1, 2, 8), (2, 3, 7), (3, 4, 9), (4, 5, 6)]))
suite.skip("17_memory", "the largest allocation is exactly the 08_max_input case of N=100000 vertices and M=100000 edges")
suite.skip("19_collision", "no hashing, unordered container or string key appears anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
