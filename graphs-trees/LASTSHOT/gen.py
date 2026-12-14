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


def impact(n, edges):
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
    seen = [False] * n
    order = []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        stack = [(start, 0)]
        while stack:
            v, index = stack[-1]
            if index < len(adj[v]):
                u = adj[v][index]
                stack[-1] = (v, index + 1)
                if not seen[u]:
                    seen[u] = True
                    stack.append((u, 0))
            else:
                order.append(v)
                stack.pop()
    comp = [-1] * n
    groups = []
    for start in reversed(order):
        if comp[start] != -1:
            continue
        cid = len(groups)
        comp[start] = cid
        group = []
        stack = [start]
        while stack:
            v = stack.pop()
            group.append(v)
            for u in radj[v]:
                if comp[u] == -1:
                    comp[u] = cid
                    stack.append(u)
        groups.append(group)
    dag = [set() for _ in groups]
    for a, b in edges:
        if comp[a] != comp[b]:
            dag[comp[a]].add(comp[b])
    count = len(groups)
    indegree = [0] * count
    for successors in dag:
        for d in successors:
            indegree[d] += 1
    queue = [c for c in range(count) if indegree[c] == 0]
    topo = []
    while queue:
        c = queue.pop()
        topo.append(c)
        for d in dag[c]:
            indegree[d] -= 1
            if indegree[d] == 0:
                queue.append(d)
    reach = [0] * count
    for c in reversed(topo):
        bits = 0
        for v in groups[c]:
            bits |= 1 << v
        for d in dag[c]:
            bits |= reach[d]
        reach[c] = bits
    return max(bits.bit_count() for bits in reach)


def brute(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
    best = 0
    for start in range(n):
        seen = {start}
        stack = [start]
        while stack:
            v = stack.pop()
            for u in adj[v]:
                if u not in seen:
                    seen.add(u)
                    stack.append(u)
        best = max(best, len(seen))
    return best


for trial in range(300):
    gen = random.Random(9000 + trial)
    n = gen.randint(1, 7)
    m = gen.randint(0, 12)
    edges = [(gen.randrange(n), gen.randrange(n)) for _ in range(m)]
    assert impact(n, edges) == brute(n, edges), (n, edges)


def document(n, edges):
    lines = [f"{n} {len(edges)}"]
    for a, b in edges:
        lines.append(f"{a + 1} {b + 1}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    edges = [(int(tokens[2 + 2 * i]) - 1, int(tokens[3 + 2 * i]) - 1)
             for i in range(m)]
    return f"{impact(n, edges)}\n"


def chain(n):
    return document(n, [(i, i + 1) for i in range(n - 1)])


def cycle(n):
    return document(n, [(i, (i + 1) % n) for i in range(n)])


SAMPLE = "4 3\n1 2\n2 4\n1 3\n"
SAMPLE2 = "4 3\n1 2\n2 1\n2 3\n"
assert oracle(SAMPLE) == "4\n"
assert oracle(SAMPLE2) == "3\n"

MAX_N = 10000
MAX_M = 10000
MAX_INPUT = document(MAX_N, [(MAX_N - 1, MAX_N - 1)] * MAX_M)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = chain(MAX_N)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "10000\n"

suite = Suite("LASTSHOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add_many("01_sample", [SAMPLE, SAMPLE2])
suite.add_many("02_tiny", [
    "1 0\n",
    "1 1\n1 1\n",
    "2 1\n1 2\n",
    "2 1\n2 1\n",
    "2 2\n1 2\n2 1\n",
])
suite.add_many("03_boundary", [
    document(MAX_N, [(0, MAX_N - 1)]),
    document(MAX_N, [(MAX_N - 1, 0)]),
    document(MAX_N, [(0, 0)]),
    document(MAX_N, [(MAX_N - 1, MAX_N - 1)]),
])
suite.add_many("04_structured", [
    chain(100),
    cycle(100),
    document(200, [(0, i) for i in range(1, 200)]),
    document(200, [(i, 0) for i in range(1, 200)]),
    document(50, [(0, 1)] * 50),
    document(30, [(a, b) for a in range(30) for b in range(30) if a != b]),
    document(200, [(2 * i, 2 * i + 1) for i in range(100)] +
             [(2 * i + 2, 2 * i + 1) for i in range(99)]),
])
suite.add_many("05_adversarial", [
    chain(5000),
    cycle(5000),
    document(5000, [(i, (i + 1) % 2500) for i in range(2500)] +
             [(2500 + i, 2500 + (i + 1) % 2500) for i in range(2500)] +
             [(0, 2500)]),
    document(100, [(a, b) for a in range(100) for b in range(a + 1, 100)]),
    document(10000, [(i, (i + 1) % 5000) for i in range(5000)] +
             [(5000 + i, 0) for i in range(5000)]),
])


def random_block(rng, count):
    n = rng.randint(1, 400)
    m = rng.randint(0, count * 30)
    return document(n, [(rng.randrange(n), rng.randrange(n)) for _ in range(m)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    n = 3
    pairs = [(a, b) for a in range(n) for b in range(n)]
    for mask in range(1 << len(pairs)):
        edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
        yield f"n3_{mask:03d}", document(n, edges)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_graph", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_reach", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  3 \n\n1  2\n2 4\n1 3\n",
    "4 3\r\n1 2\r\n2 4\r\n1 3\r\n",
    "4\t3\n1\t2\n2\t4\n1\t3\n",
    "4 3\n1 2 \n2 4 \n1 3 \n",
])
suite.add_many("11_state", [
    document(200, [(i, i + 1) for i in range(99)] +
             [(100 + i, 100 + i + 1) for i in range(99)]),
    document(100, [(i, i) for i in range(100)]),
    document(10000, [(0, 1)]),
    document(4, [(0, 1), (1, 0), (2, 3), (3, 2)]),
])
suite.add_many("12_numeric", [
    document(10000, [(9999, i) for i in range(10000)]),
    document(10000, [(9999, 9999), (0, 9999)]),
    document(2, [(1, 0), (0, 1)]),
])
suite.add("13_long_run", "ten_thousand_cycle", cycle(10000))
suite.add("14_extreme", "max_chain_with_shortcut",
          document(10000, [(i, i + 1) for i in range(9999)] + [(9999, 4999)]))
suite.add("15_envelope", "no_final_newline", "4 3\n1 2\n2 4\n1 3", raw=True)
suite.add("15_envelope", "leading_zeros", "4 3\n01 02\n2 4\n1 3\n")
suite.add("15_envelope", "trailing_blank_lines", "4 3\n1 2\n2 4\n1 3\n\n\n")
suite.add("16_recursion", "deep_path_self_loop",
          document(10000, [(0, 0)] + [(i, i + 1) for i in range(9999)]))
suite.add("17_memory", "max_alloc_graph",
          document(10000, [(i, (i * 13) % 10000) for i in range(10000)]))
suite.skip("18_precision", "impact counts are exact integers of at most four "
                           "digits; no floating point is involved")
suite.skip("19_collision", "the algorithm never hashes input; SCC ids and bit "
                           "positions are exact integers")
suite.add("20_heuristic_trap", "out_degree_trap",
          document(30, [(0, i) for i in range(1, 11)] +
                   [(11 + i, 12 + i) for i in range(18)]))

largest = max(len(case["text"].encode("utf-8")) for case in suite.cases)
assert largest == len(MAX_INPUT.encode("utf-8")), largest
report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
