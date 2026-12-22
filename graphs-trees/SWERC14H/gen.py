#!/usr/bin/env python3
"""Generate and verify the level-2 hard-case suite for SPOJ SWERC14H."""
from __future__ import annotations

import heapq
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**40
MAX_INPUT_BYTES = 195000
MAX_OUTPUT_BYTES = 13


def parse_case(text: str):
    tokens = [int(tok) for tok in text.split()]
    idx = 0
    bank_count = tokens[idx]
    edge_count = tokens[idx + 1]
    start_bank = tokens[idx + 2]
    dest_bank = tokens[idx + 3]
    idx += 4
    edges = []
    for _ in range(edge_count):
        first_bank = tokens[idx]
        second_bank = tokens[idx + 1]
        fee = tokens[idx + 2]
        idx += 3
        edges.append((first_bank, second_bank, fee))
    swerc_count = tokens[idx]
    idx += 1
    is_swerc = [False] * (bank_count + 1)
    for _ in range(swerc_count):
        is_swerc[tokens[idx]] = True
        idx += 1
    return bank_count, start_bank, dest_bank, edges, is_swerc


def _dijkstra_swerc(bank_count, start_bank, dest_bank, swerc_adj, f_num, f_den, mode):
    if mode == "zero":
        dist = [(INF, INF)] * (bank_count + 1)
        dist[start_bank] = (0, 0)
        heap = [(0, 0, start_bank)]
        while heap:
            cost, hops, node = heapq.heappop(heap)
            if (cost, hops) != dist[node]:
                continue
            if node == dest_bank:
                return cost, hops
            for nxt, edge_cost in swerc_adj[node]:
                cand = (cost + edge_cost, hops + 1)
                if cand < dist[nxt]:
                    dist[nxt] = cand
                    heapq.heappush(heap, (cand[0], cand[1], nxt))
        return None
    if mode == "inf":
        dist = [(INF, INF)] * (bank_count + 1)
        dist[start_bank] = (0, 0)
        heap = [(0, 0, start_bank)]
        while heap:
            hops, cost, node = heapq.heappop(heap)
            if (hops, cost) != dist[node]:
                continue
            if node == dest_bank:
                return cost, hops
            for nxt, edge_cost in swerc_adj[node]:
                cand = (hops + 1, cost + edge_cost)
                if cand < dist[nxt]:
                    dist[nxt] = cand
                    heapq.heappush(heap, (cand[0], cand[1], nxt))
        return None
    dist = [INF] * (bank_count + 1)
    hops_at = [0] * (bank_count + 1)
    dist[start_bank] = 0
    heap = [(0, 0, start_bank)]
    while heap:
        val, hops, node = heapq.heappop(heap)
        if val != dist[node] or hops != hops_at[node]:
            continue
        if node == dest_bank:
            base_cost = (val - hops * f_num) // f_den
            return base_cost, hops
        for nxt, edge_cost in swerc_adj[node]:
            nval = val + edge_cost * f_den + f_num
            nhops = hops + 1
            if nval < dist[nxt] or (nval == dist[nxt] and nhops < hops_at[nxt]):
                dist[nxt] = nval
                hops_at[nxt] = nhops
                heapq.heappush(heap, (nval, nhops, nxt))
    return None


def _dijkstra_comp(bank_count, start_bank, dest_bank, full_adj, is_swerc, f_num, f_den, mode):
    size = (bank_count + 1) * 2
    target = dest_bank * 2 + 1
    start = start_bank * 2
    if mode == "zero":
        dist = [(INF, INF)] * size
        dist[start] = (0, 0)
        heap = [(0, 0, start)]
        while heap:
            cost, hops, state = heapq.heappop(heap)
            if (cost, hops) != dist[state]:
                continue
            if state == target:
                return cost, hops
            node = state >> 1
            used_comp = state & 1
            for nxt, edge_cost in full_adj[node]:
                nstate = nxt * 2 + (1 if (used_comp or not is_swerc[nxt]) else 0)
                cand = (cost + edge_cost, hops + 1)
                if cand < dist[nstate]:
                    dist[nstate] = cand
                    heapq.heappush(heap, (cand[0], cand[1], nstate))
        return None
    if mode == "inf":
        dist = [(INF, INF)] * size
        dist[start] = (0, 0)
        heap = [(0, 0, start)]
        while heap:
            hops, cost, state = heapq.heappop(heap)
            if (hops, cost) != dist[state]:
                continue
            if state == target:
                return cost, hops
            node = state >> 1
            used_comp = state & 1
            for nxt, edge_cost in full_adj[node]:
                nstate = nxt * 2 + (1 if (used_comp or not is_swerc[nxt]) else 0)
                cand = (hops + 1, cost + edge_cost)
                if cand < dist[nstate]:
                    dist[nstate] = cand
                    heapq.heappush(heap, (cand[0], cand[1], nstate))
        return None
    dist = [INF] * size
    hops_at = [0] * size
    dist[start] = 0
    heap = [(0, 0, start)]
    while heap:
        val, hops, state = heapq.heappop(heap)
        if val != dist[state] or hops != hops_at[state]:
            continue
        if state == target:
            base_cost = (val - hops * f_num) // f_den
            return base_cost, hops
        node = state >> 1
        used_comp = state & 1
        for nxt, edge_cost in full_adj[node]:
            nstate = nxt * 2 + (1 if (used_comp or not is_swerc[nxt]) else 0)
            nval = val + edge_cost * f_den + f_num
            nhops = hops + 1
            if nval < dist[nstate] or (nval == dist[nstate] and nhops < hops_at[nstate]):
                dist[nstate] = nval
                hops_at[nstate] = nhops
                heapq.heappush(heap, (nval, nhops, nstate))
    return None


def _build_envelope(query_fn):
    left = query_fn(0, 1, "zero")
    if left is None:
        return []
    right = query_fn(0, 1, "inf")
    if left == right:
        return [left]

    lines = [left]
    stack = [(left, right)]
    while stack:
        lo_line, hi_line = stack.pop()
        if lo_line[1] == hi_line[1]:
            continue
        f_num = hi_line[0] - lo_line[0]
        f_den = lo_line[1] - hi_line[1]
        mid_line = query_fn(f_num, f_den, "exact")
        mid_val = mid_line[0] * f_den + mid_line[1] * f_num
        lo_val = lo_line[0] * f_den + lo_line[1] * f_num
        if mid_val < lo_val:
            stack.append((mid_line, hi_line))
            stack.append((lo_line, mid_line))
        else:
            lines.append(hi_line)
    return lines


def _breakpoints(lines):
    pts = []
    for i in range(len(lines) - 1):
        c1, k1 = lines[i]
        c2, k2 = lines[i + 1]
        pts.append(Fraction(c2 - c1, k1 - k2))
    return pts


def _ceil_frac(frac: Fraction) -> int:
    return -((-frac.numerator) // frac.denominator)


def _floor_frac(frac: Fraction) -> int:
    return frac.numerator // frac.denominator


def oracle(text: str) -> str:
    bank_count, start_bank, dest_bank, edges, is_swerc = parse_case(text)
    full_adj = [[] for _ in range(bank_count + 1)]
    swerc_adj = [[] for _ in range(bank_count + 1)]
    for first_bank, second_bank, fee in edges:
        full_adj[first_bank].append((second_bank, fee))
        full_adj[second_bank].append((first_bank, fee))
        if is_swerc[first_bank] and is_swerc[second_bank]:
            swerc_adj[first_bank].append((second_bank, fee))
            swerc_adj[second_bank].append((first_bank, fee))

    swerc_lines = _build_envelope(
        lambda fn, fd, mode: _dijkstra_swerc(bank_count, start_bank, dest_bank, swerc_adj, fn, fd, mode)
    )
    if not swerc_lines:
        return "Impossible\n"
    comp_lines = _build_envelope(
        lambda fn, fd, mode: _dijkstra_comp(bank_count, start_bank, dest_bank, full_adj, is_swerc, fn, fd, mode)
    )
    if not comp_lines:
        return "Infinity\n"

    swerc_pts = _breakpoints(swerc_lines)
    comp_pts = _breakpoints(comp_lines)
    cuts = sorted(set([Fraction(1, 1)] + [p for p in swerc_pts + comp_pts if p > 1]))

    si = 0
    ci = 0
    while si < len(swerc_pts) and swerc_pts[si] <= Fraction(1, 1):
        si += 1
    while ci < len(comp_pts) and comp_pts[ci] <= Fraction(1, 1):
        ci += 1

    best = 0
    for idx in range(len(cuts)):
        left_pt = cuts[idx]
        right_pt = cuts[idx + 1] if idx + 1 < len(cuts) else None
        while si < len(swerc_pts) and swerc_pts[si] <= left_pt:
            si += 1
        while ci < len(comp_pts) and comp_pts[ci] <= left_pt:
            ci += 1
        cs, ks = swerc_lines[si]
        cc, kc = comp_lines[ci]

        if right_pt is None:
            if ks < kc or (ks == kc and cs < cc):
                return "Infinity\n"
            if ks == kc:
                continue
            hi = (cc - cs - 1) // (ks - kc)
            lo = _ceil_frac(left_pt)
            if lo <= hi and hi > best:
                best = hi
        else:
            lo = _ceil_frac(left_pt)
            hi = _floor_frac(right_pt)
            if ks == kc:
                if cs >= cc:
                    continue
            elif ks < kc:
                need = ((cs - cc) // (kc - ks) + 1) if cs > cc else 1
                if need > lo:
                    lo = need
            else:
                if cc <= cs:
                    continue
                cap = (cc - cs - 1) // (ks - kc)
                if cap < hi:
                    hi = cap
            if lo <= hi and hi > best:
                best = hi

    return f"{best}\n" if best > 0 else "Impossible\n"


def brute_oracle(text: str) -> str:
    bank_count, start_bank, dest_bank, edges, is_swerc = parse_case(text)
    adj = [[] for _ in range(bank_count + 1)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    swerc_paths = []
    comp_paths = []
    visited = [False] * (bank_count + 1)

    def dfs(node, cost, hops, has_comp):
        if node == dest_bank:
            if has_comp:
                comp_paths.append((cost, hops))
            else:
                swerc_paths.append((cost, hops))
            return
        for nxt, w in adj[node]:
            if not visited[nxt]:
                visited[nxt] = True
                dfs(nxt, cost + w, hops + 1, has_comp or not is_swerc[nxt])
                visited[nxt] = False

    visited[start_bank] = True
    dfs(start_bank, 0, 0, False)

    if not swerc_paths:
        return "Impossible\n"
    if not comp_paths:
        return "Infinity\n"
    best = 0
    for cs, ks in swerc_paths:
        lo = 1
        hi = 10**30
        for cc, kc in comp_paths:
            if kc > ks:
                if cs > cc:
                    lo = max(lo, (cs - cc) // (kc - ks) + 1)
            elif kc < ks:
                if cc <= cs:
                    hi = 0
                    break
                hi = min(hi, (cc - cs - 1) // (ks - kc))
            else:
                if cc <= cs:
                    hi = 0
                    break
        if lo <= hi:
            if hi == 10**30:
                return "Infinity\n"
            best = max(best, hi)
    return f"{best}\n" if best > 0 else "Impossible\n"


def fmt(bank_count, edges, start_bank, dest_bank, swerc_ids):
    lines = [f"{bank_count} {len(edges)} {start_bank} {dest_bank}"]
    for u, v, w in edges:
        lines.append(f"{u} {v} {w}")
    lines.append(str(len(swerc_ids)))
    lines.append(" ".join(str(x) for x in swerc_ids))
    return "\n".join(lines) + "\n"


SAMPLE1 = (
    "6 8 1 6\n"
    "1 2 5\n"
    "1 3 1\n"
    "2 6 6\n"
    "2 3 6\n"
    "4 2 3\n"
    "3 4 1\n"
    "4 5 1\n"
    "5 6 1\n"
    "5\n"
    "1 3 6 5 4\n"
)
SAMPLE2 = (
    "3 3 1 2\n"
    "1 2 6\n"
    "1 3 2\n"
    "2 3 3\n"
    "2\n"
    "1 2\n"
)
SAMPLE3 = (
    "4 4 1 4\n"
    "1 2 1\n"
    "1 3 1\n"
    "2 4 1\n"
    "3 4 1\n"
    "3\n"
    "1 2 4\n"
)


def _check_self():
    assert oracle(SAMPLE1) == "3\n"
    assert oracle(SAMPLE2) == "Infinity\n"
    assert oracle(SAMPLE3) == "Impossible\n"
    assert brute_oracle(SAMPLE1) == "3\n"
    assert brute_oracle(SAMPLE2) == "Infinity\n"
    assert brute_oracle(SAMPLE3) == "Impossible\n"
    rng = random.Random(123456)
    for _ in range(40):
        n = rng.randint(3, 7)
        swerc = sorted(set([1, n] + [v for v in range(2, n) if rng.random() < 0.5]))
        all_pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
        p = rng.randint(1, min(len(all_pairs), 10))
        chosen = rng.sample(all_pairs, p)
        edges = [(u, v, rng.randint(1, 20)) for u, v in chosen]
        txt = fmt(n, edges, 1, n, swerc)
        assert oracle(txt) == brute_oracle(txt), f"mismatch on:\n{txt}"


def make_random_graph(rng: random.Random, per_seed: int) -> str:
    mode = rng.randrange(5)
    if mode == 0:
        n = rng.randint(4, 12)
        max_w = 20
        target_p = rng.randint(n - 1, min(n * (n - 1) // 2, 40))
    elif mode == 1:
        n = rng.randint(8, 25)
        max_w = 1000
        target_p = rng.randint(n, min(n * (n - 1) // 2, per_seed))
    elif mode == 2:
        n = rng.randint(15, 60)
        max_w = 10**9
        target_p = rng.randint(n, min(n * (n - 1) // 2, per_seed))
    elif mode == 3:
        n = rng.randint(5, 18)
        max_w = 5
        target_p = rng.randint(n, min(n * (n - 1) // 2, 60))
    else:
        n = rng.randint(12, 40)
        max_w = 10**6
        target_p = rng.randint(n, min(n * (n - 1) // 2, per_seed))

    start_bank = rng.randint(1, n)
    dest_bank = rng.randint(1, n - 1)
    if dest_bank >= start_bank:
        dest_bank += 1

    swerc_set = {start_bank, dest_bank}
    comp_pool = [node for node in range(1, n + 1) if node not in swerc_set]
    rng.shuffle(comp_pool)
    if mode in (0, 2, 4) and len(comp_pool) >= 4:
        swerc_extra = comp_pool[: max(2, len(comp_pool) // 2)]
        comp_only = comp_pool[len(swerc_extra) :]
        for node in swerc_extra:
            swerc_set.add(node)
        swerc_ids = list(swerc_set)
        rng.shuffle(swerc_ids)
        edges = []
        seen = set()

        def add_edge(u, v, w):
            if u == v:
                return
            key = (u, v) if u < v else (v, u)
            if key in seen:
                return
            seen.add(key)
            if rng.random() < 0.5:
                u, v = v, u
            edges.append((u, v, w))

        s_len = rng.randint(2, min(len(swerc_extra), 6))
        c_len = rng.randint(1, min(len(comp_only), s_len - 1))
        s_chain = [start_bank] + swerc_extra[:s_len] + [dest_bank]
        c_chain = [start_bank] + comp_only[:c_len] + [dest_bank]
        cheap_w = max(1, rng.randint(1, max(1, max_w // 20)))
        high_w = rng.randint(cheap_w * 3 + 2, max(cheap_w * 3 + 10, max_w))
        for i in range(len(s_chain) - 1):
            add_edge(s_chain[i], s_chain[i + 1], rng.randint(1, cheap_w))
        for i in range(len(c_chain) - 1):
            add_edge(c_chain[i], c_chain[i + 1], rng.randint(max(1, high_w // 2), high_w))
        attempts = 0
        while len(edges) < target_p and attempts < target_p * 8:
            attempts += 1
            u = rng.randint(1, n)
            v = rng.randint(1, n - 1)
            if v >= u:
                v += 1
            if u in swerc_set and v in swerc_set:
                w = rng.randint(max(1, high_w), max(1, max_w))
            elif u not in swerc_set and v not in swerc_set:
                w = rng.randint(max(1, high_w // 2), max(1, max_w))
            else:
                w = rng.randint(max(1, high_w // 2), max(1, max_w))
            add_edge(u, v, w)
        return fmt(n, edges, start_bank, dest_bank, swerc_ids)

    prob = rng.uniform(0.2, 0.85)
    for node in range(1, n + 1):
        if node not in swerc_set and rng.random() < prob:
            swerc_set.add(node)
    swerc_ids = list(swerc_set)
    rng.shuffle(swerc_ids)

    edges = []
    seen = set()

    def add_edge(u, v, w):
        if u == v:
            return
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return
        seen.add(key)
        if rng.random() < 0.5:
            u, v = v, u
        edges.append((u, v, w))

    if rng.random() < 0.85 and len(swerc_ids) >= 2:
        middle = [v for v in swerc_ids if v not in (start_bank, dest_bank)]
        rng.shuffle(middle)
        path_len = rng.randint(0, len(middle))
        chain = [start_bank] + middle[:path_len] + [dest_bank]
        for i in range(len(chain) - 1):
            add_edge(chain[i], chain[i + 1], rng.randint(1, max_w))

    comp_nodes = [v for v in range(1, n + 1) if v not in swerc_set]
    if comp_nodes and rng.random() < 0.85:
        rng.shuffle(comp_nodes)
        take = rng.randint(1, min(len(comp_nodes), 6))
        chain = [start_bank] + comp_nodes[:take] + [dest_bank]
        for i in range(len(chain) - 1):
            add_edge(chain[i], chain[i + 1], rng.randint(1, max_w))

    attempts = 0
    while len(edges) < target_p and attempts < target_p * 10:
        attempts += 1
        u = rng.randint(1, n)
        v = rng.randint(1, n - 1)
        if v >= u:
            v += 1
        add_edge(u, v, rng.randint(1, max_w))

    if not edges:
        add_edge(start_bank, dest_bank, rng.randint(1, max_w))

    return fmt(n, edges, start_bank, dest_bank, swerc_ids)


def build_max_input_case():
    n = 1000
    target_p = 10000
    start_bank = 1000
    dest_bank = 999
    swerc_ids = [v for v in range(1, n + 1) if v != 100]
    edges = []
    seen = set()

    def add(u, v, w):
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return False
        seen.add(key)
        edges.append((u, v, w))
        return True

    for v in range(100, 999):
        add(v, v + 1, 10**9 - (v % 37))
    add(100, 1000, 10**9)
    add(100, 999, 10**9 - 5)

    u = 999
    v = 997
    while len(edges) < target_p:
        if u != v and not (u == 100 or v == 100):
            add(u, v, 10**9 - ((u * 31 + v * 17) % 1000))
        v -= 1
        if v < 101:
            u -= 1
            v = u - 1
            if u < 102:
                u = 1000
                v = 998
    return fmt(n, edges, start_bank, dest_bank, swerc_ids)


def build_max_output_case():
    n = 1000
    swerc_ids = list(range(1, 502))
    edges = []
    for v in range(1, 501):
        edges.append((v, v + 1, 1))
    edges.append((1, 502, 10**9))
    for v in range(502, 999):
        edges.append((v, v + 1, 10**9))
    edges.append((999, 501, 10**9))
    return fmt(n, edges, 1, 501, swerc_ids)


def build_extreme_case():
    n = 1000
    swerc_ids = list(range(1, 202))
    edges = []
    seen = set()

    def add(u, v, w):
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return
        seen.add(key)
        edges.append((u, v, w))

    for v in range(1, 201):
        add(v, v + 1, 1)
    add(1, 202, 10**9)
    for v in range(202, 399):
        add(v, v + 1, 10**9)
    add(399, 201, 10**9)
    u = 1000
    v = 999
    while len(edges) < 10000:
        add(u, v, 10**9)
        v -= 1
        if v < 400:
            u -= 1
            v = u - 1
    return fmt(n, edges, 1, 201, swerc_ids)


def build_long_run_chain_case():
    n = 1000
    swerc_ids = list(range(1, 1000))
    edges = []
    seen = set()

    def add(u, v, w):
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return
        seen.add(key)
        edges.append((u, v, w))

    for v in range(1, 999):
        add(v, v + 1, 1)
    for v in range(3, 1000):
        add(1, v, 500000)
    add(1, 1000, 1000000)
    add(1000, 999, 1000000)
    u = 999
    v = 997
    while len(edges) < 10000:
        if u - v >= 2:
            add(u, v, 500000 + (u - v) * 100)
        v -= 1
        if v < 2:
            u -= 1
            v = u - 2
    return fmt(n, edges, 1, 999, swerc_ids)


def build_long_run_mixed_case():
    n = 1000
    swerc_ids = [1, 1000] + list(range(2, 501))
    edges = []
    seen = set()

    def add(u, v, w):
        key = (u, v) if u < v else (v, u)
        if key in seen:
            return
        seen.add(key)
        edges.append((u, v, w))

    order = [1] + list(range(501, 1000)) + list(range(2, 501)) + [1000]
    for i in range(len(order) - 1):
        add(order[i], order[i + 1], 1)
    add(1, 1000, 10**6)
    rng = random.Random(20261222)
    while len(edges) < 10000:
        u = rng.randint(1, n)
        v = rng.randint(1, n - 1)
        if v >= u:
            v += 1
        add(u, v, rng.randint(10**5, 10**9))
    return fmt(n, edges, 1, 1000, swerc_ids)


def main():
    _check_self()
    suite = Suite(
        "SWERC14H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", SAMPLE1)
    suite.add("01_sample", "sample2", SAMPLE2)
    suite.add("01_sample", "sample3", SAMPLE3)

    suite.add("02_tiny", "direct_swerc_inf", fmt(2, [(1, 2, 1)], 1, 2, [1, 2]))
    suite.add("02_tiny", "no_swerc_path", fmt(3, [(1, 3, 1), (3, 2, 1)], 1, 2, [1, 2]))
    suite.add("02_tiny", "all_swerc_3", fmt(3, [(1, 3, 5), (3, 2, 5)], 1, 2, [1, 2, 3]))
    suite.add("02_tiny", "tie_at_f1", fmt(3, [(1, 2, 6), (1, 3, 3), (3, 2, 3)], 1, 2, [1, 2]))
    suite.add("02_tiny", "only_f0_wins", fmt(3, [(1, 2, 11), (1, 3, 5), (3, 2, 5)], 1, 2, [1, 2]))
    suite.add("02_tiny", "f1_exact_win", fmt(3, [(1, 2, 12), (1, 3, 5), (3, 2, 5)], 1, 2, [1, 2]))
    suite.add("02_tiny", "same_cost_shorter_swerc", fmt(3, [(1, 2, 10), (1, 3, 5), (3, 2, 5)], 1, 2, [1, 2]))
    suite.add("02_tiny", "disconnected", fmt(4, [(1, 2, 1), (3, 4, 1)], 1, 4, [1, 4]))

    suite.add("03_boundary", "min_m_max_n_inf", fmt(1000, [(1, 1000, 10**9), (1, 500, 1), (500, 1000, 1)], 1, 1000, [1, 1000]))
    suite.add("03_boundary", "all_swerc_max_n", fmt(1000, [(i, i + 1, 10**9) for i in range(1, 1000)], 1, 1000, list(range(1, 1001))))
    suite.add("03_boundary", "unit_weights_swerc_wins", fmt(5, [(1, 2, 1), (2, 5, 1), (1, 3, 1), (3, 4, 1), (4, 5, 1)], 1, 5, [1, 2, 5]))
    suite.add("03_boundary", "unit_weights_comp_shorter", fmt(5, [(1, 2, 1), (2, 3, 1), (3, 5, 1), (1, 4, 1), (4, 5, 1)], 1, 5, [1, 2, 3, 5]))
    suite.add("03_boundary", "max_weight_direct_vs_2", fmt(3, [(1, 2, 10**9), (1, 3, 10**9), (3, 2, 10**9)], 1, 2, [1, 2]))
    suite.add("03_boundary", "reverse_x_y", fmt(4, [(4, 3, 1), (3, 2, 1), (2, 1, 1), (4, 1, 10)], 4, 1, [4, 3, 2, 1]))
    suite.add("03_boundary", "single_edge_non_xy", fmt(3, [(1, 3, 7)], 1, 2, [1, 2]))
    suite.add("03_boundary", "eq_cost_swerc_longer", fmt(4, [(1, 2, 5), (2, 4, 5), (1, 4, 10), (1, 3, 100)], 1, 4, [1, 2, 4]))

    suite.add("04_structured", "parallel_edges_help_swerc", fmt(5, [(1, 2, 100), (1, 2, 1), (2, 3, 1), (3, 5, 1), (1, 4, 10), (4, 5, 10)], 1, 5, [1, 2, 3, 5]))
    suite.add("04_structured", "parallel_edges_help_comp", fmt(5, [(1, 2, 1), (2, 3, 1), (3, 5, 1), (1, 4, 100), (1, 4, 5), (4, 5, 5)], 1, 5, [1, 2, 3, 5]))
    suite.add("04_structured", "alternating_chain_impossible", fmt(6, [(i, i + 1, 1) for i in range(1, 6)], 1, 6, [1, 3, 5, 6]))
    suite.add("04_structured", "star_comp_vs_swerc_ring", fmt(7, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1), (5, 6, 1), (1, 7, 100), (7, 6, 100)], 1, 6, [1, 2, 3, 4, 5, 6]))
    suite.add(
        "04_structured",
        "disjoint_intervals_finite",
        fmt(
            21,
            [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 5, 2), (5, 6, 2), (6, 21, 2)]
            + [(1, 7, 30), (7, 8, 30), (8, 21, 40)]
            + [(1, 9, 10), (9, 10, 10), (10, 11, 10), (11, 21, 10)]
            + [(1, 12, 1), (12, 13, 1), (13, 14, 1), (14, 15, 1), (15, 16, 1), (16, 17, 1), (17, 18, 1), (18, 19, 1), (19, 21, 1)]
            + [(1, 20, 200), (20, 21, 300)],
            1,
            21,
            [1, 2, 3, 4, 5, 6, 7, 8, 21],
        ),
    )
    suite.add(
        "04_structured",
        "same_len_tie_with_backup",
        fmt(
            6,
            [(1, 2, 5), (2, 6, 5), (1, 3, 5), (3, 6, 5), (1, 4, 1), (4, 5, 1), (5, 6, 1)],
            1,
            6,
            [1, 2, 4, 5, 6],
        ),
    )

    suite.add(
        "05_adversarial",
        "single_integer_window",
        fmt(
            10,
            [(1, 2, 3), (2, 3, 3), (3, 10, 4)]
            + [(1, 4, 1), (4, 5, 1), (5, 6, 1), (6, 10, 6)]
            + [(1, 7, 6), (7, 10, 6)],
            1,
            10,
            [1, 2, 3, 10],
        ),
    )
    suite.add(
        "05_adversarial",
        "exact_single_fee_6",
        fmt(
            10,
            [(1, 2, 3), (2, 3, 3), (3, 10, 4)]
            + [(1, 4, 1), (4, 5, 1), (5, 6, 1), (6, 10, 2)]
            + [(1, 7, 8), (7, 10, 9)],
            1,
            10,
            [1, 2, 3, 10],
        ),
    )
    suite.add(
        "05_adversarial",
        "exact_divisible_bound",
        fmt(
            6,
            [(1, 2, 1), (2, 3, 1), (3, 6, 1), (1, 6, 9)],
            1,
            6,
            [1, 2, 3, 6],
        ),
    )
    suite.add(
        "05_adversarial",
        "exact_divisible_with_comp",
        fmt(
            5,
            [(1, 2, 1), (2, 3, 1), (3, 5, 1), (1, 4, 4), (4, 5, 5)],
            1,
            5,
            [1, 2, 3, 5],
        ),
    )
    suite.add(
        "05_adversarial",
        "nonsimple_comp_dead_end",
        fmt(3, [(1, 2, 100), (1, 3, 1)], 1, 2, [1, 2]),
    )
    suite.add(
        "05_adversarial",
        "dominated_comp_same_len",
        fmt(4, [(1, 2, 5), (2, 4, 5), (1, 3, 5), (3, 4, 6)], 1, 4, [1, 2, 4]),
    )
    suite.add(
        "05_adversarial",
        "tie_same_len_no_win",
        fmt(5, [(1, 2, 3), (2, 3, 3), (3, 5, 3), (1, 4, 4), (4, 5, 5)], 1, 5, [1, 2, 3, 5]),
    )

    suite.random_cases(make_random_graph, seeds=32, per_seed=200)

    def make_exhaustive():
        base = [(1, 2, 2), (1, 3, 1), (2, 4, 2), (3, 4, 2), (1, 4, 5)]
        for mask in range(1, 1 << len(base)):
            edges = [base[i] for i in range(len(base)) if (mask >> i) & 1]
            yield f"m{mask:02d}", fmt(4, edges, 1, 4, [1, 2, 4])

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "dense_max_bytes", build_max_input_case())
    suite.add("09_max_output", "max_12digit_fee", build_max_output_case())

    suite.add("10_format", "blank_lines_and_spaces", "  6   8   1   6  \n\n 1 2 5\n1 3 1\n\n2 6 6\n2 3 6\n4 2 3\n3 4 1\n4 5 1\n5 6 1\n\n  5 \n\n  1  3  6  5  4  \n\n")
    suite.add("11_state", "reversed_edges_and_swerc", fmt(6, [(5, 6, 1), (4, 5, 1), (3, 4, 1), (4, 2, 3), (2, 3, 6), (2, 6, 6), (1, 3, 1), (1, 2, 5)], 1, 6, [4, 5, 6, 3, 1]))
    suite.add("11_state", "swapped_endpoints", fmt(6, [(2, 1, 5), (3, 1, 1), (6, 2, 6), (3, 2, 6), (2, 4, 3), (4, 3, 1), (5, 4, 1), (6, 5, 1)], 6, 1, [6, 5, 4, 3, 1]))

    suite.add("12_numeric", "large_int64_low_bound", fmt(1000, [(1, 501, 10**9), (1, 502, 1)] + [(i, i + 1, 1) for i in range(502, 999)] + [(999, 501, 1)], 1, 501, [1, 501]))
    suite.add("12_numeric", "max_finite_minus_1", fmt(1000, [(i, i + 1, 2) for i in range(1, 501)] + [(1, 502, 10**9)] + [(i, i + 1, 10**9) for i in range(502, 999)] + [(999, 501, 10**9)], 1, 501, list(range(1, 502))))
    suite.add("12_numeric", "huge_edge_sum_inf", fmt(1000, [(i, i + 1, 10**9) for i in range(1, 501)] + [(1, 502, 1)] + [(i, i + 1, 1) for i in range(502, 999)] + [(999, 501, 1)], 1, 501, list(range(1, 502))))
    suite.add("12_numeric", "huge_swerc_vs_shorter_comp_imp", fmt(1000, [(i, i + 1, 10**9) for i in range(1, 999)] + [(1, 1000, 1), (1000, 999, 1)], 1, 999, list(range(1, 1000))))
    suite.add("12_numeric", "off_by_one_zero_fee", fmt(4, [(1, 2, 500000000), (2, 4, 500000000), (1, 3, 10**9)], 1, 4, [1, 2, 4]))
    suite.add("12_numeric", "exact_one_fee", fmt(5, [(1, 2, 10**9), (2, 3, 1), (3, 5, 1), (1, 4, 10**9), (4, 5, 4)], 1, 5, [1, 2, 3, 5]))

    suite.add("13_long_run", "full_998_steps_dense", build_long_run_chain_case())
    suite.add("13_long_run", "mixed_partitions_999", build_long_run_mixed_case())

    suite.add("14_extreme", "max_in_and_max_out", build_extreme_case())

    suite.add("15_envelope", "no_trailing_newline", SAMPLE1.rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_and_tabs", SAMPLE1.replace(" ", "\t").replace("\n", "\r\n"), raw=True)
    suite.add("15_envelope", "leading_zeros_huge", "0" * 500 + "6 0008 0001 0006\n1 2 5\n1 3 1\n2 6 6\n2 3 6\n4 2 3\n3 4 1\n4 5 1\n5 6 1\n0005\n1 3 6 5 4\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_eof", "  3\t3\t1\t2  \r\n1\t2\t6  \r\n1\t3\t2\r\n2\t3\t3\r\n2\r\n1 2  ", raw=True)

    suite.skip(
        "16_recursion",
        "The statement caps N at 1000 banks and the solution uses purely iterative edge-count DP with zero recursive calls.",
    )
    suite.add("17_memory", "max_all_partitions", build_long_run_mixed_case().replace("1 1000 1000000", "1 1000 999999"))
    suite.skip(
        "18_precision",
        "Every input fee, hop count, and output tax is an exact integer; no floating-point arithmetic exists in the statement or solution.",
    )
    suite.skip(
        "19_collision",
        "Bank IDs are dense integers in 1..1000 stored directly in flat arrays; no hash map or hash function is used anywhere.",
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_shortest_hop_fails",
        fmt(
            6,
            [(1, 6, 100), (1, 2, 1), (2, 3, 1), (3, 6, 1), (1, 4, 20), (4, 6, 20)],
            1,
            6,
            [1, 2, 3, 6],
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_cheapest_base_fails",
        fmt(
            15,
            [(1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1), (5, 15, 1)]
            + [(1, 6, 3), (6, 7, 3), (7, 15, 3)]
            + [(1, 8, 5), (8, 15, 5)]
            + [(1, 9, 1), (9, 10, 1), (10, 11, 1), (11, 12, 1), (12, 13, 1), (13, 15, 1)],
            1,
            15,
            [1, 2, 3, 4, 5, 6, 7, 15],
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "middle_window_beats_endpoints",
        fmt(
            12,
            [(1, 2, 5), (2, 3, 5), (3, 12, 5)]
            + [(1, 4, 1), (4, 5, 1), (5, 6, 1), (6, 7, 1), (7, 12, 2)]
            + [(1, 8, 25), (8, 12, 26)],
            1,
            12,
            [1, 2, 3, 12],
        ),
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
