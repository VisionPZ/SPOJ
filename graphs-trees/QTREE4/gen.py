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
MAX_OPERATIONS = 100000
NEGATIVE_INFINITY = -10 ** 18
POSITIVE_INFINITY = 10 ** 18


class PathOracle:
    def __init__(self, prefix):
        self.size = 1
        while self.size < len(prefix):
            self.size *= 2
        self.prefix = prefix
        count = 2 * self.size
        self.minimum = [POSITIVE_INFINITY] * count
        self.maximum = [NEGATIVE_INFINITY] * count
        self.best = [NEGATIVE_INFINITY] * count
        for index, value in enumerate(prefix):
            position = self.size + index
            self.minimum[position] = value
            self.maximum[position] = value
        for position in range(self.size - 1, 0, -1):
            self._merge(position)
        self.white_count = len(prefix)

    def _merge(self, position):
        left = position * 2
        right = left + 1
        self.minimum[position] = min(self.minimum[left], self.minimum[right])
        self.maximum[position] = max(self.maximum[left], self.maximum[right])
        self.best[position] = max(self.best[left], self.best[right],
                                  self.maximum[right] - self.minimum[left])

    def set_white(self, index, is_white):
        position = self.size + index
        if is_white:
            self.minimum[position] = self.prefix[index]
            self.maximum[position] = self.prefix[index]
            self.best[position] = NEGATIVE_INFINITY
            self.white_count += 1
        else:
            self.minimum[position] = POSITIVE_INFINITY
            self.maximum[position] = NEGATIVE_INFINITY
            self.best[position] = NEGATIVE_INFINITY
            self.white_count -= 1
        position //= 2
        while position:
            self._merge(position)
            position //= 2

    def answer(self):
        if self.white_count == 0:
            return None
        return max(0, self.best[1])


class StarOracle:
    def __init__(self, weights, center):
        self.weights = weights
        self.center = center
        self.white = [True] * len(weights)
        self.white[0] = False
        self.white_count = len(weights) - 1
        self.heap = [(-weights[node], node) for node in range(len(weights))
                     if node != center and weights[node] is not None]
        heapq.heapify(self.heap)

    def clean(self):
        while self.heap and not self.white[self.heap[0][1]]:
            heapq.heappop(self.heap)

    def toggle(self, node):
        self.white[node] = not self.white[node]
        if self.white[node]:
            self.white_count += 1
            if node != self.center:
                heapq.heappush(self.heap, (-self.weights[node], node))
        else:
            self.white_count -= 1

    def answer(self):
        if self.white_count == 0:
            return None
        self.clean()
        if not self.heap:
            return 0
        first = -self.heap[0][0]
        first_node = self.heap[0][1]
        best = 0
        if self.white[self.center]:
            best = max(best, first)
        heapq.heappop(self.heap)
        self.clean()
        while self.heap and self.heap[0][1] == first_node:
            heapq.heappop(self.heap)
            self.clean()
        if self.heap:
            best = max(best, first + (-self.heap[0][0]))
        heapq.heappush(self.heap, (-first, first_node))
        return best


def tree_distances(start, adjacency, allowed):
    distance = {start: 0}
    stack = [start]
    while stack:
        current = stack.pop()
        for neighbour, weight in adjacency[current]:
            if neighbour not in distance:
                distance[neighbour] = distance[current] + weight
                stack.append(neighbour)
    return distance


def oracle(text):
    tokens = text.split()
    cursor = 0
    node_count = int(tokens[cursor])
    cursor += 1
    adjacency = [[] for _ in range(node_count + 1)]
    edges = []
    for _ in range(node_count - 1):
        first = int(tokens[cursor])
        second = int(tokens[cursor + 1])
        weight = int(tokens[cursor + 2])
        cursor += 3
        adjacency[first].append((second, weight))
        adjacency[second].append((first, weight))
        edges.append((first, second, weight))
    operation_count = int(tokens[cursor])
    cursor += 1
    operations = []
    for _ in range(operation_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 'C':
            operations.append(('C', int(tokens[cursor])))
            cursor += 1
        else:
            operations.append(('A', 0))
    degrees = [len(neighbours) for neighbours in adjacency]
    is_path = all(degree <= 2 for degree in degrees)
    star_center = -1
    if node_count > 2 and max(degrees) == node_count - 1:
        star_center = degrees.index(node_count - 1)
    answers = []
    if is_path:
        if node_count == 1:
            order = [1]
            prefix = [0]
        else:
            start = next(node for node in range(1, node_count + 1)
                         if len(adjacency[node]) <= 1)
            order = [start]
            prefix = [0]
            previous = 0
            current = start
            while True:
                following = 0
                step_weight = 0
                for neighbour, weight in adjacency[current]:
                    if neighbour != previous:
                        following = neighbour
                        step_weight = weight
                        break
                if following == 0:
                    break
                prefix.append(prefix[-1] + step_weight)
                order.append(following)
                previous = current
                current = following
        position = [0] * (node_count + 1)
        for index, node in enumerate(order):
            position[node] = index
        helper = PathOracle(prefix)
        white = [True] * node_count
        for operation in operations:
            if operation[0] == 'C':
                node = operation[1]
                white[node - 1] = not white[node - 1]
                helper.set_white(position[node], white[node - 1])
            else:
                value = helper.answer()
                answers.append("They have disappeared." if value is None else str(value))
    elif star_center > 0:
        weights = [None] * (node_count + 1)
        for first, second, weight in edges:
            if first == star_center:
                weights[second] = weight
            elif second == star_center:
                weights[first] = weight
        helper = StarOracle(weights, star_center)
        for operation in operations:
            if operation[0] == 'C':
                helper.toggle(operation[1])
            else:
                value = helper.answer()
                answers.append("They have disappeared." if value is None else str(value))
    else:
        non_negative = all(weight >= 0 for _, _, weight in edges)
        white = set(range(1, node_count + 1))
        for operation in operations:
            if operation[0] == 'C':
                node = operation[1]
                if node in white:
                    white.remove(node)
                else:
                    white.add(node)
            elif not white:
                answers.append("They have disappeared.")
            elif non_negative:
                start = next(iter(white))
                distances = tree_distances(start, adjacency, white)
                first = max(white, key=lambda node: distances[node])
                distances = tree_distances(first, adjacency, white)
                answers.append(str(max(0, max(distances[node] for node in white))))
            else:
                best = 0
                for source in white:
                    distances = tree_distances(source, adjacency, white)
                    for target in white:
                        if distances[target] > best:
                            best = distances[target]
                answers.append(str(best))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """3
1 2 1
1 3 1
7
A
C 1
A
C 2
A
C 3
A
"""
SAMPLE_OUT = "2\n2\n0\nThey have disappeared.\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n3\nA\nC 1\nA\n") == "0\nThey have disappeared.\n"
assert oracle("2\n1 2 -5\n3\nA\nC 2\nA\n") == "0\n0\n"
assert oracle("2\n1 2 7\n3\nA\nC 1\nA\n") == "7\n0\n"
assert oracle("3\n1 2 1\n2 3 1\n3\nA\nC 2\nA\n") == "2\n2\n"


def render(node_count, edges, operations):
    lines = [str(node_count)]
    lines.extend(f"{first} {second} {weight}" for first, second, weight in edges)
    lines.append(str(len(operations)))
    lines.extend("C " + str(operation[1]) if operation[0] == 'C' else "A"
                 for operation in operations)
    return "\n".join(lines) + "\n"


def path_edges(weights):
    return [(index, index + 1, weights[index - 1]) for index in range(1, len(weights) + 1)]


def random_block(rng, count):
    size = rng.choice([1, 2, 3, 4, 6, 10, 20, 30])
    shape = rng.choice(["path", "star", "tree"])
    if shape == "path":
        edges = path_edges([rng.randint(-1000, 1000) for _ in range(size - 1)])
    elif shape == "star":
        edges = [(1, node, rng.randint(-1000, 1000)) for node in range(2, size + 1)]
    else:
        edges = [(rng.randint(1, node - 1), node, rng.randint(-1000, 1000))
                 for node in range(2, size + 1)]
    operations = []
    for _ in range(count):
        if rng.random() < 0.5:
            operations.append(('C', rng.randint(1, size)))
        else:
            operations.append(('A', 0))
    return render(size, edges, operations)


def exhaustive_blocks():
    for first in (-1, 0, 1):
        for second in (-1, 0, 1):
            for third in (-1, 0, 1):
                edges = [(1, 2, first), (2, 3, second), (3, 4, third)]
                operations = [('A', 0), ('C', 2), ('A', 0), ('C', 1), ('A', 0), ('C', 3), ('A', 0)]
                yield f"w{first + 1}{second + 1}{third + 1}", render(4, edges, operations)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("QTREE4", oracle, ROOT, level=2,
              max_input_bytes=2400000, max_output_bytes=1000000,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_node", render(1, [], [('A', 0), ('C', 1), ('A', 0), ('C', 1), ('A', 0)])),
    ("two_negative", render(2, [(1, 2, -1000)], [('A', 0), ('C', 1), ('A', 0)])),
    ("two_positive", render(2, [(1, 2, 1000)], [('A', 0), ('C', 2), ('A', 0)])),
    ("three_zero", render(3, [(1, 2, 0), (2, 3, 0)], [('A', 0), ('C', 2), ('A', 0)])),
    ("all_black", render(3, [(1, 2, 5), (2, 3, 6)], [('C', 1), ('C', 2), ('C', 3), ('A', 0)])),
])

add_named("03_boundary", [
    ("max_weights", render(1000, path_edges([1000] * 999), [('A', 0), ('C', 500), ('A', 0)])),
    ("min_weights", render(1000, path_edges([-1000] * 999), [('A', 0), ('C', 500), ('A', 0)])),
    ("alternating_weights", render(1000, path_edges([1000 if index % 2 == 0 else -1000
                                                     for index in range(999)]),
                                   [('A', 0), ('C', 1), ('A', 0)])),
    ("single_edge", render(1, [], [('A', 0)])),
])

structured_rng = random.Random(9101)
structured = []
for label, size, shape in (("path", 5000, "path"), ("star", 5000, "star"), ("binary", 5000, "binary")):
    if shape == "path":
        edges = path_edges([structured_rng.randint(0, 1000) for _ in range(size - 1)])
    elif shape == "star":
        edges = [(1, node, structured_rng.randint(0, 1000)) for node in range(2, size + 1)]
    else:
        edges = [(node // 2, node, structured_rng.randint(0, 1000)) for node in range(2, size + 1)]
    operations = [('C', structured_rng.randint(1, size)) if index % 3 == 0 else ('A', 0)
                  for index in range(1000)]
    structured.append((label, render(size, edges, operations)))
add_named("04_structured", structured)

adversarial = [
    ("long_path", render(MAX_NODES, path_edges([1000] * (MAX_NODES - 1)),
                         [('C', 1 + index % MAX_NODES) if index % 2 == 0 else ('A', 0)
                          for index in range(50000)])),
    ("binary_medium", render(5000,
                             [(node // 2, node, random.Random(9201 + node).randint(0, 1000))
                              for node in range(2, 5001)],
                             [('C', 1 + index % 5000) if index % 3 == 0 else ('A', 0)
                              for index in range(3000)])),
    ("random_medium", render(4000,
                             [(random.Random(9301 + node).randint(1, node - 1), node,
                               random.Random(9401 + node).randint(0, 1000))
                              for node in range(2, 4001)],
                             [('C', 1 + index % 4000) if index % 2 == 0 else ('A', 0)
                              for index in range(2000)])),
    ("star_max", render(50000, [(1, node, -1000 if node % 2 else 1000)
                                for node in range(2, 50001)],
                        [('C', 1 + index % 50000) if index % 2 == 0 else ('A', 0)
                         for index in range(50000)])),
]
add_named("05_adversarial", adversarial)

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(9501)
max_edges = path_edges([max_rng.randint(-1000, 1000) for _ in range(MAX_NODES - 1)])
max_operations = []
for index in range(MAX_OPERATIONS):
    if index % 2 == 0:
        max_operations.append(('C', 1 + max_rng.randrange(MAX_NODES)))
    else:
        max_operations.append(('A', 0))
suite.add("08_max_input", "path_mixed", render(MAX_NODES, max_edges, max_operations))

suite.add("09_max_output", "path_answers", render(
    MAX_NODES, path_edges([1000] * (MAX_NODES - 1)), [('A', 0)] * MAX_OPERATIONS))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", SAMPLE.replace(" ", "\t")),
    ("spare_spaces", "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n"))),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

repeat_operations = [('C', 10), ('A', 0), ('C', 10), ('A', 0)]
suite.add("11_state", "repeat_block", render(
    100, path_edges([7] * 99), repeat_operations * 100))
suite.add("11_state", "all_off_on", render(
    100, path_edges([3] * 99), [('C', node) for node in range(1, 101)] +
    [('A', 0), ('C', 50), ('C', 50), ('A', 0)]))
suite.add("11_state", "mixed_blocks", render(
    200, path_edges([index % 11 for index in range(199)]),
    [('C', index % 200 + 1) for index in range(300)] + [('A', 0), ('C', 1)] * 100))

numeric_rng = random.Random(9601)
add_named("12_numeric", [
    ("max_sum", render(5000, path_edges([1000] * 4999), [('A', 0), ('C', 2500), ('A', 0)])),
    ("min_sum", render(5000, path_edges([-1000] * 4999), [('A', 0), ('C', 2500), ('A', 0)])),
    ("mixed_signs", render(5000, path_edges([1000 if index % 2 == 0 else -999
                                             for index in range(4999)]),
                           [('A', 0), ('C', 1), ('A', 0)])),
])

suite.add("13_long_run", "path_max", render(
    MAX_NODES, path_edges([numeric_rng.randint(-1000, 1000) for _ in range(MAX_NODES - 1)]),
    [('C', 1 + numeric_rng.randrange(MAX_NODES)) if index % 2 == 0 else ('A', 0)
     for index in range(MAX_OPERATIONS)]))
suite.add("14_extreme", "max_weights", render(
    MAX_NODES, path_edges([1000 if index % 2 == 0 else -1000 for index in range(MAX_NODES - 1)]),
    [('A', 0) if index % 2 == 0 else ('C', 1 + index % MAX_NODES)
     for index in range(MAX_OPERATIONS)]))

suite.add("15_envelope", "no_newline", render(3, [(1, 2, 5), (2, 3, 6)], [('A', 0)]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "2\r1 2 1000\r3\rA\rC 1\rA\r", raw=True)
suite.add("15_envelope", "leading_zeros", "0002\n0001 0002 0007\n0003\nA\nC 0001\nA\n", raw=True)

suite.skip("16_recursion", "The tree traversal and centroid decomposition use explicit index stacks; no legal input can force engine recursion deeper than the flat arrays already handle.")
suite.add("17_memory", "path_all_white", render(
    MAX_NODES, path_edges([999] * (MAX_NODES - 1)), [('A', 0)] * MAX_OPERATIONS))
suite.skip("18_precision", "Every edge weight and distance is an exact integer; the statement has no floating-point value to round.")
suite.skip("19_collision", "The solution stores centroid and branch entries in dense arrays; the statement has no hash table or key set to collide.")
suite.skip("20_heuristic_trap", "The statement asks for the exact largest distance between white nodes after each flip; the solution keeps exact heaps and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
