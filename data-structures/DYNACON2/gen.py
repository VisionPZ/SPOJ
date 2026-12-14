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

SAMPLE = """4 11
add 1 2
add 2 3
add 3 4
add 1 4
conn 4 2
rem 1 2
conn 2 4
rem 3 4
conn 4 2
add 2 4
conn 4 2
"""

SAMPLE_EXPECTED = "YES\nYES\nNO\nYES\n"


def document(n, queries):
    lines = [f"{n} {len(queries)}"]
    for op, a, b in queries:
        lines.append(f"{op} {a} {b}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    m = int(tokens[position + 1])
    position += 2
    queries = []
    for _ in range(m):
        op = tokens[position]
        a = int(tokens[position + 1])
        b = int(tokens[position + 2])
        position += 3
        queries.append((op, a, b))
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    history = []

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    def unite(a, b):
        a = find(a)
        b = find(b)
        if a == b:
            return
        if size[a] < size[b]:
            a, b = b, a
        history.append((b, a, size[a]))
        parent[b] = a
        size[a] += size[b]

    def rollback(mark):
        while len(history) > mark:
            b, a, saved = history.pop()
            parent[b] = b
            size[a] = saved

    length = 1
    while length < max(m, 1):
        length <<= 1
    tree = [[] for _ in range(2 * length)]

    def insert(l, r, edge):
        l += length
        r += length
        while l < r:
            if l & 1:
                tree[l].append(edge)
                l += 1
            if r & 1:
                r -= 1
                tree[r].append(edge)
            l >>= 1
            r >>= 1

    opened = {}
    for t, (op, a, b) in enumerate(queries):
        key = (min(a, b), max(a, b))
        if op == "add":
            opened[key] = t
        elif op == "rem":
            insert(opened.pop(key), t, key)
    for key, start in opened.items():
        insert(start, m, key)

    lines = []

    def dfs(node, l, r):
        mark = len(history)
        for a, b in tree[node]:
            unite(a, b)
        if r - l == 1:
            if l < m and queries[l][0] == "conn":
                lines.append("YES" if find(queries[l][1]) == find(queries[l][2]) else "NO")
        else:
            mid = (l + r) // 2
            dfs(2 * node, l, mid)
            dfs(2 * node + 1, mid, r)
        rollback(mark)

    dfs(1, 0, length)
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_EXPECTED
assert oracle(SAMPLE.replace("\n", "\r\n")) == SAMPLE_EXPECTED
assert oracle(SAMPLE[:-1]) == SAMPLE_EXPECTED


def chain_edges(n, start=1, step=1):
    return [(start + i * step, start + (i + 1) * step) for i in range(n - 1)]


def build_chain(n):
    queries = [("add", a, b) for a, b in chain_edges(n)]
    queries.append(("conn", 1, n))
    return document(n, queries)


MAX_N = 100000
MAX_M = 100000
MAX_PAIRS = [(MAX_N, p) for p in range(99999, 49999, -1)]
MAX_INPUT = document(MAX_N, [("add", a, b) for a, b in MAX_PAIRS]
                     + [("rem", a, b) for a, b in MAX_PAIRS])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(2, [("add", 1, 2)] + [("conn", 1, 2)] * (MAX_M - 1))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 14 + MAX_M * 17
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == (MAX_M - 1) * 4

suite = Suite("DYNACON2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(2, [("conn", 1, 2)]),
    document(2, [("add", 1, 2), ("conn", 1, 2)]),
    document(2, [("add", 1, 2), ("rem", 1, 2)]),
    document(3, [("conn", 1, 3)]),
    document(2, [("add", 1, 2), ("rem", 1, 2), ("add", 1, 2)]),
])

suite.add_many("03_boundary", [
    document(MAX_N, [("conn", 1, MAX_N)]),
    document(MAX_N, [("add", 1, MAX_N), ("conn", 1, MAX_N)]),
    document(2, [("conn", 2, 1)]),
    document(3, [("add", 1, 3), ("conn", 3, 1)]),
    document(MAX_N, [("add", 99999, MAX_N), ("conn", MAX_N, 99999),
                     ("rem", MAX_N, 99999)]),
])

suite.add_many("04_structured", [
    build_chain(1000),
    document(1000, [("add", i + 1, i) for i in range(999, 0, -1)]
             + [("conn", 1000, 1)]),
    document(3, [("add", 1, 2), ("add", 2, 3), ("conn", 1, 3),
                 ("conn", 1, 3), ("conn", 1, 3)]),
    document(2, [("add", 1, 2), ("rem", 1, 2)] * 5),
    document(10, [q for i in range(1, 10) for q in
                  (("add", i, i + 1), ("rem", i, i + 1))]),
])

suite.add_many("05_adversarial", [
    document(1000, [("add", a, b) for a, b in chain_edges(1000)]
             + [("conn", 1, 1000), ("rem", 500, 501), ("conn", 1, 1000),
                ("add", 500, 501), ("conn", 1, 1000)]),
    document(1000, [("add", a, b) for a, b in chain_edges(1000)]
             + [("add", 1000, 1), ("rem", 1, 2), ("conn", 1, 2),
                ("conn", 1, 1000)]),
    document(1000, [("add", 1, i) for i in range(2, 1001)]
             + [("rem", 1, 500), ("conn", 500, 999), ("conn", 1, 999)]),
    document(3, [("add", 1, 2), ("add", 2, 3), ("conn", 1, 3),
                 ("rem", 2, 3), ("conn", 1, 3), ("add", 3, 1),
                 ("conn", 1, 3)]),
])


def random_document(rng, count):
    n = rng.randint(2, 60)
    edges = set()
    queries = []
    for _ in range(count):
        options = ["conn"]
        if len(edges) < n * (n - 1) // 2:
            options.append("add")
        if edges:
            options.append("rem")
        op = rng.choice(options)
        if op == "add":
            while True:
                a = rng.randint(1, n)
                b = rng.randint(1, n)
                if a != b and (min(a, b), max(a, b)) not in edges:
                    break
            edges.add((min(a, b), max(a, b)))
        elif op == "rem":
            a, b = sorted(edges)[rng.randrange(len(edges))]
            edges.remove((a, b))
        else:
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            while b == a:
                b = rng.randint(1, n)
        queries.append((op, a, b))
    return document(n, queries)


suite.random_cases(lambda rng, count: random_document(rng, 250),
                   seeds=32, per_seed=250)


def exhaustive_blocks():
    n = 3
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    sequences = []

    def walk(edges, queries):
        if len(queries) == 3:
            sequences.append(document(n, queries))
            return
        for pair in pairs:
            if pair not in edges:
                edges.add(pair)
                queries.append(("add", pair[0], pair[1]))
                walk(edges, queries)
                queries.pop()
                edges.remove(pair)
            else:
                edges.remove(pair)
                queries.append(("rem", pair[0], pair[1]))
                walk(edges, queries)
                queries.pop()
                edges.add(pair)
        for pair in pairs:
            queries.append(("conn", pair[0], pair[1]))
            walk(edges, queries)
            queries.pop()

    walk(set(), [])
    for index, text in enumerate(sequences):
        yield f"g{index:04d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_star_cycle", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_conn_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "\n\n4   11\n\nadd 1 2\n\nadd 2 3\nadd 3 4\nadd 1 4\n\nconn 4 2\n"
    "rem 1 2\nconn 2 4\nrem 3 4\nconn 4 2\nadd 2 4\nconn 4 2\n\n",
    SAMPLE.replace(" ", "\t"),
    "3 2\nadd 1 2   \nconn 1 2 \n",
    " 3 2\n add 1 3\n conn 3 1\n",
])

suite.add_many("11_state", [
    document(2, [q for _ in range(4) for q in (("add", 1, 2), ("rem", 1, 2))]
             + [("conn", 1, 2)]),
    document(5, [q for i in range(1, 5) for q in
                 (("add", i, i + 1), ("rem", i, i + 1))] + [("conn", 1, 5)]),
    document(4, [("add", 1, 2), ("add", 3, 4), ("conn", 1, 3),
                 ("rem", 1, 2), ("add", 2, 3), ("conn", 1, 4),
                 ("rem", 3, 4), ("conn", 1, 4)]),
])

suite.add_many("12_numeric", [
    document(MAX_N, [("add", MAX_N, 99999), ("conn", MAX_N, 99999),
                     ("rem", 99999, MAX_N)]),
    document(MAX_N, [("conn", 1, MAX_N), ("add", 1, MAX_N),
                     ("conn", MAX_N, 1)]),
    document(MAX_N, [("add", MAX_N, 1), ("add", 1, 99999),
                     ("conn", MAX_N, 99999)]),
])

suite.add_many("13_long_run", [
    build_chain(MAX_N),
    document(2, [q for _ in range(49999) for q in
                 (("add", 1, 2), ("rem", 1, 2))]
             + [("add", 1, 2), ("conn", 1, 2)]),
    document(MAX_N, [("conn", i, i + 1) for i in range(1, MAX_N)]),
])

suite.add_many("14_extreme", [
    document(MAX_N, [("add", MAX_N, i) for i in range(50000, MAX_N)]
             + [("conn", MAX_N, i) for i in range(50001, MAX_N)]
             + [("rem", MAX_N, 50000)]),
    document(MAX_N, [("add", i, i - 1) for i in range(MAX_N, 1, -1)]
             + [("conn", MAX_N, 1)]),
])

suite.add("15_envelope", "no_final_newline", SAMPLE[:-1],
          expected=SAMPLE_EXPECTED, raw=True)
suite.add("15_envelope", "crlf", SAMPLE.replace("\n", "\r\n"))
suite.add("15_envelope", "leading_zeros", "\n".join(
    " ".join(token if token in ("add", "rem", "conn") else f"0{token}"
             for token in line.split())
    for line in SAMPLE.strip().split("\n")) + "\n")
suite.add("15_envelope", "trailing_spaces", "2 2\nadd 1 2\nconn 1 2   ",
          expected="YES\n", raw=True)

suite.add_many("16_recursion", [
    document(MAX_N, [q for i in range(1, 50000) for q in
                     (("add", i, i + 1), ("add", MAX_N - i + 1, MAX_N - i))]
             + [("conn", 1, 50000), ("conn", 1, MAX_N)]),
    document(1000, [("add", i, i + 1) for i in range(1, 1000)]
             + [("rem", 1, 2), ("conn", 1, 1000),
                ("add", 1, 2), ("conn", 2, 1000)]),
])

suite.add_many("17_memory", [
    document(MAX_N, [("add", MAX_N, i) for i in range(1, MAX_N)]
             + [("conn", 1, MAX_N)]),
    document(MAX_N, [("add", MAX_N, i) for i in range(1, MAX_N)]
             + [("add", 1, 2)]),
])

suite.add_many("19_collision", [
    document(MAX_N, [("add", i, i + 1) for i in range(1, 2001)]
             + [("conn", 1, 2001)]
             + [("rem", i, i + 1) for i in range(1, 2001)]),
    document(MAX_N, [("add", i, MAX_N + 1 - i) for i in range(1, 1001)]
             + [("conn", 1, MAX_N)]
             + [("rem", i, MAX_N + 1 - i) for i in range(1, 1001)]),
])

suite.add_many("20_heuristic_trap", [
    document(4, [("add", 1, 2), ("add", 2, 3), ("add", 3, 4), ("add", 4, 1),
                 ("rem", 1, 2), ("conn", 1, 2), ("conn", 1, 3),
                 ("rem", 3, 4), ("conn", 1, 2)]),
    document(3, [("add", 1, 2), ("add", 2, 3), ("add", 1, 3),
                 ("rem", 1, 2), ("conn", 1, 2)]),
    document(5, [("add", 1, 2), ("add", 2, 3), ("add", 3, 4), ("add", 4, 5),
                 ("rem", 2, 3), ("conn", 1, 5), ("add", 2, 3),
                 ("conn", 1, 5)]),
])

suite.skip("18_precision", "all values are exact integers, there is no rounding "
                           "or floating point arithmetic anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
