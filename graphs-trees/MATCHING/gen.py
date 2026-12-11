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

SAMPLE = "5 4 6\n5 2\n1 2\n4 3\n3 1\n2 2\n4 4\n"


def parse(text):
    tokens = text.split()
    left, right, count = int(tokens[0]), int(tokens[1]), int(tokens[2])
    edges = [(int(tokens[3 + 2 * index]), int(tokens[4 + 2 * index])) for index in range(count)]
    return left, right, edges


def hopcroft_karp(left_count, right_count, edges):
    adjacency = [[] for _ in range(left_count + 1)]
    for first, second in edges:
        adjacency[first].append(second)
    match_left = [0] * (left_count + 1)
    match_right = [0] * (right_count + 1)
    distance = [0] * (left_count + 1)

    def build_layers():
        pending = deque()
        for node in range(1, left_count + 1):
            if match_left[node] == 0:
                distance[node] = 0
                pending.append(node)
            else:
                distance[node] = -1
        found = False
        while pending:
            node = pending.popleft()
            for other in adjacency[node]:
                partner = match_right[other]
                if partner == 0:
                    found = True
                elif distance[partner] == -1:
                    distance[partner] = distance[node] + 1
                    pending.append(partner)
        return found

    def augment(node):
        for other in adjacency[node]:
            partner = match_right[other]
            if partner == 0 or (distance[partner] == distance[node] + 1 and augment(partner)):
                match_left[node] = other
                match_right[other] = node
                return True
        distance[node] = -1
        return False

    matching = 0
    while build_layers():
        for node in range(1, left_count + 1):
            if match_left[node] == 0 and augment(node):
                matching += 1
    return matching


def oracle(text):
    left, right, edges = parse(text)
    return f"{hopcroft_karp(left, right, edges)}\n"


assert oracle(SAMPLE) == "3\n"


def brute(left_count, right_count, edges):
    from functools import lru_cache
    adjacency = [[] for _ in range(left_count + 1)]
    for first, second in edges:
        adjacency[first].append(second)

    @lru_cache(maxsize=None)
    def best(node, used):
        if node > left_count:
            return 0
        answer = best(node + 1, used)
        for other in adjacency[node]:
            if not (used >> other) & 1:
                answer = max(answer, 1 + best(node + 1, used | (1 << other)))
        return answer

    result = best(1, 0)
    best.cache_clear()
    return result


for trial in range(150):
    generator = random.Random(5200 + trial)
    left_count = generator.randint(1, 6)
    right_count = generator.randint(1, 6)
    edges = [(generator.randint(1, left_count), generator.randint(1, right_count))
             for _ in range(generator.randint(0, 12))]
    assert hopcroft_karp(left_count, right_count, edges) == brute(left_count, right_count, edges), edges


def document(left, right, edges):
    return f"{left} {right} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


generator = random.Random(20261210)
MAX_EDGES = [(generator.randint(1, 50000), generator.randint(1, 50000)) for _ in range(150000)]
MAX_INPUT = document(50000, 50000, MAX_EDGES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(50000, 50000, [(index, 50001 - index) for index in range(1, 50001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MATCHING", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, []),
    document(1, 1, [(1, 1)]),
    document(2, 2, [(1, 1), (2, 1)]),
    document(2, 2, [(1, 1), (2, 2)]),
    document(3, 3, [(1, 1), (2, 2), (3, 3), (1, 2)]),
])
suite.add_many("03_boundary", [
    document(50000, 50000, [(index, index) for index in range(1, 50001)]),
    document(50000, 1, [(index, 1) for index in range(1, 50001)]),
    document(1, 50000, [(1, index) for index in range(1, 50001)]),
])
suite.add_many("04_structured", [
    document(1000, 1000, [(index, index) for index in range(1, 1001)]),
    document(1000, 1000, [(index, 1001 - index) for index in range(1, 1001)]),
    document(1000, 1000, [(index, 1) for index in range(1, 1001)]),
])
suite.add_many("05_adversarial", [
    document(3, 3, [(1, 1), (1, 2), (2, 1), (3, 3)]),
    document(4, 4, [(1, 1), (2, 1), (3, 2), (4, 2)]),
])

def random_block(rng, count):
    left = rng.randint(1, 30)
    right = rng.randint(1, 30)
    edges = [(rng.randint(1, left), rng.randint(1, right))
             for _ in range(rng.randint(0, 60))]
    return document(left, right, edges)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    base = [(1, 1), (1, 2), (2, 1), (2, 2)]
    cases = []
    for chosen in range(1 << 4):
        edges = [edge for index, edge in enumerate(base) if (chosen >> index) & 1]
        cases.append((2, 2, edges))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(*cases[index])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "perfect_matching", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  3  2 \n 1  1 \n 2  2 \n",
    "3 3 2\r\n1 1\r\n2 2\r\n",
])
suite.add_many("11_state", [
    document(3, 3, [(1, 1), (2, 2)]),
    document(3, 3, [(1, 1), (2, 2), (1, 2)]),
])
suite.add("12_numeric", "maximum_counts",
          document(50000, 50000, [(1, index) for index in range(1, 50001)]))
suite.add("13_long_run", "long_path",
          document(50000, 50000, [(index, index) for index in range(1, 50001)] +
                   [(index, index + 1) for index in range(1, 50000)]))
suite.add("14_extreme", "combined_maxima",
          document(50000, 50000, [(index, index) for index in range(50000, 0, -1)]))
suite.add("15_envelope", "no_final_newline", "2 2 1\n1 1", raw=True)
suite.add("15_envelope", "tabs", "2\t2\t1\n1\t1\n")
suite.skip("16_recursion", "the augmenting DFS depth is bounded by the layer count")
suite.skip("17_memory", "adjacency of a hundred and fifty thousand edges")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "vertices are indexed directly")
suite.skip("20_heuristic_trap", "Hopcroft-Karp is exact, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
