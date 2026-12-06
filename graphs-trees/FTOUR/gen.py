#!/usr/bin/env python3
import os, random, sys

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def write_case(name, cases):
    t = len(cases)
    lines = [str(t), ""]
    for N, M, edges in cases:
        lines.append(f"{N} {M}")
        for a, b in edges:
            lines.append(f"{a} {b}")
        lines.append("")
    if lines[-1] == "":
        lines = lines[:-1]
    with open(f"in/{name}.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(f"out/{name}.txt", "w") as f:
        for N, M, edges in cases:
            ans = solve_one(N, M, edges)
            f.write(ans + "\n")

def solve_one(N, M, edges):
    adj = [[] for _ in range(N)]
    for a, b in edges:
        adj[a-1].append(b-1)
        adj[b-1].append(a-1)
    INF = 10**9
    best = INF
    bestPath = []
    found = False
    for s in range(N):
        if found:
            break
        dist = [-1] * N
        parent = [-1] * N
        qh, qt = 0, 0
        dist[s] = 0
        q = [0] * N
        q[qt] = s
        qt += 1
        while qh < qt:
            u = q[qh]
            qh += 1
            if best != INF and dist[u] >= best // 2:
                continue
            for v in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    parent[v] = u
                    q[qt] = v
                    qt += 1
                elif v != parent[u] and u != parent[v]:
                    if dist[u] % 2 != dist[v] % 2:
                        lca = find_lca(u, v, parent)
                        if lca == -1:
                            continue
                        length = dist[u] + dist[v] - 2 * dist[lca] + 1
                        if length < best:
                            best = length
                            bestPath = build_path(u, v, lca, parent)
                            if length == 2:
                                found = True
    if best == INF:
        return "-1"
    path_str = " ".join(str(x + 1) for x in bestPath)
    return f"{best}\n{path_str} {bestPath[0] + 1}"

def find_lca(u, v, parent):
    vis = {}
    while u != -1:
        vis[u] = True
        u = parent[u]
    while v != -1:
        if v in vis:
            return v
        v = parent[v]
    return -1

def build_path(u, v, lca, parent):
    p1 = []
    cur = u
    while cur != lca:
        p1.append(cur)
        cur = parent[cur]
    p1.append(lca)
    p2 = []
    cur = v
    while cur != lca:
        p2.append(cur)
        cur = parent[cur]
    return p1 + p2[::-1]

# 1_sample - from problem statement
write_case("1_sample", [
    (3, 3, [(1, 2), (2, 3), (3, 1)]),
    (4, 4, [(1, 2), (2, 3), (3, 4), (4, 1)]),
])

# 2_edges - edge cases
write_case("2_edges", [
    # No cycle (tree)
    (3, 2, [(1, 2), (2, 3)]),
    # Triangle (odd, no even cycle)
    (3, 3, [(1, 2), (2, 3), (3, 1)]),
    # Single edge
    (2, 1, [(1, 2)]),
    # Disconnected, one even cycle
    (5, 5, [(1, 2), (2, 3), (3, 4), (4, 1), (5, 2)]),
    # Shortest path has the wrong parity; the even cycle is one step longer
    (4, 6, [(1, 2), (2, 3), (1, 4), (3, 4), (1, 3), (2, 4)]),
    # Two odd cycles sharing a vertex: no even cycle
    (5, 6, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)]),
])

# 3_wide - larger even cycles
write_case("3_wide", [
    # 6-cycle (even)
    (6, 6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)]),
    # 8-cycle (even)
    (8, 8, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 1)]),
    # Two triangles sharing a vertex (no even cycle)
    (5, 6, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)]),
])

# 4_random - random graphs with known even cycles
random.seed(42)
write_case("4_random", [
    # 10-cycle with extra chords
    (10, 12, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6),
              (6, 7), (7, 8), (8, 9), (9, 10), (10, 1),
              (2, 10), (4, 8)]),
    # Star + one even cycle
    (20, 20, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)] +
              [(1, i) for i in range(7, 21)]),
])

# 5_io - large graph with even cycle (N=3000, M=5000, within constraints)
# Tree balanced with one 6-cycle at its center, no parallel edges
def build_large_test():
    N = 3000
    edges = []
    # 6-cycle at core
    cycle = [1, 2, 3, 4, 5, 6]
    for i in range(6):
        edges.append((cycle[i], cycle[(i+1)%6]))
    # Attach paths to each cycle node
    next_node = 7
    for c in cycle:
        chain_len = 10
        prev = c
        for j in range(chain_len):
            edges.append((prev, next_node))
            prev = next_node
            next_node += 1
    # Add more edges for graph density
    # Attach trees to some existing nodes
    sec = next_node
    for _ in range(50):
        if sec >= N: break
        edges.append((1, sec))
        for j in range(5):
            if sec + 1 < N:
                edges.append((sec, sec + 1))
                sec += 1
        sec += 1
    # Fill remaining with straightforward edges to reach ~M
    while len(edges) < 5000 and sec < N:
        edges.append((1, sec))
        sec += 1
    return (N, len(edges), edges[:5000])  # cap at 5000

write_case("5_io", [build_large_test()])