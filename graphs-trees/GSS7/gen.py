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

SAMPLE = "5\n-3 -2 1 2 3\n1 2\n2 3\n1 4\n4 5\n3\n1 2 5\n2 3 4 2\n1 2 5\n"


def document(node_count, values, edges, operations):
    chunks = [str(node_count) + "\n", " ".join(map(str, values)) + "\n"]
    chunks.extend(f"{first} {second}\n" for first, second in edges)
    chunks.append(str(len(operations)) + "\n")
    for operation in operations:
        chunks.append(" ".join(map(str, operation)) + "\n")
    return "".join(chunks)


def parse_tree(tokens):
    position = 0
    node_count = int(tokens[position])
    position += 1
    values = [0] * (node_count + 1)
    for node in range(1, node_count + 1):
        values[node] = int(tokens[position])
        position += 1
    adjacency = [[] for _ in range(node_count + 1)]
    for _ in range(node_count - 1):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [0] * (node_count + 1)
    depth = [0] * (node_count + 1)
    parent[1] = -1
    stack = [1]
    while stack:
        node = stack.pop()
        for neighbor in adjacency[node]:
            if neighbor != parent[node]:
                parent[neighbor] = node
                depth[neighbor] = depth[node] + 1
                stack.append(neighbor)
    return position, node_count, values, adjacency, parent, depth


def oracle(text):
    tokens = text.split()
    position, node_count, values, _, parent, depth = parse_tree(tokens)
    operation_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(operation_count):
        kind = int(tokens[position])
        first = int(tokens[position + 1])
        second = int(tokens[position + 2])
        position += 3
        left_nodes = []
        right_nodes = []
        node_a = first
        node_b = second
        while node_a != node_b:
            if depth[node_a] >= depth[node_b]:
                left_nodes.append(node_a)
                node_a = parent[node_a]
            else:
                right_nodes.append(node_b)
                node_b = parent[node_b]
        path_nodes = left_nodes + [node_a] + right_nodes[::-1]
        if kind == 1:
            best = 0
            current = 0
            for node in path_nodes:
                current += values[node]
                if current < 0:
                    current = 0
                if current > best:
                    best = current
            answers.append(str(best))
        else:
            assigned = int(tokens[position])
            position += 1
            for node in path_nodes:
                values[node] = assigned
    return "".join(answer + "\n" for answer in answers)


def brute_path(adjacency, first, second):
    came_from = {first: 0}
    queue = deque([first])
    while queue:
        node = queue.popleft()
        if node == second:
            break
        for neighbor in adjacency[node]:
            if neighbor not in came_from:
                came_from[neighbor] = node
                queue.append(neighbor)
    path = []
    node = second
    while node != first:
        path.append(node)
        node = came_from[node]
    path.append(first)
    return path[::-1]


def brute_max_subarray(sequence):
    best = 0
    for start in range(len(sequence)):
        total = 0
        for end in range(start, len(sequence)):
            total += sequence[end]
            if total > best:
                best = total
    return best


def brute_oracle(text):
    tokens = text.split()
    position = 0
    node_count = int(tokens[position])
    position += 1
    values = [0] * (node_count + 1)
    for node in range(1, node_count + 1):
        values[node] = int(tokens[position])
        position += 1
    adjacency = [[] for _ in range(node_count + 1)]
    for _ in range(node_count - 1):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        adjacency[first].append(second)
        adjacency[second].append(first)
    operation_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(operation_count):
        kind = int(tokens[position])
        first = int(tokens[position + 1])
        second = int(tokens[position + 2])
        position += 3
        path = brute_path(adjacency, first, second)
        if kind == 1:
            answers.append(str(brute_max_subarray([values[node] for node in path])))
        else:
            assigned = int(tokens[position])
            position += 1
            for node in path:
                values[node] = assigned
    return "".join(answer + "\n" for answer in answers)


assert oracle(SAMPLE) == "5\n9\n"
assert brute_oracle(SAMPLE) == "5\n9\n"

for trial in range(200):
    generator = random.Random(6800 + trial)
    node_count = generator.randint(1, 6)
    edges = []
    for node in range(2, node_count + 1):
        edges.append((generator.randint(1, node - 1), node))
    values = [generator.randint(-3, 3) for _ in range(node_count)]
    operations = []
    for _ in range(generator.randint(1, 6)):
        first = generator.randint(1, node_count)
        second = generator.randint(1, node_count)
        if generator.random() < 0.5:
            operations.append((2, first, second, generator.randint(-3, 3)))
        else:
            operations.append((1, first, second))
    tiny = document(node_count, values, edges, operations)
    assert oracle(tiny) == brute_oracle(tiny), tiny
    for _ in range(5):
        sequence = [generator.randint(-5, 5) for _ in range(generator.randint(0, 8))]
        best = 0
        current = 0
        for value in sequence:
            current = max(0, current + value)
            best = max(best, current)
        assert best == brute_max_subarray(sequence), sequence


def random_tree(node_count, generator, shape):
    edges = []
    for node in range(2, node_count + 1):
        if shape == "chain":
            parent = node - 1
        elif shape == "star":
            parent = 1
        elif shape == "balanced":
            parent = node // 2
        else:
            parent = generator.randint(1, node - 1)
        edges.append((parent, node))
    generator.shuffle(edges)
    return edges


def random_operations(generator, node_count, count, update_ratio=0.5, value_limit=10000):
    operations = []
    for _ in range(count):
        first = generator.randint(1, node_count)
        second = generator.randint(1, node_count)
        if generator.random() < update_ratio:
            operations.append((2, first, second, generator.randint(-value_limit, value_limit)))
        else:
            operations.append((1, first, second))
    return operations


def random_document(generator, node_limit, operation_limit):
    node_count = generator.randint(1, node_limit)
    shape = generator.choice(["chain", "star", "balanced", "random"])
    values = [generator.randint(-10000, 10000) for _ in range(node_count)]
    operations = random_operations(generator, node_count, generator.randint(1, operation_limit))
    return document(node_count, values, random_tree(node_count, generator, shape), operations)


generator = random.Random(20261212)

MAX_INPUT_VALUES = [generator.randint(-10000, 10000) for _ in range(100000)]
MAX_INPUT = document(100000, MAX_INPUT_VALUES, random_tree(100000, generator, "random"),
                     random_operations(generator, 100000, 100000, update_ratio=0.4))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document(100000, [10000] * 100000, random_tree(100000, generator, "balanced"),
                      [(1, generator.randint(1, 100000), generator.randint(1, 100000)) for _ in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GSS7", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [-5], [], [(1, 1, 1)]),
    document(1, [7], [], [(1, 1, 1), (2, 1, 1, -3), (1, 1, 1)]),
    document(2, [-1, -2], [(1, 2)], [(1, 1, 2)]),
    document(2, [5, -3], [(1, 2)], [(1, 2, 1)]),
    document(2, [0, 0], [(1, 2)], [(2, 1, 2, 4), (1, 1, 2), (1, 2, 2)]),
    document(3, [1, -2, 3], [(1, 2), (2, 3)], [(1, 1, 3), (2, 2, 2, -5), (1, 1, 3)]),
])
suite.add_many("03_boundary", [
    document(1, [10000], [], [(1, 1, 1)]),
    document(1, [-10000], [], [(1, 1, 1), (2, 1, 1, 10000), (1, 1, 1)]),
    document(2, [10000, 10000], [(1, 2)], [(1, 1, 2), (1, 2, 2)]),
    document(2, [10000, -10000], [(1, 2)], [(1, 1, 2), (1, 1, 1), (1, 2, 2)]),
    document(1000, [10000] * 1000, [(node - 1, node) for node in range(2, 1001)], [(1, 1, 1000)]),
    document(1000, [-10000] * 1000, [(node - 1, node) for node in range(2, 1001)], [(1, 1, 1000)]),
    document(1000, [10000] * 1000, [(node - 1, node) for node in range(2, 1001)],
             [(2, 1, 1000, -10000), (1, 1, 1000), (2, 500, 500, 10000), (1, 1, 1000)]),
])
suite.add_many("04_structured", [
    document(2000, list(range(-1000, 1000)), [(node - 1, node) for node in range(2, 2001)], [(1, 1, 2000)]),
    document(2000, list(range(1000, -1000, -1)), [(node - 1, node) for node in range(2, 2001)], [(1, 1, 2000)]),
    document(2000, [7] * 2000, [(node - 1, node) for node in range(2, 2001)], [(1, 1, 2000), (2, 1000, 1500, -7), (1, 1, 2000)]),
    document(2000, [10000 if node % 2 == 0 else -10000 for node in range(2000)], [(node - 1, node) for node in range(2, 2001)], [(1, 1, 2000)]),
    document(2000, [node % 7 - 3 for node in range(2000)], [(node - 1, node) for node in range(2, 2001)], [(1, 1, 2000), (2, 1, 2000, 3), (1, 1, 2000)]),
    document(2000, [node % 11 - 5 for node in range(2000)], random_tree(2000, generator, "star"), [(1, 1, 2000)]),
    document(2000, [node % 13 - 6 for node in range(2000)], random_tree(2000, generator, "balanced"), [(1, 1, 2000)]),
])
suite.add_many("05_adversarial", [
    document(3000, [10000 if node % 2 == 0 else -10000 for node in range(3000)],
             [(node - 1, node) for node in range(2, 3001)],
             [(1, 1, 3000)] * 300),
    document(3000, [10000 if node % 3 == 0 else -10000 for node in range(3000)],
             [(node - 1, node) for node in range(2, 3001)],
             [(2, 1, 3000, 10000), (1, 1, 3000), (2, 1, 3000, -10000), (1, 1, 3000)] * 75),
    document(3000, [-1] * 3000, random_tree(3000, generator, "balanced"),
             [(1, generator.randint(1, 3000), generator.randint(1, 3000)) for _ in range(300)]),
    document(3000, [10000] + [-10000] * 2999, random_tree(3000, generator, "star"),
             [(1, generator.randint(2, 3000), generator.randint(2, 3000)) for _ in range(300)]),
    document(3000, [node % 5 - 2 for node in range(3000)], random_tree(3000, generator, "random"),
             [(1, generator.randint(1, 3000), generator.randint(1, 3000)) for _ in range(300)]),
])

suite.random_cases(lambda rng, count: random_document(rng, 150, 60), seeds=32, per_seed=20)


def exhaustive_blocks():
    trees = [("chain", [(1, 2), (2, 3)]), ("star", [(1, 2), (1, 3)])]
    first_operations = []
    for first in range(1, 4):
        for second in range(1, 4):
            first_operations.append((1, first, second))
            first_operations.append((2, first, second, -2))
            first_operations.append((2, first, second, 3))
    for shape, edges in trees:
        for index, operation in enumerate(first_operations):
            yield f"{shape}_{index:02d}", document(3, [2, -1, 3], edges, [operation, (1, 1, 3), (1, 3, 1)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_positive_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n -3 -2 1 2 3 \n1  2\n2  3\n1 4\n4 5\n 3 \n 1 2 5 \n2 3 4 2\n1 2 5 \n",
    "5\r\n-3 -2 1 2 3\r\n1 2\r\n2 3\r\n1 4\r\n4 5\r\n3\r\n1 2 5\r\n2 3 4 2\r\n1 2 5\r\n",
    "5\n-3\t-2\t1\t2\t3\n1\t2\n2\t3\n1\t4\n4\t5\n3\n1\t2\t5\n2\t3\t4\t2\n1\t2\t5\n",
    "\n\n5\n\n-3 -2 1 2 3\n\n1 2\n2 3\n1 4\n4 5\n\n3\n\n1 2 5\n\n2 3 4 2\n\n1 2 5\n\n",
])
suite.add_many("11_state", [
    document(1000, [node % 9 - 4 for node in range(1000)], [(node - 1, node) for node in range(2, 1001)],
             [(2, 1, 1000, 5), (1, 1, 1000), (2, 500, 1000, -7), (1, 1, 1000), (1, 1, 1000), (2, 1, 1000, 5), (1, 1, 1000)]),
    document(500, [1] * 500, random_tree(500, generator, "balanced"), [(1, 7, 400)] * 5),
    document(500, [node % 5 - 2 for node in range(500)], random_tree(500, generator, "random"),
             [(2, 100, 300, 9), (2, 200, 400, -9), (1, 1, 500), (2, 200, 400, 9), (2, 100, 300, -9), (1, 1, 500)]),
    document(500, [-1] * 500, random_tree(500, generator, "star"), [(2, 1, 500, -5), (1, 1, 500), (1, 250, 251)]),
    document(10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [(node - 1, node) for node in range(2, 11)],
             [(1, 1, 10), (1, 10, 1), (1, 5, 5), (2, 5, 5, -100), (1, 1, 10), (1, 10, 1)]),
])
suite.add_many("12_numeric", [
    document(100000, [10000] * 100000, [(node - 1, node) for node in range(2, 100001)], [(1, 1, 100000)]),
    document(100000, [-10000] * 100000, [(node - 1, node) for node in range(2, 100001)], [(1, 1, 100000)]),
    document(100000, [10000 if node % 2 == 0 else -10000 for node in range(100000)],
             [(node - 1, node) for node in range(2, 100001)], [(1, 1, 100000), (2, 1, 100000, 10000), (1, 1, 100000)]),
    document(1000, [10000 if node % 2 == 0 else -10000 for node in range(1000)], random_tree(1000, generator, "star"),
             [(1, 2, 3), (2, 1, 1000, 10000), (1, 1, 1000), (2, 1, 1000, -10000), (1, 1, 1000)]),
    document(1, [10000], [], [(1, 1, 1), (2, 1, 1, -10000), (1, 1, 1)]),
])
suite.add_many("13_long_run", [
    document(100000, [node % 3 - 1 for node in range(100000)], random_tree(100000, generator, "star"),
             [(1, 2, 3)] * 100000),
    document(100000, [node % 2 for node in range(100000)], [(node - 1, node) for node in range(2, 100001)],
             [operation for node in range(2, 100001) for operation in ((2, node - 1, node, node % 10000), (1, node - 1, node))]),
])
suite.add_many("14_extreme", [
    document(100000, [10000 if node % 2 == 0 else -10000 for node in range(100000)], random_tree(100000, generator, "star"),
             random_operations(generator, 100000, 100000, update_ratio=0.5)),
    document(100000, [node % 20001 - 10000 for node in range(100000)], random_tree(100000, generator, "random"),
             random_operations(generator, 100000, 100000, update_ratio=0.3)),
])
suite.add("15_envelope", "no_final_newline",
          document(5, [-3, -2, 1, 2, 3], [(1, 2), (2, 3), (1, 4), (4, 5)], [(1, 2, 5), (2, 3, 4, 2), (1, 2, 5)])[:-1],
          raw=True)
suite.add_many("15_envelope", [
    "5\n-3 -2 1 2 3\n1 2\n2 3\n1 4\n4 5\n3\n1 2 5\n2 3 4 2\n1 2 5\t\n",
    "0005\n-0003 -2 1 2 3\n01 2\n2 3\n1 4\n4 5\n0003\n1 2 5\n2 3 4 2\n1 2 5\n",
    "5\r\n-3 -2 1 2 3\r\n1 2\r\n2 3\r\n1 4\r\n4 5\r\n1\r\n1 2 5\r\n",
])
suite.add("16_recursion", "full_chain", document(100000, [node % 17 - 8 for node in range(100000)],
        [(node - 1, node) for node in range(2, 100001)],
        [(1, 1, 100000), (2, 1, 100000, 7), (1, 1, 100000)]))
suite.add("17_memory", "largest_allocation", document(100000, [node % 21 - 10 for node in range(100000)],
        random_tree(100000, generator, "balanced"), [(1, 50000, 50001)]))
suite.add_many("18_precision", [
    document(100000, [10000] * 100000, [(node - 1, node) for node in range(2, 100001)], [(1, 1, 100000), (2, 1, 100000, -10000), (1, 1, 100000)]),
    document(100000, [9999] * 100000, [(node - 1, node) for node in range(2, 100001)], [(1, 1, 100000), (2, 1, 50000, 10000), (1, 1, 100000)]),
    document(100000, [10000] * 100000, [(node - 1, node) for node in range(2, 100001)], [(2, 1, 100000, 10000), (1, 1, 100000)]),
    document(1000, [10000, -10000] * 500, [(node - 1, node) for node in range(2, 1001)], [(1, 1, 1000), (2, 1, 1000, 10000), (1, 1, 1000)]),
])
suite.skip("19_collision", "no hashing is used; nodes and positions are direct array indexes")
suite.add_many("20_heuristic_trap", [
    document(3, [5, -1, 5], [(1, 2), (2, 3)], [(1, 1, 3)]),
    document(3, [10, -100, 10], [(1, 2), (2, 3)], [(1, 1, 3)]),
    document(5, [2, -1, 2, -1, 2], [(node - 1, node) for node in range(2, 6)], [(1, 1, 5)]),
    document(5, [-3, -1, -4, -1, -5], [(node - 1, node) for node in range(2, 6)], [(1, 1, 5)]),
    document(3, [10, -5, 10], [(1, 2), (1, 3)], [(1, 2, 3)]),
    document(7, [3, -4, 3, -4, 3, -4, 3], [(node - 1, node) for node in range(2, 8)], [(1, 1, 7), (2, 4, 4, 100), (1, 1, 7)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
