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

SAMPLE = ("3\n2\n1 0\n5\n3 2\n2 1\n0 2\n2 4\n9\n3 1\n6 5\n3 4\n0 3\n8 1\n1 7\n1 6\n2 3\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        edges = []
        for _ in range(count - 1):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((count, edges))
    return cases


def farthest(adjacency, source):
    distance = [-1] * len(adjacency)
    distance[source] = 0
    pending = deque([source])
    best = source
    while pending:
        node = pending.popleft()
        if distance[node] > distance[best]:
            best = node
        for other in adjacency[node]:
            if distance[other] == -1:
                distance[other] = distance[node] + 1
                pending.append(other)
    return best, distance[best]


def diameter_radius(count, edges):
    adjacency = [[] for _ in range(count)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    endpoint = farthest(adjacency, 0)[0]
    diameter = farthest(adjacency, endpoint)[1]
    return (diameter + 1) // 2


def brute(count, edges):
    adjacency = [[] for _ in range(count)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    return min(farthest(adjacency, node)[1] for node in range(count))


def oracle(text):
    return "\n".join(str(diameter_radius(count, edges)) for count, edges in parse(text)) + "\n"


assert oracle(SAMPLE) == "1\n1\n2\n"

for trial in range(150):
    generator = random.Random(700 + trial)
    count = generator.randint(2, 20)
    edges = [(node, generator.randint(0, node - 1)) for node in range(1, count)]
    assert diameter_radius(count, edges) == brute(count, edges), edges


def document(cases):
    text = f"{len(cases)}\n"
    for count, edges in cases:
        text += f"{count}\n" + "".join(f"{a} {b}\n" for a, b in edges)
    return text


def random_case(generator, limit):
    count = generator.randint(5, limit)
    edges = [(node, generator.randint(0, node - 1)) for node in range(1, count)]
    return count, edges


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000) for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100000, [(index + 1, index) for index in range(0, 99999)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCPC11J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, [(0, 1)])]),
    document([(3, [(0, 1), (1, 2)])]),
    document([(4, [(0, 1), (0, 2), (0, 3)])]),
    document([(5, [(0, 1), (1, 2), (2, 3), (3, 4)])]),
])
suite.add_many("03_boundary", [
    document([(100000, [(index, index + 1) for index in range(0, 99999)])]),
    document([(100000, [(0, index) for index in range(1, 100000)])]),
    document([(6, [(index, index + 1) for index in range(5)])]),
])
suite.add_many("04_structured", [
    document([(1000, [(index // 2, index) for index in range(1, 1000)])]),
    document([(1000, [(index - 1, index) for index in range(1, 1000)])]),
    document([(1000, [(0, index) for index in range(1, 1000)])]),
])
suite.add_many("05_adversarial", [
    document([(10, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9)])]),
    document([(7, [(0, 1), (0, 2), (0, 3), (3, 4), (4, 5), (5, 6)])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 40)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for count in (3, 4, 5):
        for parents in itertools.product(*[range(node) for node in range(1, count)]):
            edges = [(node, parent) for node, parent in zip(range(1, count), parents)]
            cases.append((count, edges))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 0  1 \n 3 \n 0  1 \n 1  2 \n",
    "2\r\n2\r\n0 1\r\n3\r\n0 1\r\n1 2\r\n",
])
suite.add_many("11_state", [
    document([(2, [(0, 1)]), (2, [(0, 1)])]),
    document([(2, [(0, 1)]), (3, [(0, 1), (1, 2)])]),
])
suite.add("12_numeric", "single_edge", document([(2, [(1, 0)])]))
suite.add("13_long_run", "chain_50000", document([(50000, [(index, index + 1) for index in range(0, 49999)])]))
suite.add("14_extreme", "star_100000", document([(99999, [(0, index) for index in range(1, 99999)])]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0 1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n0\t1\n")
suite.skip("16_recursion", "the breadth-first searches are iterative")
suite.skip("17_memory", "adjacency of a hundred thousand nodes")
suite.skip("18_precision", "distances are exact integers")
suite.skip("19_collision", "nodes index arrays directly")
suite.skip("20_heuristic_trap", "the diameter argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
