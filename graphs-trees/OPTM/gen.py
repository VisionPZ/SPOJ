#!/usr/bin/env python3
import random
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_INPUT = """1
3 2
1 2
2 3
2
1 5
3 100
"""

RNG = random.Random(123456)

def parse(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor]); cursor += 1
    cases = []
    for _ in range(count):
        node_count = int(tokens[cursor]); cursor += 1
        edge_count = int(tokens[cursor]); cursor += 1
        edges = []
        for __ in range(edge_count):
            u = int(tokens[cursor]); cursor += 1
            v = int(tokens[cursor]); cursor += 1
            edges.append((u, v))
        known_count = int(tokens[cursor]); cursor += 1
        known = []
        for __ in range(known_count):
            node = int(tokens[cursor]); cursor += 1
            mark = int(tokens[cursor]); cursor += 1
            known.append((node, mark))
        cases.append((node_count, edges, known))
    return cases

def min_cut_oracle(node_count, edges, known):
    class Dinic:
        def __init__(self, n):
            self.n = n
            self.graph = [[] for _ in range(n)]
        def add_edge(self, u, v, cap):
            self.graph[u].append([v, cap, len(self.graph[v])])
            self.graph[v].append([u, 0, len(self.graph[u]) - 1])
        def bfs(self, s, t):
            level = [-1] * self.n
            q = deque([s])
            level[s] = 0
            while q:
                u = q.popleft()
                for v, cap, rev in self.graph[u]:
                    if cap > 0 and level[v] == -1:
                        level[v] = level[u] + 1
                        q.append(v)
            self.level = level
            return level[t] != -1
        def dfs(self, u, t, f):
            if u == t:
                return f
            for i in range(self.it[u], len(self.graph[u])):
                self.it[u] = i
                v, cap, rev = self.graph[u][i]
                if cap > 0 and self.level[v] == self.level[u] + 1:
                    ret = self.dfs(v, t, min(f, cap))
                    if ret:
                        self.graph[u][i][1] -= ret
                        self.graph[v][rev][1] += ret
                        return ret
            return 0
        def max_flow(self, s, t):
            flow = 0
            INF = 10**9
            while self.bfs(s, t):
                self.it = [0] * self.n
                while True:
                    pushed = self.dfs(s, t, INF)
                    if not pushed:
                        break
                    flow += pushed
            return flow
        def reachable_from(self, s):
            visited = [False] * self.n
            q = deque([s])
            visited[s] = True
            while q:
                u = q.popleft()
                for v, cap, rev in self.graph[u]:
                    if cap > 0 and not visited[v]:
                        visited[v] = True
                        q.append(v)
            return visited

    n = node_count
    marks = [0] * (n + 1)
    for bit in range(31):
        dinic = Dinic(n + 2)
        S = 0
        T = n + 1
        for u, v in edges:
            dinic.add_edge(u, v, 1)
            dinic.add_edge(v, u, 1)
        INF = 10**9
        for node, mark in known:
            if mark >> bit & 1:
                dinic.add_edge(S, node, INF)
            else:
                dinic.add_edge(node, T, INF)
        dinic.max_flow(S, T)
        reachable = dinic.reachable_from(S)
        for i in range(1, n + 1):
            if reachable[i]:
                marks[i] |= (1 << bit)
    return [marks[i] for i in range(1, n + 1)]

def oracle(text):
    cases = parse(text)
    lines = []
    for node_count, edges, known in cases:
        result = min_cut_oracle(node_count, edges, known)
        lines.extend(str(v) for v in result)
    return "\n".join(lines) + "\n"

def verify():
    out = oracle(SAMPLE_INPUT)
    assert out == "5\n4\n100\n", repr(out)
    for trial in range(200):
        n = RNG.randint(2, 7)
        possible_edges = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
        RNG.shuffle(possible_edges)
        edge_count = RNG.randint(0, min(10, len(possible_edges)))
        edges = possible_edges[:edge_count]
        known_count = RNG.randint(0, n)
        known_nodes = sorted(RNG.sample(range(1, n + 1), known_count))
        known_single_bit = [(node, RNG.randint(0, 1)) for node in known_nodes]

        oracle_result = min_cut_oracle(n, edges, known_single_bit)
        known_map = dict(known_single_bit)
        free_nodes = [i for i in range(1, n + 1) if i not in known_map]

        oracle_cost = sum(oracle_result[u - 1] ^ oracle_result[v - 1] for u, v in edges)
        best_cost = 10**9
        for mask in range(1 << len(free_nodes)):
            marks = dict(known_map)
            for idx, node in enumerate(free_nodes):
                marks[node] = (mask >> idx) & 1
            for i in range(1, n + 1):
                if i not in marks:
                    marks[i] = 0
            total = sum(marks[u] ^ marks[v] for u, v in edges)
            if total < best_cost:
                best_cost = total
        assert oracle_cost == best_cost, (
            "Trial %d: oracle cost %d vs brute best %d edges=%s known=%s oracle=%s" %
            (trial, oracle_cost, best_cost, edges, known_single_bit, oracle_result)
        )

def write_pair(name, cases):
    if not cases:
        return
    lines = [str(len(cases))]
    for node_count, edges, known in cases:
        lines.append("%d %d" % (node_count, len(edges)))
        for u, v in edges:
            lines.append("%d %d" % (u, v))
        lines.append(str(len(known)))
        for node, mark in known:
            lines.append("%d %d" % (node, mark))
    input_text = "\n".join(lines) + "\n"
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))

def build_edges():
    cases = [
        (2, [(1, 2)], [(1, 0), (2, 1)]),
        (2, [(1, 2)], [(1, 1), (2, 0)]),
        (3, [(1, 2), (2, 3)], [(1, 0)]),
        (3, [(1, 2), (2, 3), (1, 3)], [(1, 7), (2, 0)]),
        (4, [(1, 2), (2, 3), (3, 4)], []),
        (4, [(1, 2), (2, 3), (3, 4), (1, 4)], [(2, 1), (3, 2)]),
        (5, [(1, 2), (2, 3), (3, 4), (4, 5)], [(1, 5), (5, 10)]),
        (5, [(1, 2), (1, 3), (2, 4), (3, 5)], [(2, 31), (3, 1)]),
    ]
    write_pair("2_edges", cases)

def build_wide():
    n = 500
    edges = [(i, i + 1) for i in range(1, n)]
    for i in range(1, n - 2):
        edges.append((i, i + 2))
    edges = edges[:3000]
    known = [(1, 0), (n, (1 << 31) - 1)]
    write_pair("3_wide", [(n, edges, known)])

def build_random():
    cases = []
    for _ in range(12):
        n = RNG.randint(10, 60)
        possible = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
        RNG.shuffle(possible)
        m = RNG.randint(n - 1, min(3 * n, len(possible)))
        edges = possible[:m]
        known_count = RNG.randint(0, min(n, 5))
        known_nodes = sorted(RNG.sample(range(1, n + 1), known_count))
        known = [(node, RNG.randint(0, (1 << 31) - 1)) for node in known_nodes]
        cases.append((n, edges, known))
    for _ in range(12):
        n = RNG.randint(100, 250)
        edges = []
        for i in range(2, n + 1):
            parent = RNG.randint(1, i - 1)
            edges.append((parent, i))
        extra = RNG.randint(10, 100)
        for __ in range(extra):
            u = RNG.randint(1, n)
            v = RNG.randint(1, n)
            if u != v and (u, v) not in edges and (v, u) not in edges:
                edges.append((u, v))
        edges = edges[:min(len(edges), 3000)]
        known_count = RNG.randint(0, min(n, 10))
        known_nodes = sorted(RNG.sample(range(1, n + 1), known_count))
        known = [(node, RNG.randint(0, (1 << 31) - 1)) for node in known_nodes]
        cases.append((n, edges, known))
    write_pair("4_random", cases)

def build_io():
    cases = []
    for _ in range(10):
        n = 500
        edges = []
        for i in range(2, n + 1):
            edges.append((RNG.randint(1, i - 1), i))
        while len(edges) < 3000:
            u = RNG.randint(1, n)
            v = RNG.randint(1, n)
            if u != v and (u, v) not in edges and (v, u) not in edges:
                edges.append((u, v))
        known_count = RNG.randint(1, 10)
        known_nodes = sorted(RNG.sample(range(1, n + 1), known_count))
        known = [(node, RNG.randint(0, (1 << 31) - 1)) for node in known_nodes]
        cases.append((n, edges[:3000], known))
    write_pair("5_io", cases)

def build_stress():
    stress_path = Path("/tmp/OPTM_big.txt")
    n = 500
    edges = [(i, i + 1) for i in range(1, n)]
    remaining = [(u, v) for u in range(1, n + 1) for v in range(u + 2, n + 1)]
    RNG.shuffle(remaining)
    for u, v in remaining:
        if len(edges) >= 3000:
            break
        edges.append((u, v))
    edges = edges[:3000]
    known = [(1, 0), (n, (1 << 31) - 1)]
    input_text = "1\n%d %d\n" % (n, len(edges))
    for u, v in edges:
        input_text += "%d %d\n" % (u, v)
    input_text += "%d\n" % len(known)
    for node, mark in known:
        input_text += "%d %d\n" % (node, mark)
    stress_path.write_text(input_text)

def main():
    import sys
    verify()
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
    assert oracle(SAMPLE_INPUT) == "5\n4\n100\n"
    (ROOT / "out" / "1_sample.out").write_text(oracle(SAMPLE_INPUT))
    build_edges()
    build_wide()
    build_random()
    build_io()
    build_stress()
    print("gen complete")

if __name__ == "__main__":
    main()