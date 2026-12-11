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

SAMPLE = ("8 2\n105 2 9 3 8 5 7 7\n1 2\n1 3\n1 4\n3 5\n3 6\n3 7\n4 8\n"
          "2 5\n7 8\n")


def parse(text):
    tokens = text.split()
    position = 0
    node_count, query_count = int(tokens[0]), int(tokens[1])
    position = 2
    weights = [int(tokens[position + index]) for index in range(node_count)]
    position += node_count
    edges = []
    for _ in range(node_count - 1):
        edges.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    queries = []
    for _ in range(query_count):
        queries.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return node_count, weights, edges, queries


def oracle(text):
    node_count, weights, edges, queries = parse(text)
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [0] * (node_count + 1)
    depth = [0] * (node_count + 1)
    parent[1] = 1
    order = [1]
    for node in order:
        for other in adjacency[node]:
            if other == parent[node]:
                continue
            parent[other] = node
            depth[other] = depth[node] + 1
            order.append(other)
    lines = []
    for first, second in queries:
        seen = set()
        while depth[first] > depth[second]:
            seen.add(weights[first - 1])
            first = parent[first]
        while depth[second] > depth[first]:
            seen.add(weights[second - 1])
            second = parent[second]
        while first != second:
            seen.add(weights[first - 1])
            seen.add(weights[second - 1])
            first = parent[first]
            second = parent[second]
        seen.add(weights[first - 1])
        lines.append(str(len(seen)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n4\n"


def document(node_count, weights, edges, queries):
    text = f"{node_count} {len(queries)}\n"
    text += " ".join(map(str, weights)) + "\n"
    text += "".join(f"{a} {b}\n" for a, b in edges)
    text += "".join(f"{a} {b}\n" for a, b in queries)
    return text


def random_tree(generator, node_count, shape="random"):
    edges = []
    for node in range(2, node_count + 1):
        if shape == "chain":
            edges.append((node - 1, node))
        elif shape == "star":
            edges.append((1, node))
        elif shape == "binary":
            edges.append((node // 2, node))
        else:
            edges.append((generator.randint(1, node - 1), node))
    return edges


generator = random.Random(20261210)
MAX_EDGES = random_tree(generator, 40000)
MAX_WEIGHTS = [generator.randint(-10 ** 9, 10 ** 9) for _ in range(40000)]
MAX_QUERIES = [(generator.randint(1, 40000), generator.randint(1, 40000)) for _ in range(500)]
MAX_INPUT = document(40000, MAX_WEIGHTS, MAX_EDGES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(40000, MAX_WEIGHTS, MAX_EDGES,
                      [(index, index + 1) for index in range(1, 40000)] * 2 + [(1, 40000)] * 2)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("COT2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [5], [], [(1, 1)]),
    document(2, [1, 2], [(1, 2)], [(1, 2), (2, 1)]),
    document(2, [1, 1], [(1, 2)], [(1, 2)]),
    document(3, [1, 2, 1], [(1, 2), (2, 3)], [(1, 3), (1, 2), (2, 3)]),
])
suite.add_many("03_boundary", [
    document(40000, [1] * 40000, random_tree(generator, 40000, "chain"),
             [(1, 40000), (1, 1), (40000, 40000)]),
    document(40000, list(range(40000)), random_tree(generator, 40000, "star"),
             [(1, 40000)]),
    document(1, [7], [], [(1, 1)]),
])
suite.add_many("04_structured", [
    document(1000, [index % 10 for index in range(1000)], random_tree(generator, 1000, "chain"),
             [(index, 1000 - index) for index in range(1, 100)]),
    document(1000, [index % 2 for index in range(1000)], random_tree(generator, 1000, "binary"),
             [(index, 1000 - index) for index in range(1, 100)]),
    document(1000, [1] * 1000, random_tree(generator, 1000, "star"),
             [(index, 1000 - index) for index in range(1, 100)]),
])
suite.add_many("05_adversarial", [
    document(5000, [1] * 5000, random_tree(generator, 5000),
             [(generator.randint(1, 5000), generator.randint(1, 5000)) for _ in range(50)]),
    document(5000, list(range(5000)), random_tree(generator, 5000),
             [(generator.randint(1, 5000), generator.randint(1, 5000)) for _ in range(50)]),
])

def random_block(generator, count):
    node_count = generator.randint(1, 30)
    weights = [generator.randint(1, 5) for _ in range(node_count)]
    edges = random_tree(generator, node_count)
    queries = [(generator.randint(1, node_count), generator.randint(1, node_count))
               for _ in range(10)]
    return document(node_count, weights, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for parent in ([1, 1, 1], [1, 1, 2], [1, 2, 3], [1, 2, 1]):
        edges = [(parent[index - 2], index) for index in range(2, 5)]
        for weights in ([1, 1, 1, 1], [1, 2, 1, 2], [1, 2, 3, 4]):
            queries = [(first, second) for first in range(1, 5) for second in range(1, 5)]
            cases.append(document(4, weights, edges, queries))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_thousand_five_hundred", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  2 \n 1  2  1  2 \n 1 2 \n 2 3 \n 3 4 \n 1 4 \n 2 3 \n",
    "4 2\r\n1 2 1 2\r\n1 2\r\n2 3\r\n3 4\r\n1 4\r\n2 3\r\n",
])
suite.add_many("11_state", [
    document(3, [1, 2, 3], [(1, 2), (2, 3)], [(1, 3)] * 3),
    document(3, [1, 2, 3], [(1, 2), (2, 3)], [(1, 3), (1, 2), (1, 3)]),
])
suite.add("12_numeric", "extreme_weights",
          document(4, [-10 ** 9, 10 ** 9, 0, -1], [(1, 2), (2, 3), (3, 4)],
                   [(1, 4), (2, 3)]))
suite.add("13_long_run", "repeated_max_paths",
          document(40000, MAX_WEIGHTS, MAX_EDGES,
                   [(1, 40000), (20000, 40000 - 20000), (1, 40000)] * 2))
suite.add("14_extreme", "combined_maxima",
          document(40000, [1] * 40000, random_tree(generator, 40000, "chain"),
                   [(1, 40000), (2, 39999), (100, 200)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "2 1\n1\t2\n1\t2\n1\t2\n")
suite.skip("16_recursion", "the Euler tour and the Mo ordering are iterative")
suite.skip("17_memory", "Euler tour, lifting table and query list")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "weights are compressed by sorting, never hashed")
suite.skip("20_heuristic_trap", "Mo ordering only changes speed, never correctness")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
