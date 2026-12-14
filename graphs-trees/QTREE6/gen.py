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

MAX_NODES = 100000
MAX_OPS = 100000

SAMPLE = """5
1 2
1 3
1 4
1 5
3
0 1
1 1
0 1
"""

SAMPLE_TWO = """7
1 2
1 3
2 4
2 5
3 6
3 7
4
0 1
1 1
0 2
0 3
"""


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
    color = [1] * (node_count + 1)
    sizes = None
    answers = []
    for _ in range(instruction_count):
        kind = values[cursor]
        node = values[cursor + 1]
        cursor += 2
        if kind == 1:
            color[node] ^= 1
            sizes = None
            continue
        if sizes is None:
            sizes = [0] * (node_count + 1)
            seen = [0] * (node_count + 1)
            for start in range(1, node_count + 1):
                if seen[start]:
                    continue
                component_color = color[start]
                seen[start] = 1
                stack = [start]
                component = []
                while stack:
                    current = stack.pop()
                    component.append(current)
                    for neighbor in adjacency[current]:
                        if not seen[neighbor] and color[neighbor] == component_color:
                            seen[neighbor] = 1
                            stack.append(neighbor)
                total = len(component)
                for member in component:
                    sizes[member] = total
        answers.append(str(sizes[node]))
    return "\n".join(answers) + "\n" if answers else ""


assert oracle(SAMPLE) == "5\n1\n"
assert oracle(SAMPLE_TWO) == "7\n3\n3\n"
assert oracle("1\n1\n0 1\n") == "1\n"
assert oracle("1\n3\n1 1\n0 1\n1 1\n") == "1\n"
assert oracle("2\n1 2\n4\n1 1\n0 2\n0 1\n1 1\n") == "1\n1\n"


def case_text(node_count, edges, operations):
    lines = [str(node_count)]
    lines.extend(f"{first} {second}" for first, second in edges)
    lines.append(str(len(operations)))
    lines.extend(f"{kind} {node}" for kind, node in operations)
    return "\n".join(lines) + "\n"


def path_tree(node_count):
    return [(node - 1, node) for node in range(2, node_count + 1)]


def star_tree(node_count):
    return [(1, node) for node in range(2, node_count + 1)]


def binary_tree(node_count):
    return [(node // 2, node) for node in range(2, node_count + 1)]


def random_tree(rng, node_count):
    return [(rng.randint(1, node - 1), node) for node in range(2, node_count + 1)]


def mixed_operations(rng, node_count, operation_count, toggle_share):
    operations = []
    for _ in range(operation_count):
        node = rng.randint(1, node_count)
        if rng.random() < toggle_share:
            operations.append((1, node))
        else:
            operations.append((0, node))
    return operations


def max_input_document():
    generator = random.Random(20261214)
    edges = random_tree(generator, MAX_NODES)
    operations = []
    for index in range(MAX_OPS):
        node = generator.randint(1, MAX_NODES)
        if index % 9999 == 7777:
            operations.append((1, node))
        else:
            operations.append((0, node))
    return case_text(MAX_NODES, edges, operations)


def max_output_document():
    operations = [(0, 1) for _ in range(MAX_OPS)]
    return case_text(MAX_NODES, star_tree(MAX_NODES), operations)


def random_document(rng, count):
    node_count = rng.randint(1, 300)
    shape = rng.randrange(4)
    if node_count == 1 or shape == 3:
        edges = random_tree(rng, node_count) if node_count > 1 else []
    elif shape == 0:
        edges = path_tree(node_count)
    elif shape == 1:
        edges = star_tree(node_count)
    else:
        edges = binary_tree(node_count)
    operation_count = rng.randint(1, 300)
    operations = mixed_operations(rng, node_count, operation_count, rng.choice([0.2, 0.5, 0.8]))
    return case_text(node_count, edges, operations)


MAX_INPUT = max_input_document()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = max_output_document()
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QTREE6", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text(1, [], [(0, 1)]),
    case_text(1, [], [(1, 1), (0, 1), (1, 1), (0, 1)]),
    case_text(2, [(1, 2)], [(0, 1), (1, 1), (0, 2), (1, 1), (0, 1)]),
    case_text(3, [(1, 2), (2, 3)], [(1, 2), (0, 2), (1, 2), (0, 1), (0, 3)]),
])
suite.add_many("03_boundary", [
    case_text(MAX_NODES, path_tree(MAX_NODES), [(0, MAX_NODES)]),
    case_text(MAX_NODES, star_tree(MAX_NODES), [(1, 1), (0, 2)]),
    case_text(2, [(1, 2)], [(0, 2), (1, 1), (0, 2)]),
    case_text(MAX_NODES, binary_tree(MAX_NODES), [(1, MAX_NODES), (0, MAX_NODES)]),
])
suite.add_many("04_structured", [
    SAMPLE_TWO,
    case_text(1000, path_tree(1000), [(0, node) for node in range(1, 501)]),
    case_text(1000, star_tree(1000), [(1, 1)] + [(0, node) for node in range(2, 101)]),
    case_text(1000, binary_tree(1000),
              [(1, node) for node in range(1, 101)] + [(0, node) for node in range(1, 101)]),
    case_text(1000, path_tree(1000),
              [(1, node) for node in range(1, 1001, 2)] + [(0, 1), (0, 500), (0, 1000)]),
    case_text(1000, path_tree(1000),
              [(1, node) for node in range(2, 1001, 2)] + [(0, 1), (0, 500), (0, 1000)]),
])
generator = random.Random(20261215)
suite.add_many("05_adversarial", [
    case_text(2000, star_tree(2000), mixed_operations(generator, 2000, 2000, 0.5)),
    case_text(2000, path_tree(2000), mixed_operations(generator, 2000, 2000, 0.5)),
    case_text(2000, binary_tree(2000), mixed_operations(generator, 2000, 2000, 0.7)),
    case_text(MAX_NODES, path_tree(MAX_NODES),
              [(1, 1), (1, MAX_NODES)] +
              [(0, index) for index in range(1, MAX_NODES + 1, 977)]),
])
suite.random_cases(random_document, seeds=32, per_seed=0)


def exhaustive_blocks():
    index = 0
    for node_count in (1, 2, 3):
        if node_count == 1:
            edges_options = [[]]
        elif node_count == 2:
            edges_options = [[(1, 2)]]
        else:
            edges_options = [[(1, 2), (2, 3)], [(1, 2), (1, 3)]]
        options = []
        for node in range(1, node_count + 1):
            options.append((0, node))
            options.append((1, node))
        if node_count == 3:
            sequences = [options]
        else:
            sequences = [[first, second] for first in options for second in options]
        for edges in edges_options:
            for sequence in sequences:
                yield f"g{index:03d}", case_text(node_count, edges, sequence)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_tree_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "star_all_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2 \n 2  3 \n 3 \n 0  1 \n 1  2 \n 0  3 \n",
    "2\r\n1\t2\r\n3\r\n0\t1\r\n1\t2\r\n0\t1\r\n",
    "0004\n0001 0002\n0002 0003\n0003 0004\n3\n0000 0003\n0001 0004\n0000 0001\n",
])
suite.add_many("11_state", [
    case_text(5, path_tree(5), [(1, 3), (1, 3), (0, 3), (1, 3), (0, 3), (1, 3), (0, 3)]),
    case_text(6, [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6)],
              [(0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5), (0, 1), (1, 4), (1, 5)]),
    case_text(3, path_tree(3), [(0, 2), (1, 2), (0, 2), (1, 2), (0, 2), (1, 2), (0, 2)]),
])
suite.add_many("12_numeric", [
    case_text(MAX_NODES, path_tree(MAX_NODES), [(0, MAX_NODES), (0, 1)]),
    case_text(1, [], [(0, 1), (1, 1), (0, 1)]),
    case_text(MAX_NODES, star_tree(MAX_NODES), [(1, 1), (0, 1), (0, 2), (0, MAX_NODES)]),
])
suite.add("13_long_run", "path_query_sweep", case_text(
    MAX_NODES, path_tree(MAX_NODES),
    [(1, 50000)] + [(0, (index * 37) % MAX_NODES + 1) for index in range(MAX_OPS - 1)]))
suite.add("14_extreme", "combined_maxima", case_text(
    MAX_NODES, binary_tree(MAX_NODES),
    [(1, index * 7919 % MAX_NODES + 1) if index % 10000 == 0
     else (0, index * 104729 % MAX_NODES + 1) for index in range(MAX_OPS)]))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n2\n0 1\n1 2", raw=True)
suite.add("15_envelope", "tabs_crlf", "\t2\r\n\r\n1\t2\r\n3\r\n0\t1\r\n1\t2\r\n1\t1\r\n")
suite.add("16_recursion", "deepest_path", case_text(
    MAX_NODES, path_tree(MAX_NODES), [(0, MAX_NODES), (1, 1), (0, MAX_NODES)]))
suite.add("17_memory", "largest_star", case_text(
    MAX_NODES, star_tree(MAX_NODES), [(0, 1)]))
suite.skip("18_precision",
           "every value is an integer node count and the statement has no floating-point arithmetic")
suite.skip("19_collision",
           "the algorithm compares colors and node indices only, with no hashing anywhere")
suite.skip("20_heuristic_trap",
           "component sizes are exact answers, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
