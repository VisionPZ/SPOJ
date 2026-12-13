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

MOD = 1000000007
SAMPLE = "2\n4 4 1 4\n1 2\n1 3\n2 4\n3 4\n5 5 1 5\n1 2\n2 3\n2 4\n3 5\n4 5\n"


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        c = int(tokens[position])
        b = int(tokens[position + 1])
        s = int(tokens[position + 2])
        t = int(tokens[position + 3])
        position += 4
        adj = [[] for _ in range(c + 1)]
        indeg = [0] * (c + 1)
        for _ in range(b):
            x = int(tokens[position])
            y = int(tokens[position + 1])
            position += 2
            adj[x].append(y)
            indeg[y] += 1
        order = []
        ready = [v for v in range(1, c + 1) if indeg[v] == 0]
        while ready:
            u = ready.pop()
            order.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    ready.append(v)
        ways = [0] * (c + 1)
        ways[s] = 1
        for u in order:
            if ways[u] == 0:
                continue
            wu = ways[u]
            for v in adj[u]:
                ways[v] = (ways[v] + wu) % MOD
        lines.append(str(ways[t]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n2\n"


def document(cases):
    parts = [str(len(cases))]
    for c, s, t, edges in cases:
        parts.append(f"{c} {len(edges)} {s} {t}")
        parts.extend(f"{x} {y}" for x, y in edges)
    return "\n".join(parts) + "\n"


def chain(n, extra=()):
    return [(i, i + 1) for i in range(1, n)] + list(extra)


def diamond(depth):
    edges = []
    source = 1
    node = 2
    for _ in range(depth):
        left = node
        right = node + 1
        sink = node + 2
        edges += [(source, left), (source, right), (left, sink), (right, sink)]
        source = sink
        node += 3
    return (source, 1, source, edges)


def exact_count_case(target):
    digits = str(target)
    edges = []
    previous = 1
    for index, digit in enumerate(digits):
        node = index + 2
        value = int(digit)
        if index == 0:
            edges.extend([(1, node)] * value)
        else:
            edges.extend([(previous, node)] * 10)
            edges.extend([(1, node)] * value)
        previous = node
    return (len(digits) + 1, 1, len(digits) + 1, edges)


for probe in (MOD - 1, MOD - 2, MOD - 3, 999999999, 1073741824 % MOD):
    assert oracle(document([exact_count_case(probe)])) == f"{probe}\n", probe

MAX_INPUT_CASES = [(10000, 10000, 9999, [(10000, 9999)] * 10000) for _ in range(10)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert MAX_INPUT_EXPECTED == "10000\n" * 10

MAX_OUTPUT_CASES = [exact_count_case(MOD - 1) for _ in range(10)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == f"{MOD - 1}\n" * 10

suite = Suite("KFSTB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 1, 2, [(1, 2)])]),
    document([(2, 1, 1, [(1, 2)])]),
    document([(2, 1, 2, [(2, 1)])]),
    document([(3, 1, 3, [(1, 2), (2, 3)])]),
    document([(2, 1, 2, [(1, 2), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(10000, 1, 10000, [(1, 10000)])]),
    document([(10000, 10000, 1, [(10000, 1)])]),
    document([(10000, 1, 2, [(1, 10000)])]),
    document([(10000, 10000, 10000, [(9999, 10000)])]),
])
suite.add_many("04_structured", [
    document([(50, 1, 50, chain(50))]),
    document([(50, 50, 1, [(i + 1, i) for i in range(1, 50)])]),
    document([(100, 1, 100, [(1, v) for v in range(2, 101)] + [(v, 100) for v in range(2, 100)])]),
    document([(8, 1, 8, [(1, 2), (1, 2), (2, 3), (3, 4), (2, 4), (4, 5), (4, 5), (5, 6), (6, 8), (7, 8)])]),
    document([(10, 1, 10, [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (1, 5), (5, 10)])]),
])
suite.add_many("05_adversarial", [
    document([diamond(25)]),
    document([(2, 1, 2, [(1, 2)] * 10000)]),
    document([(7, 1, 7, [(1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5), (5, 6), (5, 7), (6, 7)])]),
])


def random_document(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        c = rng.randint(2, 60)
        order = list(range(1, c + 1))
        rng.shuffle(order)
        edges = []
        for i in range(c):
            for j in range(i + 1, c):
                if rng.random() < 0.15:
                    edges.append((order[i], order[j]))
                    if rng.random() < 0.1:
                        edges.append((order[i], order[j]))
        if not edges:
            edges.append((order[0], order[-1]))
        edges = edges[:10000]
        s = order[0] if rng.random() < 0.7 else rng.randint(1, c)
        t = order[-1] if rng.random() < 0.7 else rng.randint(1, c)
        cases.append((c, s, t, edges))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(1, 2), (1, 3), (2, 3)]
    graphs = [[pairs[i] for i in range(3) if mask >> i & 1] for mask in range(8)]
    for start in range(0, 8, 4):
        yield f"three{start:02d}", document([(3, 1, 3, edges) for edges in graphs[start:start + 4]])
    pairs = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    for start in range(0, 64, 8):
        block = []
        for mask in range(start, start + 8):
            block.append((4, 1, 4, [pairs[i] for i in range(6) if mask >> i & 1]))
        yield f"four{start:02d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_exact_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  4  1  4 \n 1  2 \n 1 3\n2 4\n3 4\n",
    "1\r\n4 4 1 4\r\n1 2\r\n1 3\r\n2 4\r\n3 4\r\n",
    "1\n4 4 1 4\n1\t2\n1\t3\n2\t4\n3\t4\n",
    "\n\n1\n4 4 1 4\n1 2\n1 3\n2 4\n3 4\n\n",
])
single = (4, 1, 4, [(1, 2), (1, 3), (2, 4), (3, 4)])
suite.add_many("11_state", [
    document([single, single]),
    document([single, single, single]),
    document([single, (4, 4, 1, [(2, 4), (3, 4), (1, 2), (1, 3)])]),
])
suite.add_many("12_numeric", [
    document([diamond(29)]),
    document([diamond(30)]),
    document([diamond(31)]),
    document([diamond(32)]),
    document([exact_count_case(MOD - 2)]),
    document([exact_count_case(MOD - 1)]),
])
suite.add("13_long_run", "ten_chains", document([(10000, 1, 10000, chain(10000)) for _ in range(10)]))
suite.add("14_extreme", "ten_max_dense", document([(10000, 1, 10000, chain(10000, [(1, 10000)])) for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n4 4 1 4\n1 2\n1 3\n2 4\n3 4", raw=True)
suite.add("15_envelope", "tabs", "\t1\n4\t4\t1\t4\n1\t2\n1\t3\n2\t4\n3\t4\n")
suite.add("15_envelope", "crlf_no_final", "1\r\n4 4 1 4\r\n1 2\r\n1 3\r\n2 4\r\n3 4", raw=True)
suite.add("16_recursion", "ten_thousand_chain", document([(10000, 1, 10000, chain(10000))]))
suite.add("17_memory", "ten_max_chains", document([(10000, 1, 10000, chain(10000, [(1, 5000)])) for _ in range(10)]))
suite.add_many("18_precision", [
    document([diamond(30), diamond(30)]),
    document([(2, 1, 2, [(1, 2)] * 9999)]),
    document([exact_count_case(MOD - 3)]),
    document([exact_count_case(999999999)]),
])
base_edges = [(1, 2)] * 5000 + [(2, 3)] * 5000
suite.add_many("19_collision", [
    document([(3, 1, 3, base_edges)]),
    document([(3, 1, 3, list(reversed(base_edges)))]),
    document([(5, 1, 5, [(1, 2), (2, 3), (1, 3), (3, 4), (2, 4), (4, 5), (1, 4), (2, 5)])]),
])
suite.add_many("20_heuristic_trap", [
    document([(4, 1, 4, [(1, 2), (1, 3), (3, 2), (2, 4)])]),
    document([diamond(20)]),
    document([(6, 1, 6, [(1, 2), (2, 6), (1, 3), (3, 4), (4, 5), (5, 6)])]),
])

assert max(len(case["text"].encode("utf-8")) for case in suite.cases) == len(MAX_INPUT.encode("utf-8"))
assert max(len(case["expected"].encode("utf-8")) for case in suite.cases) == len(MAX_OUTPUT_EXPECTED.encode("utf-8"))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
