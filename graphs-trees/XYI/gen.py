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

SAMPLE = "2\n4 4\n1 2\n2 3\n3 4\n4 1\n4 3\n1 2\n2 3\n2 4\n"

MIN_NODES = 4
MAX_NODES = 500
MAX_CASES = 200
MAX_SIMPLE_EDGES = MAX_NODES * (MAX_NODES - 1) // 2


def adjacency_of(node_count, edges):
    adjacency = [[] for _ in range(node_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    return adjacency


def reachable_count(adjacency):
    seen = [False] * len(adjacency)
    seen[0] = True
    pending = deque([0])
    reached = 1
    while pending:
        current = pending.popleft()
        for neighbour in adjacency[current]:
            if not seen[neighbour]:
                seen[neighbour] = True
                reached += 1
                pending.append(neighbour)
    return reached


def walk_arm(adjacency, start, center):
    previous = center
    current = start
    arm_length = 0
    while True:
        if current == center and arm_length > 0:
            return -1
        arm_length += 1
        forward = [neighbour for neighbour in adjacency[current] if neighbour != previous]
        if not forward:
            return arm_length if len(adjacency[current]) == 1 else -1
        if len(forward) > 1:
            return -1
        previous = current
        current = forward[0]


def classify(node_count, edges):
    if node_count < 1:
        return "NotValid"
    adjacency = adjacency_of(node_count, edges)
    if reachable_count(adjacency) != node_count or len(edges) != node_count - 1:
        return "NotValid"
    branch_nodes = [node for node in range(node_count) if len(adjacency[node]) > 2]
    leaves = [node for node in range(node_count) if len(adjacency[node]) == 1]
    if not branch_nodes:
        if len(leaves) != 2:
            return "NotValid"
        return "I" if walk_arm(adjacency, leaves[0], -1) == node_count else "NotValid"
    if len(branch_nodes) != 1:
        return "NotValid"
    center = branch_nodes[0]
    arm_count = len(adjacency[center])
    if arm_count not in (3, 4):
        return "NotValid"
    covered = 1
    for neighbour in adjacency[center]:
        arm_length = walk_arm(adjacency, neighbour, center)
        if arm_length < 0:
            return "NotValid"
        covered += arm_length
    if covered != node_count:
        return "NotValid"
    return "Y" if arm_count == 3 else "X"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        node_count = int(tokens[position])
        edge_count = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(edge_count):
            first = int(tokens[position]) - 1
            second = int(tokens[position + 1]) - 1
            position += 2
            edges.append((first, second))
        lines.append(f"Case {case_index}: {classify(node_count, edges)}")
    return "\n".join(lines) + ("\n" if lines else "")


def profile_classify(node_count, edges):
    degree = [0] * node_count
    parent = list(range(node_count))

    def root(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for first, second in edges:
        degree[first] += 1
        degree[second] += 1
        first_root = root(first)
        second_root = root(second)
        if first_root != second_root:
            parent[first_root] = second_root
    components = len({root(node) for node in range(node_count)})
    if components != 1 or len(edges) != node_count - 1:
        return "NotValid"
    branch = [value for value in degree if value > 2]
    if not branch:
        return "I"
    if len(branch) == 1 and branch[0] == 3:
        return "Y"
    if len(branch) == 1 and branch[0] == 4:
        return "X"
    return "NotValid"


def path_edges(node_count):
    return [(node, node + 1) for node in range(node_count - 1)]


def spider_edges(node_count, arm_count):
    edges = []
    next_node = 1
    remaining = node_count - 1
    for arm in range(arm_count):
        arm_length = remaining // (arm_count - arm)
        previous = 0
        for _ in range(arm_length):
            edges.append((previous, next_node))
            previous = next_node
            next_node += 1
        remaining -= arm_length
    return edges


def complete_edges(node_count):
    return [(first, second) for first in range(node_count) for second in range(first + 1, node_count)]


def cycle_edges(node_count):
    return [(node, (node + 1) % node_count) for node in range(node_count)]


def extra_edges(node_count, base_edges, rng, extra_count):
    existing = {tuple(sorted(edge)) for edge in base_edges}
    free = [(first, second) for first in range(node_count) for second in range(first + 1, node_count)
            if (first, second) not in existing]
    rng.shuffle(free)
    return base_edges + free[:extra_count]


def relabel(node_count, edges, rng):
    permutation = list(range(node_count))
    rng.shuffle(permutation)
    return [(permutation[first], permutation[second]) for first, second in edges]


def document(cases):
    lines = [str(len(cases))]
    for node_count, edges in cases:
        lines.append(f"{node_count} {len(edges)}")
        lines.extend(f"{first + 1} {second + 1}" for first, second in edges)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: NotValid\nCase 2: Y\n"

assert classify(4, path_edges(4)) == "I"
assert classify(4, spider_edges(4, 3)) == "Y"
assert classify(5, spider_edges(5, 4)) == "X"
assert classify(5, cycle_edges(5)) == "NotValid"
assert classify(6, [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)]) == "NotValid"
assert classify(6, [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5)]) == "NotValid"
assert classify(6, [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)]) == "NotValid"

for trial in range(400):
    generator = random.Random(7000 + trial)
    node_count = generator.randint(4, 9)
    edge_set = set()
    for node in range(1, node_count):
        edge_set.add((generator.randrange(node), node))
    for _ in range(generator.randint(0, 6)):
        first = generator.randrange(node_count)
        second = generator.randrange(node_count)
        if first != second:
            edge_set.add((min(first, second), max(first, second)))
    edges = sorted(edge_set)
    assert classify(node_count, edges) == profile_classify(node_count, edges), (node_count, edges)

for trial in range(200):
    generator = random.Random(8000 + trial)
    node_count = generator.randint(4, 8)
    edge_set = set()
    for _ in range(generator.randint(0, 7)):
        first = generator.randrange(node_count)
        second = generator.randrange(node_count)
        if first != second:
            edge_set.add((min(first, second), max(first, second)))
    edges = sorted(edge_set)
    assert classify(node_count, edges) == profile_classify(node_count, edges), (node_count, edges)

paw_edges = [(0, 1), (1, 2), (2, 0), (2, 3)]
assert classify(4, paw_edges) == "NotValid"
assert classify(4, complete_edges(4)) == "NotValid"
assert len(complete_edges(MAX_NODES)) == MAX_SIMPLE_EDGES

MAX_INPUT_CASES = [(MAX_NODES, complete_edges(MAX_NODES))] * 3
MAX_INPUT_CASES += [(MAX_NODES, path_edges(MAX_NODES))] * 50
MAX_INPUT_CASES += [(MAX_NODES, spider_edges(MAX_NODES, 3))] * 50
MAX_INPUT_CASES += [(MAX_NODES, spider_edges(MAX_NODES, 4))] * 49
MAX_INPUT_CASES += [(MAX_NODES, cycle_edges(MAX_NODES))] * 48
assert len(MAX_INPUT_CASES) == MAX_CASES
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT_EXPECTED.splitlines()) == MAX_CASES

MAX_OUTPUT = document([(4, paw_edges)] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("NotValid") == MAX_CASES
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 3692

suite = Suite("XYI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(4, path_edges(4))]),
    document([(4, spider_edges(4, 3))]),
    document([(5, spider_edges(5, 4))]),
    document([(4, cycle_edges(4))]),
    document([(4, complete_edges(4))]),
    document([(5, cycle_edges(5))]),
])

suite.add_many("03_boundary", [
    document([(4, path_edges(4)), (MAX_NODES, path_edges(MAX_NODES))]),
    document([(MAX_NODES, spider_edges(MAX_NODES, 3)), (MAX_NODES, spider_edges(MAX_NODES, 4))]),
    document([(MAX_NODES, complete_edges(MAX_NODES)), (MAX_NODES, cycle_edges(MAX_NODES))]),
    document([(4, [(0, 3), (3, 1), (1, 2), (2, 0)])]),
])

shuffled_rng = random.Random(6101)
suite.add_many("04_structured", [
    document([(MAX_NODES, path_edges(MAX_NODES))]),
    document([(MAX_NODES, [(second, first) for first, second in spider_edges(MAX_NODES, 3)])]),
    document([(200, complete_edges(200))]),
    document([(MAX_NODES, relabel(MAX_NODES, path_edges(MAX_NODES), shuffled_rng))]),
    document([(MAX_NODES, [(node, MAX_NODES - 1 - node) for node in range(MAX_NODES // 2)]
              + [(index, index + 1) for index in range(MAX_NODES // 2, MAX_NODES - 1)])]),
    document([(10, complete_edges(5) + [(first + 5, second + 5) for first, second in complete_edges(5)]
              + [(0, 5)])]),
])

double_star = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)] + \
    [(node, node + 1) for node in range(5, MAX_NODES - 1)]
five_arms = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5)] + \
    [(node - 1, node) for node in range(6, MAX_NODES)]
theta = [(0, 1)] + [(node, node + 1) for node in range(1, 150)] + [(150, 0)] + \
    [(node, node + 1) for node in range(150, 300)] + [(300, 0)] + \
    [(node, node + 1) for node in range(300, 400)] + [(400, 0)]
lollipop = cycle_edges(250) + [(0, node) for node in range(250, MAX_NODES)]
barbell = cycle_edges(100) + [(300 + node, 300 + (node + 1) % 200) for node in range(200)] + [(0, 300)]
suite.add_many("05_adversarial", [
    document([(MAX_NODES, [(second, first) for first, second in complete_edges(MAX_NODES)])]),
    document([(MAX_NODES, double_star)]),
    document([(MAX_NODES, five_arms)]),
    document([(401, theta)]),
    document([(MAX_NODES, lollipop)]),
    document([(MAX_NODES, barbell)]),
])


def random_block(generator, count):
    cases = []
    for _ in range(count):
        kind = generator.randrange(6)
        node_count = generator.randint(MIN_NODES, 40)
        if kind == 0:
            edges = path_edges(node_count)
        elif kind == 1:
            edges = spider_edges(node_count, 3)
        elif kind == 2:
            node_count = generator.randint(5, 40)
            edges = spider_edges(node_count, 4)
        elif kind == 3:
            edges = [(generator.randrange(node), node) for node in range(1, node_count)]
        elif kind == 4:
            node_count = generator.randint(4, 12)
            edges = complete_edges(node_count)
        else:
            edges = extra_edges(node_count, cycle_edges(node_count), generator, generator.randint(0, 3))
        cases.append((node_count, relabel(node_count, edges, generator)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=12)


def four_node_blocks():
    pairs = [(first, second) for first in range(4) for second in range(first + 1, 4)]
    graphs = []
    for mask in range(1 << len(pairs)):
        edges = [pair for index, pair in enumerate(pairs) if mask >> index & 1]
        if len(edges) < 3:
            continue
        if reachable_count(adjacency_of(4, edges)) != 4:
            continue
        graphs.append(edges)
    for index in range(0, len(graphs), 8):
        yield f"n4_{index:02d}", document([(4, edges) for edges in graphs[index:index + 8]])


def prufer_tree(sequence, node_count):
    degree = [1] * node_count
    for value in sequence:
        degree[value] += 1
    edges = []
    for value in sequence:
        leaf = min(node for node in range(node_count) if degree[node] == 1)
        edges.append((leaf, value))
        degree[leaf] -= 1
        degree[value] -= 1
    remaining = [node for node in range(node_count) if degree[node] == 1]
    edges.append((remaining[0], remaining[1]))
    return edges


def five_node_blocks():
    trees = [prufer_tree(sequence, 5) for sequence in itertools.product(range(5), repeat=3)]
    for index in range(0, len(trees), 10):
        yield f"n5_{index:03d}", document([(5, edges) for edges in trees[index:index + 10]])


suite.exhaustive_cases(four_node_blocks)
suite.exhaustive_cases(five_node_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_hundred_invalid", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", SAMPLE.replace(" ", "\t"), raw=True)
suite.add("10_format", "spare_spaces",
          "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n")), raw=True)
suite.add("10_format", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n", raw=True)

state_y = spider_edges(7, 3)
state_x = spider_edges(9, 4)
state_i = path_edges(8)
state_bad = paw_edges
suite.add_many("11_state", [
    document([(7, state_y)] * 50),
    document([(7, state_y), (9, state_x), (8, state_i), (4, state_bad)] * 40),
    document([(9, state_x), (9, state_x), (9, state_x), (7, state_y), (7, state_y), (7, state_y)] * 20),
    document([(8, state_i), (7, state_y), (8, state_i), (9, state_x), (8, state_i), (4, state_bad)] * 25),
])

suite.add_many("12_numeric", [
    document([(MAX_NODES, complete_edges(MAX_NODES))]),
    document([(4, path_edges(4)), (4, spider_edges(4, 3))]),
    document([(4, path_edges(4)), (4, complete_edges(4)), (5, cycle_edges(5))] * 66 + [(4, paw_edges)] * 2),
])

suite.add_many("13_long_run", [
    document([(MAX_NODES, path_edges(MAX_NODES))] * MAX_CASES),
    document([(MAX_NODES, complete_edges(MAX_NODES)),
              (MAX_NODES, spider_edges(MAX_NODES, 3)),
              (MAX_NODES, spider_edges(MAX_NODES, 4))]),
])

extreme_cases = [(MAX_NODES, complete_edges(MAX_NODES))] * 2
for index in range(MAX_CASES - 2):
    if index % 2 == 0:
        extreme_cases.append((MAX_NODES, spider_edges(MAX_NODES, 3)))
    else:
        extreme_cases.append((MAX_NODES, [(second, first) for first, second in path_edges(MAX_NODES)]))
suite.add("14_extreme", "combined_maxima", document(extreme_cases))

suite.add("15_envelope", "no_trailing_newline",
          document([(6, spider_edges(6, 3)), (7, path_edges(7))]).rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf",
          document([(5, spider_edges(5, 4))]).replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs",
          document([(6, cycle_edges(6))]).replace(" ", "\t"), raw=True)
suite.add("15_envelope", "leading_zeros",
          "\n".join("0" * 14 + line if line else line
                    for line in document([(5, spider_edges(5, 4))]).split("\n")), raw=True)
suite.add("15_envelope", "blank_only_separators",
          "\n \n  \n" + document([(4, path_edges(4))]).replace("\n", "\n \n") + " \n", raw=True)

suite.add("16_recursion", "longest_chain",
          document([(MAX_NODES, [(second, first) for first, second in reversed(path_edges(MAX_NODES))])]))
suite.add("17_memory", "matrix_max", document([(MAX_NODES, relabel(MAX_NODES, complete_edges(MAX_NODES), shuffled_rng))]))
suite.skip("18_precision", "Every value is an integer node id or edge count; the statement has no floating-point quantity to round.")
suite.skip("19_collision", "The solution indexes degrees by node id in a dense array and never hashes a key, so no colliding key set exists.")
suite.skip("20_heuristic_trap", "The statement asks for an exact classification by degree shape; there is no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
