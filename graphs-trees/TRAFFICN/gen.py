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

SAMPLE = "1\n4 5 3 1 4\n1 2 13\n2 3 19\n3 1 25\n3 4 17\n4 1 18\n1 3 23\n2 3 5\n2 4 25\n"
INFINITE = 10 ** 15


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n, m, k, s, t = (int(tokens[position + offset]) for offset in range(5))
        position += 5
        edges = []
        for _ in range(m):
            edges.append((int(tokens[position]), int(tokens[position + 1]),
                          int(tokens[position + 2])))
            position += 3
        proposals = []
        for _ in range(k):
            proposals.append((int(tokens[position]), int(tokens[position + 1]),
                              int(tokens[position + 2])))
            position += 3
        cases.append((n, edges, proposals, s, t))
    return cases


def dijkstra(n, edges, source):
    adjacency = [[] for _ in range(n + 1)]
    for a, b, w in edges:
        adjacency[a].append((b, w))
    distance = [INFINITE] * (n + 1)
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


def oracle_one(n, edges, proposals, s, t):
    forward = dijkstra(n, edges, s)
    backward = dijkstra(n, [(b, a, w) for a, b, w in edges], t)
    answer = forward[t]
    for u, v, q in proposals:
        if forward[u] < INFINITE and backward[v] < INFINITE:
            answer = min(answer, forward[u] + q + backward[v])
        if forward[v] < INFINITE and backward[u] < INFINITE:
            answer = min(answer, forward[v] + q + backward[u])
    return -1 if answer >= INFINITE else answer


def brute_one(n, edges, proposals, s, t):
    answer = dijkstra(n, edges, s)[t]
    for u, v, q in proposals:
        extended = edges + [(u, v, q), (v, u, q)]
        answer = min(answer, dijkstra(n, extended, s)[t])
    return -1 if answer >= INFINITE else answer


def oracle(text):
    return "\n".join(str(oracle_one(*case)) for case in parse(text)) + "\n"


assert oracle(SAMPLE) == "35\n"

for trial in range(120):
    generator = random.Random(1400 + trial)
    n = generator.randint(2, 7)
    edges = [(generator.randint(1, n), generator.randint(1, n), generator.randint(1, 10))
             for _ in range(generator.randint(0, 10))]
    proposals = [(generator.randint(1, n), generator.randint(1, n), generator.randint(1, 10))
                 for _ in range(generator.randint(1, 4))]
    s, t = generator.sample(range(1, n + 1), 2)
    assert oracle_one(n, edges, proposals, s, t) == brute_one(n, edges, proposals, s, t), \
        (n, edges, proposals, s, t)


def document(cases):
    text = f"{len(cases)}\n"
    for n, edges, proposals, s, t in cases:
        text += f"{n} {len(edges)} {len(proposals)} {s} {t}\n"
        text += "".join(f"{a} {b} {w}\n" for a, b, w in edges)
        text += "".join(f"{a} {b} {w}\n" for a, b, w in proposals)
    return text


def random_case(generator, limit):
    n = generator.randint(2, limit)
    edges = [(generator.randint(1, n), generator.randint(1, n), generator.randint(1, 1000))
             for _ in range(generator.randint(0, limit * 2))]
    proposals = [(generator.randint(1, n), generator.randint(1, n), generator.randint(1, 1000))
                 for _ in range(generator.randint(1, 5))]
    s, t = generator.sample(range(1, n + 1), 2)
    return n, edges, proposals, s, t


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 10000) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2, [(1, 2, 6)], [(1, 2, 4)], 1, 2)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRAFFICN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, [(1, 2, 5)], [(1, 2, 3)], 1, 2)]),
    document([(2, [], [(1, 2, 7)], 1, 2)]),
    document([(2, [], [(1, 2, 7)], 2, 1)]),
    document([(3, [(1, 2, 1), (2, 3, 1)], [(1, 3, 1)], 1, 3)]),
    document([(3, [(1, 3, 4), (3, 2, 1)], [(2, 1, 1)], 1, 2)]),
])
suite.add_many("03_boundary", [
    document([(10000, [(index, index + 1, 1) for index in range(1, 10000)],
               [(1, 10000, 1)], 1, 10000)]),
    document([(10000, [], [(index, index + 1, 1) for index in range(1, 10000)],
               1, 10000)]),
    document([(2, [(1, 2, 1000)], [(1, 2, 1)], 1, 2)]),
])
suite.add_many("04_structured", [
    document([(5, [(index, index + 1, index) for index in range(1, 5)],
               [(1, 5, 100)], 1, 5)]),
    document([(5, [(index + 1, index, index) for index in range(1, 5)],
               [(1, 5, 100)], 5, 1)]),
    document([(6, [(1, index, index) for index in range(2, 7)],
               [(index, 1, 1) for index in range(2, 7)], 1, 6)]),
])
suite.add_many("05_adversarial", [
    document([(3, [(1, 2, 10), (2, 3, 10)], [(1, 3, 100)], 1, 3)]),
    document([(3, [(1, 2, 10), (2, 3, 10)], [(1, 3, 1)], 3, 1)]),
    document([(4, [(1, 2, 1)], [(3, 4, 1)], 1, 4)]),
])


def random_block(rng, count):
    return document([random_case(rng, 20)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for baseline in ([], [(1, 2, 5)], [(2, 1, 5)]):
        for proposal in ([(1, 2, 3)], [(1, 2, 9)], [(2, 1, 3)]):
            cases.append((2, baseline, proposal, 1, 2))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "small_graph", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1  1  1  2 \n 1  2  5 \n 1  2  3 \n",
    "1\r\n2 1 1 1 2\r\n1 2 5\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([(2, [(1, 2, 5)], [(1, 2, 3)], 1, 2), (2, [(1, 2, 5)], [(1, 2, 3)], 1, 2)]),
    document([(2, [(1, 2, 5)], [(1, 2, 3)], 2, 1)]),
])
suite.add("12_numeric", "maximum_lengths",
          document([(2, [(1, 2, 1000)] * 100, [(1, 2, 1000)], 1, 2)]))
suite.add("13_long_run", "many_edges",
          document([(1000, [(index % 1000 + 1, (index * 7) % 1000 + 1, 1) for index in range(2000)],
                    [(1, 1000, 1)], 1, 1000)]))
suite.add("14_extreme", "combined_maxima",
          document([(10000, [(index, index + 1, 1000) for index in range(1, 10000)],
                    [(1, 10000, 1000)], 1, 10000)]))
suite.add("15_envelope", "tabs", "1\t2\t0\t1\t1\t2\n1\t2\t7\n")
suite.add("15_envelope", "no_final_newline", "1\n2 0 1 1 2\n1 2 7", raw=True)
suite.skip("16_recursion", "Dijkstra uses an explicit heap")
suite.skip("17_memory", "adjacency of a hundred thousand roads")
suite.skip("18_precision", "path lengths stay below 10^8 in 64-bit integers")
suite.skip("19_collision", "nodes are indexed directly")
suite.skip("20_heuristic_trap", "both directions of every proposal are tried, so no heuristic is needed")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
