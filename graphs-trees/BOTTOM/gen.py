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

SAMPLE = "3 3\n1 3 2 3 3 1\n2 1\n1 2\n0\n"


def parse_cases(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    cases = []
    while position < len(tokens):
        count = tokens[position]
        position += 1
        if count == 0:
            break
        edge_count = tokens[position]
        position += 1
        edges = []
        for _ in range(edge_count):
            edges.append((tokens[position], tokens[position + 1]))
            position += 2
        cases.append((count, edges))
    return cases


def bottom(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    reversed_edges = [[] for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].append(b)
        reversed_edges[b].append(a)
    order = []
    visited = [False] * (n + 1)
    for start in range(1, n + 1):
        if visited[start]:
            continue
        visited[start] = True
        stack = [(start, 0)]
        while stack:
            node, position = stack[-1]
            if position < len(adjacency[node]):
                stack[-1] = (node, position + 1)
                nxt = adjacency[node][position]
                if not visited[nxt]:
                    visited[nxt] = True
                    stack.append((nxt, 0))
            else:
                order.append(node)
                stack.pop()
    component = [-1] * (n + 1)
    count = 0
    for start in reversed(order):
        if component[start] != -1:
            continue
        component[start] = count
        pending = [start]
        while pending:
            node = pending.pop()
            for other in reversed_edges[node]:
                if component[other] == -1:
                    component[other] = count
                    pending.append(other)
        count += 1
    out_degree = [0] * count
    for a, b in edges:
        if component[a] != component[b]:
            out_degree[component[a]] += 1
    sinks = {index for index in range(count) if out_degree[index] == 0}
    return [node for node in range(1, n + 1) if component[node] in sinks]


def brute_bottom(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].append(b)

    def reachable(source):
        seen = set()
        stack = [source]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(adjacency[node])
        return seen

    result = []
    for node in range(1, n + 1):
        reached = reachable(node)
        if all(node in reachable(other) for other in reached):
            result.append(node)
    return result


def oracle(text):
    lines = []
    for n, edges in parse_cases(text):
        lines.append(" ".join(map(str, bottom(n, edges))))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "1 3\n2\n"

for trial in range(200):
    generator = random.Random(4100 + trial)
    n = generator.randint(1, 8)
    edges = [(generator.randint(1, n), generator.randint(1, n))
             for _ in range(generator.randint(0, 16))]
    assert bottom(n, edges) == brute_bottom(n, edges), (n, edges)


def document(cases):
    text = ""
    for n, edges in cases:
        text += f"{n} {len(edges)}\n"
        text += "".join(f"{a} {b}\n" for a, b in edges)
    return text + "0\n"


generator = random.Random(20261210)
MAX_CASES = [(5000, [(generator.randint(1, 5000), generator.randint(1, 5000))
                     for _ in range(150000)]) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(5000, [])] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BOTTOM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(1, [(1, 1)])]),
    document([(2, [])]),
    document([(2, [(1, 2)])]),
    document([(2, [(1, 2), (2, 1)])]),
    "0\n",
])
suite.add_many("03_boundary", [
    document([(5000, [])]),
    document([(5000, [(index, index % 5000 + 1) for index in range(1, 5001)])]),
    document([(5000, [(index + 1, index) for index in range(1, 5000)])]),
    document([(5000, [(1, 5000)])]),
])
suite.add_many("04_structured", [
    document([(1000, [(index, index + 1) for index in range(1, 1000)])]),
    document([(1000, [(index + 1, index) for index in range(1, 1000)])]),
    document([(500, [(index, index) for index in range(1, 501)])]),
    document([(400, [(index % 7 + 1, index % 5 + 1) for index in range(1, 401)])]),
    document([(5, [(1, 2), (1, 2), (2, 3), (2, 3), (3, 1)])]),
    document([(8, [(index, index % 8 + 1) for index in range(1, 9)])]),
])
dense_generator = random.Random(777)
DENSE_EDGES = [(dense_generator.randint(1, 50), dense_generator.randint(1, 50))
               for _ in range(3000)]
suite.add_many("05_adversarial", [
    document([(4, [(1, 2), (2, 1), (3, 4), (4, 3)])]),
    document([(3, [(1, 2), (2, 3), (3, 1), (3, 2)])]),
    document([(4999, [(index, index + 1) for index in range(1, 4999)])]),
    document([(6, [(1, 2), (1, 2), (2, 1), (3, 3), (4, 5), (5, 4), (5, 6)])]),
    document([(50, DENSE_EDGES)]),
])


def random_block(random_generator, count):
    cases = []
    for _ in range(count):
        n = random_generator.randint(1, 12)
        cases.append((n, [(random_generator.randint(1, n), random_generator.randint(1, n))
                          for _ in range(random_generator.randint(0, 25))]))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=3)


def exhaustive_blocks():
    base = [(a, b) for a in range(1, 4) for b in range(1, 4)]
    block = []
    for chosen in range(1 << 9):
        edges = [edge for index, edge in enumerate(base) if (chosen >> index) & 1]
        block.append((3, edges))
        if len(block) == 16:
            yield f"g{chosen // 16:03d}", document(block)
            block = []


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_large", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "isolated_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  3 \n 1 3 \n 2 3 \n 3 1 \n 2 1 \n 1 2 \n 0 \n",
    "3 3\r\n1 3\r\n2 3\r\n3 1\r\n2 1\r\n1 2\r\n0\r\n",
    "\n\n3 3\n\n1 3\n2 3\n3 1\n2 1\n1 2\n\n0\n\n",
    "2 1\n1 2\n2 1\n2 1\n0\n",
])
suite.add_many("11_state", [
    document([(3, [(1, 2), (2, 3), (3, 1)]), (3, [(1, 2), (2, 3), (3, 1)])]),
    document([(4, [(1, 2), (3, 4)]), (4, [(3, 4), (1, 2)]), (4, [])]),
])
suite.add_many("12_numeric", [
    document([(5000, [(1, 5000), (5000, 1)])]),
    document([(5000, [(5000, 5000), (1, 1), (5000, 1)])]),
    document([(2, [(1, 2), (1, 2), (1, 2), (2, 1)])]),
])
suite.add("13_long_run", "repeated_small",
          document([(4, [(1, 2), (2, 3), (3, 1), (3, 4)])] * 400))
extreme_generator = random.Random(31415)
suite.add("14_extreme", "dense_max", document([(5000, [
    (extreme_generator.randint(1, 5000), extreme_generator.randint(1, 5000))
    for _ in range(200000)])]))
suite.add("15_envelope", "no_final_newline", "2 1\n1 2\n0", raw=True)
suite.add_many("15_envelope", [
    "2\t1\n1\t2\n0\n",
    "2 1 \n1 2 \n0 \n",
    "02 01\n01 02\n0\n",
])
suite.add("16_recursion", "deep_chain",
          document([(5000, [(index, index + 1) for index in range(1, 5000)])]))
suite.add("17_memory", "many_duplicate_edges", document([(5000, [
    (index % 5000 + 1, (index * 7) % 5000 + 1) for index in range(250000)])]))
suite.add_many("20_heuristic_trap", [
    document([(3, [(1, 2), (2, 1), (2, 3), (3, 2)])]),
    document([(4, [(1, 2), (2, 1), (2, 3), (3, 3)])]),
])
suite.skip("18_precision", "vertex identifiers and counts are exact integers, with no arithmetic beyond indexing")
suite.skip("19_collision", "components are indexed by discovery order in arrays, never by hashing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
