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

MAX_NODES = 100000
BRUTE_NODES = 14


def brute_cover(node_count, edges):
    best = node_count
    for mask in range(1 << node_count):
        count = bin(mask).count("1")
        if count >= best:
            continue
        if all((mask >> a) & 1 or (mask >> b) & 1 for a, b in edges):
            best = count
    return best


def matching_cover(node_count, edges):
    adjacency = [[] for _ in range(node_count)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    parent = [-1] * node_count
    order = []
    stack = [0]
    parent[0] = -2
    while stack:
        node = stack.pop()
        order.append(node)
        for neighbour in adjacency[node]:
            if parent[neighbour] == -1:
                parent[neighbour] = node
                stack.append(neighbour)
    matched = [False] * node_count
    count = 0
    for node in reversed(order):
        if matched[node]:
            continue
        if parent[node] >= 0 and not matched[parent[node]]:
            matched[node] = True
            matched[parent[node]] = True
            count += 1
    return count


def cover(node_count, edges):
    if node_count <= BRUTE_NODES:
        return brute_cover(node_count, edges)
    return matching_cover(node_count, edges)


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while position < len(tokens):
        node_count = int(tokens[position])
        position += 1
        edges = []
        for _ in range(node_count - 1):
            a = int(tokens[position]) - 1
            b = int(tokens[position + 1]) - 1
            position += 2
            edges.append((a, b))
        answers.append(str(cover(node_count, edges)))
    return "\n".join(answers) + "\n"


def tree_text(trees):
    parts = []
    for node_count, edges in trees:
        parts.append(str(node_count))
        parts.extend(f"{a} {b}" for a, b in edges)
    return "\n".join(parts) + "\n"


def path_tree(node_count):
    return (node_count, [(index, index + 1) for index in range(1, node_count)])


def star_tree(node_count):
    return (node_count, [(1, index) for index in range(2, node_count + 1)])


def binary_tree(node_count):
    return (node_count, [(index // 2, index) for index in range(2, node_count + 1)])


def random_tree(generator, node_count):
    edges = []
    for node in range(2, node_count + 1):
        edges.append((generator.randint(1, node - 1), node))
    return (node_count, edges)


assert oracle("3\n1 2\n1 3\n") == "1\n"
assert oracle("3\n1 2\n2 3\n") == "1\n"
assert oracle("1\n") == "0\n"
assert oracle("2\n1 2\n") == "1\n"
trap = [(1, v) for v in range(2, 8)] + [(2, v) for v in range(8, 14)]
assert oracle(tree_text([(13, trap)])) == "2\n"
for size in range(1, BRUTE_NODES + 1):
    sample_count, sample_edges = random_tree(random.Random(size), size)
    sample_edges = [(a - 1, b - 1) for a, b in sample_edges]
    assert brute_cover(sample_count, sample_edges) == matching_cover(sample_count, sample_edges), size

MAX_TREE = random_tree(random.Random(20261210), MAX_NODES)
MAX_INPUT = tree_text([MAX_TREE])
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("PT07X", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample("3\n1 2\n1 3\n")
suite.add_many("02_tiny", [
    tree_text([(1, [])]),
    tree_text([(2, [(1, 2)])]),
    tree_text([(4, [(1, 2), (2, 3), (3, 4)])]),
    tree_text([(3, [(1, 2), (2, 3)])]),
    tree_text([(4, [(1, 2), (1, 3), (1, 4)])]),
])
suite.add_many("03_boundary", [
    tree_text([star_tree(MAX_NODES)]),
    tree_text([binary_tree(MAX_NODES - 1)]),
    tree_text([random_tree(random.Random(99), MAX_NODES - 2)]),
])
suite.add_many("04_structured", [
    tree_text([path_tree(10), star_tree(10), binary_tree(10)]),
    tree_text([path_tree(1000)]),
    tree_text([star_tree(1000)]),
    tree_text([binary_tree(1000)]),
    tree_text([random_tree(random.Random(7), 1000)]),
])
suite.add_many("05_adversarial", [
    tree_text([(13, trap)]),
    tree_text([path_tree(5)]),
    tree_text([star_tree(5)]),
    tree_text([(6, [(1, 2), (1, 3), (1, 4), (2, 5), (2, 6)])]),
])


def random_block(generator, count):
    trees = []
    for _ in range(count):
        size = generator.randint(1, 60)
        trees.append(random_tree(generator, size))
    return tree_text(trees)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    trees = []
    for node_count in range(2, 7):
        for sequence in itertools.product(range(1, node_count + 1), repeat=max(0, node_count - 2)):
            if node_count == 2:
                trees.append((2, [(1, 2)]))
                continue
            degree = [1] * (node_count + 1)
            for value in sequence:
                degree[value] += 1
            edges = []
            for value in sequence:
                leaf = next(node for node in range(1, node_count + 1) if degree[node] == 1)
                edges.append((leaf, value))
                degree[leaf] -= 1
                degree[value] -= 1
            remaining = [node for node in range(1, node_count + 1) if degree[node] == 1]
            edges.append((remaining[0], remaining[1]))
            trees.append((node_count, edges))
    for start in range(0, len(trees), 20):
        yield f"g{start:04d}", tree_text(trees[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "path_max", tree_text([path_tree(MAX_NODES)]),
          expected=f"{MAX_NODES // 2}\n")
suite.add_many("10_format", [
    " 3 \n 1  2 \n 1  3 \n",
    "3\r\n1 2\r\n1 3\r\n",
    "3\n1\t2\n1\t3\n",
])
suite.add_many("11_state", [
    tree_text([path_tree(50)] * 10),
    tree_text([star_tree(50), path_tree(50)] * 5),
    tree_text([binary_tree(50)] * 10),
])
suite.add_many("12_numeric", [
    tree_text([path_tree(MAX_NODES - 3)]),
    tree_text([star_tree(MAX_NODES - 3)]),
])
suite.add("13_long_run", "many_trees",
          tree_text([random_tree(random.Random(index), 1000) for index in range(10)]))
suite.add("14_extreme", "binary_max", tree_text([binary_tree(MAX_NODES)]))
suite.add("15_envelope", "no_final_newline", "3\n1 2\n1 3", raw=True)
suite.add("15_envelope", "single_node", "1", raw=True)
suite.add("16_recursion", "deep_path", tree_text([path_tree(MAX_NODES - 4)]),
          expected=f"{(MAX_NODES - 4) // 2}\n")
suite.skip("17_memory",
           "two integer arrays per node and four edge arrays hold at most a few megabytes")
suite.skip("18_precision", "the answer is an exact small integer with no arithmetic rounding")
suite.skip("19_collision", "the tree is stored in flat adjacency arrays, not a hash container")
suite.skip("20_heuristic_trap",
           "the tree dynamic program is exact, though the greedy-only cover is not, as the trap tree shows")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
