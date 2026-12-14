#!/usr/bin/env python3
import heapq
import itertools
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

N = 100000


def document(n, edges, root, queries):
    parts = [f"{n}\n"]
    parts.extend(f"{u} {v}\n" for u, v in edges)
    parts.append(f"{root}\n")
    parts.append(f"{len(queries)}\n")
    parts.extend(f"{s}\n" for s in queries)
    return "".join(parts)


def parse(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    edges = []
    for _ in range(n - 1):
        edges.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    root = int(tokens[position])
    position += 1
    q = int(tokens[position])
    position += 1
    queries = [int(tokens[position + offset]) for offset in range(q)]
    return n, edges, root, queries


def rooted(n, edges, root):
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    parent = [0] * (n + 1)
    parent[root] = -1
    order = []
    stack = [root]
    while stack:
        v = stack.pop()
        order.append(v)
        for u in adj[v]:
            if u != parent[v]:
                parent[u] = v
                stack.append(u)
    return adj, parent, order


def oracle(text):
    n, edges, root, queries = parse(text)
    adj, parent, order = rooted(n, edges, root)
    height = [0] * (n + 1)
    diameter = [0] * (n + 1)
    for v in reversed(order):
        best = -1
        second = -1
        best_diameter = 0
        for u in adj[v]:
            if parent[u] != v:
                continue
            best_diameter = max(best_diameter, diameter[u])
            candidate = height[u] + 1
            if candidate > best:
                second = best
                best = candidate
            elif candidate > second:
                second = candidate
        through = best if best >= 0 else 0
        if second >= 0:
            through = best + second
        diameter[v] = max(best_diameter, through)
        height[v] = best if best >= 0 else 0
    return "".join(f"{diameter[s]}\n" for s in queries)


def brute(text):
    n, edges, root, queries = parse(text)
    adj, parent, order = rooted(n, edges, root)
    children = [[] for _ in range(n + 1)]
    for v in order:
        if v != root:
            children[parent[v]].append(v)
    lines = []
    for s in queries:
        nodes = []
        stack = [s]
        while stack:
            v = stack.pop()
            nodes.append(v)
            stack.extend(children[v])
        member = set(nodes)
        best = 0
        for start in nodes:
            dist = {start: 0}
            queue = deque([start])
            while queue:
                v = queue.popleft()
                for u in adj[v]:
                    if u in member and u not in dist:
                        dist[u] = dist[v] + 1
                        queue.append(u)
            best = max(best, max(dist.values()))
        lines.append(str(best))
    return "\n".join(lines) + "\n"


for trial in range(300):
    generator = random.Random(4100 + trial)
    n = generator.randint(1, 9)
    edges = [(generator.randint(1, i), i + 1) for i in range(1, n)]
    root = generator.randint(1, n)
    queries = [generator.randint(1, n) for _ in range(generator.randint(1, 5))]
    text = document(n, edges, root, queries)
    assert oracle(text) == brute(text), text

SAMPLE = document(3, [(1, 2), (1, 3)], 1, [1, 2])
assert oracle(SAMPLE) == "2\n0\n"

LINE = [(i, i + 1) for i in range(1, N)]
STAR_AT_ONE = [(1, i) for i in range(2, N + 1)]
STAR_AT_N = [(N, i) for i in range(1, N)]

MAX_INPUT = document(N, STAR_AT_N, N, [N] * N)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(N, LINE, 1, [1] * N)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "99999\n" * N

suite = Suite("RTREE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [], 1, [1]),
    document(2, [(1, 2)], 1, [1, 2]),
    document(2, [(1, 2)], 2, [1, 2]),
    document(3, [(1, 2), (1, 3)], 2, [1, 2, 3]),
    document(3, [(1, 2), (2, 3)], 2, [1, 2, 3]),
])
suite.add_many("03_boundary", [
    document(N, LINE, 1, [1, 2]),
    document(N, LINE, N, [1, N]),
    document(N, STAR_AT_N, 1, [1, N]),
    document(2, [(1, 2)], 2, [1] * N),
])
suite.add_many("04_structured", [
    document(1000, [(i, i + 1) for i in range(1, 1000)], 1, list(range(1, 1001))),
    document(1000, [(i, i + 1) for i in range(1, 1000)], 1000, list(range(1000, 0, -1))),
    document(1000, [(i // 2, i) for i in range(2, 1001)], 1, list(range(1, 1001))),
    document(1000, [(1000, i) for i in range(1, 1000)], 500, [1, 2, 999, 1000]),
    document(1000, [(i, i + 1) for i in range(1, 500)] + [(500, i) for i in range(501, 1001)],
             1, [1, 500, 501, 1000]),
])
suite.add_many("05_adversarial", [
    document(1000, [(i, i + 1) for i in range(1, 500)] + [(500, i) for i in range(501, 1001)],
             500, [1, 250, 500, 750, 1000]),
    document(N, LINE, N, [1, N // 2, N]),
    document(N, LINE, N // 2, [1, N, N // 2]),
    document(1000, [(i, i + 1) for i in range(1, 1000)], 500, list(range(1, 1001))),
])


def random_tree(rng, count):
    n = rng.choice([1, 2, 3, 5, 10, 50, 200, 1000])
    edges = [(rng.randint(1, i), i + 1) for i in range(1, n)]
    root = rng.randint(1, n)
    queries = [rng.randint(1, n) for _ in range(rng.randint(1, count))]
    return document(n, edges, root, queries)


suite.random_cases(random_tree, seeds=32, per_seed=20)


def prufer_to_tree(sequence, n):
    degree = [1] * (n + 1)
    for value in sequence:
        degree[value] += 1
    leaves = [vertex for vertex in range(1, n + 1) if degree[vertex] == 1]
    heapq.heapify(leaves)
    edges = []
    for value in sequence:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, value))
        degree[value] -= 1
        if degree[value] == 1:
            heapq.heappush(leaves, value)
    first = heapq.heappop(leaves)
    second = heapq.heappop(leaves)
    edges.append((first, second))
    return edges


def exhaustive_blocks():
    index = 0
    for n in range(2, 6):
        for sequence in itertools.product(range(1, n + 1), repeat=n - 2):
            edges = prufer_to_tree(sequence, n)
            yield f"n{n}_{index:03d}", document(n, edges, 1, list(range(n, 0, -1)))
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "star_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "line_root_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n\n3\n\n1 2\n1 3\n\n1\n\n2\n\n1\n2\n\n",
    "3 \n1 2 \n1 3 \n1 \n2 \n1 \n2 \n",
    "0003\n01 002\n0001 0003\n0001\n0001\n0002\n",
    document(4, [(1, 2), (2, 3), (3, 4)], 2, [1, 2, 3, 4]).replace("\n", "\r\n"),
])
suite.add_many("11_state", [
    document(10, [(i, i + 1) for i in range(1, 10)], 1, [5, 5, 5, 1, 10, 5]),
    document(10, [(i, i + 1) for i in range(1, 10)], 1, [10, 1, 5, 5, 5, 5]),
    document(10, [(i, i + 1) for i in range(1, 10)], 5, [1, 5, 10]),
    document(10, [(i, i + 1) for i in range(1, 10)], 10, [1, 5, 10]),
])
suite.add_many("12_numeric", [
    document(N, LINE, 1, [1, 2, N - 1, N]),
    document(N, STAR_AT_N, N, [1, 2, N - 1, N]),
    document(2, [(1, 2)], 1, [2] * N),
])
suite.add("13_long_run", "single_query", document(N, LINE, 1, [1]))
suite.add("14_extreme", "middle_root_alternating", document(
    N, LINE, N // 2, [[1, N, N // 2][offset % 3] for offset in range(N)]))
suite.add_many("15_envelope", [
    "3\n1\t2\n2\t3\n1\n2\n1\n3\n",
    document(5, [(1, 2), (2, 3), (3, 4), (4, 5)], 3, [1, 2, 3, 4, 5]).replace("\n", "\r\n"),
])
suite.add("15_envelope", "no_final_newline",
          document(3, [(1, 2), (1, 3)], 1, [1, 2]).rstrip("\n"), raw=True)
suite.add("16_recursion", "deep_chain_leaf", document(N, LINE, 1, [N, N - 1]))
suite.add("17_memory", "wide_star_all_queries", document(
    N, STAR_AT_ONE, 1, [offset % N + 1 for offset in range(N)]))
suite.add("18_precision", "descending_queries", document(
    N, LINE, 1, list(range(N, 0, -1))))
suite.add("19_collision", "balanced_tree_internal", document(
    N, [(i // 2, i) for i in range(2, N + 1)], 1,
    [vertex for vertex in range(1, N + 1) if 2 * vertex <= N]))

trap_edges = [(1, 2), (1, 3)]
next_node = 4
for start, length in ((2, 50), (2, 50), (3, 80)):
    current = start
    for _ in range(length):
        trap_edges.append((current, next_node))
        current = next_node
        next_node += 1
trap_n = next_node - 1
suite.add("20_heuristic_trap", "asymmetric_branches",
          document(trap_n, trap_edges, 1, [1, 2, 3] + list(range(4, trap_n + 1, 17))))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
