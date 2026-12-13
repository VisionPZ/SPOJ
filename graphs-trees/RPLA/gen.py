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

SAMPLE = "2\n\n5 6\n2 0\n2 4\n1 4\n1 2\n3 2\n4 0\n\n5 4\n1 0\n2 0\n3 2\n4 2\n"
SAMPLE_OUTPUT = ("Scenario #1:\n1 0\n2 4\n3 2\n4 1\n4 3\n"
                 "Scenario #2:\n1 0\n2 1\n2 2\n3 3\n3 4\n")


def ranks(n, edges):
    below = [[] for _ in range(n)]
    waiting = [0] * n
    for lower, higher in edges:
        below[higher].append(lower)
        waiting[lower] += 1
    rank = [1] * n
    ready = [employee for employee in range(n) if waiting[employee] == 0]
    position = 0
    while position < len(ready):
        current = ready[position]
        position += 1
        for following in below[current]:
            rank[following] = max(rank[following], rank[current] + 1)
            waiting[following] -= 1
            if waiting[following] == 0:
                ready.append(following)
    return rank


def brute_ranks(n, edges):
    rank = [1] * n
    for _ in range(n):
        changed = False
        for lower, higher in edges:
            if rank[lower] < rank[higher] + 1:
                rank[lower] = rank[higher] + 1
                changed = True
        if not changed:
            break
    return rank


for trial in range(400):
    generator = random.Random(31400 + trial)
    node_count = generator.randint(1, 9)
    order = list(range(node_count))
    generator.shuffle(order)
    possible = [(order[first], order[second])
                for first in range(node_count)
                for second in range(first + 1, node_count)]
    generator.shuffle(possible)
    edge_list = possible[:generator.randint(0, len(possible))]
    assert ranks(node_count, edge_list) == brute_ranks(node_count, edge_list), (
        node_count, edge_list)


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    case_count = tokens[position]
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        n = tokens[position]
        r = tokens[position + 1]
        position += 2
        edges = []
        for _ in range(r):
            edges.append((tokens[position], tokens[position + 1]))
            position += 2
        rank = ranks(n, edges)
        order = sorted(range(n), key=lambda employee: (rank[employee], employee))
        lines.append(f"Scenario #{case_index}:")
        lines.extend(f"{rank[employee]} {employee}" for employee in order)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(cases):
    text = f"{len(cases)}\n"
    for n, edges in cases:
        text += f"{n} {len(edges)}\n"
        for lower, higher in edges:
            text += f"{lower} {higher}\n"
    return text


def random_dag(rng, n, edge_count):
    if n < 2:
        return []
    order = list(range(n))
    rng.shuffle(order)
    edge_count = min(edge_count, n * (n - 1) // 2)
    pairs = set()
    while len(pairs) < edge_count:
        first = rng.randrange(n - 1)
        second = rng.randrange(first + 1, n)
        pairs.add((first, second))
    return [(order[second], order[first]) for first, second in sorted(pairs)]


def chain_down(n):
    return [(index + 1, index) for index in range(n - 1)]


def chain_up(n):
    return [(index, index + 1) for index in range(n - 1)]


def star(n):
    return [(index, 0) for index in range(1, n)]


generator = random.Random(20261213)
MAX_INPUT_CASES = [(1000, random_dag(generator, 1000, 10000)) for _ in range(10)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(1000, chain_down(1000)) for _ in range(50)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [(1, 0)])]),
    document([(3, [(1, 0), (2, 0)])]),
    document([(3, [(0, 2), (2, 1)])]),
    document([(4, [(1, 0), (2, 0), (3, 0)])]),
])
suite.add_many("03_boundary", [
    document([(1000, [(999, 0)])]),
    document([(2, [(1, 0)]), (2, [(0, 1)])]),
    document([(1000, [(0, 999)])]),
    document([(1000, [(employee, 999) for employee in range(999)])]),
    document([(1000, [(999, employee) for employee in range(999)])]),
])
suite.add_many("04_structured", [
    document([(10, chain_down(10))]),
    document([(10, chain_up(10))]),
    document([(10, star(10))]),
    document([(10, [])]),
    document([(10, [(1, 0)] * 5)]),
    document([(10, [(index, index - 1) for index in range(1, 10)] +
                 [(index, index - 2) for index in range(2, 10)])]),
])
suite.add_many("05_adversarial", [
    document([(1000, chain_down(1000))]),
    document([(1000, chain_up(1000))]),
    document([(1000, star(1000))]),
    document([(1000, [(999, employee) for employee in range(998, -1, -1)])]),
    document([(1000, [(999, 500)])]),
    document([(30, [(index, index + 1) for index in range(29)] * 2)]),
    document([(20, [(19, index) for index in range(19)] + chain_down(20))]),
])
suite.random_cases(lambda rng, count: document(
    [(n, random_dag(rng, n, rng.randint(0, 4 * n + 1)))
     for n in [rng.randint(1, 30) for _ in range(count)]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    documents = []
    single = []
    pairs = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    for mask in range(1 << 6):
        edges = [pairs[index] for index in range(6) if mask >> index & 1]
        waiting = [0] * 3
        for lower, higher in edges:
            waiting[lower] += 1
        stack = [employee for employee in range(3) if waiting[employee] == 0]
        seen = 0
        while stack:
            current = stack.pop()
            seen += 1
            for following in [lower for lower, higher in edges
                              if higher == current]:
                waiting[following] -= 1
                if waiting[following] == 0:
                    stack.append(following)
        if seen == 3:
            single.append((3, edges))
    for index in range(0, len(single), 6):
        block = single[index:index + 6]
        documents.append((f"g{index:03d}", document(block)))
    return documents


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_dense", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_chains", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n\n 3 2 \n 1 0 \n 2 0 \n\n\n 4 3\n3 2\n2 1\n1 0\n",
    "2\r\n3 2\r\n1 0\r\n2 0\r\n4 3\r\n3 2\r\n2 1\r\n1 0\r\n",
    "2\n3\t2\n1\t0\n2\t0\n4\t3\n3\t2\n2\t1\n1\t0\n",
])
suite.add_many("11_state", [
    document([(5, chain_down(5)), (5, chain_down(5))]),
    document([(5, chain_down(5)), (5, star(5)), (5, chain_down(5))]),
])
suite.add_many("12_numeric", [
    document([(1000, [(999, 0), (998, 0), (999, 998)])]),
    document([(1000, [(0, 999), (0, 998)])]),
])
suite.add("13_long_run", "many_small_cases",
          document([(12, chain_down(12))] * 300))
suite.add("14_extreme", "single_max_case",
          document([(1000, random_dag(generator, 1000, 10000))]))
suite.add("15_envelope", "no_final_newline",
          "2\n3 2\n1 0\n2 0\n4 1\n3 2", raw=True)
suite.add("15_envelope", "trailing_spaces",
          "2 \n3 2 \n1 0 \n2 0 \n\n4 3 \n3 2 \n2 1 \n1 0 \n")
suite.add("16_recursion", "long_chains",
          document([(1000, chain_down(1000)), (1000, chain_up(1000))]))
suite.add("17_memory", "eight_dense",
          document([(1000, random_dag(generator, 1000, 10000))
                    for _ in range(8)]))
suite.skip("18_precision",
           "the ranks are small exact integers bounded by 1000, so no rounding or overflow arithmetic exists")
suite.skip("19_collision",
           "the graph is indexed by employee number only, with no hashing or key clustering anywhere")
suite.add_many("20_heuristic_trap", [
    document([(4, [(1, 0), (2, 0), (1, 2)])]),
    document([(5, [(2, 0), (2, 1), (1, 0), (3, 2), (3, 1)])]),
    document([(6, [(3, 0), (3, 1), (2, 1), (2, 0), (1, 0), (5, 3), (5, 2)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
