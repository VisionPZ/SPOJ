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

SAMPLE = """13 15
1 2
2 3
3 5
2 4
4 6
2 6
1 4
1 7
7 8
7 9
7 10
8 11
8 12
9 12
12 13
5
1 5 13 1 2
1 6 2 1 4
1 13 6 7 8
2 13 6 7
2 13 6 8
"""


def fast(n, edges, queries):
    m = len(edges)
    adj = [[] for _ in range(n + 1)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i))
        adj[v].append((u, i))
    disc = [0] * (n + 1)
    low = [0] * (n + 1)
    par = [0] * (n + 1)
    pe = [-1] * (n + 1)
    it = [0] * (n + 1)
    is_bridge = [False] * m
    timer = 0
    stk = []
    for s in range(1, n + 1):
        if disc[s]:
            continue
        timer += 1
        disc[s] = low[s] = timer
        par[s] = 0
        pe[s] = -1
        it[s] = 0
        stk.append(s)
        while stk:
            v = stk[-1]
            if it[v] < len(adj[v]):
                u, e = adj[v][it[v]]
                it[v] += 1
                if e == pe[v]:
                    continue
                if not disc[u]:
                    par[u] = v
                    pe[u] = e
                    timer += 1
                    disc[u] = low[u] = timer
                    it[u] = 0
                    stk.append(u)
                elif disc[u] < low[v]:
                    low[v] = disc[u]
            else:
                stk.pop()
                p = par[v]
                if p:
                    if low[v] < low[p]:
                        low[p] = low[v]
                    if low[v] > disc[p]:
                        is_bridge[pe[v]] = True
    comp = [-1] * (n + 1)
    cc = 0
    for s in range(1, n + 1):
        if comp[s] != -1:
            continue
        comp[s] = cc
        que = deque([s])
        while que:
            v = que.popleft()
            for u, e in adj[v]:
                if is_bridge[e]:
                    continue
                if comp[u] == -1:
                    comp[u] = cc
                    que.append(u)
        cc += 1
    btree = [[] for _ in range(cc)]
    for e, (u, v) in enumerate(edges):
        if is_bridge[e]:
            a, b = comp[u], comp[v]
            btree[a].append(b)
            btree[b].append(a)
    bpar = [-1] * cc
    btin = [0] * cc
    border = []
    stack = [0]
    while stack:
        v = stack.pop()
        btin[v] = len(border) + 1
        border.append(v)
        for u in btree[v]:
            if u == bpar[v]:
                continue
            bpar[u] = v
            stack.append(u)
    btout = btin[:]
    for v in reversed(border):
        p = bpar[v]
        if p >= 0 and btout[v] > btout[p]:
            btout[p] = btout[v]

    disc = [0] * (n + 1)
    low = [0] * (n + 1)
    par = [0] * (n + 1)
    pe = [-1] * (n + 1)
    it = [0] * (n + 1)
    is_art = [False] * (n + 1)
    estack = []
    blocks = []
    timer = 0
    for s in range(1, n + 1):
        if disc[s]:
            continue
        timer += 1
        disc[s] = low[s] = timer
        par[s] = 0
        pe[s] = -1
        it[s] = 0
        stk = [s]
        root_children = 0
        while stk:
            v = stk[-1]
            if it[v] < len(adj[v]):
                u, e = adj[v][it[v]]
                it[v] += 1
                if e == pe[v]:
                    continue
                if not disc[u]:
                    estack.append(e)
                    par[u] = v
                    pe[u] = e
                    timer += 1
                    disc[u] = low[u] = timer
                    it[u] = 0
                    stk.append(u)
                    if v == s:
                        root_children += 1
                elif disc[u] < disc[v]:
                    estack.append(e)
                    if disc[u] < low[v]:
                        low[v] = disc[u]
            else:
                stk.pop()
                p = par[v]
                if p:
                    if low[v] < low[p]:
                        low[p] = low[v]
                    if low[v] >= disc[p]:
                        if p != s or root_children > 1:
                            is_art[p] = True
                        block = []
                        while True:
                            ee = estack.pop()
                            x, y = edges[ee]
                            block.append(x)
                            block.append(y)
                            if ee == pe[v]:
                                break
                        blocks.append(block)
    nb = len(blocks)
    art_node = [-1] * (n + 1)
    art_count = 0
    for v in range(1, n + 1):
        if is_art[v]:
            art_node[v] = nb + art_count
            art_count += 1
    total = nb + art_count
    bc = [[] for _ in range(total)]
    block_of = [-1] * (n + 1)
    for b, blk in enumerate(blocks):
        for v in set(blk):
            if is_art[v]:
                bc[b].append(art_node[v])
                bc[art_node[v]].append(b)
            else:
                block_of[v] = b
    LOG = max(1, total.bit_length())
    up = [[0] * total for _ in range(LOG)]
    depth = [0] * total
    seen = [False] * total
    seen[0] = True
    order = [0]
    for v in order:
        for u in bc[v]:
            if not seen[u]:
                seen[u] = True
                up[0][u] = v
                depth[u] = depth[v] + 1
                order.append(u)
    for k in range(1, LOG):
        upk = up[k]
        upk1 = up[k - 1]
        for v in range(total):
            upk[v] = upk1[upk1[v]]

    def lca(a, b):
        if depth[a] < depth[b]:
            a, b = b, a
        diff = depth[a] - depth[b]
        k = 0
        while diff:
            if diff & 1:
                a = up[k][a]
            diff >>= 1
            k += 1
        if a == b:
            return a
        for k in range(LOG - 1, -1, -1):
            if up[k][a] != up[k][b]:
                a = up[k][a]
                b = up[k][b]
        return up[0][a]

    edge_id = {}
    for i, (u, v) in enumerate(edges):
        edge_id[(min(u, v), max(u, v))] = i
    out = []
    for q in queries:
        if q[0] == 1:
            _, a, b, g1, g2 = q
            eid = edge_id[(min(g1, g2), max(g1, g2))]
            if not is_bridge[eid]:
                out.append("da")
                continue
            c1, c2 = comp[g1], comp[g2]
            if bpar[c1] == c2:
                c1, c2 = c2, c1
            ina = btin[c2] <= btin[comp[a]] <= btout[c2]
            inb = btin[c2] <= btin[comp[b]] <= btout[c2]
            out.append("ne" if ina != inb else "da")
        else:
            _, a, b, c = q
            if not is_art[c]:
                out.append("da")
                continue
            x = art_node[a] if is_art[a] else block_of[a]
            y = art_node[b] if is_art[b] else block_of[b]
            z = art_node[c]
            dxy = depth[x] + depth[y] - 2 * depth[lca(x, y)]
            dxz = depth[x] + depth[z] - 2 * depth[lca(x, z)]
            dzy = depth[z] + depth[y] - 2 * depth[lca(z, y)]
            out.append("ne" if dxz + dzy == dxy else "da")
    return out


def brute(n, edges, queries):
    adj = [[] for _ in range(n + 1)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i))
        adj[v].append((u, i))
    out = []
    for q in queries:
        if q[0] == 1:
            _, a, b, g1, g2 = q
            ban = {i for i, (u, v) in enumerate(edges)
                   if (u == g1 and v == g2) or (u == g2 and v == g1)}
            seen = [False] * (n + 1)
            seen[a] = True
            que = deque([a])
            while que:
                v = que.popleft()
                for u, e in adj[v]:
                    if e in ban or seen[u]:
                        continue
                    seen[u] = True
                    que.append(u)
            out.append("da" if seen[b] else "ne")
        else:
            _, a, b, c = q
            seen = [False] * (n + 1)
            seen[c] = True
            seen[a] = True
            que = deque([a])
            while que:
                v = que.popleft()
                for u, e in adj[v]:
                    if seen[u]:
                        continue
                    seen[u] = True
                    que.append(u)
            out.append("da" if seen[b] else "ne")
    return out


def connected(n, edges):
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * (n + 1)
    seen[1] = True
    que = deque([1])
    count = 1
    while que:
        v = que.popleft()
        for u in adj[v]:
            if not seen[u]:
                seen[u] = True
                count += 1
                que.append(u)
    return count == n


def random_small(rng):
    n = rng.randint(2, 8)
    edges = []
    have = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append((u, v))
        have.add((u, v))
    pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    rng.shuffle(pairs)
    for u, v in pairs:
        if rng.random() < 0.4:
            if (u, v) not in have:
                have.add((u, v))
                edges.append((u, v))
    queries = []
    for _ in range(rng.randint(1, 10)):
        if rng.random() < 0.5 or n < 3:
            g1, g2 = rng.choice(edges)
            a, b = rng.sample(range(1, n + 1), 2)
            queries.append((1, a, b, g1, g2))
        else:
            a, b, c = rng.sample(range(1, n + 1), 3)
            queries.append((2, a, b, c))
    return n, edges, queries


for trial in range(150):
    generator = random.Random(9100 + trial)
    check_n, check_edges, check_queries = random_small(generator)
    assert fast(check_n, check_edges, check_queries) == brute(check_n, check_edges, check_queries)


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    m = int(tokens[position])
    position += 1
    edges = []
    for _ in range(m):
        u = int(tokens[position])
        v = int(tokens[position + 1])
        position += 2
        edges.append((u, v))
    q = int(tokens[position])
    position += 1
    queries = []
    for _ in range(q):
        kind = int(tokens[position])
        position += 1
        if kind == 1:
            a = int(tokens[position])
            b = int(tokens[position + 1])
            g1 = int(tokens[position + 2])
            g2 = int(tokens[position + 3])
            position += 4
            queries.append((1, a, b, g1, g2))
        else:
            a = int(tokens[position])
            b = int(tokens[position + 1])
            c = int(tokens[position + 2])
            position += 3
            queries.append((2, a, b, c))
    return "\n".join(fast(n, edges, queries)) + "\n"


assert oracle(SAMPLE) == "da\nda\nda\nne\nda\n"


def document(n, edges, queries):
    lines = [f"{n} {len(edges)}"]
    lines.extend(f"{u} {v}" for u, v in edges)
    lines.append(str(len(queries)))
    lines.extend(" ".join(map(str, q)) for q in queries)
    return "\n".join(lines) + "\n"


def path_edges(n):
    return [(i, i + 1) for i in range(1, n)]


def star_edges(n, center=1):
    return [(center, v) for v in range(1, n + 1) if v != center]


def cycle_edges(n):
    edges = [(i, i + 1) for i in range(1, n)]
    edges.append((n, 1))
    return edges


def complete_edges(n):
    return [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]


def triangle_chain(k):
    edges = []
    for i in range(k):
        a = 2 * i + 1
        b = 2 * i + 2
        c = 2 * i + 3
        edges.extend([(a, b), (b, c), (c, a)])
    return edges


def random_graph(rng, n, extra):
    edges = []
    have = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append((u, v))
        have.add((u, v))
    pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    rng.shuffle(pairs)
    for u, v in pairs:
        if len(edges) >= n - 1 + extra:
            break
        if (u, v) in have:
            continue
        have.add((u, v))
        edges.append((u, v))
    return edges


def mix_queries(rng, n, edges, count):
    queries = []
    for _ in range(count):
        if rng.random() < 0.5 or n < 3:
            g1, g2 = rng.choice(edges)
            a, b = rng.sample(range(1, n + 1), 2)
            queries.append((1, a, b, g1, g2))
        else:
            a, b, c = rng.sample(range(1, n + 1), 3)
            queries.append((2, a, b, c))
    return queries


def max_graph(seed, edge_count, query_count, type1_share):
    rng = random.Random(seed)
    n = 100000
    m = edge_count
    edges = []
    have = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append((u, v))
        have.add((u, v))
    while len(edges) < m:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u == v:
            continue
        if u > v:
            u, v = v, u
        if (u, v) in have:
            continue
        have.add((u, v))
        edges.append((u, v))
    queries = []
    for _ in range(query_count):
        if rng.random() < type1_share or n < 3:
            g1, g2 = rng.choice(edges)
            a, b = rng.sample(range(1, n + 1), 2)
            queries.append((1, a, b, g1, g2))
        else:
            a, b, c = rng.sample(range(1, n + 1), 3)
            queries.append((2, a, b, c))
    return document(n, edges, queries)


def path_document(n, query_count, seed, all_type_two):
    rng = random.Random(seed)
    edges = path_edges(n)
    queries = []
    for _ in range(query_count):
        if all_type_two:
            a, b, c = rng.sample(range(1, n + 1), 3)
            queries.append((2, a, b, c))
        else:
            g1 = rng.randint(1, n - 1)
            a, b = rng.sample(range(1, n + 1), 2)
            queries.append((1, a, b, g1, g1 + 1))
    return document(n, edges, queries)


MAX_A = max_graph(101, 150000, 50000, 0.8)
MAX_B = max_graph(202, 150000, 50000, 0.3)
MAX_C = max_graph(303, 250000, 2, 0.5)
MAX_OUTPUT = path_document(100000, 100000, 11, True)
LONG_RUN = path_document(100000, 60000, 22, False)
RECURSION = path_document(100000, 3, 33, False)
NUMERIC = document(100000, star_edges(100000, 100000), [
    (1, 99999, 2, 100000, 1),
    (1, 99999, 2, 100000, 99999),
    (2, 1, 2, 100000),
    (2, 2, 3, 1),
])

BIG_INPUTS = [MAX_A, MAX_B, MAX_C, MAX_OUTPUT, LONG_RUN, RECURSION, NUMERIC]
BIG_EXPECTED = {text: oracle(text) for text in BIG_INPUTS}
MAX_INPUT_BYTES = max(len(text.encode("ascii")) for text in BIG_INPUTS)
MAX_OUTPUT_BYTES = max(len(value.encode("ascii")) for value in BIG_EXPECTED.values())

suite = Suite("POLQUERY", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(2, [(1, 2)], [(1, 1, 2, 1, 2), (1, 2, 1, 2, 1)]),
    document(3, [(1, 2), (2, 3)], [(1, 1, 3, 1, 2), (1, 1, 3, 2, 3), (2, 1, 3, 2), (2, 1, 2, 3)]),
    document(3, [(1, 2), (2, 3), (1, 3)], [(1, 1, 3, 1, 2), (1, 2, 3, 2, 3), (2, 1, 2, 3)]),
    document(2, [(1, 2)], [(1, 2, 1, 1, 2)]),
])
suite.add_many("03_boundary", [
    document(3, [(1, 2), (2, 3)], [(2, 1, 3, 1), (2, 1, 3, 3), (2, 1, 3, 2), (1, 1, 2, 1, 2)]),
    document(4, [(1, 2), (2, 3), (3, 4), (4, 1)], [(1, 1, 3, 1, 2), (2, 1, 3, 2), (2, 1, 3, 4)]),
    document(3, [(1, 2), (1, 3)], [(1, 2, 3, 1, 2), (2, 2, 3, 1), (2, 1, 2, 3)]),
    document(5, [(1, 2), (1, 3), (1, 4), (1, 5)], [(1, 2, 3, 1, 2), (1, 2, 3, 1, 4), (2, 2, 3, 1), (2, 2, 3, 4)]),
])
suite.add_many("04_structured", [
    document(10, cycle_edges(10), mix_queries(random.Random(41), 10, cycle_edges(10), 12)),
    document(10, star_edges(10), mix_queries(random.Random(42), 10, star_edges(10), 12)),
    document(6, complete_edges(6), mix_queries(random.Random(43), 6, complete_edges(6), 12)),
    document(5, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 3)],
             [(2, 1, 4, 3), (2, 1, 4, 1), (1, 1, 4, 1, 2), (2, 2, 5, 3)]),
    document(4, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 3)],
             [(2, 2, 4, 1), (2, 2, 4, 2), (1, 2, 4, 1, 2)]),
    document(10, [(i, i + 1) for i in range(1, 5)] + [(i + 5, i + 6) for i in range(1, 5)] +
             [(i, i + 5) for i in range(1, 6)],
             [(1, 1, 10, 1, 6), (1, 1, 10, 1, 2), (2, 1, 10, 3), (2, 1, 10, 6)]),
])
suite.add_many("05_adversarial", [
    document(20, path_edges(20), mix_queries(random.Random(51), 20, path_edges(20), 25)),
    document(30, star_edges(30), mix_queries(random.Random(52), 30, star_edges(30), 25)),
    document(20, path_edges(10) + [(10, v) for v in range(11, 21)],
             mix_queries(random.Random(53), 20, path_edges(10) + [(10, v) for v in range(11, 21)], 25)),
    document(17, triangle_chain(8), mix_queries(random.Random(54), 17, triangle_chain(8), 25)),
    document(40, random_graph(random.Random(55), 40, 5),
             mix_queries(random.Random(56), 40, random_graph(random.Random(55), 40, 5), 25)),
])


def random_block(rng, count):
    n = rng.randint(2, 60)
    edges = random_graph(rng, n, rng.randint(0, n))
    return document(n, edges, mix_queries(rng, n, edges, count))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(u, v) for u in range(1, 5) for v in range(u + 1, 5)]
    for mask in range(1 << len(pairs)):
        edges = [pairs[k] for k in range(len(pairs)) if (mask >> k) & 1]
        if not connected(4, edges):
            continue
        queries = []
        for u, v in edges:
            queries.append((1, u, v, u, v))
            w = next(x for x in range(1, 5) if x != u and x != v)
            queries.append((1, w, u, u, v))
        for a, b, c in [(1, 2, 3), (1, 2, 4), (1, 3, 4), (2, 3, 4)]:
            queries.append((2, a, b, c))
        yield f"g{mask:02d}", document(4, edges, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_A, expected=BIG_EXPECTED[MAX_A])
suite.add("09_max_output", "path_vertex_queries", MAX_OUTPUT, expected=BIG_EXPECTED[MAX_OUTPUT])
suite.add_many("10_format", [
    " 3   2 \n\n1  2\n 2 3 \n\n2\n 2 1 3 2 \n1 1 2 1 2\n",
    "\n\n4 3\n1 2\n2 3\n3 4\n3\n2 1 4 2\n 1 1 4 2 3 \n2 1 3 2\n",
])
suite.add("12_numeric", "max_labels_star", NUMERIC, expected=BIG_EXPECTED[NUMERIC])
suite.add("13_long_run", "path_edge_queries", LONG_RUN, expected=BIG_EXPECTED[LONG_RUN])
suite.add("14_extreme", "random_max_mixed", MAX_B, expected=BIG_EXPECTED[MAX_B])
suite.add("15_envelope", "no_final_newline",
          document(5, path_edges(5), [(1, 1, 5, 2, 3)]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs",
          document(6, cycle_edges(6), [(2, 1, 4, 2), (1, 1, 4, 1, 2)]).replace(" ", "\t"))
suite.add("15_envelope", "crlf",
          document(7, path_edges(7), [(2, 1, 7, 4), (1, 1, 7, 3, 4)]).replace("\n", "\r\n"))
suite.add("16_recursion", "deep_path", RECURSION, expected=BIG_EXPECTED[RECURSION])
suite.add("17_memory", "max_edges_min_queries", MAX_C, expected=BIG_EXPECTED[MAX_C])
suite.add("20_heuristic_trap", "diamond_tail", document(
    6, [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (4, 6)],
    [(1, 2, 3, 1, 2), (2, 2, 3, 4), (2, 5, 2, 4), (1, 5, 6, 4, 5), (2, 5, 6, 4), (2, 2, 3, 1)]))
suite.skip("11_state", "the input holds exactly one graph, so there is no repeated case that could leak state between cases")
suite.skip("18_precision", "the solution does no arithmetic beyond integer depths and indices, so there is no rounding boundary")
suite.skip("19_collision", "the solution uses no hash table; road lookup is a sorted array with binary search")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
