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

MAX_GUARDS = 300
SMALL_LIMIT = 12
FLOW_LIMIT = 80


def brute_answer(guard_count, beliefs, pairs):
    best = guard_count + len(pairs)
    for votes in itertools.product((0, 1), repeat=guard_count):
        cost = sum(vote != belief for vote, belief in zip(votes, beliefs))
        cost += sum(votes[first - 1] != votes[second - 1] for first, second in pairs)
        if cost < best:
            best = cost
    return best


def flow_answer(guard_count, beliefs, pairs):
    node_count = guard_count + 2
    source = 0
    sink = guard_count + 1
    graph = [[] for _ in range(node_count)]

    def add_edge(start, end, value):
        graph[start].append([end, value, len(graph[end])])
        graph[end].append([start, 0, len(graph[start]) - 1])

    for index, belief in enumerate(beliefs):
        if belief == 1:
            add_edge(source, index + 1, 1)
        else:
            add_edge(index + 1, sink, 1)
    for first, second in pairs:
        add_edge(first, second, 1)
        add_edge(second, first, 1)
    total = 0
    while True:
        level = [-1] * node_count
        level[source] = 0
        queue = deque([source])
        while queue:
            node = queue.popleft()
            for target, value, _ in graph[node]:
                if value > 0 and level[target] == -1:
                    level[target] = level[node] + 1
                    queue.append(target)
        if level[sink] == -1:
            return total
        position = [0] * node_count

        def send(node, limit):
            if node == sink:
                return limit
            while position[node] < len(graph[node]):
                edge = graph[node][position[node]]
                target = edge[0]
                if edge[1] > 0 and level[target] == level[node] + 1:
                    pushed = send(target, min(limit, edge[1]))
                    if pushed > 0:
                        edge[1] -= pushed
                        graph[target][edge[2]][1] += pushed
                        return pushed
                position[node] += 1
            return 0

        while True:
            pushed = send(source, 1 << 30)
            if pushed == 0:
                break
            total += pushed


def certified_answer(guard_count, beliefs, pairs):
    if all(belief == beliefs[0] for belief in beliefs):
        return 0
    if not pairs:
        return 0
    ones = [index + 1 for index, belief in enumerate(beliefs) if belief == 1]
    zeros = [index + 1 for index, belief in enumerate(beliefs) if belief == 0]
    normalised = {(min(first, second), max(first, second)) for first, second in pairs}
    complete = {(first, second) for first in ones for second in zeros}
    if normalised == complete and len(complete) == len(normalised):
        return min(len(ones), len(zeros))
    return None


def answer(guard_count, beliefs, pairs):
    if guard_count <= SMALL_LIMIT:
        return brute_answer(guard_count, beliefs, pairs)
    if guard_count <= FLOW_LIMIT:
        return flow_answer(guard_count, beliefs, pairs)
    certified = certified_answer(guard_count, beliefs, pairs)
    if certified is None:
        raise ValueError("no certificate for a large case")
    return certified


def parse(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    cases = []
    while position + 1 < len(tokens):
        guard_count = tokens[position]
        friend_count = tokens[position + 1]
        position += 2
        if guard_count == 0 and friend_count == 0:
            break
        beliefs = tokens[position:position + guard_count]
        position += guard_count
        pairs = []
        for _ in range(friend_count):
            pairs.append((tokens[position], tokens[position + 1]))
            position += 2
        cases.append((guard_count, beliefs, pairs))
    return cases


def oracle(text):
    return "\n".join(str(answer(*case)) for case in parse(text)) + "\n"


SAMPLE = """3 3
1 0 0
1 2
1 3
3 2
6 6
1 1 1 0 0 0
1 2
2 3
4 2
3 5
4 5
5 6
0 0
"""
SAMPLE_OUT = """1
2
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 0\n1 0\n0 0\n") == "0\n"
assert oracle("2 1\n1 0\n1 2\n0 0\n") == "1\n"
assert oracle("3 2\n1 0 0\n1 2\n2 3\n0 0\n") == "1\n"
assert brute_answer(3, [1, 0, 0], [(1, 2), (1, 3)]) == 1
rng = random.Random(20261204)
for _ in range(40):
    count = rng.randint(2, 10)
    beliefs = [rng.randint(0, 1) for _ in range(count)]
    pairs = []
    for first in range(1, count + 1):
        for second in range(first + 1, count + 1):
            if rng.random() < 0.4:
                pairs.append((first, second))
    assert flow_answer(count, beliefs, pairs) == brute_answer(count, beliefs, pairs)
    assert certified_answer(count, beliefs, pairs) in (None, brute_answer(count, beliefs, pairs))


def case_text(guard_count, beliefs, pairs):
    return (f"{guard_count} {len(pairs)}\n" + " ".join(str(value) for value in beliefs) + "\n" +
            "".join(f"{first} {second}\n" for first, second in pairs))


def file_text(cases):
    return "".join(case_text(count, beliefs, pairs) for count, beliefs, pairs in cases) + "0 0\n"


def complete_pairs(count):
    return [(first, second) for first in range(1, count + 1) for second in range(first + 1, count + 1)]


def bipartite_pairs(count, left_count):
    return [(first, second) for first in range(1, left_count + 1)
            for second in range(left_count + 1, count + 1)]


def path_pairs(count):
    return [(index, index + 1) for index in range(1, count)]


def cycle_pairs(count):
    return path_pairs(count) + [(count, 1)]


def star_pairs(count):
    return [(1, index) for index in range(2, count + 1)]


def random_case(rng, count, edge_chance):
    beliefs = [rng.randint(0, 1) for _ in range(count)]
    pairs = []
    for first in range(1, count + 1):
        for second in range(first + 1, count + 1):
            if rng.random() < edge_chance:
                pairs.append((first, second))
    return (count, beliefs, pairs)


MAX_INPUT_CASES = [
    (MAX_GUARDS, [1] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
    (MAX_GUARDS, [0] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
    (MAX_GUARDS, [1] * 150 + [0] * 150, bipartite_pairs(MAX_GUARDS, 150)),
    (MAX_GUARDS, [1] * 100 + [0] * 200, bipartite_pairs(MAX_GUARDS, 100)),
]
MAX_INPUT_TEXT = file_text(MAX_INPUT_CASES)
MAX_OUTPUT_CASES = [
    (MAX_GUARDS, [1] * 150 + [0] * 150, bipartite_pairs(MAX_GUARDS, 150)),
    (MAX_GUARDS, [1] * 100 + [0] * 200, bipartite_pairs(MAX_GUARDS, 100)),
    (MAX_GUARDS, [1] * 299 + [0], bipartite_pairs(MAX_GUARDS, 299)),
    (MAX_GUARDS, [1] * 1 + [0] * 299, bipartite_pairs(MAX_GUARDS, 1)),
]
MAX_OUTPUT_TEXT = file_text(MAX_OUTPUT_CASES)

suite = Suite("COCONUTS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT),
              max_output_bytes=len(oracle(MAX_OUTPUT_TEXT)))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    file_text([(4, [0, 0, 0, 0], [])]),
    file_text([(4, [1, 0, 1, 0], [])]),
    file_text([(4, [0, 0, 0, 0], [(1, 2)])]),
    file_text([(4, [1, 0, 1, 0], [(1, 2), (3, 4)])]),
    file_text([(4, [1, 1, 1, 1], [(1, 2)])]),
    file_text([(5, [1, 0, 1, 0, 1], [(1, 2), (2, 3)])]),
    file_text([(2, [1, 0], []), (2, [0, 1], [(1, 2)])]),
])
suite.add_many("03_boundary", [
    file_text([(MAX_GUARDS, [1] * MAX_GUARDS, [])]),
    file_text([(MAX_GUARDS, [0] * MAX_GUARDS, [])]),
    file_text([(5, [0, 1, 0, 1, 0], [(1, 2), (2, 3), (1, 3)])]),
    file_text([(5, [0, 1, 1, 0, 1], [(2, 1), (3, 4)])]),
    file_text([(MAX_GUARDS, [1] * 299 + [0], bipartite_pairs(MAX_GUARDS, 299))]),
    file_text([(MAX_GUARDS, [1] + [0] * 299, bipartite_pairs(MAX_GUARDS, 1))]),
])
suite.add_many("04_structured", [
    file_text([(60, [1, 0] * 30, path_pairs(60))]),
    file_text([(60, [1, 0] * 30, cycle_pairs(60))]),
    file_text([(60, [1] * 30 + [0] * 30, star_pairs(60))]),
    file_text([(60, [1] * 30 + [0] * 30, bipartite_pairs(60, 30))]),
    file_text([(60, [index % 3 == 0 and 1 or 0 for index in range(60)], [])]),
    file_text([(60, [index % 2 for index in range(60)], complete_pairs(60))]),
])
suite.add_many("05_adversarial", [
    file_text([(MAX_GUARDS, [1] * 150 + [0] * 150, bipartite_pairs(MAX_GUARDS, 150))]),
    file_text([(MAX_GUARDS, [1] * MAX_GUARDS, complete_pairs(MAX_GUARDS))]),
    file_text([(MAX_GUARDS, [1] * 100 + [0] * 200, bipartite_pairs(MAX_GUARDS, 100))]),
    file_text([(80, [index % 2 for index in range(80)], complete_pairs(80))]),
])


def random_block(rng, item_limit):
    cases = []
    for _ in range(item_limit):
        cases.append(random_case(rng, rng.randint(2, 10), rng.choice([0.1, 0.3, 0.6, 1.0])))
    return file_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_cases():
    items = []
    label = 0
    for count in (2, 3):
        all_pairs = [(first, second) for first in range(1, count + 1)
                     for second in range(first + 1, count + 1)]
        for edge_mask in range(1 << len(all_pairs)):
            pairs = [all_pairs[index] for index in range(len(all_pairs)) if edge_mask >> index & 1]
            for beliefs in itertools.product((0, 1), repeat=count):
                items.append((f"c{label:03d}", file_text([(count, list(beliefs), pairs)])))
                label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n3 3\n\n1 0 0\n\n1 2\n1 3\n\n3 2\n6 6\n1 1 1 0 0 0\n1 2\n2 3\n4 2\n3 5\n4 5\n5 6\n\n0 0\n",
    "3 3\n1 0 0\n 1  2 \n 1  3 \n3 2\n6 6\n1 1 1 0 0 0\n1 2\n2 3\n4 2\n3 5\n4 5\n5 6\n0 0\n",
    "2 1\n0001 0000\n0001 0002\n0 0\n",
])
suite.add_many("11_state", [
    file_text([(6, [1, 1, 1, 0, 0, 0], [(1, 2), (2, 3), (4, 2), (3, 5), (4, 5), (5, 6)])] * 10),
    file_text([(3, [1, 0, 0], [(1, 2), (1, 3)]), (3, [1, 0, 0], [])] * 12),
    file_text([(2, [0, 1], [(1, 2)])] * 15),
])
suite.add_many("12_numeric", [
    file_text([(MAX_GUARDS, [1] * 200 + [0] * 100, bipartite_pairs(MAX_GUARDS, 200))]),
    file_text([(MAX_GUARDS, [0] * MAX_GUARDS, complete_pairs(MAX_GUARDS))]),
    file_text([(75, [index % 2 for index in range(75)], complete_pairs(75))]),
    file_text([(4, [1, 1, 0, 0], [(1, 2), (2, 3), (3, 4)])]),
])
suite.add("13_long_run", "many_cases", file_text([
    (MAX_GUARDS, [1] * 150 + [0] * 150, bipartite_pairs(MAX_GUARDS, 150)),
    (MAX_GUARDS, [1] * 200 + [0] * 100, bipartite_pairs(MAX_GUARDS, 200)),
    (MAX_GUARDS, [1] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
    (MAX_GUARDS, [0] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
]))
suite.add("14_extreme", "combined", file_text([
    (MAX_GUARDS, [0] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
    (MAX_GUARDS, [1] * MAX_GUARDS, complete_pairs(MAX_GUARDS)),
    (MAX_GUARDS, [1] * 150 + [0] * 150, bipartite_pairs(MAX_GUARDS, 150)),
    (MAX_GUARDS, [1] * 299 + [0], bipartite_pairs(MAX_GUARDS, 299)),
]))
for envelope_label, envelope_text in [
    ("no_final_newline", "3 3\n1 0 0\n1 2\n1 3\n3 2\n6 6\n1 1 1 0 0 0\n1 2\n2 3\n4 2\n3 5\n4 5\n5 6\n0 0"),
    ("tabs", "2\t1\n1\t0\n1\t2\n0\t0\n"),
    ("leading_zeros", "2 1\n00001 00000\n0001 00002\n0 0\n"),
    ("crlf", "2 1\r\n1 0\r\n1 2\r\n0 0\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The flow network holds source, guards and sink in flat arrays; the statement defines no recursion or chain.")
suite.add("17_memory", "max_arcs", file_text([
    (MAX_GUARDS - 1, [1] * (MAX_GUARDS - 1), complete_pairs(MAX_GUARDS - 1)),
]))
suite.skip("18_precision", "Every cost is an exact count of unit penalties; the statement has no floating point.")
suite.skip("19_collision", "Guards are indexed directly in arrays and the flow graph, with no hash container or key set.")
suite.skip("20_heuristic_trap", "The statement asks for the exact minimum penalty; the minimum cut has no greedy shortcut.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
