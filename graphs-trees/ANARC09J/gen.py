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

sys.setrecursionlimit(1000000)
CODE = "ANARC09J"
SAMPLE = "1 3\n512 -1 2048\n2 3\n512 2560 2048\n512 2560 2048\n0 0\n"
ROW_OFFSET = [-1, -2, -2, -1, 1, 2, 2, 1, -1, 0, 1, 0]
COL_OFFSET = [-2, -1, 1, 2, 2, 1, -1, -2, 0, 1, 0, -1]
INFINITY = 10 ** 9


class Dinic:
    def __init__(self, node_count):
        self.node_count = node_count
        self.graph = [[] for _ in range(node_count)]

    def add_edge(self, source, target, capacity):
        self.graph[source].append([target, capacity, len(self.graph[target])])
        self.graph[target].append([source, 0, len(self.graph[source]) - 1])

    def max_flow(self, source, sink):
        total = 0
        graph = self.graph
        node_count = self.node_count
        while True:
            level = [-1] * node_count
            level[source] = 0
            queue = deque([source])
            while queue:
                node = queue.popleft()
                for target, capacity, _ in graph[node]:
                    if capacity > 0 and level[target] < 0:
                        level[target] = level[node] + 1
                        queue.append(target)
            if level[sink] < 0:
                return total
            cursor = [0] * node_count

            def send(node, available):
                if node == sink:
                    return available
                edges = graph[node]
                while cursor[node] < len(edges):
                    edge = edges[cursor[node]]
                    target = edge[0]
                    if edge[1] > 0 and level[target] == level[node] + 1:
                        pushed = send(target, min(available, edge[1]))
                        if pushed:
                            edge[1] -= pushed
                            graph[target][edge[2]][1] += pushed
                            return pushed
                    cursor[node] += 1
                return 0

            while True:
                pushed = send(source, INFINITY)
                if not pushed:
                    break
                total += pushed


def min_guards_flow(rows, cols, values):
    left_id = {}
    right_id = {}
    for row in range(rows):
        for col in range(cols):
            if values[row * cols + col] == -1:
                continue
            if (row + col) % 2 == 0:
                left_id[(row, col)] = len(left_id)
            else:
                right_id[(row, col)] = len(right_id)
    left_count = len(left_id)
    right_count = len(right_id)
    source = left_count + right_count
    sink = source + 1
    flow = Dinic(sink + 1)
    for index in left_id.values():
        flow.add_edge(source, index, 1)
    for index in right_id.values():
        flow.add_edge(left_count + index, sink, 1)
    for row in range(rows):
        for col in range(cols):
            artefact = values[row * cols + col]
            if artefact == -1:
                continue
            for bit in range(12):
                if artefact >> bit & 1:
                    target_row = row + ROW_OFFSET[bit]
                    target_col = col + COL_OFFSET[bit]
                    if not (0 <= target_row < rows and 0 <= target_col < cols):
                        continue
                    if values[target_row * cols + target_col] == -1:
                        continue
                    if (row + col) % 2 == 0:
                        left = left_id[(row, col)]
                        right = right_id[(target_row, target_col)]
                    else:
                        left = left_id[(target_row, target_col)]
                        right = right_id[(row, col)]
                    flow.add_edge(left, left_count + right, INFINITY)
    return flow.max_flow(source, sink)


def min_guards_brute(rows, cols, values):
    cells = [(row, col) for row in range(rows) for col in range(cols)
             if values[row * cols + col] != -1]
    index_of = {cell: index for index, cell in enumerate(cells)}
    edges = set()
    for row, col in cells:
        artefact = values[row * cols + col]
        for bit in range(12):
            if artefact >> bit & 1:
                target_row = row + ROW_OFFSET[bit]
                target_col = col + COL_OFFSET[bit]
                if not (0 <= target_row < rows and 0 <= target_col < cols):
                    continue
                if values[target_row * cols + target_col] == -1:
                    continue
                first = index_of[(row, col)]
                second = index_of[(target_row, target_col)]
                edges.add((min(first, second), max(first, second)))
    best = len(cells)
    for mask in range(1 << len(cells)):
        chosen = bin(mask).count("1")
        if chosen >= best:
            continue
        if all((mask >> first & 1) or (mask >> second & 1)
               for first, second in edges):
            best = chosen
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    case_number = 0
    while position + 1 < len(tokens):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        position += 2
        if rows == 0 and cols == 0:
            break
        values = [int(tokens[position + offset]) for offset in range(rows * cols)]
        position += rows * cols
        case_number += 1
        lines.append(f"{case_number}. {min_guards_flow(rows, cols, values)}")
    return "\n".join(lines) + ("\n" if lines else "")


def render(cases):
    parts = []
    for rows, cols, grid in cases:
        parts.append(f"{rows} {cols}\n")
        for row in grid:
            parts.append(" ".join(str(value) for value in row) + "\n")
    parts.append("0 0\n")
    return "".join(parts)


def dense_grid(value=4095, guards=()):
    grid = [[value] * 50 for _ in range(50)]
    for row, col in guards:
        grid[row][col] = -1
    return (50, 50, grid)


def random_grid(rng, max_side):
    rows = rng.randint(1, max_side)
    cols = rng.randint(1, max_side)
    grid = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            if rng.random() < 0.15:
                row.append(-1)
            else:
                row.append(rng.choice([0, 4095, 512, 2048, 2560,
                                       rng.randint(0, 4095),
                                       rng.randint(0, 15)]))
        grid.append(row)
    return (rows, cols, grid)


def random_block(rng, per_seed):
    return render([random_grid(rng, 4) for _ in range(per_seed)])


def exhaustive_inputs():
    values = [-1, 0, 1, 2, 3]
    two_by_two = []
    for first in values:
        for second in values:
            for third in values:
                for fourth in values:
                    two_by_two.append((2, 2, [[first, second], [third, fourth]]))
    yield ("two_by_two_all_types", render(two_by_two))
    one_by_two = [(1, 2, [[first, second]])
                  for first in values for second in values]
    yield ("one_by_two_all_types", render(one_by_two))
    one_by_one = [(1, 1, [[value]]) for value in values]
    yield ("one_by_one_all_types", render(one_by_one))


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=50000, max_output_bytes=1200)

    assert oracle(SAMPLE) == "1. 0\n2. 2\n"
    for first in (-1, 0, 1, 3):
        for second in (-1, 0, 2):
            for third in (0, 1, 2):
                for fourth in (-1, 3, 0):
                    flat = [first, second, third, fourth]
                    assert (min_guards_brute(2, 2, flat)
                            == min_guards_flow(2, 2, flat)), flat

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        render([(1, 1, [[0]])]),
        render([(1, 1, [[1]])]),
        render([(1, 1, [[4095]])]),
        render([(1, 1, [[-1]])]),
        render([(1, 2, [[512, 2048]])]),
        render([(2, 1, [[512], [2048]])]),
    ])

    suite.add_many("03_boundary", [
        render([(50, 50, [[0] * 50 for _ in range(50)])]),
        render([(50, 50, [[-1] * 50 for _ in range(50)])]),
        render([(1, 50, [[4095] * 50])]),
        render([(50, 1, [[4095] for _ in range(50)])]),
        render([dense_grid(4095, [(0, 0)])]),
    ])

    suite.add_many("04_structured", [
        render([(50, 50, [[4095 if (row + col) % 2 == 0 else 0
                           for col in range(50)] for row in range(50)])]),
        render([(50, 50, [[2048 if col % 2 == 0 else 512
                           for col in range(50)] for row in range(50)])]),
        render([(10, 10, [[512] * 10 for _ in range(10)])]),
        render([(50, 50, [[4095 if row % 2 == 0 else -1
                           for col in range(50)] for row in range(50)])]),
        render([(3, 3, [[4095] * 3 for _ in range(3)])]),
        render([(50, 50, [[4095 if col % 2 == 0 else -1
                           for col in range(50)] for row in range(50)])]),
    ])

    suite.add_many("05_adversarial", [
        render([dense_grid(4095, [(49, 49)])]),
        render([(1, 49, [[4095] * 49])]),
        render([(50, 50, [[1 << 9] * 50 for _ in range(50)])]),
        render([(50, 50, [[1 << 11] * 50 for _ in range(50)])]),
        render([(50, 50, [[4095 if (row * 50 + col) % 3 == 0 else 1
                           for col in range(50)] for row in range(50)])]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "four_dense_halls",
              render([dense_grid() for _ in range(4)]))

    suite.add("09_max_output", "two_hundred_single_cells",
              render([(1, 1, [[0]])] * 200))

    suite.add_many("10_format", [
        " 1  3 \n 512  -1  2048 \n 2 3\n512 2560 2048\n512 2560 2048\n 0 0 \n",
        "1\t3\n512\t-1\t2048\n2\t3\n512\t2560\t2048\n512\t2560\t2048\n0\t0\n",
        SAMPLE.replace("\n", "\r\n"),
        "\n1 3\n\n512 -1 2048\n\n2 3\n512 2560 2048\n512 2560 2048\n\n0 0\n",
        render([(1, 3, [[512, -1, 2048]]), (2, 3, [[512, 2560, 2048], [512, 2560, 2048]]),
                (1, 3, [[512, -1, 2048]]), (2, 3, [[512, 2560, 2048], [512, 2560, 2048]])]),
    ])

    state_grid = (5, 5, [[4095 if (row + col) % 2 == 0 else 512
                         for col in range(5)] for row in range(5)])
    other_grid = (5, 5, [[2048 if row < 2 else -1 for col in range(5)]
                        for row in range(5)])
    suite.add_many("11_state", [
        render([state_grid, state_grid]),
        render([state_grid, other_grid, state_grid, other_grid]),
        render([(4, 4, [[4095] * 4 for _ in range(4)])] * 6),
    ])

    suite.add_many("12_numeric", [
        render([dense_grid(4095, [(25, 25)])]),
        render([(50, 50, [[-1] * 50 if row == 0 else [4095] * 50
                          for row in range(50)])]),
        render([(1, 1, [[4095]]), (1, 1, [[-1]]), (1, 2, [[4095, 4095]])]),
        render([dense_grid(4094)]),
    ])

    suite.add("13_long_run", "three_dense_halls",
              render([dense_grid(4095, [(0, 1)]) for _ in range(3)]))

    suite.add("14_extreme", "combined_maxima",
              render([dense_grid(4095), dense_grid(2047), dense_grid(1023),
                      dense_grid(4095, [(49, 49), (0, 0)])]
                     + [(1, 1, [[4095]])] * 50))

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001 0003\n000512 -0001 0002048\n0000 0000\n", raw=True)
    suite.add("15_envelope", "tabs_crlf",
              "1\t3\r\n512\t-1\t2048\r\n2\t3\r\n512\t2560\t2048\r\n512\t2560\t2048\r\n0\t0\r\n",
              raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "1 3   \n512 -1 2048   \n2 3\n512 2560 2048\n512 2560 2048\n0 0   \n",
              raw=True)
    suite.add("15_envelope", "blank_separators",
              "1\n\n3\n\n512\n\n-1\n\n2048\n\n0\n\n0\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1 1\n" + "0" * 400 + "512\n0 0\n", raw=True)

    suite.add("16_recursion", "deep_augmenting_hall",
              render([dense_grid(4095, [(1, 1)])]))

    suite.add("17_memory", "largest_allocation",
              render([dense_grid(4095, [(49, 0)])]))

    suite.skip("18_precision",
               "the statement counts guards with integer matching; there are no floating point values")
    suite.skip("19_collision",
               "the solution stores the grid and matching in plain arrays; no hash container exists")
    suite.skip("20_heuristic_trap",
               "maximum matching is exact; the statement offers no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
