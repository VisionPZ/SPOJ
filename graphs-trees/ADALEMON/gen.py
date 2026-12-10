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

sys.setrecursionlimit(30000)


def canonical(node_count, adjacency, removed):
    alive = [node for node in range(node_count) if node != removed]
    if not alive:
        return ()
    if len(alive) == 1:
        return ("single",)
    root = alive[0]
    parent = [-2] * node_count
    parent[root] = -1
    order = [root]
    for node in order:
        for neighbor in adjacency[node]:
            if neighbor != removed and parent[neighbor] == -2:
                parent[neighbor] = node
                order.append(neighbor)
    sizes = [1] * node_count
    for node in reversed(order):
        if parent[node] >= 0:
            sizes[parent[node]] += sizes[node]
    total = len(alive)
    centers = []
    for node in order:
        largest = total - sizes[node]
        for neighbor in adjacency[node]:
            if neighbor != removed and parent[neighbor] == node and sizes[neighbor] > largest:
                largest = sizes[neighbor]
        if largest * 2 <= total:
            centers.append(node)
    def root_sig(center, blocked):
        rooted_parent = [-2] * node_count
        rooted_parent[center] = -1
        rooted_order = [center]
        for node in rooted_order:
            for neighbor in adjacency[node]:
                if neighbor != removed and neighbor != blocked and rooted_parent[neighbor] == -2:
                    rooted_parent[neighbor] = node
                    rooted_order.append(neighbor)
        signatures = {}
        for node in reversed(rooted_order):
            signatures[node] = tuple(sorted(signatures[neighbor] for neighbor in adjacency[node]
                                            if neighbor != removed and neighbor != blocked and rooted_parent[neighbor] == node))
        return signatures[center]
    if len(centers) == 1:
        return (root_sig(centers[0], -1),)
    return tuple(sorted([root_sig(centers[0], centers[1]), root_sig(centers[1], centers[0])]))


def parse(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    cases = []
    for _ in range(case_count):
        node_count = tokens[position]
        position += 1
        edges = []
        for _ in range(node_count - 1):
            edges.append((tokens[position], tokens[position + 1]))
            position += 2
        cases.append((node_count, edges))
    return cases


def oracle(text):
    answers = []
    for node_count, edges in parse(text):
        if node_count == 1:
            answers.append("1")
            continue
        adjacency = [[] for _ in range(node_count)]
        degree = [0] * node_count
        for first, second in edges:
            adjacency[first].append(second)
            adjacency[second].append(first)
            degree[first] += 1
            degree[second] += 1
        leaves = [node for node in range(node_count) if degree[node] == 1]
        forms = {canonical(node_count, adjacency, leaf) for leaf in leaves}
        answers.append(str(len(forms)))
    return "\n".join(answers) + "\n"


def make_text(cases):
    lines = [str(len(cases))]
    for node_count, edges in cases:
        lines.append(str(node_count))
        for first, second in edges:
            lines.append(f"{first} {second}")
    return "\n".join(lines) + "\n"


def build_tree(rng, node_count, shape):
    if shape == "star":
        return [(0, node) for node in range(1, node_count)]
    if shape == "path":
        return [(node, node + 1) for node in range(node_count - 1)]
    if shape == "reversed_path":
        return [(node + 1, node) for node in range(node_count - 1)]
    if shape == "binary":
        return [((node - 1) // 2, node) for node in range(1, node_count)]
    if shape == "broom":
        stem = node_count // 2
        edges = [(node, node + 1) for node in range(stem)]
        edges += [(stem, node) for node in range(stem + 1, node_count)]
        return edges
    if shape == "caterpillar":
        spine = node_count // 2
        edges = [(node, node + 1) for node in range(spine - 1)]
        edges += [(index % spine, spine + index) for index in range(node_count - spine)]
        return edges
    return [(rng.randrange(node), node) for node in range(1, node_count)]


SAMPLE = """5
4
0 1
0 2
0 3
4
0 1
1 3
3 2
6
0 2
1 2
2 3
3 5
3 4
7
1 2
0 1
2 3
2 4
3 5
6 5
9
0 1
1 2
2 3
3 4
4 5
2 6
3 7
4 8
"""
SAMPLE_OUT = """1
1
1
3
4
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("4\n1\n2\n0 1\n3\n0 1\n1 2\n2\n0 1\n") == "1\n1\n1\n1\n"
assert oracle("1\n11\n6 1\n3 6\n4 3\n2 3\n0 6\n5 2\n10 4\n8 1\n7 10\n9 0\n") == "3\n"
assert oracle("1\n6\n0 1\n1 2\n2 3\n3 4\n4 5\n") == "1\n"
assert oracle("1\n6\n0 1\n0 2\n0 3\n3 4\n4 5\n") == "2\n"

suite = Suite("ADALEMON", oracle, ROOT, level=2,
              max_input_bytes=30000, max_output_bytes=300)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    make_text([(1, [])]),
    make_text([(2, [(0, 1)])]),
    make_text([(3, [(0, 1), (1, 2)])]),
    make_text([(4, [(0, 1), (0, 2), (0, 3)])]),
    make_text([(1, []), (2, [(0, 1)])]),
    make_text([(11, [(6, 1), (3, 6), (4, 3), (2, 3), (0, 6), (5, 2), (10, 4), (8, 1), (7, 10), (9, 0)])]),
    make_text([(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)])]),
])
suite.add_many("03_boundary", [
    make_text([(3000, build_tree(random.Random(1), 3000, "path"))]),
    make_text([(2999, build_tree(random.Random(2), 2999, "path"))]),
    make_text([(3000, build_tree(random.Random(3), 3000, "star"))]),
    make_text([(100, [(node, node + 1) for node in range(99)])]),
])
suite.add_many("04_structured", [
    make_text([(300, build_tree(random.Random(4), 300, "binary"))]),
    make_text([(300, build_tree(random.Random(5), 300, "broom"))]),
    make_text([(300, build_tree(random.Random(6), 300, "caterpillar"))]),
    make_text([(300, build_tree(random.Random(7), 300, "path"))]),
    make_text([(300, build_tree(random.Random(8), 300, "star"))]),
    make_text([(200, list(reversed(build_tree(random.Random(8), 200, "broom"))))]),
])
suite.add_many("05_adversarial", [
    make_text([(3000, build_tree(random.Random(9), 3000, "reversed_path"))]),
    make_text([(2500, build_tree(random.Random(10), 2500, "star"))]),
    make_text([(1500, build_tree(random.Random(11), 1500, "star"))]),
    make_text([(2000, build_tree(random.Random(12), 2000, "caterpillar"))]),
])
random_serial = [0]


def random_block(rng, _count):
    serial = random_serial[0]
    random_serial[0] += 1
    cases = []
    for _ in range(6):
        node_count = rng.randint(20, 300)
        cases.append((node_count, build_tree(rng, node_count, "random")))
    return make_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    from itertools import product
    cases = []
    for node_count in range(1, 6):
        if node_count == 1:
            cases.append((1, []))
            continue
        for sequence in product(range(node_count), repeat=node_count - 2):
            degree = [1] * node_count
            for value in sequence:
                degree[value] += 1
            edges = []
            for value in sequence:
                leaf = next(index for index in range(node_count) if degree[index] == 1)
                edges.append((leaf, value))
                degree[leaf] -= 1
                degree[value] -= 1
            remaining = [index for index in range(node_count) if degree[index] == 1]
            edges.append((remaining[0], remaining[1]))
            cases.append((node_count, edges))
    for start in range(0, len(cases), 10):
        yield f"g{start:04d}", make_text(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)

case_rng = random.Random(777)
small_cases = []
for _ in range(100):
    node_count = 30
    small_cases.append((node_count, build_tree(case_rng, node_count, "random")))
suite.add("08_max_input", "one_long_path", make_text([(3000, list(reversed(build_tree(random.Random(13), 3000, "path"))))]))
suite.add("09_max_output", "hundred_cases", make_text(small_cases))
suite.add_many("10_format", [
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n"), ""),
    ("spaces", " 1 \n 4 \n 0  1 \n 0  2 \n 0  3 \n", ""),
])
suite.add_many("11_state", [
    make_text([(10, build_tree(random.Random(21), 10, "path"))] * 5),
    make_text([(10, build_tree(random.Random(22), 10, "star"))] * 5),
    make_text([(10, build_tree(random.Random(23), 10, "path")),
               (10, build_tree(random.Random(24), 10, "star")),
               (10, build_tree(random.Random(25), 10, "broom"))]),
])
suite.add_many("12_numeric", [
    make_text([(3000, build_tree(random.Random(31), 3000, "binary"))]),
    make_text([(3000, build_tree(random.Random(32), 3000, "broom"))]),
])
suite.add("13_long_run", "hundred_small_cases", make_text([
    (30, build_tree(random.Random(100 + index), 30, "random")) for index in range(100)
]))
suite.add("14_extreme", "max_nodes_max_labels", make_text([
    (3000, [(2999 - first, 2999 - second)
            for first, second in build_tree(random.Random(41), 3000, "star")])
]))
suite.add("15_envelope", "no_trailing_newline", "1\n2\n0 1", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", "1\n0004\n0000 0001\n0000 0002\n0000 0003\n", ""),
    ("tabs", "1\n4\n0\t1\n0\t2\n0\t3\n", ""),
    ("trailing_spaces", "1 \n4 \n0 1 \n0 2 \n0 3 \n", ""),
])
suite.add("16_recursion", "deep_chain", make_text([
    (3000, [(2999 - node, 2998 - node) for node in range(2999)])
]))
suite.add_many("19_collision", [
    make_text([(3000, list(reversed(build_tree(random.Random(51), 3000, "star"))))]),
    make_text([(1024, [(0, node) for node in range(1, 1024)])]),
])

suite.skip("17_memory", "The largest tree holds 3000 nodes and the tables are linear arrays; memory stays far below 1536 MB.")
suite.skip("18_precision", "Every count is an exact small integer, so no floating point value enters the answer.")
suite.skip("20_heuristic_trap", "Canonical subtree numbering is exact; the program makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
