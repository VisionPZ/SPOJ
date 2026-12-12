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

SAMPLE = ("3\n5 4\n1 2\n4 2\n2 3\n4 5\n5 5\n1 2\n1 3\n3 2\n3 4\n5 4\n"
          "4 6\n1 3\n1 4\n2 1\n3 2\n4 2\n4 3\n")


def find_bridges(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for identifier, (first, second) in enumerate(edges):
        adjacency[first].append((second, identifier))
        adjacency[second].append((first, identifier))
    discovery = [0] * (node_count + 1)
    low = [0] * (node_count + 1)
    timer = 0
    result = set()
    for start in range(1, node_count + 1):
        if discovery[start]:
            continue
        timer += 1
        discovery[start] = low[start] = timer
        stack = [(start, -1, 0)]
        while stack:
            node, parent_edge, position = stack[-1]
            if position < len(adjacency[node]):
                stack[-1] = (node, parent_edge, position + 1)
                following, identifier = adjacency[node][position]
                if identifier == parent_edge:
                    continue
                if discovery[following]:
                    low[node] = min(low[node], discovery[following])
                else:
                    timer += 1
                    discovery[following] = low[following] = timer
                    stack.append((following, identifier, 0))
            else:
                stack.pop()
                if stack:
                    parent = stack[-1][0]
                    low[parent] = min(low[parent], low[node])
                    if low[node] > discovery[parent]:
                        result.add((min(node, parent), max(node, parent)))
    return sorted(result)


def format_case(index, bridges):
    if not bridges:
        return f"Caso #{index}\nSin bloqueos\n"
    lines = [f"Caso #{index}", str(len(bridges))]
    lines.extend(f"{first} {second}" for first, second in bridges)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    case_count = tokens[position]
    position += 1
    parts = []
    for case_index in range(1, case_count + 1):
        node_count = tokens[position]
        edge_count = tokens[position + 1]
        position += 2
        edges = []
        for _ in range(edge_count):
            edges.append((tokens[position], tokens[position + 1]))
            position += 2
        parts.append(format_case(case_index, find_bridges(node_count, edges)))
    return "".join(parts)


assert oracle(SAMPLE) == ("Caso #1\n4\n1 2\n2 3\n2 4\n4 5\n"
                          "Caso #2\n2\n3 4\n4 5\n"
                          "Caso #3\nSin bloqueos\n")

for node_count in range(1, 6):
    possible = list(itertools.combinations(range(1, node_count + 1), 2))
    for size in range(0, len(possible) + 1):
        for subset in itertools.combinations(possible, size):
            edges = list(subset)
            result = find_bridges(node_count, edges)
            tree_bridges = []
            for edge in edges:
                parent = list(range(node_count + 1))

                def root(node):
                    while parent[node] != node:
                        parent[node] = parent[parent[node]]
                        node = parent[node]
                    return node

                for other in edges:
                    if other != edge:
                        parent[root(other[0])] = root(other[1])
                if root(edge[0]) != root(edge[1]):
                    tree_bridges.append((min(edge), max(edge)))
            assert result == sorted(tree_bridges), (node_count, edges, result, tree_bridges)


def tree_edges(node_count, shape):
    if shape == "path":
        return [(index, index + 1) for index in range(1, node_count)]
    if shape == "star":
        return [(1, index) for index in range(2, node_count + 1)]
    if shape == "binary":
        return [(index // 2, index) for index in range(2, node_count + 1)]
    raise ValueError(shape)


def case_text(node_count, edges):
    return f"{node_count} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


def document(cases):
    return f"{len(cases)}\n" + "".join(case_text(n, e) for n, e in cases)


def complete_edges(node_count):
    return list(itertools.combinations(range(1, node_count + 1), 2))


generator = random.Random(20261218)
MAX_INPUT = document([(700, complete_edges(700))] +
                     [(10, tree_edges(10, "path"))] * 199)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(700, tree_edges(700, "path"))] * 200)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EC_P", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(1, 2)])]),
    document([(3, [(1, 2), (2, 3), (3, 1)])]),
    document([(2, [(1, 2), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(700, tree_edges(700, "path")), (700, complete_edges(700)),
              (700, tree_edges(700, "star")),
              (700, [(index, index % 700 + 1) for index in range(1, 701)])]),
])
suite.add_many("04_structured", [
    document([(4, [(1, 2), (2, 3), (3, 1), (3, 4)])]),
    document([(6, [(1, 2), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6), (3, 4)])]),
    document([(5, [(1, 2), (1, 3), (1, 4), (1, 5)])]),
    document([(4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)])]),
])
suite.add_many("05_adversarial", [
    document([(700, tree_edges(700, "binary")),
              (700, complete_edges(700)[:-1]),
              (700, list(reversed(tree_edges(700, "path")))),
              (700, list(reversed(tree_edges(700, "star"))))]),
])
def random_connected(rng):
    node_count = rng.randint(2, 8)
    edges = set()
    for node in range(2, node_count + 1):
        edges.add((rng.randint(1, node - 1), node))
    possible = list(itertools.combinations(range(1, node_count + 1), 2))
    rng.shuffle(possible)
    for edge in possible:
        if rng.random() < 0.4:
            edges.add(edge)
    return (node_count, sorted(edges))


suite.random_cases(lambda rng, count: document(
    [random_connected(rng) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    candidates = []
    for node_count in (4, 5):
        possible = list(itertools.combinations(range(1, node_count + 1), 2))
        for size in range(node_count - 1, len(possible) + 1):
            for subset in itertools.combinations(possible, size):
                parent = list(range(node_count + 1))

                def root(node):
                    while parent[node] != node:
                        node = parent[node]
                    return node

                for first, second in subset:
                    parent[root(first)] = root(second)
                if len({root(node) for node in range(1, node_count + 1)}) == 1:
                    candidates.append((node_count, list(subset)))
    for index in range(0, len(candidates), 10):
        yield f"g{index:03d}", document(candidates[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_and_many", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_paths", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 1 \n 1 2 \n",
    "1\r\n2 1\r\n1 2\r\n",
    "1\n2\t1\n1\t2\n",
])
suite.add_many("11_state", [
    document([(3, [(1, 2), (2, 3)]), (3, [(1, 2), (2, 3)])]),
    document([(3, [(1, 2), (2, 3)]), (3, [(1, 2), (2, 3), (1, 3)])]),
    document([(3, [(1, 2), (2, 3), (1, 3)]), (3, [(1, 2), (2, 3)])]),
])
suite.add_many("12_numeric", [
    document([(700, complete_edges(700)), (1, [])]),
    document([(1, []), (2, [(1, 2)]), (700, tree_edges(700, "path"))]),
])
suite.add("13_long_run", "many_stars", document([(700, tree_edges(700, "star"))] * 200))
suite.add("14_extreme", "dense_then_paths", document(
    [(700, complete_edges(700))] + [(700, tree_edges(700, "path"))] * 199))
suite.add("15_envelope", "no_final_newline", "1\n2 1\n1 2", raw=True)
suite.add("15_envelope", "blank_lines", "\n1\n\n2 1\n\n1 2\n\n")
suite.add("15_envelope", "trailing_spaces", "1\n2 1 \n1 2 \n")
suite.add("16_recursion", "deep_path", document([(700, tree_edges(700, "path"))]))
suite.add("17_memory", "dense_graph", document([(700, complete_edges(700))]))
suite.skip("18_precision", "all results are integer node pairs, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the bridge search is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
