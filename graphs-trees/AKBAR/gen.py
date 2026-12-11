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

SAMPLE = ("2\n3 2 2\n1 2\n2 3\n1 2\n2 0\n4 5 2\n1 4\n1 2\n1 3\n4 2\n"
          "3 4\n2 1\n3 0\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n, r, m = int(tokens[position]), int(tokens[position + 1]), int(tokens[position + 2])
        position += 3
        edges = []
        for _ in range(r):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        soldiers = []
        for _ in range(m):
            soldiers.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((n, edges, soldiers))
    return cases


def brute_verdict(n, edges, soldiers):
    adjacency = [[] for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    protectors = [set() for _ in range(n + 1)]
    for identifier, (base, strength) in enumerate(soldiers):
        distance = [-1] * (n + 1)
        distance[base] = 0
        queue = deque([base])
        while queue:
            node = queue.popleft()
            protectors[node].add(identifier)
            if distance[node] == strength:
                continue
            for other in adjacency[node]:
                if distance[other] == -1:
                    distance[other] = distance[node] + 1
                    queue.append(other)
    return "Yes" if all(len(protectors[city]) == 1 for city in range(1, n + 1)) else "No"


def bfs_verdict(n, edges, soldiers):
    adjacency = [[] for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    claimed = [-1] * (n + 1)
    pending = deque()
    conflict = False
    for identifier, (base, strength) in enumerate(soldiers):
        if claimed[base] != -1:
            conflict = True
            continue
        claimed[base] = identifier
        pending.append((base, strength))
    covered = sum(1 for city in range(1, n + 1) if claimed[city] != -1)
    while pending:
        node, remaining = pending.popleft()
        if remaining == 0:
            continue
        for other in adjacency[node]:
            if claimed[other] == -1:
                claimed[other] = claimed[node]
                covered += 1
                pending.append((other, remaining - 1))
            elif claimed[other] != claimed[node]:
                conflict = True
    return "Yes" if not conflict and covered == n else "No"


def oracle(text):
    lines = []
    for n, edges, soldiers in parse(text):
        lines.append(brute_verdict(n, edges, soldiers) if n <= 40
                     else bfs_verdict(n, edges, soldiers))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "No\nYes\n"

for trial in range(120):
    generator = random.Random(6600 + trial)
    n = generator.randint(1, 9)
    edges = [(node, generator.randint(1, node - 1)) for node in range(2, n + 1)]
    for _ in range(generator.randint(0, 4)):
        edges.append((generator.randint(1, n), generator.randint(1, n)))
    soldiers = [(generator.randint(1, n), generator.randint(0, 3))
                for _ in range(generator.randint(1, 4))]
    assert brute_verdict(n, edges, soldiers) == bfs_verdict(n, edges, soldiers), (n, edges, soldiers)


def document(cases):
    text = f"{len(cases)}\n"
    for n, edges, soldiers in cases:
        text += f"{n} {len(edges)} {len(soldiers)}\n"
        text += "".join(f"{a} {b}\n" for a, b in edges)
        text += "".join(f"{k} {s}\n" for k, s in soldiers)
    return text


def random_case(generator, limit):
    n = generator.randint(1, limit)
    edges = [(node, generator.randint(1, node - 1)) for node in range(2, n + 1)]
    for _ in range(generator.randint(0, limit)):
        edges.append((generator.randint(1, n), generator.randint(1, n)))
    soldiers = [(generator.randint(1, n), generator.randint(0, 10))
                for _ in range(generator.randint(1, min(n, 10)))]
    return n, edges, soldiers


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 20000) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(20000, [(node, node - 1) for node in range(2, 20001)],
                        [(index, 0) for index in range(1, 20001)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AKBAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [], [(1, 0)])]),
    document([(1, [], [(1, 5)])]),
    document([(2, [(1, 2)], [(1, 0), (2, 0)])]),
    document([(2, [(1, 2)], [(1, 1)])]),
])
suite.add_many("03_boundary", [
    document([(100000, [(node, node - 1) for node in range(2, 100001)], [(1, 100000)])]),
    document([(100000, [(node, node - 1) for node in range(2, 100001)],
               [(index, 0) for index in range(1, 100001)])]),
    document([(100000, [(node, node - 1) for node in range(2, 100001)],
               [(1, 50000), (100000, 50000)])]),
])
suite.add_many("04_structured", [
    document([(5, [(1, 2), (2, 3), (3, 4), (4, 5)], [(3, 4)])]),
    document([(5, [(1, 2), (2, 3), (3, 4), (4, 5)], [(1, 2), (5, 2)])]),
    document([(5, [(1, 2), (2, 3), (3, 4), (4, 5)], [(1, 1), (5, 1)])]),
])
suite.add_many("05_adversarial", [
    document([(3, [(1, 2), (2, 3)], [(1, 0), (3, 0)])]),
    document([(3, [(1, 2), (2, 3)], [(2, 1)])]),
    document([(3, [(1, 2), (2, 3)], [(2, 2)])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 40) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for edges in ([], [(1, 2)], [(1, 2), (2, 3)]):
        nodes = 3 if edges and edges[-1][1] == 3 else (2 if edges else 1)
        for soldiers in ([(1, 0)], [(1, 1)], [(1, 2)], [(1, 1), (2, 1)]):
            if all(city <= nodes for city, _ in soldiers):
                cases.append((nodes, edges, soldiers))
    for start in range(0, len(cases), 4):
        yield f"g{start:03d}", document(cases[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "chain_of_soldiers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1  1 \n 1 2 \n 1 1 \n",
    "1\r\n2 1 1\r\n1 2\r\n1 1\r\n",
])
suite.add_many("11_state", [
    document([(2, [(1, 2)], [(1, 1)]), (2, [(1, 2)], [(1, 1)])]),
    document([(2, [(1, 2)], [(1, 1)]), (2, [(1, 2)], [(1, 0)])]),
])
suite.add("12_numeric", "strength_extremes",
          document([(3, [(1, 2), (2, 3)], [(2, 1000000)]),
                    (3, [(1, 2), (2, 3)], [(2, 0), (1, 1), (3, 1)])]))
suite.add("13_long_run", "many_cities",
          document([(20000, [(node, node - 1) for node in range(2, 20001)], [(1, 20000)])]))
suite.add("14_extreme", "combined_maxima",
          document([(20000, [(node, node - 1) for node in range(2, 20001)],
                     [(index, 0) for index in range(20000, 0, -1)])]))
suite.add("15_envelope", "no_final_newline", "1\n1 0 1\n1 0", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t0\t1\n1\t0\n")
suite.skip("16_recursion", "the breadth-first search uses an explicit queue")
suite.skip("17_memory", "adjacency of the roads and one claim array")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "cities are indexed directly")
suite.skip("20_heuristic_trap", "the multi-source search is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
