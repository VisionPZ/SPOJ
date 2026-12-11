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

SAMPLE = ("5\n2 3 100\n4 3 200\n1 5 150\n1 3 50\n3\n2 4\n3 5\n1 2\n")


def parse(text):
    tokens = text.split()
    position = 0
    node_count = int(tokens[position])
    position += 1
    edges = []
    for _ in range(node_count - 1):
        edges.append((int(tokens[position]), int(tokens[position + 1]),
                      int(tokens[position + 2])))
        position += 3
    query_count = int(tokens[position])
    position += 1
    queries = []
    for _ in range(query_count):
        queries.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return node_count, edges, queries


def oracle(text):
    node_count, edges, queries = parse(text)
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second, weight in edges:
        adjacency[first].append((second, weight))
        adjacency[second].append((first, weight))
    parent = [0] * (node_count + 1)
    weight_to_parent = [0] * (node_count + 1)
    depth = [0] * (node_count + 1)
    order = [1]
    parent[1] = 1
    for node in order:
        for other, weight in adjacency[node]:
            if other == parent[node]:
                continue
            parent[other] = node
            weight_to_parent[other] = weight
            depth[other] = depth[node] + 1
            order.append(other)
    lines = []
    for first, second in queries:
        low, high = 10 ** 9, 0
        a, b = first, second
        while depth[a] > depth[b]:
            low = min(low, weight_to_parent[a])
            high = max(high, weight_to_parent[a])
            a = parent[a]
        while depth[b] > depth[a]:
            low = min(low, weight_to_parent[b])
            high = max(high, weight_to_parent[b])
            b = parent[b]
        while a != b:
            low = min(low, weight_to_parent[a])
            high = max(high, weight_to_parent[a])
            a = parent[a]
            low = min(low, weight_to_parent[b])
            high = max(high, weight_to_parent[b])
            b = parent[b]
        lines.append(f"{low} {high}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "100 200\n50 150\n50 100\n"


def document(node_count, edges, queries):
    text = f"{node_count}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in edges)
    text += f"{len(queries)}\n" + "".join(f"{a} {b}\n" for a, b in queries)
    return text


def random_tree(generator, node_count, shape="random"):
    edges = []
    for node in range(2, node_count + 1):
        if shape == "chain":
            parent = node - 1
        elif shape == "star":
            parent = 1
        else:
            parent = generator.randint(1, node - 1)
        edges.append((parent, node, generator.randint(1, 1000000)))
    return edges


generator = random.Random(20261210)
MAX_EDGES = random_tree(generator, 100000)
MAX_QUERIES = []
for _ in range(100000):
    first = generator.randint(1, 100000)
    second = generator.randint(1, 100000)
    while second == first:
        second = generator.randint(1, 100000)
    MAX_QUERIES.append((first, second))
MAX_INPUT = document(100000, MAX_EDGES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
CHAIN_EDGES = random_tree(generator, 100000, "chain")
CHAIN_QUERIES = [(index, 100001 - index) for index in range(1, 100001)]
MAX_OUTPUT = document(100000, CHAIN_EDGES, CHAIN_QUERIES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DISQUERY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [(1, 2, 5)], [(1, 2), (2, 1)]),
    document(3, [(1, 2, 3), (2, 3, 4)], [(1, 3)]),
    document(3, [(1, 2, 3), (1, 3, 4)], [(2, 3)]),
    document(4, [(1, 2, 1), (2, 3, 1), (3, 4, 1)], [(1, 4)]),
    document(4, [(1, 2, 1), (2, 3, 1), (3, 4, 1)], [(2, 4)]),
])
suite.add_many("03_boundary", [
    document(100000, [(index, index + 1, index) for index in range(1, 100000)],
             [(1, 100000)]),
    document(100000, [(1, index, index) for index in range(2, 100001)],
             [(2, 100000)]),
    document(2, [(1, 2, 1000000)], [(1, 2)]),
])
suite.add_many("04_structured", [
    document(10, [(index, index + 1, index * 10) for index in range(1, 10)],
             [(1, 10), (5, 6)]),
    document(10, [(index, index + 1, 100 - index * 10) for index in range(1, 10)],
             [(1, 10), (5, 6)]),
])
suite.add_many("05_adversarial", [
    document(4, [(1, 2, 5), (2, 3, 1), (3, 4, 9)], [(1, 4)]),
    document(4, [(1, 2, 5), (1, 3, 1), (1, 4, 9)], [(2, 4)]),
])


def random_block(rng, count):
    n = rng.randint(2, 20)
    edges = random_tree(rng, n)
    queries = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(10)]
    queries = [(a, b) for a, b in queries if a != b] or [(1, 2)]
    return document(n, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for weight1 in (1, 5):
        for weight2 in (2, 10):
            edges = [(1, 2, weight1), (2, 3, weight2)]
            cases.append((3, edges, [(1, 3), (3, 1), (1, 2), (2, 3)]))
    for index, (n, edges, queries) in enumerate(cases):
        yield f"g{index:03d}", document(n, edges, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "chain_crossing", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2  5 \n 2  3  7 \n 2 \n 1  3 \n 2  3 \n",
    "3\r\n1 2 5\r\n2 3 7\r\n2\r\n1 3\r\n2 3\r\n",
])
suite.add_many("11_state", [
    document(3, [(1, 2, 5), (2, 3, 7)], [(1, 3), (1, 3)]),
    document(3, [(1, 2, 5), (2, 3, 7)], [(1, 3), (2, 3)]),
])
suite.add("12_numeric", "maximum_weight",
          document(3, [(1, 2, 1000000), (2, 3, 1000000)], [(1, 3)]))
suite.add("13_long_run", "long_chain",
          document(50000, [(index, index + 1, 1) for index in range(1, 50000)],
                   [(1, 50000)]))
suite.add("14_extreme", "combined_maxima",
          document(100000, CHAIN_EDGES, [(1, 100000)] * 100))
suite.add("15_envelope", "no_final_newline", "2\n1 2 5\n1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\t5\n1\n1\t2\n")
suite.skip("16_recursion", "the lifting tables are built iteratively")
suite.skip("17_memory", "seventeen levels of a hundred thousand entries")
suite.skip("18_precision", "weights and comparisons fit 32 bits")
suite.skip("19_collision", "nodes are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "binary lifting is exact, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
