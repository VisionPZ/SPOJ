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

SAMPLE = ("2\n4\n1 2 3\n2 3 2\n4 3 2\n"
          "6\n1 2 3\n2 3 4\n2 4 1\n4 5 8\n5 6 5\n")


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        node_count = int(tokens[position])
        position += 1
        adjacency = [[] for _ in range(node_count + 1)]
        for _ in range(node_count - 1):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            length = int(tokens[position + 2])
            position += 3
            adjacency[first].append((second, length))
            adjacency[second].append((first, length))
        parent = [0] * (node_count + 1)
        parent_weight = [0] * (node_count + 1)
        order = [1]
        parent[1] = -1
        for node in order:
            for neighbor, length in adjacency[node]:
                if neighbor == parent[node]:
                    continue
                parent[neighbor] = node
                parent_weight[neighbor] = length
                order.append(neighbor)
        size = [1] * (node_count + 1)
        total = 0
        for node in reversed(order[1:]):
            total += 2 * min(size[node], node_count - size[node]) * parent_weight[node]
            size[parent[node]] += size[node]
        lines.append(f"Case #{case_index}: {total}")
    return "\n".join(lines) + "\n"


def brute(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second, length in edges:
        adjacency[first].append((second, length))
        adjacency[second].append((first, length))
    distance = [[0] * (node_count + 1) for _ in range(node_count + 1)]
    for start in range(1, node_count + 1):
        stack = [(start, 0, 0)]
        while stack:
            node, parent, travelled = stack.pop()
            distance[start][node] = travelled
            for neighbor, length in adjacency[node]:
                if neighbor != parent:
                    stack.append((neighbor, node, travelled + length))
    best = 0
    for permutation in itertools.permutations(range(1, node_count + 1)):
        if any(permutation[index] == index + 1 for index in range(node_count)):
            continue
        best = max(best, sum(distance[index + 1][permutation[index]]
                             for index in range(node_count)))
    return best


assert oracle(SAMPLE) == "Case #1: 18\nCase #2: 62\n"

for trial in range(60):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 6)
    small = [(generator.randint(1, node - 1), node, generator.randint(1, 9))
             for node in range(2, count + 1)]
    document_text = f"1\n{count}\n" + "".join(
        f"{first} {second} {length}\n" for first, second, length in small)
    assert oracle(document_text) == f"Case #1: {brute(count, small)}\n", small


def document(cases):
    parts = [f"{len(cases)}\n"]
    for node_count, edges in cases:
        parts.append(f"{node_count}\n")
        parts.extend(f"{first} {second} {length}\n"
                     for first, second, length in edges)
    return "".join(parts)


def path(node_count, weight):
    return [(index, index + 1, weight(index) if callable(weight) else weight)
            for index in range(1, node_count)]


def star(node_count, center, weight):
    return [(center, leaf, weight)
            for leaf in range(1, node_count + 1) if leaf != center]


def random_tree(node_count, generator, max_weight):
    edges = [(generator.randint(1, node - 1), node, generator.randint(1, max_weight))
             for node in range(2, node_count + 1)]
    generator.shuffle(edges)
    return edges


def broom(node_count):
    handle = node_count // 2
    edges = [(index, index + 1, 1000000) for index in range(1, handle)]
    edges.extend((handle, leaf, 1) for leaf in range(handle + 1, node_count + 1))
    return edges


def binary_tree(node_count):
    return [(node // 2, node, node % 1000 + 1) for node in range(2, node_count + 1)]


def caterpillar(node_count):
    spine = node_count // 2
    edges = [(index, index + 1, index % 1000000 + 1) for index in range(1, spine)]
    edges.extend((leaf % spine + 1, leaf, 7)
                 for leaf in range(spine + 1, node_count + 1))
    return edges


def pruefer_edges(node_count, sequence):
    if node_count == 2:
        return [(1, 2, 1)]
    degree = [1] * (node_count + 1)
    for value in sequence:
        degree[value] += 1
    edges = []
    for value in sequence:
        leaf = next(node for node in range(1, node_count + 1) if degree[node] == 1)
        edges.append((leaf, value, len(edges) % 5 + 1))
        degree[leaf] -= 1
        degree[value] -= 1
    remaining = [node for node in range(1, node_count + 1) if degree[node] == 1]
    edges.append((remaining[0], remaining[1], len(edges) % 5 + 1))
    return edges


MAX_INPUT = document([(100000, star(100000, 100000, 1000000)) for _ in range(5)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100000, path(100000, 1000000)) for _ in range(5)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HOLI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, [(1, 2, 1)])]),
    document([(2, [(2, 1, 1000000)])]),
    document([(3, path(3, 5))]),
    document([(3, star(3, 2, 7))]),
])
suite.add_many("03_boundary", [
    document([(100000, path(100000, 1))]),
    document([(100000, star(100000, 100000, 1000000))]),
    document([(2, [(1, 2, 999999)])]),
])
suite.add_many("04_structured", [
    document([(1000, path(1000, lambda index: index))]),
    document([(1000, path(1000, lambda index: 1000 - index))]),
    document([(1000, star(1000, 1, 1))]),
    document([(1000, path(1000, lambda index: index % 7 + 1))]),
])
suite.add_many("05_adversarial", [
    document([(100000, broom(100000))]),
    document([(65535, binary_tree(65535))]),
    document([(100000, caterpillar(100000))]),
])


def random_document(generator, count):
    cases = []
    for _ in range(count):
        node_count = generator.randint(2, 2000)
        cases.append((node_count, random_tree(node_count, generator, 1000000)))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=2)


def exhaustive_blocks():
    cases = []
    for node_count in range(2, 6):
        for sequence in itertools.product(range(1, node_count + 1),
                                          repeat=max(0, node_count - 2)):
            cases.append((node_count, pruefer_edges(node_count, sequence)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_stars", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_max_paths", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 \n 1  2  3 \n2 3 2\n4 3 2\n6\n1 2 3\n2 3 4\n2 4 1\n4 5 8\n5 6 5\n",
    "2\r\n4\r\n1 2 3\r\n2 3 2\r\n4 3 2\r\n6\r\n1 2 3\r\n2 3 4\r\n2 4 1\r\n4 5 8\r\n5 6 5\r\n",
    "2\n4\n1\t2\t3\n2\t3\t2\n4\t3\t2\n6\n1 2 3\n2 3 4\n2 4 1\n4 5 8\n5 6 5\n",
])
suite.add_many("11_state", [
    document([(4, path(4, 3)), (4, path(4, 3))]),
    document([(4, path(4, 3)), (4, star(4, 1, 3))]),
])
suite.add("12_numeric", "max_weight_path", document([(100000, path(100000, 999999))]))
suite.add("13_long_run", "five_stars", document([(100000, star(100000, 1, 1)) for _ in range(5)]))
suite.add("14_extreme", "three_heavy_paths", document([(100000, path(100000, 1000000)) for _ in range(3)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 5\n2 3 7", raw=True)
suite.add("15_envelope", "leading_zero_weight", "1\n2\n01 02 0000005\n")
suite.add("16_recursion", "deep_chain", document([(100000, [(index + 1, index, 2)
                                                             for index in range(1, 100000)])]))
suite.add("17_memory", "wide_paths", document([(50000, path(50000, 1)) for _ in range(5)]))
suite.skip("18_precision", "the answer is a sum of products of integers, exact in 64 bits")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the edge contribution 2 min(side, n - side) w is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes "
      f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B")
