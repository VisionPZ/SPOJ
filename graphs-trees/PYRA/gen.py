#!/usr/bin/env python3
import heapq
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

SAMPLE = "2\n7\n0 1\n2 0\n0 3\n2 4\n5 2\n6 3\n3\n1 2\n1 0\n"
MAX_NODES = 10000
MAX_TESTS = 25


def oracle_case(node_count, edges):
    adjacency = [[] for _ in range(node_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [-1] * node_count
    parent[0] = -2
    order = [0]
    for node in order:
        for neighbour in adjacency[node]:
            if parent[neighbour] == -1:
                parent[neighbour] = node
                order.append(neighbour)
    size = [1] * node_count
    for node in reversed(order[1:]):
        size[parent[node]] += size[node]
    return 2 * sum(size) - node_count


def brute_case(node_count, edges):
    adjacency = [[] for _ in range(node_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)

    def walk(node, parent):
        length = 1
        total = 0
        for neighbour in adjacency[node]:
            if neighbour == parent:
                continue
            child_length, child_total = walk(neighbour, node)
            length += child_length + 1
            total += child_total
        return length, total + length

    return walk(0, -1)[1]


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 9)
    sample_edges = [(generator.randrange(node), node) for node in range(1, count)]
    assert oracle_case(count, sample_edges) == brute_case(count, sample_edges), (
        count, sample_edges)

assert oracle_case(7, [(0, 1), (2, 0), (0, 3), (2, 4), (5, 2), (6, 3)]) == 25
assert oracle_case(3, [(1, 2), (1, 0)]) == 9


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    test_count = int(tokens[position])
    position += 1
    for _ in range(test_count):
        node_count = int(tokens[position])
        position += 1
        edges = []
        for _ in range(node_count - 1):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append(str(oracle_case(node_count, edges)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "25\n9\n"


def document(tests):
    lines = [str(len(tests))]
    for node_count, edges in tests:
        lines.append(str(node_count))
        for first, second in edges:
            lines.append(f"{first} {second}")
    return "\n".join(lines) + "\n"


def chain(node_count, reverse=False, shuffle_seed=None):
    edges = [(index, index + 1) for index in range(node_count - 1)]
    if reverse:
        edges.reverse()
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(edges)
    return node_count, edges


def star(node_count, center=0, shuffle_seed=None):
    edges = [(center, node) for node in range(node_count) if node != center]
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(edges)
    return node_count, edges


def binary_tree(node_count, shuffle_seed=None):
    edges = [((node - 1) // 2, node) for node in range(1, node_count)]
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(edges)
    return node_count, edges


def random_tree(generator, node_count):
    return node_count, [(generator.randrange(node), node)
                        for node in range(1, node_count)]


def broom(node_count):
    spine = node_count // 2
    edges = [(index, index + 1) for index in range(spine - 1)]
    for node in range(spine, node_count):
        edges.append((spine - 1, node))
    return node_count, edges


def caterpillar(node_count):
    spine = node_count // 2
    edges = [(index, index + 1) for index in range(spine - 1)]
    for node in range(spine, node_count):
        edges.append((node % spine, node))
    return node_count, edges


def double_star(node_count):
    edges = [(0, 1)]
    for node in range(2, node_count):
        edges.append((node % 2, node))
    return node_count, edges


def alternating_path(node_count):
    edges = []
    for index in range(node_count - 1):
        if index % 2 == 0:
            edges.append((index, index + 1))
        else:
            edges.append((index + 1, index))
    return node_count, edges


def pruefer_edges(sequence, node_count):
    degree = [1] * node_count
    for value in sequence:
        degree[value] += 1
    leaves = [node for node in range(node_count) if degree[node] == 1]
    heapq.heapify(leaves)
    edges = []
    for value in sequence:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, value))
        degree[leaf] -= 1
        degree[value] -= 1
        if degree[value] == 1:
            heapq.heappush(leaves, value)
    remaining = [node for node in range(node_count) if degree[node] == 1]
    edges.append((remaining[0], remaining[1]))
    return edges


def exhaustive_trees():
    trees = []
    for node_count in range(2, 6):
        for sequence in itertools.product(range(node_count), repeat=node_count - 2):
            trees.append((node_count, pruefer_edges(list(sequence), node_count)))
    for sequence in itertools.islice(itertools.product(range(6), repeat=4), 64):
        trees.append((6, pruefer_edges(list(sequence), 6)))
    return trees


MAX_INPUT = document([chain(MAX_NODES, shuffle_seed=100 + index)
                      for index in range(MAX_TESTS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([chain(MAX_NODES, shuffle_seed=200 + index)
                       for index in range(MAX_TESTS)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PYRA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(0, 1)])]),
    document([(1, [])] * MAX_TESTS),
    document([(3, [(0, 1), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(2, [(1, 0)])]),
    document([star(MAX_NODES)]),
    document([star(MAX_NODES, center=MAX_NODES - 1)]),
])
suite.add_many("04_structured", [
    document([chain(1000)]),
    document([chain(1000, reverse=True)]),
    document([star(1000)]),
    document([binary_tree(1000)]),
    document([alternating_path(1000)]),
    document([star(1000, center=500)]),
])
suite.add_many("05_adversarial", [
    document([broom(MAX_NODES)]),
    document([caterpillar(MAX_NODES)]),
    document([double_star(MAX_NODES)]),
])

suite.random_cases(lambda rng, count: document(
    [random_tree(rng, rng.randint(1, 400)) for _ in range(count)]),
    seeds=32, per_seed=6)


def exhaustive_blocks():
    trees = exhaustive_trees()
    for index in range(0, len(trees), 20):
        yield f"g{index:03d}", document(trees[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_five_max_chains", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_five_max_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  0 \n 1  2 \n",
    "1\r\n3\r\n1 0\r\n1 2\r\n",
    "1\n3\n1\t0\n1\t2\n",
    "\n\n1\n\n3\n\n0 1\n\n1 2\n\n",
    "1 \n3 \n0 1 \n1 2 \n",
])
suite.add_many("11_state", [
    document([(3, [(0, 1), (1, 2)])] * 2),
    document([(4, [(1, 0), (2, 0), (3, 0)])]),
    document([(4, [(3, 0), (0, 1), (0, 2)])]),
    document([chain(5), star(5), chain(5), star(5)]),
])
suite.add_many("12_numeric", [
    document([chain(MAX_NODES)]),
    document([star(MAX_NODES, shuffle_seed=501)]),
    document([chain(MAX_NODES - 1, reverse=True)]),
])
suite.add("13_long_run", "twenty_five_max_stars",
          document([star(MAX_NODES) for _ in range(MAX_TESTS)]))
suite.add("14_extreme", "every_shape_at_max", document([
    chain(MAX_NODES, shuffle_seed=300 + index) if index % 5 == 0 else
    star(MAX_NODES, shuffle_seed=300 + index) if index % 5 == 1 else
    binary_tree(MAX_NODES, shuffle_seed=300 + index) if index % 5 == 2 else
    broom(MAX_NODES) if index % 5 == 3 else
    random_tree(random.Random(300 + index), MAX_NODES)
    for index in range(MAX_TESTS)
]))
suite.add("15_envelope", "no_final_newline", "1\n3\n0 1\n1 2", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1 \n3 \n0\t1 \n1\t2 \n")
suite.add("15_envelope", "leading_zeros", "1\n3\n00 01\n01 02\n")
suite.add("15_envelope", "crlf_no_final_newline", "1\r\n3\r\n0 1\r\n1 2", raw=True)
suite.add("16_recursion", "deepest_chain", document([chain(MAX_NODES, reverse=True)]))
suite.add("17_memory", "twenty_five_max_binaries", document(
    [binary_tree(MAX_NODES, shuffle_seed=400 + index) for index in range(MAX_TESTS)]))
suite.skip("18_precision", "the answer is exact integer arithmetic; no rounding or "
                           "floating point is involved anywhere")
suite.skip("19_collision", "no hashing is used; nodes are indexed directly by their "
                           "integer id in adjacency lists")
suite.skip("20_heuristic_trap", "the length formula is exact for every tree shape; "
                               "no greedy or heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
