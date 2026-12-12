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

NODE_COUNT = 501
INF = float("inf")

SAMPLE = """7
0 1 4
0 3 8
1 4 1
1 2 2
4 2 3
2 5 3
3 4 2
0
4
1
4
5
7
"""


def shortest(edges, source):
    adjacency = [[] for _ in range(NODE_COUNT)]
    for first, second, cost in edges:
        adjacency[first].append((second, cost))
        adjacency[second].append((first, cost))
    distance = [INF] * NODE_COUNT
    distance[source] = 0
    pending = [(0, source)]
    while pending:
        current, node = heapq.heappop(pending)
        if current > distance[node]:
            continue
        for neighbour, cost in adjacency[node]:
            candidate = current + cost
            if candidate < distance[neighbour]:
                distance[neighbour] = candidate
                heapq.heappush(pending, (candidate, neighbour))
    return distance


def answer(edges, source, queries):
    distance = shortest(edges, source)
    lines = ["NO PATH" if distance[target] == INF else str(distance[target])
             for target in queries]
    return "\n".join(lines) + "\n"


def render(edges, source, queries):
    lines = [str(len(edges))]
    lines.extend(f"{first} {second} {cost}" for first, second, cost in edges)
    lines.append(str(source))
    lines.append(str(len(queries)))
    lines.extend(str(target) for target in queries)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    edge_count = tokens[position]
    position += 1
    edges = []
    for _ in range(edge_count):
        edges.append((tokens[position], tokens[position + 1], tokens[position + 2]))
        position += 3
    source = tokens[position]
    position += 1
    query_count = tokens[position]
    position += 1
    queries = tokens[position:position + query_count]
    return answer(edges, source, queries)


assert oracle(SAMPLE) == "4\n5\n9\nNO PATH\n"


def random_graph(rng, node_count, edge_count, query_count, max_cost=100):
    edges = []
    for _ in range(edge_count):
        first = rng.randrange(node_count)
        second = rng.randrange(node_count)
        edges.append((first, second, rng.randint(1, max_cost)))
    source = rng.randrange(node_count)
    queries = [rng.randrange(node_count) for _ in range(query_count)]
    return render(edges, source, queries)


def chain_edges(top, cost=100):
    return [(node, node - 1, cost) for node in range(top, 0, -1)]


MAX_INPUT_RNG = random.Random(20261212)
MAX_INPUT_EDGES = [(MAX_INPUT_RNG.randint(100, 500), MAX_INPUT_RNG.randint(100, 500), 100)
                   for _ in range(500)]
MAX_INPUT = render(MAX_INPUT_EDGES, 500, [500] * 500)
MAX_OUTPUT = render(chain_edges(500), 0, list(range(1, 501)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRVCOST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(0, 1, 5)], 0, [0, 1, 2]),
    render([(5, 6, 7)], 0, [5]),
    render([(0, 0, 5)], 0, [0]),
    render([(0, 500, 1)], 500, [0]),
    render([(0, 1, 100)], 1, [0, 1]),
])
suite.add_many("03_boundary", [
    render([(0, 500, 100)], 0, [500]),
    render([(0, 500, 100)], 500, [0]),
    render([(0, 1, 1)], 0, [500]),
    render([(500, 500, 1)], 500, [500]),
    render([(0, 500, 1), (500, 0, 100)], 0, [500]),
    render([(0, 1, 100), (0, 1, 1), (0, 1, 50)], 0, [1]),
])
path_ten = [(node, node + 1, 1) for node in range(10)]
suite.add_many("04_structured", [
    render(path_ten, 0, list(range(10))),
    render(path_ten, 9, list(range(10))),
    render([(0, node, node) for node in range(1, 10)], 0, list(range(10))),
    render([(first, second, 1) for first in range(5) for second in range(first + 1, 5)],
           0, list(range(5))),
    render([(node, (node + 1) % 10, 7) for node in range(10)], 0, list(range(10))),
    render([(0, 1, 3), (1, 2, 3), (0, 2, 3), (2, 3, 3)], 3, [0, 1, 2, 3]),
])
suite.add_many("05_adversarial", [
    render([(0, 2, 5), (0, 1, 1), (1, 2, 1)], 0, [2]),
    render([(0, 1, 1), (2, 3, 1)], 0, [1, 2, 3]),
    render([(0, 1, 10), (1, 2, 1), (0, 2, 3), (2, 3, 1), (1, 3, 1)], 0, [1, 2, 3]),
    render([(0, 1, 4), (1, 2, 4), (0, 2, 7), (2, 3, 4), (1, 3, 4)], 0, [2, 3]),
    render([(0, 1, 2), (0, 2, 3), (1, 2, 1), (2, 3, 2), (1, 3, 9), (3, 4, 1)], 0,
           [3, 4]),
])
suite.random_cases(lambda rng, per_seed: random_graph(
    rng, rng.randint(2, 20), rng.randint(1, 30), rng.randint(1, 10)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(0, 1), (1, 2), (0, 2)]
    counter = 0
    for mask in range(8):
        chosen = [pairs[index] for index in range(3) if mask >> index & 1]
        for weights in itertools.product((1, 2), repeat=len(chosen)):
            edges = [(first, second, weight)
                     for (first, second), weight in zip(chosen, weights)]
            yield f"g{counter:03d}", render(edges, 0, [0, 1, 2])
            counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_each", MAX_INPUT)
suite.add("09_max_output", "chain_of_five_hundred", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "7\n 0  1  4 \n0 3 8\n1 4 1\n1 2 2\n4 2 3\n2 5 3\n3 4 2\n0\n4\n1\n4\n5\n7\n",
    "2\r\n0 1 4\r\n3 4 2\r\n0\r\n2\r\n4\r\n1\r\n",
    "\n7\n\n0 1 4\n0 3 8\n1 4 1\n1 2 2\n4 2 3\n2 5 3\n3 4 2\n\n0\n\n4\n\n1\n4\n5\n7\n",
    "7\n\t0\t1\t4\n\t0\t3\t8\n\t1\t4\t1\n\t1\t2\t2\n\t4\t2\t3\n\t2\t5\t3\n\t3\t4\t2\n\t0\n\t4\n\t1\n\t4\n\t5\n\t7\n",
    "3\n000 001 004\n001 002 002\n000 002 009\n000\n3\n001\n002\n500\n",
])
suite.add_many("11_state", [
    render([(0, 5, 3), (5, 6, 2)], 0, [5, 5, 500, 5, 0, 500]),
    render([(0, 5, 3), (5, 6, 2)], 6, [5, 0, 6, 5, 0]),
    render([(0, 1, 7)], 0, [1, 1, 1]),
])
suite.add_many("12_numeric", [
    render(chain_edges(500), 500, [0]),
    render([(0, 500, 100)], 0, [0, 500]),
    render([(0, 500, weight) for weight in range(1, 101)], 0, [500]),
    render(chain_edges(100), 0, [100]),
])
suite.add("13_long_run", "parallel_edge_pairs",
          render([(0, 1, (index % 100) + 1) for index in range(500)], 0,
                 [0, 1] * 250))
suite.add("14_extreme", "star_of_five_hundred",
          render([(0, node, 100) for node in range(1, 501)], 0, list(range(1, 501))))
suite.add("15_envelope", "no_final_newline",
          "3\n0 1 4\n1 2 5\n0 2 9\n0\n2\n2\n1", raw=True,
          expected=oracle("3\n0 1 4\n1 2 5\n0 2 9\n0\n2\n2\n1\n"))
suite.add("15_envelope", "trailing_spaces", "2\n0 1 3  \n1 2 4 \n0\n2\n2 \n1 \n")
suite.skip("16_recursion", "Dijkstra is an iterative heap loop over a flat 501-entry array, with no recursion.")
suite.add("17_memory", "parallel_max_pair",
          render([(0, 500, (index % 100) + 1) for index in range(500)], 500,
                 [0, 500] * 250))
suite.skip("18_precision", "Every cost is a small positive integer and the largest path sums to 50000, exact in int.")
suite.skip("19_collision", "The priority queue orders plain integer pairs, so there is no hash table or key set to collide.")
suite.add_many("20_heuristic_trap", [
    render([(0, 1, 1), (1, 2, 1), (0, 2, 5), (2, 3, 1), (1, 3, 10)], 0, [2, 3]),
    render([(0, 1, 1), (1, 2, 100), (0, 2, 2), (2, 3, 1), (1, 3, 1)], 0, [2, 3]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
