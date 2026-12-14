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

INF = float("inf")
MAX_N = 150
MAX_Q = 6000
SAMPLE = "1\n4\n2 -1 3\n1 7\n10\n2\n2 1\n3\n0 3 4\n1 3 4\n2 3 4\n"


def solve(text):
    tokens = text.split()
    position = 0

    def next_int():
        nonlocal position
        value = int(tokens[position])
        position += 1
        return value

    test_count = next_int()
    lines = []
    for test in range(1, test_count + 1):
        node_count = next_int()
        distance = [[INF] * node_count for _ in range(node_count)]
        for i in range(node_count):
            distance[i][i] = 0
        for i in range(node_count):
            for j in range(i + 1, node_count):
                cost = next_int()
                if cost >= 0:
                    distance[i][j] = cost
                    distance[j][i] = cost
        ranked_count = next_int()
        ranked = [next_int() - 1 for _ in range(ranked_count)]
        query_count = next_int()
        queries = []
        for _ in range(query_count):
            limit = next_int()
            source = next_int() - 1
            target = next_int() - 1
            queries.append((limit, source, target))
        order = sorted(range(query_count), key=lambda index: queries[index][0])
        answers = [-1] * query_count
        opened = 0
        for index in order:
            limit, source, target = queries[index]
            while opened < limit:
                middle = ranked[opened]
                opened += 1
                middle_row = distance[middle]
                for i in range(node_count):
                    row = distance[i]
                    via = row[middle]
                    if via == INF:
                        continue
                    distance[i] = [
                        current if current <= via + other else via + other
                        for current, other in zip(row, middle_row)
                    ]
            if distance[source][target] != INF:
                answers[index] = distance[source][target]
        lines.append(f"Case {test}: " + " ".join(map(str, answers)))
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0

    def next_int():
        nonlocal position
        value = int(tokens[position])
        position += 1
        return value

    test_count = next_int()
    lines = []
    for test in range(1, test_count + 1):
        node_count = next_int()
        edges = {}
        for i in range(node_count):
            for j in range(i + 1, node_count):
                cost = next_int()
                if cost >= 0:
                    edges[(i, j)] = cost
        ranked_count = next_int()
        ranked = [next_int() - 1 for _ in range(ranked_count)]
        query_count = next_int()
        answers = []
        for _ in range(query_count):
            limit = next_int()
            source = next_int() - 1
            target = next_int() - 1
            allowed = set(ranked[:limit])
            allowed.add(source)
            allowed.add(target)
            dist = {source: 0}
            used = set()
            while True:
                node = -1
                for city in allowed:
                    if city in used or city not in dist:
                        continue
                    if node == -1 or dist[city] < dist[node]:
                        node = city
                if node == -1:
                    break
                used.add(node)
                for other in allowed:
                    if other in used:
                        continue
                    cost = edges.get((min(node, other), max(node, other)))
                    if cost is None:
                        continue
                    candidate = dist[node] + cost
                    if other not in dist or candidate < dist[other]:
                        dist[other] = candidate
            answers.append(dist.get(target, -1))
        lines.append(f"Case {test}: " + " ".join(map(str, answers)))
    return "\n".join(lines) + "\n"


def put(edges, left, right, weight):
    if left > right:
        left, right = right, left
    edges[(left, right)] = weight


def case_text(node_count, edges, ranked, queries):
    lines = [str(node_count)]
    for i in range(node_count):
        row = [str(edges.get((i, j), -1)) for j in range(i + 1, node_count)]
        if row:
            lines.append(" ".join(row))
    lines.append(str(len(ranked)))
    if ranked:
        lines.append(" ".join(str(city + 1) for city in ranked))
    lines.append(str(len(queries)))
    for limit, source, target in queries:
        lines.append(f"{limit} {source + 1} {target + 1}")
    return "\n".join(lines) + "\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(cases)


assert solve(SAMPLE) == "Case 1: 10 8 6\n"
assert brute(SAMPLE) == solve(SAMPLE)

check = random.Random(20261214)
for trial in range(300):
    node_count = check.randint(1, 6)
    edges = {}
    for i in range(node_count):
        for j in range(i + 1, node_count):
            if check.random() < 0.7:
                edges[(i, j)] = check.randint(1, 9)
    ranked = check.sample(range(node_count), check.randint(0, node_count))
    queries = [
        (check.randint(0, len(ranked)), check.randrange(node_count),
         check.randrange(node_count))
        for _ in range(check.randint(1, 8))
    ]
    text = document([case_text(node_count, edges, ranked, queries)])
    assert solve(text) == brute(text), text

chain = {(i, i + 1): 10000 for i in range(MAX_N - 1)}
star = {(0, j): 1 for j in range(1, MAX_N)}
ring = {}
for i in range(MAX_N):
    put(ring, i, (i + 1) % MAX_N, 1)
complete = {(i, j): 10000 for i in range(MAX_N) for j in range(i + 1, MAX_N)}
all_pairs = [
    (k, s, t)
    for k in (0, 1, 75, 149, 150)
    for s in (0, 1, 74, 149)
    for t in (0, 2, 75, 149)
]


def dense_case(rng):
    edges = {
        (i, j): rng.randint(1, 10000)
        for i in range(MAX_N)
        for j in range(i + 1, MAX_N)
    }
    ranked = list(range(MAX_N))
    rng.shuffle(ranked)
    queries = [
        (rng.randint(0, MAX_N), rng.randrange(MAX_N), rng.randrange(MAX_N))
        for _ in range(MAX_Q)
    ]
    return case_text(MAX_N, edges, ranked, queries)


heavy = random.Random(777001)
MAX_INPUT = document([dense_case(heavy), dense_case(heavy), dense_case(heavy)])
MAX_INPUT_EXPECTED = solve(MAX_INPUT)

chain_case = case_text(
    MAX_N, chain, list(range(1, MAX_N)), [(MAX_N - 1, 0, MAX_N - 1)] * MAX_Q)
MAX_OUTPUT = document([chain_case, chain_case, chain_case])
MAX_OUTPUT_EXPECTED = solve(MAX_OUTPUT)

suite = Suite("RDNWK", solve, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([case_text(1, {}, [], [(0, 0, 0)])]),
    document([case_text(2, {}, [], [(0, 0, 1)])]),
    document([case_text(2, {(0, 1): 5}, [0], [(0, 0, 1), (1, 0, 1)])]),
    document([case_text(1, {}, [0], [(1, 0, 0)])]),
])
suite.add_many("03_boundary", [
    document([case_text(150, chain, [], [(0, 0, 149)])]),
    document([case_text(150, chain, list(range(150)), [(150, 0, 149), (0, 0, 149)])]),
    document([case_text(2, {(0, 1): 10000}, [], [(0, 0, 1)])]),
    document([case_text(150, complete, [], [(0, 0, 149)])]),
])
suite.add_many("04_structured", [
    document([case_text(150, chain, list(range(150)), all_pairs)]),
    document([case_text(150, star, list(range(150)), all_pairs)]),
    document([case_text(150, ring, list(range(150)), all_pairs)]),
    document([case_text(150, complete, list(range(150)), all_pairs)]),
    document([case_text(150, chain, list(range(149, -1, -1)), all_pairs)]),
])
disconnected = {}
put(disconnected, 0, 1, 5)
put(disconnected, 2, 3, 7)
suite.add_many("05_adversarial", [
    document([case_text(4, {(0, 1): 10000}, [2, 3],
                        [(0, 0, 1), (1, 0, 1), (2, 0, 1)])]),
    document([case_text(4, disconnected, [0, 1, 2, 3],
                        [(4, 0, 3), (2, 0, 3), (0, 0, 3)])]),
    document([case_text(150, chain, list(range(150)), [(0, 0, 149)] * 50)]),
    document([case_text(150, complete, [0], [(1, 0, 149), (0, 0, 149)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        node_count = rng.randint(1, 40)
        ranked_count = rng.randint(0, node_count)
        query_count = rng.randint(1, 60)
        density = rng.choice([0.05, 0.15, 0.4, 0.9])
        edges = {}
        for i in range(node_count):
            for j in range(i + 1, node_count):
                if rng.random() < density:
                    edges[(i, j)] = rng.randint(1, 10000)
        ranked = rng.sample(range(node_count), ranked_count)
        queries = [
            (rng.randint(0, ranked_count), rng.randrange(node_count),
             rng.randrange(node_count))
            for _ in range(query_count)
        ]
        cases.append(case_text(node_count, edges, ranked, queries))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=3)


def exhaustive_blocks():
    cases = []
    for a in (-1, 1, 2):
        for b in (-1, 1, 2):
            for c in (-1, 1, 2):
                edges = {}
                if a >= 0:
                    put(edges, 0, 1, a)
                if b >= 0:
                    put(edges, 0, 2, b)
                if c >= 0:
                    put(edges, 1, 2, c)
                queries = [
                    (k, s, t)
                    for k in range(4)
                    for s in range(3)
                    for t in range(3)
                ]
                cases.append(case_text(3, edges, [0, 1, 2], queries))
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_dense", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "three_long_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4 \n 2  -1  3 \n 1  7 \n 10 \n 2 \n 2  1 \n 3 \n 0  3  4 \n 1  3  4 \n 2  3  4 \n",
    "1\r\n4\r\n2 -1 3\r\n1 7\r\n10\r\n2\r\n2 1\r\n3\r\n0 3 4\r\n1 3 4\r\n2 3 4\r\n",
    "1\n3\n1 2\n5\n0\n\n2\n0 1 2\n0 2 3\n",
    "1\n2\n7\n0\n\n1\n0 1 2\n",
])
state_graph = {(0, 1): 3, (1, 2): 4, (0, 2): 100}
state_case = case_text(5, state_graph, [2, 0, 1],
                       [(3, 0, 2), (0, 0, 2), (1, 0, 2)])
state_other = case_text(2, {(0, 1): 9}, [1], [(1, 0, 1), (0, 0, 1)])
suite.add_many("11_state", [
    document([state_case, state_case, state_other]),
    document([state_other, state_case, state_other]),
])
suite.add_many("12_numeric", [
    document([case_text(150, chain, list(range(1, 150)), [(149, 0, 149)])]),
    document([case_text(150, complete, list(range(150)),
                        [(150, 0, 149), (0, 0, 1)])]),
    document([case_text(3, {(0, 1): 10000, (1, 2): 10000, (0, 2): 1}, [2],
                        [(1, 0, 2), (0, 0, 2)])]),
])
long_rng = random.Random(424242)
long_cases = []
for _ in range(3):
    edges = {(i, i + 1): long_rng.randint(1, 10000) for i in range(MAX_N - 1)}
    ranked = list(range(MAX_N))
    long_rng.shuffle(ranked)
    queries = [
        (long_rng.randint(0, MAX_N), long_rng.randrange(MAX_N),
         long_rng.randrange(MAX_N))
        for _ in range(MAX_Q)
    ]
    long_cases.append(case_text(MAX_N, edges, ranked, queries))
suite.add("13_long_run", "three_max_cases", document(long_cases))
extreme_rng = random.Random(991177)
extreme_ranked = list(range(MAX_N))
extreme_rng.shuffle(extreme_ranked)
extreme_queries = [
    (extreme_rng.randint(0, MAX_N), extreme_rng.randrange(MAX_N),
     extreme_rng.randrange(MAX_N))
    for _ in range(MAX_Q)
]
suite.add("14_extreme", "all_maxima", document([
    case_text(MAX_N, complete, extreme_ranked, extreme_queries)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs",
          "1\n4\n2\t-1\t3\n1\t7\n10\n2\n2\t1\n3\n0\t3\t4\n1\t3\t4\n2\t3\t4\n")
suite.add("15_envelope", "leading_zeros",
          "0001\n0004\n0002 -0001 0003\n0001 0007\n0010\n0002\n0002 0001\n"
          "0003\n0000 0003 0004\n0001 0003 0004\n0002 0003 0004\n")
suite.add("16_recursion", "deep_chain",
          document([case_text(150, chain, list(range(149)),
                              [(k, 0, 149) for k in range(150)])]))
suite.skip("17_memory",
           "N <= 150 caps the distance table at 150 x 150 ints, about 90 KB, "
           "so no case can approach a memory limit")
suite.skip("18_precision",
           "weights are integers <= 10000 and a path has at most 149 edges, "
           "so every sum stays exact below 1.5e6 in 32-bit arithmetic")
suite.skip("19_collision",
           "no hashing is used; cities index a fixed dense matrix, so "
           "clustered keys cannot occur")
trap_edges = {(0, 1): 100, (0, 2): 1, (2, 1): 1, (0, 3): 1, (3, 1): 1}
suite.add_many("20_heuristic_trap", [
    document([case_text(4, trap_edges, [2], [(0, 0, 1), (1, 0, 1)])]),
    document([case_text(3, {(0, 1): 100, (0, 2): 1, (2, 1): 1}, [1, 2],
                        [(0, 0, 1), (1, 0, 1), (2, 0, 1)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
