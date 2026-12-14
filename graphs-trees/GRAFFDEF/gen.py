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

SAMPLE = "4 4\n1 2\n1 3\n2 4\n4 1\n"


def probability(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for index, (a, b) in enumerate(edges):
        adjacency[a].append((b, index))
        adjacency[b].append((a, index))
    tin = [-1] * (n + 1)
    low = [0] * (n + 1)
    parent = [0] * (n + 1)
    parent_edge = [-1] * (n + 1)
    bridge = [False] * len(edges)
    timer = 0
    for start in range(1, n + 1):
        if tin[start] != -1:
            continue
        tin[start] = low[start] = timer
        timer += 1
        stack = [(start, 0)]
        while stack:
            v, position = stack[-1]
            if position < len(adjacency[v]):
                stack[-1] = (v, position + 1)
                u, edge_id = adjacency[v][position]
                if edge_id == parent_edge[v]:
                    continue
                if tin[u] == -1:
                    parent[u] = v
                    parent_edge[u] = edge_id
                    tin[u] = low[u] = timer
                    timer += 1
                    stack.append((u, 0))
                elif tin[u] < low[v]:
                    low[v] = tin[u]
            else:
                stack.pop()
                p = parent[v]
                if p:
                    if low[v] > tin[p]:
                        bridge[parent_edge[v]] = True
                    if low[v] < low[p]:
                        low[p] = low[v]
    dsu = [-1] * (n + 1)

    def find(x):
        while dsu[x] >= 0:
            if dsu[dsu[x]] >= 0:
                dsu[x] = dsu[dsu[x]]
            x = dsu[x]
        return x

    for index, (a, b) in enumerate(edges):
        if bridge[index]:
            continue
        ra = find(a)
        rb = find(b)
        if ra == rb:
            continue
        if dsu[ra] > dsu[rb]:
            ra, rb = rb, ra
        dsu[ra] += dsu[rb]
        dsu[rb] = ra
    total = n * (n - 1) // 2
    same = 0
    for v in range(1, n + 1):
        if dsu[v] < 0:
            size = -dsu[v]
            same += size * (size - 1) // 2
    if total == 0:
        return "0.00000\n"
    return f"{(total - same) / total:.5f}\n"


def brute_probability(n, edges):
    total = 0
    bad = 0
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            total += 1
            for skip in range(len(edges)):
                seen = {a}
                pending = [a]
                while pending:
                    v = pending.pop()
                    for index, (x, y) in enumerate(edges):
                        if index == skip:
                            continue
                        if x == v and y not in seen:
                            seen.add(y)
                            pending.append(y)
                        elif y == v and x not in seen:
                            seen.add(x)
                            pending.append(x)
                if b not in seen:
                    bad += 1
                    break
    if total == 0:
        return "0.00000\n"
    return f"{bad / total:.5f}\n"


def random_connected(rng, n, extra):
    edges = []
    used = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        used.add((u, v))
        edges.append((u, v))
    attempts = 0
    while extra > 0 and attempts < extra * 30:
        attempts += 1
        a = rng.randint(1, n)
        b = rng.randint(1, n)
        if a == b:
            continue
        pair = (min(a, b), max(a, b))
        if pair in used:
            continue
        used.add(pair)
        edges.append(pair)
        extra -= 1
    rng.shuffle(edges)
    return edges


for trial in range(250):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 7)
    graph = random_connected(generator, count, generator.randint(0, 8))
    labels = list(range(1, count + 1))
    generator.shuffle(labels)
    graph = [(labels[a - 1], labels[b - 1]) for a, b in graph]
    assert probability(count, graph) == brute_probability(count, graph), (count, graph)


def document(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines.extend(f"{a} {b}" for a, b in edges)
    return "\n".join(lines) + "\n"


def path_edges(n):
    return [(i, i + 1) for i in range(1, n)]


def cycle_edges(n):
    if n == 1:
        return []
    if n == 2:
        return [(1, 2)]
    return [(i, i + 1) for i in range(1, n)] + [(n, 1)]


def star_edges(n, center=1):
    return [(center, v) for v in range(1, n + 1) if v != center]


def complete_edges(n):
    return [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]


def ladder_edges(rungs):
    edges = []
    for i in range(1, rungs):
        edges.append((i, i + 1))
        edges.append((rungs + i, rungs + i + 1))
    for i in range(1, rungs + 1):
        edges.append((i, rungs + i))
    return edges


def barbell_edges(left, right):
    edges = cycle_edges(left)
    edges += [(a + left, b + left) for a, b in cycle_edges(right)]
    edges.append((1, left + 1))
    return edges


def dense_edges(n, m):
    edges = path_edges(n)
    used = set(edges)
    difference = 2
    while len(edges) < m:
        for i in range(1, n - difference + 1):
            pair = (i, i + difference)
            if pair not in used:
                used.add(pair)
                edges.append(pair)
                if len(edges) == m:
                    break
        difference += 1
    return edges


def dense_cycle_edges(n, m):
    edges = cycle_edges(n)
    used = {(min(a, b), max(a, b)) for a, b in edges}
    difference = 2
    while len(edges) < m:
        for i in range(1, n - difference + 1):
            pair = (i, i + difference)
            if pair not in used:
                used.add(pair)
                edges.append(pair)
                if len(edges) == m:
                    break
        difference += 1
    return edges


def oracle(text):
    tokens = list(map(int, text.split()))
    n = tokens[0]
    m = tokens[1]
    edges = [(tokens[2 + 2 * index], tokens[3 + 2 * index]) for index in range(m)]
    return probability(n, edges)


assert probability(4, [(1, 2), (1, 3), (2, 4), (4, 1)]) == "0.50000\n"

MAX_INPUT_EDGES = dense_edges(100000, 500000)
MAX_INPUT = document(100000, MAX_INPUT_EDGES)
MAX_INPUT_EXPECTED = probability(100000, MAX_INPUT_EDGES)
MAX_OUTPUT = document(100000, star_edges(100000))
MAX_OUTPUT_EXPECTED = probability(100000, star_edges(100000))
assert MAX_OUTPUT_EXPECTED == "1.00000\n"

suite = Suite("GRAFFDEF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [(1, 2)]),
    document(3, [(1, 2), (2, 3)]),
    document(3, [(1, 2), (2, 3), (3, 1)]),
    document(3, star_edges(3, 2)),
])
suite.add_many("03_boundary", [
    document(5, cycle_edges(5)),
    document(5, complete_edges(5)),
    document(5, path_edges(5)),
    document(6, cycle_edges(6) + [(1, 4)]),
])
suite.add_many("04_structured", [
    document(1000, path_edges(1000)),
    document(1000, path_edges(1000)[::-1]),
    document(1000, cycle_edges(1000)),
    document(200, complete_edges(200)),
    document(1000, ladder_edges(500)),
])
suite.add_many("05_adversarial", [
    document(100000, barbell_edges(50000, 50000)),
    document(4000, ladder_edges(2000)),
    document(2000, random_connected(random.Random(555), 2000, 4000)),
])

def random_block(rng, count):
    n = rng.randint(5, 40)
    return document(n, random_connected(rng, n, rng.randint(0, 100)))


suite.random_cases(random_block, seeds=32, per_seed=1)


def connected_blocks():
    pairs = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    for mask in range(1, 64):
        edges = [pairs[i] for i in range(6) if mask >> i & 1]
        adjacency = {v: [] for v in range(1, 5)}
        for a, b in edges:
            adjacency[a].append(b)
            adjacency[b].append(a)
        seen = {1}
        pending = [1]
        while pending:
            v = pending.pop()
            for u in adjacency[v]:
                if u not in seen:
                    seen.add(u)
                    pending.append(u)
        if len(seen) == 4:
            yield f"g{mask:02d}", document(4, edges)


suite.exhaustive_cases(connected_blocks)
suite.add("08_max_input", "dense_500000", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "star_tree", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "5 6\r\n1 2\r\n2 3\r\n3 4\r\n4 5\r\n5 1\r\n1 3\r\n",
    "5\t6\n1\t2\n2\t3\n3\t4\n4\t5\n5\t1\n1\t3\n",
    "  5   6  \n 1  2 \n2 3\n 3 4\n4 5\n5 1\n 1 3 \n",
])
suite.add_many("11_state", [
    document(6, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 6), (6, 4)]),
    document(6, [(6, 4), (5, 6), (4, 5), (1, 4), (3, 1), (2, 3), (1, 2)]),
])
suite.add_many("12_numeric", [
    document(100000, path_edges(100000)[::-1]),
    document(100000, cycle_edges(99999) + [(1, 100000)]),
])
suite.add("13_long_run", "cycle_100000", document(100000, cycle_edges(100000)))
suite.add("14_extreme", "dense_cycle_500000",
          document(100000, dense_cycle_edges(100000, 500000)))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    ("tabs", "4\t4\n1\t2\n1\t3\n2\t4\n4\t1\n", ""),
    ("crlf", "4 4\r\n1 2\r\n1 3\r\n2 4\r\n4 1\r\n", ""),
    ("leading_zeros", "0004 0004\n0001 0002\n0001 0003\n0002 0004\n0004 0001\n", ""),
    ("trailing_spaces", "4 4 \n1 2 \n1 3 \n2 4 \n4 1 \n", ""),
])
suite.add("16_recursion", "path_100000", document(100000, path_edges(100000)))
shuffled = dense_edges(100000, 500000)
random.Random(777).shuffle(shuffled)
suite.add("17_memory", "dense_shuffled", document(100000, shuffled))


def blob_chain(sizes):
    edges = []
    offset = 0
    for position, size in enumerate(sizes):
        if size >= 3:
            block = cycle_edges(size)
        elif size == 2:
            block = [(1, 2)]
        else:
            block = []
        edges += [(a + offset, b + offset) for a, b in block]
        if position:
            edges.append((1, offset + 1))
        offset += size
    return edges


suite.add_many("18_precision", [
    document(8, blob_chain([3, 1, 1, 1, 1, 1])),
    document(128, blob_chain([127, 1])),
    document(90625, blob_chain([45312, 45313])),
])
suite.skip("19_collision",
           "no hashing is used; edges live in indexed arrays and the DSU is indexed")
suite.add_many("20_heuristic_trap", [
    document(6, [(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4), (1, 4)]),
    document(7, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 6), (6, 7), (7, 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes "
      f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B")
