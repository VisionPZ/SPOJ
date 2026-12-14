#!/usr/bin/env python3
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

SAMPLE = "3\n0 1\n1 2\n7\n1 0 11\n2 0 1\n2 0 2\n1 2 12\n1 1 11\n2 0 1\n2 0 2\n"


def parse(text):
    tokens = list(map(int, text.split()))
    position = 0
    n = tokens[position]
    position += 1
    edges = []
    for _ in range(n - 1):
        edges.append((tokens[position], tokens[position + 1]))
        position += 2
    q = tokens[position]
    position += 1
    ops = []
    for _ in range(q):
        ops.append((tokens[position], tokens[position + 1], tokens[position + 2]))
        position += 3
    return n, edges, ops


def document(n, edges, ops):
    parts = [str(n)]
    parts.extend(f"{u} {v}" for u, v in edges)
    parts.append(str(len(ops)))
    parts.extend(f"{x} {a} {b}" for x, a, b in ops)
    return "\n".join(parts) + "\n"


def brute(n, edges, ops):
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    parent = [-1] * n
    depth = [0] * n
    order = [0]
    for u in order:
        for v in adjacency[u]:
            if v != parent[u]:
                parent[v] = u
                depth[v] = depth[u] + 1
                order.append(v)
    color = [0] * n
    answers = []
    for x, a, b in ops:
        if x == 1:
            color[a] = b
            continue
        path = []
        u, v = a, b
        while depth[u] > depth[v]:
            path.append(u)
            u = parent[u]
        while depth[v] > depth[u]:
            path.append(v)
            v = parent[v]
        while u != v:
            path.append(u)
            path.append(v)
            u = parent[u]
            v = parent[v]
        path.append(u)
        first = color[path[0]]
        mono = first != 0 and all(color[node] == first for node in path)
        answers.append("YES" if mono else "NO")
    return answers


def fast(n, edges, ops):
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    dsu = list(range(n))
    color = [0] * n

    def find(node):
        while dsu[node] != node:
            dsu[node] = dsu[dsu[node]]
            node = dsu[node]
        return node

    answers = []
    for x, a, b in ops:
        if x == 1:
            color[a] = b
            for v in adjacency[a]:
                if color[v] == b:
                    root_a = find(a)
                    root_v = find(v)
                    if root_a != root_v:
                        dsu[root_a] = root_v
        elif a == b:
            answers.append("YES" if color[a] != 0 else "NO")
        elif color[a] != 0 and find(a) == find(b):
            answers.append("YES")
        else:
            answers.append("NO")
    return answers


def oracle(text):
    n, edges, ops = parse(text)
    answers = fast(n, edges, ops)
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


for trial in range(400):
    generator = random.Random(7300 + trial)
    n = generator.randint(1, 8)
    edges = [(generator.randrange(i), i) for i in range(1, n)]
    colored = set()
    ops = []
    for _ in range(generator.randint(1, 30)):
        free = [node for node in range(n) if node not in colored]
        if free and generator.random() < 0.5:
            node = generator.choice(free)
            colored.add(node)
            ops.append((1, node, generator.randint(1, 4)))
        else:
            ops.append((2, generator.randrange(n), generator.randrange(n)))
    assert fast(n, edges, ops) == brute(n, edges, ops), (n, edges, ops)

assert oracle(SAMPLE) == "NO\nNO\nYES\nNO\n"


def chain(n):
    return [(index, index + 1) for index in range(n - 1)]


def star(n):
    return [(0, index) for index in range(1, n)]


def binary(n):
    return [((index - 1) // 2, index) for index in range(1, n)]


def caterpillar(n):
    spine = max(1, n // 2)
    edges = [(index, index + 1) for index in range(spine - 1)]
    for index in range(spine, n):
        edges.append((index - spine, index))
    return edges


def random_tree(generator, n):
    return [(generator.randrange(i), i) for i in range(1, n)]


def random_ops(generator, n, q, color_chance=0.4, palette=6):
    nodes = list(range(n))
    generator.shuffle(nodes)
    colored = 0
    ops = []
    for _ in range(q):
        if colored < n and generator.random() < color_chance:
            ops.append((1, nodes[colored], generator.randint(1, palette)))
            colored += 1
        else:
            ops.append((2, generator.randrange(n), generator.randrange(n)))
    return ops


generator = random.Random(20261214)
MAX_N = 100000
MAX_Q = 200000
max_ops = [(2, generator.randrange(MAX_N), generator.randrange(MAX_N)) for _ in range(MAX_Q)]
MAX_INPUT = document(MAX_N, chain(MAX_N), max_ops)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1, [], [(1, 0, 7)] + [(2, 0, 0)] * (MAX_Q - 1))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BTCODE_G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [], [(2, 0, 0)]),
    document(1, [], [(1, 0, 5), (2, 0, 0)]),
    document(2, [(0, 1)], [(2, 0, 1), (1, 1, 3), (2, 0, 1), (2, 0, 0)]),
    document(2, [(0, 1)], [(1, 0, 1), (1, 1, 2), (2, 0, 1), (2, 1, 1)]),
])
suite.add_many("03_boundary", [
    document(MAX_N, chain(MAX_N),
             [(2, 0, MAX_N - 1), (1, 0, 1), (1, MAX_N - 1, 1),
              (2, 0, MAX_N - 1), (2, MAX_N - 1, 0), (1, 50000, 30),
              (2, 0, MAX_N - 1)]),
    document(1, [], [(1, 0, 30), (2, 0, 0), (2, 0, 0)]),
    document(2, [(0, 1)], [(1, 0, 1), (1, 1, 30), (2, 0, 1), (2, 1, 0)]),
])
suite.add_many("04_structured", [
    document(1000, chain(1000),
             [(1, index, 7) for index in range(1000)] +
             [(2, 0, 999), (2, 500, 500), (2, 999, 0)]),
    document(1000, star(1000),
             [(1, 0, 3)] + [(1, index, 3) for index in range(1, 1000)] +
             [(2, index, 1000 - index) for index in range(1, 1000)]),
    document(1000, binary(1000),
             [(1, index, index % 5 + 1) for index in range(1000)] +
             [(2, index, 999 - index) for index in range(0, 1000, 7)]),
])
suite.add_many("05_adversarial", [
    document(20000, chain(20000),
             [(1, index, index % 2 + 1) for index in range(20000)] +
             [(2, 0, 19999), (2, 0, 1), (2, 9999, 10000)]),
    document(20000, caterpillar(20000),
             [(1, index, index % 3 + 1) for index in range(20000)] +
             [(2, index, 19999 - index) for index in range(0, 20000, 13)]),
    document(20000, star(20000),
             [(1, index, 30) for index in range(1, 20000)] +
             [(1, 0, 1)] + [(2, index, 1) for index in range(2, 20000, 11)]),
])

def random_block(rng, count):
    n = rng.randint(1, 60)
    return document(n, random_tree(rng, n), random_ops(rng, n, rng.randint(1, 80)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for n in range(1, 5):
        trees = [[]]
        if n > 1:
            trees = [[(parent, node) for node, parent in enumerate(parents, start=1)]
                     for parents in itertools.product(*[range(i) for i in range(1, n)])]
        for edges in trees:
            if n == 1:
                sequences = [[(2, 0, 0), (2, 0, 0)], [(1, 0, 9), (2, 0, 0)]]
            else:
                sequences = [
                    [(2, 0, n - 1)],
                    [(1, 0, 1), (2, 0, n - 1), (2, 0, 0)],
                    [(1, 0, 2), (2, 0, n - 1), (1, n - 1, 2), (2, 0, n - 1)],
                    [(2, n - 1, 0), (1, n - 1, 3), (2, n - 1, 0), (2, 0, 0)],
                ]
            for ops in sequences:
                yield f"g{index:03d}", document(n, edges, ops)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "chain_full_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_node_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 0  1 \n 1  2 \n 4 \n 1  0  11 \n 2  0  2 \n 1  1  11 \n 2  0  1 \n",
    "3\r\n0 1\r\n1 2\r\n4\r\n1 0 11\r\n2 0 2\r\n1 1 11\r\n2 0 1\r\n",
    "3\n0\t1\n1\t2\n4\n1\t0\t11\n2\t0\t2\n1\t1\t11\n2\t0\t1\n",
])
suite.add_many("11_state", [
    document(4, chain(4),
             [(1, 1, 5), (2, 0, 3), (1, 2, 5), (2, 0, 3), (1, 0, 5), (2, 0, 3),
              (1, 3, 5), (2, 0, 3)]),
    document(4, chain(4),
             [(2, 0, 3), (1, 3, 9), (2, 0, 3), (1, 0, 9), (2, 0, 3), (2, 0, 0)]),
])
suite.add("12_numeric", "extreme_colors", document(
    5, chain(5),
    [(1, 2, 30), (2, 0, 4), (1, 0, 1), (1, 4, 30), (2, 0, 4), (2, 2, 2)]))
suite.add("13_long_run", "half_colors_half_queries", document(
    MAX_N, chain(MAX_N),
    [(1, node, 30) for node in generator.sample(range(MAX_N), MAX_N)] +
    [(2, generator.randrange(1000), generator.randrange(1000)) for _ in range(MAX_N - 1000)] +
    [(2, 0, MAX_N - 1) for _ in range(1000)]))

star_ops = [(1, 0, 30)]
for leaf in range(1, MAX_N):
    star_ops.append((1, leaf, 30))
    star_ops.append((2, leaf, generator.randrange(MAX_N)))
star_ops.append((2, 0, MAX_N - 1))
suite.add("14_extreme", "star_all_max", document(MAX_N, star(MAX_N), star_ops[:MAX_Q]))
suite.add("15_envelope", "no_final_newline",
          "3\n0 1\n1 2\n3\n1 0 4\n2 0 2\n2 0 0", raw=True)
suite.add("15_envelope", "tabs_and_crlf",
          "3\r\n0\t1\r\n1\t2\r\n5\r\n1\t0\t4\r\n2\t0\t2\r\n1\t2\t4\r\n2\t0\t2\r\n2\t1\t1\r\n")
suite.add("16_recursion", "deep_chain_ends", document(
    MAX_N, chain(MAX_N),
    [(2, 0, MAX_N - 1), (1, 50000, 1), (2, 0, MAX_N - 1), (2, 50000, 50000),
     (1, MAX_N - 1, 1), (2, 0, MAX_N - 1)]))
suite.add("17_memory", "star_full_queries", document(
    MAX_N, star(MAX_N),
    [(2, generator.randrange(MAX_N), generator.randrange(MAX_N)) for _ in range(MAX_Q)]))
suite.add("18_precision", "long_arithmetic_chain", document(
    300, chain(300),
    [(1, index, index % 30 + 1) for index in range(300)] +
    [(2, 0, 299), (2, 150, 150), (1, 150, 7), (2, 0, 299)]))
suite.add("19_collision", "clustered_keys", document(
    64, star(64),
    [(1, 0, 5)] +
    [(1, index, 5) for index in range(1, 33)] +
    [(2, index, 64 - index) for index in range(1, 33)] * 2 +
    [(2, 0, 0)] * 20))
suite.add("20_heuristic_trap", "endpoints_equal_middle_differs", document(
    5, chain(5),
    [(1, 0, 5), (1, 4, 5), (2, 0, 4), (1, 2, 7), (2, 0, 4), (2, 2, 2)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
