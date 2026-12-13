#!/usr/bin/env python3
import heapq
import itertools
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 100000
MAX_M = 200000

SAMPLE = """5 5
1 2 3 4 5
1 2
1 3
3 4
3 5
2 3 4
2 4 3
2 4 5
4 5 1
4 5 3
"""


def document(cases):
    lines = []
    for values, edges, queries in cases:
        lines.append(f"{len(values)} {len(queries)}")
        lines.append(" ".join(map(str, values)))
        for u, v in edges:
            lines.append(f"{u} {v}")
        for a, b, c in queries:
            lines.append(f"{a} {b} {c}")
    return "\n".join(lines) + "\n"


def random_tree(generator, n):
    return [(generator.randint(1, v - 1), v) for v in range(2, n + 1)]


def oracle(text):
    tokens = text.split()
    position = 0
    token_count = len(tokens)
    lines = []
    while position < token_count:
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        values = [0] * (n + 1)
        for node in range(1, n + 1):
            values[node] = int(tokens[position])
            position += 1
        adjacency = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            u = int(tokens[position])
            v = int(tokens[position + 1])
            position += 2
            adjacency[u].append(v)
            adjacency[v].append(u)
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        tin = [0] * (n + 1)
        order = []
        stack = [1]
        while stack:
            u = stack.pop()
            tin[u] = len(order)
            order.append(u)
            for v in adjacency[u]:
                if v != parent[u]:
                    parent[v] = u
                    depth[v] = depth[u] + 1
                    stack.append(v)
        subtree = [1] * (n + 1)
        for u in reversed(order[1:]):
            subtree[parent[u]] += subtree[u]
        tout = [0] * (n + 1)
        for u in range(1, n + 1):
            tout[u] = tin[u] + subtree[u] - 1
        levels = max(1, n.bit_length())
        up = [parent]
        for _ in range(1, levels):
            previous = up[-1]
            up.append([previous[previous[u]] for u in range(n + 1)])

        def lca(a, b):
            if depth[a] < depth[b]:
                a, b = b, a
            difference = depth[a] - depth[b]
            step = 0
            while difference:
                if difference & 1:
                    a = up[step][a]
                difference >>= 1
                step += 1
            if a == b:
                return a
            for level in range(levels - 1, -1, -1):
                if up[level][a] != up[level][b]:
                    a = up[level][a]
                    b = up[level][b]
            return parent[a]

        starts = {}
        ends = {}
        for u in order:
            starts.setdefault(values[u], []).append(tin[u])
            ends.setdefault(values[u], []).append(tout[u])
        for key in ends:
            ends[key].sort()
        for _ in range(m):
            a = int(tokens[position])
            b = int(tokens[position + 1])
            c = int(tokens[position + 2])
            position += 3
            range_starts = starts.get(c)
            if range_starts is None:
                lines.append("NotFind")
                continue
            range_ends = ends[c]
            common = lca(a, b)
            above = parent[common]
            count = (bisect_right(range_starts, tin[a]) - bisect_left(range_ends, tin[a])
                     + bisect_right(range_starts, tin[b]) - bisect_left(range_ends, tin[b])
                     - bisect_right(range_starts, tin[common]) + bisect_left(range_ends, tin[common]))
            if above:
                count -= (bisect_right(range_starts, tin[above])
                          - bisect_left(range_ends, tin[above]))
            lines.append("Find" if count > 0 else "NotFind")
        lines.append("")
    return "\n".join(lines) + "\n"


def brute(values, edges, queries):
    n = len(values)
    adjacency = [[] for _ in range(n + 1)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    answers = []
    for a, b, c in queries:
        parent = [0] * (n + 1)
        seen = [False] * (n + 1)
        seen[a] = True
        stack = [a]
        while stack:
            u = stack.pop()
            for v in adjacency[u]:
                if not seen[v]:
                    seen[v] = True
                    parent[v] = u
                    stack.append(v)
        node = b
        found = False
        while True:
            if values[node - 1] == c:
                found = True
                break
            if node == a:
                break
            node = parent[node]
        answers.append("Find" if found else "NotFind")
    return answers


for trial in range(300):
    generator = random.Random(9000 + trial)
    size = generator.randint(1, 7)
    trial_edges = [(generator.randint(1, v - 1), v) for v in range(2, size + 1)]
    trial_values = [generator.randint(0, size + 2) for _ in range(size)]
    trial_queries = [(generator.randint(1, size), generator.randint(1, size),
                      generator.randint(0, size + 2)) for _ in range(8)]
    text = document([(trial_values, trial_edges, trial_queries)])
    expected = brute(trial_values, trial_edges, trial_queries)
    produced = [line for line in oracle(text).splitlines() if line]
    assert produced == expected, (trial_values, trial_edges, trial_queries, produced, expected)

assert oracle(SAMPLE) == "NotFind\nFind\nNotFind\nNotFind\nFind\n\n"

MAX_INPUT = document([(
    [MAX_N] * MAX_N,
    [(MAX_N, node) for node in range(1, MAX_N)],
    [(MAX_N, MAX_N, MAX_N)] * MAX_M,
)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(
    [0, 0],
    [(1, 2)],
    [(1, 2, 1)] * MAX_M,
)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([([0], [], [(1, 1, 0)])]),
    document([([7], [], [(1, 1, 0)])]),
    document([([0], [], [(1, 1, 1)])]),
    document([([2, 2], [(1, 2)], [(1, 2, 2), (2, 2, 2), (1, 1, 1)])]),
    document([([2, 1], [(1, 2)], [(1, 2, 2), (1, 2, 1), (2, 1, 0)])]),
])

boundary_n = 1000
boundary_path = [(node, node + 1) for node in range(1, boundary_n)]
boundary_values = list(range(1, boundary_n + 1))
boundary_queries = [(1, boundary_n, 0), (1, boundary_n, 1), (1, boundary_n, boundary_n),
                    (1, boundary_n, boundary_n - 1), (boundary_n, 1, boundary_n // 2),
                    (boundary_n // 2, boundary_n // 2, boundary_n // 2),
                    (1, 1, 1), (boundary_n, boundary_n, boundary_n)]
suite.add_many("03_boundary", [
    document([(boundary_values, boundary_path, boundary_queries)]),
    document([([0, 0, 0], [(1, 2), (2, 3)], [(1, 3, 0), (1, 3, 3)])]),
    document([([3, 3, 3], [(1, 2), (1, 3)], [(2, 3, 3), (2, 3, 0)])]),
    document([([0], [], [])]),
])

structured_n = 1000
structured_path = [(node, node + 1) for node in range(1, structured_n)]
structured_star = [(1, node) for node in range(2, structured_n + 1)]
suite.add_many("04_structured", [
    document([(list(range(1, structured_n + 1)), structured_path,
               [(1, structured_n, 1), (1, structured_n, structured_n),
                (1, structured_n, structured_n // 2)])]),
    document([(list(range(structured_n, 0, -1)), structured_path,
               [(1, structured_n, 1), (1, structured_n, structured_n),
                (structured_n, 1, structured_n // 2)])]),
    document([([7] * structured_n, structured_star,
               [(2, 3, 7), (2, 3, 8), (1, structured_n, 7)])]),
    document([([node % 2 for node in range(structured_n)], structured_path,
               [(1, structured_n, 0), (1, structured_n, 1), (1, structured_n, 2)])]),
    document([([node % 3 for node in range(structured_n)], structured_star,
               [(2, structured_n, 0), (2, structured_n, 1), (2, structured_n, 2),
                (2, structured_n, 3)])]),
])

adversarial_path = [(node, node + 1) for node in range(1, MAX_N)]
adversarial_values = [node % 5 for node in range(MAX_N)]
adversarial_queries = [(1, MAX_N, 4), (1, MAX_N, 0), (MAX_N // 2, MAX_N, 3),
                       (1, 1, 1), (MAX_N, MAX_N, 2)]
broom_edges = ([(node, node + 1) for node in range(1, 50001)]
               + [(50001, node) for node in range(50002, MAX_N + 1)])
broom_values = [node % 7 for node in range(MAX_N)]
broom_queries = [(1, MAX_N, 6), (1, MAX_N, 0), (50000, 99999, 3)]
suite.add_many("05_adversarial", [
    document([(adversarial_values, adversarial_path, adversarial_queries)]),
    document([(broom_values, broom_edges, broom_queries)]),
    document([([MAX_N // 2] * MAX_N, adversarial_path,
               [(1, MAX_N, MAX_N // 2), (1, MAX_N, 0), (MAX_N, 1, 0)])]),
])

def random_block(generator, count):
    n = generator.randint(1, 60)
    values = [generator.randint(0, n) for _ in range(n)]
    edges = random_tree(generator, n)
    queries = [(generator.randint(1, n), generator.randint(1, n), generator.randint(0, n))
               for _ in range(count)]
    return document([(values, edges, queries)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def all_trees(n):
    if n == 1:
        yield []
        return
    if n == 2:
        yield [(1, 2)]
        return
    for sequence in itertools.product(range(1, n + 1), repeat=n - 2):
        degree = [1] * (n + 1)
        for value in sequence:
            degree[value] += 1
        leaves = [node for node in range(1, n + 1) if degree[node] == 1]
        heapq.heapify(leaves)
        edges = []
        for value in sequence:
            leaf = heapq.heappop(leaves)
            edges.append((leaf, value))
            degree[leaf] -= 1
            degree[value] -= 1
            if degree[value] == 1:
                heapq.heappush(leaves, value)
        first = heapq.heappop(leaves)
        second = heapq.heappop(leaves)
        edges.append((first, second))
        yield edges


def exhaustive_blocks():
    documents = []
    for n in range(1, 5):
        for edges in all_trees(n):
            patterns = [[0] * n, [1] * n]
            if n > 1:
                patterns.append([node % 2 for node in range(1, n + 1)])
            queries = [(a, b, c) for a in range(1, n + 1) for b in range(1, n + 1)
                       for c in range(0, n + 1)]
            for values in patterns:
                documents.append(document([(values, edges, queries)]))
    for index in range(0, len(documents), 10):
        yield f"g{index:03d}", "".join(documents[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_not_find", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "  5   5 \n1 2 3 4 5\n1 2\n1 3\n3 4\n3 5\n2 3 4\n2 4 3\n2 4 5\n4 5 1\n4 5 3\n",
    "5 5\r\n1 2 3 4 5\r\n1 2\r\n1 3\r\n3 4\r\n3 5\r\n2 3 4\r\n2 4 3\r\n2 4 5\r\n4 5 1\r\n4 5 3\r\n",
    document([([1, 2], [(1, 2)], [(1, 2, 1)])]) + "\n\n"
    + document([([1, 2], [(1, 2)], [(2, 1, 2)])]),
    "1\t1\n7\n1 1 0\n",
])

state_a = document([([1, 2, 3], [(1, 2), (2, 3)], [(1, 3, 1), (1, 3, 2), (1, 3, 3)])])
state_b = document([([3, 2, 1], [(1, 2), (2, 3)], [(1, 3, 1), (1, 3, 2), (1, 3, 3)])])
suite.add_many("11_state", [
    state_a + state_a,
    state_a + state_b,
    document([([1], [], [(1, 1, 1)])]) * 3,
])

suite.add_many("12_numeric", [
    document([([MAX_N] * MAX_N, [(1, node) for node in range(2, MAX_N + 1)],
               [(1, MAX_N, MAX_N), (1, MAX_N, 0)])]),
    document([([MAX_N, 0, 1000000000], [(1, 2), (2, 3)],
               [(1, 3, 3), (1, 3, 0)])]),
    document([([MAX_N] * 5, [(1, 2), (2, 3), (3, 4), (4, 5)],
               [(1, 5, 5), (1, 5, 4)])]),
])

long_n = 50000
long_path = [(node, node + 1) for node in range(1, long_n)]
long_values = [node % 100 for node in range(long_n)]
long_queries = ([(1, long_n, c) for c in range(100)]
                + [(long_n // 2, long_n, 50)] * 900)
suite.add("13_long_run", "three_max_cases",
          document([(long_values, long_path, long_queries)] * 3))

extreme_generator = random.Random(20261213)
extreme_values = [extreme_generator.randint(0, MAX_N) for _ in range(MAX_N)]
extreme_edges = random_tree(extreme_generator, MAX_N)
extreme_queries = [(extreme_generator.randint(1, MAX_N), extreme_generator.randint(1, MAX_N),
                    extreme_generator.randint(0, MAX_N)) for _ in range(MAX_M)]
suite.add("14_extreme", "combined_maxima",
          document([(extreme_values, extreme_edges, extreme_queries)]))

suite.add_many("15_envelope", [
    "02 01\n002 008\n01 02\n01 02 2\n",
    "1 1 \n7 \n1 1 0 \n",
])
suite.add("15_envelope", "no_final_newline",
          "5 2\n1 2 3 4 5\n1 2\n2 3\n3 4\n4 5\n1 5 5\n5 1 0", raw=True)

recursion_path = [(node, node + 1) for node in range(1, MAX_N)]
recursion_values = [node % 1000 for node in range(MAX_N)]
suite.add("16_recursion", "deep_chain",
          document([(recursion_values, recursion_path,
                     [(1, MAX_N, 0), (1, MAX_N, 999), (MAX_N, 1, 500),
                      (MAX_N, MAX_N, 999)])]))

memory_star = [(1, node) for node in range(2, MAX_N + 1)]
memory_values = [node % 1000 for node in range(MAX_N)]
suite.add("17_memory", "max_allocation",
          document([(memory_values, memory_star,
                     [(2, MAX_N, 999), (2, MAX_N, 0), (1, 2, 1),
                      (MAX_N, MAX_N, 998)])]))

suite.add("20_heuristic_trap", "subtree_off_path",
          document([([0, 0, 0, 7, 0, 0, 0],
                     [(1, 2), (2, 3), (2, 4), (1, 5), (5, 6), (6, 7)],
                     [(3, 1, 7), (3, 4, 7), (1, 4, 7), (6, 7, 7)])]))

suite.skip("18_precision", "all arithmetic is exact integer counting, no rounding")
suite.skip("19_collision", "no hashing is used; values are compared as plain integers")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
