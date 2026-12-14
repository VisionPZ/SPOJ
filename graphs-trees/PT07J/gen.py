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

SAMPLE = """5
1 3 5 2 7
1 2
2 3
1 4
3 5
4
2 3
4 1
3 2
3 2
"""


def document(n, labels, edges, queries):
    text = f"{n}\n" + " ".join(map(str, labels)) + "\n"
    text += "".join(f"{u} {v}\n" for u, v in edges)
    text += f"{len(queries)}\n"
    text += "".join(f"{x} {k}\n" for x, k in queries)
    return text


def parse(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    labels = [int(tokens[position + offset]) for offset in range(n)]
    position += n
    adjacency = [[] for _ in range(n + 1)]
    edges = []
    for _ in range(n - 1):
        u = int(tokens[position])
        v = int(tokens[position + 1])
        position += 2
        adjacency[u].append(v)
        adjacency[v].append(u)
        edges.append((u, v))
    m = int(tokens[position])
    position += 1
    queries = []
    for _ in range(m):
        x = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        queries.append((x, k))
    return n, labels, edges, adjacency, queries


def subtree_sizes(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    parent = [0] * (n + 1)
    order = [1]
    for u in order:
        for v in adjacency[u]:
            if v != parent[u]:
                parent[v] = u
                order.append(v)
    sizes = [1] * (n + 1)
    for u in reversed(order[1:]):
        sizes[parent[u]] += sizes[u]
    return sizes


def build_wavelet(values):
    levels = []
    current = values
    bits = max(1, (len(values) - 1).bit_length())
    for bit in range(bits - 1, -1, -1):
        prefix = [0] * (len(current) + 1)
        zeros = []
        ones = []
        for index, value in enumerate(current):
            if (value >> bit) & 1:
                prefix[index + 1] = prefix[index] + 1
                ones.append(value)
            else:
                prefix[index + 1] = prefix[index]
                zeros.append(value)
        levels.append((bit, prefix, len(zeros)))
        current = zeros + ones
    return levels


def kth_smallest(levels, left, right, k):
    result = 0
    for bit, prefix, zeroCount in levels:
        onesLeft = prefix[left]
        onesRight = prefix[right]
        zerosLeft = left - onesLeft
        zerosRight = right - onesRight
        if k <= zerosRight - zerosLeft:
            left = zerosLeft
            right = zerosRight
        else:
            k -= zerosRight - zerosLeft
            result |= 1 << bit
            left = zeroCount + onesLeft
            right = zeroCount + onesRight
    return result


def oracle(text):
    n, labels, _, adjacency, queries = parse(text)
    tin = [0] * (n + 1)
    tout = [0] * (n + 1)
    order = [1]
    parent = [0] * (n + 1)
    stack = [[1, 0]]
    while stack:
        u, index = stack[-1]
        if index < len(adjacency[u]):
            v = adjacency[u][index]
            stack[-1][1] += 1
            if v == parent[u]:
                continue
            parent[v] = u
            tin[v] = len(order)
            order.append(v)
            stack.append([v, 0])
        else:
            tout[u] = len(order)
            stack.pop()
    ranked = sorted(range(1, n + 1), key=lambda node: labels[node - 1])
    rankOf = [0] * (n + 1)
    nodeOfRank = [0] * n
    for rank, node in enumerate(ranked):
        rankOf[node] = rank
        nodeOfRank[rank] = node
    levels = build_wavelet([rankOf[node] for node in order])
    lines = []
    for x, k in queries:
        rank = kth_smallest(levels, tin[x], tout[x], k)
        lines.append(str(nodeOfRank[rank]))
    return "\n".join(lines) + "\n"


def brute(text):
    n, labels, _, adjacency, queries = parse(text)
    parent = [0] * (n + 1)
    order = [1]
    for u in order:
        for v in adjacency[u]:
            if v != parent[u]:
                parent[v] = u
                order.append(v)
    children = [[] for _ in range(n + 1)]
    for node in order[1:]:
        children[parent[node]].append(node)
    subtree = [[] for _ in range(n + 1)]
    for node in reversed(order):
        members = [node]
        for child in children[node]:
            members += subtree[child]
        subtree[node] = members
    lines = []
    for x, k in queries:
        members = sorted(subtree[x], key=lambda node: labels[node - 1])
        lines.append(str(members[k - 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5\n4\n5\n5\n"

for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 7)
    edges = [(generator.randint(1, node - 1), node) for node in range(2, count + 1)]
    labels = generator.sample(range(0, 1000), count)
    sizes = subtree_sizes(count, edges)
    queries = []
    for _ in range(generator.randint(1, 8)):
        x = generator.randint(1, count)
        queries.append((x, generator.randint(1, sizes[x])))
    text = document(count, labels, edges, queries)
    assert oracle(text) == brute(text), text


def random_tree(rng, n):
    edges = []
    for node in range(2, n + 1):
        edges.append((rng.randint(1, node - 1), node))
    rng.shuffle(edges)
    flipped = []
    for u, v in edges:
        flipped.append((v, u) if rng.random() < 0.5 else (u, v))
    return flipped


def chain(n):
    return [(i, i + 1) for i in range(1, n)]


def star(n):
    return [(1, i) for i in range(2, n + 1)]


def binary_tree(n):
    return [(i // 2, i) for i in range(2, n + 1)]


def caterpillar(n):
    spine = max(1, n // 2)
    edges = [(i, i + 1) for i in range(1, spine)]
    for node in range(spine + 1, n + 1):
        edges.append((1, node))
    return edges


def random_queries(rng, n, edges, count):
    sizes = subtree_sizes(n, edges)
    queries = []
    for _ in range(count):
        x = rng.randint(1, n)
        queries.append((x, rng.randint(1, sizes[x])))
    return queries


def shuffled_labels(rng, n, top=1000000000):
    return rng.sample(range(0, top + 1), n)


generator = random.Random(20261214)
MAX_N = 100000
MAX_M = 10000

maxLabels = [1000000000 - i for i in range(MAX_N)]
maxEdges = chain(MAX_N)
maxQueries = []
for _ in range(MAX_M):
    x = generator.randint(1, MAX_N)
    maxQueries.append((x, generator.randint(1, MAX_N - x + 1)))
MAX_INPUT = document(MAX_N, maxLabels, maxEdges, maxQueries)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

outLabels = list(range(1, MAX_N + 1))
outEdges = chain(MAX_N)
outQueries = [(1, MAX_N)] * MAX_M
MAX_OUTPUT = document(MAX_N, outLabels, outEdges, outQueries)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PT07J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [0], [], [(1, 1)]),
    document(1, [1000000000], [], [(1, 1)]),
    document(2, [5, 3], [(1, 2)], [(1, 1), (1, 2), (2, 1)]),
    document(2, [3, 5], [(2, 1)], [(1, 2), (2, 1)]),
])
suite.add_many("03_boundary", [
    document(3, [0, 1000000000, 1], [(1, 2), (2, 3)],
             [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (3, 1)]),
    document(5, [9, 8, 7, 6, 5], star(5),
             [(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (5, 1)]),
    document(2, [0, 1000000000], [(2, 1)], [(1, 2), (2, 1)]),
])
structuredBase = random.Random(77)
suite.add_many("04_structured", [
    document(1000, list(range(1, 1001)), chain(1000),
             [(1, 1), (1, 1000), (500, 1), (500, 501), (1000, 1)]),
    document(1000, list(range(1000, 0, -1)), chain(1000),
             [(1, 1), (1, 1000), (250, 1), (250, 750)]),
    document(1000, [1000000000 - i for i in range(1000)], star(1000),
             [(1, 1), (1, 1000), (2, 1), (777, 1)]),
    document(1000, structuredBase.sample(range(0, 1000001), 1000), binary_tree(1000),
             random_queries(structuredBase, 1000, binary_tree(1000), 20)),
])
suite.add_many("05_adversarial", [
    document(30000, list(range(30000)), chain(30000),
             [(1, 30000), (1, 1), (15000, 15001), (29999, 2)]),
    document(30000, shuffled_labels(random.Random(5), 30000), star(30000),
             [(1, 1), (1, 30000), (1, 15000), (30000, 1)]),
    document(20000, shuffled_labels(random.Random(6), 20000), caterpillar(20000),
             [(1, 1), (2, 2), (3, 3), (10000, 1)]),
])


def random_block(rng, count):
    n = rng.randint(1, 120)
    edges = random_tree(rng, n)
    labels = rng.sample(range(0, 1000000001), n)
    queries = random_queries(rng, n, edges, rng.randint(1, 150))
    return document(n, labels, edges, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "g000", document(1, [5], [], [(1, 1)])
    yield "g001", document(2, [1, 2], [(1, 2)], [(1, 1), (1, 2), (2, 1)])
    yield "g002", document(2, [2, 1], [(2, 1)], [(1, 1), (1, 2), (2, 1)])
    chain3 = [(1, 2), (2, 3)]
    sizes3 = subtree_sizes(3, chain3)
    all3 = [(x, k) for x in range(1, 4) for k in range(1, sizes3[x] + 1)]
    for index, permutation in enumerate(itertools.permutations([3, 1, 2])):
        yield f"g1{index:02d}", document(3, list(permutation), chain3, all3)
    edges4 = [(1, 2), (1, 3), (3, 4)]
    sizes4 = subtree_sizes(4, edges4)
    all4 = [(x, k) for x in range(1, 5) for k in range(1, sizes4[x] + 1)]
    yield "g200", document(4, [4, 1, 3, 2], edges4, all4)
    yield "g201", document(4, [2, 4, 1, 3], [(1, 2), (2, 3), (3, 4)], all4)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "chain_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  5 \n 1 3 5 2 7 \n 1 2 \n 2 3 \n 1 4 \n 3 5 \n 4 \n 2 3 \n 4 1 \n 3 2 \n 3 2 \n",
    SAMPLE.replace("\n", "\r\n"),
    document(3, [4, 2, 9], [(1, 2), (2, 3)], [(1, 1)]) + "\n\n",
])
suite.add_many("11_state", [
    document(4, [4, 3, 2, 1], [(1, 2), (2, 3), (3, 4)],
             [(2, 1), (2, 1), (2, 2), (1, 4), (4, 1), (2, 1)]),
    document(4, [4, 3, 2, 1], [(1, 2), (2, 3), (3, 4)],
             [(1, 4), (4, 1), (2, 2), (2, 1), (2, 1)]),
])
suite.add("12_numeric", "extreme_labels",
          document(50000, [0] + [1000000000 - i for i in range(49999)], chain(50000),
                   [(1, 1), (1, 50000), (1, 25000), (50000, 1)]))
suite.add("13_long_run", "full_chain",
          document(MAX_N, shuffled_labels(random.Random(13), MAX_N), chain(MAX_N),
                   [(1, 1), (1, MAX_N), (MAX_N, 1)]))
suite.add("14_extreme", "balanced_max",
          document(MAX_N, [1000000000 - i for i in range(MAX_N)], binary_tree(MAX_N),
                   random_queries(random.Random(14), MAX_N, binary_tree(MAX_N), MAX_M)))
suite.add("15_envelope", "no_final_newline",
          document(3, [8, 1, 5], [(1, 2), (1, 3)], [(1, 2)]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs",
          "3\n8\t1\t5\n1\t2\n1\t3\n1\n1\t2\n")
suite.add("16_recursion", "deep_queries",
          document(MAX_N, shuffled_labels(random.Random(16), MAX_N), chain(MAX_N),
                   [(MAX_N - offset, 1) for offset in range(MAX_M)]))
suite.add("17_memory", "star_wide",
          document(MAX_N, shuffled_labels(random.Random(17), MAX_N), star(MAX_N),
                   random_queries(random.Random(170), MAX_N, star(MAX_N), MAX_M)))
suite.add("18_precision", "near_bound",
          document(1000, [1000000000, 999999999, 0, 1] +
                   [500000000 + i for i in range(996)],
                   binary_tree(1000),
                   [(1, 1), (1, 1000), (2, 1), (2, 500), (1, 500)]))
suite.add("19_collision", "clustered_labels",
          document(1000, [999999000 + i for i in range(1000)], random_tree(random.Random(19), 1000),
                   random_queries(random.Random(190), 1000,
                                  random_tree(random.Random(19), 1000), 500)))
suite.add("20_heuristic_trap", "not_children_only",
          document(8, [10, 1, 9, 2, 8, 7, 6, 5],
                   [(1, 2), (2, 3), (3, 4), (1, 5), (5, 6), (6, 7), (5, 8)],
                   [(2, 3), (2, 2), (2, 1), (5, 2), (5, 4), (1, 8), (1, 1)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
