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

SAMPLE = ("1\n10 7 1\n1 2 1 4 5 6 6 8 9 9\n0 9\n9 3\n3 4\n4 6\n4 5\n4 8\n"
          "1 3\n1 2\n2 7\n4 4\n8 6\n0 6\n7 0\n7 2\n0 0\n2 3\n")
SAMPLE_EXPECTED = "3\n3\n5\n7\n2\n1\n7\n"


def parse(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    tests = []
    for _ in range(test_count):
        node_count = int(tokens[position])
        query_count = int(tokens[position + 1])
        root = int(tokens[position + 2])
        position += 3
        shades = [int(tokens[position + offset]) for offset in range(node_count)]
        position += node_count
        adjacency = [[] for _ in range(node_count)]
        for _ in range(node_count - 1):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            position += 2
            adjacency[first].append(second)
            adjacency[second].append(first)
        queries = []
        for _ in range(query_count):
            queries.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        tests.append((node_count, root, shades, adjacency, queries))
    return tests


def answer_test(node_count, root, shades, adjacency, queries):
    parent = [0] * node_count
    depth = [0] * node_count
    order = []
    stack = [root]
    parent[root] = root
    while stack:
        node = stack.pop()
        order.append(node)
        for other in adjacency[node]:
            if other != parent[node]:
                parent[other] = node
                depth[other] = depth[node] + 1
                stack.append(other)
    tin = [0] * node_count
    for index, node in enumerate(order):
        tin[node] = index
    size = [1] * node_count
    for node in reversed(order[1:]):
        size[parent[node]] += size[node]
    level_count = max(1, node_count.bit_length())
    ancestors = [parent]
    for _ in range(1, level_count):
        previous = ancestors[-1]
        ancestors.append([previous[previous[node]] for node in range(node_count)])

    def lowest_common_ancestor(first, second):
        if depth[first] < depth[second]:
            first, second = second, first
        difference = depth[first] - depth[second]
        level = 0
        while difference:
            if difference & 1:
                first = ancestors[level][first]
            difference >>= 1
            level += 1
        if first == second:
            return first
        for level in range(level_count - 1, -1, -1):
            if ancestors[level][first] != ancestors[level][second]:
                first = ancestors[level][first]
                second = ancestors[level][second]
        return ancestors[0][first]

    euler_shades = [0] * node_count
    for node in range(node_count):
        euler_shades[tin[node]] = shades[node]
    buckets = [[] for _ in range(node_count)]
    for index, (first, second) in enumerate(queries):
        ancestor = lowest_common_ancestor(first, second)
        left = tin[ancestor]
        right = left + size[ancestor] - 1
        buckets[right].append((left, index))
    answers = [0] * len(queries)
    bit = [0] * (node_count + 1)
    last_position = [-1] * 251
    for position in range(node_count):
        shade = euler_shades[position]
        index = position + 1
        while index <= node_count:
            bit[index] += 1
            index += index & -index
        previous = last_position[shade]
        if previous >= 0:
            index = previous + 1
            while index <= node_count:
                bit[index] -= 1
                index += index & -index
        last_position[shade] = position
        for left, query_index in buckets[position]:
            total = 0
            index = position + 1
            while index > 0:
                total += bit[index]
                index -= index & -index
            index = left
            while index > 0:
                total -= bit[index]
                index -= index & -index
            answers[query_index] = total
    return [str(value) for value in answers]


def oracle(text):
    lines = []
    for node_count, root, shades, adjacency, queries in parse(text):
        lines.extend(answer_test(node_count, root, shades, adjacency, queries))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(tests):
    text = f"{len(tests)}\n"
    for node_count, root, shades, edges, queries in tests:
        text += f"{node_count} {len(queries)} {root}\n"
        text += " ".join(map(str, shades)) + "\n"
        for first, second in edges:
            text += f"{first} {second}\n"
        for first, second in queries:
            text += f"{first} {second}\n"
    return text


def tree_edges(node_count, shape="random", generator=None):
    edges = []
    for node in range(1, node_count):
        if shape == "chain":
            ancestor = node - 1
        elif shape == "star":
            ancestor = 0
        elif shape == "binary":
            ancestor = (node - 1) // 2
        else:
            ancestor = generator.randint(0, node - 1)
        edges.append((ancestor, node))
    return edges


def random_queries(generator, node_count, query_count):
    return [(generator.randrange(node_count), generator.randrange(node_count))
            for _ in range(query_count)]


def random_shades(generator, node_count, limit=250):
    return [generator.randint(1, limit) for _ in range(node_count)]


generator = random.Random(20261210)

MAX_SIZE = 450000
MAX_INPUT_SHADES = random_shades(generator, MAX_SIZE)
MAX_INPUT_EDGES = tree_edges(MAX_SIZE, "random", generator)
MAX_INPUT_QUERIES = random_queries(generator, MAX_SIZE, MAX_SIZE)
MAX_INPUT = document([(MAX_SIZE, generator.randrange(MAX_SIZE), MAX_INPUT_SHADES,
                       MAX_INPUT_EDGES, MAX_INPUT_QUERIES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_SHADES = [index % 250 + 1 for index in range(MAX_SIZE)]
MAX_OUTPUT_EDGES = tree_edges(MAX_SIZE, "star")
MAX_OUTPUT_QUERIES = []
for _ in range(MAX_SIZE):
    first = generator.randint(1, MAX_SIZE - 1)
    second = generator.randint(1, MAX_SIZE - 1)
    if second == first:
        second = second % (MAX_SIZE - 1) + 1
    MAX_OUTPUT_QUERIES.append((first, second))
MAX_OUTPUT = document([(MAX_SIZE, 0, MAX_OUTPUT_SHADES, MAX_OUTPUT_EDGES,
                        MAX_OUTPUT_QUERIES)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

MAX_CHAIN_EDGES = tree_edges(MAX_SIZE, "chain")
EXTREME_INPUT = document([(MAX_SIZE, 0, MAX_OUTPUT_SHADES, MAX_CHAIN_EDGES,
                           random_queries(generator, MAX_SIZE, MAX_SIZE))])
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("ADAORANG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0, [1], [], [(0, 0)])]),
    document([(2, 0, [1, 250], [(0, 1)], [(0, 1), (1, 0), (0, 0), (1, 1)])]),
    document([(2, 1, [250, 1], [(1, 0)], [(1, 0), (0, 0), (1, 1)])]),
    document([(3, 2, [3, 2, 1], [(0, 1), (1, 2)], [(0, 2), (2, 0), (1, 1)])]),
])
suite.add_many("03_boundary", [
    document([(1, 0, [250], [], [(0, 0)] * 3)]),
    document([(1000, 0, [250] * 1000, tree_edges(1000, "chain"), [(0, 999)])]),
    document([(1000, 999, [1] * 1000, tree_edges(1000, "chain"),
               [(0, 999), (999, 0), (500, 500)])]),
    document([(1000, 0, [1] * 1000, tree_edges(1000, "star"), [(1, 999), (0, 0)])]),
])
suite.add_many("04_structured", [
    document([(2000, 0, [index % 250 + 1 for index in range(2000)],
               tree_edges(2000, "chain"), [(0, 1999), (500, 1500)])]),
    document([(2000, 0, list(range(250, 0, -1)) * 8,
               tree_edges(2000, "chain"), [(1999, 0)])]),
    document([(2000, 0, [7] * 2000, tree_edges(2000, "chain"), [(0, 1999)])]),
    document([(2000, 0, [index % 2 + 1 for index in range(2000)],
               tree_edges(2000, "star"), [(1, 1999)])]),
])
suite.add_many("05_adversarial", [
    document([(5000, 0, [index % 250 + 1 for index in range(5000)],
               tree_edges(5000, "chain"), [(0, 4999)] * 50)]),
    document([(5000, 0, [index % 250 + 1 for index in range(5000)],
               tree_edges(5000, "star"), [(1, 4999)] * 50)]),
    document([(4096, 0, [index % 250 + 1 for index in range(4096)],
               tree_edges(4096, "binary"), [(0, 4095), (2048, 4095), (1000, 3000)])]),
])


def random_block(rng, count):
    tests = []
    for _ in range(count):
        node_count = rng.randint(1, 40)
        root = rng.randrange(node_count)
        limit = rng.choice([2, 5, 250])
        shades = random_shades(rng, node_count, limit)
        shape = rng.choice(["random", "chain", "star", "binary"])
        edges = tree_edges(node_count, shape, rng) if node_count > 1 else []
        queries = random_queries(rng, node_count, rng.randint(1, 10))
        tests.append((node_count, root, shades, edges, queries))
    return document(tests)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    tests = []
    for node_count in range(1, 4):
        parent_arrays = [[]]
        for node in range(1, node_count):
            parent_arrays = [array + [ancestor] for array in parent_arrays
                             for ancestor in range(node)]
        for parents in parent_arrays:
            edges = [(parents[node - 1], node) for node in range(1, node_count)]
            for shade_values in itertools.product([1, 2], repeat=node_count):
                for root in range(node_count):
                    queries = [(first, second) for first in range(node_count)
                               for second in range(node_count)]
                    tests.append((node_count, root, list(shade_values), edges, queries))
    for index in range(0, len(tests), 10):
        yield f"g{index:03d}", document(tests[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_tree_and_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "star_three_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  2  1 \n 5  6  7  8 \n 1  2 \n 2  3 \n 0  3 \n 0  0 \n 0  3 \n",
    "1\r\n4 2 1\r\n5 6 7 8\r\n1 2\r\n2 3\r\n0 3\r\n0 0\r\n0 3\r\n",
])
STATE_BASE = (5, 0, [1, 2, 3, 4, 5], [(0, 1), (1, 2), (2, 3), (3, 4)],
              [(0, 4), (2, 3)])
STATE_OTHER = (5, 4, [5, 4, 3, 2, 1], [(0, 1), (1, 2), (2, 3), (3, 4)],
               [(4, 0), (1, 3)])
suite.add_many("11_state", [
    document([STATE_BASE, STATE_BASE]),
    document([STATE_BASE, STATE_OTHER]),
])
suite.add("12_numeric", "maximum_shade_everywhere",
          document([(999, 0, [250] * 999, tree_edges(999, "chain"), [(0, 998), (499, 500)])]))
suite.add("13_long_run", "deep_chain_with_repeated_queries",
          document([(MAX_SIZE, 0, [index % 250 + 1 for index in range(MAX_SIZE)],
                     MAX_CHAIN_EDGES, [(0, MAX_SIZE - 1)] * 1000)]))
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline",
          "1\n4 2 1\n5 6 7 8\n1 2\n2 3\n0 3\n0 0\n0 3", raw=True)
suite.add("15_envelope", "tabs", "1\n4\t2\t1\n5\t6\t7\t8\n1\t2\n2\t3\n0\t3\n0\t0\n0\t3\n")
suite.add("15_envelope", "leading_zeros",
          "01\n004 002 001\n005 006 007 008\n00 01\n01 02\n02 03\n00 00\n00 03\n")
suite.skip("16_recursion", "the tree traversal is an iterative queue, so no recursion depth can overflow")
suite.skip("17_memory", "the maximum tables are already allocated by the maximum-size cases")
suite.skip("18_precision", "every quantity is an integer node index or shade bit, with no rounding")
suite.skip("19_collision", "nodes are indexed directly in flat arrays, with no hash container")
suite.skip("20_heuristic_trap", "the reduction to the lowest common ancestor subtree is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
