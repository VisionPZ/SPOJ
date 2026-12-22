#!/usr/bin/env python3
from __future__ import annotations

import heapq
import itertools
import random
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

INT64_MAX = (1 << 63) - 1
BC_MAX = (1 << 31) - 1
MAX_TOTAL_WEAPONS = 999_999

SAMPLE_INPUT = """2
3
1 1
1
2 2
2 1
1
3 1
1 1
0
3
1 1
1
2 2
1 1
1
3 1
2 1
0
"""


class RatioKey:
    __slots__ = ("b", "c", "node")

    def __init__(self, b: int, c: int, node: int) -> None:
        self.b = b
        self.c = c
        self.node = node

    def __lt__(self, other: "RatioKey") -> bool:
        lhs = self.b * other.c
        rhs = other.b * self.c
        if lhs != rhs:
            return lhs < rhs
        return self.node < other.node


def parse_input(text: str):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        benefits = [0] * (n + 1)
        costs = [0] * (n + 1)
        adj = [[] for _ in range(n + 1)]
        for u in range(1, n + 1):
            benefits[u] = int(tokens[pos])
            costs[u] = int(tokens[pos + 1])
            p = int(tokens[pos + 2])
            pos += 3
            merged = {}
            for _ in range(p):
                v = int(tokens[pos])
                amt = int(tokens[pos + 1])
                pos += 2
                if amt > 0:
                    merged[v] = merged.get(v, 0) + amt
            adj[u] = list(merged.items())
        cases.append((n, benefits, costs, adj))
    assert pos == len(tokens), f"leftover tokens: {pos} vs {len(tokens)}"
    return cases


def solve_compressed_oracle(n: int, benefits, costs, adj) -> int:
    copies = [0] * (n + 1)
    copies[1] = 1
    order = [1]
    idx = 0
    while idx < len(order):
        u = order[idx]
        idx += 1
        for v, amt in adj[u]:
            copies[v] = copies[u] * amt
            order.append(v)

    blocks = [[] for _ in range(n + 1)]
    sub_val = [0] * (n + 1)
    block_id = 0

    for u in reversed(order):
        cur_b = benefits[u]
        cur_c = costs[u]
        ans = 0
        pq = []
        for v, amt in adj[u]:
            ans += amt * sub_val[v]
            pairs = amt * (amt - 1) // 2
            for vb, vc in blocks[v]:
                if pairs:
                    ans += pairs * vb * vc
                block_id += 1
                heapq.heappush(pq, RatioKey(amt * vb, amt * vc, block_id))
        if u == 1:
            while pq:
                item = heapq.heappop(pq)
                ans += item.b * cur_c
                cur_b += item.b
                cur_c += item.c
            sub_val[1] = ans
        else:
            while pq and pq[0].b * cur_c <= cur_b * pq[0].c:
                item = heapq.heappop(pq)
                ans += item.b * cur_c
                cur_b += item.b
                cur_c += item.c
            block_id += 1
            heapq.heappush(pq, RatioKey(cur_b, cur_c, block_id))
            blocks[u] = [(it.b, it.c) for it in pq]
            sub_val[u] = ans

    result = sub_val[1]
    assert 0 <= result <= INT64_MAX, f"answer overflow: {result}"
    return result


def expand_tree(n: int, benefits, costs, adj):
    node_b = [0, benefits[1]]
    node_c = [0, costs[1]]
    parent = [0, 0]
    queue = [(1, 1)]
    qi = 0
    while qi < len(queue):
        orig_u, exp_u = queue[qi]
        qi += 1
        for orig_v, amt in adj[orig_u]:
            for _ in range(amt):
                exp_v = len(node_b)
                node_b.append(benefits[orig_v])
                node_c.append(costs[orig_v])
                parent.append(exp_u)
                queue.append((orig_v, exp_v))
    return len(node_b) - 1, node_b, node_c, parent


def solve_dsu_expanded_oracle(n: int, benefits, costs, adj) -> int:
    m, node_b, node_c, parent = expand_tree(n, benefits, costs, adj)
    dsu = list(range(m + 1))
    b = node_b[:]
    c = node_c[:]
    alive = [True] * (m + 1)
    ver = [0] * (m + 1)
    ans = 0

    def find(x: int) -> int:
        root = x
        while dsu[root] != root:
            root = dsu[root]
        while dsu[x] != root:
            nxt = dsu[x]
            dsu[x] = root
            x = nxt
        return root

    pq = []
    for u in range(2, m + 1):
        heapq.heappush(pq, (Fraction(b[u], c[u]), u, 0))

    merges = 0
    while merges < m - 1:
        _, u, v = heapq.heappop(pq)
        if not alive[u] or v != ver[u]:
            continue
        p = find(parent[u])
        ans += b[u] * c[p]
        b[p] += b[u]
        c[p] += c[u]
        dsu[u] = p
        alive[u] = False
        merges += 1
        if p != 1:
            ver[p] += 1
            heapq.heappush(pq, (Fraction(b[p], c[p]), p, ver[p]))
    return ans


def solve_brute_oracle(n: int, benefits, costs, adj) -> int:
    m, node_b, node_c, parent = expand_tree(n, benefits, costs, adj)
    children = [[] for _ in range(m + 1)]
    for u in range(2, m + 1):
        children[parent[u]].append(u)
    rem_deg = [len(children[u]) for u in range(m + 1)]
    avail = [u for u in range(1, m + 1) if rem_deg[u] == 0]
    best = 0
    total_c = sum(node_c[1:])

    def dfs(elapsed: int, util: int, ready: list[int]) -> None:
        nonlocal best
        if not ready:
            if util > best:
                best = util
            return
        for i in range(len(ready)):
            u = ready[i]
            nxt_ready = ready[:i] + ready[i + 1:]
            nxt_elapsed = elapsed + node_c[u]
            nxt_util = util + node_b[u] * (total_c - nxt_elapsed)
            pu = parent[u]
            if pu != 0:
                rem_deg[pu] -= 1
                if rem_deg[pu] == 0:
                    nxt_ready.append(pu)
            dfs(nxt_elapsed, nxt_util, nxt_ready)
            if pu != 0:
                rem_deg[pu] += 1

    dfs(0, 0, avail)
    return best


def oracle(text: str) -> str:
    cases = parse_input(text)
    out_lines = []
    for i, (n, benefits, costs, adj) in enumerate(cases, 1):
        ans = solve_compressed_oracle(n, benefits, costs, adj)
        out_lines.append(f"Case #{i}: {ans}")
    return "\n".join(out_lines) + "\n"


def format_case(n: int, benefits, costs, adj) -> str:
    parts = [str(n)]
    for u in range(1, n + 1):
        parts.append(f"{benefits[u]} {costs[u]}")
        reqs = adj[u]
        parts.append(str(len(reqs)))
        for v, amt in reqs:
            parts.append(f"{v} {amt}")
    return "\n".join(parts)


def make_input(case_strs: list[str]) -> str:
    return str(len(case_strs)) + "\n" + "\n".join(case_strs) + "\n"


def total_copies(n: int, adj) -> int:
    copies = [0] * (n + 1)
    copies[1] = 1
    q = [1]
    i = 0
    while i < len(q):
        u = q[i]
        i += 1
        for v, amt in adj[u]:
            copies[v] = copies[u] * amt
            q.append(v)
    return sum(copies)


def make_random_case(rng: random.Random, max_n: int, max_bc: int,
                     max_total_m: int = 50_000, allow_disconnected: bool = False,
                     allow_dup_edges: bool = False):
    n = rng.randint(1, max_n)
    tree_n = n if not allow_disconnected or n <= 2 else rng.randint(1, n)
    parent = [0] * (n + 1)
    children = [[] for _ in range(n + 1)]
    for u in range(2, tree_n + 1):
        shape = rng.randint(0, 3)
        if shape == 0:
            p = 1
        elif shape == 1:
            p = u - 1
        else:
            p = rng.randint(1, u - 1)
        parent[u] = p
        children[p].append(u)

    sub_unit = [1] * (n + 1)
    for u in range(tree_n, 0, -1):
        for v in children[u]:
            sub_unit[u] += sub_unit[v]

    copies = [0] * (n + 1)
    copies[1] = 1
    adj = [[] for _ in range(n + 1)]
    used_total = sub_unit[1]
    order = [1]
    qi = 0
    while qi < len(order):
        u = order[qi]
        qi += 1
        for v in children[u]:
            unit_cost = copies[u] * sub_unit[v]
            rem = max_total_m - used_total
            max_extra = max(0, rem // unit_cost) if unit_cost > 0 else 0
            if max_extra == 0:
                a = 1
            else:
                pick = rng.randint(0, 3)
                if pick == 0:
                    a = 1
                elif pick == 1:
                    a = 1 + rng.randint(0, min(5, max_extra))
                else:
                    a = 1 + rng.randint(0, min(20, max_extra))
            used_total += (a - 1) * unit_cost
            copies[v] = copies[u] * a
            order.append(v)
            if allow_dup_edges and a >= 2 and rng.randint(0, 2) == 0:
                a1 = rng.randint(1, a - 1)
                adj[u].append((v, a1))
                adj[u].append((v, a - a1))
            else:
                adj[u].append((v, a))

    if allow_disconnected and tree_n < n:
        rem_nodes = list(range(tree_n + 1, n + 1))
        for i, u in enumerate(rem_nodes):
            if i == 0 and len(rem_nodes) >= 2 and rng.randint(0, 1) == 0:
                adj[u].append((rem_nodes[1], rng.randint(1, 1000)))
            elif i > 0 and rng.randint(0, 1) == 0:
                adj[u].append((rem_nodes[i - 1], rng.randint(1, 1000)))

    total_m = sum(copies)
    assert total_m < 1_000_000
    safe_bc = max(1, min(max_bc, int((INT64_MAX // 2) ** 0.5 // max(1, total_m))))
    benefits = [0] + [rng.randint(1, safe_bc) for _ in range(n)]
    costs = [0] + [rng.randint(1, safe_bc) for _ in range(n)]
    if allow_disconnected and tree_n < n:
        for u in range(tree_n + 1, n + 1):
            benefits[u] = rng.randint(1, BC_MAX)
            costs[u] = rng.randint(1, BC_MAX)
    return n, benefits, costs, adj


def make_chain_case(n: int, b_fn, c_fn, a_fn=lambda i: 1):
    benefits = [0] + [b_fn(i) for i in range(1, n + 1)]
    costs = [0] + [c_fn(i) for i in range(1, n + 1)]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, n):
        adj[i].append((i + 1, a_fn(i)))
    return n, benefits, costs, adj


def make_star_case(n: int, b_fn, c_fn, a_fn=lambda i: 1):
    benefits = [0] + [b_fn(i) for i in range(1, n + 1)]
    costs = [0] + [c_fn(i) for i in range(1, n + 1)]
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        adj[1].append((i, a_fn(i)))
    return n, benefits, costs, adj


def build_max_input_case(rng: random.Random, num_large: int, num_small: int) -> str:
    cases = []
    for k in range(num_large):
        n = 1000
        adj = [[] for _ in range(n + 1)]
        mode = k % 4
        if mode == 0:
            for i in range(1, n):
                adj[i].append((i + 1, 1))
            benefits = [0] + [rng.randint(1, 2_000_000) for _ in range(n)]
            costs = [0] + [rng.randint(1, 2_000_000) for _ in range(n)]
        elif mode == 1:
            for i in range(2, n + 1):
                adj[1].append((i, 100 if i % 10 == 0 else 1))
            benefits = [0] + [rng.randint(1, 200_000) for _ in range(n)]
            costs = [0] + [rng.randint(1, 200_000) for _ in range(n)]
        elif mode == 2:
            for i in range(2, n + 1):
                p = rng.randint(1, i - 1)
                adj[p].append((i, 1))
            benefits = [0] + [rng.randint(1, 1_500_000) for _ in range(n)]
            costs = [0] + [rng.randint(1, 1_500_000) for _ in range(n)]
        else:
            for i in range(2, n + 1):
                p = i // 2
                adj[p].append((i, 2 if i <= 255 else 1))
            benefits = [0] + [rng.randint(1, 10_000) for _ in range(n)]
            costs = [0] + [rng.randint(1, 10_000) for _ in range(n)]
        cases.append(format_case(n, benefits, costs, adj))
    for _ in range(num_small):
        n, b, c, adj = make_random_case(rng, 10, 1000, max_total_m=200)
        cases.append(format_case(n, b, c, adj))
    return make_input(cases)


def build_max_output_case() -> str:
    cases = []
    for k in range(800):
        b1 = 1
        c1 = 1
        b2 = 2_000_000_000 - (k % 1000)
        c2 = 2_000_000_000 - ((k * 7) % 1000)
        b3 = 1_500_000_000 - (k % 500)
        c3 = 1_500_000_000 - ((k * 3) % 500)
        adj = [[], [(2, 1)], [(3, 1)], []]
        cases.append(format_case(3, [0, b1, b2, b3], [0, c1, c2, c3], adj))
    return make_input(cases)


def build_trace() -> str:
    lines = []
    for idx, (n, benefits, costs, adj) in enumerate(parse_input(SAMPLE_INPUT), 1):
        lines.append(f"Sample #{idx}:")
        copies = [0] * (n + 1)
        copies[1] = 1
        order = [1]
        i = 0
        while i < len(order):
            u = order[i]
            i += 1
            for v, amt in adj[u]:
                copies[v] = copies[u] * amt
                order.append(v)
        blocks = [[] for _ in range(n + 1)]
        sub_val = [0] * (n + 1)
        for u in reversed(order):
            cur_b, cur_c = benefits[u], costs[u]
            ans = 0
            pq = []
            for v, amt in adj[u]:
                ans += amt * sub_val[v]
                pairs = amt * (amt - 1) // 2
                for vb, vc in blocks[v]:
                    if pairs:
                        ans += pairs * vb * vc
                        lines.append(
                            f"  node {u} scales child {v} block ({vb},{vc}) x{amt}: "
                            f"+{pairs}*{vb}*{vc} = +{pairs * vb * vc}"
                        )
                    pq.append((amt * vb, amt * vc))
            pq.sort(key=lambda x: Fraction(x[0], x[1]))
            if u == 1:
                while pq:
                    tb, tc = pq.pop(0)
                    add = tb * cur_c
                    ans += add
                    lines.append(
                        f"  root 1 drains ({tb},{tc}) before ({cur_b},{cur_c}): +{add}"
                    )
                    cur_b += tb
                    cur_c += tc
                lines.append(f"  => Case #{idx}: {ans}")
            else:
                while pq and pq[0][0] * cur_c <= cur_b * pq[0][1]:
                    tb, tc = pq.pop(0)
                    add = tb * cur_c
                    ans += add
                    lines.append(
                        f"  node {u} absorbs ({tb},{tc}) into ({cur_b},{cur_c}): +{add}"
                    )
                    cur_b += tb
                    cur_c += tc
                pq.append((cur_b, cur_c))
                blocks[u] = pq
                lines.append(
                    f"  node {u} exposes {pq}, internal={ans}"
                )
            sub_val[u] = ans
    return "\n".join(lines)


def build_suite() -> Suite:
    suite = Suite(
        "QB",
        oracle,
        HERE,
        level=2,
        max_input_bytes=1_500_000,
        max_output_bytes=24_000,
    )

    suite.sample(SAMPLE_INPUT)
    for n, b, c, adj in parse_input(SAMPLE_INPUT):
        got_comp = solve_compressed_oracle(n, b, c, adj)
        got_dsu = solve_dsu_expanded_oracle(n, b, c, adj)
        got_brute = solve_brute_oracle(n, b, c, adj)
        assert got_comp == got_dsu == got_brute

    suite.add("02_tiny", "single", make_input([format_case(1, [0, 1], [0, 1], [[], []])]))
    suite.add("02_tiny", "single_max", make_input([format_case(1, [0, BC_MAX], [0, BC_MAX], [[], []])]))
    suite.add("02_tiny", "two_chain_a1", make_input([format_case(2, [0, 3, 5], [0, 2, 7], [[], [(2, 1)], []])]))
    suite.add("02_tiny", "two_chain_a2", make_input([format_case(2, [0, 3, 5], [0, 2, 7], [[], [(2, 2)], []])]))
    suite.add("02_tiny", "dup_req_lines", make_input(["3\n1 1\n2\n2 1\n2 2\n2 3\n1\n3 1\n4 2\n0"]))
    suite.add("02_tiny", "unused_weapon", make_input(["3\n5 2\n1\n2 2\n3 4\n0\n2147483647 2147483647\n0"]))
    suite.add("02_tiny", "unused_cycle", make_input(["4\n2 3\n1\n2 1\n5 1\n0\n10 10\n1\n4 1000000\n10 10\n1\n3 1000000"]))
    suite.add("02_tiny", "dup_multi_cases", make_input([
        format_case(1, [0, 7], [0, 9], [[], []]),
        format_case(2, [0, 1, 2147483647], [0, 2147483647, 1], [[], [(2, 1)], []]),
        format_case(2, [0, 2147483647, 1], [0, 1, 2147483647], [[], [(2, 1)], []]),
    ]))

    for name, case_str in [
        ("max_a_leaf", format_case(2, [0, 1, 1], [0, 1, 1], [[], [(2, 999_998)], []])),
        ("max_a_three", format_case(3, [0, 1, 2, 3], [0, 2, 1, 2], [[], [(2, 333_332)], [(3, 2)], []])),
        ("max_bc_leaf", format_case(2, [0, 1, BC_MAX], [0, BC_MAX, 1], [[], [(2, 1)], []])),
        ("max_bc_pair", format_case(3, [0, 1, BC_MAX, BC_MAX], [0, 1, BC_MAX, BC_MAX], [[], [(2, 1)], [(3, 1)], []])),
        ("max_n_chain", format_case(*make_chain_case(1000, lambda i: i, lambda i: 1001 - i))),
        ("max_n_star", format_case(*make_star_case(1000, lambda i: 1001 - i, lambda i: i))),
        ("max_n_star_high_a", format_case(*make_star_case(1000, lambda i: 2, lambda i: 3, lambda i: 999))),
    ]:
        suite.add("03_boundary", name, make_input([case_str]))

    suite.add("04_structured", "inc_ratio_chain", make_input([format_case(*make_chain_case(200, lambda i: i, lambda i: 1))]))
    suite.add("04_structured", "dec_ratio_chain", make_input([format_case(*make_chain_case(200, lambda i: 201 - i, lambda i: 1))]))
    suite.add("04_structured", "alt_ratio_chain", make_input([format_case(*make_chain_case(200, lambda i: 1000 if i % 2 == 0 else 1, lambda i: 1))]))
    suite.add("04_structured", "all_equal_ratio", make_input([format_case(*make_star_case(300, lambda i: 2 * i, lambda i: 3 * i, lambda i: 1 + (i % 5)))]))
    suite.add("04_structured", "binary_tree", make_input([format_case(
        511,
        [0] + [1 + (i * 37) % 100 for i in range(1, 512)],
        [0] + [1 + (i * 53) % 100 for i in range(1, 512)],
        [[], *[[(2 * i, 2 if i <= 63 else 1), (2 * i + 1, 2 if i <= 63 else 1)] if 2 * i + 1 <= 511 else [] for i in range(1, 512)]],
    )]))
    cater_adj = [[] for _ in range(501)]
    for i in range(1, 250):
        cater_adj[i].append((i + 1, 1))
        cater_adj[i].append((250 + i, 1 + (i % 10)))
    suite.add("04_structured", "caterpillar", make_input([format_case(
        500,
        [0] + [1 + (i * 19) % 500 for i in range(1, 501)],
        [0] + [1 + (i * 23) % 500 for i in range(1, 501)],
        cater_adj,
    )]))

    adv_pow2_adj = [[] for _ in range(21)]
    for i in range(1, 20):
        adv_pow2_adj[i].append((i + 1, 2))
    suite.add("05_adversarial", "pow2_chain", make_input([format_case(
        20,
        [0] + [1 + (i % 7) * 2 for i in range(1, 21)],
        [0] + [1 + ((i * 3) % 7) * 2 for i in range(1, 21)],
        adv_pow2_adj,
    )]))
    adv_pow3_adj = [[] for _ in range(14)]
    for i in range(1, 13):
        adv_pow3_adj[i].append((i + 1, 3))
    suite.add("05_adversarial", "pow3_chain", make_input([format_case(
        13,
        [0] + [15 - i if i % 2 == 0 else i for i in range(1, 14)],
        [0] + [1 + (i % 5) for i in range(1, 14)],
        adv_pow3_adj,
    )]))
    suite.add("05_adversarial", "cascade_merge", make_input([format_case(*make_chain_case(
        1000,
        lambda i: 100000 if i == 1 else (1 if i == 1000 else 1001 - i),
        lambda i: 1 if i == 1 else 1000,
    ))]))
    suite.add("05_adversarial", "near_unit_ratios", make_input([format_case(*make_chain_case(
        1000,
        lambda i: 1000 + i,
        lambda i: 1000 + i + 1,
    ))]))
    heap_adv_adj = [[] for _ in range(1001)]
    for i in range(2, 1001):
        heap_adv_adj[1 + (i % 17)].append((i, 1 + (i % 3)))
    heap_adv_adj[1] = [(i, 1) for i in range(2, 18)] + heap_adv_adj[1]
    seen_child = set()
    clean_adv_adj = [[] for _ in range(1001)]
    for u in range(1, 1001):
        for v, a in heap_adv_adj[u]:
            if v != u and v not in seen_child:
                seen_child.add(v)
                clean_adv_adj[u].append((v, a))
    suite.add("05_adversarial", "wide_merge_tree", make_input([format_case(
        1000,
        [0] + [1 + (i * 97) % 1000 for i in range(1, 1001)],
        [0] + [1 + (i * 193) % 1000 for i in range(1, 1001)],
        clean_adv_adj,
    )]))

    rng_check = random.Random(424242)
    for _ in range(120):
        n, b, c, adj = make_random_case(rng_check, 6, 12, max_total_m=8, allow_disconnected=True, allow_dup_edges=True)
        n, b, c, adj = parse_input(make_input([format_case(n, b, c, adj)]))[0]
        c_ans = solve_compressed_oracle(n, b, c, adj)
        d_ans = solve_dsu_expanded_oracle(n, b, c, adj)
        assert c_ans == d_ans, f"dsu mismatch {c_ans} vs {d_ans}"
        if total_copies(n, adj) <= 8:
            br_ans = solve_brute_oracle(n, b, c, adj)
            assert c_ans == br_ans, f"brute mismatch {c_ans} vs {br_ans}"
    for _ in range(120):
        n, b, c, adj = make_random_case(rng_check, 40, 1000, max_total_m=800, allow_disconnected=True, allow_dup_edges=True)
        n, b, c, adj = parse_input(make_input([format_case(n, b, c, adj)]))[0]
        c_ans = solve_compressed_oracle(n, b, c, adj)
        d_ans = solve_dsu_expanded_oracle(n, b, c, adj)
        assert c_ans == d_ans, f"dsu mismatch {c_ans} vs {d_ans}"

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        items = []
        for j in range(12):
            if j < 4:
                n, b, c, adj = make_random_case(rng, 10, 100, max_total_m=200, allow_disconnected=True, allow_dup_edges=True)
            elif j < 9:
                n, b, c, adj = make_random_case(rng, 80, 10_000, max_total_m=10_000, allow_disconnected=True, allow_dup_edges=True)
            else:
                n, b, c, adj = make_random_case(rng, 300, 100_000, max_total_m=200_000, allow_disconnected=False, allow_dup_edges=True)
            items.append(format_case(n, b, c, adj))
        return make_input(items)

    suite.random_cases(make_random_block, seeds=36, per_seed=12)

    def make_exhaustive():
        ex_list = []
        for mask_idx, (p2, p3, b1, b2, b3, a2, a3) in enumerate(itertools.product(
            [1], [1, 2], [1, 2], [1, 2], [1, 2], [1, 2], [1, 2]
        )):
            adj = [[], [], [], []]
            adj[p2].append((2, a2))
            adj[p3].append((3, a3))
            b = [0, b1, b2, b3]
            c = [0, 3 - b1, 3 - b2, 3 - b3]
            c_ans = solve_compressed_oracle(3, b, c, adj)
            br_ans = solve_brute_oracle(3, b, c, adj)
            assert c_ans == br_ans
            if mask_idx < 16:
                ex_list.append((f"n3_{mask_idx:02d}", make_input([format_case(3, b, c, adj)])))
        return ex_list

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "mixed_max", build_max_input_case(random.Random(888001), 75, 125))
    suite.add("09_max_output", "eight_hundred_big", build_max_output_case())

    suite.add(
        "10_format",
        "whitespace_mix",
        "  2  \n\n  3   \n 1   1\n\n 1\n  2   2 \n2 1 \n 1\n 3   1\n 1   1\n 0 \n\n"
        "3\n1 1\n 1 \n2   2\n1   1\n1\n3   1\n2   1\n0\n",
    )

    state_items = []
    for k in range(20):
        if k % 2 == 0:
            state_items.append(format_case(*make_chain_case(
                500, lambda i: 1 + (i * 13) % 1000, lambda i: 1 + (i * 29) % 1000
            )))
        else:
            state_items.append(format_case(1, [0, k + 1], [0, k + 2], [[], []]))
    suite.add("11_state", "big_small_alternation", make_input(state_items))

    suite.add("12_numeric", "near_i64_max", make_input([
        format_case(2, [0, 1, 2_147_483_647], [0, 2_147_483_647, 1], [[], [(2, 1)], []]),
        format_case(3, [0, 1, 2_000_000_000, 2_000_000_000], [0, 1_500_000_000, 1_000_000_000, 1], [[], [(2, 1)], [(3, 1)], []]),
        format_case(3, [0, 1, 2_000_000, 2_000_000], [0, 1, 2_000_000, 2_000_000], [[], [(2, 1000)], [(3, 1)], []]),
        format_case(2, [0, 1, 1], [0, 1, 1], [[], [(2, 999_998)], []]),
        format_case(4, [0, 1, 1000, 1000, 1000], [0, 1, 1000, 1000, 1000], [[], [(2, 500)], [(3, 4)], [(4, 499)], []]),
    ]))

    long_rng = random.Random(131313)
    long_cases = []
    for k in range(250):
        if k < 30:
            n, b, c, adj = make_random_case(long_rng, 1000, 200_000, max_total_m=50_000)
        else:
            n, b, c, adj = make_random_case(long_rng, 40, 10_000, max_total_m=5_000)
        long_cases.append(format_case(n, b, c, adj))
    suite.add("13_long_run", "many_cases", make_input(long_cases))

    ext_adj = [[] for _ in range(1001)]
    for i in range(1, 500):
        ext_adj[i].append((i + 1, 1))
    ext_adj[500].append((501, 1000))
    for i in range(501, 1000):
        ext_adj[i].append((i + 1, 1))
    suite.add("14_extreme", "max_n_and_max_copies", make_input([format_case(
        1000,
        [0] + [1 + (i * 1009) % 8_000 for i in range(1, 1001)],
        [0] + [1 + (i * 1013) % 8_000 for i in range(1, 1001)],
        ext_adj,
    )]))

    envelope_raw = (
        "002\r\n"
        "\t0003  \r\n"
        " 1\t01\r\n"
        "01\r\n"
        "2 2   \r\n"
        "2 1\r\n"
        "1\r\n"
        "03 01\r\n"
        "1\t1\r\n"
        "0\r\n"
        "3\r\n"
        "1 1\r\n"
        "1\r\n"
        "2 2\r\n"
        "1 1\r\n"
        "1\r\n"
        "3 1\r\n"
        "2 1\r\n"
        "0"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_raw,
              expected=oracle(envelope_raw), raw=True)

    suite.add("16_recursion", "deep_chain_inc", make_input([format_case(*make_chain_case(1000, lambda i: i, lambda i: 1))]))
    suite.add("16_recursion", "deep_chain_dec", make_input([format_case(*make_chain_case(1000, lambda i: 1001 - i, lambda i: 1))]))

    mem_rng = random.Random(171717)
    suite.add("17_memory", "many_max_n", build_max_input_case(mem_rng, 40, 20))

    p_b1 = 2_000_000_000
    p_c1 = 1_999_999_999
    p_b2 = 1_999_999_997
    p_c2 = 1_999_999_996
    suite.add("18_precision", "u128_ratio_close", make_input([
        format_case(4, [0, 1, p_b1, p_b2, 1], [0, 1, p_c1, p_c2, 1], [[], [(2, 1), (3, 1)], [(4, 1)], [], []]),
        format_case(
            5,
            [0, 1, 1_000_000_000, 1_000_000_001, 1_000_000_000, 1_000_000_001],
            [0, 1, 999_999_999, 1_000_000_000, 999_999_999, 1_000_000_000],
            [[], [(2, 1), (4, 1)], [(3, 1)], [], [(5, 1)], []],
        ),
        format_case(
            3,
            [0, 1, 1_000_000, 1_000_000],
            [0, 1_000_000, 1_000_000, 1_000_001],
            [[], [(2, 1), (3, 1)], [], []],
        ),
    ]))

    suite.skip(
        "19_collision",
        "Weapons are dense integer indices from 1 to N with no hashing or arbitrary keys required.",
    )

    trap_cases = [
        format_case(3, [0, 1, 2, 1], [0, 1, 1, 1], [[], [(2, 2)], [(3, 1)], []]),
        format_case(3, [0, 1, 1, 2], [0, 1, 1, 1], [[], [(2, 2)], [(3, 1)], []]),
        format_case(4, [0, 1, 1, 100, 50], [0, 1, 10, 1, 1], [[], [(2, 1), (4, 1)], [(3, 1)], [], []]),
        format_case(4, [0, 100, 1, 5, 2], [0, 1, 1, 1, 1], [[], [(2, 3), (4, 1)], [(3, 1)], [], []]),
        format_case(4, [0, 1, 3, 2, 4], [0, 1, 2, 1, 2], [[], [(2, 2), (3, 2)], [(4, 1)], [], []]),
        format_case(5, [0, 1, 2, 10, 1, 5], [0, 1, 5, 1, 1, 2], [[], [(2, 2), (4, 2)], [(3, 1)], [], [(5, 1)], []]),
        format_case(3, [0, 1, 1000, 1000], [0, 1000, 1, 1], [[], [(2, 1), (3, 1)], [], []]),
    ]
    for tc in trap_cases:
        parsed = parse_input(make_input([tc]))[0]
        assert solve_compressed_oracle(*parsed) == solve_dsu_expanded_oracle(*parsed)
    suite.add("20_heuristic_trap", "greedy_traps", make_input(trap_cases))

    return suite


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(build_trace())
        return
    suite = build_suite()
    report = suite.write()
    print(f"generated {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}B, "
          f"max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
