#!/usr/bin/env python3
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

CODE = "ROIM"
MAX_AIRPORTS = 225
MAX_FARE = 100
CHARTER_PENALTY = 100000
MAX_OUTPUT_BYTES = 17
IMPOSSIBLE = "Boa viagem, Roim"


def add_edge(graph, source, target, cost):
    graph[source].append([target, len(graph[target]), 1, cost])
    graph[target].append([source, len(graph[source]) - 1, 0, -cost])


def min_cost_flow(node_count, flights):
    graph = [[] for _ in range(node_count)]
    for source, target, is_charter, fare in flights:
        add_edge(graph, source, target, fare + (CHARTER_PENALTY if is_charter else 0))
    total_cost = 0
    flow_value = 0
    source = 0
    sink = node_count - 1
    while flow_value < 2:
        distance = [None] * node_count
        parent_node = [-1] * node_count
        parent_edge = [-1] * node_count
        in_queue = [False] * node_count
        distance[source] = 0
        queue = deque([source])
        in_queue[source] = True
        while queue:
            current = queue.popleft()
            in_queue[current] = False
            for edge_index, edge in enumerate(graph[current]):
                target, _, capacity, cost = edge
                if capacity <= 0:
                    continue
                candidate = distance[current] + cost
                if distance[target] is None or candidate < distance[target]:
                    distance[target] = candidate
                    parent_node[target] = current
                    parent_edge[target] = edge_index
                    if not in_queue[target]:
                        in_queue[target] = True
                        queue.append(target)
        if distance[sink] is None:
            break
        node = sink
        while node != source:
            previous = parent_node[node]
            edge_index = parent_edge[node]
            edge = graph[previous][edge_index]
            total_cost += edge[3]
            edge[2] -= 1
            graph[node][edge[1]][2] += 1
            node = previous
        flow_value += 1
    if flow_value < 2:
        return None
    return total_cost // CHARTER_PENALTY, total_cost % CHARTER_PENALTY


def brute_case(node_count, flights):
    paths = []

    def walk(node, used, charters, total):
        if node == node_count - 1:
            paths.append((frozenset(used), charters, total))
            return
        if len(used) > node_count + len(flights):
            return
        for edge_index, (source, target, is_charter, fare) in enumerate(flights):
            if source == node and edge_index not in used:
                walk(target, used + [edge_index], charters + is_charter, total + fare)

    walk(0, [], 0, 0)
    best = None
    for first_index in range(len(paths)):
        for second_index in range(first_index, len(paths)):
            first = paths[first_index]
            second = paths[second_index]
            if first[0].isdisjoint(second[0]):
                candidate = (first[1] + second[1], first[2] + second[2])
                if best is None or candidate < best:
                    best = candidate
    return best


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    lines = []
    while cursor + 2 < len(tokens):
        node_count = tokens[cursor]
        regular_count = tokens[cursor + 1]
        charter_count = tokens[cursor + 2]
        cursor += 3
        if node_count == 0 and regular_count == 0 and charter_count == 0:
            break
        flights = []
        for index in range(regular_count + charter_count):
            source = tokens[cursor]
            target = tokens[cursor + 1]
            fare = tokens[cursor + 2]
            cursor += 3
            flights.append((source, target, 1 if index >= regular_count else 0, fare))
        result = min_cost_flow(node_count, flights)
        if result is None:
            lines.append(IMPOSSIBLE)
        else:
            lines.append(f"{result[0]} {result[1]}")
    return "\n".join(lines) + "\n"


def case_text(node_count, regular, charter):
    lines = [f"{node_count} {len(regular)} {len(charter)}"]
    lines.extend(f"{source} {target} {fare}" for source, target, fare in regular)
    lines.extend(f"{source} {target} {fare}" for source, target, fare in charter)
    return "\n".join(lines) + "\n"


def block(cases):
    return "".join(case_text(*case) for case in cases) + "0 0 0\n"


SAMPLE = """4 5 0
0 1 1
1 3 5
0 2 5
1 2 1
2 3 1

4 4 1
0 1 2
1 3 2
0 2 2
1 2 1
2 3 2

2 1 0
0 1 1
0 0 0
"""
SAMPLE_OUT = "0 12\n1 8\nBoa viagem, Roim\n"
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(404)
for node_count in range(2, 5):
    possible_edges = [(source, target) for source in range(node_count)
                      for target in range(source + 1, node_count)]
    for _ in range(40):
        chosen = rng_check.sample(possible_edges, rng_check.randrange(0, len(possible_edges) + 1))
        regular = []
        charter = []
        for source, target in chosen:
            item = (source, target, rng_check.randrange(1, 6))
            if rng_check.randrange(2):
                regular.append(item)
            else:
                charter.append(item)
        text = block([(node_count, regular, charter)])
        expected = brute_case(node_count, [(s, t, 0, f) for s, t, f in regular] +
                              [(s, t, 1, f) for s, t, f in charter])
        result = oracle(text).strip()
        if expected is None:
            assert result == IMPOSSIBLE, (text, result)
        else:
            assert result == f"{expected[0]} {expected[1]}", (text, result, expected)

dense_cases = []
for index in range(5):
    regular = []
    for source in range(MAX_AIRPORTS):
        for target in range(source + 1, MAX_AIRPORTS):
            regular.append((source, target, 1 + (source * 31 + target * 17 + index * 7) % MAX_FARE))
    dense_cases.append((MAX_AIRPORTS, regular, []))
dense_text = block(dense_cases)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(dense_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(2, [(0, 1, 1)], [])]),
    block([(2, [], [])]),
    block([(2, [], [(0, 1, 100)])]),
    block([(3, [(0, 1, 5), (1, 2, 6)], [])]),
    block([(3, [(0, 1, 5), (1, 2, 6)], [(0, 2, 1)])]),
    block([(4, [(0, 1, 1), (1, 3, 1)], [(0, 2, 1), (2, 3, 1)])]),
])

suite.add_many("03_boundary", [
    block([(MAX_AIRPORTS, [(index, index + 1, MAX_FARE)
                           for index in range(MAX_AIRPORTS - 1)], [])]),
    block([(MAX_AIRPORTS, [(index, index + 1, 1)
                           for index in range(MAX_AIRPORTS - 1)],
            [(0, MAX_AIRPORTS - 1, MAX_FARE)])]),
    block([(2, [(0, 1, MAX_FARE - 1)], [])]),
    block([(MAX_AIRPORTS, [(0, index, 100) for index in range(1, MAX_AIRPORTS)],
            [(index, MAX_AIRPORTS - 1, 100) for index in range(1, MAX_AIRPORTS - 1)])]),
])

suite.add_many("04_structured", [
    block([(6, [(0, 1, 1), (1, 2, 1), (2, 5, 1), (0, 3, 1), (3, 4, 1), (4, 5, 1)], [])]),
    block([(6, [(0, 1, 1), (1, 5, 1), (0, 2, 2), (2, 5, 2),
                (0, 3, 3), (3, 5, 3), (0, 4, 4), (4, 5, 4)], [])]),
    block([(10, [(index, index + 1, 1) for index in range(9)], [])]),
    block([(10, [(index, index + 1, 1) for index in range(0, 9, 2)] +
                [(index, index + 1, 2) for index in range(1, 9, 2)], [])]),
])

suite.add("05_adversarial", "dense_forward", block([(MAX_AIRPORTS,
         [(source, target, 1 + (source + target) % MAX_FARE)
          for source in range(MAX_AIRPORTS) for target in range(source + 1, MAX_AIRPORTS)], [])]))
suite.add("05_adversarial", "one_path", block([(MAX_AIRPORTS,
         [(index, index + 1, 1) for index in range(MAX_AIRPORTS - 1)], [])]))
suite.add("05_adversarial", "two_corridors", block([(MAX_AIRPORTS,
         [(index, index + 1, 1) for index in range(0, MAX_AIRPORTS - 1, 2)] +
         [(index, index + 1, 2) for index in range(1, MAX_AIRPORTS - 1, 2)], [])]))
suite.add("05_adversarial", "charter_only", block([(MAX_AIRPORTS,
         [], [(0, MAX_AIRPORTS - 1, MAX_FARE)])]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        node_count = rng.randrange(2, 31)
        possible = [(source, target) for source in range(node_count)
                    for target in range(source + 1, node_count)]
        chosen = rng.sample(possible, rng.randrange(0, min(len(possible), 80) + 1))
        regular = []
        charter = []
        for source, target in chosen:
            item = (source, target, rng.randrange(1, MAX_FARE + 1))
            if rng.randrange(3):
                regular.append(item)
            else:
                charter.append(item)
        cases.append((node_count, regular, charter))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    node_count = 3
    edges = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    cases = []
    for mask in range(1 << len(edges)):
        regular = [(edges[index][0], edges[index][1], 1 + index % 5)
                   for index in range(len(edges)) if (mask >> index) & 1]
        cases.append((node_count, regular, []))
    yield "all_masks", block(cases)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "five_dense", dense_text)
suite.add("09_max_output", "impossible_chain",
         block([(MAX_AIRPORTS, [(index, index + 1, 2)
                                for index in range(MAX_AIRPORTS - 1)], [])]))

for label, text in [
    ("blank", "2 1 0\n0 1 1\n\n0 0 0\n"),
    ("spaces", " 2  1  0 \n 0  1  1 \n 0 0 0\n"),
    ("tab", "2\t1\t0\n0\t1\t1\n0 0 0\n"),
    ("crlf", "2 1 0\r\n0 1 1\r\n0 0 0\r\n"),
    ("around", "\n\n2 1 0\n0 1 1\n\n0 0 0\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(5, [(0, 1, 3), (1, 4, 4), (0, 2, 1), (2, 4, 1), (0, 3, 2), (3, 4, 2)], [])
suite.add("11_state", "ten_same", repeated * 10 + "0 0 0\n")
suite.add("11_state", "mixed", block([
    (4, [(0, 1, 1), (1, 3, 1)], [(0, 2, 1), (2, 3, 1)]),
    (4, [(0, 1, 1), (1, 3, 1)], []),
    (4, [(0, 1, 1)], [(1, 3, 1)]),
] * 5))

suite.add_many("12_numeric", [
    block([(2, [(0, 1, MAX_FARE - 2)], [])]),
    block([(3, [(0, 1, MAX_FARE), (1, 2, MAX_FARE)], [(0, 2, MAX_FARE)])]),
    block([(5, [(0, index, MAX_FARE) for index in range(1, 4)] +
                [(index, 4, MAX_FARE) for index in range(1, 4)], [])]),
    block([(4, [(0, 1, 1), (1, 3, 1), (0, 2, 1), (2, 3, 1)],
            [(0, 3, MAX_FARE)])]),
])

suite.add("13_long_run", "ten_dense",
         block(dense_cases + [(MAX_AIRPORTS,
               [(source, target, 1 + (source * 3 + target * 5) % MAX_FARE)
                for source in range(MAX_AIRPORTS)
                for target in range(source + 1, MAX_AIRPORTS)], [])] * 5))
suite.add("14_extreme", "dense_reversed",
         block([(MAX_AIRPORTS,
                 [(source, target, MAX_FARE - (source + target) % MAX_FARE)
                  for source in range(MAX_AIRPORTS)
                  for target in range(source + 1, MAX_AIRPORTS)], [])] * 5))
suite.add("17_memory", "dense_single",
         block([(MAX_AIRPORTS,
                 [(source, target, 1 + (source * 7 + target * 13) % MAX_FARE)
                  for source in range(MAX_AIRPORTS)
                  for target in range(source + 1, MAX_AIRPORTS)],
                 [])]))
suite.add("20_heuristic_trap", "greedy_blocks_both", block([(8,
         [(0, 1, 1), (1, 2, 1), (2, 3, 1),
          (1, 4, 1), (4, 5, 1), (5, 3, 1),
          (0, 6, 1), (6, 7, 1), (7, 2, 1)], [])]))

for label, text in [
    ("no_newline", "2 1 0\n0 1 1\n0 0 0"),
    ("leading_zeros", "02 01 00\n000 001 0001\n0 0 0\n"),
    ("trailing_spaces", "2 1 0\n0 1 1\n0 0 0   "),
    ("crlf_no_newline", "2 1 0\r\n0 1 1\r\n0 0 0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The two augmentations are iterative and the statement exposes no recursive flight structure.")
suite.skip("18_precision",
           "All fares and totals are exact integers; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The shortest-path queue and binary heap use no hash container, so key clustering cannot occur.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
