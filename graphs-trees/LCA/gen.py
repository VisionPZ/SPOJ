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

SAMPLE = ("1\n7\n3 2 3 4\n0\n3 5 6 7\n0\n0\n0\n0\n2\n5 7\n2 7\n")


def make_query(parent, depth, n):
    levels = max(1, n.bit_length())
    up = [parent[:]]
    for _ in range(1, levels):
        previous = up[-1]
        up.append([previous[previous[v]] for v in range(n + 1)])

    def query(v, w):
        if depth[v] < depth[w]:
            v, w = w, v
        diff = depth[v] - depth[w]
        bit = 0
        while diff:
            if diff & 1:
                v = up[bit][v]
            diff >>= 1
            bit += 1
        if v == w:
            return v
        for k in range(levels - 1, -1, -1):
            if up[k][v] != up[k][w]:
                v = up[k][v]
                w = up[k][w]
        return parent[v]

    return query


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, tests + 1):
        n = int(tokens[position])
        position += 1
        parent = [0] * (n + 1)
        children = [[] for _ in range(n + 1)]
        for node in range(1, n + 1):
            m = int(tokens[position])
            position += 1
            for _ in range(m):
                child = int(tokens[position])
                position += 1
                parent[child] = node
                children[node].append(child)
        root = next(node for node in range(1, n + 1) if parent[node] == 0)
        depth = [0] * (n + 1)
        stack = [root]
        while stack:
            node = stack.pop()
            for child in children[node]:
                depth[child] = depth[node] + 1
                stack.append(child)
        q = int(tokens[position])
        position += 1
        query = make_query(parent, depth, n)
        lines.append(f"Case {case}:")
        for _ in range(q):
            v = int(tokens[position])
            w = int(tokens[position + 1])
            position += 2
            lines.append(str(query(v, w)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1:\n3\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, parent, queries in cases:
        children = [[] for _ in range(n + 1)]
        for node in range(2, n + 1):
            children[parent[node]].append(node)
        text += f"{n}\n"
        for node in range(1, n + 1):
            text += str(len(children[node]))
            text += "".join(f" {child}" for child in children[node])
            text += "\n"
        text += f"{len(queries)}\n"
        for v, w in queries:
            text += f"{v} {w}\n"
    return text


def chain(n):
    parent = [0] * (n + 1)
    for node in range(2, n + 1):
        parent[node] = node - 1
    return parent


def star(n):
    parent = [0] * (n + 1)
    for node in range(2, n + 1):
        parent[node] = 1
    return parent


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(20):
    n = 1000
    parent = [0] * (n + 1)
    for node in range(2, n + 1):
        parent[node] = generator.randint(1, node - 1)
    queries = [(generator.randint(1, n), generator.randint(1, n)) for _ in range(1000)]
    MAX_CASES.append((n, parent, queries))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = []
for _ in range(20):
    n = 1000
    parent = chain(n)
    queries = [(n, n - 1 - index % 500) for index in range(1000)]
    MAX_OUTPUT_CASES.append((n, parent, queries))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [0, 0], [(1, 1)])]),
    document([(2, [0, 0, 1], [(1, 2), (2, 1), (2, 2)])]),
    document([(3, [0, 0, 1, 1], [(2, 3), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(1000, chain(1000), [(1, 1000), (1000, 1), (500, 499)])]),
    document([(1000, star(1000), [(2, 1000), (999, 1000)])]),
    document([(2, [0, 0, 1], [(2, 2)] * 1000)]),
])
suite.add_many("04_structured", [
    document([(100, chain(100), [(index + 1, 100 - index) for index in range(100)])]),
    document([(100, star(100), [(index % 99 + 2, (index + 1) % 99 + 2) for index in range(100)])]),
    document([(100, [0, 0] + [index // 2 for index in range(2, 101)],
               [(index + 1, 100 - index) for index in range(100)])]),
])
suite.add_many("05_adversarial", [
    document([(1000, chain(1000), [(1000, 1)] * 1000)]),
    document([(1000, star(1000), [(2, 1000)] * 1000)]),
])
suite.random_cases(lambda rng, count: document(
    [(lambda n: (n,
                 [0, 0] + [rng.randint(1, node - 1) for node in range(2, n + 1)],
                 [(rng.randint(1, n), rng.randint(1, n)) for _ in range(rng.randint(1, count))]))(
        rng.randint(1, 200))
     for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=100)


def tree_from_parents(parent):
    n = len(parent) - 1
    return (n, parent, [(v, w) for v in range(1, n + 1) for w in range(1, n + 1)])


def exhaustive_blocks():
    parents = [[0, 0], [0, 0, 1]]
    for second in (1, 2):
        parents.append([0, 0, 1, second])
    for second in (1, 2):
        for third in (1, 2, 3):
            parents.append([0, 0, 1, second, third])
    trees = [tree_from_parents(parent) for parent in parents]
    for index in range(0, len(trees), 2):
        yield f"g{index:03d}", document(trees[index:index + 2])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 0 \n 2  2  3 \n 0 \n 2 \n 2  3 \n 3  2 \n",
    "1\r\n3\r\n0\r\n2 2 3\r\n0\r\n2\r\n2 3\r\n3 2\r\n",
    "1\n3\n0\n2\t2\t3\n0\n2\n2\t3\n3\t2\n",
])
suite.add_many("11_state", [
    document([(3, [0, 0, 1, 1], [(2, 3), (2, 3)])]),
    document([(3, [0, 0, 1, 1], [(2, 3)]), (3, [0, 0, 1, 1], [(3, 2)])]),
])
suite.add("12_numeric", "extreme_ids",
          document([(1000, chain(1000), [(1000, 999), (999, 1000)])]))
suite.add("13_long_run", "thousand_queries",
          document([(1000, chain(1000), [(1000 - index, 1 + index) for index in range(1000)])]))
suite.add("14_extreme", "combined_maxima",
          document([(1000, chain(1000), [(1000, index + 1) for index in range(1000)])] * 20))
suite.add("15_envelope", "no_final_newline",
          "1\n3\n0\n2 2 3\n0\n2\n2 3\n3 2", raw=True)
suite.add("16_recursion", "deep_chain",
          document([(1000, chain(1000), [(1000, 1000)])]))
suite.add("17_memory", "wide_star",
          document([(1000, star(1000), [(index + 2, 1000) for index in range(998)])]))
suite.skip("18_precision", "node ids are small integers, with no arithmetic to round")
suite.skip("19_collision", "the parent table is indexed directly by node id")
suite.add("20_heuristic_trap", "lca_is_not_the_smallest_id",
          document([(3, [0, 3, 3, 0], [(1, 2)]), (4, [0, 4, 4, 4, 0], [(1, 2), (2, 3)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
