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

SAMPLE = """8 2 3
3
5
7
1 3 1
2 3 10
3 4 -2
4 5 -1
5 7 6
5 6 5
4 8 3
"""


def parse(text):
    tokens = text.split()
    position = 0
    node_count = int(tokens[position])
    position += 1
    limit = int(tokens[position])
    position += 1
    marked_count = int(tokens[position])
    position += 1
    crowded = [False] * (node_count + 1)
    for _ in range(marked_count):
        crowded[int(tokens[position])] = True
        position += 1
    adjacency = [[] for _ in range(node_count + 1)]
    for _ in range(node_count - 1):
        first = int(tokens[position])
        second = int(tokens[position + 1])
        weight = int(tokens[position + 2])
        position += 3
        adjacency[first].append((second, weight))
        adjacency[second].append((first, weight))
    return node_count, limit, marked_count, crowded, adjacency


def is_path(adjacency):
    return all(len(neighbors) <= 2 for neighbors in adjacency)


def path_answer(node_count, limit, crowded, adjacency):
    if node_count == 1:
        return 0
    start = 1
    for node in range(1, node_count + 1):
        if len(adjacency[node]) <= 1:
            start = node
            break
    sequence = [start]
    edge_weights = []
    previous = 0
    current = start
    while True:
        following = None
        following_weight = 0
        for neighbor, weight in adjacency[current]:
            if neighbor != previous:
                following = neighbor
                following_weight = weight
                break
        if following is None:
            break
        sequence.append(following)
        edge_weights.append(following_weight)
        previous, current = current, following
    prefix = [0] * node_count
    for index in range(1, node_count):
        prefix[index] = prefix[index - 1] + edge_weights[index - 1]
    crowded_before = [0] * node_count
    running = 0
    for index in range(node_count):
        crowded_before[index] = running
        if crowded[sequence[index]]:
            running += 1
    crowded_upto = [0] * node_count
    running = 0
    for index in range(node_count):
        if crowded[sequence[index]]:
            running += 1
        crowded_upto[index] = running
    best = 0
    window = deque()
    lowest = 0
    for end in range(node_count):
        threshold = crowded_upto[end] - limit
        while lowest <= end and crowded_before[lowest] < threshold:
            lowest += 1
        while window and prefix[window[-1]] >= prefix[end]:
            window.pop()
        window.append(end)
        while window and window[0] < lowest:
            window.popleft()
        if window:
            candidate = prefix[end] - prefix[window[0]]
            if candidate > best:
                best = candidate
    return best


def unconstrained_answer(node_count, adjacency):
    parent = [0] * (node_count + 1)
    order = [1]
    for node in order:
        for neighbor, _ in adjacency[node]:
            if neighbor != parent[node]:
                parent[neighbor] = node
                order.append(neighbor)
    downward = [0] * (node_count + 1)
    best = 0
    for node in reversed(order):
        first = 0
        second = 0
        for neighbor, weight in adjacency[node]:
            if neighbor == parent[node]:
                continue
            value = downward[neighbor] + weight
            if value > first:
                second = first
                first = value
            elif value > second:
                second = value
        downward[node] = first
        if first + second > best:
            best = first + second
    return best


def avoid_answer(node_count, crowded, adjacency):
    seen = [False] * (node_count + 1)
    parent = [0] * (node_count + 1)
    downward = [0] * (node_count + 1)
    best = 0
    for start in range(1, node_count + 1):
        if crowded[start] or seen[start]:
            continue
        component = []
        seen[start] = True
        pending = [start]
        while pending:
            node = pending.pop()
            component.append(node)
            for neighbor, _ in adjacency[node]:
                if not crowded[neighbor] and not seen[neighbor]:
                    seen[neighbor] = True
                    parent[neighbor] = node
                    pending.append(neighbor)
        for node in reversed(component):
            first = 0
            second = 0
            for neighbor, weight in adjacency[node]:
                if neighbor == parent[node] or crowded[neighbor]:
                    continue
                value = downward[neighbor] + weight
                if value > first:
                    second = first
                    first = value
                elif value > second:
                    second = value
            downward[node] = first
            if first + second > best:
                best = first + second
    return best


def brute_answer(node_count, limit, crowded, adjacency):
    best = 0
    for start in range(1, node_count + 1):
        pending = [(start, 0, 0, 1 if crowded[start] else 0)]
        while pending:
            node, previous, total, count = pending.pop()
            if count <= limit and total > best:
                best = total
            for neighbor, weight in adjacency[node]:
                if neighbor != previous:
                    pending.append((neighbor, node, total + weight,
                                    count + (1 if crowded[neighbor] else 0)))
    return best


def oracle(text):
    node_count, limit, marked_count, crowded, adjacency = parse(text)
    if is_path(adjacency):
        return f"{path_answer(node_count, limit, crowded, adjacency)}\n"
    if limit >= marked_count:
        return f"{unconstrained_answer(node_count, adjacency)}\n"
    if limit == 0:
        return f"{avoid_answer(node_count, crowded, adjacency)}\n"
    return f"{brute_answer(node_count, limit, crowded, adjacency)}\n"


assert oracle(SAMPLE) == "12\n"

for trial in range(120):
    generator = random.Random(3100 + trial)
    size = generator.randint(1, 9)
    crowded = [False] * (size + 1)
    for node in range(1, size + 1):
        crowded[node] = generator.random() < 0.4
    marked = sum(1 for node in range(1, size + 1) if crowded[node])
    limit = generator.randint(0, marked) if marked else 0
    adjacency = [[] for _ in range(size + 1)]
    for node in range(2, size + 1):
        other = generator.randint(1, node - 1)
        weight = generator.randint(-9, 9)
        adjacency[node].append((other, weight))
        adjacency[other].append((node, weight))
    expected = brute_answer(size, limit, crowded, adjacency)
    if is_path(adjacency):
        assert path_answer(size, limit, crowded, adjacency) == expected
    if limit >= marked:
        assert unconstrained_answer(size, adjacency) == expected
    if limit == 0:
        assert avoid_answer(size, crowded, adjacency) == expected


def document(node_count, limit, crowded_ids, edges):
    parts = [f"{node_count} {limit} {len(crowded_ids)}\n"]
    parts.extend(f"{node}\n" for node in crowded_ids)
    parts.extend(f"{first} {second} {weight}\n" for first, second, weight in edges)
    return "".join(parts)


def chain(node_count, limit, crowded_ids, weights):
    edges = [(node - 1, node, weights[node - 2]) for node in range(2, node_count + 1)]
    return document(node_count, limit, crowded_ids, edges)


def star(node_count, limit, crowded_ids, weights):
    edges = [(1, node, weights[node - 2]) for node in range(2, node_count + 1)]
    return document(node_count, limit, crowded_ids, edges)


def random_tree(generator, node_count, crowded_probability):
    crowded_ids = [node for node in range(1, node_count + 1)
                   if generator.random() < crowded_probability]
    limit = generator.randint(0, len(crowded_ids)) if crowded_ids else 0
    edges = []
    for node in range(2, node_count + 1):
        parent = generator.randint(1, node - 1)
        edges.append((parent, node, generator.randint(-10000, 10000)))
    permutation = list(range(1, node_count + 1))
    generator.shuffle(permutation)
    edges = [(permutation[first - 1], permutation[second - 1], weight)
             for first, second, weight in edges]
    crowded_ids = [permutation[node - 1] for node in crowded_ids]
    return document(node_count, limit, crowded_ids, edges)


def random_document(generator, count):
    return random_tree(generator, generator.randint(4, min(240, count * 12)),
                       generator.uniform(0.1, 0.7))


def maximum_input():
    node_count = 200000
    parts = [f"{node_count} {node_count} {node_count}\n"]
    parts.extend(f"{node}\n" for node in range(1, node_count + 1))
    for node in range(node_count, 1, -1):
        parts.append(f"{node} {node - 1} -10000\n")
    return "".join(parts)


def maximum_output():
    node_count = 200000
    parts = [f"{node_count} 0 0\n"]
    for node in range(2, node_count + 1):
        parts.append(f"{node - 1} {node} 10000\n")
    return "".join(parts)


MAX_INPUT = maximum_input()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = maximum_output()
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1999990000\n"

suite = Suite("FTOUR2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))

suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 0 0\n",
    "2 0 0\n1 2 5\n",
    "2 0 2\n1\n2\n1 2 5\n",
    "2 1 1\n1\n1 2 -5\n",
    "2 1 2\n1\n2\n1 2 7\n",
    "3 0 1\n2\n1 2 4\n2 3 4\n",
])
suite.add_many("03_boundary", [
    "2 0 0\n1 2 -10000\n",
    "2 0 0\n1 2 10000\n",
    chain(3, 0, [], [-10000, -10000]),
    chain(3, 0, [], [10000, 10000]),
    star(4, 0, [], [10000, -10000, 10000]),
    chain(5, 5, [1, 2, 3, 4, 5], [10000, -10000, 10000, -10000]),
])
suite.add_many("04_structured", [
    chain(12, 0, [], list(range(1, 12))),
    chain(12, 0, [], list(range(11, 0, -1))),
    chain(12, 0, [], [7] * 11),
    star(12, 0, [], [5] * 11),
    star(12, 0, [1], [5] * 11),
    chain(12, 0, list(range(1, 13)), [5] * 11),
    star(12, 6, list(range(1, 13)), [5] * 11),
])
suite.add_many("05_adversarial", [
    star(600, 1, [1] + list(range(2, 601, 2)), [((node * 37) % 20001) - 10000
                                               for node in range(2, 601)]),
    chain(500, 2, list(range(1, 251)), [((node * 53) % 20001) - 10000
                                       for node in range(2, 501)]),
    document(400, 3, [200, 201, 202, 203],
             [(node // 2, node, ((node * 91) % 20001) - 10000) for node in range(2, 401)]),
])

suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    weights = [1 + (index * 3) % 7 - 3 for index in range(10)]
    for node_count in (2, 3):
        parent_choices = []
        for node in range(2, node_count + 1):
            parent_choices.append(list(range(1, node)))
        parents = [[]]
        for choices in parent_choices:
            parents = [previous + [choice] for previous in parents for choice in choices]
        for parent_list in parents:
            edges = [(parent_list[node - 2], node, weights[node - 2])
                     for node in range(2, node_count + 1)]
            for mask in range(1 << node_count):
                crowded_ids = [node for node in range(1, node_count + 1)
                               if mask >> (node - 1) & 1]
                for limit in range(node_count + 1):
                    yield (f"n{node_count}_p{''.join(map(str, parent_list))}"
                           f"_m{mask}_k{limit}",
                           document(node_count, limit, crowded_ids, edges))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  8  2  3 \n 3 \n5\n7\n1 3 1\n2 3 10\n3 4 -2\n4 5 -1\n5 7 6\n5 6 5\n4 8 3\n",
    "8 2 3\n3\n5\n7\n\n1 3 1\n2 3 10\n3 4 -2\n4 5 -1\n5 7 6\n5 6 5\n4 8 3\n",
    "8\t2\t3\n3\n5\n7\n1\t3\t1\n2 3 10\n3 4 -2\n4 5 -1\n5 7 6\n5 6 5\n4 8 3\n",
])
suite.add_many("11_state", [
    chain(9, 0, [], [4, -3, 8, -1, 6, 2, -7, 5]),
    chain(9, 1, [], [4, -3, 8, -1, 6, 2, -7, 5]),
    chain(9, 2, [], [4, -3, 8, -1, 6, 2, -7, 5]),
    document(6, 1, [2, 5], [(1, 2, 3), (2, 3, -4), (3, 4, 5), (4, 5, -6), (5, 6, 7)]),
    document(6, 1, [5, 2], [(1, 2, 3), (2, 3, -4), (3, 4, 5), (4, 5, -6), (5, 6, 7)]),
])
suite.add_many("12_numeric", [
    chain(1000, 0, [], [10000] * 999),
    chain(1000, 0, [], [-10000] * 999),
    chain(1000, 500, list(range(1, 1001)), [10000 if node % 2 else -10000
                                           for node in range(2, 1001)]),
    star(1000, 0, [], [10000 if node % 2 else -10000 for node in range(2, 1001)]),
])

generator = random.Random(20261214)
LONG_CHAIN = chain(200000, 66666,
                   [node for node in range(1, 200001) if generator.random() < 0.5],
                   [generator.randint(-10000, 10000) for _ in range(199999)])
suite.add("13_long_run", "general_limit_chain", LONG_CHAIN)

EXTREME_TREE = document(200000, 200000, list(range(1, 200001)),
                        [(generator.randint(1, node - 1), node,
                          10000 if node % 2 else -10000) for node in range(2, 200001)])
suite.add("14_extreme", "combined_maxima", EXTREME_TREE)

suite.add_many("15_envelope", [
    "008 02 03\n003\n005\n007\n01 03 1\n02 03 10\n03 04 -2\n04 05 -1\n05 07 6\n05 06 5\n04 08 3\n",
    "8 2 3\r\n3\r\n5\r\n7\r\n1 3 1\r\n2 3 10\r\n3 4 -2\r\n4 5 -1\r\n5 7 6\r\n5 6 5\r\n4 8 3\r\n",
    "8 2 3 \n3 \n5 \n7 \n1 3 1 \n2 3 10 \n3 4 -2 \n4 5 -1 \n5 7 6 \n5 6 5 \n4 8 3",
])
suite.add("15_envelope", "no_final_newline",
          "8 2 3\n3\n5\n7\n1 3 1\n2 3 10\n3 4 -2\n4 5 -1\n5 7 6\n5 6 5\n4 8 3",
          raw=True)

DEEP_CHAIN = chain(200000, 200000, list(range(1, 200001)),
                   [generator.choice([-10000, -9999, 9999, 10000])
                    for _ in range(199999)])
suite.add("16_recursion", "deep_chain", DEEP_CHAIN)

WIDE_STAR = star(200000, 200000, list(range(1, 200001)),
                 [generator.randint(-10000, 10000) for _ in range(199999)])
suite.add("17_memory", "wide_star", WIDE_STAR)

suite.skip("18_precision", "all values are integer sums; the statement has no floating point")
suite.skip("19_collision", "the statement defines no hash container or key set")
suite.add("20_heuristic_trap", "longest_edge_is_not_the_path",
          star(4, 0, [], [100, 99, 98]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
