#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIZE = 120


class Dinic:
    def __init__(self, nodes):
        self.nodes = nodes
        self.graph = [[] for _ in range(nodes)]

    def add_edge(self, source, target):
        self.graph[source].append([target, 1, len(self.graph[target])])
        self.graph[target].append([source, 0, len(self.graph[source]) - 1])

    def max_flow(self, source, sink):
        flow = 0
        while True:
            level = [-1] * self.nodes
            level[source] = 0
            queue = [source]
            for node in queue:
                for target, capacity, _ in self.graph[node]:
                    if capacity > 0 and level[target] < 0:
                        level[target] = level[node] + 1
                        queue.append(target)
            if level[sink] < 0:
                return flow
            cursor = [0] * self.nodes

            def push(node, pushed):
                if node == sink:
                    return pushed
                while cursor[node] < len(self.graph[node]):
                    edge = self.graph[node][cursor[node]]
                    target, capacity, reverse = edge
                    if capacity > 0 and level[target] == level[node] + 1:
                        moved = push(target, min(pushed, capacity))
                        if moved:
                            edge[1] -= moved
                            self.graph[target][reverse][1] += moved
                            return moved
                    cursor[node] += 1
                return 0

            while True:
                pushed = push(source, 10 ** 9)
                if not pushed:
                    break
                flow += pushed


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        count = int(tokens[cursor])
        cursor += 1
        edges = []
        for _ in range(count):
            row = int(tokens[cursor])
            column = int(tokens[cursor + 1])
            cursor += 2
            edges.append((row, column))
        edges = sorted(set(edges))
        flow_net = Dinic(2 * SIZE + 2)
        source = 2 * SIZE
        sink = source + 1
        for row in range(SIZE):
            flow_net.add_edge(source, row)
        for column in range(SIZE):
            flow_net.add_edge(SIZE + column, sink)
        for row, column in edges:
            flow_net.add_edge(row, SIZE + column)
        answers.append(str(flow_net.max_flow(source, sink)))
    return "\n".join(answers) + "\n"


def brute_small(rows, columns, edges):
    best = len(edges)
    for mask in range(1 << rows):
        chosen_rows = [row for row in range(rows) if mask & (1 << row)]
        needed = set()
        for row, column in edges:
            if row not in chosen_rows:
                needed.add(column)
        best = min(best, len(chosen_rows) + len(needed))
    return best


def write(name, cases):
    body = [str(len(cases)) + "\n"]
    for cells in cases:
        body.append(str(len(cells)) + "\n")
        body.extend(f"{row} {column}\n" for row, column in cells)
    input_text = "".join(body)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


assert oracle("2\n3\n1 0\n2 0\n3 0\n4\n1 1\n2 2\n3 3\n4 4\n") == "1\n4\n"
assert oracle("1\n1\n0 0\n") == "1\n"

random.seed(20261129)
for _ in range(30):
    row_count = random.randint(1, 5)
    column_count = random.randint(1, 5)
    edges = [(row, column)
             for row in range(row_count) for column in range(column_count)
             if random.random() < 0.5]
    if not edges:
        continue
    text = "1\n" + str(len(edges)) + "\n" + "".join(
        f"{row} {column}\n" for row, column in edges)
    assert int(oracle(text)) == brute_small(row_count, column_count, edges)

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

sample_cases = [[(1, 0), (2, 0), (3, 0)],
                [(1, 1), (2, 2), (3, 3), (4, 4)]]
write("1_sample", sample_cases)

all_cells = [(row, column) for row in range(SIZE) for column in range(SIZE)]
write("2_edges", [
    [(0, column) for column in range(60)],
    [(row, 0) for row in range(60)],
    [(119, 119)],
    [(row, row) for row in range(40)],
    random.sample(all_cells, 10010),
])

write("3_wide", [
    random.sample(all_cells, 10010),
    [(row, column) for row in range(SIZE) for column in range(SIZE)
     if (row + column) % 2 == 0],
    [(row, column) for row in range(SIZE) for column in range(SIZE)
     if row % 3 == 0][:10010],
])

write("4_random", [random.sample(all_cells, random.randint(1, 10010))
                   for _ in range(20)])
write("5_io", [random.sample(all_cells, 10010) for _ in range(20)])
