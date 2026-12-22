#!/usr/bin/env python3
from collections import deque
from itertools import combinations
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


def has_cycle_dfs(n, edges):
    if len(edges) >= n:
        return True
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    visited = [False] * n
    stack = [(0, -1)]
    visited[0] = True
    seen = 1
    while stack:
        node, parent = stack.pop()
        for nxt in adj[node]:
            if nxt == parent:
                continue
            if visited[nxt]:
                return True
            visited[nxt] = True
            seen += 1
            stack.append((nxt, node))
    assert seen == n, f"graph must be connected: seen={seen} n={n}"
    return False


def simulate_sequence(n, edges, shots):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    state = (1 << n) - 1
    for shot in shots:
        rem = state & ~(1 << shot)
        nxt = 0
        while rem:
            bit = rem & -rem
            nxt |= adj[bit.bit_length() - 1]
            rem ^= bit
        state = nxt
    return state == 0


def solve_single_oracle(n, edges):
    assert 1 <= n <= 21
    seen_edges = set()
    for u, v in edges:
        assert 0 <= u < n and 0 <= v < n and u != v
        key = (u, v) if u < v else (v, u)
        assert key not in seen_edges
        seen_edges.add(key)
    if has_cycle_dfs(n, edges):
        return "Impossible"
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    full = (1 << n) - 1
    jump = {0: 0}

    def get_jump(mask):
        cached = jump.get(mask)
        if cached is not None:
            return cached
        bit = mask & -mask
        res = get_jump(mask ^ bit) | adj[bit.bit_length() - 1]
        jump[mask] = res
        return res

    parent = {full: (-1, -1)}
    queue = deque([full])
    found = False
    while queue and not found:
        state = queue.popleft()
        for shot in range(n):
            nxt = get_jump(state & ~(1 << shot))
            if nxt not in parent:
                parent[nxt] = (state, shot)
                if nxt == 0:
                    found = True
                    break
                queue.append(nxt)
    if not found:
        return "Impossible"
    shots = []
    cur = 0
    while cur != full:
        prev, shot = parent[cur]
        shots.append(shot)
        cur = prev
    shots.reverse()
    assert simulate_sequence(n, edges, shots)
    return f"{len(shots)}: " + " ".join(str(x) for x in shots)


def oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    while pos + 1 < len(tokens):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        if n == 0 and m == 0:
            break
        edges = []
        for _ in range(m):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            pos += 2
            edges.append((u, v))
        out.append(solve_single_oracle(n, edges))
    return "\n".join(out) + "\n" if out else ""


def format_cases(graphs, blank_sep=True, trailing_zero=True):
    sep = "\n\n" if blank_sep else "\n"
    blocks = []
    for n, edges in graphs:
        lines = [f"{n} {len(edges)}"]
        for u, v in edges:
            lines.append(f"{u} {v}")
        blocks.append("\n".join(lines))
    if trailing_zero:
        blocks.append("0 0")
    return sep.join(blocks) + "\n"


def path_graph(n, perm=None):
    if perm is None:
        perm = list(range(n))
    return (n, [(perm[i], perm[i + 1]) for i in range(n - 1)])


def star_graph(n, center=0):
    return (n, [(center, v) for v in range(n) if v != center])


def spider_graph(arms, perm=None):
    edges = []
    cur = 1
    for length in arms:
        prev = 0
        for _ in range(length):
            edges.append((prev, cur))
            prev = cur
            cur += 1
    if perm is not None:
        edges = [(perm[u], perm[v]) for u, v in edges]
    return (cur, edges)


def double_spider(arms_left, arms_right, extra_leaves=0, perm=None):
    edges = [(0, 1)]
    cur = 2
    for _ in range(arms_left):
        edges.append((0, cur))
        edges.append((cur, cur + 1))
        cur += 2
    for _ in range(arms_right):
        edges.append((1, cur))
        edges.append((cur, cur + 1))
        cur += 2
    for i in range(extra_leaves):
        edges.append((i % 2, cur))
        cur += 1
    if perm is not None:
        edges = [(perm[u], perm[v]) for u, v in edges]
    return (cur, edges)


def triple_spider(a, b, c, perm=None):
    edges = [(0, 1), (1, 2)]
    cur = 3
    for center, count in ((0, a), (1, b), (2, c)):
        for _ in range(count):
            edges.append((center, cur))
            edges.append((cur, cur + 1))
            cur += 2
    if perm is not None:
        edges = [(perm[u], perm[v]) for u, v in edges]
    return (cur, edges)


def complete_graph(n):
    return (n, [(u, v) for u in range(n) for v in range(u + 1, n)])


def cycle_graph(n, perm=None):
    if perm is None:
        perm = list(range(n))
    return (n, [(perm[i], perm[(i + 1) % n]) for i in range(n)])


def random_spine_tree(rng, n):
    if n <= 2:
        return path_graph(n)
    spine = rng.randint(1, min(6, max(1, n // 3)))
    edges = [(i, i + 1) for i in range(spine - 1)]
    cur = spine
    while cur < n:
        parent = rng.randrange(spine)
        arm = 2 if (cur + 2 <= n and rng.random() < 0.7) else 1
        prev = parent
        for _ in range(arm):
            edges.append((prev, cur))
            prev = cur
            cur += 1
    perm = list(range(n))
    rng.shuffle(perm)
    edges = [(perm[u], perm[v]) for u, v in edges]
    rng.shuffle(edges)
    return (n, edges)


def random_tree(rng, n):
    edges = [(rng.randrange(i), i) for i in range(1, n)]
    perm = list(range(n))
    rng.shuffle(perm)
    edges = [(perm[u], perm[v]) for u, v in edges]
    rng.shuffle(edges)
    return (n, edges)


def random_cyclic_graph(rng, n):
    n_t, edges = random_tree(rng, n)
    edge_set = {(min(u, v), max(u, v)) for u, v in edges}
    extra = rng.randint(1, min(20, n * (n - 1) // 2 - (n - 1)))
    while len(edge_set) < (n - 1) + extra:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            key = (u, v) if u < v else (v, u)
            edge_set.add(key)
    out = list(edge_set)
    rng.shuffle(out)
    return (n_t, out)


def random_block(rng, count):
    graphs = []
    for idx in range(count):
        roll = rng.random()
        if idx == 0:
            graphs.append(random_spine_tree(rng, rng.randint(15, 21)))
        elif roll < 0.45:
            graphs.append(random_spine_tree(rng, rng.randint(3, 21)))
        elif roll < 0.75:
            graphs.append(random_tree(rng, rng.randint(4, 21)))
        elif roll < 0.9:
            graphs.append(random_cyclic_graph(rng, rng.randint(3, 21)))
        else:
            n = rng.choice([1, 2, 3, 21])
            if n == 1:
                graphs.append((1, []))
            elif n == 2:
                graphs.append((2, [(0, 1)]))
            elif n == 3:
                graphs.append(cycle_graph(3) if rng.random() < 0.5 else path_graph(3))
            else:
                graphs.append(spider_graph([2] * 10, perm=rng.sample(range(21), 21)))
    return format_cases(graphs)


def is_connected(n, edges):
    if n == 1:
        return True
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


def exhaustive_blocks():
    graphs = [(1, []), (2, [(0, 1)]), (2, [(1, 0)])]
    all_e3 = list(combinations(range(3), 2))
    for mask in range(1, 1 << len(all_e3)):
        edges = [all_e3[i] for i in range(len(all_e3)) if mask & (1 << i)]
        if is_connected(3, edges):
            graphs.append((3, edges))
    yield "n1_n2_n3_all", format_cases(graphs)

    trees4 = []
    all_e4 = list(combinations(range(4), 2))
    for mask in range(1, 1 << len(all_e4)):
        edges = [all_e4[i] for i in range(len(all_e4)) if mask & (1 << i)]
        if len(edges) == 3 and is_connected(4, edges):
            trees4.append((4, edges))
    assert len(trees4) == 16
    yield "n4_all_16_trees", format_cases(trees4)

    cyclic4 = []
    for mask in range(1, 1 << len(all_e4)):
        edges = [all_e4[i] for i in range(len(all_e4)) if mask & (1 << i)]
        if len(edges) >= 4 and is_connected(4, edges):
            cyclic4.append((4, edges))
    yield "n4_all_cyclic", format_cases(cyclic4)


def trace_sample_tree():
    n = 4
    edges = [(0, 1), (2, 3), (1, 3)]
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    state = (1 << n) - 1
    shots = [1, 3, 3, 1]
    lines = [f"start: {sorted(v for v in range(n) if state & (1 << v))}"]
    for step, shot in enumerate(shots, 1):
        rem = state & ~(1 << shot)
        nxt = 0
        for v in range(n):
            if rem & (1 << v):
                nxt |= adj[v]
        rem_list = [v for v in range(n) if rem & (1 << v)]
        nxt_list = [v for v in range(n) if nxt & (1 << v)]
        lines.append(f"step {step} shoot {shot}: rem={rem_list} -> next={nxt_list}")
        state = nxt
    assert state == 0
    return "\n".join(lines)


SAMPLE = """2 1
0 1

3 3
0 1
1 2
2 0

4 3
0 1
2 3
1 3

0 0
"""

assert oracle(SAMPLE) == "2: 0 0\nImpossible\n4: 1 3 3 1\n"
assert oracle("1 0\n\n0 0\n") == "1: 0\n"
assert oracle("3 2\n0 1\n1 2\n\n0 0\n") == "2: 1 1\n"
assert oracle("4 3\n0 1\n0 2\n0 3\n\n0 0\n") == "2: 0 0\n"
assert oracle(format_cases([spider_graph([3, 3, 3])])) == "Impossible\n"
assert oracle(format_cases([spider_graph([3, 3, 2])])).startswith("14: ")
assert oracle(format_cases([spider_graph([2] * 10)])).startswith("38: ")
assert oracle(format_cases([path_graph(21)])).startswith("38: ")
assert oracle(format_cases([complete_graph(21)])) == "Impossible\n"

suite = Suite("JMPMNKEY", oracle, ROOT, level=2,
              max_input_bytes=200000, max_output_bytes=30000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    format_cases([(1, [])]),
    format_cases([(2, [(0, 1)])]),
    format_cases([(2, [(1, 0)])]),
    format_cases([path_graph(3)]),
    format_cases([cycle_graph(3)]),
    format_cases([star_graph(4)]),
])

suite.add_many("03_boundary", [
    format_cases([path_graph(21)]),
    format_cases([path_graph(21, list(range(20, -1, -1)))]),
    format_cases([star_graph(21, 0)]),
    format_cases([star_graph(21, 20)]),
    format_cases([cycle_graph(21)]),
    format_cases([spider_graph([3, 3, 2])]),
    format_cases([spider_graph([3, 3, 3])]),
    format_cases([complete_graph(21)]),
])

suite.add_many("04_structured", [
    format_cases([
        spider_graph([1, 1, 1]),
        spider_graph([2, 1, 1]),
        spider_graph([2, 2, 1]),
        spider_graph([2, 2, 2]),
        spider_graph([3, 2, 1]),
        spider_graph([3, 2, 2]),
        spider_graph([3, 3, 1]),
        spider_graph([3, 3, 2]),
        spider_graph([3, 3, 3]),
    ]),
    format_cases([
        double_spider(4, 4, 2),
        double_spider(5, 4, 1),
        double_spider(6, 3, 1),
        double_spider(7, 2, 1),
        double_spider(8, 1, 1),
    ]),
    format_cases([
        triple_spider(1, 7, 1),
        triple_spider(2, 5, 2),
        triple_spider(3, 3, 3),
        triple_spider(4, 1, 4),
        triple_spider(5, 2, 2),
    ]),
    format_cases([path_graph(n) for n in range(1, 22)]),
])

suite.add_many("05_adversarial", [
    format_cases([spider_graph([2] * 10)]),
    format_cases([spider_graph([2] * 10, list(range(20, -1, -1)))]),
    format_cases([
        (21, [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (0, 7), (7, 8), (8, 9), (3, 10)]
             + [(10, 11 + 2 * i) for i in range(5)]
             + [(11 + 2 * i, 12 + 2 * i) for i in range(5)]),
        (21, [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (0, 7), (7, 8), (8, 9), (0, 10)]
             + [(10, 11 + 2 * i) for i in range(5)]
             + [(11 + 2 * i, 12 + 2 * i) for i in range(5)]),
        (20, [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (0, 7), (7, 8), (8, 9),
              (10, 11), (11, 12), (12, 13), (10, 14), (14, 15), (15, 16), (10, 17), (17, 18), (18, 19),
              (0, 10)]),
    ]),
    format_cases([(21, [((i - 1) // 2, i) for i in range(1, 21)])]),
])

suite.random_cases(random_block, seeds=32, per_seed=12)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "k21_batch", format_cases([complete_graph(21) for _ in range(180)]))

out_graphs = []
rng_out = random.Random(20260909)
for i in range(280):
    perm = list(range(21))
    if i % 3 == 0:
        out_graphs.append(path_graph(21, perm))
    elif i % 3 == 1:
        rng_out.shuffle(perm)
        out_graphs.append(path_graph(21, perm))
    else:
        rng_out.shuffle(perm)
        out_graphs.append(spider_graph([2] * 10, perm))
suite.add("09_max_output", "max_len38", format_cases(out_graphs))

suite.add_many("10_format", [
    "2 1\n0 1\n\n\n3 2\n1 2\n0 1\n\n\n0 0\n",
    "  4   3  \n  0   1\n2   3\n1   3  \n\n  0   0  \n",
    "2 1\r\n0 1\r\n\r\n4 3\r\n0 1\r\n2 3\r\n1 3\r\n\r\n0 0\r\n",
    "1 0\n0 0\n",
])

suite.add_many("11_state", [
    format_cases([
        spider_graph([2] * 10),
        complete_graph(21),
        (1, []),
        spider_graph([3, 3, 3]),
        path_graph(21),
        (2, [(1, 0)]),
        cycle_graph(5),
        spider_graph([2] * 10, list(range(20, -1, -1))),
        spider_graph([3, 3, 2]),
        (1, []),
    ] * 4),
    format_cases([path_graph(n) for n in [1, 21, 2, 20, 3, 19, 4, 18, 5, 17]] * 3),
])

suite.add_many("12_numeric", [
    format_cases([(21, [(i, 20) for i in range(20)])]),
    format_cases([(21, [(0, 20)] + [(i, i + 1) for i in range(19)])]),
    format_cases([spider_graph([2] * 10, [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9])]),
])

long_run_graphs = []
rng_lr = random.Random(20261313)
for i in range(80):
    kind = i % 5
    perm = list(range(21))
    rng_lr.shuffle(perm)
    if kind == 0:
        long_run_graphs.append(spider_graph([2] * 10, perm))
    elif kind == 1:
        long_run_graphs.append(path_graph(21, perm))
    elif kind == 2:
        long_run_graphs.append(triple_spider(1, 7, 1, perm))
    elif kind == 3:
        long_run_graphs.append(random_tree(rng_lr, 21))
    else:
        long_run_graphs.append(complete_graph(21))
suite.add("13_long_run", "mixed_n21", format_cases(long_run_graphs))

extreme_graphs = [spider_graph([2] * 10, list(range(20, -1, -1))) for _ in range(40)] + [complete_graph(21) for _ in range(120)]
suite.add("14_extreme", "spiders_and_k21", format_cases(extreme_graphs))

suite.add("15_envelope", "no_newline", "2 1\n0 1\n\n0 0", raw=True, expected="2: 0 0\n")
suite.add("15_envelope", "tabs_crlf", "04\t03\r\n00\t01\r\n02\t03\r\n01\t03\r\n\r\n00\t00\r\n", raw=True, expected="4: 1 3 3 1\n")
suite.add("15_envelope", "eof_no_zero", "1 0\n\n3 2\n0 1\n1 2\n", raw=True, expected="1: 0\n2: 1 1\n")

suite.add("16_recursion", "deepest_chain_p21", format_cases([path_graph(21), path_graph(21, list(range(20, -1, -1)))]))
suite.add("17_memory", "full_2p21_state_space", format_cases([spider_graph([2] * 10) for _ in range(12)]))
suite.skip("18_precision", "The statement uses only exact integers for tree counts and identifiers with no floating-point values.")
suite.skip("19_collision", "The solution indexes flat arrays by bitmask and degree without using any hash table or key hashing.")
suite.add("20_heuristic_trap", "greedy_and_tree_traps", format_cases([
    (4, [(0, 1), (2, 3), (1, 3)]),
    spider_graph([2, 2, 2]),
    spider_graph([3, 3, 2]),
    spider_graph([3, 3, 3]),
    (6, [(0, 1), (1, 2), (2, 3), (2, 4), (2, 5)]),
    cycle_graph(4),
]))

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--trace":
    print(trace_sample_tree())
    raise SystemExit(0)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
