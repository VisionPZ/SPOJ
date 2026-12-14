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

SAMPLE = "1\n1\n1 2\n1 4\n2 3\n2 5\n2 6\n3 6\n4 7\n5 6\n6 7\n-1 -1\n"


def feasible(start, edges):
    if not edges:
        return True
    parent = list(range(301))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    degree = [0] * 301
    present = [False] * 301
    for first, second in edges:
        present[first] = present[second] = True
        degree[first] += 1
        degree[second] += 1
        root_first, root_second = find(first), find(second)
        if root_first != root_second:
            parent[root_first] = root_second
    if any(value % 2 for value in degree):
        return False
    root = next(find(vertex) for vertex in range(1, 301) if present[vertex])
    if not present[start] or find(start) != root:
        return False
    return all(find(vertex) == root for vertex in range(1, 301) if present[vertex])


def brute(start, edges):
    if not edges:
        return True
    used = [False] * len(edges)

    def search(vertex, count):
        if count == len(edges):
            return vertex == start
        for index, (first, second) in enumerate(edges):
            if used[index]:
                continue
            if first == vertex:
                following = second
            elif second == vertex:
                following = first
            else:
                continue
            used[index] = True
            if search(following, count + 1):
                return True
            used[index] = False
        return False

    return search(start, 0)


for trial in range(400):
    generator = random.Random(9100 + trial)
    vertex_count = generator.randint(2, 4)
    edge_count = generator.randint(0, 7)
    edges = []
    for _ in range(edge_count):
        first = generator.randint(1, vertex_count)
        second = generator.randint(1, vertex_count - 1)
        if second >= first:
            second += 1
        edges.append((first, second))
    start = generator.randint(1, vertex_count)
    assert feasible(start, edges) == brute(start, edges), (start, edges)


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        start = int(tokens[position])
        position += 1
        edges = []
        while True:
            first = int(tokens[position])
            second = int(tokens[position + 1])
            position += 2
            if first == -1 and second == -1:
                break
            edges.append((first, second))
        lines.append("YES" if feasible(start, edges) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\n"


def document(cases):
    text = f"{len(cases)}\n"
    for start, edges in cases:
        text += f"{start}\n"
        for first, second in edges:
            text += f"{first} {second}\n"
        text += "-1 -1\n"
    return text


def cycle(vertex_count):
    return [(vertex, vertex % vertex_count + 1)
            for vertex in range(1, vertex_count + 1)]


def dense_case(generator, vertex_count, cycles):
    edges = []
    for _ in range(cycles):
        order = list(range(1, vertex_count + 1))
        generator.shuffle(order)
        for index in range(vertex_count):
            edges.append((order[index], order[(index + 1) % vertex_count]))
    generator.shuffle(edges)
    return generator.randint(1, vertex_count), edges


generator = random.Random(20261214)
MAX_CASES = [dense_case(generator, 300, 5) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, [(1, 2), (2, 3), (3, 1)]) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(1, [(1, 2)])]),
    document([(1, [(1, 2), (2, 1)])]),
    document([(1, [(1, 2), (2, 3), (3, 1)])]),
    document([(2, [(1, 2), (2, 3), (3, 1)])]),
    document([(1, [(1, 2), (2, 3)])]),
    document([(4, [(1, 2), (2, 1)])]),
])
suite.add_many("03_boundary", [
    document([(300, [(299, 300), (300, 299)])]),
    document([(300, [(1, 2), (2, 3), (3, 1)])]),
    document([(1, [(1, 300), (300, 1)])]),
    document([(300, cycle(300) + cycle(300))]),
])
suite.add_many("04_structured", [
    document([(1, [(vertex, vertex + 1) for vertex in range(1, 10)])]),
    document([(1, cycle(10))]),
    document([(1, [(1, 2)] * 9)]),
    document([(1, [(1, 2)] * 10)]),
    document([(1, [(1, 2), (1, 3), (1, 4), (1, 5)])]),
    document([(1, [(first, second) for first in range(1, 6)
                   for second in range(first + 1, 6)])]),
])
suite.add_many("05_adversarial", [
    document([(1, [(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4)])]),
    document([(1, [(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)])]),
    document([(1, [(1, 2), (2, 3), (3, 1), (1, 4)])]),
    document([(9, [(1, 2), (2, 3), (3, 1)])]),
    document([(1, [(1, 2)] * 7)]),
    document([(1, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 3)])]),
    document([(1, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 3), (3, 2)])]),
])

def random_edges(rng):
    edges = []
    for _ in range(rng.randint(0, 12)):
        first = rng.randint(1, 8)
        second = rng.randint(1, 7)
        if second >= first:
            second += 1
        edges.append((first, second))
    return edges


suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 8), random_edges(rng)) for _ in range(count)]),
    seeds=32, per_seed=8)


def exhaustive_blocks():
    cases = []
    for start in (1, 2, 3, 4):
        for first_multiplicity in range(3):
            for second_multiplicity in range(3):
                for third_multiplicity in range(3):
                    edges = ([(1, 2)] * first_multiplicity +
                             [(2, 3)] * second_multiplicity +
                             [(3, 1)] * third_multiplicity)
                    cases.append((start, edges))
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_dense", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2 \n 2  1 \n-1  -1 \n",
    "1\n\t3\n\t1\t2\n\t2\t1\n\t-1\t-1\n",
    "1\r\n3\r\n1 2\r\n2 1\r\n-1 -1\r\n",
    "2\n1\n1 2\n2 1\n-1 -1\n2\n2 3\n3 2\n-1 -1\n",
])
suite.add_many("11_state", [
    document([(300, [(299, 300)]), (1, [(1, 2), (2, 3), (3, 1)]),
              (4, [(1, 2), (2, 1)])]),
    document([(4, [(1, 2), (2, 1)]), (1, [(1, 2), (2, 3), (3, 1)]),
              (300, [(299, 300)])]),
    document([(1, [(1, 2), (2, 3), (3, 1)]), (1, [(1, 2), (2, 3), (3, 1)])]),
])
suite.add("12_numeric", "largest_indices",
           document([(300, [(1, 300), (300, 1), (1, 299), (299, 1)])]))
suite.add("13_long_run", "hundred_cycles",
           document([(1, cycle(300) * 100)]))
suite.add("14_extreme", "hundred_starts_300",
           document([(300, dense_case(generator, 300, 4)[1]) for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n2\n1 2\n2 1\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n1\t2\n2\t1\n-1\t-1\n")
suite.add("15_envelope", "crlf", "1\r\n2\r\n1 2\r\n2 1\r\n-1 -1\r\n")
suite.add("15_envelope", "leading_zeros", "1\n02\n01 02\n02 01\n-01 -01\n")
suite.skip("16_recursion", "connectivity is an iterative union-find, so no recursion depth exists")
suite.skip("17_memory", "the whole graph state is 300 counters plus one parent array")
suite.skip("18_precision", "only degree parity and set membership are computed, with no arithmetic")
suite.skip("19_collision", "there is no hashing anywhere, only integer indices and union-find")
suite.skip("20_heuristic_trap", "Euler's circuit criterion is exact, so no greedy choice can be wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
