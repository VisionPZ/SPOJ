#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.setrecursionlimit(100000)

SAMPLE = "4 6\n1 2 3\n2 3 4\n3 1 2\n2 2 5\n3 4 3\n4 3 3\n"


def build_graph(n, edges):
    graph = [[] for _ in range(n + 1)]
    for a, b, c in edges:
        if a == b:
            continue
        graph[a].append([b, c, len(graph[b])])
        graph[b].append([a, c, len(graph[a]) - 1])
    return graph


def edmonds_karp(n, edges):
    graph = build_graph(n, edges)
    total = 0
    while True:
        parent = [(-1, -1)] * (n + 1)
        parent[1] = (1, -1)
        queue = deque([1])
        while queue and parent[n][0] == -1:
            node = queue.popleft()
            for index, (target, capacity, _) in enumerate(graph[node]):
                if capacity > 0 and parent[target][0] == -1:
                    parent[target] = (node, index)
                    queue.append(target)
        if parent[n][0] == -1:
            return total
        bottleneck = 10 ** 18
        node = n
        while node != 1:
            source, index = parent[node]
            bottleneck = min(bottleneck, graph[source][index][1])
            node = source
        node = n
        while node != 1:
            source, index = parent[node]
            graph[source][index][1] -= bottleneck
            target, _, reverse = graph[source][index]
            graph[target][reverse][1] += bottleneck
            node = source
        total += bottleneck


def dinic(n, edges):
    graph = build_graph(n, edges)
    total = 0
    while True:
        level = [-1] * (n + 1)
        level[1] = 0
        queue = deque([1])
        while queue:
            node = queue.popleft()
            for target, capacity, _ in graph[node]:
                if capacity > 0 and level[target] == -1:
                    level[target] = level[node] + 1
                    queue.append(target)
        if level[n] == -1:
            return total, graph
        next_edge = [0] * (n + 1)

        def push(node, limit):
            if node == n:
                return limit
            while next_edge[node] < len(graph[node]):
                arc = graph[node][next_edge[node]]
                target, capacity, reverse = arc
                if capacity > 0 and level[target] == level[node] + 1:
                    pushed = push(target, min(limit, capacity))
                    if pushed:
                        arc[1] -= pushed
                        graph[target][reverse][1] += pushed
                        return pushed
                next_edge[node] += 1
            return 0

        while True:
            pushed = push(1, 10 ** 18)
            if not pushed:
                break
            total += pushed


def cut_capacity(n, edges, graph):
    reachable = [False] * (n + 1)
    reachable[1] = True
    stack = [1]
    while stack:
        node = stack.pop()
        for target, capacity, _ in graph[node]:
            if capacity > 0 and not reachable[target]:
                reachable[target] = True
                stack.append(target)
    return sum(capacity for a, b, capacity in edges
               if reachable[a] != reachable[b])


def oracle(text):
    tokens = text.split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 3 * index]), int(tokens[3 + 3 * index]),
              int(tokens[4 + 3 * index])) for index in range(m)]
    if n <= 200:
        return f"{edmonds_karp(n, edges)}\n"
    value, graph = dinic(n, edges)
    assert cut_capacity(n, edges, graph) == value
    return f"{value}\n"


assert oracle(SAMPLE) == "5\n"

for trial in range(120):
    generator = random.Random(1700 + trial)
    n = generator.randint(2, 8)
    edges = [(generator.randint(1, n), generator.randint(1, n), generator.randint(1, 10))
             for _ in range(generator.randint(1, 15))]
    assert dinic(n, edges)[0] == edmonds_karp(n, edges), (n, edges)


def document(n, edges):
    return f"{n} {len(edges)}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in edges)


generator = random.Random(20261210)
MAX_EDGES = [(generator.randint(1, 5000), generator.randint(1, 5000), generator.randint(1, 10 ** 9))
             for _ in range(30000)]
MAX_INPUT = document(5000, MAX_EDGES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(5000, [(1, 5000, 10 ** 9)] * 5000 + [(index, index + 1, 10 ** 9) for index in range(1, 5000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FASTFLOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [(1, 2, 5)]),
    document(2, [(1, 2, 5), (1, 2, 7)]),
    document(3, [(1, 2, 3), (2, 3, 4)]),
    document(3, [(1, 2, 3), (1, 3, 2), (2, 3, 1)]),
    document(4, [(1, 2, 4), (2, 3, 4), (3, 4, 4), (1, 4, 3)]),
])
suite.add_many("03_boundary", [
    document(5000, [(1, 5000, 10 ** 9)] * 5000),
    document(2, [(1, 2, 10 ** 9)] * 30000),
    document(5000, [(index, index + 1, 10 ** 9) for index in range(1, 5000)]),
])
suite.add_many("04_structured", [
    document(10, [(index, index + 1, index + 1) for index in range(1, 10)]),
    document(10, [(1, index, 5) for index in range(2, 11)]),
    document(10, [(index, 1, 5) for index in range(2, 11)]),
])
suite.add_many("05_adversarial", [
    document(4, [(1, 2, 10), (2, 3, 1), (3, 4, 10), (2, 4, 10)]),
    document(3, [(1, 2, 1), (2, 3, 1), (1, 3, 1)]),
    document(4, [(1, 2, 5), (2, 2, 100), (3, 3, 100), (2, 4, 5), (3, 4, 5)]),
])

def random_block(generator, count):
    n = generator.randint(2, 20)
    return document(n, [(generator.randint(1, n), generator.randint(1, n),
                         generator.randint(1, 100)) for _ in range(30)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for edges in ([(1, 2, 1)], [(1, 2, 1), (2, 3, 1)], [(1, 2, 2), (2, 3, 1), (1, 3, 1)],
                  [(1, 3, 5), (1, 2, 5), (2, 3, 5)]):
        cases.append((3, edges))
    for index, (n, edges) in enumerate(cases):
        yield f"g{index:03d}", document(n, edges)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_paths", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  6 \n 1 2 3 \n 2 3 4 \n 3 1 2 \n 2 2 5 \n 3 4 3 \n 4 3 3 \n",
    "4 6\r\n1 2 3\r\n2 3 4\r\n3 1 2\r\n2 2 5\r\n3 4 3\r\n4 3 3\r\n",
])
suite.add("12_numeric", "large_capacities", document(2, [(1, 2, 999999999)] * 30000))
suite.add("13_long_run", "many_edges", document(1000, [(1, 1000, 10 ** 9)] * 30000))
suite.add("14_extreme", "combined_maxima", document(5000, [(1, 5000, 10 ** 9)] * 30000))
suite.add("15_envelope", "no_final_newline", "2 1\n1 2 5", raw=True)
suite.add("15_envelope", "tabs", "2\t1\n1\t2\t5\n")
suite.skip("11_state", "one graph per run with freshly allocated structures")
suite.skip("16_recursion", "Dinic blocking-flow recursion is bounded by the level graph depth")
suite.skip("17_memory", "about sixty thousand arcs of residual capacity")
suite.skip("18_precision", "capacities reach 10^9 and the flow reaches 3*10^13, kept in 64 bits")
suite.skip("19_collision", "arcs are indexed by adjacency position, never hashed")
suite.skip("20_heuristic_trap", "Dinic is exact for every network, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
