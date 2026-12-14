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

MAX_N = 100000
MAX_W = 10 ** 9
MAX_Q = 100000

SAMPLE = "5\n2 1 1 1 2\n1 1 2 2\n3\nS 2\nR 2\nS 1\n"


def document(n, weights, parents, ops):
    lines = [str(n), " ".join(map(str, weights))]
    if n > 1:
        lines.append(" ".join(map(str, parents)))
    lines.append(str(len(ops)))
    lines.extend(ops)
    return "\n".join(lines) + "\n"


def random_ops(rng, n, q):
    ops = []
    for _ in range(q):
        if rng.random() < 0.45:
            ops.append(f"R {rng.randint(1, n)}")
        else:
            ops.append(f"S {rng.randint(1, n)}")
    return ops


def chain_parents(n):
    return [v - 1 for v in range(2, n + 1)]


def star_parents(n):
    return [1] * (n - 1)


def heap_parents(n):
    return [v // 2 for v in range(2, n + 1)]


def random_parents(rng, n):
    return [rng.randint(1, v - 1) for v in range(2, n + 1)]


def oracle(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    weight = [0] + [int(tokens[pos + i]) for i in range(n)]
    pos += n
    children = [[] for _ in range(n + 1)]
    parent = [0] * (n + 1)
    parent[1] = 1
    for v in range(2, n + 1):
        p = int(tokens[pos])
        pos += 1
        parent[v] = p
        children[p].append(v)
    q = int(tokens[pos])
    pos += 1
    tin = [0] * (n + 1)
    depth = [0] * (n + 1)
    order = []
    stack = [1]
    while stack:
        v = stack.pop()
        tin[v] = len(order)
        order.append(v)
        for c in children[v]:
            depth[c] = depth[v] + 1
            stack.append(c)
    size = [1] * (n + 1)
    for v in reversed(order):
        for c in children[v]:
            size[v] += size[c]
    prefix = [0] * (n + 1)
    for i, v in enumerate(order):
        prefix[i + 1] = prefix[i] + weight[v]
    log = max(1, n.bit_length())
    up = [parent]
    for _ in range(1, log):
        prev = up[-1]
        up.append([prev[prev[v]] for v in range(n + 1)])
    root = 1
    total = prefix[n]
    lines = []
    for _ in range(q):
        op = tokens[pos]
        a = int(tokens[pos + 1])
        pos += 2
        if op == "R":
            root = a
            continue
        if a == root:
            lines.append(str(total))
        elif not (tin[a] <= tin[root] < tin[a] + size[a]):
            lines.append(str(prefix[tin[a] + size[a]] - prefix[tin[a]]))
        else:
            steps = depth[root] - depth[a] - 1
            child = root
            level = 0
            while steps:
                if steps & 1:
                    child = up[level][child]
                steps >>= 1
                level += 1
            lines.append(str(total - (prefix[tin[child] + size[child]] - prefix[tin[child]])))
    return "".join(line + "\n" for line in lines)


def brute(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    weight = [0] + [int(tokens[pos + i]) for i in range(n)]
    pos += n
    adj = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        p = int(tokens[pos])
        pos += 1
        adj[p].append(v)
        adj[v].append(p)
    q = int(tokens[pos])
    pos += 1
    root = 1
    lines = []
    for _ in range(q):
        op = tokens[pos]
        a = int(tokens[pos + 1])
        pos += 2
        if op == "R":
            root = a
            continue
        par = [0] * (n + 1)
        par[root] = -1
        order = [root]
        for v in order:
            for u in adj[v]:
                if u != par[v]:
                    par[u] = v
                    order.append(u)
        total = 0
        for v in range(1, n + 1):
            x = v
            while x != -1 and x != a:
                x = par[x]
            if x == a:
                total += weight[v]
        lines.append(str(total))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "4\n3\n"

for trial in range(300):
    generator = random.Random(9100 + trial)
    n = generator.randint(1, 9)
    weights = [generator.randint(1, 20) for _ in range(n)]
    parents = random_parents(generator, n)
    ops = random_ops(generator, n, generator.randint(1, 12))
    text = document(n, weights, parents, ops)
    assert oracle(text) == brute(text), text

generator = random.Random(20261214)
MAX_INPUT = document(
    MAX_N,
    [generator.randint(1, MAX_W) for _ in range(MAX_N)],
    random_parents(generator, MAX_N),
    random_ops(generator, MAX_N, MAX_Q),
)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(
    MAX_N,
    [MAX_W] * MAX_N,
    chain_parents(MAX_N),
    ["S 1"] * MAX_Q,
)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DRTREE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [5], [], ["S 1", "R 1", "S 1"]),
    document(2, [1, 2], [1], ["S 2", "R 2", "S 1", "S 2"]),
    document(3, [7, 1, 4], [1, 1], ["S 1", "R 3", "S 1", "S 3"]),
    document(3, [7, 1, 4], [1, 2], ["R 2", "S 1", "S 2", "R 1", "S 3"]),
])
suite.add_many("03_boundary", [
    document(1, [1], [], ["S 1"]),
    document(2, [MAX_W, MAX_W], [1], ["S 1", "R 2", "S 1"]),
    document(MAX_N, [MAX_W] * MAX_N, chain_parents(MAX_N),
             ["S 1", f"S {MAX_N}", f"R {MAX_N}", "S 1", f"S {MAX_N}", f"R 1"] * 16000),
])
suite.add_many("04_structured", [
    document(1000, [(i * 37) % MAX_W + 1 for i in range(1000)], chain_parents(1000),
             ["S 1", "S 500", "S 1000", "R 1000", "S 1", "S 500"]),
    document(1000, [MAX_W - i for i in range(1000)], star_parents(1000),
             ["S 1", "S 2", "R 2", "S 1", "S 2"]),
    document(1023, [i % 7 + 1 for i in range(1023)], heap_parents(1023),
             ["S 1", "S 2", "S 512", "R 512", "S 1", "S 2"]),
    document(1000, [1] * 1000, [v - 1 if v % 2 else 1 for v in range(2, 1001)],
             ["R 500", "S 1", "S 2", "S 500", "R 1", "S 1"]),
])
suite.add_many("05_adversarial", [
    document(50000, [MAX_W] * 50000, star_parents(50000),
             [f"R {50000 - i}" if i % 2 else f"S {50000 - i}" for i in range(50000)]),
    document(50000, list(range(1, 50001)), chain_parents(50000),
             [f"S {50000 - i}" for i in range(25000)] + [f"R {50000 - i}" for i in range(25000)]),
])

def random_document(rng, count):
    n = rng.randint(1, 80)
    weights = [rng.randint(1, MAX_W) for _ in range(n)]
    shape = rng.randint(0, 3)
    if shape == 0:
        parents = chain_parents(n)
    elif shape == 1:
        parents = star_parents(n)
    elif shape == 2:
        parents = heap_parents(n)
    else:
        parents = random_parents(rng, n)
    ops = random_ops(rng, n, rng.randint(1, 40))
    if not any(op.startswith("S") for op in ops):
        ops.append(f"S {rng.randint(1, n)}")
    return document(n, weights, parents, ops)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in range(1, 5):
        shapes = [("chain", chain_parents(n))]
        if n > 1:
            shapes.append(("star", star_parents(n)))
        for shape_name, parents in shapes:
            for ops in (
                ["S 1"],
                [f"S {n}", "R 1", "S 1"],
                ["R 2", "S 1", "S 2"],
                [f"R {n}", "S 1", f"S {n}", "R 1"],
            ):
                if n == 1 and ops == ["R 2", "S 1", "S 2"]:
                    continue
                cases.append(document(n, [n, n + 1, n + 2, n + 3][:n], parents, ops))
    unique = []
    seen = set()
    for text in cases:
        if text not in seen:
            seen.add(text)
            unique.append(text)
    for index in range(0, len(unique), 8):
        yield f"g{index:03d}", "".join(unique[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max_weight", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 2  1 1 1 2 \n 1 1 2 2 \n 3 \n S  2 \n R 2 \n S 1 \n",
    "5\r\n2 1 1 1 2\r\n1 1 2 2\r\n3\r\nS 2\r\nR 2\r\nS 1\r\n",
    "5\n2 1 1 1 2\n\n1 1 2 2\n\n3\nS 2\nR 2\nS 1\n",
])
suite.add_many("11_state", [
    document(5, [1, 2, 3, 4, 5], [1, 2, 3, 4], ["R 5", "R 5", "R 5", "S 1", "S 5", "R 1", "S 1"]),
    document(5, [1, 2, 3, 4, 5], star_parents(5), ["R 2", "R 3", "R 2", "S 1", "S 2", "S 3"]),
    document(5, [1, 2, 3, 4, 5], star_parents(5), ["S 1", "S 1", "S 1", "R 5", "R 5", "S 1"]),
])
suite.add_many("12_numeric", [
    document(20000, [MAX_W] * 20000, chain_parents(20000), ["S 1", "S 20000"]),
    document(2, [MAX_W, MAX_W], [1], ["S 1", "S 2", "R 2", "S 1"]),
    document(3, [MAX_W, MAX_W, MAX_W], [1, 2], ["S 1", "R 3", "S 1", "S 2"]),
])
suite.add("13_long_run", "chain_max",
           document(MAX_N, [1] * MAX_N, chain_parents(MAX_N), [f"S {MAX_N - i}" for i in range(MAX_Q)]))
suite.add("14_extreme", "combined_maxima",
           document(MAX_N, [MAX_W] * MAX_N, chain_parents(MAX_N),
                    ["S 1", f"R {MAX_N}", "S 1", f"S {MAX_N}", "R 1"] * 20000))
suite.add("15_envelope", "no_final_newline",
           "5\n2 1 1 1 2\n1 1 2 2\n3\nS 2\nR 2\nS 1", raw=True)
suite.add("15_envelope", "tabs", "5\n2\t1\t1\t1\t2\n1\t1\t2\t2\n3\nS\t2\nR\t2\nS\t1\n")
suite.add("16_recursion", "deep_chain",
           document(MAX_N, [MAX_W] * MAX_N, chain_parents(MAX_N),
                    [f"S {MAX_N - i}" for i in range(50000)] + [f"R {MAX_N - i}" for i in range(50000)]))
suite.add("17_memory", "wide_star",
           document(MAX_N, [MAX_W] * MAX_N, star_parents(MAX_N),
                    [f"S {i + 1}" for i in range(50000)] + [f"R {i + 1}" for i in range(50000)]))
suite.add_many("18_precision", [
    document(4, [MAX_W, MAX_W, 1, MAX_W], [1, 2, 3], ["S 1", "S 2", "R 4", "S 1", "S 3"]),
    document(100, [MAX_W - i for i in range(100)], chain_parents(100), ["S 1"] * 50),
])
suite.skip("19_collision", "no hashing is used, so clustered keys cannot change behaviour")
suite.add("20_heuristic_trap", "reroot_ancestor",
           document(10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], chain_parents(10),
                    ["R 10", "S 1", "S 2", "S 5", "R 5", "S 1", "S 5", "S 10"]))
suite.add("20_heuristic_trap", "reroot_star",
           document(10, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1], star_parents(10),
                    ["R 7", "S 1", "S 7", "S 2", "R 1", "S 1", "S 7"]))

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
