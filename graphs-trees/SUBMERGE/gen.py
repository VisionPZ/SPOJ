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

SAMPLE = "3 3\n1 2\n2 3\n1 3\n6 8\n1 3\n6 1\n6 3\n4 1\n6 4\n5 2\n3 2\n3 5\n0 0\n"
sys.setrecursionlimit(100000)


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        islands, bridges = int(tokens[position]), int(tokens[position + 1])
        position += 2
        if islands == 0 and bridges == 0:
            break
        edges = []
        for _ in range(bridges):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((islands, edges))
    return cases


def components(islands, edges, excluded=-1):
    adjacency = [set() for _ in range(islands + 1)]
    for first, second in edges:
        adjacency[first].add(second)
        adjacency[second].add(first)
    seen = [False] * (islands + 1)
    count = 0
    for node in range(1, islands + 1):
        if seen[node] or node == excluded:
            continue
        count += 1
        stack = [node]
        seen[node] = True
        while stack:
            current = stack.pop()
            for other in adjacency[current]:
                if not seen[other]:
                    seen[other] = True
                    stack.append(other)
    return count


def brute_points(islands, edges):
    base = components(islands, edges)
    return sum(1 for removed in range(1, islands + 1)
               if components(islands, [edge for edge in edges if removed not in edge],
                             removed) > base)


def tarjan(islands, edges):
    adjacency = [[] for _ in range(islands + 1)]
    for identifier, (first, second) in enumerate(edges):
        adjacency[first].append((second, identifier))
        adjacency[second].append((first, identifier))
    discovery = [0] * (islands + 1)
    low = [0] * (islands + 1)
    articulation = [False] * (islands + 1)
    timer = [0]

    def search(node, parent_edge):
        timer[0] += 1
        discovery[node] = low[node] = timer[0]
        children = 0
        for other, identifier in adjacency[node]:
            if identifier == parent_edge:
                continue
            if discovery[other]:
                low[node] = min(low[node], discovery[other])
                continue
            search(other, identifier)
            low[node] = min(low[node], low[other])
            if parent_edge != -1 and low[other] >= discovery[node]:
                articulation[node] = True
            children += 1
        if parent_edge == -1 and children > 1:
            articulation[node] = True

    for node in range(1, islands + 1):
        if not discovery[node]:
            search(node, -1)
    return sum(articulation)


def oracle(text):
    lines = []
    for islands, edges in parse(text):
        if islands <= 20:
            lines.append(str(brute_points(islands, edges)))
        else:
            lines.append(str(tarjan(islands, edges)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n1\n"

for trial in range(120):
    generator = random.Random(1200 + trial)
    islands = generator.randint(1, 9)
    edges = [(node, generator.randint(1, node - 1)) for node in range(2, islands + 1)]
    for _ in range(generator.randint(0, 5)):
        edges.append((generator.randint(1, islands), generator.randint(1, islands)))
    assert tarjan(islands, edges) == brute_points(islands, edges), (islands, edges)


def document(cases):
    text = ""
    for islands, edges in cases:
        text += f"{islands} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)
    return text + "0 0\n"


def connected_random_case(generator, limit):
    islands = generator.randint(1, limit)
    edges = [(node, generator.randint(1, node - 1)) for node in range(2, islands + 1)]
    for _ in range(generator.randint(0, limit)):
        edges.append((generator.randint(1, islands), generator.randint(1, islands)))
    return islands, edges


generator = random.Random(20261210)
MAX_CASES = [connected_random_case(generator, 10000) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10000, [(index + 1, index) for index in range(1, 10000)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUBMERGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(1, 2)])]),
    document([(3, [(1, 2), (2, 3)])]),
    document([(3, [(1, 2), (2, 3), (1, 3)])]),
    document([(4, [(1, 2), (2, 3), (3, 4)])]),
])
suite.add_many("03_boundary", [
    document([(10000, [(index, index + 1) for index in range(1, 10000)])]),
    document([(10000, [(index, index % 10000 + 1) for index in range(1, 10001)])]),
    document([(10000, [(1, index) for index in range(2, 10001)])]),
])
suite.add_many("04_structured", [
    document([(5, [(index, index + 1) for index in range(1, 5)] + [(5, 1)])]),
    document([(4, [(1, 2), (1, 3), (1, 4)])]),
    document([(6, [(index, index + 1) for index in range(1, 6)] + [(1, 3), (3, 5)])]),
])
suite.add_many("05_adversarial", [
    document([(2, [(1, 2)] * 5)]),
    document([(3, [(1, 2), (2, 3), (3, 1), (1, 2)])]),
    document([(5, [(index, index + 1) for index in range(1, 5)] + [(1, 3), (2, 4)])]),
])

suite.random_cases(lambda rng, count: document(
    [connected_random_case(rng, 40) for _ in range(2)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for islands in (3, 4):
        base = [(node, node - 1) for node in range(2, islands + 1)]
        for extra in ([], [(1, islands)], [(1, 2)], [(2, 3)]):
            cases.append((islands, base + extra))
    for start in range(0, len(cases), 4):
        yield f"g{start:03d}", document(cases[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  3 \n 1 2 \n 2 3 \n 1 3 \n 0 0 \n",
    "3 3\r\n1 2\r\n2 3\r\n1 3\r\n0 0\r\n",
])
suite.add_many("11_state", [
    document([(3, [(1, 2), (2, 3)]), (3, [(1, 2), (2, 3)])]),
    document([(3, [(1, 2), (2, 3)]), (2, [(1, 2)]), (3, [(1, 2), (2, 3)])]),
])
suite.add("12_numeric", "max_nodes",
          document([(10000, [(index, index + 1) for index in range(1, 10000)]),
                    (10000, [(1, index) for index in range(2, 10001)])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima",
          document([(10000, [(index, index + 1) for index in range(1, 10000)] +
                     [(index, index + 2) for index in range(1, 9999)])]))
suite.add("15_envelope", "no_final_newline", "3 2\n1 2\n2 3\n0 0", raw=True)
suite.add("15_envelope", "tabs", "3\t2\n1\t2\n2\t3\n0 0\n")
suite.skip("16_recursion", "the depth-first recursion is bounded by the island count and the chain case reaches it")
suite.skip("17_memory", "adjacency of a hundred thousand edges")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "edges are indexed directly by identifier")
suite.skip("20_heuristic_trap", "the low-link criterion is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
