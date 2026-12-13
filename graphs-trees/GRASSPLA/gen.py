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

SAMPLE = """4 6
1 4
2 4
3 4
P 2 3
P 1 3
Q 3 4
P 1 4
Q 2 4
Q 1 4
"""


def document(n, edges, ops):
    parts = [f"{n} {len(ops)}\n"]
    parts.extend(f"{a} {b}\n" for a, b in edges)
    parts.extend(f"{op} {a} {b}\n" for op, a, b in ops)
    return "".join(parts)


def path_tree(n):
    return [(v - 1, v) for v in range(2, n + 1)]


def star_tree(n):
    return [(1, v) for v in range(2, n + 1)]


def random_tree(rng, n):
    return [(rng.randint(1, v - 1), v) for v in range(2, n + 1)]


def solve_document(text):
    tokens = text.split()
    pos = 0
    answers = []
    while pos + 1 < len(tokens):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        if n < 2:
            break
        adjacency = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            pos += 2
            adjacency[a].append(b)
            adjacency[b].append(a)
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        tin = [0] * (n + 1)
        tout = [0] * (n + 1)
        timer = 0
        stack = [(1, 0)]
        while stack:
            node, state = stack.pop()
            if state == 0:
                timer += 1
                tin[node] = timer
                stack.append((node, 1))
                for neighbor in adjacency[node]:
                    if neighbor != parent[node]:
                        parent[neighbor] = node
                        depth[neighbor] = depth[node] + 1
                        stack.append((neighbor, 0))
            else:
                tout[node] = timer
        levels = 1
        while (1 << levels) <= n:
            levels += 1
        jump = [parent]
        for _ in range(1, levels):
            previous = jump[-1]
            jump.append([previous[previous[v]] for v in range(n + 1)])
        tree = [0] * (n + 1)

        def add(index, delta):
            while index <= n:
                tree[index] += delta
                index += index & -index

        def prefix(index):
            total = 0
            while index > 0:
                total += tree[index]
                index -= index & -index
            return total

        for _ in range(m):
            operation = tokens[pos]
            a = int(tokens[pos + 1])
            b = int(tokens[pos + 2])
            pos += 3
            if operation == "P":
                x = a
                y = b
                if depth[x] < depth[y]:
                    x, y = y, x
                difference = depth[x] - depth[y]
                bit = 0
                while difference:
                    if difference & 1:
                        x = jump[bit][x]
                    difference >>= 1
                    bit += 1
                if x != y:
                    for k in range(levels - 1, -1, -1):
                        if jump[k][x] != jump[k][y]:
                            x = jump[k][x]
                            y = jump[k][y]
                    x = parent[x]
                add(tin[a], 1)
                add(tin[b], 1)
                add(tin[x], -2)
            else:
                child = a if depth[a] >= depth[b] else b
                answers.append(str(prefix(tout[child]) - prefix(tin[child] - 1)))
    return "\n".join(answers) + ("\n" if answers else "")


def brute_document(text):
    tokens = text.split()
    pos = 0
    answers = []
    while pos + 1 < len(tokens):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        adjacency = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            pos += 2
            adjacency[a].append(b)
            adjacency[b].append(a)
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        parent[1] = -1
        stack = [1]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if neighbor != parent[node]:
                    parent[neighbor] = node
                    depth[neighbor] = depth[node] + 1
                    stack.append(neighbor)
        cover = [0] * (n + 1)
        for _ in range(m):
            operation = tokens[pos]
            a = int(tokens[pos + 1])
            b = int(tokens[pos + 2])
            pos += 3
            if operation == "P":
                x = a
                y = b
                while depth[x] > depth[y]:
                    cover[x] += 1
                    x = parent[x]
                while depth[y] > depth[x]:
                    cover[y] += 1
                    y = parent[y]
                while x != y:
                    cover[x] += 1
                    cover[y] += 1
                    x = parent[x]
                    y = parent[y]
            else:
                child = a if depth[a] >= depth[b] else b
                answers.append(str(cover[child]))
    return "\n".join(answers) + ("\n" if answers else "")


for trial in range(300):
    generator = random.Random(9000 + trial)
    node_count = generator.randint(2, 9)
    tree_edges = random_tree(generator, node_count)
    operations = []
    for _ in range(generator.randint(1, 30)):
        if generator.random() < 0.5:
            operations.append(("P", generator.randint(1, node_count),
                               generator.randint(1, node_count)))
        else:
            a, b = tree_edges[generator.randrange(len(tree_edges))]
            if generator.random() < 0.5:
                a, b = b, a
            operations.append(("Q", a, b))
    block = document(node_count, tree_edges, operations)
    assert solve_document(block) == brute_document(block), block

assert solve_document(SAMPLE) == "2\n1\n2\n"

MAX_N = 100000
MAX_M = 100000
generator = random.Random(20261213)
max_edges = random_tree(generator, MAX_N)
max_ops = []
for index in range(MAX_M):
    if index % 2 == 0:
        max_ops.append(("P", generator.randint(1, MAX_N),
                        generator.randint(1, MAX_N)))
    else:
        a, b = max_edges[generator.randrange(len(max_edges))]
        if generator.random() < 0.5:
            a, b = b, a
        max_ops.append(("Q", a, b))
MAX_INPUT = document(MAX_N, max_edges, max_ops)
MAX_INPUT_EXPECTED = solve_document(MAX_INPUT)
MAX_OUTPUT = document(MAX_N, path_tree(MAX_N),
                      [("P", 1, 2)] * 9999 + [("Q", 1, 2)] * 90001)
MAX_OUTPUT_EXPECTED = solve_document(MAX_OUTPUT)

suite = Suite("GRASSPLA", solve_document, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [(1, 2)], [("P", 1, 2)]),
    document(2, [(1, 2)], [("P", 1, 2), ("P", 1, 2), ("Q", 1, 2)]),
    document(3, [(1, 2), (2, 3)], [("Q", 1, 2), ("Q", 2, 3)]),
    document(3, [(1, 2), (2, 3)], [("P", 1, 3), ("Q", 1, 2)]),
])
suite.add_many("03_boundary", [
    document(2, [(1, 2)], [("Q", 1, 2)]),
    document(100000, path_tree(100000), [("Q", 99999, 100000)]),
    document(100000, path_tree(100000), [("P", 1, 100000)]),
])
suite.add_many("04_structured", [
    document(1000, path_tree(1000),
             [("P", 1, 1000), ("Q", 500, 501), ("P", 500, 501), ("Q", 1, 2)]),
    document(1000, star_tree(1000),
             [("P", 2, 3), ("Q", 1, 2), ("P", 999, 1000), ("Q", 1, 1000)]),
    document(1000, [(v, v - 1) for v in range(1000, 1, -1)],
             [("P", 1000, 1), ("Q", 2, 1), ("Q", 999, 1000)]),
])
suite.add_many("05_adversarial", [
    document(5000, path_tree(5000),
             [("P", 1, 5000), ("Q", 2500, 2501), ("P", 2500, 2501),
              ("Q", 1, 2), ("Q", 4999, 5000)]),
    document(5000, star_tree(5000),
             [("P", 2, 3)] * 500 + [("Q", 1, 2)] * 500 + [("Q", 2, 3)] * 500),
    document(4096, [(v // 2, v) for v in range(2, 4097)],
             [("P", 1, 4096), ("Q", 1024, 2048), ("P", 2048, 4096),
              ("Q", 2048, 4096)]),
])


def random_block(rng, count):
    node_count = rng.randint(2, 40)
    tree_edges = random_tree(rng, node_count)
    operations = []
    for _ in range(rng.randint(1, count)):
        if rng.random() < 0.5:
            operations.append(("P", rng.randint(1, node_count),
                               rng.randint(1, node_count)))
        else:
            a, b = tree_edges[rng.randrange(len(tree_edges))]
            if rng.random() < 0.5:
                a, b = b, a
            operations.append(("Q", a, b))
    return document(node_count, tree_edges, operations)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    pool_two = [("P", 1, 1), ("P", 1, 2), ("P", 2, 2), ("Q", 1, 2)]
    for first in pool_two:
        for second in pool_two:
            cases.append(document(2, [(1, 2)], [first, second]))
    pool_three = [("P", 1, 1), ("P", 1, 2), ("P", 1, 3), ("P", 2, 3),
                  ("Q", 1, 2), ("Q", 2, 3)]
    for operation in pool_three:
        cases.append(document(3, [(1, 2), (2, 3)], [operation]))
    for index, case in enumerate(cases):
        yield f"e{index:03d}", case


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "query_flood", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "4  6\n1   4\n2 4\n3 4\n\nP 2 3\nP 1 3\nQ 3 4\nP 1 4\nQ 2 4\nQ 1 4\n",
    " 4 6 \r\n1 4\r\n2 4\r\n3 4\r\nP 2 3\r\nP 1 3\r\nQ 3 4\r\nP 1 4\r\nQ 2 4\r\nQ 1 4\r\n",
    "4 6\n1\t4\n2 4\n3 4\nP 2 3\nP 1 3\nQ 3 4\nP 1 4\nQ 2 4\nQ 1 4\n",
])
suite.add_many("11_state", [
    document(4, [(1, 2), (2, 3), (3, 4)], [("P", 1, 2), ("Q", 1, 2)] * 5),
    document(4, [(1, 2), (2, 3), (3, 4)],
             [("P", 1, 4), ("P", 1, 4), ("Q", 3, 4), ("Q", 3, 4)]),
])
suite.add("12_numeric", "count_ceiling",
          document(2, [(1, 2)], [("P", 1, 2)] * 99999 + [("Q", 1, 2)]))
suite.add("13_long_run", "path_runs",
          document(100000, path_tree(100000),
                   [("P", 1, 100000)] * 1000 +
                   [("Q", (index % 99999) + 1, (index % 99999) + 2)
                    for index in range(1000)]))
suite.add("14_extreme", "path_mixed",
          document(100000, path_tree(100000),
                   [("P", generator.randint(1, 100000),
                     generator.randint(1, 100000)) if index % 2 == 0
                    else ("Q", generator.randint(1, 99999),
                          generator.randint(1, 99999) + 1)
                    for index in range(100000)]))
suite.add("15_envelope", "no_final_newline",
          "4 6\n1 4\n2 4\n3 4\nP 2 3\nP 1 3\nQ 3 4\nP 1 4\nQ 2 4\nQ 1 4", raw=True)
suite.add("15_envelope", "tabs",
          "4\t6\n1\t4\n2\t4\n3\t4\nP\t2\t3\nP\t1\t3\nQ\t3\t4\nP\t1\t4\nQ\t2\t4\nQ\t1\t4\n")
suite.add("15_envelope", "leading_zeros",
          "04 06\n01 04\n02 04\n03 04\nP 02 03\nP 01 03\nQ 03 04\nP 01 04\nQ 02 04\nQ 01 04\n")
suite.add("16_recursion", "deep_chain",
          document(100000, path_tree(100000),
                   [("P", 1, 100000), ("Q", 1, 2), ("Q", 99999, 100000),
                    ("P", 50000, 50001), ("Q", 50000, 50001)]))
suite.add("17_memory", "wide_star",
          document(100000, star_tree(100000),
                   [("P", 2, 3), ("Q", 1, 2), ("P", 99999, 100000),
                    ("Q", 1, 100000)]))
suite.add("18_precision", "counter_ceiling",
          document(3, [(1, 2), (2, 3)],
                   [("P", 1, 3)] * 99998 + [("Q", 1, 2), ("Q", 2, 3)]))
suite.skip("19_collision",
           "no hashing or keyed table exists: the Fenwick tree is indexed by Euler positions")
suite.skip("20_heuristic_trap",
           "the algorithm is exact, LCA plus subtree sums, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
