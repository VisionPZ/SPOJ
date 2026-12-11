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

SAMPLE = "4 4\n1 2\n3 2\n4 3\n2 1\n"


def parse(text):
    tokens = text.split()
    n, m = int(tokens[0]), int(tokens[1])
    edges = [(int(tokens[2 + 2 * index]), int(tokens[3 + 2 * index])) for index in range(m)]
    return n, edges


def reach_all(n, edges):
    reversed_edges = [[] for _ in range(n + 1)]
    for a, b in edges:
        reversed_edges[b].append(a)
    candidates = []
    for target in range(1, n + 1):
        reached = [False] * (n + 1)
        reached[target] = True
        stack = [target]
        while stack:
            node = stack.pop()
            for other in reversed_edges[node]:
                if not reached[other]:
                    reached[other] = True
                    stack.append(other)
        if all(reached[node] for node in range(1, n + 1)):
            candidates.append(target)
    return candidates


def oracle(text):
    n, edges = parse(text)
    if n <= 300:
        answer = reach_all(n, edges)
    else:
        answer = kosaraju_candidates(n, edges)
    if not answer:
        return "0\n\n"
    return f"{len(answer)}\n" + " ".join(map(str, answer)) + "\n"


def kosaraju_candidates(n, edges):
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
    sinks = [index for index in range(count) if out_degree[index] == 0]
    if len(sinks) != 1:
        return []
    return [node for node in range(1, n + 1) if component[node] == sinks[0]]


assert oracle(SAMPLE) == "2\n1 2\n"

for trial in range(150):
    generator = random.Random(3800 + trial)
    n = generator.randint(1, 8)
    edges = [(generator.randint(1, n), generator.randint(1, n))
             for _ in range(generator.randint(0, 14))]
    assert kosaraju_candidates(n, edges) == reach_all(n, edges), (n, edges)


def document(n, edges):
    return f"{n} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


generator = random.Random(20261210)
MAX_N = 100000
MAX_EDGES = [(generator.randint(1, MAX_N), generator.randint(1, MAX_N)) for _ in range(200000)]
MAX_INPUT = document(MAX_N, MAX_EDGES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_N, [(index, (index - 2) % MAX_N + 1) for index in range(1, MAX_N + 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CAPCITY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, []),
    document(2, []),
    document(2, [(1, 2)]),
    document(2, [(1, 2), (2, 1)]),
])
suite.add_many("03_boundary", [
    document(100000, [(index, index + 1) for index in range(1, 100000)]),
    document(100000, [(index + 1, index) for index in range(1, 100000)]),
    document(100000, [(index, index % 100000 + 1) for index in range(1, 100001)]),
])
suite.add_many("04_structured", [
    document(5, [(index, index + 1) for index in range(1, 5)]),
    document(5, [(index + 1, index) for index in range(1, 5)]),
    document(6, [(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4)]),
])
suite.add_many("05_adversarial", [
    document(3, [(1, 2), (1, 1)]),
    document(4, [(1, 2), (3, 4)]),
    document(2, [(1, 1), (2, 2)]),
])

def random_block(generator, count):
    n = generator.randint(1, 30)
    return document(n, [(generator.randint(1, n), generator.randint(1, n))
                        for _ in range(generator.randint(0, 40))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    base = [(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]
    for chosen in range(1 << 6):
        edges = [edge for index, edge in enumerate(base) if (chosen >> index) & 1]
        yield f"g{chosen:02d}", document(3, edges)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_cycle", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  4 \n 1 2 \n 3 2 \n 4 3 \n 2 1 \n",
    "4 4\r\n1 2\r\n3 2\r\n4 3\r\n2 1\r\n",
])
suite.add("12_numeric", "self_loops", document(3, [(1, 1), (2, 2), (3, 3)]))
suite.add("13_long_run", "chain", document(99999, [(index, index + 1) for index in range(1, 99999)]))
suite.add("14_extreme", "cycle_max", document(100000, [(index, (index + 7) % 100000 + 1)
                                                     for index in range(1, 100001)]))
suite.add("15_envelope", "no_final_newline", "2 1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "2\t1\n1\t2\n")
suite.skip("11_state", "one graph per run with freshly allocated arrays")
suite.skip("16_recursion", "Kosaraju is implemented with explicit stacks")
suite.skip("17_memory", "adjacency of two hundred thousand edges twice")
suite.skip("18_precision", "node identifiers are exact integers")
suite.skip("19_collision", "components are indexed by discovery order, never hashed")
suite.skip("20_heuristic_trap", "the sink component argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
