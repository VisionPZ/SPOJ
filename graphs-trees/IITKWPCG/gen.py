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

SAMPLE = """4
2 1
1 2 16
3 2
2 3 32
1 2 16
3 3
2 3 32
1 2 16
1 3 64
5 5
1 2 2
2 3 2
1 3 4
3 4 16
3 5 8
"""
SAMPLE_EXPECTED = "5\n10\n10\n10\n"


def exponent(cost):
    return cost.bit_length() - 1


def mst_total(vertex_count, edges):
    parent = list(range(vertex_count + 1))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    total = 0
    kept = 0
    for weight, first, second in sorted(edges):
        root_first = find(first)
        root_second = find(second)
        if root_first != root_second:
            parent[root_first] = root_second
            total += weight
            kept += 1
            if kept == vertex_count - 1:
                break
    return total


def prim_total(vertex_count, edges):
    adjacency = [[] for _ in range(vertex_count + 1)]
    for weight, first, second in edges:
        adjacency[first].append((weight, second))
        adjacency[second].append((weight, first))
    infinity = 10 ** 9
    best = [infinity] * (vertex_count + 1)
    seen = [False] * (vertex_count + 1)
    best[1] = 0
    total = 0
    for _ in range(vertex_count):
        node = 0
        for candidate in range(1, vertex_count + 1):
            if not seen[candidate] and best[candidate] < infinity:
                if node == 0 or best[candidate] < best[node]:
                    node = candidate
        if node == 0:
            break
        seen[node] = True
        total += best[node]
        for weight, other in adjacency[node]:
            if not seen[other] and weight < best[other]:
                best[other] = weight
    return total


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        vertex_count = int(tokens[position])
        edge_count = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(edge_count):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            cost = int(tokens[position + 2])
            position += 3
            edges.append((exponent(cost), first, second))
        lines.append(str(mst_total(vertex_count, edges) + 1))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for vertex_count, edges in cases:
        text += f"{vertex_count} {len(edges)}\n"
        for first, second, cost in edges:
            text += f"{first} {second} {cost}\n"
    return text


def path_case(vertex_count, cost_at):
    return (vertex_count, [(index, index + 1, cost_at(index))
                           for index in range(1, vertex_count)])


def star_case(vertex_count, cost_at):
    return (vertex_count, [(1, index, cost_at(index))
                           for index in range(2, vertex_count + 1)])


def random_case(rng, vertex_count, extra_edges):
    edges = [(rng.randint(1, node - 1), node, 1 << rng.randint(1, 59))
             for node in range(2, vertex_count + 1)]
    for _ in range(extra_edges):
        edges.append((rng.randint(1, vertex_count), rng.randint(1, vertex_count),
                      1 << rng.randint(1, 59)))
    return (vertex_count, edges)


for trial in range(200):
    generator = random.Random(7300 + trial)
    vertex_count = generator.randint(2, 8)
    weighted = []
    for node in range(2, vertex_count + 1):
        weighted.append((generator.randint(1, 4), generator.randint(1, node - 1), node))
    for _ in range(generator.randint(0, 6)):
        weighted.append((generator.randint(1, 4), generator.randint(1, vertex_count),
                         generator.randint(1, vertex_count)))
    assert mst_total(vertex_count, weighted) == prim_total(vertex_count, weighted), trial


generator = random.Random(20261214)


def max_block():
    rows = ["100000 200000\n"]
    for node in range(2, 100001):
        rows.append(f"{generator.randint(1, node - 1)} {node} "
                    f"{1 << generator.randint(1, 59)}\n")
    for _ in range(100001):
        rows.append(f"{generator.randint(1, 100000)} {generator.randint(1, 100000)} "
                    f"{1 << generator.randint(1, 59)}\n")
    return "".join(rows)


MAX_INPUT = "5\n" + "".join(max_block() for _ in range(5))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([path_case(100000, lambda index: 1 << 59) for _ in range(5)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(1, 2, 2)])]),
    document([(3, [(1, 2, 2), (2, 3, 2)])]),
    document([(2, [(1, 2, 4), (1, 2, 2)])]),
    document([(4, [(1, 2, 2), (1, 2, 4), (3, 4, 8), (2, 3, 16)])]),
])
suite.add_many("03_boundary", [
    document([(2, [(1, 1, 2), (1, 2, 4)])]),
    document([(2, [(1, 2, 1 << 59)])]),
    document([path_case(100000, lambda index: 2)]),
    document([path_case(1000, lambda index: 1 << 59)]),
])
suite.add_many("04_structured", [
    document([path_case(10, lambda index: 1 << (index % 59 + 1))]),
    document([path_case(10, lambda index: 1 << (60 - index % 59))]),
    document([star_case(50, lambda index: 4)]),
    document([(5, [(1, 2, 2), (1, 2, 4), (1, 2, 8), (2, 3, 8), (3, 4, 2), (4, 5, 4)])]),
    document([(6, [(index, index + 1, 2 if index % 2 else 4) for index in range(1, 6)]
                + [(1, 6, 8)])]),
])
suite.add_many("05_adversarial", [
    document([(4, [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 1, 4), (1, 3, 4)])]),
    document([(3, [(1, 2, 8), (2, 3, 2), (1, 3, 4)])]),
    document([(2000, [(index, index + 1, 2) for index in range(1, 2000)]
                + [(index, index + 2, 4) for index in range(1, 1999)]
                + [(1, 2000, 1 << 59)])]),
    document([(2, [(1, 2, 2), (1, 2, 2), (1, 2, 4)])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng, rng.randint(2, 30), rng.randint(0, 40))
     for _ in range(rng.randint(1, 5))]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    weights = [2, 4, 8]
    for first in weights:
        for second in weights:
            for third in weights:
                cases.append((3, [(1, 2, first), (2, 3, second), (1, 3, third)]))
    for first in weights:
        for second in weights:
            for third in weights:
                cases.append((4, [(1, 2, first), (2, 3, second), (3, 4, third)]))
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    SAMPLE.replace(" ", "  "),
    SAMPLE.replace("\n", "\r\n"),
    SAMPLE.replace(" ", "\t"),
])
suite.add_many("11_state", [
    document([(4, [(1, 2, 2), (2, 3, 4), (3, 4, 8)]),
              (4, [(1, 2, 2), (2, 3, 4), (3, 4, 8)])]),
    document([(4, [(1, 2, 2), (2, 3, 4), (3, 4, 8)]),
              (3, [(1, 2, 8), (2, 3, 2)])]),
    document([(3, [(1, 2, 8), (2, 3, 2)]),
              (4, [(1, 2, 2), (2, 3, 4), (3, 4, 8)])]),
])
suite.add_many("12_numeric", [
    document([(2, [(1, 2, 1 << 59), (1, 2, 2)])]),
    document([(3, [(1, 2, 1 << 59), (2, 3, 1 << 59)])]),
    document([path_case(1000, lambda index: 1 << (index % 59 + 1))]),
    document([(2, [(1, 2, 2), (1, 2, 4), (1, 2, 8)])]),
])
suite.add("13_long_run", "five_full_paths",
          document([path_case(100000, lambda index: 1 << (index % 59 + 1))
                    for _ in range(5)]))


def extreme_case():
    edges = [(index, index + 1, 1 << 59) for index in range(1, 100000)]
    for _ in range(100001):
        edges.append((generator.randint(1, 100000), generator.randint(1, 100000), 1 << 59))
    return (100000, edges)


suite.add("14_extreme", "all_maximum", document([extreme_case()]))
suite.add_many("15_envelope", [
    "1\n3\n1 2 0002\n2 3 4\n",
    "1\r\n3\r\n1 2 2\r\n2 3 4\r\n",
    "1\n3\n1\t2\t2\n2\t3\t4\n",
    " 1 \n 3 \n 1  2  2 \n 2  3  4 \n",
])
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 2\n2 3 4", raw=True)
suite.skip("16_recursion", "Kruskal uses an iterative disjoint set with path halving, so no recursion exists")
suite.add("17_memory", "parallel_edges",
          document([(2, [(1, 2, 1 << 59) for _ in range(200000)])]))
suite.skip("18_precision", "costs are exact powers of two and the exponent total stays below six million, exact in 64 bits")
suite.skip("19_collision", "edges are ordered by a small integer exponent and no hashing or key clustering is used")
suite.add("20_heuristic_trap", "nearest_edge_greedy",
          document([(4, [(1, 2, 2), (2, 3, 2), (3, 4, 8), (4, 1, 2), (1, 3, 4)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
