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

SAMPLE = (
    "5 6 1 4\n"
    "5\n4\n5\n10\n2\n"
    "1 2\n1 3\n2 4\n3 4\n4 5\n5 4\n"
)


def solve(text):
    data = text.split()
    position = 0
    n = int(data[position])
    m = int(data[position + 1])
    s = int(data[position + 2])
    e = int(data[position + 3])
    position += 4
    fun = [0] * (n + 1)
    for v in range(1, n + 1):
        fun[v] = int(data[position])
        position += 1
    head = [-1] * (n + 1)
    to = [0] * m
    nxt = [0] * m
    rhead = [-1] * (n + 1)
    rto = [0] * m
    rnxt = [0] * m
    for i in range(m):
        a = int(data[position])
        b = int(data[position + 1])
        position += 2
        to[i] = b
        nxt[i] = head[a]
        head[a] = i
        rto[i] = a
        rnxt[i] = rhead[b]
        rhead[b] = i
    seen = bytearray(n + 1)
    order = []
    it = head[:]
    stack = []
    for start in range(1, n + 1):
        if seen[start]:
            continue
        seen[start] = 1
        stack.append(start)
        while stack:
            v = stack[-1]
            edge = it[v]
            while edge != -1 and seen[to[edge]]:
                edge = nxt[edge]
            it[v] = edge
            if edge == -1:
                order.append(v)
                stack.pop()
            else:
                w = to[edge]
                it[v] = nxt[edge]
                seen[w] = 1
                stack.append(w)
    comp = [-1] * (n + 1)
    weight = []
    for start in reversed(order):
        if comp[start] != -1:
            continue
        cid = len(weight)
        comp[start] = cid
        stack = [start]
        total = 0
        while stack:
            v = stack.pop()
            total += fun[v]
            edge = rhead[v]
            while edge != -1:
                w = rto[edge]
                if comp[w] == -1:
                    comp[w] = cid
                    stack.append(w)
                edge = rnxt[edge]
        weight.append(total)
    count = len(weight)
    chead = [-1] * count
    cto = []
    cnxt = []
    for v in range(1, n + 1):
        cv = comp[v]
        edge = head[v]
        while edge != -1:
            cw = comp[to[edge]]
            if cw != cv:
                cto.append(cw)
                cnxt.append(chead[cv])
                chead[cv] = len(cto) - 1
            edge = nxt[edge]
    dist = [-1] * count
    cs = comp[s]
    ce = comp[e]
    dist[cs] = weight[cs]
    for c in range(count):
        if dist[c] < 0:
            continue
        edge = chead[c]
        while edge != -1:
            d = cto[edge]
            candidate = dist[c] + weight[d]
            if candidate > dist[d]:
                dist[d] = candidate
            edge = cnxt[edge]
    return str(dist[ce]) + "\n"


def brute(text):
    data = text.split()
    position = 0
    n = int(data[position])
    m = int(data[position + 1])
    s = int(data[position + 2]) - 1
    e = int(data[position + 3]) - 1
    position += 4
    fun = [int(data[position + i]) for i in range(n)]
    position += n
    adj = [[] for _ in range(n)]
    for _ in range(m):
        a = int(data[position]) - 1
        b = int(data[position + 1]) - 1
        position += 2
        adj[a].append(b)
    size = 1 << n
    dp = [[-1] * n for _ in range(size)]
    dp[1 << s][s] = fun[s]
    best = 0
    for mask in range(size):
        row = dp[mask]
        changed = True
        while changed:
            changed = False
            for v in range(n):
                if row[v] < 0:
                    continue
                for w in adj[v]:
                    if mask >> w & 1 and row[w] < row[v]:
                        row[w] = row[v]
                        changed = True
        if mask >> e & 1 and row[e] > best:
            best = row[e]
        for v in range(n):
            if row[v] < 0:
                continue
            for w in adj[v]:
                if not (mask >> w & 1):
                    nm = mask | (1 << w)
                    value = row[v] + fun[w]
                    if dp[nm][w] < value:
                        dp[nm][w] = value
    return str(best) + "\n"


def document(n, s, e, fun, edges):
    return (
        f"{n} {len(edges)} {s} {e}\n"
        + "".join(f"{value}\n" for value in fun)
        + "".join(f"{a} {b}\n" for a, b in edges)
    )


for trial in range(300):
    generator = random.Random(9100 + trial)
    n = generator.randint(1, 5)
    fun = [generator.randint(0, 4) for _ in range(n)]
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1)]
    generator.shuffle(pairs)
    edges = pairs[:generator.randint(0, len(pairs))]
    s = generator.randint(1, n)
    e = generator.randint(1, n)
    text = document(n, s, e, fun, edges)
    if solve(text) == "-1\n":
        continue
    assert solve(text) == brute(text), text

assert solve(SAMPLE) == "22\n"

BIG = 1000000

generator = random.Random(20261213)
big_fun = [generator.randint(0, 1000000) for _ in range(BIG)]
big_edges = [(v, v + 1) for v in range(1, BIG)] + [(1, BIG)]
MAX_INPUT = document(BIG, 1, BIG, big_fun, big_edges)
MAX_INPUT_EXPECTED = solve(MAX_INPUT)

MAX_OUTPUT = document(BIG, 1, BIG, [1000000] * BIG,
                      [(v, v + 1) for v in range(1, BIG)] + [(BIG, 1)])
MAX_OUTPUT_EXPECTED = solve(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000000000000\n"

EXTREME = document(BIG, 1, BIG, [1000000] * BIG,
                   [(1, v) for v in range(2, BIG + 1)] + [(2, 3)])
EXTREME_EXPECTED = solve(EXTREME)
assert EXTREME_EXPECTED == "2000000\n"

suite = Suite("GOODA", solve, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, 1, 2, [0, 0], [(1, 2)]),
    document(2, 1, 2, [5, 7], [(1, 2)]),
    document(2, 1, 1, [3, 4], [(1, 2), (2, 1)]),
    document(2, 1, 1, [3, 4], [(1, 1)]),
    document(3, 1, 3, [7, 8, 9], [(1, 2), (2, 3)]),
])
suite.add_many("03_boundary", [
    document(3, 1, 3, [0, 0, 0], [(1, 2), (2, 3), (3, 1)]),
    document(3, 1, 3, [1000000, 1000000, 1000000], [(1, 2), (2, 3)]),
    document(4, 1, 4, [1000000, 0, 1000000, 0], [(1, 2), (2, 3), (3, 4), (4, 2)]),
    document(2, 2, 2, [1000000, 0], [(2, 1)]),
])
suite.add_many("04_structured", [
    document(6, 1, 6, [1, 2, 3, 4, 5, 6], [(v, v + 1) for v in range(1, 6)]),
    document(6, 6, 1, [1, 2, 3, 4, 5, 6], [(v, v - 1) for v in range(2, 7)]),
    document(6, 1, 6, [4, 4, 4, 4, 4, 4], [(v, v % 6 + 1) for v in range(1, 7)]),
    document(6, 1, 6, [1, 1, 2, 2, 3, 3],
             [(a, b) for a in range(1, 7) for b in range(a + 1, 7)]),
    document(8, 1, 8, [7, 0, 7, 0, 7, 0, 7, 0], [(v, v + 1) for v in range(1, 8)]),
])
suite.add_many("05_adversarial", [
    document(4, 1, 4, [1, 50, 50, 1], [(1, 2), (2, 3), (3, 2), (3, 4), (1, 4)]),
    document(5, 1, 5, [1, 100, 1, 100, 1], [(1, 2), (2, 3), (3, 4), (4, 3), (3, 5), (2, 5), (5, 2)]),
    document(7, 1, 7, [0, 1, 2, 3, 4, 5, 6], [(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4), (4, 6), (6, 7)]),
    document(6, 1, 6, [1000000, 1, 1000000, 1, 1000000, 1], [(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4), (4, 6)]),
    document(5, 1, 5, [9, 9, 9, 9, 9], [(1, 2), (2, 1), (2, 3), (3, 4), (4, 3), (3, 5)]),
])


def random_graph(rng, count):
    n = rng.randint(2, 18)
    s = rng.randint(1, n)
    e = rng.randint(s, n)
    fun = [rng.randint(0, 20) for _ in range(n)]
    pairs = {(v, v + 1) for v in range(s, e)}
    for _ in range(rng.randint(0, n * 2)):
        pairs.add((rng.randint(1, n), rng.randint(1, n)))
    edges = sorted(pairs)
    shuffled = edges[:]
    rng.shuffle(shuffled)
    return document(n, s, e, fun, shuffled)


suite.random_cases(random_graph, seeds=32, per_seed=20)


def exhaustive_blocks():
    block = []
    for mask in range(1 << 9):
        edges = [(a + 1, b + 1) for a in range(3) for b in range(3) if mask >> (a * 3 + b) & 1]
        text = document(3, 1, 3, [1, 2, 3], edges)
        if solve(text) == "-1\n":
            continue
        block.append(text)
        if len(block) == 32:
            yield f"b{mask:03d}", block
            block = []
    if block:
        yield "tail", block


for label, block in exhaustive_blocks():
    for index, text in enumerate(block):
        suite.add("07_exhaustive", f"{label}_{index:02d}", text)

suite.add("08_max_input", "full_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_cycle", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5   6  1  4 \n5\n4\n5\n10\n2\n1 2\n1 3\n2 4\n3 4\n4 5\n5 4\n",
    "5 6 1 4\r\n5\r\n4\r\n5\r\n10\r\n2\r\n1 2\r\n1 3\r\n2 4\r\n3 4\r\n4 5\r\n5 4\r\n",
    "5\t6\t1\t4\n5\n4\n5\n10\n2\n1\t2\n1\t3\n2\t4\n3\t4\n4\t5\n5\t4\n",
    "\n5 6 1 4\n\n5\n4\n5\n10\n2\n\n1 2\n1 3\n2 4\n3 4\n4 5\n5 4\n\n",
    "000005 000006 000001 000004\n000005\n4\n5\n10\n2\n1 2\n1 3\n2 4\n3 4\n4 5\n5 4\n",
])
STATE_GRAPH = [(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4)]
suite.add_many("11_state", [
    document(5, 1, 5, [1, 2, 3, 4, 5], STATE_GRAPH),
    document(5, 2, 5, [1, 2, 3, 4, 5], STATE_GRAPH),
    document(5, 1, 5, [5, 4, 3, 2, 1], STATE_GRAPH),
])


def chips(total):
    values = []
    remaining = total
    while remaining > 0:
        value = min(1000000, remaining)
        values.append(value)
        remaining -= value
    return values


for label, total in (("2p31", 1 << 31), ("2p32", 1 << 32)):
    values = chips(total)
    n = len(values)
    suite.add("12_numeric", label, document(n, 1, n, values, [(v, v + 1) for v in range(1, n)]))
suite.add("12_numeric", "cycle_overflow",
          document(5000, 1, 5000, [1000000] * 5000, [(v, v % 5000 + 1) for v in range(1, 5001)]))
suite.add("13_long_run", "chain", document(200000, 1, 200000, [0] * 200000,
                                           [(v, v + 1) for v in range(1, 200000)]))
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "4 5 1 4\n3\n1\n4\n1\n1 2\n2 3\n3 2\n2 4\n4 3", raw=True)
suite.add("15_envelope", "tabs", "4\t5\t1\t4\n3\n1\n4\n1\n1\t2\n2\t3\n3\t2\n2\t4\n4\t3\n")
suite.add("15_envelope", "crlf", "4 5 1 4\r\n3\r\n1\r\n4\r\n1\r\n1 2\r\n2 3\r\n3 2\r\n2 4\r\n4 3\r\n")
suite.add("15_envelope", "leading_zeros", "0004 0005 0001 0004\n0003\n1\n4\n1\n1 2\n2 3\n3 2\n2 4\n4 3\n")
suite.add("16_recursion", "deep_chain", document(100000, 1, 100000, [0] * 100000,
                                                [(v, v + 1) for v in range(1, 100000)]))
suite.add("18_precision", "exact_2p32_cycle",
          document(4295, 1, 4295, chips(1 << 32), [(v, v % 4295 + 1) for v in range(1, 4296)]))
suite.add("20_heuristic_trap", "greedy_cycle", document(
    6, 1, 6, [0, 5, 100, 1, 100, 0],
    [(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4), (4, 6), (1, 5)]))
suite.skip("17_memory", "the maximum input case already exercises the largest allocation")
suite.skip("19_collision", "no hashing is used: city ids and fun values index plain arrays")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
