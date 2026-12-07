#!/usr/bin/env python3
import heapq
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

MAX_NODES = 100000
MAX_DOGS = 10 ** 9
MAX_CASES = 10
MAX_INPUT_BYTES = 25000000
MAX_OUTPUT_BYTES = 15000000
SUITE_BYTE_CAP = 200 * 1024 * 1024


def oracle_tree(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second, dogs in edges:
        adjacency[first].append((second, dogs))
        adjacency[second].append((first, dogs))
    parent = [0] * (node_count + 1)
    order = [1]
    for node in order:
        for neighbor, _ in adjacency[node]:
            if neighbor != parent[node]:
                parent[neighbor] = node
                order.append(neighbor)
    downward = [0] * (node_count + 1)
    for node in reversed(order):
        best = 0
        for neighbor, dogs in adjacency[node]:
            if parent[neighbor] == node:
                best = max(best, dogs + downward[neighbor])
        downward[node] = best
    top_value = [0] * (node_count + 1)
    second_value = [0] * (node_count + 1)
    top_child = [0] * (node_count + 1)
    for node in order:
        for neighbor, dogs in adjacency[node]:
            if parent[neighbor] == node:
                value = dogs + downward[neighbor]
                if value > top_value[node]:
                    second_value[node] = top_value[node]
                    top_value[node] = value
                    top_child[node] = neighbor
                elif value > second_value[node]:
                    second_value[node] = value
    upward = [0] * (node_count + 1)
    for node in order:
        for neighbor, dogs in adjacency[node]:
            if parent[neighbor] == node:
                sibling_best = top_value[node] if neighbor != top_child[node] else second_value[node]
                upward[neighbor] = dogs + max(upward[node], sibling_best)
    return [max(downward[node], upward[node]) for node in range(1, node_count + 1)]


def brute_tree(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second, dogs in edges:
        adjacency[first].append((second, dogs))
        adjacency[second].append((first, dogs))
    answers = []
    for start in range(1, node_count + 1):
        stack = [(start, 0, 0)]
        farthest = 0
        while stack:
            node, previous, distance = stack.pop()
            farthest = max(farthest, distance)
            for neighbor, dogs in adjacency[node]:
                if neighbor != previous:
                    stack.append((neighbor, node, distance + dogs))
        answers.append(farthest)
    return answers


def parse_cases(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        node_count = int(tokens[cursor])
        cursor += 1
        edges = []
        for _ in range(node_count - 1):
            first = int(tokens[cursor])
            second = int(tokens[cursor + 1])
            dogs = int(tokens[cursor + 2])
            cursor += 3
            edges.append((first, second, dogs))
        cases.append((node_count, edges))
    assert cursor == len(tokens)
    return cases


def oracle(text):
    answers = oracle_cases(parse_cases(text))
    return "\n".join(" ".join(str(value) for value in row) for row in answers) + "\n"


def oracle_cases(cases):
    return [oracle_tree(node_count, edges) for node_count, edges in cases]


def chain_answers(node_count, dogs):
    return [max(position, node_count - 1 - position) * dogs for position in range(node_count)]


def star_answers(node_count, center, dogs):
    if node_count == 2:
        return [dogs, dogs]
    answers = [2 * dogs] * node_count
    answers[center - 1] = dogs
    return answers


def chain_edges(node_count, dogs):
    return [(node, node + 1, dogs) for node in range(1, node_count)]


def alternating_chain_edges(node_count):
    return [(node, node + 1, 1 if node % 2 else MAX_DOGS) for node in range(1, node_count)]


def descending_chain_edges(node_count, dogs):
    order = list(range(node_count, 0, -1))
    return [(order[index], order[index + 1], dogs) for index in range(node_count - 1)]


def star_edges(node_count, center, dogs):
    return [(center, node, dogs) for node in range(1, node_count + 1) if node != center]


def binary_edges(node_count, dogs):
    return [(node, node // 2, dogs) for node in range(2, node_count + 1)]


def broom_edges(node_count):
    stem = node_count // 2
    edges = [(node, node + 1, MAX_DOGS) for node in range(1, stem)]
    edges.extend((stem, node, 1) for node in range(stem + 1, node_count + 1))
    return edges


def caterpillar_edges(node_count):
    spine = node_count // 2
    edges = [(node, node + 1, 1) for node in range(1, spine)]
    edges.extend((node - spine + 1, node, MAX_DOGS) for node in range(spine + 1, node_count + 1))
    return edges


def random_tree_edges(rng, node_count, dog_limit=MAX_DOGS):
    return [(node, rng.randint(1, node - 1), rng.randint(1, dog_limit))
            for node in range(2, node_count + 1)]


def case_text(node_count, edges):
    assert len(edges) == node_count - 1
    return str(node_count) + "\n" + "".join(
        f"{first} {second} {dogs}\n" for first, second, dogs in edges)


def suite_text(cases):
    assert 1 <= len(cases) <= MAX_CASES
    for node_count, edges in cases:
        assert 2 <= node_count <= MAX_NODES
        assert len(edges) == node_count - 1
        for first, second, dogs in edges:
            assert 1 <= first <= node_count and 1 <= second <= node_count
            assert 1 <= dogs <= MAX_DOGS
    return str(len(cases)) + "\n" + "".join(case_text(n, e) for n, e in cases)


def answer_text(rows):
    return "\n".join(" ".join(str(value) for value in row) for row in rows) + "\n"


def prufer_tree(sequence, node_count):
    degree = [1] * (node_count + 1)
    for value in sequence:
        degree[value] += 1
    leaves = [vertex for vertex in range(1, node_count + 1) if degree[vertex] == 1]
    heapq.heapify(leaves)
    edges = []
    for value in sequence:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, value))
        degree[value] -= 1
        if degree[value] == 1:
            heapq.heappush(leaves, value)
    first = heapq.heappop(leaves)
    second = heapq.heappop(leaves)
    edges.append((first, second))
    return edges


def heuristic_trap_case():
    edges = [(1, 2, 900), (1, 3, 1)]
    edges.extend((node, node + 1, 1) for node in range(3, 1002))
    return 1002, edges


SAMPLE_INPUT = """1
4
1 2 3
3 2 4
3 4 5
"""
SAMPLE_OUTPUT = "12 9 7 12\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle_tree(2, [(1, 2, 7)]) == [7, 7]
assert oracle_tree(3, [(1, 2, 1), (2, 3, 2)]) == [3, 2, 3]
assert oracle_tree(4, [(1, 2, 3), (3, 2, 4), (3, 4, 5)]) == [12, 9, 7, 12]

rng_check = random.Random(20261203)
for _ in range(200):
    node_count = rng_check.randint(2, 12)
    edges = [(node, rng_check.randint(1, node - 1), rng_check.randint(1, 50))
             for node in range(2, node_count + 1)]
    assert oracle_tree(node_count, edges) == brute_tree(node_count, edges)

for node_count in range(2, 30):
    chain = chain_edges(node_count, 7)
    assert oracle_tree(node_count, chain) == chain_answers(node_count, 7)
    assert oracle_tree(node_count, descending_chain_edges(node_count, 7)) == list(reversed(chain_answers(node_count, 7)))
    for center in (1, node_count // 2 + 1, node_count):
        star = star_edges(node_count, center, 5)
        assert oracle_tree(node_count, star) == star_answers(node_count, center, 5)

assert chain_answers(4, 3) == [9, 6, 6, 9]
assert star_answers(4, 2, 5) == [10, 5, 10, 10]
assert chain_answers(100000, 1)[0] == 99999
assert oracle_tree(*heuristic_trap_case())[0] == 1000

rng = random.Random(20261203)
suite = Suite("EAGLE1", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=SUITE_BYTE_CAP)
suite.sample(SAMPLE_INPUT)

suite.add_many("02_tiny", [
    "1\n2\n1 2 1\n",
    "1\n2\n2 1 1000000000\n",
    "1\n3\n1 2 1\n2 3 1\n",
    "1\n3\n2 1 5\n2 3 5\n",
    "1\n3\n1 2 1000000000\n1 3 1000000000\n",
    "2\n2\n1 2 1\n3\n2 1 7\n2 3 7\n",
    "10\n" + "2\n1 2 1\n" * 10,
    "3\n2\n1 2 3\n3\n1 2 3\n2 3 4\n4\n1 2 1\n2 3 2\n3 4 3\n",
])

suite.add("03_boundary", "min_edge", "1\n2\n2 1 1\n",
          expected="1 1\n")
suite.add("03_boundary", "max_edge", "1\n2\n1 2 1000000000\n",
          expected="1000000000 1000000000\n")
suite.add("03_boundary", "max_nodes_chain", suite_text([(MAX_NODES, chain_edges(MAX_NODES, 1))]),
          expected=answer_text([chain_answers(MAX_NODES, 1)]))
suite.add("03_boundary", "max_nodes_star", suite_text([(MAX_NODES, star_edges(MAX_NODES, 1, MAX_DOGS))]),
          expected=answer_text([star_answers(MAX_NODES, 1, MAX_DOGS)]))
suite.add("03_boundary", "below_max_nodes", suite_text([(MAX_NODES - 1, chain_edges(MAX_NODES - 1, 1))]),
          expected=answer_text([chain_answers(MAX_NODES - 1, 1)]))
suite.add_many("03_boundary", [
    "10\n" + "2\n2 1 1000000000\n" * 10,
    "1\n3\n1 2 1000000000\n2 3 1\n",
    "1\n3\n1 2 1\n2 3 1000000000\n",
])

structured = [
    (2000, chain_edges(2000, 1)),
    (2000, chain_edges(2000, MAX_DOGS)),
    (2000, alternating_chain_edges(2000)),
    (2000, star_edges(2000, 1, MAX_DOGS)),
    (2000, star_edges(2000, 1000, MAX_DOGS)),
    (2000, star_edges(2000, 2000, MAX_DOGS)),
    (2000, binary_edges(2000, MAX_DOGS)),
    (2000, broom_edges(2000)),
    (2000, caterpillar_edges(2000)),
    (2000, random_tree_edges(random.Random(77), 2000)),
]
suite.add_many("04_structured", [
    (f"s{index:02d}", suite_text([case]), str(index))
    for index, case in enumerate(structured)
])

adversarial_case = (MAX_NODES, chain_edges(MAX_NODES, MAX_DOGS))
adversarial_answers = chain_answers(MAX_NODES, MAX_DOGS)
suite.add("05_adversarial", "two_max_chains",
          suite_text([adversarial_case] * 2),
          seed="10",
          expected=answer_text([adversarial_answers] * 2))


def random_block(block_rng, case_count):
    cases = []
    for _ in range(case_count):
        node_count = block_rng.randint(2, 40)
        shape = block_rng.random()
        if shape < 0.45:
            edges = random_tree_edges(block_rng, node_count)
        elif shape < 0.65:
            edges = chain_edges(node_count, block_rng.randint(1, MAX_DOGS))
        elif shape < 0.8:
            edges = star_edges(node_count, block_rng.randint(1, node_count), block_rng.randint(1, MAX_DOGS))
        elif shape < 0.9:
            order = list(range(1, node_count + 1))
            block_rng.shuffle(order)
            edges = [(order[index], order[index + 1], block_rng.randint(1, 1000))
                     for index in range(node_count - 1)]
        else:
            edges = random_tree_edges(block_rng, node_count, 9)
        cases.append((node_count, edges))
    return suite_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    cases = []
    for node_count in (2, 3, 4):
        weights = (1, 2, 9) if node_count <= 3 else (1, 9)
        sequences = itertools.product(range(1, node_count + 1), repeat=node_count - 2)
        for sequence in sequences:
            edges = prufer_tree(sequence, node_count)
            for assignment in itertools.product(weights, repeat=node_count - 1):
                weighted = [(first, second, dogs)
                            for (first, second), dogs in zip(edges, assignment)]
                cases.append((node_count, weighted))
    for start in range(0, len(cases), MAX_CASES):
        group = cases[start:start + MAX_CASES]
        yield (f"labeled_{start // MAX_CASES:02d}", suite_text(group))


suite.exhaustive_cases(exhaustive_blocks)

star_input_case = (MAX_NODES, star_edges(MAX_NODES, MAX_NODES, MAX_DOGS))
suite.add("08_max_input", "ten_max_stars",
          suite_text([star_input_case] * MAX_CASES),
          expected=answer_text([star_answers(MAX_NODES, MAX_NODES, MAX_DOGS)] * MAX_CASES))

descending_case = (MAX_NODES, descending_chain_edges(MAX_NODES, MAX_DOGS))
descending_answers = list(reversed(chain_answers(MAX_NODES, MAX_DOGS)))
suite.add("09_max_output", "ten_max_descending",
          suite_text([descending_case] * MAX_CASES),
          expected=answer_text([descending_answers] * MAX_CASES))

suite.add_many("10_format", [
    "1\r\n3\r\n1 2 5\r\n2 3 5\r\n",
    "1\n3\n1  2   5\n2 3 5\n",
    "2\n3\n\n1 2 5\n\n2 3 5\n\n2\n1 2 7\n",
    "  1\n 3\n 1 2 5\n 2 3 5\n",
    "1\n3\n1\t2\t5\n2\t3\t5\n",
    "1\n3\n1 2 5\n2 3 5",
    " 2 \n 2 \n 1 2 9 \n 4 \n 1 2 9 \n 2 3 9 \n 3 4 9 \n",
])

state_tree = [(1, 2, 5), (1, 3, 7), (3, 4, 2), (3, 5, 9), (5, 6, 4)]
suite.add("11_state", "repeat", suite_text([(6, state_tree)] * MAX_CASES))
suite.add("11_state", "mixed", suite_text(
    [(6, state_tree), (4, [(1, 4, 3), (4, 2, 8), (2, 3, 6)])] * 5))
suite.add("11_state", "growing", suite_text(
    [(node_count, chain_edges(node_count, 3)) for node_count in range(2, 12)]))
suite.add("11_state", "large_then_small", suite_text(
    [(5000, chain_edges(5000, MAX_DOGS)), (2, [(2, 1, 1)]), (3, [(3, 1, 1), (1, 2, 1)])]))
suite.add("11_state", "reordered", suite_text(
    [(5, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1)]),
     (5, [(4, 5, 1), (2, 3, 1), (1, 2, 1), (3, 4, 1)]),
     (5, [(3, 4, 1), (1, 2, 1), (4, 5, 1), (2, 3, 1)])] * 3))

max_answer_case = (MAX_NODES, chain_edges(MAX_NODES, MAX_DOGS))
suite.add("12_numeric", "max_answer", suite_text([max_answer_case]),
          expected=answer_text([chain_answers(MAX_NODES, MAX_DOGS)]))
suite.add("12_numeric", "above_int32", suite_text([
    (3, star_edges(3, 1, MAX_DOGS)),
    (4, chain_edges(4, MAX_DOGS)),
    (100000, star_edges(100000, 1, MAX_DOGS)),
]), expected=answer_text([
    star_answers(3, 1, MAX_DOGS),
    chain_answers(4, MAX_DOGS),
    star_answers(100000, 1, MAX_DOGS),
]))
suite.add_many("12_numeric", [
    "10\n" + "2\n1 2 1000000000\n" * 10,
    "1\n5\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n4 5 1000000000\n",
    "2\n3\n1 2 999999999\n2 3 999999999\n2\n1 2 1\n",
])

suite.add("13_long_run", "three_max_chains",
          suite_text([adversarial_case] * 3),
          expected=answer_text([adversarial_answers] * 3))

extreme_case = (MAX_NODES, random_tree_edges(random.Random(20261207), MAX_NODES))
suite.add("14_extreme", "max_random_dogs",
          suite_text([extreme_case]),
          expected=answer_text([oracle_tree(*extreme_case)]))

suite.add("15_envelope", "eof_no_newline", "1\n2\n1 2 5", raw=True)
suite.add("15_envelope", "crlf_cases", "2\r\n3\r\n1 2 5\r\n2 3 5\r\n2\r\n1 2 7\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "01\n03\n01 02 0000000005\n02 03 0005\n", raw=True)
suite.add("15_envelope", "tab_and_space_tail", "1\t\n3\t\n1\t2\t5 \n2 3 5\t", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n1\n2\n1 2 9\n\n", raw=True)
suite.add("15_envelope", "trailing_space_eof", "1\n2\n1 2 1000000000 ", raw=True)

suite.add("16_recursion", "deep_chain",
          suite_text([(MAX_NODES, chain_edges(MAX_NODES, 2))]),
          expected=answer_text([chain_answers(MAX_NODES, 2)]))
suite.add("17_memory", "one_max_star",
          suite_text([(MAX_NODES, star_edges(MAX_NODES, 1, 1))]),
          expected=answer_text([star_answers(MAX_NODES, 1, 1)]))
suite.add("18_precision", "long_arithmetic_chain",
          suite_text([(MAX_NODES, chain_edges(MAX_NODES, 999999999))]),
          expected=answer_text([chain_answers(MAX_NODES, 999999999)]))
suite.add("19_collision", "clustered_equal_labels",
          suite_text([(MAX_NODES, star_edges(MAX_NODES, MAX_NODES // 2, 1))]),
          expected=answer_text([star_answers(MAX_NODES, MAX_NODES // 2, 1)]))
trap_nodes, trap_edges = heuristic_trap_case()
suite.add("20_heuristic_trap", "heavy_short_vs_light_long",
          suite_text([(trap_nodes, trap_edges)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
print(f"max input {report['max_input_bytes']} bytes, max output {report['max_output_bytes']} bytes")
