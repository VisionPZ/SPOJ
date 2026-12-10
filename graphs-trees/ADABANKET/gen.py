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

sys.setrecursionlimit(20000)


def blank(size):
    return [[0] * size for _ in range(size)]


def from_edges(size, edges):
    matrix = blank(size)
    for first, second in edges:
        matrix[first][second] = 1
        matrix[second][first] = 1
    return matrix


def path_graph(size):
    return from_edges(size, [(index, index + 1) for index in range(size - 1)])


def cycle_graph(size):
    return from_edges(size, [(index, (index + 1) % size) for index in range(size)])


def star_graph(size):
    return from_edges(size, [(0, index) for index in range(1, size)])


def clique_graph(size):
    return from_edges(size, [(first, second) for first in range(size)
                             for second in range(first + 1, size)])


def complete_bipartite(left_size, right_size):
    return from_edges(left_size + right_size,
                      [(left, left_size + right) for left in range(left_size)
                       for right in range(right_size)])


def two_cliques(first_size, second_size, bridge_count):
    matrix = blank(first_size + second_size)
    for first in range(first_size):
        for second in range(first + 1, first_size):
            matrix[first][second] = matrix[second][first] = 1
    for first in range(second_size):
        for second in range(first + 1, second_size):
            matrix[first_size + first][first_size + second] = 1
            matrix[first_size + second][first_size + first] = 1
    for bridge in range(bridge_count):
        matrix[bridge][first_size + bridge] = 1
        matrix[first_size + bridge][bridge] = 1
    return matrix


def clique_chain(block_count, block_size, bridge_count):
    matrix = blank(block_count * block_size)
    for block in range(block_count):
        offset = block * block_size
        for first in range(block_size):
            for second in range(first + 1, block_size):
                matrix[offset + first][offset + second] = 1
                matrix[offset + second][offset + first] = 1
    for block in range(block_count - 1):
        left = block * block_size
        right = (block + 1) * block_size
        for bridge in range(bridge_count):
            matrix[left + bridge][right + bridge] = 1
            matrix[right + bridge][left + bridge] = 1
    return matrix


def random_graph(size, rng, probability):
    matrix = blank(size)
    for vertex in range(1, size):
        parent = rng.randrange(vertex)
        matrix[vertex][parent] = 1
        matrix[parent][vertex] = 1
    for first in range(size):
        for second in range(first + 1, size):
            if rng.random() < probability:
                matrix[first][second] = 1
                matrix[second][first] = 1
    return matrix


def connected(matrix):
    size = len(matrix)
    seen = [False] * size
    seen[0] = True
    queue = [0]
    for node in queue:
        for neighbor in range(size):
            if matrix[node][neighbor] and not seen[neighbor]:
                seen[neighbor] = True
                queue.append(neighbor)
    return all(seen)


def graph_text(matrix):
    size = len(matrix)
    lines = [str(size)]
    lines.extend(" ".join(str(value) for value in row) for row in matrix)
    return "\n".join(lines) + "\n"


def parse(text):
    tokens = text.split()
    size = int(tokens[0])
    matrix = blank(size)
    position = 1
    for row in range(size):
        for column in range(size):
            matrix[row][column] = int(tokens[position])
            position += 1
    return matrix


def max_flow(graph, target, capacity, source, sink, ceiling, touched):
    size = len(graph)
    flow = 0
    level = [0] * size
    current = [0] * size
    while flow < ceiling:
        for index in range(size):
            level[index] = -1
        level[source] = 0
        queue = [source]
        for node in queue:
            for edge in graph[node]:
                if capacity[edge] > 0:
                    neighbor = target[edge]
                    if level[neighbor] < 0:
                        level[neighbor] = level[node] + 1
                        queue.append(neighbor)
        if level[sink] < 0:
            break
        for index in range(size):
            current[index] = 0

        def push(node, pushed):
            if node == sink:
                return pushed
            edges = graph[node]
            while current[node] < len(edges):
                edge = edges[current[node]]
                neighbor = target[edge]
                if capacity[edge] > 0 and level[neighbor] == level[node] + 1:
                    sent = push(neighbor, min(pushed, capacity[edge]))
                    if sent:
                        capacity[edge] -= sent
                        capacity[edge ^ 1] += sent
                        touched.append(edge)
                        touched.append(edge ^ 1)
                        return sent
                current[node] += 1
            return 0

        while flow < ceiling:
            sent = push(source, ceiling - flow)
            if not sent:
                break
            flow += sent
    return flow


def cut_value(matrix):
    size = len(matrix)
    graph = [[] for _ in range(size)]
    target = []
    capacity = []
    for row in range(size):
        for column in range(row + 1, size):
            if matrix[row][column]:
                graph[row].append(len(target))
                target.append(column)
                capacity.append(1)
                graph[column].append(len(target))
                target.append(row)
                capacity.append(1)
    saved = capacity[:]
    best = min(sum(row) for row in matrix)
    touched = []
    for sink in range(1, size):
        value = max_flow(graph, target, capacity, 0, sink, best, touched)
        for edge in touched:
            capacity[edge] = saved[edge]
        del touched[:]
        if value < best:
            best = value
        if best <= 1:
            break
    return best


def brute_cut(matrix):
    size = len(matrix)
    best = size * size
    for mask in range(1, 1 << size):
        if mask == (1 << size) - 1:
            continue
        total = 0
        for first in range(size):
            for second in range(first + 1, size):
                if ((mask >> first) & 1) != ((mask >> second) & 1):
                    total += matrix[first][second]
        best = min(best, total)
    return best


def oracle(text):
    return str(2 * cut_value(parse(text))) + "\n"


SAMPLE_A = """2
0 1
1 0
"""
SAMPLE_B = """5
0 1 0 0 1
1 0 0 1 0
0 0 0 1 0
0 1 1 0 0
1 0 0 0 0
"""
SAMPLE_C = """10
0 0 0 0 0 0 1 1 0 1
0 0 0 0 0 1 0 0 1 0
0 0 0 0 0 0 0 1 0 0
0 0 0 0 0 0 1 0 0 0
0 0 0 0 0 0 0 0 0 1
0 1 0 0 0 0 0 0 0 0
1 0 0 1 0 0 0 0 0 0
1 0 1 0 0 0 0 0 0 0
0 1 0 0 0 0 0 0 0 1
1 0 0 0 1 0 0 0 1 0
"""
SAMPLE_D = """30
0 0 0 0 0 1 0 0 1 0 0 0 0 1 1 0 1 0 0 0 0 1 0 0 1 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 1 0 0 0 0 0 0 0 0 0 0 1 0
0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0
0 0 0 0 0 1 0 0 1 0 0 1 0 0 0 0 1 0 0 0 0 0 0 1 0 0 1 0 1 0
0 0 0 0 0 1 1 0 0 0 0 0 0 0 0 0 0 0 1 0 0 1 0 0 0 1 0 0 0 0
1 0 0 1 1 0 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 1 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 0 0 0 0 0 0
1 0 0 1 0 0 0 0 0 0 1 1 0 0 1 1 1 0 1 0 0 0 0 1 0 0 0 0 0 0
0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 1 0 0 0 0 0 0 0 0 0 1 0
0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0
0 0 0 1 0 1 0 0 1 0 0 0 0 0 0 0 0 0 0 1 1 0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0
1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 1 0 1 0
1 0 0 0 0 0 0 0 1 1 1 0 0 0 0 0 0 0 0 1 0 1 0 0 0 0 0 1 1 0
0 1 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0
1 0 0 1 0 0 0 0 1 0 0 0 0 0 0 0 0 0 1 1 0 0 0 0 0 0 0 0 0 0
0 1 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 1 0 0 0 1 1 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 1
0 0 0 0 0 0 0 0 0 0 0 1 0 0 1 0 1 0 0 0 0 0 1 0 0 0 1 0 1 0
0 0 0 0 0 0 0 0 0 0 1 1 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 1 0
1 0 1 0 1 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0
0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 1 0
0 0 0 1 0 0 0 1 1 0 0 0 0 1 0 1 0 0 0 0 1 0 0 0 0 0 0 0 0 0
1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 1
0 0 0 0 1 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0
0 0 0 1 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0
0 1 0 1 0 0 0 0 0 1 0 0 0 1 1 0 0 0 1 1 1 0 1 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 1 0 0 0 0 0 1 0 1 0 0 0
"""
DISGRAPH = """8
0 1 1 0 0 0 0 0
1 0 1 1 0 0 0 0
1 1 0 1 0 0 0 0
0 1 1 0 1 0 0 0
0 0 0 1 0 1 1 0
0 0 0 0 1 0 1 1
0 0 0 0 1 1 0 1
0 0 0 0 0 1 1 0
"""

assert oracle(SAMPLE_A) == "2\n"
assert oracle(SAMPLE_B) == "2\n"
assert oracle(SAMPLE_C) == "2\n"
assert oracle(SAMPLE_D) == "4\n"
assert oracle(DISGRAPH) == "2\n"
assert brute_cut(parse(SAMPLE_A)) == 1
assert brute_cut(clique_graph(5)) == 4
assert brute_cut(path_graph(6)) == 1
assert brute_cut(two_cliques(6, 6, 2)) == 2
assert brute_cut(complete_bipartite(4, 4)) == 4

suite = Suite("ADABANKET", oracle, ROOT, level=2,
              max_input_bytes=1620004, max_output_bytes=5)
suite.add_many("01_sample", [
    ("a", SAMPLE_A, ""), ("b", SAMPLE_B, ""), ("c", SAMPLE_C, ""), ("d", SAMPLE_D, ""),
])
suite.add_many("02_tiny", [
    ("n3_path", graph_text(path_graph(3)), ""),
    ("n3_triangle", graph_text(clique_graph(3)), ""),
    ("n4_path", graph_text(path_graph(4)), ""),
    ("n4_star", graph_text(star_graph(4)), ""),
    ("n4_triangle_leaf", graph_text(from_edges(4, [(0, 1), (0, 2), (1, 2), (0, 3)])), ""),
    ("n5_clique", graph_text(clique_graph(5)), ""),
    ("n5_star", graph_text(star_graph(5)), ""),
])
suite.add_many("03_boundary", [
    ("n4_clique", graph_text(clique_graph(4)), ""),
    ("n5_path", graph_text(path_graph(5)), ""),
    ("n5_cycle", graph_text(cycle_graph(5)), ""),
    ("n900_star", graph_text(star_graph(900)), "star"),
    ("n900_cycle", graph_text(cycle_graph(900)), ""),
])
shuffled = path_graph(40)
shuffle_rng = random.Random(20261203)
order = list(range(40))
shuffle_rng.shuffle(order)
relabelled = blank(40)
for first in range(40):
    for second in range(40):
        relabelled[order[first]][order[second]] = shuffled[first][second]
suite.add_many("04_structured", [
    ("clique40", graph_text(clique_graph(40)), ""),
    ("path40", graph_text(path_graph(40)), ""),
    ("path40_relabelled", graph_text(relabelled), ""),
    ("cycle40", graph_text(cycle_graph(40)), ""),
    ("star40", graph_text(star_graph(40)), ""),
    ("bipartite20x20", graph_text(complete_bipartite(20, 20)), ""),
    ("two_cliques_15_2", graph_text(two_cliques(15, 15, 2)), ""),
    ("clique_chain_4x10_2", graph_text(clique_chain(4, 10, 2)), ""),
])
suite.add("05_adversarial", "n900_two_cliques_2",
          graph_text(two_cliques(450, 450, 2)), expected="4\n")
suite.add("05_adversarial", "n900_path", graph_text(path_graph(900)))
suite.add("05_adversarial", "n900_clique_chain_3x300_1",
          graph_text(clique_chain(3, 300, 1)), expected="2\n")
suite.add("05_adversarial", "n30_two_cliques_2",
          graph_text(two_cliques(20, 20, 2)))
suite.add("05_adversarial", "disgraph_8", DISGRAPH)
suite.add("05_adversarial", "n20_double_star", graph_text(from_edges(
    20, [(0, 1)] + [(0, index) for index in range(2, 11)] +
    [(1, index) for index in range(11, 20)])))
suite.add_many("06_random", [
    ("s%02d" % seed, graph_text(random_graph(
        5 + (seed * 37) % 81,
        random.Random(20260000 + seed * 7919),
        [0.05, 0.1, 0.2, 0.4][seed % 4])), str(seed))
    for seed in range(32)
])


known_inputs = {case["text"] for case in suite.cases}


def exhaustive_graphs():
    for size in range(3, 5):
        pairs = [(first, second) for first in range(size)
                 for second in range(first + 1, size)]
        for mask in range(1 << len(pairs)):
            matrix = blank(size)
            for bit, (first, second) in enumerate(pairs):
                if (mask >> bit) & 1:
                    matrix[first][second] = 1
                    matrix[second][first] = 1
            if connected(matrix):
                text = graph_text(matrix)
                if text not in known_inputs:
                    yield "n%d_%03d" % (size, mask), text


suite.exhaustive_cases(exhaustive_graphs)
suite.add("08_max_input", "n900_random10",
          graph_text(random_graph(900, random.Random(9002026), 0.1)))
suite.add("09_max_output", "n900_clique", graph_text(clique_graph(900)),
          expected=str(2 * (900 - 1)) + "\n")
format_rng = random.Random(424242)
format_graph = graph_text(path_graph(6))
suite.add_many("10_format", [
    ("crlf_path6", format_graph.replace("\n", "\r\n"), ""),
    ("spaced_cycle6", "6\n" + "\n".join(
        "  " + "  ".join(str(value) for value in row) + " "
        for row in cycle_graph(6)) + "\n", ""),
    ("tabbed_clique7", "7\n" + "\n".join(
        "\t".join(str(value) for value in row) for row in clique_graph(7)) + "\n", ""),
    ("padded_star5", "5\n" + "\n".join(
        "   " + " ".join(str(value) for value in row)
        for row in star_graph(5)) + "\n", ""),
])
suite.add("11_state", "n900_clique_chain_3x300_2",
          graph_text(clique_chain(3, 300, 2)), expected="4\n")
suite.add("11_state", "n36_clique_chain_6x6_1", graph_text(clique_chain(6, 6, 1)))
suite.add("11_state", "n60_clique_chain_4x15_2", graph_text(clique_chain(4, 15, 2)))
united = clique_graph(450)
for row in range(450):
    united[row].append(1)
united.append([1] * 450 + [0])
suite.add("12_numeric", "n900_bipartite450x450",
          graph_text(complete_bipartite(450, 450)), expected=str(2 * 450) + "\n")
suite.add("12_numeric", "n900_two_cliques_3",
          graph_text(two_cliques(450, 450, 3)), expected=str(2 * 3) + "\n")
suite.add("12_numeric", "n451_clique_and_hub",
          graph_text(united), expected=str(2 * 450) + "\n")

suite.add("13_long_run", "n900_random12",
          graph_text(random_graph(900, random.Random(9012026), 0.12)))
suite.add("14_extreme", "n900_two_cliques_bridge1",
          graph_text(two_cliques(450, 450, 1)), expected="2\n")
suite.add("15_envelope", "no_newline", graph_text(path_graph(4)).rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf", graph_text(path_graph(4)).replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabbed", "4\n" + "\n".join(
    "\t".join(str(value) for value in row) for row in path_graph(4)) + "\n", raw=True)
suite.add("15_envelope", "leading_zeros", "004\n0 1 0 0\n1 0 1 0\n0 1 0 1\n0 0 1 0\n", raw=True)
suite.add("17_memory", "n899_clique", graph_text(clique_graph(899)),
          expected=str(2 * (899 - 1)) + "\n")
suite.add("20_heuristic_trap", "two_triangles_bridge",
          graph_text(two_cliques(3, 3, 1)), expected="2\n")
suite.skip("16_recursion", "The contraction runs as an explicit while loop over a flat matrix, never recursively.")
suite.skip("18_precision", "Every weight, cut value and answer is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution reads a dense adjacency matrix and never builds a hash table.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
