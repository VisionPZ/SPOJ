#!/usr/bin/env python3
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

sys.setrecursionlimit(1000000)
INF = 10 ** 9

SAMPLE = """10 14
1 10
1 2
1 3
1 4
2 5
3 5
3 6
4 6
5 7
5 8
6 8
6 9
7 10
8 10
9 10
"""
SAMPLE_TWO = """10 14
5 10
1 2
1 3
1 4
2 5
3 5
3 6
4 6
5 7
5 8
6 8
6 9
7 10
8 10
9 10
"""


def document(n, s, t, edges):
    assert (min(s, t), max(s, t)) not in {
        (min(a, b), max(a, b)) for a, b in edges}
    lines = [f"{n} {len(edges)}", f"{s} {t}"]
    lines.extend(f"{a} {b}" for a, b in edges)
    return "\n".join(lines) + "\n"


def min_vertex_cut(n, source, sink, edges):
    graph = [[] for _ in range(2 * n)]

    def add(a, b, capacity):
        graph[a].append([b, capacity, len(graph[b])])
        graph[b].append([a, 0, len(graph[a]) - 1])

    def in_node(v):
        return 2 * (v - 1)

    def out_node(v):
        return 2 * (v - 1) + 1

    for v in range(1, n + 1):
        add(in_node(v), out_node(v), INF if v in (source, sink) else 1)
    for a, b in edges:
        add(out_node(a), in_node(b), INF)
        add(out_node(b), in_node(a), INF)
    start = out_node(source)
    finish = in_node(sink)
    total = 0
    while True:
        level = [-1] * len(graph)
        level[start] = 0
        queue = deque([start])
        while queue:
            node = queue.popleft()
            for to, capacity, _ in graph[node]:
                if capacity > 0 and level[to] < 0:
                    level[to] = level[node] + 1
                    queue.append(to)
        if level[finish] < 0:
            return total
        pointer = [0] * len(graph)

        def push(node, flow):
            if node == finish:
                return flow
            while pointer[node] < len(graph[node]):
                edge = graph[node][pointer[node]]
                if edge[1] > 0 and level[edge[0]] == level[node] + 1:
                    sent = push(edge[0], min(flow, edge[1]))
                    if sent:
                        edge[1] -= sent
                        graph[edge[0]][edge[2]][1] += sent
                        return sent
                pointer[node] += 1
            return 0

        while True:
            sent = push(start, INF)
            if not sent:
                break
            total += sent


def brute(n, source, sink, edges):
    adjacency = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    others = [v for v in range(1, n + 1) if v not in (source, sink)]
    for size in range(len(others) + 1):
        for subset in itertools.combinations(others, size):
            blocked = set(subset)
            seen = {source}
            queue = deque([source])
            while queue:
                node = queue.popleft()
                for nxt in adjacency[node]:
                    if nxt not in blocked and nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
            if sink not in seen:
                return size
    return len(others)


for trial in range(400):
    generator = random.Random(9000 + trial)
    n = generator.randint(3, 6)
    possible = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)
                if (a, b) != (1, n)]
    edges = [pair for pair in possible if generator.random() < 0.5]
    if not edges:
        edges = [possible[0]]
    assert min_vertex_cut(n, 1, n, edges) == brute(n, 1, n, edges), (n, edges)


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    s = int(tokens[2])
    t = int(tokens[3])
    edges = [(int(tokens[4 + 2 * i]), int(tokens[5 + 2 * i])) for i in range(m)]
    value = min_vertex_cut(n, s, t, edges)
    if value >= INF:
        raise ValueError("s and t are adjacent")
    return f"{value}\n"


assert oracle(SAMPLE) == "2\n"
assert oracle(SAMPLE_TWO) == "3\n"

PAIRS = [(a, b) for a in range(1, 1001) for b in range(a + 1, 1001)]


def longest_edges(s, t, count, seed):
    rng = random.Random(seed)
    ranked = [pair for pair in PAIRS if pair != (min(s, t), max(s, t))]
    noise = {pair: rng.random() for pair in ranked}
    ranked.sort(key=lambda pair: (len(str(pair[0])) + len(str(pair[1])),
                                  noise[pair]), reverse=True)
    chosen = set(ranked[:count])
    for vertex in (s, t):
        if any(vertex in pair for pair in chosen):
            continue
        replacement = next(pair for pair in ranked
                           if vertex in pair and pair not in chosen)
        removable = next(pair for pair in reversed(ranked[:count])
                         if s not in pair and t not in pair)
        chosen.discard(removable)
        chosen.add(replacement)
    assert len(chosen) == count
    assert any(s in pair for pair in chosen)
    assert any(t in pair for pair in chosen)
    return sorted(chosen)


STAR_EDGES = ([(1, middle) for middle in range(2, 1000)] +
              [(middle, 1000) for middle in range(2, 1000)])
MAX_OUTPUT = document(1000, 1, 1000, STAR_EDGES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "998\n"

MAX_INPUT = document(1000, 999, 998, longest_edges(999, 998, 5000, 20261215))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def random_document(rng, count):
    n = rng.randint(3, 60)
    s = rng.randint(1, n)
    t = rng.randint(1, n)
    while t == s:
        t = rng.randint(1, n)
    possible = [pair for pair in itertools.combinations(range(1, n + 1), 2)
                if set(pair) != {s, t}]
    m = rng.randint(1, min(len(possible), n * 3))
    edges = rng.sample(possible, m)
    return document(n, s, t, edges)


def exhaustive_blocks():
    pairs = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4)]
    for mask in range(1, 1 << len(pairs)):
        edges = [pairs[index] for index in range(len(pairs)) if mask >> index & 1]
        yield f"g{mask:03d}", document(4, 1, 4, edges)


def envelope_documents():
    yield "no_final_newline", SAMPLE.rstrip("\n")
    yield "tabs", SAMPLE.replace(" ", "\t")
    yield "crlf", SAMPLE_TWO.replace("\n", "\r\n")
    yield "leading_zeros", "\n".join(
        " ".join(token.zfill(4) for token in line.split())
        for line in SAMPLE.splitlines()) + "\n"


LADDER = ([(i, i + 1) for i in range(1, 500)] +
          [(500 + i, 500 + i + 1) for i in range(1, 500)] +
          [(i, 500 + i) for i in range(1, 501)])

RING = [(i, i + 1) for i in range(1, 1000)] + [(1, 1000)]

LEFT = 100
RIGHT = 200
LAYERED = ([(1, left) for left in range(LEFT, LEFT + 50)] +
           [(left, right) for left in range(LEFT, LEFT + 50)
            for right in range(RIGHT, RIGHT + 50)] +
           [(right, 1000) for right in range(RIGHT, RIGHT + 50)])

PARALLEL = ([(1, 2 + offset) for offset in range(100)] +
            [(2 + offset, 102 + offset) for offset in range(100)] +
            [(102 + offset, 1000) for offset in range(100)])

TRAP = [(1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 6), (2, 6), (5, 7),
        (6, 8), (7, 10), (8, 10), (7, 9), (8, 9), (9, 10)]

CHAIN = [(i, i + 1) for i in range(1, 31)]

suite = Suite("BANKROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE_TWO)
suite.add_many("02_tiny", [
    document(3, 1, 2, [(1, 3)]),
    document(3, 1, 3, [(1, 2), (2, 3)]),
    document(5, 1, 5, [(1, 2), (2, 3), (3, 4), (4, 5)]),
    document(4, 1, 2, [(1, 3), (3, 4)]),
])
suite.add_many("03_boundary", [
    document(4, 1, 3, [(1, 2), (2, 3)]),
    document(1000, 1, 1000, [(2, 3)]),
    document(1000, 1, 1000, [(1, 2)]),
    document(5, 1, 5, [(1, 2), (2, 5), (1, 3), (3, 4), (4, 5)]),
])
suite.add_many("04_structured", [
    document(20, 1, 20, [(i, i + 1) for i in range(1, 20)]),
    document(20, 1, 20, [(i + 1, i) for i in range(19, 0, -1)]),
    document(20, 1, 11, [(i, i % 20 + 1) for i in range(1, 21)]),
    document(31, 1, 31, [(i, 2 * i) for i in range(1, 16)] +
             [(i, 2 * i + 1) for i in range(1, 16)]),
    document(20, 1, 20, [(i, i + 1) for i in range(1, 10)] +
             [(10 + i, 11 + i) for i in range(1, 10)] +
             [(i, 10 + i) for i in range(1, 11)]),
])
suite.add_many("05_adversarial", [
    document(1000, 1, 1000, LAYERED),
    document(1000, 1, 1000, PARALLEL),
])
suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_cases():
    return exhaustive_blocks()


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "star", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    SAMPLE.replace("10 14", "10  14").replace("1 2\n", "1   2\n"),
    "\n" + SAMPLE.replace("\n", "\n\n").rstrip("\n") + "\n\n",
    "10 14 1 10\n" + SAMPLE.split("\n", 2)[2],
])
suite.add_many("11_state", [
    document(31, 1, 31, CHAIN),
    document(31, 31, 1, CHAIN),
    document(31, 1, 30, CHAIN),
])
suite.add_many("12_numeric", [
    document(1000, 998, 1000,
             [(998, middle) for middle in range(500, 900)] +
             [(middle, 1000) for middle in range(500, 900)]),
    document(1000, 999, 1000, [(999, 998), (998, 1000)]),
])
suite.add_many("13_long_run", [
    document(1000, 1, 500, RING),
    document(1000, 1, 1000, LADDER),
])
suite.add_many("14_extreme", [
    document(1000, 1, 1000, longest_edges(1, 1000, 4500, 777)),
])
for label, text in envelope_documents():
    suite.add("15_envelope", label, text, raw=(label == "no_final_newline"))
suite.add("16_recursion", "path", document(1000, 1, 1000,
                                            [(i, i + 1) for i in range(1, 1000)]))
suite.add("17_memory", "dense", document(1000, 1, 1000,
                                         longest_edges(1, 1000, 4500, 424242)))
suite.skip("18_precision",
           "all capacities and flow values are small integers, with no floating point")
suite.skip("19_collision",
           "vertex identifiers index plain arrays, so no hashing or keyed lookup exists")
suite.add("20_heuristic_trap", "bottleneck", document(10, 1, 10, TRAP))

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii")), report["max_input_bytes"]
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
