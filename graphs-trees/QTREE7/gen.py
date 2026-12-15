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

MAX_NODES = 100000
MAX_OPS = 100000
EXTREME = 10 ** 9

SAMPLE = """5
1 2
1 3
1 4
1 5
0 1 1 1 1
1 2 3 4 5
3
0 1
1 1
0 1
"""

SAMPLE_TWO = """7
1 2
1 3
2 4
2 5
3 6
3 7
0 0 0 0 0 0 0
1 2 3 4 5 6 7
4
0 1
1 1
0 2
0 3
"""


def oracle(text):
    tokens = text.split()
    position = 0
    node_count = int(tokens[position])
    position += 1
    adjacency = [[] for _ in range(node_count + 1)]
    for _ in range(node_count - 1):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        adjacency[first].append(second)
        adjacency[second].append(first)
    color = [0] * (node_count + 1)
    for node in range(1, node_count + 1):
        color[node] = int(tokens[position])
        position += 1
    weight = [0] * (node_count + 1)
    for node in range(1, node_count + 1):
        weight[node] = int(tokens[position])
        position += 1
    operation_count = int(tokens[position])
    position += 1
    component = [-1] * (node_count + 1)
    heaps = []
    dirty = True
    answers = []

    def rebuild():
        for node in range(1, node_count + 1):
            component[node] = -1
        heaps.clear()
        for start in range(1, node_count + 1):
            if component[start] != -1:
                continue
            component_color = color[start]
            component[start] = len(heaps)
            stack = [start]
            members = []
            while stack:
                node = stack.pop()
                members.append(node)
                for neighbor in adjacency[node]:
                    if component[neighbor] == -1 and color[neighbor] == component_color:
                        component[neighbor] = len(heaps)
                        stack.append(neighbor)
            heap = [(-weight[node], node) for node in members]
            heapq.heapify(heap)
            heaps.append(heap)

    for _ in range(operation_count):
        kind = int(tokens[position])
        node = int(tokens[position + 1])
        position += 2
        if kind == 0:
            if dirty:
                rebuild()
                dirty = False
            heap = heaps[component[node]]
            while -heap[0][0] != weight[heap[0][1]]:
                heapq.heappop(heap)
            answers.append(str(-heap[0][0]))
        elif kind == 1:
            color[node] ^= 1
            dirty = True
        else:
            weight[node] = int(tokens[position])
            position += 1
            if not dirty:
                heapq.heappush(heaps[component[node]], (-weight[node], node))
    return "\n".join(answers) + "\n" if answers else ""


assert oracle(SAMPLE) == "1\n5\n"
assert oracle(SAMPLE_TWO) == "7\n5\n7\n"
assert oracle("1\n0\n5\n1\n0 1\n") == "5\n"
assert oracle("1\n1\n-3\n3\n0 1\n1 1\n0 1\n") == "-3\n-3\n"
assert oracle("2\n1 2\n0 0\n4 9\n2\n0 1\n0 2\n") == "9\n9\n"
assert oracle("2\n1 2\n0 1\n4 9\n2\n0 1\n0 2\n") == "4\n9\n"


def case_text(node_count, edges, colors, weights, operations):
    lines = [str(node_count)]
    lines.extend(f"{first} {second}" for first, second in edges)
    lines.append(" ".join(map(str, colors)))
    lines.append(" ".join(map(str, weights)))
    lines.append(str(len(operations)))
    lines.extend(" ".join(map(str, operation)) for operation in operations)
    return "\n".join(lines) + "\n"


def path_tree(node_count):
    return [(node - 1, node) for node in range(2, node_count + 1)]


def star_tree(node_count):
    return [(1, node) for node in range(2, node_count + 1)]


def binary_tree(node_count):
    return [(node // 2, node) for node in range(2, node_count + 1)]


def random_tree(rng, node_count):
    return [(rng.randint(1, node - 1), node) for node in range(2, node_count + 1)]


def mixed_operations(rng, node_count, operation_count, toggle_share, weight_share):
    operations = []
    for _ in range(operation_count):
        roll = rng.random()
        node = rng.randint(1, node_count)
        if roll < toggle_share:
            operations.append((1, node))
        elif roll < toggle_share + weight_share:
            operations.append((2, node, rng.choice([-EXTREME, EXTREME, rng.randint(-EXTREME, EXTREME)])))
        else:
            operations.append((0, node))
    return operations


def max_input_document():
    edges = [(MAX_NODES, node) for node in range(1, MAX_NODES)]
    colors = [1] * MAX_NODES
    weights = [-EXTREME] * MAX_NODES
    operations = [(2, MAX_NODES, -EXTREME) for _ in range(MAX_OPS)]
    return case_text(MAX_NODES, edges, colors, weights, operations)


def max_output_document():
    edges = star_tree(MAX_NODES)
    colors = [0] * MAX_NODES
    weights = [-EXTREME] * MAX_NODES
    operations = [(0, 1) for _ in range(MAX_OPS)]
    return case_text(MAX_NODES, edges, colors, weights, operations)


def random_document(rng, count):
    node_count = rng.randint(1, 120)
    shape = rng.randrange(4)
    if node_count == 1 or shape == 3:
        edges = random_tree(rng, node_count) if node_count > 1 else []
    elif shape == 0:
        edges = path_tree(node_count)
    elif shape == 1:
        edges = star_tree(node_count)
    else:
        edges = binary_tree(node_count)
    colors = [rng.randint(0, 1) for _ in range(node_count)]
    weights = [rng.choice([-EXTREME, EXTREME, rng.randint(-EXTREME, EXTREME)])
               for _ in range(node_count)]
    operation_count = rng.randint(1, 120)
    operations = mixed_operations(rng, node_count, operation_count,
                                  rng.choice([0.2, 0.5, 0.8]), rng.choice([0.1, 0.3]))
    return case_text(node_count, edges, colors, weights, operations)


MAX_INPUT = max_input_document()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = max_output_document()
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_INPUT_EXPECTED == ""
assert MAX_OUTPUT_EXPECTED.count("\n") == MAX_OPS

suite = Suite("QTREE7", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text(1, [], [0], [5], [(0, 1)]),
    case_text(1, [], [1], [-5], [(1, 1), (0, 1), (1, 1), (0, 1), (2, 1, -7), (0, 1)]),
    case_text(2, [(1, 2)], [0, 1], [1, 2], [(0, 1), (1, 1), (0, 2), (1, 1), (0, 1)]),
    case_text(3, [(1, 2), (2, 3)], [0, 0, 1], [-5, 0, 5],
              [(1, 2), (0, 2), (1, 2), (0, 1), (0, 3)]),
])
suite.add_many("03_boundary", [
    case_text(MAX_NODES, path_tree(MAX_NODES), [0] * MAX_NODES, [1] * MAX_NODES, [(0, MAX_NODES)]),
    case_text(MAX_NODES, star_tree(MAX_NODES), [0] * MAX_NODES, [1] * MAX_NODES,
              [(1, 1), (0, 2)]),
    case_text(2, [(1, 2)], [1, 1], [EXTREME, -EXTREME], [(0, 2), (1, 1), (0, 2)]),
    case_text(MAX_NODES, binary_tree(MAX_NODES), [1] * MAX_NODES, [-1] * MAX_NODES,
              [(1, MAX_NODES), (0, MAX_NODES), (2, MAX_NODES, EXTREME), (0, MAX_NODES)]),
])
suite.add_many("04_structured", [
    SAMPLE_TWO,
    case_text(1000, path_tree(1000), [node % 2 for node in range(1, 1001)], list(range(1, 1001)),
              [(0, node) for node in range(1, 1001)]),
    case_text(1000, star_tree(1000), [0] * 1000, list(range(1, 1001)),
              [(1, node) for node in range(1, 11)] + [(0, node) for node in range(1, 101)]),
    case_text(1000, binary_tree(1000), [1] * 1000, list(range(1000, 0, -1)),
              [(1, node * 37 % 1000 + 1) for node in range(50)] +
              [(0, node) for node in range(1, 101)]),
    case_text(1000, path_tree(1000), [0] * 1000, [EXTREME] * 1000,
              [(1, node) for node in range(2, 1001, 2)] + [(0, 1), (0, 500), (0, 1000)]),
    case_text(1000, path_tree(1000), [1 if node % 3 == 0 else 0 for node in range(1, 1001)],
              [node * node % 1000003 for node in range(1, 1001)],
              [(0, node) for node in range(1, 1001, 7)]),
])
generator = random.Random(20261214)
suite.add_many("05_adversarial", [
    case_text(2000, star_tree(2000), [0] * 2000, [1] * 2000,
              mixed_operations(generator, 2000, 2000, 0.5, 0.2)),
    case_text(2000, path_tree(2000), [0] * 2000, [1] * 2000,
              mixed_operations(generator, 2000, 2000, 0.5, 0.2)),
    case_text(2000, binary_tree(2000), [1] * 2000, [1] * 2000,
              mixed_operations(generator, 2000, 2000, 0.7, 0.1)),
    case_text(MAX_NODES, path_tree(MAX_NODES), [0] * MAX_NODES,
              [-node for node in range(1, MAX_NODES + 1)],
              [(1, 1), (1, MAX_NODES)] +
              [(0, index) for index in range(1, MAX_NODES + 1, 977)]),
])
suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    sequences_by_size = {
        1: [
            [(0, 1)],
            [(0, 1), (1, 1), (0, 1)],
            [(2, 1, 7), (0, 1)],
        ],
        2: [
            [(0, 1)],
            [(0, 2), (1, 1), (0, 2)],
            [(1, 2), (0, 1), (0, 2)],
            [(2, 2, 7), (0, 1), (0, 2)],
        ],
        3: [
            [(0, 1)],
            [(0, 3), (1, 3), (0, 3)],
            [(1, 2), (0, 1), (0, 3)],
            [(2, 3, 7), (0, 2), (1, 1), (0, 3)],
        ],
    }
    for node_count in (1, 2, 3):
        if node_count == 1:
            edges_options = [[]]
        elif node_count == 2:
            edges_options = [[(1, 2)]]
        else:
            edges_options = [[(1, 2), (2, 3)], [(1, 2), (1, 3)]]
        for edges in edges_options:
            for mask in range(1 << node_count):
                colors = [(mask >> offset) & 1 for offset in range(node_count)]
                weights = [offset * 5 - 3 for offset in range(1, node_count + 1)]
                for sequence in sequences_by_size[node_count]:
                    yield f"g{index:03d}", case_text(node_count, edges, colors, weights, sequence)
                    index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "star_weight_sweep", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "star_all_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2 \n 2  3 \n 0  0  0 \n 5  6  7 \n 3 \n 0  1 \n 1  2 \n 0  3 \n",
    "2\r\n1\t2\r\n0\t1\r\n4\t9\r\n3\r\n0\t1\r\n1\t2\r\n0\t1\r\n",
    "0003\n0001 0002\n0002 0003\n0000 0000 0000\n0005 0006 0007\n0002\n0000 0001\n0001\n0003\n",
])
suite.add_many("11_state", [
    case_text(5, path_tree(5), [0] * 5, [1, 2, 3, 4, 5],
              [(1, 3), (1, 3), (0, 3), (1, 3), (0, 3), (1, 3), (0, 3)]),
    case_text(6, [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6)], [0, 0, 0, 1, 1, 1], [1] * 6,
              [(0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5)]),
    case_text(3, path_tree(3), [1, 0, 1], [10, -10, 20],
              [(0, 2), (1, 2), (0, 2), (2, 2, 30), (0, 2), (1, 2), (0, 2)]),
    case_text(4, [(1, 2), (2, 3), (3, 4)], [0, 1, 0, 1], [4, 3, 2, 1],
              [(0, 1), (1, 1), (0, 1), (1, 1), (0, 1), (2, 1, -100), (0, 1)]),
])
suite.add_many("12_numeric", [
    case_text(MAX_NODES, path_tree(MAX_NODES), [0] * MAX_NODES, [-EXTREME] * MAX_NODES,
              [(0, MAX_NODES)]),
    case_text(1, [], [1], [-EXTREME], [(0, 1), (1, 1), (0, 1), (2, 1, EXTREME), (0, 1)]),
    case_text(MAX_NODES, star_tree(MAX_NODES), [0] * MAX_NODES, [EXTREME] * MAX_NODES,
              [(1, 1), (2, 1, -EXTREME), (0, 2), (2, 2, EXTREME), (0, 1)]),
])
suite.add("13_long_run", "path_query_sweep", case_text(
    MAX_NODES, path_tree(MAX_NODES), [index % 2 for index in range(MAX_NODES)],
    [(index * 7919) % (2 * EXTREME + 1) - EXTREME for index in range(MAX_NODES)],
    [(1, (index * 37) % MAX_NODES + 1) if index % 5000 == 0
     else (0, (index * 104729) % MAX_NODES + 1) for index in range(MAX_OPS)]))
suite.add("14_extreme", "combined_maxima", case_text(
    MAX_NODES, binary_tree(MAX_NODES), [1 if index % 3 == 0 else 0 for index in range(MAX_NODES)],
    [EXTREME if index % 2 == 0 else -EXTREME for index in range(MAX_NODES)],
    [(2, index * 7919 % MAX_NODES + 1, EXTREME if index % 2 == 0 else -EXTREME)
     if index % 4000 == 1 else (0, index * 104729 % MAX_NODES + 1)
     for index in range(MAX_OPS)]))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n0 0\n5 6\n2\n0 1\n1 2", raw=True)
suite.add("15_envelope", "tabs_crlf", "\t2\r\n\r\n1\t2\r\n1\t0\r\n-5\t6\r\n3\r\n0\t1\r\n1\t2\r\n0\t1\r\n")
suite.add("16_recursion", "deepest_path", case_text(
    MAX_NODES, path_tree(MAX_NODES), [0] * MAX_NODES, list(range(MAX_NODES)),
    [(0, MAX_NODES), (1, 1), (0, MAX_NODES)]))
suite.add("17_memory", "largest_star", case_text(
    MAX_NODES, star_tree(MAX_NODES), [0] * MAX_NODES, [EXTREME] * MAX_NODES, [(0, 1)]))
suite.skip("18_precision",
           "every value is an integer weight and the statement has no floating-point arithmetic")
suite.skip("19_collision",
           "node labels and weights are compared directly, with no hashing anywhere")
suite.skip("20_heuristic_trap",
           "the component maximum is exact, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
