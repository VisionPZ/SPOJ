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

MAX_NODES = 100000
MAX_EXTRA = 50
MAX_QUERIES = 50000
MAX_WEIGHT = 1000000000


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        node_count = tokens[cursor]
        road_count = tokens[cursor + 1]
        query_count = tokens[cursor + 2]
        cursor += 3
        edges = []
        for _ in range(road_count):
            edges.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        queries = []
        for _ in range(query_count):
            queries.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        cases.append((node_count, edges, queries))
    return cases


def dijkstra(node_count, adjacency, source):
    distance = [None] * (node_count + 1)
    distance[source] = 0
    heap = [(0, source)]
    while heap:
        current_distance, current_node = heapq.heappop(heap)
        if current_distance != distance[current_node]:
            continue
        for neighbor, length in adjacency[current_node]:
            candidate = current_distance + length
            if distance[neighbor] is None or candidate < distance[neighbor]:
                distance[neighbor] = candidate
                heapq.heappush(heap, (candidate, neighbor))
    return distance


def oracle(text):
    answers = []
    for case_index, (node_count, edges, queries) in enumerate(parse(text), 1):
        adjacency = [[] for _ in range(node_count + 1)]
        for road_from, road_to, road_length in edges:
            adjacency[road_from].append((road_to, road_length))
            adjacency[road_to].append((road_from, road_length))
        cache = {}
        answers.append(f"Case {case_index}:")
        for meet_node, target_node in queries:
            if meet_node not in cache:
                cache[meet_node] = dijkstra(node_count, adjacency, meet_node)
            answers.append(str(cache[meet_node][target_node]))
    return "\n".join(answers) + "\n"


def floyd_check(node_count, edges, queries):
    infinity = 10 ** 30
    distance = [[infinity] * (node_count + 1) for _ in range(node_count + 1)]
    for node in range(1, node_count + 1):
        distance[node][node] = 0
    for road_from, road_to, road_length in edges:
        distance[road_from][road_to] = min(distance[road_from][road_to], road_length)
        distance[road_to][road_from] = min(distance[road_to][road_from], road_length)
    for middle in range(1, node_count + 1):
        for first in range(1, node_count + 1):
            if distance[first][middle] == infinity:
                continue
            for second in range(1, node_count + 1):
                candidate = distance[first][middle] + distance[middle][second]
                if candidate < distance[first][second]:
                    distance[first][second] = candidate
    return [distance[meet][target] for meet, target in queries]


SAMPLE = """1
7 9 5
7 6 6114
5 3 5473
2 4 2601
5 4 8525
7 3 291
2 7 3363
1 6 399
6 4 4477
1 7 3075
6 3
4 4
3 1
2 3
7 3
"""
SAMPLE_OUT = """Case 1:
3765
0
3366
3654
291
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 0 1\n1 1\n") == "Case 1:\n0\n"
assert oracle("1\n2 1 1\n1 2 7\n2 1\n") == "Case 1:\n7\n"
assert oracle("1\n3 3 1\n1 2 4\n2 3 5\n1 3 3\n3 1\n") == "Case 1:\n3\n"
for node_count, edges, queries in parse(SAMPLE):
    assert [int(value) for value in oracle(SAMPLE).splitlines()[1:]] == floyd_check(node_count, edges, queries)

rng_check = random.Random(20261204)
for _ in range(300):
    node_count = rng_check.randint(1, 7)
    edges = []
    for node in range(2, node_count + 1):
        edges.append((node, rng_check.randint(1, node - 1), rng_check.randint(1, 50)))
    for _ in range(rng_check.randint(0, 4)):
        first = rng_check.randint(1, node_count)
        second = rng_check.randint(1, node_count)
        if first != second:
            edges.append((first, second, rng_check.randint(1, 50)))
    queries = [(rng_check.randint(1, node_count), rng_check.randint(1, node_count))
               for _ in range(20)]
    expected = floyd_check(node_count, edges, queries)
    assert [int(value) for value in oracle(
        "1\n" + f"{node_count} {len(edges)} {len(queries)}\n" +
        "".join(f"{u} {v} {w}\n" for u, v, w in edges) +
        "".join(f"{s} {t}\n" for s, t in queries)
    ).splitlines()[1:]] == expected


def case_text(cases):
    pieces = [str(len(cases))]
    for node_count, edges, queries in cases:
        pieces.append(f"{node_count} {len(edges)} {len(queries)}")
        for road_from, road_to, road_length in edges:
            pieces.append(f"{road_from} {road_to} {road_length}")
        for meet_node, target_node in queries:
            pieces.append(f"{meet_node} {target_node}")
    return "\n".join(pieces) + "\n"


def tree_edges(node_count, rng, max_weight=MAX_WEIGHT, parent_span=None):
    edges = []
    for node in range(2, node_count + 1):
        if parent_span is None:
            parent = rng.randint(1, node - 1)
        else:
            parent = rng.randint(max(1, node - parent_span), node - 1)
        edges.append((node, parent, rng.randint(1, max_weight)))
    return edges


def random_case(rng, node_count, extra_count, query_count, weight_max, source_count, parent_span=None):
    edges = tree_edges(node_count, rng, weight_max, parent_span)
    for _ in range(extra_count):
        first = rng.randint(1, node_count)
        second = rng.randint(1, node_count)
        if first != second:
            edges.append((first, second, rng.randint(1, weight_max)))
    sources = [rng.randint(1, node_count) for _ in range(max(1, source_count))]
    queries = [(rng.choice(sources), rng.randint(1, node_count)) for _ in range(query_count)]
    return (node_count, edges, queries)


def make_wide_case(seed, case_count, node_count, query_count, source_count, weight_max=MAX_WEIGHT):
    rng = random.Random(seed)
    cases = []
    for _ in range(case_count):
        cases.append(random_case(rng, node_count, MAX_EXTRA, query_count, weight_max, source_count, 200))
    return cases


suite = Suite("AR2015PC", oracle, ROOT, level=2,
              max_input_bytes=11200000, max_output_bytes=3200000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([(1, [], [(1, 1)])]),
    case_text([(2, [(1, 2, 7)], [(2, 1), (1, 2), (1, 1), (2, 2)])]),
    case_text([(3, [(1, 2, 4), (2, 3, 5), (1, 3, 3)], [(3, 1), (1, 3), (2, 2)])]),
    case_text([(1, [], [(1, 1)]), (2, [(2, 1, 9)], [(1, 2)])]),
    case_text([(4, [(1, 2, 1), (2, 3, 1), (3, 4, 1)], [(1, 4), (4, 1), (2, 3)])]),
    case_text([(5, [(1, 2, 100), (2, 3, 100), (3, 4, 100), (4, 5, 100)],
                [(1, 5), (5, 1), (1, 1), (5, 5)])]),
])

suite.add_many("03_boundary", [
    case_text([(1, [(1, 1, 5)], [(1, 1)])]),
    case_text([(2, [(1, 2, MAX_WEIGHT)], [(1, 2), (2, 1)])]),
    case_text([(100, tree_edges(100, random.Random(31)), [(1, 100), (100, 1)])]),
    case_text([(1000, tree_edges(1000, random.Random(32)), [(1, 1000), (500, 750)])]),
    case_text([(100000, tree_edges(100000, random.Random(33), MAX_WEIGHT, 200),
                [(1, 100000), (50000, 99999)])]),
    case_text([(100000, tree_edges(100000, random.Random(34), 1, 1),
                [(1, 100000), (99999, 2)])]),
])

suite.add_many("04_structured", [
    case_text([(10, [(i, i + 1, i) for i in range(1, 10)], [(1, 10), (10, 1)])]),
    case_text([(10, [(i, i + 1, 10 - i) for i in range(1, 10)], [(1, 10), (5, 10)])]),
    case_text([(10, [(1, i, i) for i in range(2, 11)], [(10, 2), (2, 10)])]),
    case_text([(12, [(1, 2, 5), (2, 3, 5), (3, 4, 5), (1, 4, 1), (4, 5, 5), (5, 6, 5)], [(1, 6)])]),
    case_text([(20, [(i, i + 1, 100) for i in range(1, 20)] +
                 [(i, i + 2, 1) for i in range(1, 19)], [(1, 20), (2, 19)])]),
    case_text([(8, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1),
                   (1, 5, 3), (5, 6, 1), (6, 7, 1), (7, 8, 1)], [(1, 8)])]),
])

suite.add_many("05_adversarial", [
    case_text([(30, tree_edges(30, random.Random(51), 1000) +
                [(1, 30, 1), (1, 15, 1), (15, 30, 1)], [(1, 30), (30, 1), (2, 29)])]),
    case_text([(40, tree_edges(40, random.Random(52), 1000) +
                [(i, i + 20, 1) for i in range(1, 21)], [(1, 40), (20, 21)])]),
    case_text([(25, tree_edges(25, random.Random(53), 1000) +
                [(i, 25 - i, 2) for i in range(1, 13)], [(1, 25), (2, 24), (3, 23)])]),
    case_text([(1000, tree_edges(1000, random.Random(54), MAX_WEIGHT, 50) +
                [(1, 1000, 1), (1000, 500, 1), (500, 1, 1)],
                [(1, 1000), (500, 750), (999, 2)])]),
    case_text([(60, [(i, i + 1, 1000 - i) for i in range(1, 60)] +
                [(i, i + 10, 1) for i in range(1, 51)], [(1, 60), (10, 55)])]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(5):
        cases.append(random_case(rng, rng.randint(2, 25), rng.randint(0, 6),
                                 per_seed // 5, 10000, 5))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    index = 0
    for node_count in (3, 4):
        pool = list(itertools.product(range(1, node_count), repeat=node_count - 1))
        for choices in pool[:40]:
            edges = []
            for node, parent in enumerate(choices, 2):
                if parent < node:
                    edges.append((node, parent, node * 3 + 1))
            if len(edges) != node_count - 1:
                continue
            queries = [(first, second)
                       for first in range(1, node_count + 1)
                       for second in range(1, node_count + 1)]
            yield f"t{node_count}_{index:03d}", case_text([(node_count, edges, queries)])
            index += 1


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "one_max_case", case_text(make_wide_case(801, 1, MAX_NODES, MAX_QUERIES, 30)))

output_cases = []
rng_output = random.Random(802)
for _ in range(5):
    node_count = 1000
    edges = [(node, node - 1, MAX_WEIGHT) for node in range(2, node_count + 1)]
    sources = [1, node_count]
    queries = [(rng_output.choice(sources), rng_output.randint(1, node_count))
               for _ in range(MAX_QUERIES)]
    output_cases.append((node_count, edges, queries))
suite.add("09_max_output", "five_long_outputs", case_text(output_cases))

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    " 1\n 7\t9  5\n7 6 6114\n5 3 5473\n2 4 2601\n5 4 8525\n7 3 291\n2 7 3363\n1 6 399\n6 4 4477\n1 7 3075\n6 3\n4 4\n3 1\n2 3\n7 3\n",
    "\n\n1\n\n7 9 5\n\n7 6 6114\n5 3 5473\n2 4 2601\n5 4 8525\n7 3 291\n2 7 3363\n1 6 399\n6 4 4477\n1 7 3075\n\n6 3\n4 4\n3 1\n2 3\n7 3\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
sample_case = parse(SAMPLE)[0]
suite.add_many("11_state", [
    case_text([sample_case] * 5),
    case_text([sample_case, sample_case, (2, [(1, 2, 7)], [(2, 1)]),
               sample_case, (3, [(1, 2, 4), (2, 3, 5), (1, 3, 3)], [(3, 1)])]),
    case_text([(50, tree_edges(50, random.Random(77)), [(1, 50), (50, 1)])] * 10),
])
suite.add_many("12_numeric", [
    case_text([(100000, [(node, node - 1, MAX_WEIGHT) for node in range(2, 100001)],
                [(1, 100000), (100000, 1)])]),
    case_text([(1000, [(node, node - 1, MAX_WEIGHT) for node in range(2, 1001)],
                [(1, 1000), (500, 999)])]),
    case_text([(100, [(1, node, MAX_WEIGHT) for node in range(2, 101)],
                [(2, 100), (100, 2)])]),
])
suite.add("13_long_run", "four_max_cases", case_text(make_wide_case(803, 4, MAX_NODES, MAX_QUERIES, 2)))
suite.add("14_extreme", "four_heavy_cases", case_text(make_wide_case(804, 4, MAX_NODES, MAX_QUERIES, 1, MAX_WEIGHT)))

suite.add_many("15_envelope", [
    "1\n4 4 2\n1 2 010\n2 3 20\n3 4 30\n1 4 100\n1 4\n4 1",
    "1\r\n3 2 2\r\n1 2 5\r\n2 3 6\r\n1 3\r\n3 1\r\n",
])
suite.add("15_envelope", "tabs", "1\t2\t1\t1\t1\t2\t7\t2\t1\n", raw=True)

suite.add("17_memory", "max_structures", case_text([random_case(random.Random(805), MAX_NODES, MAX_EXTRA, 1, MAX_WEIGHT, 1, 200)]))
suite.add("20_heuristic_trap", "two_shortcuts", case_text([(
    5,
    [(1, 2, 100), (2, 3, 100), (3, 4, 100), (4, 5, 100), (1, 3, 1), (3, 5, 1)],
    [(1, 5), (5, 1), (1, 3), (3, 5)],
)]))

suite.skip("16_recursion", "The tree walk and LCA loops are iterative; the statement has no recursive input shape.")
suite.skip("18_precision", "Every road length and answer is an integer; the statement has no floating point.")
suite.skip("19_collision", "The statement supplies fixed integer road data and no attacker-chosen hash keys.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
