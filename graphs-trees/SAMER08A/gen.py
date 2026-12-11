#!/usr/bin/env python3
import heapq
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

SAMPLE = """7 9
0 6
0 1 1
0 2 1
0 3 2
0 4 3
1 5 2
2 6 4
3 6 2
4 6 4
5 6 1
4 6
0 2
0 1 1
1 2 1
1 3 1
3 2 1
2 0 3
3 0 2
6 8
0 1
0 1 1
0 2 2
0 3 3
2 5 3
3 4 2
4 1 1
5 1 1
3 0 1
0 0
"""
INFINITE = 10 ** 15


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position + 1 < len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        if n == 0 and m == 0:
            break
        s = int(tokens[position])
        d = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(m):
            edges.append((int(tokens[position]), int(tokens[position + 1]),
                          int(tokens[position + 2])))
            position += 3
        cases.append((n, s, d, edges))
    return cases


def dijkstra(n, adjacency, source):
    distance = [INFINITE] * n
    distance[source] = 0
    heap = [(0, source)]
    while heap:
        cost, node = heapq.heappop(heap)
        if cost != distance[node]:
            continue
        for other, weight in adjacency[node]:
            if cost + weight < distance[other]:
                distance[other] = cost + weight
                heapq.heappush(heap, (cost + weight, other))
    return distance


def oracle_one(n, s, d, edges):
    forward = [[] for _ in range(n)]
    backward = [[] for _ in range(n)]
    for u, v, w in edges:
        forward[u].append((v, w))
        backward[v].append((u, w))
    from_source = dijkstra(n, forward, s)
    to_target = dijkstra(n, backward, d)
    best = from_source[d]
    kept = [[] for _ in range(n)]
    for u, v, w in edges:
        if from_source[u] < INFINITE and to_target[v] < INFINITE \
                and from_source[u] + w + to_target[v] == best:
            continue
        kept[u].append((v, w))
    answer = dijkstra(n, kept, s)[d]
    return -1 if answer >= INFINITE else answer


def oracle(text):
    return "\n".join(str(oracle_one(*case)) for case in parse(text)) + "\n"


def brute_one(n, s, d, edges):
    adjacency = [[] for _ in range(n)]
    for index, (u, v, w) in enumerate(edges):
        adjacency[u].append((v, w, index))
    paths = []

    def walk(node, cost, visited, used):
        if node == d:
            paths.append((cost, tuple(used)))
            return
        for other, weight, index in adjacency[node]:
            if other in visited:
                continue
            visited.add(other)
            used.append(index)
            walk(other, cost + weight, visited, used)
            used.pop()
            visited.remove(other)

    walk(s, 0, {s}, [])
    if not paths:
        return -1
    best = min(cost for cost, _ in paths)
    forbidden = set()
    for cost, used in paths:
        if cost == best:
            forbidden.update(used)
    candidates = [cost for cost, used in paths
                  if not any(index in forbidden for index in used)]
    return min(candidates) if candidates else -1


assert oracle(SAMPLE) == "5\n-1\n6\n"

for trial in range(150):
    generator = random.Random(900 + trial)
    n = generator.randint(2, 6)
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    generator.shuffle(pairs)
    edges = [(u, v, generator.randint(1, 5)) for u, v in pairs[:generator.randint(0, len(pairs))]]
    s, d = generator.sample(range(n), 2)
    assert oracle_one(n, s, d, edges) == brute_one(n, s, d, edges), (n, s, d, edges)


def document(cases, terminator=True):
    text = ""
    for n, s, d, edges in cases:
        text += f"{n} {len(edges)}\n{s} {d}\n"
        text += "".join(f"{u} {v} {w}\n" for u, v, w in edges)
    return text + ("0 0\n" if terminator else "")


def random_case(generator, limit):
    n = generator.randint(2, limit)
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    generator.shuffle(pairs)
    m = generator.randint(1, min(len(pairs), limit * 2))
    edges = [(u, v, generator.randint(1, 1000)) for u, v in pairs[:m]]
    s, d = generator.sample(range(n), 2)
    return n, s, d, edges


def dense_case(generator, weight=None):
    n = 500
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    generator.shuffle(pairs)
    edges = [(u, v, weight if weight is not None else generator.randint(1, 1000))
             for u, v in pairs[:10000]]
    return n, 0, n - 1, edges


generator = random.Random(20261211)
MAX_CASES = [dense_case(generator) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

CHAIN = [(index, index + 1, 1000) for index in range(499)]
MAX_OUTPUT = document([(500, 0, 499, CHAIN + [(0, 499, 1000)]) for _ in range(160)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SAMER08A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(2, 0, 1, [(0, 1, 5)])]),
    document([(2, 1, 0, [(0, 1, 5)])]),
    document([(3, 0, 2, [(0, 1, 1), (1, 2, 1)])]),
    document([(3, 0, 2, [(0, 1, 1), (1, 2, 1), (0, 2, 5)])]),
    document([(3, 0, 2, [(0, 1, 1), (0, 2, 2), (1, 2, 1)])]),
])

suite.add_many("03_boundary", [
    document([(2, 0, 1, [(0, 1, 1)])]),
    document([(2, 0, 1, [(0, 1, 1000)])]),
    document([(2, 1, 0, [(0, 1, 1000)])]),
    document([(500, 0, 499, [(0, 499, 1)])]),
    document([(500, 499, 0, [(0, 499, 1)])]),
    document([(500, 0, 499, [(index, index + 1, 1) for index in range(499)]
               + [(0, 499, 500)])]),
])

suite.add_many("04_structured", [
    document([(500, 0, 499, [(index, index + 1, index % 7 + 1) for index in range(499)])]),
    document([(500, 499, 0, [(index + 1, index, index % 7 + 1) for index in range(499)])]),
    document([(500, 0, 499, [(index, index + 1, 5) for index in range(499)]
               + [(index, index + 2, 10) for index in range(498)])]),
    document([(500, 0, 499, [(row * 25 + column, row * 25 + column + 1, 1)
                             for row in range(20) for column in range(24)]
               + [(row * 25 + column, (row + 1) * 25 + column, 1)
                  for row in range(19) for column in range(25)])]),
    document([(500, 0, 499, [(index, index + 1, 1 if index % 2 else 1000)
                             for index in range(499)])]),
    document([(2, 0, 1, [(0, 1, 5), (1, 0, 5)])]),
])

suite.add_many("05_adversarial", [
    document([(4, 0, 3, [(0, 1, 1), (1, 2, 1), (2, 3, 1)])]),
    document([(6, 0, 5, [(0, 1, 1), (1, 2, 1), (2, 5, 1), (1, 3, 1), (3, 5, 1),
                         (0, 4, 3), (4, 5, 3)])]),
    document([(4, 0, 3, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 2, 1), (1, 3, 1)])]),
    document([(5, 0, 4, [(0, 1, 1), (1, 4, 1), (0, 2, 1), (2, 4, 1), (0, 3, 2),
                         (3, 4, 2)])]),
    document([(8, 0, 7, [(index, index + 1, 1) for index in range(7)]
               + [(index, 7, 7 - index) for index in range(7)])]),
])


def random_block(rng, count):
    return document([random_case(rng, 25) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)]
    cases = []
    for mask in range(64):
        edges = [(u, v, 1) for index, (u, v) in enumerate(pairs) if mask >> index & 1]
        cases.append((3, 0, 2, edges))
    for index in range(0, 64, 8):
        yield f"f{index:03d}", document(cases[index:index + 8])
    reversed_cases = [(n, d, s, edges) for n, s, d, edges in cases]
    for index in range(0, 64, 8):
        yield f"r{index:03d}", document(reversed_cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_dense_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7   9 \n 0  6 \n 0  1  1 \n 0  2  1 \n 0  3  2 \n 0  4  3 \n 1  5  2 \n"
    " 2  6  4 \n 3  6  2 \n 4  6  4 \n 5  6  1 \n 0 0 \n",
    document([(4, 0, 3, [(0, 1, 2), (1, 3, 2), (0, 2, 4), (2, 3, 4)])]).replace("\n", "\n\n"),
    "6 8\n0 1\n0 1 1\n0 2 2\n0 3 3\n2 5 3\n3 4 2\n4 1 1\n5 1 1\n3 0 1\n0 0\n",
])
suite.add_many("11_state", [
    document([(4, 0, 3, [(0, 1, 1), (1, 3, 1), (0, 2, 5), (2, 3, 5)])] * 2),
    document([(4, 0, 3, [(0, 1, 1), (1, 3, 1), (0, 2, 5), (2, 3, 5)]),
              (4, 3, 0, [(0, 1, 1), (1, 3, 1), (0, 2, 5), (2, 3, 5)])]),
    document([(4, 0, 3, [(0, 1, 1), (1, 3, 1), (0, 2, 5), (2, 3, 5)])] * 20),
    document([(3, 0, 2, [(0, 1, 1), (1, 2, 1)]),
              (3, 0, 2, [(0, 1, 1), (1, 2, 1), (0, 2, 5)])]),
])
suite.add_many("12_numeric", [
    document([(500, 0, 499, CHAIN + [(0, 499, 1000)])]),
    document([(3, 0, 2, [(0, 1, 1000), (1, 2, 1000), (0, 2, 1999)])]),
    document([(3, 0, 2, [(0, 1, 999), (1, 2, 999), (0, 2, 1997)])]),
])
suite.add("13_long_run", "ten_dense_cases",
          document([dense_case(random.Random(99)) for _ in range(10)]))
suite.add("14_extreme", "dense_max_weights",
          document([dense_case(random.Random(7), weight=1000)]))
suite.add_many("15_envelope", [
    "2\t1\n0\t1\n0\t1\t7\t\n0\t0\n",
    "2 1\r\n0 1\r\n0 1 7\r\n0 0\r\n",
    "0002 0001\n0000 0001\n0000 0001 0007\n0000 0000\n",
])
suite.add("15_envelope", "no_final_newline", "2 1\n0 1\n0 1 7\n0 0", raw=True)
suite.add("16_recursion", "deep_chain",
          document([(500, 0, 499, [(index, index + 1, 1) for index in range(499)])]))
suite.add("17_memory", "dense_allocation",
          document([dense_case(random.Random(11))]))
suite.add_many("18_precision", [
    document([(500, 0, 499, [(index, index + 1, 999) for index in range(499)]
               + [(0, 499, 999)])]),
    document([(3, 0, 2, [(0, 1, 998), (1, 2, 998), (0, 2, 1995)])]),
])
suite.add("19_collision", "clustered_star",
          document([(500, 0, 499, [(0, index, index % 3 + 1) for index in range(1, 500)]
                     + [(index, 499, 1) for index in range(1, 500)])]))
suite.add("20_heuristic_trap", "shared_shortest_prefix",
          document([(6, 0, 5, [(0, 1, 1), (1, 2, 1), (2, 5, 1), (1, 3, 1), (3, 5, 1),
                               (0, 4, 4), (4, 5, 4)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
