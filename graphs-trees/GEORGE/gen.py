#!/usr/bin/env python3
import heapq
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

SAMPLE1 = (
    "6 5\n"
    "1 6 20 4\n"
    "5 3 2 4\n"
    "1 2 2\n"
    "2 3 8\n"
    "2 4 3\n"
    "3 6 10\n"
    "3 5 15\n"
)

SAMPLE2 = (
    "8 9\n"
    "1 5 5 5\n"
    "1 2 3 4 5\n"
    "1 2 8\n"
    "2 7 4\n"
    "2 3 10\n"
    "6 7 40\n"
    "3 6 5\n"
    "6 8 3\n"
    "4 8 4\n"
    "4 5 5\n"
    "3 4 23\n"
)


def parse(text):
    data = text.split()
    pos = 0
    n = int(data[pos])
    m = int(data[pos + 1])
    pos += 2
    a = int(data[pos])
    b = int(data[pos + 1])
    k = int(data[pos + 2])
    g = int(data[pos + 3])
    pos += 4
    route = [int(value) for value in data[pos:pos + g]]
    pos += g
    edges = []
    for _ in range(m):
        u = int(data[pos])
        v = int(data[pos + 1])
        length = int(data[pos + 2])
        pos += 3
        edges.append((u, v, length))
    return n, a, b, k, route, edges


def schedule(route, edges):
    length_of = {}
    for u, v, length in edges:
        length_of.setdefault((min(u, v), max(u, v)), length)
    block_start = {}
    clock = 0
    for u, v in zip(route, route[1:]):
        key = (min(u, v), max(u, v))
        block_start[key] = clock
        clock += length_of.get(key, 0)
    return block_start


def adjacency(n, edges, block_start):
    adj = [[] for _ in range(n + 1)]
    for u, v, length in edges:
        start = block_start.get((min(u, v), max(u, v)), -1)
        adj[u].append((v, length, start))
        adj[v].append((u, length, start))
    return adj


def oracle(text):
    n, a, b, k, route, edges = parse(text)
    adj = adjacency(n, edges, schedule(route, edges))
    inf = float("inf")
    dist = [inf] * (n + 1)
    dist[a] = k
    pending = [(k, a)]
    while pending:
        time, u = heapq.heappop(pending)
        if time != dist[u]:
            continue
        for v, length, start in adj[u]:
            entry = time
            if start >= 0 and start <= entry < start + length:
                entry = start + length
            arrival = entry + length
            if arrival < dist[v]:
                dist[v] = arrival
                heapq.heappush(pending, (arrival, v))
    return f"{int(dist[b] - k)}\n"


def brute(text):
    n, a, b, k, route, edges = parse(text)
    adj = adjacency(n, edges, schedule(route, edges))
    best = [None]

    def walk(node, time, visited):
        if node == b:
            if best[0] is None or time < best[0]:
                best[0] = time
            return
        for v, length, start in adj[node]:
            if v in visited:
                continue
            entry = time
            if start >= 0 and start <= entry < start + length:
                entry = start + length
            visited.add(v)
            walk(v, entry + length, visited)
            visited.discard(v)

    walk(a, k, {a})
    return int(best[0] - k)


def document(n, a, b, k, route, edges):
    lines = [f"{n} {len(edges)}", f"{a} {b} {k} {len(route)}", " ".join(map(str, route))]
    lines.extend(f"{u} {v} {length}" for u, v, length in edges)
    return "\n".join(lines) + "\n"


def random_document(rng, count=1):
    n = rng.randint(2, 28)
    edges = []
    for v in range(2, n + 1):
        edges.append((rng.randint(1, v - 1), v, rng.randint(1, 25)))
    target = rng.randint(len(edges), len(edges) + 10)
    while len(edges) < target:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u != v:
            edges.append((u, v, rng.randint(1, 25)))
    used = set()
    route = [rng.randint(1, n)]
    for _ in range(rng.randint(0, 7)):
        options = [(index, edge) for index, edge in enumerate(edges)
                   if index not in used and route[-1] in edge[:2]]
        if not options:
            break
        index, (x, y, _) = options[rng.randrange(len(options))]
        used.add(index)
        route.append(y if x == route[-1] else x)
    return document(n, rng.randint(1, n), rng.randint(1, n),
                    rng.randint(0, 1000), route, edges)


assert oracle(SAMPLE1) == "21\n"
assert oracle(SAMPLE2) == "40\n"

for trial in range(300):
    generator = random.Random(9100 + trial)
    text = random_document(generator)
    assert oracle(text) == f"{brute(text)}\n", text

generator = random.Random(20261211)
MAX_N = 1000
max_edges = [(index, index + 1, generator.randint(1, 1000)) for index in range(1, MAX_N)]
while len(max_edges) < 10000:
    u = generator.randint(1, MAX_N)
    v = generator.randint(1, MAX_N)
    if u != v:
        max_edges.append((u, v, generator.randint(1, 1000)))
MAX_INPUT = document(MAX_N, 1, MAX_N, 1000, list(range(1, MAX_N + 1)), max_edges)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

long_chain = [(index, index + 1, 1000) for index in range(1, MAX_N)]
MAX_OUTPUT = document(MAX_N, 1, MAX_N, 0, list(range(MAX_N, 0, -1)), long_chain)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GEORGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.add("01_sample", "sample1", SAMPLE1)
suite.add("01_sample", "sample2", SAMPLE2)

suite.add_many("02_tiny", [
    document(2, 1, 2, 0, [], [(1, 2, 1), (1, 2, 1)]),
    document(2, 1, 2, 0, [1], [(1, 2, 5), (1, 2, 5)]),
    document(2, 1, 1, 0, [], [(1, 2, 1), (2, 1, 2)]),
    document(2, 2, 1, 1000, [2, 1], [(1, 2, 1), (1, 2, 2)]),
    document(3, 2, 2, 7, [1, 2], [(1, 2, 3), (2, 3, 4)]),
])

suite.add_many("03_boundary", [
    document(2, 1, 2, 0, [], [(1, 2, 1), (1, 2, 1000)]),
    document(2, 1, 2, 1000, [], [(1, 2, 1), (1, 2, 1000)]),
    document(2, 1, 2, 0, [1, 2], [(1, 2, 1), (1, 2, 2)]),
    document(3, 1, 3, 0, [1], [(1, 2, 1), (2, 3, 1)]),
    document(3, 1, 3, 0, [3, 2, 1], [(1, 2, 1), (2, 3, 1)]),
    document(4, 2, 2, 1000, [4, 3, 2, 1], [(1, 2, 1), (2, 3, 1), (3, 4, 1)]),
])

path6 = [(index, index + 1, index) for index in range(1, 6)]
suite.add_many("04_structured", [
    document(6, 1, 6, 0, list(range(1, 7)), path6),
    document(6, 6, 1, 0, list(range(6, 0, -1)), path6),
    document(6, 1, 6, 3, [1, 2, 3], [(index, index + 1, 7) for index in range(1, 6)]),
    document(6, 1, 6, 3, [1, 2, 3], [(index, index + 1, 1 if index % 2 else 9) for index in range(1, 6)]),
    document(3, 1, 3, 2, [1, 2, 3], [(1, 2, 4), (1, 2, 4), (2, 3, 4), (2, 3, 4), (1, 3, 4)]),
])

suite.add_many("05_adversarial", [
    document(3, 1, 2, 600, [3, 1, 2], [(1, 2, 1000), (3, 1, 500), (3, 2, 500)]),
    document(4, 1, 4, 0, [4, 3, 2, 1], [(1, 2, 2), (2, 3, 2), (3, 4, 2), (1, 4, 100)]),
    document(5, 1, 5, 500, [5, 4, 3, 2, 1], [(index, index + 1, 100) for index in range(1, 5)] + [(1, 5, 399)]),
])

suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    edges = [(1, 2, 2), (2, 3, 3), (1, 3, 10)]
    index = 0
    for a, b, k, route in itertools.product([1, 2], [3, 1], [0, 3], [[], [1], [1, 2], [2, 1, 3]]):
        index += 1
        yield f"e{index:03d}", document(3, a, b, k, route, edges)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "ten_thousand_streets", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

crlf = SAMPLE1.replace("\n", "\r\n")
tabs = SAMPLE2.replace(" ", "\t")
spaced = "  6   5 \n1 6 20 4\n5 3 2 4\n1 2 2\n2 3 8\n2 4 3\n3 6 10\n3 5 15\n"
blank = SAMPLE1.replace("\n", "\n\n", 2)
suite.add_many("10_format", [spaced, crlf, tabs, blank])

suite.add_many("11_state", [
    document(2, 1, 2, 0, [1, 2], [(1, 2, 7)] * 50),
    document(3, 1, 3, 4, [1, 2, 3, 1], [(1, 2, 3), (2, 3, 3), (3, 1, 3)]),
    document(6, 1, 6, 2, [1, 2, 3], [(1, 2, 5), (2, 3, 5), (4, 5, 5), (5, 6, 5), (3, 4, 5), (1, 4, 5)]),
])

suite.add_many("12_numeric", [
    document(2, 1, 2, 1000, [1, 2], [(1, 2, 1000), (1, 2, 1000)]),
    document(3, 1, 3, 1000, [3, 2, 1], [(1, 2, 1000), (2, 3, 1000), (1, 3, 1)]),
    document(4, 1, 4, 999, [4, 3, 2, 1], [(index, index + 1, 1000) for index in range(1, 4)]),
])

suite.add("13_long_run", "thousand_streets", document(MAX_N, 1, MAX_N, 0, list(range(1, MAX_N + 1)), long_chain))

extreme_edges = [(index, index + 1, 1000) for index in range(1, MAX_N)]
extreme_generator = random.Random(20261212)
while len(extreme_edges) < 10000:
    u = extreme_generator.randint(1, MAX_N)
    v = extreme_generator.randint(1, MAX_N)
    if u != v:
        extreme_edges.append((u, v, extreme_generator.randint(1, 1000)))
suite.add("14_extreme", "all_maxima", document(MAX_N, 1, MAX_N, 1000, list(range(MAX_N, 0, -1)), extreme_edges))

suite.add("15_envelope", "no_final_newline", SAMPLE1.rstrip("\n"), raw=True)
suite.add("15_envelope", "leading_zeros", "006 005\n01 06 020 04\n05 03 02 04\n01 02 002\n02 03 08\n02 04 03\n03 06 10\n03 05 15\n")
suite.add("15_envelope", "trailing_spaces", "6 5   \n1 6 20 4   \n5 3 2 4   \n1 2 2   \n2 3 8   \n2 4 3   \n3 6 10   \n3 5 15   \n")

suite.skip("16_recursion", "the search is an iterative priority queue over at most 1000 intersections")
suite.skip("17_memory", "the largest allocation is one adjacency list of at most 10000 streets")
suite.skip("18_precision", "every time is an integer below two million, exact in 64-bit arithmetic")
suite.skip("19_collision", "no input-derived hashing is used, street keys are intersection pairs")
suite.add("20_heuristic_trap", "cheapest_edge_first", document(4, 1, 4, 1000, [3, 1, 2],
                                                                    [(1, 2, 1), (2, 4, 5000), (3, 1, 1000), (3, 4, 10)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
