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

SAMPLE = "1\n4 5\n1 2 80\n3 1 20\n2 3 60\n4 3 300\n2 4 90\n"
MAX_SPEED = 10 ** 18
NODE_LIMIT = 50000
EDGE_LIMIT = 100000


def solve_case(node_count, edges):
    parent = list(range(node_count + 1))
    size = [1] * (node_count + 1)

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    answer = -1
    for first, second, speed in sorted(edges, key=lambda edge: edge[2],
                                       reverse=True):
        root_first = find(first)
        root_second = find(second)
        if root_first != root_second:
            if size[root_first] < size[root_second]:
                root_first, root_second = root_second, root_first
            parent[root_second] = root_first
            size[root_first] += size[root_second]
        if find(1) == find(node_count):
            answer = speed
            break
    return answer


def brute(node_count, edges):
    graph = [[] for _ in range(node_count + 1)]
    for first, second, speed in edges:
        graph[first].append((second, speed))
        graph[second].append((first, speed))
    best = -1

    def walk(node, seen, bottleneck):
        nonlocal best
        if node == node_count:
            best = max(best, bottleneck)
            return
        for nxt, speed in graph[node]:
            if nxt in seen:
                continue
            seen.add(nxt)
            walk(nxt, seen, min(bottleneck, speed))
            seen.remove(nxt)

    walk(1, {1}, MAX_SPEED)
    return best


for trial in range(300):
    generator = random.Random(4100 + trial)
    node_count = generator.randint(2, 6)
    edges = [(generator.randint(1, node_count),
              generator.randint(1, node_count),
              generator.randint(1, 9))
             for _ in range(generator.randint(0, 9))]
    assert solve_case(node_count, edges) == brute(node_count, edges), (
        node_count, edges)


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        node_count = int(tokens[position])
        edge_count = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(edge_count):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            speed = int(tokens[position + 2])
            position += 3
            edges.append((first, second, speed))
        lines.append(str(solve_case(node_count, edges)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "80\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for node_count, edges in cases:
        parts.append(f"{node_count} {len(edges)}\n")
        for first, second, speed in edges:
            parts.append(f"{first} {second} {speed}\n")
    return "".join(parts)


generator = random.Random(20261213)
MAX_CASES = []
for _ in range(5):
    edges = [(generator.randint(1, NODE_LIMIT),
              generator.randint(1, NODE_LIMIT),
              generator.randint(1, MAX_SPEED))
             for _ in range(EDGE_LIMIT)]
    edges[0] = (1, NODE_LIMIT, MAX_SPEED)
    MAX_CASES.append((NODE_LIMIT, edges))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(2, [(1, 2, MAX_SPEED)])] * 5)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME_EDGES = [(generator.randint(1, NODE_LIMIT),
                  generator.randint(1, NODE_LIMIT),
                  MAX_SPEED)
                 for _ in range(EDGE_LIMIT)]
EXTREME_EDGES[0] = (1, NODE_LIMIT, MAX_SPEED)

MEMORY_EDGES = [(generator.randint(1, NODE_LIMIT),
                 generator.randint(1, NODE_LIMIT),
                 generator.randint(1, MAX_SPEED))
                for _ in range(EDGE_LIMIT)]
MEMORY_EDGES[0] = (1, NODE_LIMIT, MAX_SPEED)

suite = Suite("MARYBMW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(2, [(1, 2, 1)])]),
    document([(3, [(2, 3, 5)])]),
    document([(2, [(1, 1, 7)])]),
    document([(2, [(1, 2, 1), (1, 2, 2)])]),
])

suite.add_many("03_boundary", [
    document([(NODE_LIMIT, [(1, NODE_LIMIT, 1)])]),
    document([(NODE_LIMIT, [(1, NODE_LIMIT, MAX_SPEED)])]),
    document([(2, [(1, 2, MAX_SPEED)])]),
    document([(2, [(1, 2, MAX_SPEED)] * EDGE_LIMIT)]),
])

ascending = [(1, 2, 1), (2, 3, 2), (3, 4, 3)]
suite.add_many("04_structured", [
    document([(4, ascending)]),
    document([(4, list(reversed(ascending)))]),
    document([(4, [(1, 2, 5), (2, 3, 5), (3, 4, 5), (1, 4, 5)])]),
    document([(4, [(1, 2, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5)])]),
    document([(6, [(index, index + 1, 2 if index % 2 == 0 else 9)
                   for index in range(1, 6)])]),
])

descending_chain = [(index, index + 1, 1000 - index)
                    for index in range(1, 2000)]
suite.add_many("05_adversarial", [
    document([(2000, descending_chain)]),
    document([(4, [(1, 2, 50), (2, 4, 1), (1, 3, 40), (3, 4, 40)])]),
    document([(6, [(1, 2, 100), (2, 3, 1), (3, 6, 1),
                   (1, 4, 99), (4, 5, 99), (5, 6, 99)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        node_count = rng.randint(2, 8)
        edges = [(rng.randint(1, node_count),
                  rng.randint(1, node_count),
                  rng.randint(1, 100))
                 for _ in range(rng.randint(1, 12))]
        cases.append((node_count, edges))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    graphs = []
    for first in (None, 1, 2):
        for second in (None, 1, 2):
            for third in (None, 1, 2):
                edges = []
                for weight, (a, b) in zip((first, second, third),
                                         ((1, 2), (1, 3), (2, 3))):
                    if weight is not None:
                        edges.append((a, b, weight))
                if edges:
                    graphs.append((3, edges))
    for index in range(0, len(graphs), 8):
        yield f"g{index:03d}", document(graphs[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max_speed", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 2   1 \n 1  2  5 \n",
    "1\r\n2 1\r\n1 2 7\r\n",
    "2\n\n2 1\n1 2 3\n\n2 1\n1 2 4\n",
])

suite.add_many("11_state", [
    document([(3, [(1, 2, 5), (2, 3, 7)]), (3, [(1, 2, 5), (2, 3, 7)])]),
    document([(3, [(1, 2, 9)]), (3, [(1, 2, 5), (2, 3, 7)])]),
    document([(3, [(1, 2, 5), (2, 3, 7)]), (3, [(1, 2, 9)])]),
])

suite.add_many("12_numeric", [
    document([(3, [(1, 2, MAX_SPEED), (2, 3, MAX_SPEED - 1)])]),
    document([(3, [(1, 2, MAX_SPEED - 1), (2, 3, MAX_SPEED)])]),
    document([(2, [(1, 2, MAX_SPEED - 1)])]),
    document([(3, [(1, 2, 1), (2, 3, 1), (1, 3, MAX_SPEED)])]),
])

long_chain = [(index, index + 1, index % 9 + 1)
              for index in range(1, NODE_LIMIT)]
suite.add("13_long_run", "five_chains",
          document([(NODE_LIMIT, long_chain)] * 5))

suite.add("14_extreme", "dense_all_max_speed",
          document([(NODE_LIMIT, EXTREME_EDGES)]))

suite.add("15_envelope", "tabs", "1\n2\t1\n1\t2\t8\n")
suite.add("15_envelope", "leading_zeros",
          "1\n2 1\n0001 0002 0000000000000000007\n")
suite.add("15_envelope", "trailing_spaces", "1 \n2 1 \n1 2 4 \n")
suite.add("15_envelope", "no_final_newline", "1\n2 1\n1 2 3", raw=True)

deep_chain = [(index, index + 1, index) for index in range(1, NODE_LIMIT)]
suite.add("16_recursion", "deep_chain", document([(NODE_LIMIT, deep_chain)]))

suite.add("17_memory", "two_dense_cases",
          document([(NODE_LIMIT, MEMORY_EDGES), (NODE_LIMIT, MEMORY_EDGES)]))

suite.add_many("18_precision", [
    document([(3, [(1, 2, MAX_SPEED), (2, 3, MAX_SPEED - 2)]),
              (3, [(1, 2, MAX_SPEED - 2), (2, 3, MAX_SPEED)])]),
    document([(4, [(1, 2, MAX_SPEED - 1), (2, 4, MAX_SPEED),
                   (1, 3, MAX_SPEED), (3, 4, MAX_SPEED - 1)])]),
])

collision_edges = [(1, 2, 7)] * (EDGE_LIMIT // 2) + \
                  [(2, 3, 7)] * (EDGE_LIMIT // 2)
suite.add("19_collision", "parallel_equal_edges",
          document([(3, collision_edges)]))

suite.add("20_heuristic_trap", "greedy_first_edge", document([
    (4, [(1, 2, 100), (2, 4, 1), (1, 3, 90), (3, 4, 90)]),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
