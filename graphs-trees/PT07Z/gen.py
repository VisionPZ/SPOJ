#!/usr/bin/env python3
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

MAX_NODES = 10000


def diameter_by_dp(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    parent = [0] * (node_count + 1)
    order = []
    stack = [1]
    parent[1] = -1
    while stack:
        node = stack.pop()
        order.append(node)
        for neighbour in adjacency[node]:
            if neighbour != parent[node]:
                parent[neighbour] = node
                stack.append(neighbour)
    down = [0] * (node_count + 1)
    best = 0
    for node in reversed(order):
        first = 0
        second = 0
        for neighbour in adjacency[node]:
            if parent[neighbour] != node:
                continue
            value = down[neighbour] + 1
            if value > first:
                second = first
                first = value
            elif value > second:
                second = value
        down[node] = first
        if first + second > best:
            best = first + second
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    node_count = int(tokens[0])
    edges = [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index]))
             for index in range(node_count - 1)]
    return f"{diameter_by_dp(node_count, edges)}\n"


def case_text(node_count, edges):
    return f"{node_count}\n" + "".join(f"{a} {b}\n" for a, b in edges)


def path_tree(node_count):
    return (node_count, [(index, index + 1) for index in range(1, node_count)])


def star_tree(node_count):
    return (node_count, [(1, index) for index in range(2, node_count + 1)])


def binary_tree(node_count):
    return (node_count, [(index // 2, index) for index in range(2, node_count + 1)])


def random_tree(generator, node_count):
    return (node_count, [(generator.randint(1, node - 1), node)
                         for node in range(2, node_count + 1)])


assert oracle("3\n1 2\n2 3\n") == "2\n"
assert oracle("1\n") == "0\n"
assert oracle("2\n1 2\n") == "1\n"
assert oracle(case_text(5, [(1, 2), (2, 3), (3, 4), (4, 5)])) == "4\n"

MAX_INPUT = case_text(*random_tree(random.Random(20261210), MAX_NODES))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("PT07Z", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len("9999\n"))
suite.sample("3\n1 2\n2 3\n")
suite.add_many("02_tiny", [
    case_text(1, []),
    case_text(2, [(1, 2)]),
    case_text(4, [(1, 2), (2, 3), (3, 4)]),
    case_text(4, [(1, 2), (1, 3), (1, 4)]),
])
suite.add_many("03_boundary", [
    case_text(*path_tree(MAX_NODES - 1)),
    case_text(*star_tree(MAX_NODES)),
    case_text(*binary_tree(MAX_NODES - 2)),
    case_text(*random_tree(random.Random(31), MAX_NODES)),
])
suite.add_many("04_structured", [
    case_text(*path_tree(1000)),
    case_text(*star_tree(1000)),
    case_text(*binary_tree(1000)),
    case_text(*random_tree(random.Random(5), 1000)),
])
suite.add_many("05_adversarial", [
    case_text(6, [(1, 2), (2, 3), (3, 4), (2, 5), (5, 6)]),
    case_text(7, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)]),
    case_text(8, [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8)]),
])


def random_block(generator, count):
    return case_text(*random_tree(generator, generator.randint(10, 300)))


suite.random_cases(random_block, seeds=32, per_seed=40)


def exhaustive_blocks():
    trees = []
    for node_count in range(1, 7):
        for _ in range(20):
            trees.append(case_text(*random_tree(random.Random(node_count * 100 + len(trees)), node_count)))
    for start in range(0, len(trees), 20):
        yield f"g{start:03d}", "\n".join(text.rstrip("\n") for text in trees[start:start + 20]) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "path_max", case_text(*path_tree(MAX_NODES)),
          expected=f"{MAX_NODES - 1}\n")
suite.add("10_format", "leading_spaces", " 3 \n 1  2 \n 2  3 \n")
suite.add("10_format", "crlf", "3\r\n1 2\r\n2 3\r\n")
suite.add("10_format", "tabs", "3\n1\t2\n2\t3\n")
suite.add_many("11_state", [
    case_text(*path_tree(50)),
    case_text(*path_tree(51)),
    case_text(*path_tree(52)),
])
suite.add("12_numeric", "max_labels", case_text(MAX_NODES, [(MAX_NODES, 1)] + [
    (index, index + 1) for index in range(1, MAX_NODES - 1)]))
suite.add("13_long_run", "many_edges", case_text(*random_tree(random.Random(77), MAX_NODES)))
suite.add("14_extreme", "binary_max", case_text(*binary_tree(MAX_NODES)))
suite.add("15_envelope", "no_final_newline", "3\n1 2\n2 3", raw=True)
suite.skip("16_recursion",
           "both passes are iterative breadth-first searches with an explicit queue")
suite.skip("17_memory",
           "four arrays of 10001 integers hold the whole tree, far below 1536 MB")
suite.skip("18_precision", "the answer is an exact integer hop count with no arithmetic rounding")
suite.skip("19_collision", "the tree is stored in flat adjacency arrays, not a hash container")
suite.skip("20_heuristic_trap",
           "the two-pass farthest search and the tree dynamic program are both exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
