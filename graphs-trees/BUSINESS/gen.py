#!/usr/bin/env python3
import random
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """9
1 3
4 1
3 5
1 2
2 6
1 5
6 3
1 6
3 2
6
1 2
1 3
2 4
2 5
3 6
3 7
0
"""


def reference(n_vertices, edges):
    adj = [[] for _ in range(n_vertices + 1)]
    for eid, (u, v) in enumerate(edges):
        adj[u].append((v, eid))
        adj[v].append((u, eid))
    disc = [0] * (n_vertices + 1)
    low = [0] * (n_vertices + 1)
    parent_edge = [-1] * (n_vertices + 1)
    child_count = [0] * (n_vertices + 1)
    next_edge = [0] * (n_vertices + 1)
    articulation = [False] * (n_vertices + 1)
    edge_stack = []
    blocks = []
    timer = 0
    for root in range(1, n_vertices + 1):
        if disc[root]:
            continue
        timer += 1
        disc[root] = low[root] = timer
        stack = [root]
        while stack:
            u = stack[-1]
            if next_edge[u] < len(adj[u]):
                w, eid = adj[u][next_edge[u]]
                next_edge[u] += 1
                if eid == parent_edge[u]:
                    continue
                if disc[w] == 0:
                    edge_stack.append(eid)
                    parent_edge[w] = eid
                    child_count[u] += 1
                    timer += 1
                    disc[w] = low[w] = timer
                    stack.append(w)
                elif disc[w] < disc[u]:
                    edge_stack.append(eid)
                    low[u] = min(low[u], disc[w])
            else:
                stack.pop()
                if stack:
                    p = stack[-1]
                    low[p] = min(low[p], low[u])
                    if low[u] >= disc[p]:
                        if parent_edge[p] != -1:
                            articulation[p] = True
                        block = []
                        while True:
                            eid = edge_stack.pop()
                            block.append(edges[eid][0])
                            block.append(edges[eid][1])
                            if eid == parent_edge[u]:
                                break
                        blocks.append(block)
    for v in range(1, n_vertices + 1):
        if parent_edge[v] == -1 and child_count[v] > 1:
            articulation[v] = True
    shafts = 0
    ways = 1
    for block in blocks:
        vertices = set(block)
        cuts = sum(1 for v in vertices if articulation[v])
        size = len(vertices)
        if cuts == 0:
            if size == 1:
                shafts += 1
            else:
                shafts += 2
                ways *= size * (size - 1) // 2
        elif cuts == 1:
            shafts += 1
            ways *= size - 1
    return shafts, ways


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    case = 0
    while position < len(tokens):
        m = int(tokens[position])
        position += 1
        if m == 0:
            break
        edges = []
        max_vertex = 0
        for _ in range(m):
            u = int(tokens[position])
            v = int(tokens[position + 1])
            position += 2
            edges.append((u, v))
            max_vertex = max(max_vertex, u, v)
        case += 1
        shafts, ways = reference(max_vertex, edges)
        lines.append(f"Case {case}: {shafts} {ways}")
    return "\n".join(lines) + "\n"


def brute(n_vertices, edges):
    adj = [set() for _ in range(n_vertices + 1)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    for k in range(n_vertices + 1):
        ways = 0
        for chosen in combinations(range(1, n_vertices + 1), k):
            shafts = set(chosen)
            good = True
            for gone in range(1, n_vertices + 1):
                seen = {gone}
                for start in range(1, n_vertices + 1):
                    if start in seen:
                        continue
                    component = set()
                    pending = [start]
                    seen.add(start)
                    while pending:
                        x = pending.pop()
                        component.add(x)
                        for y in adj[x]:
                            if y not in seen:
                                seen.add(y)
                                pending.append(y)
                    if not (component & shafts):
                        good = False
                        break
                if not good:
                    break
            if good:
                ways += 1
        if ways:
            return k, ways


def path(n):
    return [(i, i + 1) for i in range(1, n + 1)]


def cycle_on(vertices):
    return [(vertices[i], vertices[(i + 1) % len(vertices)]) for i in range(len(vertices))]


def cycle(n):
    return cycle_on(list(range(1, n + 1)))


def star(n):
    return [(1, i) for i in range(2, n + 2)]


def binary_tree(n):
    return [(i // 2, i) for i in range(2, n + 2)]


def flower(triangles):
    edges = []
    for k in range(triangles):
        a = 2 + 2 * k
        b = 3 + 2 * k
        edges += [(1, a), (1, b), (a, b)]
    return edges


def chain_triangles(triangles):
    edges = []
    for k in range(triangles):
        a = 1 + 2 * k
        b = 2 + 2 * k
        c = 3 + 2 * k
        edges += [(a, b), (b, c), (a, c)]
    return edges


def ladder(rungs):
    edges = []
    for i in range(1, rungs + 1):
        edges.append((2 * i - 1, 2 * i))
        if i < rungs:
            edges.append((2 * i - 1, 2 * i + 1))
            edges.append((2 * i, 2 * i + 2))
    return edges


def barbell(half):
    edges = cycle(half)
    edges += [(u + half, v + half) for u, v in cycle(half)]
    edges.append((half, half + 1))
    return edges


def random_connected(rng, n, extra=0):
    edges = []
    used = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append((u, v))
        used.add((u, v))
    tries = 0
    while extra > 0 and tries < extra * 30:
        tries += 1
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u == v:
            continue
        key = (min(u, v), max(u, v))
        if key in used:
            continue
        used.add(key)
        edges.append(key)
        extra -= 1
    return edges


def relabel(edges, perm):
    return [(perm[u], perm[v]) for u, v in edges]


def document(cases):
    parts = []
    for edges in cases:
        parts.append(f"{len(edges)}\n")
        parts.extend(f"{u} {v}\n" for u, v in edges)
    parts.append("0\n")
    return "".join(parts)


for trial in range(300):
    checker = random.Random(9000 + trial)
    count = checker.randint(2, 6)
    sample_edges = random_connected(checker, count, checker.randint(0, 5))
    assert reference(count, sample_edges) == brute(count, sample_edges), sample_edges

assert oracle(SAMPLE) == "Case 1: 2 4\nCase 2: 4 1\n"

generator = random.Random(20261214)
MAX_INPUT = document([
    path(50000),
    cycle(50000),
    star(50000),
    binary_tree(50000),
    random_connected(generator, 50001),
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([flower(62)] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BUSINESS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 2)]]),
    document([[(1, 2), (2, 3)]]),
    document([[(1, 2), (2, 3), (1, 3)]]),
    document([[(1, 2), (1, 3), (1, 4)]]),
])
suite.add_many("03_boundary", [
    document([cycle(50000)]),
    document([star(50000)]),
    document([cycle_on(list(range(1, 25001))) + cycle_on([1] + list(range(25001, 50000)))]),
])
suite.add_many("04_structured", [
    document([path(1000)]),
    document([path(1000)[::-1]]),
    document([binary_tree(2000)]),
    document([ladder(1000)]),
])
suite.add_many("05_adversarial", [
    document([flower(60)]),
    document([chain_triangles(1000)]),
    document([barbell(500)]),
    document([cycle(200) + [(1, 101)]]),
])
suite.random_cases(lambda rng, count: document(
    [random_connected(rng, rng.randint(2, count), rng.randint(0, count))
     for _ in range(3)]),
    seeds=32, per_seed=60)


def exhaustive_blocks():
    items = []
    for n in (2, 3, 4):
        pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
        for mask in range(1 << len(pairs)):
            chosen = [pairs[k] for k in range(len(pairs)) if mask >> k & 1]
            if not chosen:
                continue
            adj = [[] for _ in range(n + 1)]
            for u, v in chosen:
                adj[u].append(v)
                adj[v].append(u)
            seen = {1}
            pending = [1]
            while pending:
                x = pending.pop()
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        pending.append(y)
            if len(seen) == n:
                items.append(chosen)
    for index in range(0, len(items), 8):
        yield f"g{index:03d}", document(items[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "flowers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 2 \n 2 3 \n 0 \n",
    "2\r\n1 2\r\n2 3\r\n0\r\n",
    "2\n\n1\t2\n\n2\t3\n0\n",
    "\n\n1\n1  2\n\n0\n\n",
])
suite.add_many("11_state", [
    document([cycle(4), cycle(4)]),
    document([cycle(4), star(3)]),
    document([star(3), cycle(4)]),
])
suite.add_many("12_numeric", [
    document([flower(62)]),
    document([star(49999)]),
])
suite.add_many("13_long_run", [
    document([cycle(3)] * 500),
    document([path(1000)] * 20),
])
suite.add_many("14_extreme", [
    document([path(50000), flower(61)]),
    document([cycle(49998), flower(10)]),
])
suite.add_many("15_envelope", [
    ("tabs", "1\n1\t2\n0\n", ""),
    ("crlf", "1\r\n1 2\r\n0\r\n", ""),
    ("trailing_spaces", "1 \n1 2 \n0 \n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n1 2", raw=True)
suite.add("15_envelope", "eof_without_zero", "2\n1 2\n2 3", raw=True)
suite.add("16_recursion", "deep_path", document([path(50000)]))
suite.add("17_memory", "three_stars", document([star(50000), star(49999), star(49998)]))
suite.add_many("18_precision", [
    document([flower(40), cycle(1000)]),
    document([flower(30), flower(31), flower(32)]),
])
perm = list(range(1, 2001))
random.Random(777).shuffle(perm)
shuffle_map = {index + 1: perm[index] for index in range(2000)}
suite.add_many("19_collision", [
    document([cycle(2000), relabel(cycle(2000), shuffle_map)]),
    document([flower(50), relabel(flower(50), shuffle_map)]),
])
suite.add_many("20_heuristic_trap", [
    document([cycle(100)]),
    document([star(100)]),
    document([cycle(3) + [(1, 4), (4, 5), (1, 5)]]),
])

report = suite.write()
for case in suite.cases:
    for line in case["expected"].splitlines():
        if line.startswith("Case "):
            assert int(line.split()[-1]) < 2 ** 63, (case["name"], line)
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
