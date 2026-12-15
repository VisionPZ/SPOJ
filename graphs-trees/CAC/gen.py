#!/usr/bin/env python3
import itertools
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n3 3\n1 2\n2 3\n1 3\n5 5\n1 2\n2 3\n2 4\n3 4\n4 5\n"


def blocks(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for index, (u, v) in enumerate(edges):
        adjacency[u].append((v, index))
        adjacency[v].append((u, index))
    disc = [0] * (n + 1)
    low = [0] * (n + 1)
    stack = []
    found = []
    timer = 0
    components = 0

    def dfs(u, parent_edge):
        nonlocal timer
        timer += 1
        disc[u] = low[u] = timer
        for v, index in adjacency[u]:
            if index == parent_edge:
                continue
            if disc[v] == 0:
                stack.append((u, v, index))
                dfs(v, index)
                low[u] = min(low[u], low[v])
                if low[v] >= disc[u]:
                    vertices = set()
                    edge_count = 0
                    while True:
                        a, b, i = stack.pop()
                        edge_count += 1
                        vertices.add(a)
                        vertices.add(b)
                        if i == index:
                            break
                    found.append((vertices, edge_count))
            elif disc[v] < disc[u]:
                stack.append((u, v, index))
                low[u] = min(low[u], disc[v])

    for start in range(1, n + 1):
        if disc[start] == 0:
            components += 1
            dfs(start, -1)
    return found, components


def is_cactus(n, edges):
    found, components = blocks(n, edges)
    if components != 1:
        return False
    return all(edge_count == 1 or edge_count == len(vertices)
               for vertices, edge_count in found)


def spanning_trees(n, edges):
    found, components = blocks(n, edges)
    if components != 1:
        return 0
    answer = 1
    for vertices, edge_count in found:
        if edge_count == len(vertices):
            answer *= len(vertices)
    return answer


def brute_spanning_trees(n, edges):
    total = 0
    for chosen in itertools.combinations(range(len(edges)), n - 1):
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        ok = True
        for index in chosen:
            u, v = edges[index]
            root_u = find(u)
            root_v = find(v)
            if root_u == root_v:
                ok = False
                break
            parent[root_u] = root_v
        if ok and len({find(v) for v in range(1, n + 1)}) == 1:
            total += 1
    return total


def matrix_tree(n, edges):
    size = n - 1
    if size == 0:
        return 1
    minor = [[Fraction(0) for _ in range(size)] for _ in range(size)]
    degree = [0] * (n + 1)
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
        if u > 1 and v > 1:
            minor[u - 2][v - 2] -= 1
            minor[v - 2][u - 2] -= 1
    for vertex in range(2, n + 1):
        minor[vertex - 2][vertex - 2] += degree[vertex]
    determinant = Fraction(1)
    for column in range(size):
        pivot = next((row for row in range(column, size)
                      if minor[row][column] != 0), None)
        if pivot is None:
            return 0
        if pivot != column:
            minor[column], minor[pivot] = minor[pivot], minor[column]
            determinant = -determinant
        pivot_value = minor[column][column]
        determinant *= pivot_value
        for row in range(column + 1, size):
            if minor[row][column] == 0:
                continue
            factor = minor[row][column] / pivot_value
            for entry in range(column, size):
                minor[row][entry] -= factor * minor[column][entry]
    return int(determinant)


for trial in range(300):
    generator = random.Random(14000 + trial)
    n = generator.randint(3, 8)
    edges = []
    built = 1
    while built < n:
        attach = generator.randint(1, built)
        remaining = n - built
        if remaining >= 2 and generator.random() < 0.65:
            length = generator.randint(3, min(5, remaining + 1))
            previous = attach
            for _ in range(length - 1):
                built += 1
                edges.append((previous, built))
                previous = built
            edges.append((previous, attach))
        else:
            built += 1
            edges.append((attach, built))
    assert is_cactus(n, edges), (n, edges)
    expected = spanning_trees(n, edges)
    assert expected == brute_spanning_trees(n, edges), (n, edges)
    assert expected == matrix_tree(n, edges), (n, edges)

for trial in range(120):
    generator = random.Random(18000 + trial)
    n = generator.randint(3, 7)
    pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    edges = [pair for pair in pairs if generator.random() < 0.4]
    assert matrix_tree(n, edges) == brute_spanning_trees(n, edges), (n, edges)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        n = int(tokens[position])
        e = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(e):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        lines.append(f"Case {case_index}: {spanning_trees(n, edges)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 3\nCase 2: 3\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for n, edges in cases:
        parts.append(f"{n} {len(edges)}\n")
        parts.extend(f"{u} {v}\n" for u, v in edges)
    return "".join(parts)


def hub_cycles(lengths):
    edges = []
    total = 1
    for length in lengths:
        previous = 1
        for _ in range(length - 1):
            total += 1
            edges.append((previous, total))
            previous = total
        edges.append((previous, 1))
    return total, edges


def chain_cycles(lengths):
    edges = []
    total = 1
    attach = 1
    for length in lengths:
        previous = attach
        for _ in range(length - 1):
            total += 1
            edges.append((previous, total))
            previous = total
        edges.append((previous, attach))
        attach = previous
    return total, edges


def path_tree(n):
    return n, [(vertex, vertex + 1) for vertex in range(1, n)]


def star_tree(n):
    return n, [(1, vertex) for vertex in range(2, n + 1)]


def random_cactus(rng, n):
    edges = []
    built = 1
    while built < n:
        attach = rng.randint(1, built)
        remaining = n - built
        if remaining >= 2 and rng.random() < 0.65:
            length = rng.randint(3, min(7, remaining + 1))
            previous = attach
            for _ in range(length - 1):
                built += 1
                edges.append((previous, built))
                previous = built
            edges.append((previous, attach))
        else:
            built += 1
            edges.append((attach, built))
    return n, edges


def shuffled(rng, graph):
    n, edges = graph
    edges = list(edges)
    rng.shuffle(edges)
    return n, edges


assert spanning_trees(*hub_cycles([3] * 40)) == 3 ** 40
assert len(hub_cycles([3] * 40)[1]) == 120
assert hub_cycles([3] * 40)[0] == 81

generator = random.Random(20261214)
MAX_INPUT = document([hub_cycles([3] * 40) for _ in range(2000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([chain_cycles([3] * 40) for _ in range(2000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_INPUT_EXPECTED == MAX_OUTPUT_EXPECTED

suite = Suite("CAC", oracle, ROOT, level=2,
              max_input_bytes=max(len(MAX_INPUT.encode("ascii")),
                                  len(MAX_OUTPUT.encode("ascii"))),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([hub_cycles([3])]),
    document([path_tree(3)]),
    document([hub_cycles([3]), path_tree(3)]),
    document([hub_cycles([4])]),
    document([hub_cycles([3]), path_tree(4)]),
])

suite.add_many("03_boundary", [
    document([path_tree(81)]),
    document([hub_cycles([81])]),
    document([path_tree(4)]),
    document([star_tree(81)]),
    document([star_tree(4)]),
])

rng04 = random.Random(4004)
suite.add_many("04_structured", [
    document([shuffled(rng04, hub_cycles([3] * 10))]),
    document([shuffled(rng04, chain_cycles([4] * 10))]),
    document([star_tree(40)]),
    document([path_tree(40)]),
    document([hub_cycles([3, 4, 5, 6, 7])]),
])

rng05 = random.Random(5005)
suite.add_many("05_adversarial", [
    document([shuffled(rng05, hub_cycles([3] * 40))]),
    document([hub_cycles([3] * 20 + [41])]),
    document([chain_cycles([3] * 39)]),
    document([hub_cycles([4] * 26)]),
    document([chain_cycles([5] * 20)]),
])

suite.random_cases(lambda rng, count: document(
    [random_cactus(rng, rng.randint(3, 81)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in range(3, 6):
        pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
        for mask in range(1 << len(pairs)):
            edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
            if len(edges) >= 2 and is_cactus(n, edges):
                cases.append((n, edges))
    chunks = [cases[index:index + 8] for index in range(0, len(cases), 8)]
    if len(chunks) > 1 and len(chunks[-1]) == 1:
        chunks[-2].extend(chunks.pop())
    for index, chunk in enumerate(chunks):
        yield f"g{index:03d}", document(chunk)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_max_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

base10 = document([hub_cycles([3]), path_tree(5)])
suite.add_many("10_format", [
    " " + base10.replace("\n", " \n"),
    base10.replace("\n", "\r\n"),
    base10.replace(" ", "\t"),
    base10.replace("\n", "\n\n"),
    "2\n03 03\n01 02\n02 03\n03 01\n05 04\n01 02\n02 03\n03 04\n04 05\n",
])

rng11 = random.Random(11011)
triangle = hub_cycles([3])
square = hub_cycles([4])
suite.add_many("11_state", [
    document([triangle, triangle]),
    document([triangle, square]),
    document([square, triangle, square]),
    document([triangle, shuffled(rng11, triangle), triangle]),
])

suite.add_many("12_numeric", [
    document([hub_cycles([3] * 20)]),
    document([hub_cycles([3] * 30)]),
    document([hub_cycles([3] * 40)]),
])

suite.add("13_long_run", "two_hundred_max_trees", document([path_tree(81)] * 200))
suite.add("14_extreme", "combined_maxima",
          document([hub_cycles([3] * 40), chain_cycles([3] * 40)]))

base15 = document([hub_cycles([3]), path_tree(6)])
suite.add_many("15_envelope", [
    " " + base15.replace("\n", " \n"),
    base15.replace("\n", "\r\n"),
    base15.replace(" ", "\t"),
    base15.replace("\n", " \n"),
    base15.replace("\n", "\n\n"),
    "2\n03 03\n01 02\n02 03\n03 01\n06 05\n01 02\n02 03\n03 04\n04 05\n05 06\n",
])
suite.add("15_envelope", "no_final_newline", base15[:-1], raw=True)

suite.add_many("16_recursion", [
    document([chain_cycles([3] * 40)]),
    document([(81, [(v, u) for u, v in reversed(path_tree(81)[1])])]),
])

suite.add_many("17_memory", [
    document([hub_cycles([3] * 40), hub_cycles([3])]),
    document([chain_cycles([4] * 26), path_tree(81)]),
])

suite.add_many("18_precision", [
    document([hub_cycles([3] * 19)]),
    document([hub_cycles([3] * 38)]),
    document([hub_cycles([3] * 39)]),
    document([chain_cycles([4] * 26)]),
])

suite.add_many("20_heuristic_trap", [
    document([hub_cycles([3, 3])]),
    document([hub_cycles([4, 4])]),
    document([hub_cycles([3, 4])]),
    document([hub_cycles([3, 3, 3])]),
    document([hub_cycles([5, 5])]),
])

suite.skip("19_collision", "the solution uses no hash table or keyed container; adjacency is indexed by vertex number")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
