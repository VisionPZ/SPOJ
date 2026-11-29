#!/usr/bin/env python3
import itertools
import os
import random
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))


def min_cost_flow(cover_size, vertex_count, costs, edges):
    node_count = 2 * vertex_count + 2
    source = 0
    sink = node_count - 1
    graph = [[] for _ in range(node_count)]

    def add_arc(start, end, capacity, cost):
        forward = [end, capacity, cost, len(graph[end])]
        backward = [start, 0, -cost, len(graph[start])]
        graph[start].append(forward)
        graph[end].append(backward)

    for start, end in edges:
        add_arc(start + 1, vertex_count + end + 1, 1, 0)
    for vertex in range(vertex_count):
        add_arc(source, vertex + 1, 1, costs[vertex])
        add_arc(vertex_count + vertex + 1, sink, 1, costs[vertex])

    total = 0
    for _ in range(cover_size):
        distance = [10 ** 12] * node_count
        distance[source] = 0
        previous = [None] * node_count
        queued = [False] * node_count
        queue = deque([source])
        queued[source] = True
        while queue:
            current = queue.popleft()
            queued[current] = False
            for index, arc in enumerate(graph[current]):
                end, capacity, cost, _ = arc
                if capacity > 0 and distance[current] + cost < distance[end]:
                    distance[end] = distance[current] + cost
                    previous[end] = (current, index)
                    if not queued[end]:
                        queued[end] = True
                        queue.append(end)
        if distance[sink] >= 10 ** 12:
            return None
        current = sink
        while current != source:
            before, index = previous[current]
            arc = graph[before][index]
            arc[1] -= 1
            graph[current][arc[3]][1] += 1
            total += arc[2]
            current = before
    return total


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        cover_size = int(tokens[cursor]); cursor += 1
        vertex_count = int(tokens[cursor]); cursor += 1
        edge_count = int(tokens[cursor]); cursor += 1
        costs = [int(tokens[cursor + index]) for index in range(vertex_count)]
        cursor += vertex_count
        edges = []
        for _ in range(edge_count):
            start = int(tokens[cursor]) - 1
            end = int(tokens[cursor + 1]) - 1
            cursor += 2
            edges.append((start, end))
        result = min_cost_flow(cover_size, vertex_count, costs, edges)
        answers.append("NONE" if result is None else str(result))
    return "\n".join(answers) + "\n"


def brute_force(cover_size, vertex_count, costs, edges):
    best = None
    for chosen in itertools.combinations(edges, cover_size):
        starts = [start for start, _ in chosen]
        ends = [end for _, end in chosen]
        if len(set(starts)) != cover_size or len(set(ends)) != cover_size:
            continue
        value = sum(costs[start] + costs[end] for start, end in chosen)
        if best is None or value < best:
            best = value
    return best


def render(cases):
    body = [str(len(cases))]
    for cover_size, vertex_count, costs, edges in cases:
        body.append(f"{cover_size} {vertex_count} {len(edges)}")
        body.extend(str(cost) for cost in costs)
        body.extend(f"{start + 1} {end + 1}" for start, end in edges)
    return "\n".join(body) + "\n"


def write(name, cases):
    text = render(cases)
    with open(os.path.join(ROOT, "in", name + ".txt"), "w") as handle:
        handle.write(text)
    with open(os.path.join(ROOT, "out", name + ".out"), "w") as handle:
        handle.write(oracle(text))


SAMPLE_TEXT = ("1\n4 6 9\n5\n4\n6\n10\n2\n3\n"
               "1 2\n1 4\n2 4\n3 2\n4 3\n5 4\n6 3\n5 6\n6 5\n")
assert oracle(SAMPLE_TEXT) == "33\n"
assert oracle(render([(1, 3, [4, 5, 6], [])])) == "NONE\n"
assert oracle(render([(1, 2, [-5, 3], [(0, 1)])])) == "-2\n"
assert oracle(render([(2, 2, [1, 2], [(0, 1), (0, 1), (1, 0)])])) == "6\n"

checker = random.Random(60013)
for _ in range(80):
    vertex_count = checker.randint(2, 6)
    costs = [checker.randint(-9, 9) for _ in range(vertex_count)]
    edges = []
    for start in range(vertex_count):
        for end in range(vertex_count):
            if checker.random() < 0.45:
                edges.append((start, end))
    cover_size = checker.randint(1, min(3, vertex_count))
    case = (cover_size, vertex_count, costs, edges)
    reference = oracle(render([case])).strip()
    brute = brute_force(cover_size, vertex_count, costs, edges)
    expected = "NONE" if brute is None else str(brute)
    assert reference == expected, (reference, expected)


def build():
    write("1_sample", [(4, 6, [5, 4, 6, 10, 2, 3],
                        [(0, 1), (0, 3), (1, 3), (2, 1), (3, 2),
                         (4, 3), (5, 2), (4, 5), (5, 4)])])

    write("2_edges", [
        (1, 3, [4, 5, 6], []),
        (1, 2, [-5, 3], [(0, 1)]),
        (1, 2, [-5, 3], [(1, 0), (1, 0)]),
        (2, 2, [1, 2], [(0, 1), (0, 1), (1, 0)]),
        (3, 4, [2, 3, 4, 5], [(0, 0), (1, 2), (2, 3), (3, 1), (2, 1)]),
        (1, 4, [-100000, -100000, 100000, 100000], [(0, 2), (1, 3)]),
    ])

    wide_rng = random.Random(20261129)
    wide_costs = [wide_rng.randint(-100000, 100000) for _ in range(100)]
    wide_edges = set()
    while len(wide_edges) < 1500:
        wide_edges.add((wide_rng.randrange(100), wide_rng.randrange(100)))
    write("3_wide", [(40, 100, wide_costs, sorted(wide_edges))])

    random_cases = []
    for _ in range(15):
        vertex_count = wide_rng.randint(5, 60)
        costs = [wide_rng.randint(-100000, 100000) for _ in range(vertex_count)]
        edge_count = wide_rng.randint(vertex_count, 800)
        edges = [(wide_rng.randrange(vertex_count), wide_rng.randrange(vertex_count))
                 for _ in range(edge_count)]
        random_cases.append((wide_rng.randint(1, 15), vertex_count, costs, edges))
    write("4_random", random_cases)

    io_rng = random.Random(98765)
    io_cases = []
    for _ in range(20):
        costs = [io_rng.randint(-100000, 100000) for _ in range(200)]
        edges = [(io_rng.randrange(200), io_rng.randrange(200)) for _ in range(3000)]
        io_cases.append((10, 200, costs, edges))
    write("5_io", io_cases)


os.makedirs(os.path.join(ROOT, "in"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "in", "1_sample.txt"), "w") as handle:
    handle.write(SAMPLE_TEXT)
with open(os.path.join(ROOT, "out", "1_sample.out"), "w") as handle:
    handle.write(oracle(SAMPLE_TEXT))
build()
