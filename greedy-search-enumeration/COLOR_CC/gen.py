#!/usr/bin/env python3
import itertools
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

MAX_NODES = 13
MAX_COLORS = 8
MAX_COLOR_VALUE = 99999


def build_adjacency(node_count, rows):
    adjacency = [set() for _ in range(node_count)]
    for left in range(node_count):
        row = rows[left]
        for right in range(node_count):
            if right < len(row) and row[right] == 'Y':
                adjacency[left].add(right)
                adjacency[right].add(left)
    return adjacency


def is_bipartite(adjacency):
    node_count = len(adjacency)
    side = [-1] * node_count
    for start in range(node_count):
        if side[start] != -1:
            continue
        side[start] = 0
        stack = [start]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if side[neighbor] == -1:
                    side[neighbor] = 1 - side[node]
                    stack.append(neighbor)
                elif side[neighbor] == side[node]:
                    return False
    return True


def brute_force(adjacency, palettes):
    total = 0
    for assignment in itertools.product(*palettes):
        valid = True
        for node in range(len(palettes)):
            for neighbor in adjacency[node]:
                if neighbor > node and assignment[node] == assignment[neighbor]:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            total += 1
    return total


def count_two_sides(adjacency, palettes):
    node_count = len(palettes)
    for palette in palettes:
        if not palette:
            return 0
    side = [-1] * node_count
    for start in range(node_count):
        if side[start] != -1:
            continue
        side[start] = 0
        stack = [start]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if side[neighbor] == -1:
                    side[neighbor] = 1 - side[node]
                    stack.append(neighbor)
                elif side[neighbor] == side[node]:
                    return brute_force(adjacency, palettes)
    color_ids = {}
    for palette in palettes:
        for color in palette:
            color_ids.setdefault(color, len(color_ids))
    indexed = [[color_ids[color] for color in palette] for palette in palettes]
    group_zero = [node for node in range(node_count) if side[node] == 0]
    group_one = [node for node in range(node_count) if side[node] == 1]
    work_zero = 1
    for node in group_zero:
        work_zero *= len(indexed[node])
    work_one = 1
    for node in group_one:
        work_one *= len(indexed[node])
    if work_zero <= work_one:
        search_nodes, count_nodes = group_zero, group_one
        search_work = work_zero
    else:
        search_nodes, count_nodes = group_one, group_zero
        search_work = work_one
    if search_work > 6000000:
        raise ValueError(f"search space {search_work} too large")
    count_index = {node: position for position, node in enumerate(count_nodes)}
    touched = [[] for _ in range(node_count)]
    for node in search_nodes:
        for neighbor in adjacency[node]:
            touched[node].append(count_index[neighbor])
    allowed = [indexed[node] for node in count_nodes]
    color_count = len(color_ids)
    blocked = [[0] * color_count for _ in count_nodes]
    total = 0

    def explore(depth):
        nonlocal total
        if depth == len(search_nodes):
            ways = 1
            for position in range(len(count_nodes)):
                available = 0
                counters = blocked[position]
                for color in allowed[position]:
                    if counters[color] == 0:
                        available += 1
                if available == 0:
                    return
                ways *= available
            total += ways
            return
        node = search_nodes[depth]
        for color in indexed[node]:
            affected = touched[node]
            for position in affected:
                blocked[position][color] += 1
            explore(depth + 1)
            for position in affected:
                blocked[position][color] -= 1

    explore(0)
    return total


def fast_product(adjacency, palettes):
    node_count = len(palettes)
    seen = [False] * node_count
    result = 1
    for start in range(node_count):
        if seen[start]:
            continue
        component = []
        stack = [start]
        seen[start] = True
        while stack:
            node = stack.pop()
            component.append(node)
            for neighbor in adjacency[node]:
                if not seen[neighbor]:
                    seen[neighbor] = True
                    stack.append(neighbor)
        edges = sum(len(adjacency[node]) for node in component) // 2
        if edges == 0:
            for node in component:
                result *= len(palettes[node])
        elif edges == len(component) // 2 and all(len(adjacency[node]) <= 1 for node in component):
            for node in component:
                if adjacency[node] and node < min(adjacency[node]):
                    partner = min(adjacency[node])
                    shared = len(set(palettes[node]) & set(palettes[partner]))
                    result *= len(palettes[node]) * len(palettes[partner]) - shared
        else:
            return None
    return result


def count_case(adjacency, palettes):
    closed = fast_product(adjacency, palettes)
    if closed is not None:
        return closed
    return count_two_sides(adjacency, palettes)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        node_count = int(tokens[position])
        position += 1
        rows = tokens[position:position + node_count]
        position += node_count
        palettes = []
        for _ in range(node_count):
            color_count = int(tokens[position])
            position += 1
            palettes.append([int(value) for value in tokens[position:position + color_count]])
            position += color_count
        adjacency = build_adjacency(node_count, rows)
        answers.append(str(count_case(adjacency, palettes)))
    return "\n".join(answers) + "\n"


SAMPLE = """1
4
NYNN
YNNN
NNNY
NNYN
3 1 2 3
2 4 5
3 4 5 6
3 1 2 3
"""
SAMPLE_OUT = "54\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2\nNY\nYN\n1 7\n1 7\n") == "0\n"
assert oracle("1\n2\nNN\nNN\n2 7 8\n1 9\n") == "2\n"
assert oracle("1\n1\nN\n3 4 5 6\n") == "3\n"
assert oracle("1\n3\nNYN\nYNN\nNNN\n2 1 2\n1 1\n2 1 2\n") == "2\n"


def encode(cases):
    lines = [str(len(cases))]
    for node_count, rows, palettes in cases:
        lines.append(str(node_count))
        lines.extend(rows)
        for palette in palettes:
            lines.append(str(len(palette)) + " " + " ".join(str(color) for color in palette))
    return "\n".join(lines) + "\n"


def matrix_rows(node_count, edges):
    rows = [["N"] * node_count for _ in range(node_count)]
    for left, right in edges:
        rows[left][right] = "Y"
        rows[right][left] = "Y"
    return ["".join(row) for row in rows]


def palette(size, start=1):
    return list(range(start, start + size))


def make_case(node_count, edges, palettes):
    return (node_count, matrix_rows(node_count, edges), palettes)


def matching_case(node_count, color_count, offset=0):
    edges = [(index, index + 1) for index in range(0, node_count - 1, 2)]
    palettes = [palette(color_count, 1 + offset + (index % 2) * color_count) for index in range(node_count)]
    return make_case(node_count, edges, palettes)


def star_case(node_count, color_count, center_first):
    if center_first:
        edges = [(0, index) for index in range(1, node_count)]
    else:
        edges = [(node_count - 1, index) for index in range(node_count - 1)]
    palettes = [palette(1 + (index % color_count), 1) for index in range(node_count)]
    return make_case(node_count, edges, palettes)


def complete_bipartite(left_count, right_count, color_count):
    node_count = left_count + right_count
    edges = []
    for left in range(left_count):
        for right in range(left_count, node_count):
            edges.append((left, right))
    palettes = []
    for index in range(node_count):
        start = 1 + (index % 2) * color_count
        palettes.append(palette(color_count, start))
    return make_case(node_count, edges, palettes)


def random_case(rng, node_count, color_count, edge_chance):
    sides = [rng.randint(0, 1) for _ in range(node_count)]
    if all(side == sides[0] for side in sides):
        sides[rng.randrange(node_count)] = 1 - sides[0]
    edges = []
    for left in range(node_count):
        for right in range(left + 1, node_count):
            if sides[left] != sides[right] and rng.random() < edge_chance:
                edges.append((left, right))
    palettes = []
    for _ in range(node_count):
        size = rng.randint(1, color_count)
        palette_values = rng.sample(range(1, 40), size)
        palettes.append(palette_values)
    return make_case(node_count, edges, palettes)


MAX_INPUT_TEXT = encode([matching_case(MAX_NODES, MAX_COLORS, 99000 - MAX_COLORS) for _ in range(19)])
MAX_OUTPUT_TEXT = encode([make_case(MAX_NODES, [], [palette(MAX_COLORS, 1)] * MAX_NODES) for _ in range(19)])
suite = Suite("COLOR_CC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(oracle(MAX_OUTPUT_TEXT)))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([make_case(1, [], [[5]])]),
    encode([make_case(1, [], [[3, 4, 5, 6, 7, 8, 9, 10]])]),
    encode([make_case(2, [(0, 1)], [[3], [3]])]),
    encode([make_case(2, [(0, 1)], [[3], [4]])]),
    encode([make_case(2, [], [[3], [3]])]),
    encode([make_case(3, [(0, 1), (1, 2)], [[3, 4], [3], [3, 4]])]),
    encode([make_case(3, [], [[], [3], [3]])]),
    encode([make_case(2, [(0, 1)], [[3, 4, 5], []])]),
])
suite.add_many("03_boundary", [
    encode([make_case(MAX_NODES, [(index, index + 1) for index in range(0, 12, 2)],
                      [palette(MAX_COLORS, 1 + (index % 2) * MAX_COLORS) for index in range(MAX_NODES)])]),
    encode([make_case(MAX_NODES, [(0, index) for index in range(1, MAX_NODES)],
                      [palette(MAX_COLORS, 1)] + [palette(1, 2)] * (MAX_NODES - 1))]),
    encode([make_case(MAX_NODES, [], [palette(MAX_COLORS, 1)] * MAX_NODES)]),
    encode([make_case(1, [], [palette(MAX_COLORS, MAX_COLOR_VALUE - MAX_COLORS)])]),
    encode([make_case(MAX_NODES, [(index, index + 1) for index in range(0, 12, 2)],
                      [palette(1, 1)] * MAX_NODES)]),
])
suite.add_many("04_structured", [
    encode([complete_bipartite(6, 7, 2)]),
    encode([complete_bipartite(1, 12, 3)]),
    encode([star_case(MAX_NODES, 3, True)]),
    encode([star_case(MAX_NODES, 3, False)]),
    encode([matching_case(MAX_NODES, 3)]),
    encode([make_case(MAX_NODES, [(index, index + 1) for index in range(12)], [palette(2, 1)] * MAX_NODES)]),
    encode([make_case(MAX_NODES, [], [palette(2, 1), palette(2, 3), palette(2, 5)] + [palette(1, 7)] * 10)]),
    encode([make_case(MAX_NODES, [(index, index + 1) for index in range(0, 12, 2)],
                      [palette(MAX_COLORS, 1), palette(MAX_COLORS, 1)] * 6 + [palette(2, 2)])]),
])
suite.add_many("05_adversarial", [
    encode([complete_bipartite(6, 7, MAX_COLORS)]),
    encode([complete_bipartite(6, 7, 5)]),
    encode([complete_bipartite(7, 6, 4)]),
    encode([matching_case(MAX_NODES, MAX_COLORS, 17)]),
])


def random_block(rng, item_limit):
    cases = []
    for _ in range(item_limit):
        node_count = rng.randint(1, MAX_NODES)
        color_count = rng.choice([1, 2, 3, 4])
        cases.append(random_case(rng, node_count, color_count, rng.choice([0.0, 0.15, 0.35, 0.6])))
    return encode(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_block():
    palettes = [[1], [2], [1, 2]]
    cases = []
    for node_count in (1, 2, 3):
        for choice in itertools.product(range(len(palettes)), repeat=node_count):
            for edge_bits in range(1 << (node_count * (node_count - 1) // 2)):
                edges = []
                bit = 0
                for left in range(node_count):
                    for right in range(left + 1, node_count):
                        if edge_bits >> bit & 1:
                            edges.append((left, right))
                        bit += 1
                case = make_case(node_count, edges, [palettes[index] for index in choice])
                if is_bipartite(build_adjacency(node_count, case[1])):
                    cases.append(case)
    return cases


suite.exhaustive_cases(lambda: [
    (f"c{index:04d}", encode([case])) for index, case in enumerate(exhaustive_block())
])
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n1\n\n4\n\nNYNN\nYNNN\nNNNY\nNNYN\n\n3 1 2 3\n2 4 5\n3 4 5 6\n3 1 2 3\n\n",
    "1\n4\nNYNN \nYNNN \nNNNY \nNNYN \n3  1  2  3\n2 4 5\n3 4 5 6\n3 1 2 3",
    "2\n1\nN\n1 9\n1\nN\n1 9\n",
])
suite.add_many("11_state", [
    encode([make_case(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
                      [palette(2, 1)] * 6)] * 10),
    encode([complete_bipartite(3, 3, 2), make_case(2, [], [[1], [2]])] * 12),
    encode([make_case(1, [], [[1, 2]])] * 19),
])
suite.add_many("12_numeric", [
    encode([make_case(MAX_NODES, [], [palette(MAX_COLORS, 101)] * MAX_NODES)]),
    encode([make_case(MAX_NODES, [], [palette(MAX_COLORS, MAX_COLOR_VALUE - 8)] * MAX_NODES)]),
    encode([make_case(MAX_NODES, [(index, index + 1) for index in range(0, 12, 2)],
                      [palette(MAX_COLORS, 1)] * MAX_NODES)]),
    encode([make_case(2, [(0, 1)], [[MAX_COLOR_VALUE], [MAX_COLOR_VALUE]])]),
])
suite.add("13_long_run", "many_cases", encode([
    matching_case(MAX_NODES, MAX_COLORS, 200) for _ in range(19)
]))
suite.add("14_extreme", "combined", encode([
    complete_bipartite(6, 7, 3), complete_bipartite(6, 7, 3),
    make_case(MAX_NODES, [], [palette(MAX_COLORS, 1)] * MAX_NODES),
    matching_case(MAX_NODES, MAX_COLORS),
    complete_bipartite(1, 12, MAX_COLORS),
] * 3 + [make_case(MAX_NODES, [(index, index + 1) for index in range(12)],
                   [palette(2, 1)] * MAX_NODES)]))
for envelope_label, envelope_text in [
    ("no_final_newline", "1\n4\nNYNN\nYNNN\nNNNY\nNNYN\n3 1 2 3\n2 4 5\n3 4 5 6\n3 1 2 3"),
    ("leading_zeros", "1\n2\nNN\nNN\n0002 7 8\n0001 9\n"),
    ("tabs", "1\t\n2\nNY\nYN\n2\t7\t8\n1\t7\n"),
    ("crlf_no_final", "2\r\n1\r\nN\r\n1 5\r\n1\r\nN\r\n1 6"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.add("16_recursion", "deepest_chain", encode([
    make_case(MAX_NODES, [(index, index + 1) for index in range(12)], [palette(3, 11)] * MAX_NODES),
]))
suite.add("17_memory", "max_tables", encode([
    complete_bipartite(6, 7, 2) for _ in range(19)
]))
suite.skip("18_precision", "All counts are exact integers from color-set products; the statement has no floating point or rounding.")
suite.skip("19_collision", "Colors are compared by integer equality in arrays and bitmasks, with no hash container or key set.")
suite.skip("20_heuristic_trap", "The statement asks for the exact number of valid colorings; no greedy or approximate choice exists to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
