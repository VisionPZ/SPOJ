#!/usr/bin/env python3
import heapq
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    candidate = parent / "skills" / "spoj" / "tools"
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

NODE_LIMIT = 20000
CASE_LIMIT = 30
MAX_INPUT_TARGET = 7199823
MAX_OUTPUT_TARGET = 441


def path_cover(node_count, sources, targets):
    indegree = [0] * node_count
    outdegree = [0] * node_count
    adjacency = [[] for _ in range(node_count)]
    for source, target in zip(sources, targets):
        outdegree[source] += 1
        indegree[target] += 1
        adjacency[source].append((target << 1) | 1)
        adjacency[target].append(source << 1)
    degree = [indegree[node] + outdegree[node] for node in range(node_count)]
    supply = [0] * node_count
    demand = [0] * node_count
    base = 0
    for node in range(node_count):
        difference = indegree[node] - outdegree[node]
        if difference > 0:
            supply[node] = difference
        elif difference < 0:
            demand[node] = -difference
            base -= difference
    queue = [node for node in range(node_count) if degree[node] <= 1]
    removed = bytearray(node_count)
    matched = 0
    cursor = 0
    while cursor < len(queue):
        node = queue[cursor]
        cursor += 1
        if removed[node] or degree[node] > 1:
            continue
        parent = -1
        parent_bit = 0
        for coded in adjacency[node]:
            other = coded >> 1
            if not removed[other]:
                parent = other
                parent_bit = coded & 1
                break
        pair = supply[node] if supply[node] < demand[node] else demand[node]
        matched += pair
        left_supply = supply[node] - pair
        left_demand = demand[node] - pair
        removed[node] = 1
        if parent >= 0:
            degree[parent] -= 1
            if parent_bit:
                supply[parent] += left_supply
            else:
                demand[parent] += left_demand
            if degree[parent] <= 1 and not removed[parent]:
                queue.append(parent)
    return base - matched


def naive_answer(node_count, sources, targets):
    indegree = [0] * node_count
    outdegree = [0] * node_count
    for source, target in zip(sources, targets):
        outdegree[source] += 1
        indegree[target] += 1
    total = 0
    for node in range(node_count):
        surplus = indegree[node] - outdegree[node]
        if surplus > 0:
            total += surplus
    return total


def oracle(text):
    tokens = list(map(int, text.split()))
    case_count = tokens[0]
    cursor = 1
    answers = []
    previous_segment = None
    previous_value = 0
    for case_index in range(1, case_count + 1):
        node_count = tokens[cursor]
        cursor += 1
        stop = cursor + 2 * (node_count - 1)
        segment = tokens[cursor:stop]
        if segment == previous_segment:
            value = previous_value
        else:
            value = path_cover(node_count, segment[0::2], segment[1::2])
            previous_segment = segment
            previous_value = value
        cursor = stop
        answers.append(f"Case {case_index}: {value}")
    return "\n".join(answers) + "\n"


def brute_answer(node_count, sources, targets):
    reverse = [[] for _ in range(node_count)]
    for index, (source, target) in enumerate(zip(sources, targets)):
        reverse[target].append((source, index))
    coverable = set()
    for start in range(node_count):
        stack = [(start, 1 << start, 0)]
        while stack:
            node, visited, mask = stack.pop()
            coverable.add(mask)
            for other, arc in reverse[node]:
                if not (visited >> other) & 1:
                    stack.append((other, visited | (1 << other), mask | (1 << arc)))
    full = (1 << (node_count - 1)) - 1
    distance = {0: 0}
    pending = deque([0])
    options = list(coverable)
    while pending:
        mask = pending.popleft()
        if mask == full:
            return distance[mask]
        for option in options:
            merged = mask | option
            if merged not in distance:
                distance[merged] = distance[mask] + 1
                pending.append(merged)
    return None


def case_text(node_count, edges):
    lines = [str(node_count)]
    lines.extend(f"{source} {target}" for source, target in edges)
    return "\n".join(lines)


def block(cases):
    return str(len(cases)) + "\n" + "\n".join(case_text(n, e) for n, e in cases) + "\n"


def shuffled_labels(rng, node_count):
    labels = list(range(node_count))
    rng.shuffle(labels)
    return labels


def chain_edges(node_count, downward, labels=None):
    order = labels if labels is not None else list(range(node_count))
    edges = []
    for index in range(node_count - 1):
        first = order[index]
        second = order[index + 1]
        edges.append((first, second) if downward else (second, first))
    return edges


def alternating_edges(node_count, labels=None):
    order = labels if labels is not None else list(range(node_count))
    edges = []
    for index in range(node_count - 1):
        first = order[index]
        second = order[index + 1]
        edges.append((first, second) if index % 2 == 0 else (second, first))
    return edges


def star_edges(node_count, outward, labels=None):
    order = labels if labels is not None else list(range(node_count))
    center = order[0]
    edges = []
    for index in range(1, node_count):
        leaf = order[index]
        edges.append((center, leaf) if outward else (leaf, center))
    return edges


def fan_edges(incoming_count, outgoing_count):
    node_count = 2 + incoming_count + outgoing_count
    edges = [(2 + index, 0) for index in range(incoming_count)]
    edges.append((0, 1))
    edges.extend((1, 2 + incoming_count + index) for index in range(outgoing_count))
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


def double_star_edges(node_count, first_hub, second_hub):
    tags = [node for node in range(node_count) if node != first_hub and node != second_hub]
    edges = [(first_hub, second_hub)]
    for index, leaf in enumerate(tags):
        hub = first_hub if index % 2 == 0 else second_hub
        edges.append((leaf, hub) if index % 3 else (hub, leaf))
    return edges


def binary_edges(node_count):
    edges = []
    for index in range(1, node_count):
        parent = (index - 1) // 2
        edges.append((parent, index) if index % 2 == 1 else (index, parent))
    return edges


def random_edges(rng, node_count):
    labels = shuffled_labels(rng, node_count)
    edges = []
    for index in range(1, node_count):
        parent = rng.randrange(index)
        first, second = labels[parent], labels[index]
        edges.append((first, second) if rng.random() < 0.5 else (second, first))
    return edges


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        roll = rng.random()
        if roll < 0.6:
            node_count = rng.randint(2, 8)
        elif roll < 0.87:
            node_count = rng.randint(9, 40)
        elif roll < 0.97:
            node_count = rng.randint(41, 200)
        else:
            node_count = rng.randint(201, 1500)
        shape = rng.random()
        if shape < 0.55:
            edges = random_edges(rng, node_count)
        elif shape < 0.7:
            edges = alternating_edges(node_count, shuffled_labels(rng, node_count))
        elif shape < 0.85:
            edges = star_edges(node_count, rng.random() < 0.5, shuffled_labels(rng, node_count))
        else:
            edges = chain_edges(node_count, rng.random() < 0.5, shuffled_labels(rng, node_count))
        cases.append((node_count, edges))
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
    edges.append((heapq.heappop(leaves), heapq.heappop(leaves)))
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
        chunk = 30
        for start in range(0, len(cases), chunk):
            yield f"n{node_count}_{start // chunk:03d}", block(cases[start:start + chunk])


assert oracle(SAMPLE) == SAMPLE_OUT

check_rng = random.Random(20260717)
for _ in range(120):
    sample_nodes = check_rng.randint(1, 6)
    sample_edges = []
    for index in range(1, sample_nodes):
        parent = check_rng.randrange(index)
        if check_rng.random() < 0.5:
            sample_edges.append((parent, index))
        else:
            sample_edges.append((index, parent))
    labels = shuffled_labels(check_rng, sample_nodes)
    sample_edges = [(labels[a], labels[b]) for a, b in sample_edges]
    check_sources = [a for a, b in sample_edges]
    check_targets = [b for a, b in sample_edges]
    expected = brute_answer(sample_nodes, check_sources, check_targets) if sample_nodes > 1 else 0
    assert path_cover(sample_nodes, check_sources, check_targets) == expected

assert path_cover(6, [2, 3, 0, 1, 1], [0, 0, 1, 4, 5]) == 2
assert path_cover(4, [2, 1, 1], [0, 0, 3]) == 3
assert path_cover(5, [0, 1, 2, 3], [1, 2, 3, 4]) == 1
assert path_cover(4, [1, 2, 3], [0, 0, 0]) == 3
assert path_cover(1, [], []) == 0

trap_cases = [
    (6, [(0, 4), (0, 5), (1, 0), (2, 1), (3, 1)]),
    fan_edges(2, 2),
    fan_edges(3, 3),
    fan_chain_edges(4, 5, 4),
    fan_chain_edges(5, 7, 3),
]
for trap_nodes, trap_edges in trap_cases:
    trap_sources = [a for a, b in trap_edges]
    trap_targets = [b for a, b in trap_edges]
    assert naive_answer(trap_nodes, trap_sources, trap_targets) > path_cover(
        trap_nodes, trap_sources, trap_targets
    )

max_chain_text = block(
    [(NODE_LIMIT, chain_edges(NODE_LIMIT, True)) for _ in range(CASE_LIMIT)]
)
max_star_text = block([(NODE_LIMIT, star_edges(NODE_LIMIT, False)) for _ in range(CASE_LIMIT)])
assert len(max_chain_text.encode("utf-8")) * 10 >= MAX_INPUT_TARGET * 9
assert len(oracle(max_star_text).encode("utf-8")) == MAX_OUTPUT_TARGET

suite = Suite(
    "PK11I",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=MAX_INPUT_TARGET,
    max_output_bytes=MAX_OUTPUT_TARGET,
)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([(2, [(0, 1)]), (2, [(1, 0)]), (3, [(0, 1), (1, 2)]), (3, [(2, 1), (1, 0)])]),
    block([(3, [(0, 1), (0, 2)]), (3, [(1, 0), (2, 0)]), (4, [(1, 0), (2, 0), (3, 0)])]),
    block([(4, [(0, 1), (0, 2), (0, 3)]), (4, [(1, 0), (2, 1), (3, 1)])]),
    block([(2, [(0, 1)])] * 30),
    block([(2, [(1, 0)]), (2, [(0, 1)])] * 15),
    block([(5, [(0, 1), (1, 2), (2, 3), (3, 4)]), (5, [(4, 3), (3, 2), (2, 1), (1, 0)])]),
    block([(1, []), (2, [(0, 1)]), (2, [(1, 0)])]),
])
suite.add_many("03_boundary", [
    block([(1, []), (2, [(0, 1)]), (3, [(0, 1), (1, 2)]), (NODE_LIMIT - 1, chain_edges(NODE_LIMIT - 1, True))]),
    block([(NODE_LIMIT, chain_edges(NODE_LIMIT, False))]),
    block([(2, [(0, 1)]), (2, [(1, 0)]), (19999, star_edges(19999, False))]),
    block([(3, [(0, 1), (1, 2)]), (19999, alternating_edges(19999))]),
])
suite.add_many("04_structured", [
    block([(60, chain_edges(60, True)), (60, chain_edges(60, False))]),
    block([(60, alternating_edges(60)), (60, star_edges(60, True)), (60, star_edges(60, False))]),
    block([broom_edges(20, 40, True), broom_edges(20, 40, False)]),
    block([(63, binary_edges(63)), (127, binary_edges(127))]),
    block([serial_fans_edges(4, 3, 2), serial_fans_edges(9, 2, 2)]),
    block([(node_count, star_edges(node_count, True)) for node_count in range(12, 18)]),
    block([(node_count, chain_edges(node_count, False)) for node_count in range(30, 36)]),
])
suite.add_many("05_adversarial", [
    block([fan_edges(2, 2), fan_edges(3, 3), fan_edges(4, 1)]),
    block([fan_edges(5, 5), fan_edges(4, 6), fan_edges(6, 4)]),
    block([fan_edges(9999, 9999)]),
    block([fan_chain_edges(4, 5, 4), fan_chain_edges(3, 8, 3)]),
    block([fan_chain_edges(999, 3, 999)]),
    block([serial_fans_edges(5, 4, 3), serial_fans_edges(6, 2, 2)]),
    block([serial_fans_edges(999, 2, 2)]),
    block([broom_edges(5000, 5000, True), broom_edges(5000, 5000, False)]),
])
suite.random_cases(random_block, seeds=32, per_seed=30)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "chain", max_chain_text)
suite.add("09_max_output", "star", max_star_text)
suite.add_many("10_format", [
    "2\r\n4\r\n0 1\r\n1 2\r\n1 3\r\n5\r\n0 1\r\n1 2\r\n1 3\r\n0 4\r\n",
    "  2\n4\n0 1\n1    2\n1 3\n5\n0 1\n1 2\n1 3\n0 4\n",
    "  2\n\n\n4\n0   1\n 1  2\n1 3\n\n5\n0 1\n1 2\n1 3\n0 4\n\n",
    "1\n4\n0 1\n1 2\n2 3\n",
    "2\n4\n0\t1\n1\t2\n1\t3\n5\n0\t1\n1\t2\n1\t3\n0\t4\n",
    "1\n4\n0 1\n1 2\n1 3\n0 4\n",
])
suite.add_many("11_state", [
    block([(6, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5)])] * 30),
    block([(2, [(0, 1)]), (NODE_LIMIT, chain_edges(NODE_LIMIT, True)),
           (2, [(1, 0)]), (NODE_LIMIT, star_edges(NODE_LIMIT, False)),
           (3, [(0, 1), (0, 2)]), (NODE_LIMIT, alternating_edges(NODE_LIMIT)),
           (4, [(1, 0), (2, 0), (3, 0)]), (NODE_LIMIT, chain_edges(NODE_LIMIT, False))]),
    block([(7, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5), (4, 6)])] * 30),
])
suite.add_many("12_numeric", [
    block([(NODE_LIMIT, star_edges(NODE_LIMIT, False))]),
    block([(NODE_LIMIT, star_edges(NODE_LIMIT, True)), (NODE_LIMIT, chain_edges(NODE_LIMIT, True))]),
    block([fan_edges(9998, 9999)]),
    block([(2, [(0, 1)]), (3, [(0, 1), (0, 2)]), (4, [(0, 1), (0, 2), (0, 3)])] * 10),
    block([(NODE_LIMIT, star_edges(NODE_LIMIT, False, [0] + list(range(NODE_LIMIT - 1, 0, -1))))]),
])
suite.add("13_long_run", "alternating", block(
    [(NODE_LIMIT, alternating_edges(NODE_LIMIT)) for _ in range(12)]
))
suite.add("14_extreme", "double_star", block(
    [(NODE_LIMIT, double_star_edges(NODE_LIMIT, 19999, 19998)) for _ in range(12)]
))
suite.add_many("15_envelope", [
    "1\n4\n0\t1\n1 2\n2 3\n",
    "2\n2\n00 01\n2\n0001 0000\n",
    "1\n4\n1    2\n2\t3\n3 0\n",
    "2\r\n3\r\n0 1\r\n1 2\r\n3\r\n2 1\r\n1 0\r\n",
    "1\n5\n4 3\n3 2\n2 1\n1 0\n",
])
suite.add("16_recursion", "deep_chain", block([(NODE_LIMIT, chain_edges(NODE_LIMIT, True))]))
suite.add("17_memory", "star_heap", block([(NODE_LIMIT, star_edges(NODE_LIMIT, False, [19999] + list(range(19999))))]))
suite.skip("18_precision", "The answer is an integer path count, so rounding and precision cannot arise.")
suite.skip("19_collision", "Node identifiers are small integers indexed directly, so hash collisions cannot occur.")
suite.add_many("20_heuristic_trap", [
    block([(6, [(2, 0), (3, 0), (0, 1), (1, 4), (1, 5)])]),
    block([fan_edges(2, 2), fan_edges(3, 3), fan_edges(4, 4)]),
    block([fan_chain_edges(4, 5, 4), fan_chain_edges(5, 7, 3)]),
    block([fan_chain_edges(9, 9, 9), fan_chain_edges(7, 4, 11)]),
    block([fan_edges(9, 9), fan_chain_edges(20, 6, 20)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
