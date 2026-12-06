#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

MAX_NODES = 100000


def oracle(text):
    values = [int(token) for token in text.split()]
    cursor = 0
    node_count = values[cursor]
    cursor += 1
    adjacency = [[] for _ in range(node_count + 1)]
    for _ in range(node_count - 1):
        first = values[cursor]
        second = values[cursor + 1]
        cursor += 2
        adjacency[first].append(second)
        adjacency[second].append(first)
    instruction_count = values[cursor]
    cursor += 1
    white = set()
    nearest = None
    answers = []

    def recompute():
        distances = [-1] * (node_count + 1)
        queue = deque()
        for node in white:
            distances[node] = 0
            queue.append(node)
        while queue:
            current = queue.popleft()
            next_distance = distances[current] + 1
            for neighbor in adjacency[current]:
                if distances[neighbor] == -1:
                    distances[neighbor] = next_distance
                    queue.append(neighbor)
        return distances

    for _ in range(instruction_count):
        kind = values[cursor]
        node = values[cursor + 1]
        cursor += 2
        if kind == 0:
            if node in white:
                white.remove(node)
            else:
                white.add(node)
            nearest = None
        else:
            if nearest is None:
                nearest = recompute()
            answers.append(str(nearest[node]))
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE = """10
1 2
1 3
2 4
1 5
1 6
4 7
7 8
5 9
1 10
10
0 6
0 6
0 6
1 3
0 1
0 1
1 3
1 10
1 4
1 6
"""
SAMPLE_OUT = "2\n2\n2\n3\n0\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2\n0 1\n1 1\n") == "0\n"
assert oracle("2\n1 2\n3\n1 1\n0 2\n1 1\n") == "-1\n1\n"
assert oracle("3\n1 2\n2 3\n4\n0 3\n1 1\n0 2\n1 1\n") == "2\n1\n"


def case_text(node_count, edges, instructions):
    lines = [str(node_count)]
    lines.extend(f"{first} {second}" for first, second in edges)
    lines.append(str(len(instructions)))
    lines.extend(f"{kind} {node}" for kind, node in instructions)
    return "\n".join(lines) + "\n"


def random_tree(rng, node_count):
    return [(node, rng.randint(1, node - 1)) for node in range(2, node_count + 1)]


def path_tree(node_count):
    return [(node - 1, node) for node in range(2, node_count + 1)]


def star_tree(node_count):
    return [(1, node) for node in range(2, node_count + 1)]


def large_path_queries(node_count, toggle_node, query_node, query_count):
    instructions = [(0, toggle_node)]
    instructions.extend((1, query_node) for _ in range(query_count))
    return instructions


def mixed_large(rng, node_count, toggle_count, instruction_count):
    instructions = []
    for index in range(instruction_count):
        if index < toggle_count:
            instructions.append((0, rng.randint(1, node_count)))
        else:
            instructions.append((1, rng.randint(1, node_count)))
    return instructions


def random_case(rng):
    node_count = rng.randint(1, 300)
    edges = random_tree(rng, node_count) if node_count > 1 else []
    instruction_count = rng.randint(1, 300)
    instructions = []
    for _ in range(instruction_count):
        if rng.random() < 0.4:
            instructions.append((0, rng.randint(1, node_count)))
        else:
            instructions.append((1, rng.randint(1, node_count)))
    return case_text(node_count, edges, instructions)


def tree_edges(node_count, shape):
    if node_count == 1:
        return []
    if node_count == 2:
        return [(1, 2)]
    if shape == 0:
        return [(1, 2), (1, 3)]
    if shape == 1:
        return [(1, 2), (2, 3)]
    return [(1, 3), (2, 3)]


def exhaustive_cases():
    cases = []
    for node_count in (1, 2, 3):
        shapes = 1 if node_count == 1 else (1 if node_count == 2 else 3)
        options = []
        for node in range(1, node_count + 1):
            options.append((0, node))
            options.append((1, node))
        for shape in range(shapes):
            edges = tree_edges(node_count, shape)
            for first in options:
                for second in options:
                    instruction_text = (str(node_count) + "\n" +
                                        "".join(f"{a} {b}\n" for a, b in edges) +
                                        "2\n" + f"{first[0]} {first[1]}\n" +
                                        f"{second[0]} {second[1]}\n")
                    label = f"n{node_count}_s{shape}_{first[0]}{first[1]}_{second[0]}{second[1]}"
                    cases.append((label, instruction_text))
    return cases


def build():
    suite = Suite("QTREE5", oracle, ROOT, level=2,
                  max_input_bytes=2300000, max_output_bytes=600000)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_node", case_text(
        1, [], [(1, 1), (0, 1), (1, 1), (0, 1), (1, 1)]))
    suite.add("02_tiny", "no_white", case_text(
        3, [(1, 2), (2, 3)], [(1, 1), (1, 3), (0, 2), (1, 1)]))

    suite.add("03_boundary", "two_nodes", case_text(
        2, [(1, 2)], [(0, 1), (1, 2), (0, 1), (1, 2)]))
    suite.add("03_boundary", "max_path_single_query", case_text(
        MAX_NODES, path_tree(MAX_NODES), [(0, 1), (1, MAX_NODES)]))

    suite.add("04_structured", "path", case_text(
        1000, path_tree(1000),
        [(0, index) for index in range(1, 21)] + [(1, index) for index in range(1, 21)]))
    suite.add("04_structured", "star", case_text(
        1000, star_tree(1000),
        [(0, 1)] + [(1, index) for index in range(1, 31)]))
    suite.add("04_structured", "binary_heap", case_text(
        1000, [(node // 2, node) for node in range(2, 1001)],
        [(0, node) for node in range(1, 21)] + [(1, node) for node in range(1, 21)]))

    rng = random.Random(20261204)
    suite.add("05_adversarial", "random_tree", case_text(
        MAX_NODES, random_tree(rng, MAX_NODES), mixed_large(rng, MAX_NODES, 20, MAX_NODES)))

    suite.random_cases(lambda rng, count: random_case(rng), seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_cases)

    suite.add("08_max_input", "max_random_tree", case_text(
        MAX_NODES, random_tree(rng, MAX_NODES), mixed_large(rng, MAX_NODES, 10, MAX_NODES)))
    suite.add("09_max_output", "max_distance_queries", case_text(
        MAX_NODES, path_tree(MAX_NODES),
        large_path_queries(MAX_NODES, 1, MAX_NODES, MAX_NODES - 1)))

    suite.add("10_format", "crlf_tabs", "3\r\n1\t2\r\n2\t3\r\n\r\n4\r\n0 1\r\n1 3\r\n0 1\r\n1 3\r\n")
    suite.add("10_format", "leading_zeros", "0004\n0001 0002\n0002 0003\n0003 0004\n2\n0000 0003\n0001 0004\n")

    suite.add("11_state", "toggle_cycle", case_text(
        5, [(1, 2), (2, 3), (3, 4), (4, 5)],
        [(0, 3), (0, 3), (0, 3), (1, 1), (0, 3), (1, 5), (1, 1), (0, 5), (1, 5)]))
    suite.add("11_state", "repeated_block", case_text(
        6, [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6)],
        [(0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5)]))

    suite.add("12_numeric", "max_distance", case_text(
        MAX_NODES, path_tree(MAX_NODES),
        [(0, 1), (0, MAX_NODES), (1, 1), (1, MAX_NODES), (0, 1), (1, MAX_NODES)]))
    suite.add("12_numeric", "many_toggles", case_text(
        100000, path_tree(100000),
        [(0, index) for index in range(1, 51)] + [(1, 100000)]))

    suite.add("13_long_run", "long_path", case_text(
        MAX_NODES, path_tree(MAX_NODES),
        mixed_large(rng, MAX_NODES, 60, MAX_NODES)))
    suite.add("14_extreme", "combined_maxima", case_text(
        MAX_NODES, path_tree(MAX_NODES),
        large_path_queries(MAX_NODES, MAX_NODES, 1, MAX_NODES - 1)))

    suite.add("15_envelope", "no_trailing_newline", "2\n1 2\n2\n0 1\n1 2", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t2\r\n\r\n1\t2\r\n3\r\n0\t1\r\n1\t2\r\n1\t1\r\n")

    suite.add("16_recursion", "deepest_path", case_text(
        MAX_NODES, path_tree(MAX_NODES), [(0, 50000), (1, 1), (1, MAX_NODES)]))
    suite.add("17_memory", "largest_star", case_text(
        100000, star_tree(100000), [(0, 1)] + [(1, node) for node in range(2, 102)]))
    suite.skip("18_precision", "all distances are integer edge counts and the statement has no floating-point value")
    suite.skip("19_collision", "the statement has no hash container or string key that can collide")
    suite.skip("20_heuristic_trap", "the demanded distance is exact and no greedy or approximate choice exists")

    report = suite.write()
    print(f"QTREE5 suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
