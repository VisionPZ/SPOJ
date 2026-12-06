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

SAMPLE = """2
4
0 1
1 2
1 3
5
0 1
1 2
1 3
0 4
"""
SAMPLE_OUT = """Case 1: 2
Case 2: 3
"""


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for case_index in range(1, case_count + 1):
        node_count = tokens[cursor]
        cursor += 1
        edges = []
        for _ in range(node_count - 1):
            source = tokens[cursor]
            target = tokens[cursor + 1]
            cursor += 2
            edges.append((source, target))
        answers.append(f"Case {case_index}: {flow_answer(node_count, edges)}")
    return "\n".join(answers) + "\n"


def flow_answer(node_count, edges):
    outdeg = [0] * node_count
    indeg = [0] * node_count
    edge_total = 2 * (node_count - 1)
    head = [-1] * node_count
    edge_to = [0] * edge_total
    edge_next = [0] * edge_total
    edge_down = [0] * edge_total
    cursor = 0
    for source, target in edges:
        outdeg[source] += 1
        indeg[target] += 1
        edge_to[cursor] = target
        edge_down[cursor] = 1
        edge_next[cursor] = head[source]
        head[source] = cursor
        cursor += 1
        edge_to[cursor] = source
        edge_down[cursor] = 0
        edge_next[cursor] = head[target]
        head[target] = cursor
        cursor += 1
    base = 0
    for node in range(node_count):
        difference = outdeg[node] - indeg[node]
        if difference > 0:
            base += difference
    parent = [-2] * node_count
    parent_down = [0] * node_count
    order = [0] * node_count
    parent[0] = -1
    order[0] = 0
    count = 1
    scan = 0
    while scan < count:
        node = order[scan]
        scan += 1
        edge = head[node]
        while edge >= 0:
            other = edge_to[edge]
            if parent[other] == -2:
                parent[other] = node
                parent_down[other] = edge_down[edge]
                order[count] = other
                count += 1
            edge = edge_next[edge]
    up_supply = [0] * node_count
    down_demand = [0] * node_count
    matched = 0
    for position in range(count - 1, -1, -1):
        node = order[position]
        supply = indeg[node] - outdeg[node]
        if supply < 0:
            supply = 0
        demand = outdeg[node] - indeg[node]
        if demand < 0:
            demand = 0
        edge = head[node]
        while edge >= 0:
            other = edge_to[edge]
            if parent[other] == node:
                if edge_down[edge]:
                    demand += down_demand[other]
                else:
                    supply += up_supply[other]
            edge = edge_next[edge]
        pair = supply if supply < demand else demand
        matched += pair
        if parent[node] >= 0:
            if parent_down[node]:
                down_demand[node] = demand - pair
            else:
                up_supply[node] = supply - pair
    return base - matched


def case_text(node_count, edges):
    lines = [str(node_count)]
    lines.extend(f"{source} {target}" for source, target in edges)
    return "\n".join(lines)


def block(cases):
    return str(len(cases)) + "\n" + "\n".join(case_text(n, e) for n, e in cases) + "\n"


def chain_edges(node_count, downward, labels=None):
    order = labels if labels else list(range(node_count))
    edges = []
    for index in range(node_count - 1):
        first, second = order[index], order[index + 1]
        edges.append((first, second) if downward else (second, first))
    return edges


def alternating_edges(node_count, labels=None):
    order = labels if labels else list(range(node_count))
    edges = []
    for index in range(node_count - 1):
        first, second = order[index], order[index + 1]
        edges.append((first, second) if index % 2 == 0 else (second, first))
    return edges


def star_edges(node_count, outward, labels=None):
    order = labels if labels else list(range(node_count))
    center = order[0]
    edges = []
    for index in range(1, node_count):
        leaf = order[index]
        edges.append((center, leaf) if outward else (leaf, center))
    return edges


def fan_edges(incoming_count, outgoing_count):
    node_count = 2 + incoming_count + outgoing_count
    edges = []
    for index in range(incoming_count):
        edges.append((2 + index, 0))
    edges.append((0, 1))
    for index in range(outgoing_count):
        edges.append((1, 2 + incoming_count + index))
    return node_count, edges


def fan_chain_edges(incoming_count, spine_count, outgoing_count):
    edges = [(index, index + 1) for index in range(spine_count - 1)]
    next_node = spine_count
    for _ in range(incoming_count):
        edges.append((next_node, 0))
        next_node += 1
    for _ in range(outgoing_count):
        edges.append((spine_count - 1, next_node))
        next_node += 1
    return next_node, edges


def serial_fans_edges(spine_count, incoming_count, outgoing_count):
    edges = [(index, index + 1) for index in range(spine_count - 1)]
    next_node = spine_count
    for spine in range(spine_count):
        for _ in range(incoming_count):
            edges.append((next_node, spine))
            next_node += 1
        for _ in range(outgoing_count):
            edges.append((spine, next_node))
            next_node += 1
    return next_node, edges


def broom_edges(handle_count, leaf_count, outward):
    edges = [(index, index + 1) for index in range(handle_count - 1)]
    next_node = handle_count
    for _ in range(leaf_count):
        edges.append((0, next_node) if outward else (next_node, 0))
        next_node += 1
    return next_node, edges


def binary_edges(node_count):
    edges = []
    for index in range(1, node_count):
        parent = (index - 1) // 2
        edges.append((parent, index) if index % 2 == 1 else (index, parent))
    return edges


def random_edges(rng, node_count):
    labels = list(range(node_count))
    rng.shuffle(labels)
    edges = []
    for index in range(1, node_count):
        parent = rng.randrange(index)
        first, second = labels[parent], labels[index]
        edges.append((first, second) if rng.random() < 0.5 else (second, first))
    return edges


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        roll = rng.random()
        if roll < 0.2:
            node_count = rng.randint(2, 8)
            cases.append((node_count, random_edges(rng, node_count)))
        elif roll < 0.5:
            node_count = rng.randint(2, 40)
            cases.append((node_count, random_edges(rng, node_count)))
        elif roll < 0.7:
            node_count = rng.randint(2, 250)
            cases.append((node_count, random_edges(rng, node_count)))
        elif roll < 0.85:
            cases.append(fan_edges(rng.randint(1, 12), rng.randint(1, 12)))
        elif roll < 0.93:
            node_count = rng.randint(2, 120)
            cases.append((node_count, alternating_edges(node_count)))
        else:
            cases.append(serial_fans_edges(rng.randint(2, 6), rng.randint(1, 4), rng.randint(1, 4)))
    return block(cases)


def prufer_tree(sequence, node_count):
    degree = [1] * node_count
    for value in sequence:
        degree[value] += 1
    leaves = [node for node in range(node_count) if degree[node] == 1]
    heapq.heapify(leaves)
    edges = []
    for value in sequence:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, value))
        degree[leaf] -= 1
        degree[value] -= 1
        if degree[value] == 1:
            heapq.heappush(leaves, value)
    first = heapq.heappop(leaves)
    second = heapq.heappop(leaves)
    edges.append((first, second))
    return edges


def exhaustive_blocks():
    for node_count in range(2, 6):
        if node_count == 2:
            trees = [[(0, 1)]]
        else:
            trees = [
                prufer_tree(sequence, node_count)
                for sequence in itertools.product(range(node_count), repeat=node_count - 2)
            ]
        cases = []
        for tree in trees:
            for mask in range(1 << (node_count - 1)):
                edges = [
                    (target, source) if mask >> index & 1 else (source, target)
                    for index, (source, target) in enumerate(tree)
                ]
                cases.append((node_count, edges))
        for start in range(0, len(cases), 30):
            yield f"n{node_count}_{start // 30:03d}", block(cases[start:start + 30])


assert oracle(SAMPLE) == SAMPLE_OUT
assert flow_answer(6, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5)]) == 2
assert flow_answer(4, [(2, 0), (1, 0), (1, 3)]) == 3
assert flow_answer(5, [(0, 1), (1, 2), (2, 3), (3, 4)]) == 1
assert flow_answer(4, [(1, 0), (2, 0), (3, 0)]) == 3

suite = Suite("PK11I", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([(2, [(0, 1)])]),
    block([(2, [(1, 0)])]),
    block([(3, [(0, 1), (1, 2)])]),
    block([(3, [(2, 1), (1, 0)])]),
    block([(3, [(0, 1), (0, 2)])]),
    block([(3, [(1, 0), (2, 0)])]),
    block([(4, [(0, 1), (0, 2), (0, 3)])]),
    block([(4, [(1, 0), (2, 0), (3, 0)])]),
    block([(2, [(0, 1)])] * 30),
    block([(2, [(1, 0)]), (2, [(0, 1)])] * 15),
])
suite.add_many("03_boundary", [
    block([(2, [(0, 1)]), (3, [(0, 1), (1, 2)]), (20000, chain_edges(20000, True))]),
    block([(20000, star_edges(20000, False))]),
    block([(20000, chain_edges(20000, False))]),
    block([(20000, [(0, 19999)] + chain_edges(19999, True, list(range(1, 20000))))]),
    block([(2, [(0, 1)]), (2, [(1, 0)])] * 15),
])
suite.add_many("04_structured", [
    block([(60, chain_edges(60, True))]),
    block([(60, chain_edges(60, False))]),
    block([(60, star_edges(60, True))]),
    block([(60, star_edges(60, False))]),
    block([(60, alternating_edges(60))]),
    block([broom_edges(20, 40, True)]),
    block([broom_edges(20, 40, False)]),
    block([(63, binary_edges(63))]),
    block([serial_fans_edges(4, 3, 2)]),
    block([(n, star_edges(n, True)) for n in (12, 13, 14, 15, 16, 17)]),
])
suite.add_many("05_adversarial", [
    block([fan_edges(2, 2)]),
    block([fan_edges(3, 3)]),
    block([fan_edges(5, 5)]),
    block([fan_edges(9999, 9999)]),
    block([fan_chain_edges(4, 5, 4)]),
    block([fan_chain_edges(999, 3, 999)]),
    block([serial_fans_edges(5, 4, 3)]),
    block([serial_fans_edges(999, 2, 2)]),
])
suite.random_cases(random_block, seeds=16, per_seed=30)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "chain", block([(20000, chain_edges(20000, True))] * 30))
suite.add("09_max_output", "star", block([(20000, star_edges(20000, False, [0] + list(range(19999, 0, -1))))] * 30))
suite.add_many("10_format", [
    "2\r\n4\r\n0 1\r\n1 2\r\n1 3\r\n5\r\n0 1\r\n1 2\r\n1 3\r\n0 4\r\n",
    "  2\n4\n0 1\n1    2\n1 3\n5\n0 1\n1 2\n1 3\n0 4\n",
    "  2\n\n\n4\n0   1\n 1  2\n1 3\n\n5\n0 1\n1 2\n1 3\n0 4\n\n",
    "1\n4\n0 1\n1 2\n2 3\n",
    block([(6, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5)])] * 2),
])
suite.add_many("11_state", [
    block([(6, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5)])] * 30),
    block([(2, [(0, 1)]), (20000, chain_edges(20000, True))] * 15),
    block([(7, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5), (4, 6)])] * 30),
])
suite.add_many("12_numeric", [
    block([(20000, star_edges(20000, False))] * 30),
    block([(20000, star_edges(20000, True))] * 30),
    block([(20000, chain_edges(20000, True)), (20000, star_edges(20000, True))] * 15),
    block([fan_edges(9999, 9999)] * 30),
    block([(2, [(0, 1)]), (3, [(0, 1), (0, 2)])] * 15),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
