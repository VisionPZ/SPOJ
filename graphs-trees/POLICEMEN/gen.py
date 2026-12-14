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

SAMPLE = "5\n1 2\n1 3\n2 4\n4 5\n4\n1 2\n1 1\n5 4\n2 3\n"


class Tree:
    def __init__(self, n, edges):
        self.n = n
        adj = [[] for _ in range(n + 1)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        self.adj = adj
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        order = [1]
        seen = [False] * (n + 1)
        seen[1] = True
        for u in order:
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    parent[v] = u
                    depth[v] = depth[u] + 1
                    order.append(v)
        self.parent = parent
        self.depth = depth
        log = 1
        while (1 << log) <= n:
            log += 1
        up = [parent[:]]
        for _ in range(1, log):
            prev = up[-1]
            up.append([prev[prev[v]] for v in range(n + 1)])
        self.up = up
        self.log = log

    def lca(self, a, b):
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        diff = self.depth[a] - self.depth[b]
        bit = 0
        while diff:
            if diff & 1:
                a = self.up[bit][a]
            diff >>= 1
            bit += 1
        if a == b:
            return a
        for bit in range(self.log - 1, -1, -1):
            if self.up[bit][a] != self.up[bit][b]:
                a = self.up[bit][a]
                b = self.up[bit][b]
        return self.parent[a]

    def fast(self, a, b):
        if self.depth[b] > self.depth[a]:
            return "NO"
        return f"YES {self.lca(a, b)}"

    def brute(self, a, b):
        dist = [-1] * (self.n + 1)
        dist[b] = 0
        queue = [b]
        for u in queue:
            for v in self.adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        best = None
        node = a
        tick = 0
        while True:
            d = dist[node]
            if d <= tick and (best is None or d < best[0]):
                best = (d, node)
            if node == 1:
                break
            node = self.parent[node]
            tick += 1
        return "NO" if best is None else f"YES {best[1]}"


def decode(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    edges = []
    for _ in range(n - 1):
        edges.append((int(tokens[pos]), int(tokens[pos + 1])))
        pos += 2
    q = int(tokens[pos])
    pos += 1
    queries = []
    for _ in range(q):
        queries.append((int(tokens[pos]), int(tokens[pos + 1])))
        pos += 2
    return n, edges, queries


def oracle(text):
    n, edges, queries = decode(text)
    tree = Tree(n, edges)
    return "\n".join(tree.fast(a, b) for a, b in queries) + "\n"


def document(n, edges, queries):
    lines = [str(n)]
    lines.extend(f"{u} {v}" for u, v in edges)
    lines.append(str(len(queries)))
    lines.extend(f"{a} {b}" for a, b in queries)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NO\nYES 1\nYES 4\nYES 1\n"


def random_tree(rng, n, shape="random"):
    if n == 1:
        return []
    if shape == "chain":
        edges = [(i, i + 1) for i in range(1, n)]
    elif shape == "star":
        edges = [(1, i) for i in range(2, n + 1)]
    elif shape == "binary":
        edges = [(i // 2, i) for i in range(2, n + 1)]
    elif shape == "caterpillar":
        spine = max(2, n // 2)
        edges = [(i, i + 1) for i in range(1, spine)]
        for node in range(spine + 1, n + 1):
            edges.append((rng.randint(1, spine), node))
    else:
        edges = [(rng.randint(1, i - 1), i) for i in range(2, n + 1)]
    rng.shuffle(edges)
    return edges


for trial in range(400):
    rng = random.Random(9100 + trial)
    n = rng.randint(1, 14)
    shape = rng.choice(["random", "chain", "star", "binary", "caterpillar"])
    edges = random_tree(rng, n, shape)
    tree = Tree(n, edges)
    for _ in range(8):
        a = rng.randint(1, n)
        b = rng.randint(1, n)
        assert tree.fast(a, b) == tree.brute(a, b), (n, edges, a, b)


def tree_from_prufer(seq):
    n = len(seq) + 2
    degree = [1] * (n + 1)
    for x in seq:
        degree[x] += 1
    leaves = [v for v in range(1, n + 1) if degree[v] == 1]
    heapq.heapify(leaves)
    edges = []
    for x in seq:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, x))
        degree[x] -= 1
        if degree[x] == 1:
            heapq.heappush(leaves, x)
    u = heapq.heappop(leaves)
    v = heapq.heappop(leaves)
    edges.append((u, v))
    return edges


BIG = 10000
CHAIN = [(i, i + 1) for i in range(1, BIG)]

rng = random.Random(20261214)
MAX_INPUT = document(BIG, random_tree(rng, BIG, "random"),
                     [(rng.randint(1, BIG), rng.randint(1, BIG)) for _ in range(BIG)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(BIG, CHAIN, [(BIG, BIG)] * BIG)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("POLICEMEN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [], [(1, 1)]),
    document(2, [(1, 2)], [(2, 1), (1, 2), (2, 2)]),
    document(3, [(1, 2), (2, 3)], [(3, 1), (1, 3), (2, 3)]),
])
suite.add_many("03_boundary", [
    document(1, [], [(1, 1), (1, 1)]),
    document(2, [(2, 1)], [(1, 1), (2, 2)]),
    document(BIG, CHAIN, [(BIG, 1)]),
    document(BIG, CHAIN, [(1, BIG)]),
])
N64 = 64
suite.add_many("04_structured", [
    document(N64, [(i, i + 1) for i in range(1, N64)], [(i, i) for i in range(1, N64 + 1)]),
    document(N64, [(1, i) for i in range(2, N64 + 1)], [(i, 1) for i in range(1, N64 + 1)]),
    document(N64, [(i, i + 1) for i in range(1, N64)][::-1], [(N64, i) for i in range(1, N64 + 1)]),
    document(N64, [(i // 2, i) for i in range(2, N64 + 1)],
             [(i, N64 + 1 - i) for i in range(1, N64 + 1)]),
])
N1000 = 1000
CATER = random_tree(random.Random(5), N1000, "caterpillar")
suite.add_many("05_adversarial", [
    document(N1000, CATER, [(N1000, N1000 // 2), (N1000 // 2, N1000), (N1000, 1), (1, N1000)]),
    document(N1000, [(i, i + 1) for i in range(1, N1000)], [(N1000, N1000 - 1), (N1000 - 1, N1000)]),
    document(N1000, [(1, i) for i in range(2, N1000 + 1)], [(2, 3), (3, 2), (N1000, 2)]),
    document(N1000, [(i // 2, i) for i in range(2, N1000 + 1)], [(N1000, N1000 // 2), (N1000, 1)]),
])


def random_block(rng, count):
    n = rng.randint(1, 40)
    shape = rng.choice(["random", "chain", "star", "binary", "caterpillar"])
    edges = random_tree(rng, n, shape)
    queries = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(count)]
    return document(n, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=12)


def exhaustive_blocks():
    for n in range(2, 5):
        for code, seq in enumerate(itertools.product(range(1, n + 1), repeat=n - 2)):
            edges = tree_from_prufer(seq)
            queries = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1)]
            yield f"n{n}_{code:02d}", document(n, edges, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_self_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 1  2 \n 1 3 \n 2 4 \n 4 5 \n 4 \n 1 2 \n 1 1 \n 5 4 \n 2 3 \n",
    "3\n1  2\n 2 3 \n2\n 3 1 \n2 1\n",
])
suite.add_many("11_state", [
    document(5, [(1, 2), (1, 3), (2, 4), (4, 5)], [(5, 4), (5, 4), (1, 2), (1, 2)]),
    document(5, [(4, 5), (2, 4), (1, 3), (1, 2)], [(5, 4), (1, 2)]),
])
suite.add_many("12_numeric", [
    document(BIG, CHAIN, [(BIG, BIG), (BIG, 1), (1, BIG)]),
    document(BIG, [(1, i) for i in range(2, BIG + 1)], [(BIG, BIG), (2, 3)]),
])
suite.add("13_long_run", "chain_all_self",
         document(BIG, CHAIN, [(BIG - k, BIG - k) for k in range(BIG)]))
rng = random.Random(77)
suite.add_many("14_extreme", [
    document(BIG, [(1, i) for i in range(2, BIG + 1)],
             [(i, i % BIG + 1) for i in range(1, BIG + 1)]),
    document(BIG, random_tree(rng, BIG, "caterpillar"),
             [(rng.randint(1, BIG), rng.randint(1, BIG)) for _ in range(BIG)]),
])
suite.add("15_envelope", "no_final_newline", "5\n1 2\n1 3\n2 4\n4 5\n2\n5 4\n2 3", raw=True)
suite.add("15_envelope", "tabs", "5\n1\t2\n1\t3\n2\t4\n4\t5\n2\n5\t4\n2\t3\n")
suite.add("15_envelope", "crlf", document(3, [(1, 2), (2, 3)], [(3, 1), (2, 1)]).replace("\n", "\r\n"))
suite.add("16_recursion", "deep_chain", document(BIG, CHAIN, [(BIG, BIG)]))
suite.add("17_memory", "max_star", document(BIG, [(1, i) for i in range(2, BIG + 1)], [(BIG, 2)]))
suite.add_many("18_precision", [
    document(5, [(1, 2), (1, 3), (1, 4), (1, 5)], [(2, 3), (3, 2), (2, 2), (2, 1)]),
    document(6, [(i, i + 1) for i in range(1, 6)], [(6, 1), (6, 2), (6, 5), (5, 6)]),
])
suite.add("19_collision", "clustered_star",
          document(256, [(1, i) for i in range(2, 257)], [(i, 1) for i in range(1, 257)]))
suite.add_many("20_heuristic_trap", [
    document(4, [(1, 2), (2, 3), (3, 4)], [(2, 4), (4, 1)]),
    document(5, [(1, 2), (1, 3), (3, 4), (3, 5)], [(2, 5), (5, 4), (4, 2)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
