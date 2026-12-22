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

CODE = "ACAB"
MAX_INPUT_BYTES = 6000000
MAX_OUTPUT_BYTES = 1400000

SAMPLE = """9 10
1 2
1 3
2 4
2 5
4 5
4 6
3 7
3 8
7 8
8 9
10
3 6 9
4 6 9
5 6 9 2
6 6 9 2
1 2
5 6 9 2
2 1
6 6 9 2
1 2
5 6 9 2
"""


class Tree:
    def __init__(self, adj, root):
        n = len(adj)
        self.n = n
        self.root = root
        parent = [root] * n
        depth = [0] * n
        seen = [False] * n
        seen[root] = True
        order = []
        stack = [root]
        while stack:
            v = stack.pop()
            order.append(v)
            for w in adj[v]:
                if not seen[w]:
                    seen[w] = True
                    parent[w] = v
                    depth[w] = depth[v] + 1
                    stack.append(w)
        self.parent = parent
        self.depth = depth
        self.order = order
        LOG = max(1, n.bit_length())
        self.LOG = LOG
        up = [parent]
        for _ in range(1, LOG):
            prev = up[-1]
            up.append([prev[prev[v]] for v in range(n)])
        self.up = up

    def lca(self, a, b):
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        lift = self.depth[a] - self.depth[b]
        for j in range(self.LOG):
            if (lift >> j) & 1:
                a = self.up[j][a]
        if a == b:
            return a
        for j in range(self.LOG - 1, -1, -1):
            if self.up[j][a] != self.up[j][b]:
                a = self.up[j][a]
                b = self.up[j][b]
        return self.up[0][a]

    def prefix(self, active):
        pref = [0] * self.n
        for v in self.order:
            if v == self.root:
                pref[v] = active[v]
            else:
                pref[v] = pref[self.parent[v]] + active[v]
        return pref

    def count_nodes(self, a, b, pref, active):
        l = self.lca(a, b)
        return pref[a] + pref[b] - 2 * pref[l] + active[l]

    def count_edges(self, a, b, pref):
        l = self.lca(a, b)
        return pref[a] + pref[b] - 2 * pref[l]

    def kth_node(self, a, b, k, pref, active):
        l = self.lca(a, b)
        pa = pref[a]
        pl = pref[l]
        up_count = pa - pl + active[l]
        if k <= up_count:
            need = pa - k + 1
            x = a
            for j in range(self.LOG - 1, -1, -1):
                c = self.up[j][x]
                if self.depth[c] >= self.depth[l] and pref[c] >= need:
                    x = c
            return x
        rem = k - up_count
        threshold = pl + rem
        x = b
        for j in range(self.LOG - 1, -1, -1):
            c = self.up[j][x]
            if self.depth[c] > self.depth[l] and pref[c] >= threshold:
                x = c
        return x

    def kth_edge(self, a, b, k, pref):
        l = self.lca(a, b)
        pa = pref[a]
        pl = pref[l]
        up_count = pa - pl
        if k <= up_count:
            need = pa - k + 1
            x = a
            for j in range(self.LOG - 1, -1, -1):
                c = self.up[j][x]
                if self.depth[c] > self.depth[l] and pref[c] >= need:
                    x = c
            return x
        rem = k - up_count
        threshold = pl + rem
        x = b
        for j in range(self.LOG - 1, -1, -1):
            c = self.up[j][x]
            if self.depth[c] > self.depth[l] and pref[c] >= threshold:
                x = c
        return x

    def path_nodes(self, a, b):
        l = self.lca(a, b)
        left = []
        x = a
        while x != l:
            left.append(x)
            x = self.parent[x]
        left.append(l)
        right = []
        x = b
        while x != l:
            right.append(x)
            x = self.parent[x]
        right.reverse()
        return left + right


def decompose(city_count, edges):
    road_count = len(edges)
    adj = [[] for _ in range(city_count)]
    for index, (a, b) in enumerate(edges):
        adj[a].append((b, index))
        adj[b].append((a, index))
    tin = [-1] * city_count
    low = [0] * city_count
    parent_city = [-1] * city_count
    parent_edge = [-1] * city_count
    next_edge = [0] * city_count
    edge_stack = []
    is_bridge = [False] * road_count
    block_cut = [[] for _ in range(city_count)]
    mark = [0] * city_count
    timer = 0
    for start in range(city_count):
        if tin[start] != -1:
            continue
        tin[start] = low[start] = timer
        timer += 1
        stack = [start]
        while stack:
            v = stack[-1]
            if next_edge[v] < len(adj[v]):
                w, e = adj[v][next_edge[v]]
                next_edge[v] += 1
                if e == parent_edge[v]:
                    continue
                if tin[w] == -1:
                    parent_city[w] = v
                    parent_edge[w] = e
                    tin[w] = low[w] = timer
                    timer += 1
                    edge_stack.append(e)
                    stack.append(w)
                else:
                    if tin[w] < tin[v]:
                        edge_stack.append(e)
                    if tin[w] < low[v]:
                        low[v] = tin[w]
            else:
                stack.pop()
                p = parent_city[v]
                if p != -1:
                    if low[v] < low[p]:
                        low[p] = low[v]
                    if low[v] >= tin[p]:
                        block_id = len(block_cut)
                        block_cut.append([])
                        stamp = block_id + 1
                        while True:
                            e = edge_stack.pop()
                            for x in (edges[e][0], edges[e][1]):
                                if mark[x] != stamp:
                                    mark[x] = stamp
                                    block_cut[block_id].append(x)
                                    block_cut[x].append(block_id)
                            if e == parent_edge[v]:
                                break
                    if low[v] > tin[p]:
                        is_bridge[parent_edge[v]] = True
    if edge_stack:
        block_id = len(block_cut)
        block_cut.append([])
        stamp = block_id + 1
        while edge_stack:
            e = edge_stack.pop()
            for x in (edges[e][0], edges[e][1]):
                if mark[x] != stamp:
                    mark[x] = stamp
                    block_cut[block_id].append(x)
                    block_cut[x].append(block_id)
    articulation = [len(block_cut[v]) >= 2 for v in range(city_count)]
    dsu = list(range(city_count))

    def find(x):
        while dsu[x] != x:
            dsu[x] = dsu[dsu[x]]
            x = dsu[x]
        return x

    for index, (a, b) in enumerate(edges):
        if not is_bridge[index]:
            ra, rb = find(a), find(b)
            if ra != rb:
                dsu[ra] = rb
    component_id = [0] * city_count
    representative = {}
    component_count = 0
    for v in range(city_count):
        r = find(v)
        if r not in representative:
            representative[r] = component_count
            component_count += 1
        component_id[v] = representative[r]
    bridge_tree = [[] for _ in range(component_count)]
    for index, (a, b) in enumerate(edges):
        if is_bridge[index]:
            u, v = component_id[a], component_id[b]
            bridge_tree[u].append(v)
            bridge_tree[v].append(u)
    return block_cut, articulation, component_id, bridge_tree, is_bridge


def oracle(data):
    tokens = data.split()
    pos = 0
    city_count = int(tokens[pos]); pos += 1
    road_count = int(tokens[pos]); pos += 1
    edges = []
    for _ in range(road_count):
        a = int(tokens[pos]) - 1; pos += 1
        b = int(tokens[pos]) - 1; pos += 1
        edges.append((a, b))
    query_count = int(tokens[pos]); pos += 1
    queries = []
    for _ in range(query_count):
        kind = int(tokens[pos]); pos += 1
        if kind == 1:
            queries.append((1, int(tokens[pos]) - 1)); pos += 1
        elif kind == 2:
            queries.append((2, int(tokens[pos]) - 1)); pos += 1
        elif kind in (3, 4):
            queries.append((kind, int(tokens[pos]) - 1, int(tokens[pos + 1]) - 1)); pos += 2
        else:
            queries.append((kind, int(tokens[pos]) - 1, int(tokens[pos + 1]) - 1, int(tokens[pos + 2]))); pos += 3
    block_cut, articulation, component_id, bridge_tree, is_bridge = decompose(city_count, edges)
    city_tree = Tree(block_cut, 0)
    road_tree = Tree(bridge_tree, component_id[0])
    road_child = [-1] * road_count
    road_at_node = [-1] * len(bridge_tree)
    for index, (a, b) in enumerate(edges):
        if is_bridge[index]:
            u, v = component_id[a], component_id[b]
            child = u if road_tree.parent[u] == v else v
            road_child[index] = child
            road_at_node[child] = index
    cop_city = [0] * city_count
    cop_road = [0] * road_count
    active_city = [0] * len(block_cut)
    for v in range(city_count):
        if articulation[v]:
            active_city[v] = 1
    active_road = [0] * len(bridge_tree)
    for x in range(len(bridge_tree)):
        if road_at_node[x] != -1:
            active_road[x] = 1
    has_toggle = any(query[0] in (1, 2) for query in queries)
    if not has_toggle:
        pref_city = city_tree.prefix(active_city)
        pref_road = road_tree.prefix(active_road)
    out = []
    for query in queries:
        kind = query[0]
        if kind == 1:
            x = query[1]
            cop_city[x] ^= 1
            active_city[x] = 0 if (cop_city[x] or not articulation[x]) else 1
        elif kind == 2:
            e = query[1]
            cop_road[e] ^= 1
            if is_bridge[e]:
                active_road[road_child[e]] = 0 if cop_road[e] else 1
        elif kind in (3, 5):
            a, b = query[1], query[2]
            if not has_toggle:
                if kind == 3:
                    total = city_tree.count_nodes(a, b, pref_city, active_city)
                    total -= active_city[a]
                    if b != a:
                        total -= active_city[b]
                    out.append(str(total))
                else:
                    k = query[3]
                    total = city_tree.count_nodes(a, b, pref_city, active_city)
                    total -= active_city[a]
                    if b != a:
                        total -= active_city[b]
                    if k > total:
                        out.append("-1")
                    else:
                        target = k + active_city[a]
                        out.append(str(city_tree.kth_node(a, b, target, pref_city, active_city) + 1))
            else:
                path = city_tree.path_nodes(a, b)
                available = []
                for node in path:
                    if node == a or node == b:
                        continue
                    if active_city[node]:
                        available.append(node)
                if kind == 3:
                    out.append(str(len(available)))
                else:
                    k = query[3]
                    out.append(str(available[k - 1] + 1) if k <= len(available) else "-1")
        else:
            a, b = query[1], query[2]
            u, v = component_id[a], component_id[b]
            if not has_toggle:
                if kind == 4:
                    out.append(str(road_tree.count_edges(u, v, pref_road)))
                else:
                    k = query[3]
                    total = road_tree.count_edges(u, v, pref_road)
                    if k > total:
                        out.append("-1")
                    else:
                        out.append(str(road_at_node[road_tree.kth_edge(u, v, k, pref_road)] + 1))
            else:
                path = road_tree.path_nodes(u, v)
                l = road_tree.lca(u, v)
                available = []
                for node in path:
                    if node == l:
                        continue
                    if active_road[node]:
                        available.append(node)
                if kind == 4:
                    out.append(str(len(available)))
                else:
                    k = query[3]
                    out.append(str(road_at_node[available[k - 1]] + 1) if k <= len(available) else "-1")
    return "\n".join(out) + ("\n" if out else "")


def render(city_count, edges, queries):
    lines = [f"{city_count} {len(edges)}"]
    for a, b in edges:
        lines.append(f"{a + 1} {b + 1}")
    lines.append(str(len(queries)))
    for query in queries:
        kind = query[0]
        if kind == 1:
            lines.append(f"1 {query[1] + 1}")
        elif kind == 2:
            lines.append(f"2 {query[1] + 1}")
        elif kind in (3, 4):
            lines.append(f"{kind} {query[1] + 1} {query[2] + 1}")
        else:
            lines.append(f"{kind} {query[1] + 1} {query[2] + 1} {query[3]}")
    return "\n".join(lines) + "\n"


def chain_edges(n):
    edges = [(i, i + 1) for i in range(n - 1)]
    if len(edges) < n:
        edges.append((0, 0))
    return edges


def ring_edges(n):
    edges = [(i, (i + 1) % n) for i in range(n)]
    if n == 1:
        edges = [(0, 0)]
    return edges


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single", render(1, [(0, 0)], [(3, 0, 0), (4, 0, 0), (5, 0, 0, 1), (6, 0, 0, 1), (1, 0), (2, 0), (3, 0, 0)]))
    suite.add("02_tiny", "two", render(2, [(0, 1)], [(3, 0, 1), (5, 0, 1, 1), (4, 0, 1), (6, 0, 1, 2), (1, 0), (3, 0, 1)]))
    suite.add("02_tiny", "same", render(3, [(0, 1), (1, 2)], [(3, 1, 1), (5, 1, 1, 1), (4, 0, 0), (6, 0, 0, 1)]))

    big = 100000
    suite.add("03_boundary", "ends", render(big, chain_edges(big),
        [(3, 0, big - 1), (5, 0, big - 1, 1), (5, 0, big - 1, big - 2),
         (3, big - 1, 0), (5, big - 1, 0, big - 2), (4, 0, big - 1),
         (6, 0, big - 1, 1), (6, 0, big - 1, big - 1), (3, big - 1, big - 1),
         (5, big - 1, big - 1, 1)]))
    suite.add("03_boundary", "small", render(2, [(0, 1), (0, 1)],
        [(3, 0, 1), (4, 0, 1), (6, 0, 1, 1), (6, 0, 1, 2), (2, 0), (4, 0, 1)]))

    suite.add("04_structured", "path", render(50, chain_edges(50),
        [(3, 0, 49), (5, 0, 49, 7), (6, 0, 49, 7), (1, 25), (5, 0, 49, 24), (2, 25), (6, 0, 49, 25)]))
    suite.add("04_structured", "star", render(40, [(0, i) for i in range(1, 40)],
        [(3, 1, 2), (5, 1, 2, 1), (3, 0, 39), (5, 0, 39, 38), (4, 0, 39), (6, 0, 39, 1), (1, 0), (5, 0, 39, 38)]))
    suite.add("04_structured", "cycle", render(30, ring_edges(30),
        [(3, 0, 15), (5, 0, 15, 1), (4, 0, 15), (6, 0, 15, 1), (3, 7, 9)]))
    suite.add("04_structured", "duplicated", render(12, [(i, (i + 1) % 12) for i in range(12)] + [(i, (i + 1) % 12) for i in range(12)],
        [(3, 0, 6), (5, 0, 6, 2), (4, 0, 6), (6, 0, 6, 2)]))
    suite.add("04_structured", "balanced", render(63, [(i, 2 * i + 1) for i in range(31)] + [(i, 2 * i + 2) for i in range(31)],
        [(3, 0, 62), (5, 0, 62, 10), (6, 0, 62, 10), (1, 31), (5, 0, 62, 10), (2, 30)]))

    suite.add("05_adversarial", "chain_static", render(big, chain_edges(big),
        [(3, 0, big - 1), (5, 0, big - 1, 50000), (6, 0, big - 1, 50000),
         (3, big // 2, big - 1), (5, big // 2, big - 1, 40000),
         (4, 0, big - 1), (6, 0, big - 1, 99999), (3, 1, big - 2)]))
    suite.add("05_adversarial", "chain_dynamic", render(4000, chain_edges(4000),
        [(1, 0), (2, 0), (3, 0, 3999), (5, 0, 3999, 2000), (1, 0), (2, 0),
         (5, 0, 3999, 2000), (1, 3999), (5, 0, 3999, 3998), (1, 3999), (5, 0, 3999, 3998)]))
    suite.add("05_adversarial", "dense_blocks", render(60, [(i, j) for i in range(0, 20) for j in range(i + 1, 20)] + [(20 * b + i, 20 * b + j) for b in range(1, 3) for i in range(20) for j in range(i + 1, 20)] + [(0, 20), (20, 40)],
        [(3, 5, 45), (5, 5, 45, 1), (4, 5, 45), (6, 5, 45, 1), (1, 0), (5, 5, 45, 1)]))

    def random_block(rng, items):
        n = rng.randint(2, 40)
        edges = [(v, rng.randint(0, v - 1)) for v in range(1, n)]
        for _ in range(rng.randint(0, 30)):
            edges.append((rng.randint(0, n - 1), rng.randint(0, n - 1)))
        queries = []
        for _ in range(items):
            kind = rng.choice([1, 2, 3, 4, 5, 6])
            if kind == 1:
                queries.append((1, rng.randint(0, n - 1)))
            elif kind == 2:
                queries.append((2, rng.randint(0, len(edges) - 1)))
            elif kind in (3, 4):
                queries.append((kind, rng.randint(0, n - 1), rng.randint(0, n - 1)))
            else:
                queries.append((kind, rng.randint(0, n - 1), rng.randint(0, n - 1), rng.randint(1, 8)))
        return render(n, edges, queries)

    suite.random_cases(random_block, seeds=32, per_seed=200)

    exhaustive_graphs = [
        (3, [(0, 1), (1, 2)]),
        (3, [(0, 2), (2, 1)]),
        (3, [(0, 1), (0, 2)]),
        (3, [(0, 1), (1, 2), (0, 2)]),
        (4, [(0, 1), (1, 2), (2, 3)]),
        (4, [(0, 1), (0, 2), (0, 3)]),
        (4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
        (4, [(0, 1), (0, 2), (1, 2), (2, 3)]),
    ]
    for index, (n, edges) in enumerate(exhaustive_graphs):
        queries = [(3, 0, n - 1), (4, 0, n - 1), (5, 0, n - 1, 1), (6, 0, n - 1, 1),
                   (1, n // 2), (5, 0, n - 1, 1), (2, 0), (6, 0, n - 1, 1), (1, n // 2)]
        suite.add("07_exhaustive", f"g{index}", render(n, edges, queries))

    query_lines = []
    for i in range(200000):
        if i % 50000 == 0:
            query_lines.append((1, (i * 37) % big))
        elif i % 50000 == 1:
            query_lines.append((2, (i * 53) % 100000))
        elif i % 2 == 0:
            query_lines.append((6, big - 1, big - 1, big))
        else:
            query_lines.append((5, big - 1, big - 1, big))
    suite.add("08_max_input", "max", render(big, ring_edges(big), query_lines))

    star_edges = [(big - 1, i) for i in range(big - 1)] + [(big - 1, big - 1)]
    output_queries = []
    for i in range(200000):
        leaf = i % (big - 1)
        other = (i * 7919 + 1) % (big - 1)
        if leaf == other:
            other = (other + 1) % (big - 1)
        output_queries.append((5, leaf, other, 1))
    suite.add("09_max_output", "max", render(big, star_edges, output_queries))

    base = (8, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 6), (6, 7)],
            [(3, 0, 5), (5, 0, 5, 2), (4, 0, 5), (6, 0, 5, 2), (1, 1), (5, 0, 5, 2)])
    suite.add("10_format", "crlf", render(*base).replace("\n", "\r\n"))
    suite.add("10_format", "blank", render(*base).replace("\n", "\n\n"))
    suite.add("10_format", "spaces", "\n".join("  " + line + "   " for line in render(*base).splitlines()) + "\n")
    suite.add("10_format", "tabs", render(*base).replace(" ", "\t"))
    suite.add("10_format", "repeat", render(*base) + render(*base))

    state_edges = chain_edges(2000)
    state_queries = []
    for i in range(2000):
        if i % 3 == 0:
            state_queries.append((1, (i * 13) % 2000))
        elif i % 3 == 1:
            state_queries.append((2, (i * 17) % len(state_edges)))
        elif i % 2 == 0:
            state_queries.append((5, 0, 1999, 1 + (i * 31) % 1998))
        else:
            state_queries.append((6, 0, 1999, 1 + (i * 29) % 1999))
    suite.add("11_state", "toggles", render(2000, state_edges, state_queries))
    suite.add("11_state", "repeat_blocks", render(300, chain_edges(300),
        [(3, 0, 299), (1, 150), (3, 0, 299), (1, 150), (3, 0, 299), (2, 100), (4, 0, 299), (2, 100), (4, 0, 299)]) * 2)
    suite.add("11_state", "mixed", render(500, [(i, (i + 1) % 500) for i in range(500)] + [(0, 250), (100, 400)],
        [(3, 0, 400), (4, 0, 400), (1, 250), (3, 0, 400), (2, 500), (4, 0, 400), (1, 250), (2, 500), (3, 0, 400), (4, 0, 400)]))

    suite.add("12_numeric", "maxima", render(big, chain_edges(big),
        [(3, 0, big - 1), (5, 0, big - 1, big - 2), (6, 0, big - 1, big - 1),
         (1, big - 1), (5, 0, big - 1, big - 2), (2, big - 2), (6, 0, big - 1, big - 1),
         (1, big - 1), (2, big - 2), (5, 0, big - 1, big - 2), (6, 0, big - 1, big - 1)]))
    suite.add("12_numeric", "overflow_shapes", render(big, ring_edges(big) + [(0, big - 1)] * 10,
        [(3, 0, big - 1), (4, 0, big - 1), (5, 0, big - 1, big), (6, 0, big - 1, big)]))
    suite.add("12_numeric", "k_edges", render(10, chain_edges(10),
        [(5, 0, 9, 1), (5, 0, 9, 8), (5, 0, 9, 9), (6, 0, 9, 1), (6, 0, 9, 9), (6, 0, 9, 10), (5, 9, 0, 1), (6, 9, 0, 9)]))

    long_queries = [(1, 50000), (2, 50000)] + [(5, 0, big - 1, 50000), (6, 0, big - 1, 50000)] * 100 + [(1, 50000), (2, 50000), (5, 0, big - 1, 50000)]
    suite.add("13_long_run", "chain", render(big, chain_edges(big), long_queries))
    suite.add("13_long_run", "chain_reversed", render(big, chain_edges(big), [(3, big - 1, 0), (5, big - 1, 0, 50000), (6, big - 1, 0, 50000)] * 60))

    extreme_queries = []
    for i in range(200000):
        k = 1 + (i * 104729) % (big - 2)
        if i % 4 == 0:
            extreme_queries.append((3, 0, big - 1))
        elif i % 4 == 1:
            extreme_queries.append((4, 0, big - 1))
        elif i % 4 == 2:
            extreme_queries.append((5, 0, big - 1, k))
        else:
            extreme_queries.append((6, 0, big - 1, k))
    suite.add("14_extreme", "combined", render(big, chain_edges(big), extreme_queries))

    envelope = render(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 3)], [(3, 0, 5), (5, 0, 5, 2), (6, 0, 5, 2)])
    suite.add("15_envelope", "no_final_newline", envelope.rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_tabs", envelope.replace("\n", "\r\n").replace(" ", "\t"))
    suite.add("15_envelope", "leading_zeros", render(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 3)], [(3, 0, 5), (5, 0, 5, 2)]) .replace("6 6", "0006 06").replace("3 1 6", "03 01 06"))
    suite.add("15_envelope", "trailing_spaces", "\n".join(line + "  " for line in envelope.splitlines()) + "\n")

    suite.add("16_recursion", "deep_chain", render(big, chain_edges(big),
        [(3, 0, big - 1), (5, 0, big - 1, 1), (5, 0, big - 1, big - 2), (6, 0, big - 1, big - 1), (3, big - 1, 0), (5, big - 1, 0, big - 2)]))
    suite.add("17_memory", "max_adjacency", render(big, chain_edges(big),
        [(3, 50000, big - 1), (5, 50000, big - 1, 25000), (4, 50000, big - 1), (6, 50000, big - 1, 25000), (3, 0, 50000)]))

    suite.skip("18_precision", "the problem has only integer indices and counts, so no floating point rounding exists")
    suite.skip("19_collision", "answers come from integer arrays and Fenwick sums, not hash containers")
    suite.skip("20_heuristic_trap", "the required answers are exact counts, so no greedy or approximate choice exists")

    report = suite.write()
    print(f"{CODE}: {report['case_count']} cases, {report['random_seed_count']} seeds, "
          f"max input {report['max_input_bytes']}, max output {report['max_output_bytes']}")


if __name__ == "__main__":
    main()
