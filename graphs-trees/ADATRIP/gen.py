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

SAMPLE = """10 10 10
1 1 1
1 2 1
1 2 3
3 1 1
5 4 10
8 5 10
5 6 5
6 7 3
6 9 3
9 7 4
0
1
2
3
4
5
6
7
8
9
"""

SAMPLE_OUTPUT = """0 1
1 2
2 1
2 1
20 1
10 2
15 2
18 2
20 1
18 2
"""


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    m = int(tokens[position + 1])
    q = int(tokens[position + 2])
    position += 3
    adjacency = [[] for _ in range(n)]
    for _ in range(m):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        length = int(tokens[position + 2])
        position += 3
        adjacency[a].append((b, length))
        adjacency[b].append((a, length))
    answers = []
    cache = {}
    for _ in range(q):
        source = int(tokens[position])
        position += 1
        answer = cache.get(source)
        if answer is None:
            distance = [-1] * n
            distance[source] = 0
            heap = [(0, source)]
            while heap:
                current, node = heapq.heappop(heap)
                if current != distance[node]:
                    continue
                for other, length in adjacency[node]:
                    candidate = current + length
                    if distance[other] < 0 or candidate < distance[other]:
                        distance[other] = candidate
                        heapq.heappush(heap, (candidate, other))
            best = 0
            count = 0
            for value in distance:
                if value < 0:
                    continue
                if value > best:
                    best = value
                    count = 1
                elif value == best:
                    count += 1
            answer = f"{best} {count}"
            cache[source] = answer
        answers.append(answer)
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    n = tokens[position]
    m = tokens[position + 1]
    q = tokens[position + 2]
    position += 3
    edges = []
    for _ in range(m):
        edges.append((tokens[position], tokens[position + 1], tokens[position + 2]))
        position += 3
    answers = []
    for _ in range(q):
        source = tokens[position]
        position += 1
        distance = [None] * n
        distance[source] = 0
        for _ in range(n - 1):
            changed = False
            for a, b, length in edges:
                if distance[a] is not None and (distance[b] is None or distance[a] + length < distance[b]):
                    distance[b] = distance[a] + length
                    changed = True
                if distance[b] is not None and (distance[a] is None or distance[b] + length < distance[a]):
                    distance[a] = distance[b] + length
                    changed = True
            if not changed:
                break
        reachable = [value for value in distance if value is not None]
        best = max(reachable)
        answers.append(f"{best} {reachable.count(best)}")
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


def document(n, edges, queries):
    parts = [f"{n} {len(edges)} {len(queries)}"]
    parts.extend(f"{a} {b} {length}" for a, b, length in edges)
    parts.extend(str(query) for query in queries)
    return "\n".join(parts) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT
assert brute(SAMPLE) == SAMPLE_OUTPUT

check_rng = random.Random(20261213)
for _ in range(150):
    n = check_rng.randint(1, 7)
    m = check_rng.randint(0, 12)
    q = check_rng.randint(0, 6)
    edges = [(check_rng.randrange(n), check_rng.randrange(n), check_rng.randint(0, 10))
             for _ in range(m)]
    queries = [check_rng.randrange(n) for _ in range(q)]
    text = document(n, edges, queries)
    assert oracle(text) == brute(text), text

MAX_N = 500000
MAX_M = 1000000
max_rng = random.Random(20261214)
max_edges = [(index, index + 1, max_rng.randint(0, 10)) for index in range(MAX_N - 1)]
while len(max_edges) < MAX_M:
    first = max_rng.randrange(MAX_N)
    second = max_rng.randrange(MAX_N)
    max_edges.append((first, second, max_rng.randint(0, 10)))
max_queries = [0, 1, 2, 3, 4, 5, 6, 7, 8, MAX_N - 1]
MAX_INPUT = document(MAX_N, max_edges, max_queries)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
del max_edges

OUTPUT_N = 8
OUTPUT_EDGES = [(0, 1, 10), (1, 2, 0), (2, 3, 7), (3, 4, 0), (4, 5, 5),
                (5, 6, 2), (6, 7, 0), (7, 0, 1), (0, 4, 3), (2, 6, 4)]
OUTPUT_QUERIES = [index % OUTPUT_N for index in range(1000000)]
MAX_OUTPUT = document(OUTPUT_N, OUTPUT_EDGES, OUTPUT_QUERIES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
del OUTPUT_QUERIES

suite = Suite("ADATRIP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(1, [], [0]),
    document(1, [(0, 0, 5)], [0]),
    document(2, [], [0, 1]),
    document(2, [(0, 1, 0)], [0, 1]),
    document(2, [(0, 1, 10)], [0, 1]),
    document(3, [(0, 1, 1), (1, 2, 2), (0, 2, 3)], [0, 1, 2]),
    document(2, [(0, 1, 5), (0, 1, 3)], [0, 1]),
    document(3, [(0, 1, 5), (1, 2, 5)], []),
    document(5, [], [0, 1, 2, 3, 4]),
])

suite.add_many("03_boundary", [
    document(500000, [], [0, 499999]),
    document(2, [(0, 1, 10)] * 500 + [(0, 1, 0)], [0, 1]),
    document(1, [(0, 0, 10)] * 1000, [0]),
    document(2, [(0, 1, 10)], [1, 0, 1]),
    document(3, [(0, 1, 0), (1, 2, 0), (2, 0, 0)], [2, 1, 0]),
])

suite.add_many("04_structured", [
    document(1000, [(index, index + 1, index % 11) for index in range(999)], [0, 999, 500]),
    document(1000, [(index + 1, index, 10 - index % 11) for index in range(999)], [999, 0, 500]),
    document(1000, [(0, index, index % 11) for index in range(1, 1000)], [0, 999, 1]),
    document(40, [(a, b, 7) for a in range(40) for b in range(a + 1, 40)], [0, 20, 39]),
    document(1000, [(index, (index + 1) % 1000, index % 11) for index in range(1000)], [0, 500, 999]),
    document(1000, [(index, index + 1, 0) for index in range(999)], [0, 500, 999]),
    document(1000, [(index, index + 1, 10 if index % 2 else 0) for index in range(999)], [0, 999, 250]),
    document(1000, [(index, index + 1, index % 11) for index in range(499)]
             + [(index + 500, index + 501, index % 11) for index in range(499)], [0, 500, 999]),
])

suite.add_many("05_adversarial", [
    document(3, [(0, 1, 0), (1, 2, 0), (2, 0, 0)], [0, 1, 2]),
    document(2, [(0, 1, index % 11) for index in range(500)] + [(0, 1, 1)], [0, 1]),
    document(100, [(index, index + 1, 10 - index % 10) for index in range(99)], [0, 99]),
    document(1000, [(index, index + 1, 0) for index in range(999)] + [(999, 0, 10)], [0, 999, 500]),
    document(50, [(index % 50, (index * 7 + 1) % 50, index % 11) for index in range(100)], [7] * 100),
    document(101, [(index, index + 1, 10) for index in range(100)] + [(0, 100, 0)], [100, 0]),
])


def random_block(rng, per_seed):
    n = rng.randint(1, 40)
    m = rng.randint(0, per_seed * 2)
    q = rng.randint(1, 6)
    edges = []
    for _ in range(m):
        a = rng.randrange(n)
        b = rng.randrange(n)
        edges.append((a, b, rng.randint(0, 10)))
    queries = [rng.randrange(n) for _ in range(q)]
    return document(n, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_cases():
    for n in (2, 3):
        for a in range(n):
            for b in range(a, n):
                for length in (0, 1, 10):
                    yield (f"n{n}_{a}{b}_{length}",
                           document(n, [(a, b, length)], list(range(n)) + [0]))
    for first in (0, 1, 10):
        for second in (0, 1, 10):
            yield (f"pair_{first}_{second}",
                   document(2, [(0, 1, first), (0, 1, second)], [0, 1]))
    yield "triangle_zero", document(3, [(0, 1, 0), (1, 2, 0), (0, 2, 0)], [0, 1, 2])
    yield "triangle_heavy", document(3, [(0, 1, 10), (1, 2, 10), (0, 2, 1)], [0, 1, 2])


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "full_graph", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 0 1 \n 0 \n",
    "2 1 2\r\n0 1 5\r\n0\r\n1\r\n",
    "2\t1\t2\n0\t1\t5\n0\n1\n",
    "\n2 1 1\n\n0 1 5\n\n0\n\n",
])
suite.add("10_format", "no_final_newline", "2 1 1\n0 1 5\n1", raw=True)

suite.add_many("11_state", [
    document(5, [(index, index + 1, index % 11) for index in range(4)], [0, 0, 0, 1, 1, 0, 2]),
    document(5, [(index, index + 1, index % 11) for index in range(4)], [4, 4, 3, 3, 4]),
    document(10, [(index, (index + 1) % 10, index % 11) for index in range(10)], list(range(10)) * 2),
    document(5, [(index, index + 1, index % 11) for index in range(4)], [4, 4, 4, 4]),
    document(5, [(index, index + 1, index % 11) for index in range(4)], [0, 4, 0, 4, 0]),
])

suite.add_many("12_numeric", [
    document(500000, [(index, index + 1, 10) for index in range(499999)], [0, 499999]),
    document(200000, [(index, index + 1, 0) for index in range(199999)], [0, 100000]),
    document(1000, [(index, index + 1, 10 if index % 2 else 0) for index in range(999)], [0, 999]),
])

suite.add("13_long_run", "long_chain_many_queries",
           document(200000, [(index, index + 1, index % 11) for index in range(199999)],
                    [0, 100000, 199999, 50000, 150000] * 10))

extreme_rng = random.Random(20261215)
extreme_edges = [(index, index + 1, extreme_rng.randint(0, 10)) for index in range(999)]
while len(extreme_edges) < 2000:
    first = extreme_rng.randrange(1000)
    second = extreme_rng.randrange(1000)
    extreme_edges.append((first, second, extreme_rng.randint(0, 10)))
extreme_queries = [extreme_rng.randrange(1000) for _ in range(5000)]
suite.add("14_extreme", "combined", document(1000, extreme_edges, extreme_queries))

suite.add_many("15_envelope", [
    "3 1 1\n0 2 7\n2", 
    "3\t1\t1\n0\t2\t7\n2\n",
    "3 1 1\r\n0 2 7\r\n1\r\n",
    "003 001 001\n000 002 007\n000\n",
    "\n3 1 1\n\n0 2 7\n\n2\n\n",
])

suite.add_many("20_heuristic_trap", [
    document(4, [(0, 1, 10), (1, 2, 10), (2, 3, 10), (0, 3, 1)], [0, 3]),
    document(3, [(0, 1, 10), (1, 2, 10), (0, 2, 1)], [0, 2]),
    document(5, [(0, 1, 9), (1, 2, 9), (2, 3, 9), (3, 4, 9), (0, 4, 1), (1, 3, 2)], [0, 4]),
    document(4, [(0, 1, 0), (1, 2, 10), (0, 2, 5), (2, 3, 0)], [0, 3]),
])

suite.skip("16_recursion", "Both the solution and the oracle run an iterative Dijkstra, so no recursion depth exists.")
suite.skip("17_memory", "The statement allows 1536 MB while the solution allocates about 40 MB for the maximum graph.")
suite.skip("18_precision", "All distances are exact integers below 5000000, so no rounding or precision boundary exists.")
suite.skip("19_collision", "No hashing is used: query answers are cached in direct-indexed arrays and buckets are indexed by distance.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
