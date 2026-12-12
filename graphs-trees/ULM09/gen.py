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

SAMPLE = """7 11
0 1 7
0 3 5
1 2 8
1 3 9
1 4 7
2 4 5
3 4 15
3 5 6
4 5 8
4 6 9
5 6 11
0 0
"""


def mst_weight(vertex_count, edges):
    parent = list(range(vertex_count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    kept = 0
    for weight, first, second in sorted(edges):
        root_first = find(first)
        root_second = find(second)
        if root_first != root_second:
            parent[root_first] = root_second
            kept += weight
    return kept


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    lines = []
    while position + 1 < len(tokens):
        vertex_count = tokens[position]
        edge_count = tokens[position + 1]
        position += 2
        if vertex_count == 0 and edge_count == 0:
            break
        edges = []
        total = 0
        for _ in range(edge_count):
            first, second, weight = tokens[position:position + 3]
            position += 3
            edges.append((weight, first, second))
            total += weight
        lines.append(str(total - mst_weight(vertex_count, edges)))
    return "\n".join(lines) + "\n"


def document(cases):
    text = ""
    for vertex_count, edges in cases:
        text += f"{vertex_count} {len(edges)}\n"
        for first, second, weight in edges:
            text += f"{first} {second} {weight}\n"
    return text + "0 0\n"


def path(vertex_count, weight):
    return (vertex_count, [(index, index + 1, weight) for index in range(vertex_count - 1)])


def star(vertex_count, weight):
    return (vertex_count, [(0, index, weight) for index in range(1, vertex_count)])


def random_case(rng):
    vertex_count = rng.randint(2, 40)
    edges = []
    for node in range(1, vertex_count):
        edges.append((rng.randrange(node), node, rng.randint(0, 1000000)))
    for _ in range(rng.randint(0, 40)):
        first = rng.randrange(vertex_count)
        second = rng.randrange(vertex_count)
        if first != second:
            edges.append((first, second, rng.randint(0, 1000000)))
    return (vertex_count, edges)


for trial in range(200):
    generator = random.Random(9100 + trial)
    case = random_case(generator)
    edges = [(weight, first, second) for first, second, weight in case[1]]
    total = sum(weight for weight, _, _ in edges)
    text = document([case])
    assert oracle(text) == f"{total - mst_weight(case[0], edges)}\n", case


generator = random.Random(20261211)
BIG_VERTICES = 200000
MAX_INPUT = document([(BIG_VERTICES, path(BIG_VERTICES, 10000)[1] + [(0, 2, 10000)])])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(3, [(0, 1, 1), (1, 2, 1), (0, 2, 2147483645)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ULM09", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(0, 1, 5)])]),
    document([(2, [(0, 1, 0)])]),
    document([(3, [(0, 1, 1), (1, 2, 2)])]),
])
suite.add_many("03_boundary", [
    document([(2, [(0, 1, 2147483647)])]),
    document([(3, [(0, 1, 1073741823), (1, 2, 1073741823)])]),
    document([path(200000, 0)]),
    document([(2, [(0, 1, 1)])]),
])
suite.add_many("04_structured", [
    document([(5, [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 4, 4)])]),
    document([(5, [(0, 1, 4), (1, 2, 3), (2, 3, 2), (3, 4, 1)])]),
    document([(6, [(index, index + 1, 7) for index in range(5)])]),
    document([(4, [(0, 1, 3), (1, 2, 3), (2, 3, 3), (0, 2, 3), (1, 3, 3)])]),
    document([(5, [(0, 1, 1), (0, 2, 9), (0, 3, 1), (0, 4, 9), (1, 2, 1)])]),
])
suite.add_many("05_adversarial", [
    document([(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1000000), (0, 3, 5)])]),
    document([(6, [(0, 1, 100), (1, 2, 100), (2, 3, 100), (3, 4, 100),
                   (4, 5, 100), (0, 5, 1)])]),
    document([(5, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 4, 0), (0, 4, 99)])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in range(3):
        for second in range(3):
            for third in range(3):
                cases.append((3, [(0, 1, first), (1, 2, second), (0, 2, third)]))
    for first in range(3):
        for second in range(3):
            for third in range(3):
                cases.append((4, [(0, 1, first), (1, 2, second), (2, 3, third)]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_path", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_saving", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7  11 \n0  1  7\n0 3 5\n1 2 8\n1 3 9\n1 4 7\n2 4 5\n3 4 15\n3 5 6\n4 5 8\n"
    "4 6 9\n5 6 11\n 0  0 \n",
    SAMPLE.replace("\n", "\r\n"),
    SAMPLE.replace(" ", "\t", 6),
])
suite.add_many("11_state", [
    document([(4, [(0, 1, 2), (1, 2, 3), (2, 3, 4)]),
              (4, [(0, 1, 2), (1, 2, 3), (2, 3, 4)])]),
    document([(4, [(0, 1, 2), (1, 2, 3), (2, 3, 4)]),
              (3, [(0, 1, 9), (1, 2, 1)])]),
    document([(3, [(0, 1, 9), (1, 2, 1)]),
              (4, [(0, 1, 2), (1, 2, 3), (2, 3, 4)])]),
])
suite.add_many("12_numeric", [
    document([(2, [(0, 1, 2147483646)])]),
    document([(3, [(0, 1, 1073741822), (1, 2, 1073741824)])]),
    document([(4, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (0, 3, 0)])]),
])
suite.add("13_long_run", "many_cases",
          document([(2, [(0, 1, 1)])] * 2000))
suite.add("14_extreme", "dense_path_9999",
          document([(BIG_VERTICES, path(BIG_VERTICES, 9999)[1] + [(0, 2, 9999)])]))
suite.add_many("15_envelope", [
    "007 011\n0\t1\t7\n0 3 5\n1 2 8\n1 3 9\n1 4 7\n2 4 5\n3 4 15\n3 5 6\n4 5 8\n"
    "4 6 9\n5 6 11\n0 0\n",
    SAMPLE.replace("\n", " \n"),
])
suite.add("15_envelope", "no_final_newline",
          document([(3, [(0, 1, 1), (1, 2, 2)])])[:-1], raw=True)
suite.skip("16_recursion", "Kruskal is iterative with path halving, so no recursion depth exists")
suite.add("17_memory", "star_tree", document([star(BIG_VERTICES, 1)]))
suite.skip("18_precision", "weights are integers and the total stays below 2^31, exact in 64 bits")
suite.skip("19_collision", "edges are ordered by weight only, with no hashing or key clustering")
suite.add("20_heuristic_trap", "heaviest_edge_needed",
          document([(3, [(0, 1, 10), (1, 2, 10), (0, 2, 1)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
