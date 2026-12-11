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

SAMPLE = ("8 5\n105 2 9 3 8 5 7 7\n1 2\n1 3\n1 4\n3 5\n3 6\n3 7\n4 8\n"
          "2 5 1\n2 5 2\n2 5 3\n2 5 4\n7 8 2\n")


def parse(text):
    tokens = text.split()
    n, m = int(tokens[0]), int(tokens[1])
    position = 2
    weights = [0] + [int(tokens[position + index]) for index in range(n)]
    position += n
    edges = []
    for _ in range(n - 1):
        edges.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    queries = []
    for _ in range(m):
        queries.append((int(tokens[position]), int(tokens[position + 1]),
                        int(tokens[position + 2])))
        position += 3
    return n, weights, edges, queries


def oracle(text):
    n, weights, edges, queries = parse(text)
    adjacency = [[] for _ in range(n + 1)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    order = [1]
    for node in order:
        for other in adjacency[node]:
            if other == parent[node]:
                continue
            parent[other] = node
            depth[other] = depth[node] + 1
            order.append(other)
    lines = []
    for first, second, rank in queries:
        path = []
        a, b = first, second
        while depth[a] > depth[b]:
            path.append(weights[a])
            a = parent[a]
        while depth[b] > depth[a]:
            path.append(weights[b])
            b = parent[b]
        while a != b:
            path.append(weights[a])
            path.append(weights[b])
            a = parent[a]
            b = parent[b]
        path.append(weights[a])
        path.sort()
        lines.append(str(path[rank - 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n8\n9\n105\n7\n"


def document(n, weights, edges, queries):
    text = f"{n} {len(queries)}\n"
    text += " ".join(map(str, weights[1:])) + "\n"
    text += "".join(f"{a} {b}\n" for a, b in edges)
    text += "".join(f"{a} {b} {k}\n" for a, b, k in queries)
    return text


def random_tree(generator, n, shape="random"):
    edges = []
    for node in range(2, n + 1):
        if shape == "chain":
            edges.append((node - 1, node))
        elif shape == "star":
            edges.append((1, node))
        else:
            edges.append((generator.randint(1, node - 1), node))
    return edges


generator = random.Random(20261210)
MAX_N = 100000
MAX_WEIGHTS = [0] + [generator.randint(-10 ** 9, 10 ** 9) for _ in range(MAX_N)]
MAX_EDGES = random_tree(generator, MAX_N)
MAX_QUERIES = [(MAX_EDGES[index][0], MAX_EDGES[index][1], 1) for index in range(MAX_N - 1)]
MAX_INPUT = document(MAX_N, MAX_WEIGHTS, MAX_EDGES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

CHAIN_N = 20000
CHAIN_WEIGHTS = [0] + [index for index in range(1, CHAIN_N + 1)]
CHAIN_EDGES = random_tree(generator, CHAIN_N, "chain")
CHAIN_QUERIES = [(index, index + 1, 1) for index in range(1, CHAIN_N)]
MAX_OUTPUT = document(CHAIN_N, CHAIN_WEIGHTS, CHAIN_EDGES, CHAIN_QUERIES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("COT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [0, 5], [], [(1, 1, 1)]),
    document(2, [0, 5, 3], [(1, 2)], [(1, 2, 1), (1, 2, 2)]),
    document(2, [0, 3, 3], [(1, 2)], [(1, 2, 2)]),
    document(3, [0, 1, 2, 3], [(1, 2), (2, 3)], [(1, 3, 2)]),
])
suite.add_many("03_boundary", [
    document(CHAIN_N, CHAIN_WEIGHTS, CHAIN_EDGES, [(1, CHAIN_N, CHAIN_N)]),
    document(CHAIN_N, CHAIN_WEIGHTS, CHAIN_EDGES, [(1, CHAIN_N, 1)]),
    document(CHAIN_N, [0] + [7] * CHAIN_N, CHAIN_EDGES, [(1, CHAIN_N, 1)]),
])
suite.add_many("04_structured", [
    document(1000, [0] + list(range(1000, 0, -1)), random_tree(generator, 1000),
             [(index, 1000 - index, 1) for index in range(1, 100)]),
    document(1000, [0] + list(range(1, 1001)), random_tree(generator, 1000, "binary"),
             [(index, 1000 - index, 2) for index in range(1, 100)]),
    document(1000, [0] + [index % 7 for index in range(1, 1001)], random_tree(generator, 1000, "star"),
             [(index, 1000 - index, 1) for index in range(1, 100)]),
])
suite.add_many("05_adversarial", [
    document(500, [0] + list(range(500, 0, -1)), random_tree(generator, 500, "chain"),
             [(1, 500, index % 500 + 1) for index in range(200)]),
    document(500, [0] + [1] * 500, random_tree(generator, 500, "chain"),
             [(1, 500, 1) for _ in range(200)]),
])


def random_block(rng, count):
    n = rng.randint(1, 30)
    weights = [0] + [rng.randint(-5, 5) for _ in range(n)]
    edges = random_tree(rng, n)
    queries = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, n))
               for _ in range(5)]
    queries = [(a, b, min(k, 1)) for a, b, k in queries]
    return document(n, weights, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for shape in ([(1, 2)], [(1, 2), (2, 3)], [(1, 2), (1, 3)]):
        nodes = max(max(a, b) for a, b in shape)
        for weights in ([1] * nodes, list(range(1, nodes + 1))):
            queries = [(a, b, 1) for a in range(1, nodes + 1) for b in range(a, nodes + 1)]
            cases.append(document(nodes, [0] + weights, shape, queries))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_tree_many_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "chain_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 1 \n 5  3 \n 1 2 \n 1 2 1 \n",
    "2 1\r\n5 3\r\n1 2\r\n1 2 1\r\n",
])
suite.add("12_numeric", "extreme_weights",
          document(4, [0, -10 ** 9, 10 ** 9, 0, -1], [(1, 2), (2, 3), (3, 4)],
                   [(1, 4, 1), (1, 4, 4), (2, 3, 2)]))
suite.add("13_long_run", "deep_chain",
          document(50000, [0] + [index for index in range(1, 50001)],
                   random_tree(generator, 50000, "chain"),
                   [(index, index + 1, 1) for index in range(1, 50000)]))
suite.add("14_extreme", "dense_queries",
          document(20000, [0] + [generator.randint(-10 ** 9, 10 ** 9) for _ in range(20000)],
                   random_tree(generator, 20000),
                   [(generator.randint(1, 20000), generator.randint(1, 20000), 1)
                    for _ in range(20000)]))
suite.add("15_envelope", "no_final_newline", "1 1\n5\n1 1 1", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n5\n1\t1\t1\n")
suite.skip("11_state", "one tree per run with freshly allocated structures")
suite.skip("16_recursion", "the persistent insert recursion is bounded by log of the value count")
suite.skip("17_memory", "about two million persistent nodes")
suite.skip("18_precision", "k-th positions are exact integers")
suite.skip("19_collision", "weights are compressed by sorting, never hashed")
suite.skip("20_heuristic_trap", "the persistent k-th search is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
