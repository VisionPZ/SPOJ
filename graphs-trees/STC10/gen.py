#!/usr/bin/env python3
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

SAMPLE = "5 5\n1 2\n2 3\n1 3\n3 4\n4 5\n"


def answers(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    disc = [0] * (n + 1)
    low = [0] * (n + 1)
    parent = [0] * (n + 1)
    size = [1] * (n + 1)
    separated = [0] * (n + 1)
    pairs = [0] * (n + 1)
    order = [0] * (n + 1)
    timer = 0
    for root in range(1, n + 1):
        if disc[root]:
            continue
        timer += 1
        disc[root] = low[root] = timer
        stack = [root]
        while stack:
            v = stack[-1]
            if order[v] < len(adjacency[v]):
                u = adjacency[v][order[v]]
                order[v] += 1
                if u == parent[v]:
                    continue
                if disc[u] == 0:
                    parent[u] = v
                    timer += 1
                    disc[u] = low[u] = timer
                    stack.append(u)
                elif disc[u] < low[v]:
                    low[v] = disc[u]
            else:
                stack.pop()
                p = parent[v]
                if p:
                    if low[v] < low[p]:
                        low[p] = low[v]
                    size[p] += size[v]
                    if low[v] >= disc[p]:
                        separated[p] += size[v]
                        pairs[p] += size[v] * (size[v] - 1)
    total = n * (n - 1)
    result = []
    for v in range(1, n + 1):
        rest = n - 1 - separated[v]
        result.append(total - pairs[v] - rest * (rest - 1))
    return result


def brute(n, edges):
    result = []
    for blocked in range(1, n + 1):
        adjacency = [[] for _ in range(n + 1)]
        for a, b in edges:
            if a == blocked or b == blocked:
                continue
            adjacency[a].append(b)
            adjacency[b].append(a)
        seen = [False] * (n + 1)
        possible = 0
        for start in range(1, n + 1):
            if start == blocked or seen[start]:
                continue
            seen[start] = True
            stack = [start]
            component = 0
            while stack:
                v = stack.pop()
                component += 1
                for u in adjacency[v]:
                    if not seen[u]:
                        seen[u] = True
                        stack.append(u)
            possible += component * (component - 1)
        result.append(n * (n - 1) - possible)
    return result


def random_connected(n, m, rng):
    edges = []
    seen = set()
    for v in range(2, n + 1):
        p = rng.randint(1, v - 1)
        edges.append((p, v))
        seen.add((p, v))
    while len(edges) < m:
        a = rng.randint(1, n)
        b = rng.randint(1, n)
        if a == b:
            continue
        key = (min(a, b), max(a, b))
        if key in seen:
            continue
        seen.add(key)
        edges.append(key)
    rng.shuffle(edges)
    return edges


def filled(base, n, m, rng):
    edges = list(base)
    seen = {(min(a, b), max(a, b)) for a, b in edges}
    while len(edges) < m:
        a = rng.randint(1, n)
        b = rng.randint(1, n)
        if a == b:
            continue
        key = (min(a, b), max(a, b))
        if key in seen:
            continue
        seen.add(key)
        edges.append(key)
    rng.shuffle(edges)
    return edges


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 7)
    limit = count * (count - 1) // 2
    edge_count = generator.randint(max(0, count - 1), limit)
    values = random_connected(count, edge_count, generator)
    assert answers(count, values) == brute(count, values), (count, values)


def oracle(text):
    tokens = list(map(int, text.split()))
    n, m = tokens[0], tokens[1]
    edges = [(tokens[2 + 2 * i], tokens[3 + 2 * i]) for i in range(m)]
    return "\n".join(map(str, answers(n, edges))) + "\n"


assert oracle(SAMPLE) == "8\n8\n16\n14\n8\n"


def document(n, edges):
    return f"{n} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


def path(n):
    return [(i, i + 1) for i in range(1, n)]


def star(n, center=1):
    return [(center, v) for v in range(1, n + 1) if v != center]


def cycle(n):
    return path(n) + [(1, n)]


generator = random.Random(20261214)
MAX_INPUT = document(100000, random_connected(100000, 500000, generator))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, path(100000))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("STC10", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, []),
    document(2, [(1, 2)]),
    document(3, [(1, 2), (2, 3)]),
    document(3, [(1, 2), (2, 3), (1, 3)]),
])
suite.add_many("03_boundary", [
    document(5, list(itertools.combinations(range(1, 6), 2))),
    document(100000, [(v // 2, v) for v in range(2, 100001)]),
    document(100000, star(100000) + [(2, 3)]),
])
suite.add_many("04_structured", [
    ("path", document(10, path(10)), ""),
    ("cycle", document(10, cycle(10)), ""),
    ("star", document(10, star(10, 10)), ""),
    ("complete", document(10, list(itertools.combinations(range(1, 11), 2))), ""),
    ("bipartite", document(10, [(a, b) for a in range(1, 6) for b in range(6, 11)]), ""),
    ("grid", document(100, [((r * 10 + c) + 1, (r * 10 + c) + 2)
                            for r in range(10) for c in range(9)] +
                             [((r * 10 + c) + 1, ((r + 1) * 10 + c) + 1)
                              for r in range(9) for c in range(10)]), ""),
])
diamonds = []
for k in range(1000):
    a = 2 * k + 1
    diamonds += [(a, a + 1), (a + 1, a + 2), (a, a + 2)]
suite.add_many("05_adversarial", [
    ("diamonds", document(2001, diamonds), ""),
    ("twin_cliques", document(100, [(a, b) for a in range(1, 51) for b in range(a + 1, 51)] +
                                        [(a, b) for a in range(51, 101) for b in range(a + 1, 101)] +
                                        [(50, 51)]), ""),
    ("ring_root", document(1000, cycle(1000)), ""),
    ("long_back_edge", document(1000, path(1000) + [(1, 500)]), ""),
])
suite.random_cases(lambda rng, count: document(
    (size := rng.randint(40, 60)),
    random_connected(size, rng.randint(size - 1, min(size * (size - 1) // 2, size + 40)), rng)),
    seeds=32, per_seed=1)


def connected_graphs(count):
    pairs = list(itertools.combinations(range(1, count + 1), 2))
    for mask in range(1 << len(pairs)):
        edges = [pair for index, pair in enumerate(pairs) if mask >> index & 1]
        if len(edges) < count - 1:
            continue
        parent = list(range(count + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            parent[find(a)] = find(b)
        if len({find(v) for v in range(1, count + 1)}) == 1:
            yield edges


suite.exhaustive_cases(lambda: ((f"g{index:03d}", document(4, edges))
                                for index, edges in enumerate(connected_graphs(4))))
suite.add("08_max_input", "dense_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "path", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("spaces", "  5   5  \n 1  2 \n2  3\n 1 3\n3   4\n4 5\n", ""),
    ("empty_lines", "5 5\n\n1 2\n2 3\n\n1 3\n3 4\n4 5\n", ""),
])
suite.add_many("11_state", [
    ("reversed", document(5, list(reversed([(1, 2), (2, 3), (1, 3), (3, 4), (4, 5)]))), ""),
    ("relabeled", document(5, [(6 - a, 6 - b) for a, b in [(1, 2), (2, 3), (1, 3), (3, 4), (4, 5)]]), ""),
])
suite.add("12_numeric", "star_max_answer", document(100000, star(100000)))
suite.add("13_long_run", "cycle", document(100000, cycle(100000)))
suite.add("14_extreme", "dense_block_chain", document(
    100000, filled(diamonds + [(2001, 2002)], 100000, 500000, generator)))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", SAMPLE.replace(" ", "\t"))
suite.add("15_envelope", "leading_zeros", "05 05\n01 02\n02 03\n01 03\n03 04\n04 05\n")
suite.add("16_recursion", "broom", document(100000, path(50001) + [(50001, v) for v in range(50002, 100001)]))
suite.add("17_memory", "dense_binary_tree", document(
    100000, filled([(v // 2, v) for v in range(2, 100001)], 100000, 500000, generator)))
suite.add("18_precision", "star_center", document(100000, star(100000, 50000)))
suite.add("19_collision", "mirrored_chords", document(
    100000, path(100000) + [(i, 100001 - i) for i in range(1, 50001)]))
suite.add_many("20_heuristic_trap", [
    ("equality", document(8, [(1, 2), (2, 3), (3, 1), (2, 4), (4, 5), (5, 2), (4, 6), (6, 7), (7, 8)]), ""),
    ("block_chain", document(9, [(1, 2), (2, 3), (1, 3), (3, 4), (4, 5), (3, 5), (5, 6), (6, 7), (5, 7), (7, 8), (8, 9), (7, 9)]), ""),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
