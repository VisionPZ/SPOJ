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

MAX_NODES = 10000
MAX_EDGES = 20000


def oracle(text):
    values = [int(token) for token in text.split()]
    if len(values) < 2:
        return ""
    node_count, edge_count = values[0], values[1]
    if edge_count != node_count - 1:
        return "NO\n"
    adjacency = [[] for _ in range(node_count + 1)]
    for index in range(edge_count):
        u = values[2 + 2 * index]
        v = values[3 + 2 * index]
        if u == v or u < 1 or u > node_count or v < 1 or v > node_count:
            return "NO\n"
        adjacency[u].append(v)
        adjacency[v].append(u)
    seen = [False] * (node_count + 1)
    queue = deque([1])
    seen[1] = True
    reached = 0
    while queue:
        current = queue.popleft()
        reached += 1
        for neighbour in adjacency[current]:
            if not seen[neighbour]:
                seen[neighbour] = True
                queue.append(neighbour)
    return "YES\n" if reached == node_count else "NO\n"


def case_text(node_count, edges):
    return f"{node_count} {len(edges)}\n" + "".join(f"{u} {v}\n" for u, v in edges)


assert oracle("3 2\n1 2\n2 3\n") == "YES\n"
assert oracle("3 3\n1 2\n2 3\n1 3\n") == "NO\n"
assert oracle("4 3\n1 2\n3 4\n3 4\n") == "NO\n"
assert oracle("1 0\n") == "YES\n"

MAX_INPUT = case_text(MAX_NODES, [(random.Random(2026).randint(1, MAX_NODES),
                                  random.Random(2027).randint(1, MAX_NODES))
                                 for _ in range(MAX_EDGES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("PT07Y", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len("YES\n"))
suite.sample(case_text(3, [(1, 2), (2, 3)]))
suite.add_many("02_tiny", [
    case_text(1, []),
    case_text(2, [(1, 2)]),
    case_text(2, []),
    case_text(5, [(1, 2), (2, 3), (3, 4), (4, 5)]),
    case_text(3, [(1, 2), (1, 3)]),
    case_text(3, []),
])
suite.add_many("03_boundary", [
    case_text(MAX_NODES - 1, [(index, index + 1) for index in range(1, MAX_NODES - 1)]),
    case_text(MAX_NODES, []),
    case_text(2, [(2, 1)]),
    case_text(2, [(1, 2), (1, 2)]),
    case_text(3, [(1, 2), (1, 2)]),
])
suite.add_many("04_structured", [
    case_text(10000, [(1, index) for index in range(2, 10001)]),
    case_text(10000, [((index + 1) % 10000 + 1, index + 1) for index in range(10000)]),
    case_text(10000, [(index, index + 1) for index in range(1, 5000)] + [(5000 + index, 5000 + index + 1) for index in range(1, 5000)]),
    case_text(10, [(index, index + 1) for index in range(1, 10)] + [(1, 10)]),
])
suite.add_many("05_adversarial", [
    case_text(4, [(1, 2), (1, 2), (3, 4)]),
    case_text(4, [(1, 2), (2, 3), (3, 3)]),
    case_text(10000, [(index, index + 1) for index in range(1, 10000)] + [(1, 5000)]),
    case_text(5, [(1, 2), (2, 3), (4, 5), (5, 4)]),
])


def random_block(generator, count):
    node_count = generator.randint(5, 200)
    edge_count = generator.choice([max(0, node_count - 1), node_count - 1,
                                   generator.randint(0, 400)])
    edges = [(generator.randint(1, node_count), generator.randint(1, node_count))
             for _ in range(edge_count)]
    return case_text(node_count, edges)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(1, 5) for b in range(a, 5)]
    for start in range(0, 2 ** len(pairs), 20):
        chunk = []
        for mask in range(start, min(start + 20, 2 ** len(pairs))):
            edges = [pair for index, pair in enumerate(pairs) if mask >> index & 1]
            chunk.append(case_text(4, edges))
        yield f"g{start:03d}", "\n".join(text.rstrip("\n") for text in chunk) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "tree_max", case_text(MAX_NODES, [(index, index + 1) for index in range(1, MAX_NODES)]),
          expected="YES\n")
suite.add("10_format", "leading_spaces", " 3  2 \n 1  2 \n 2  3 \n")
suite.add("10_format", "crlf", "3 2\r\n1 2\r\n2 3\r\n")
suite.add("10_format", "tabs", "3\t2\n1\t2\n2\t3\n")
suite.add_many("11_state", [
    case_text(10, [(index, index + 1) for index in range(1, 10)]),
    case_text(11, [(index, index + 1) for index in range(1, 11)]),
    case_text(12, [(index, index + 1) for index in range(1, 12)]),
])
suite.add("12_numeric", "max_labels", case_text(MAX_NODES, [(MAX_NODES, 1)] + [
    (index, index + 1) for index in range(1, MAX_NODES - 1)]))
suite.add("13_long_run", "many_edges", case_text(MAX_NODES, [
    (index % MAX_NODES + 1, (index * 7) % MAX_NODES + 1) for index in range(MAX_EDGES)]))
suite.add("14_extreme", "max_combined", case_text(MAX_NODES, [
    (index % MAX_NODES + 1, (index * 13) % MAX_NODES + 1) for index in range(MAX_EDGES)]))
suite.add("15_envelope", "no_final_newline", "3 2\n1 2\n2 3", raw=True)
suite.skip("16_recursion",
           "the union-find is an iterative loop with path compression and no recursion")
suite.skip("17_memory",
           "one parent array of 10001 integers is the only allocation, far below the limit")
suite.skip("18_precision", "the answer is YES or NO from exact integer comparisons only")
suite.skip("19_collision", "the disjoint set is a direct-indexed array, not a hash container")
suite.skip("20_heuristic_trap",
           "the edge-count shortcut plus the component count is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
