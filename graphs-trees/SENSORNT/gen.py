#!/usr/bin/env python3
import heapq
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_cases(text):
    tokens = text.split()
    pos = 0
    cases = []
    total = len(tokens)
    while pos < total:
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        m = int(tokens[pos])
        pos += 1
        edges = []
        for _ in range(m):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            w = int(tokens[pos + 2])
            pos += 3
            edges.append((a, b, w))
        cases.append((n, edges))
    return cases


def is_connected_subset(n, edges, edge_subset):
    adj = [[] for _ in range(n)]
    for a, b, _ in edge_subset:
        adj[a].append(b)
        adj[b].append(a)
    seen = [False] * n
    seen[0] = True
    q = deque([0])
    count = 1
    while q:
        u = q.popleft()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                count += 1
                q.append(v)
    return count == n


def oracle_bruteforce_trees(n, edges):
    best = None
    for comb in itertools.combinations(edges, n - 1):
        if is_connected_subset(n, edges, comb):
            lo = min(e[2] for e in comb)
            hi = max(e[2] for e in comb)
            diff = hi - lo
            if best is None or diff < best:
                best = diff
    assert best is not None
    return best


def oracle_kruskal_windows(n, edges):
    sorted_edges = sorted(edges, key=lambda e: e[2])
    m = len(sorted_edges)
    distinct_starts = []
    prev_w = None
    for idx, (_, _, w) in enumerate(sorted_edges):
        if w != prev_w:
            distinct_starts.append(idx)
            prev_w = w
    best = sorted_edges[-1][2] - sorted_edges[0][2]
    for start in distinct_starts:
        lo_w = sorted_edges[start][2]
        if m - start < n - 1:
            break
        parent = list(range(n))
        size = [1] * n
        comps = n
        for j in range(start, m):
            a, b, w = sorted_edges[j]
            if w - lo_w >= best:
                break
            ra = a
            while parent[ra] != ra:
                parent[ra] = parent[parent[ra]]
                ra = parent[ra]
            rb = b
            while parent[rb] != rb:
                parent[rb] = parent[parent[rb]]
                rb = parent[rb]
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
                comps -= 1
                if comps == 1:
                    best = w - lo_w
                    break
        if best == 0:
            break
    return best


def oracle_rooted_tree(n, edges):
    sorted_edges = sorted(edges, key=lambda e: e[2])
    parent = [-1] * n
    parent_w = [0] * n
    parent_e = [-1] * n
    seen = [0] * n
    stamp = 0
    alive = set()
    min_heap = []
    edge_count = 0
    best = None

    def reroot_to(node):
        prev = -1
        prev_w = 0
        prev_e = -1
        cur = node
        while cur != -1:
            nxt = parent[cur]
            nw = parent_w[cur]
            ne = parent_e[cur]
            parent[cur] = prev
            parent_w[cur] = prev_w
            parent_e[cur] = prev_e
            prev = cur
            prev_w = nw
            prev_e = ne
            cur = nxt

    def reroot_segment(node, stop_parent):
        prev = -1
        prev_w = 0
        prev_e = -1
        cur = node
        while cur != stop_parent:
            nxt = parent[cur]
            nw = parent_w[cur]
            ne = parent_e[cur]
            parent[cur] = prev
            parent_w[cur] = prev_w
            parent_e[cur] = prev_e
            prev = cur
            prev_w = nw
            prev_e = ne
            cur = nxt

    for eid, (u, v, w) in enumerate(sorted_edges):
        if u == v:
            continue
        stamp += 1
        path_u = []
        x = u
        while x != -1:
            seen[x] = stamp
            path_u.append(x)
            x = parent[x]
        y = v
        lca = -1
        while y != -1:
            if seen[y] == stamp:
                lca = y
                break
            y = parent[y]
        if lca == -1:
            reroot_to(u)
            parent[u] = v
            parent_w[u] = w
            parent_e[u] = eid
            alive.add(eid)
            heapq.heappush(min_heap, (w, eid))
            edge_count += 1
        else:
            min_w = w + 1
            cut_child = -1
            cut_side = 0
            cur = u
            while cur != lca:
                if parent_w[cur] < min_w:
                    min_w = parent_w[cur]
                    cut_child = cur
                    cut_side = 0
                cur = parent[cur]
            cur = v
            while cur != lca:
                if parent_w[cur] < min_w:
                    min_w = parent_w[cur]
                    cut_child = cur
                    cut_side = 1
                cur = parent[cur]
            if min_w < w:
                old_e = parent_e[cut_child]
                alive.remove(old_e)
                cut_top = parent[cut_child]
                if cut_side == 0:
                    reroot_segment(u, cut_top)
                    parent[u] = v
                    parent_w[u] = w
                    parent_e[u] = eid
                else:
                    reroot_segment(v, cut_top)
                    parent[v] = u
                    parent_w[v] = w
                    parent_e[v] = eid
                alive.add(eid)
                heapq.heappush(min_heap, (w, eid))
        if edge_count == n - 1:
            while min_heap[0][1] not in alive:
                heapq.heappop(min_heap)
            diff = w - min_heap[0][0]
            if best is None or diff < best:
                best = diff
                if best == 0:
                    break
    assert best is not None
    return best


def verify_and_solve(n, edges, fast_mode=False):
    ans = oracle_rooted_tree(n, edges)
    if not fast_mode:
        if len(edges) <= 13 and n <= 6:
            bf = oracle_bruteforce_trees(n, edges)
            assert bf == ans, f"bruteforce mismatch: {bf} vs {ans}"
        if len(edges) <= 4000 and n <= 120:
            kw = oracle_kruskal_windows(n, edges)
            assert kw == ans, f"kruskal mismatch: {kw} vs {ans}"
    return ans


def oracle_text(text):
    cases = parse_cases(text)
    lines = []
    for n, edges in cases:
        fast = len(edges) > 4000
        lines.append(str(verify_and_solve(n, edges, fast_mode=fast)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(n, edges, sep=" "):
    lines = [str(n), str(len(edges))]
    for a, b, w in edges:
        lines.append(f"{a}{sep}{b}{sep}{w}")
    return "\n".join(lines)


def format_stream(case_list, case_sep="\n\n", end_token="0"):
    blocks = [format_case(n, edges) for n, edges in case_list]
    if not blocks:
        return end_token + "\n"
    return case_sep.join(blocks) + case_sep + end_token + "\n"


def make_random_connected_graph(rng, n, density_mode="mixed", w_lo=1, w_hi=32768):
    perm = list(range(n))
    rng.shuffle(perm)
    used = set()
    edges = []
    for i in range(1, n):
        if density_mode == "path":
            j = i - 1
        elif density_mode == "star":
            j = 0
        else:
            j = rng.randrange(i)
        u, v = perm[i], perm[j]
        key = (u, v) if u < v else (v, u)
        used.add(key)
        edges.append((u, v, rng.randint(w_lo, w_hi)))
    max_m = n * (n - 1) // 2
    if density_mode == "tree" or density_mode == "path" or density_mode == "star":
        target_m = n - 1
    elif density_mode == "complete":
        target_m = max_m
    elif density_mode == "sparse":
        target_m = min(max_m, (n - 1) + rng.randint(0, max(1, n)))
    elif density_mode == "dense":
        target_m = rng.randint(max(n - 1, max_m // 2), max_m)
    else:
        choice = rng.randrange(4)
        if choice == 0:
            target_m = n - 1
        elif choice == 1:
            target_m = min(max_m, n + rng.randint(1, max(2, 2 * n)))
        elif choice == 2:
            target_m = rng.randint(n - 1, max_m)
        else:
            target_m = max_m
    if target_m == max_m:
        for u in range(n):
            for v in range(u + 1, n):
                if (u, v) not in used:
                    used.add((u, v))
                    edges.append((u, v, rng.randint(w_lo, w_hi)))
    elif target_m > len(edges) * 2:
        cand = []
        for u in range(n):
            for v in range(u + 1, n):
                if (u, v) not in used:
                    cand.append((u, v))
        rng.shuffle(cand)
        need = target_m - len(edges)
        for u, v in cand[:need]:
            edges.append((u, v, rng.randint(w_lo, w_hi)))
    else:
        while len(edges) < target_m:
            u = rng.randrange(n)
            v = rng.randrange(n)
            if u == v:
                continue
            key = (u, v) if u < v else (v, u)
            if key in used:
                continue
            used.add(key)
            edges.append((u, v, rng.randint(w_lo, w_hi)))
    rng.shuffle(edges)
    return (n, edges)


def make_planted_complete_graph(n, low_w, mid_w, high_w, seed, noisy_mid=False):
    rng = random.Random(seed)
    perm = list(range(n))
    rng.shuffle(perm)
    split = n // 2
    edges = []
    for i in range(1, split):
        edges.append((perm[0], perm[i], low_w))
    for i in range(split, n):
        edges.append((perm[0], perm[i], high_w))
    if noisy_mid:
        for i in range(1, n):
            for j in range(i + 1, n):
                w = mid_w if j == i + 1 else rng.randint(mid_w, high_w)
                edges.append((perm[i], perm[j], w))
    else:
        for i in range(1, n):
            for j in range(i + 1, n):
                edges.append((perm[i], perm[j], mid_w))
    rng.shuffle(edges)
    return (n, edges)


def verify_planted_answer(n, edges, expected, low_w, mid_w, high_w):
    assert expected == min(mid_w - low_w, high_w - mid_w)
    for lo, hi in ((low_w, mid_w), (mid_w, high_w)):
        if hi - lo == expected:
            window_edges = [(a, b, w) for a, b, w in edges if lo <= w <= hi]
            assert is_connected_subset(n, edges, window_edges)
    tight_edges = [(a, b, w) for a, b, w in edges if low_w <= w < mid_w]
    assert not is_connected_subset(n, edges, tight_edges)
    tight_edges_hi = [(a, b, w) for a, b, w in edges if mid_w < w <= high_w]
    assert not is_connected_subset(n, edges, tight_edges_hi)


def make_full_range_complete_graph(n, seed):
    rng = random.Random(seed)
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            edges.append((perm[u], perm[v], rng.randint(1, 32768)))
    rng.shuffle(edges)
    return (n, edges)


def make_planted_path(n, weights):
    edges = [(i, i + 1, weights[i]) for i in range(n - 1)]
    return (n, edges)


def make_barbell(half, clique_w_lo, clique_w_hi, bridge_w, seed):
    rng = random.Random(seed)
    n = half * 2
    edges = []
    for u in range(half):
        for v in range(u + 1, half):
            edges.append((u, v, rng.randint(clique_w_lo, clique_w_hi)))
    for u in range(half, n):
        for v in range(u + 1, n):
            edges.append((u, v, rng.randint(clique_w_lo, clique_w_hi)))
    edges.append((half - 1, half, bridge_w))
    rng.shuffle(edges)
    return (n, edges)


def make_wheel(n, rim_w, spoke_w):
    edges = []
    for i in range(1, n):
        edges.append((0, i, spoke_w))
        nxt = 1 if i == n - 1 else i + 1
        edges.append((i, nxt, rim_w))
    return (n, edges)


def make_grid(rows, cols, rng, w_lo=1, w_hi=32768):
    n = rows * cols
    edges = []
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            if c + 1 < cols:
                edges.append((u, u + 1, rng.randint(w_lo, w_hi)))
            if r + 1 < rows:
                edges.append((u, u + cols, rng.randint(w_lo, w_hi)))
    rng.shuffle(edges)
    return (n, edges)


def make_complete_bipartite(left_n, right_n, rng, w_lo=1, w_hi=32768):
    n = left_n + right_n
    edges = []
    for u in range(left_n):
        for v in range(left_n, n):
            edges.append((u, v, rng.randint(w_lo, w_hi)))
    rng.shuffle(edges)
    return (n, edges)


def build_suite():
    k350_sample = make_planted_complete_graph(350, 1, 16384, 32768, 1001, noisy_mid=False)
    max_in_bytes = len((format_stream([k350_sample])).encode("utf-8"))
    max_out_bytes = 4000 * len("32767\n")

    suite = Suite(
        "SENSORNT",
        oracle_text,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    sample = (
        "3\n3\n0 1 220\n1 2 120\n2 0 160\n\n"
        "4\n5\n2 3 80\n1 3 80\n0 1 180\n2 1 200\n3 0 140\n\n"
        "0\n"
    )
    suite.add("01_sample", "sample", sample, expected="40\n60\n")
    assert oracle_text(sample) == "40\n60\n"

    suite.add("02_tiny", "n2_single", format_stream([(2, [(0, 1, 1)])]))
    suite.add("02_tiny", "n2_maxw", format_stream([(2, [(0, 1, 32768)])]))
    suite.add("02_tiny", "n3_path_eq", format_stream([(3, [(0, 1, 50), (1, 2, 50)])]))
    suite.add("02_tiny", "n3_path_diff", format_stream([(3, [(0, 1, 10), (1, 2, 200)])]))
    suite.add("02_tiny", "n3_tri_eq", format_stream([(3, [(0, 1, 77), (1, 2, 77), (0, 2, 77)])]))
    suite.add("02_tiny", "n3_tri_inc", format_stream([(3, [(0, 1, 10), (1, 2, 15), (0, 2, 90)])]))
    suite.add("02_tiny", "n4_star", format_stream([(4, [(0, 1, 10), (0, 2, 50), (0, 3, 25)])]))
    suite.add("02_tiny", "n4_cycle", format_stream([(4, [(0, 1, 1), (1, 2, 100), (2, 3, 101), (3, 0, 102)])]))

    suite.add("03_boundary", "all_min_w1", format_stream([make_random_connected_graph(random.Random(11), 25, "dense", 1, 1)]))
    suite.add("03_boundary", "all_max_w32768", format_stream([make_random_connected_graph(random.Random(12), 25, "dense", 32768, 32768)]))
    suite.add("03_boundary", "span_1_32768_tree", format_stream([(2, [(0, 1, 1)]), (3, [(0, 1, 1), (1, 2, 32768)])]))
    suite.add("03_boundary", "w215_and_216", format_stream([(4, [(0, 1, 215), (1, 2, 216), (2, 3, 215), (3, 0, 216), (0, 2, 215)])]))
    suite.add("03_boundary", "n350_tree_min_edges", format_stream([make_planted_path(350, [1] + [32768] * 348)]))
    suite.add("03_boundary", "n350_star_min_edges", format_stream([(350, [(0, i, 1 if i == 1 else 32768) for i in range(1, 350)])]))
    suite.add("03_boundary", "n350_tree_equal", format_stream([make_planted_path(350, [12345] * 349)]))

    rng_s = random.Random(404)
    asc_edges = sorted(make_random_connected_graph(rng_s, 30, "dense", 1, 32768)[1], key=lambda e: e[2])
    suite.add("04_structured", "sorted_asc", format_stream([(30, asc_edges)]))
    suite.add("04_structured", "sorted_desc", format_stream([(30, list(reversed(asc_edges)))]))
    suite.add("04_structured", "all_equal_k20", format_stream([make_random_connected_graph(random.Random(405), 20, "complete", 500, 500)]))
    suite.add("04_structured", "duplicate_bands", format_stream([make_random_connected_graph(random.Random(406), 35, "dense", 100, 103)]))
    suite.add("04_structured", "alternating_path", format_stream([make_planted_path(50, [10 if i % 2 == 0 else 30000 for i in range(49)])]))
    suite.add("04_structured", "wheel_spokes_vs_rim", format_stream([make_wheel(40, 1000, 2000)]))
    suite.add("04_structured", "grid_8x8", format_stream([make_grid(8, 8, random.Random(407), 1, 32768)]))
    suite.add("04_structured", "bipartite_12x12", format_stream([make_complete_bipartite(12, 12, random.Random(408), 1, 32768)]))

    adv_path_edges = [(i, i + 1, 1 + i) for i in range(99)]
    for i in range(0, 98, 2):
        adv_path_edges.append((i, i + 2, 1000 + i * 3))
    suite.add("05_adversarial", "path_chords", format_stream([(100, adv_path_edges)]))
    suite.add("05_adversarial", "barbell_bridge_high", format_stream([make_barbell(18, 10, 50, 32768, 501)]))
    suite.add("05_adversarial", "barbell_bridge_low", format_stream([make_barbell(18, 32000, 32700, 1, 502)]))
    adv_ties = make_random_connected_graph(random.Random(503), 40, "complete", 5000, 5005)
    suite.add("05_adversarial", "heavy_ties_complete", format_stream([adv_ties]))
    adv_flip = [(i, i + 1, 100 + i * 10) for i in range(59)]
    for i in range(0, 58):
        adv_flip.append((i, (i + 17) % 60, 1000 + i * 11))
    suite.add("05_adversarial", "many_lct_swaps", format_stream([(60, adv_flip)]))
    adv_ring = [(i, (i + 1) % 80, 1000 + i * 100) for i in range(80)]
    for i in range(40):
        adv_ring.append((i, i + 40, 2000 + i * 5))
    suite.add("05_adversarial", "ring_with_chords", format_stream([(80, adv_ring)]))

    def make_random_block(rng, per_seed):
        cases = []
        modes = ("mixed", "tree", "path", "star", "sparse", "dense", "complete")
        for idx in range(per_seed):
            n = rng.randint(2, 22)
            mode = modes[rng.randrange(len(modes))]
            if mode == "complete":
                n = rng.randint(2, 16)
            span_choice = rng.randrange(4)
            if span_choice == 0:
                w_lo, w_hi = 1, 32768
            elif span_choice == 1:
                base = rng.randint(1, 32700)
                w_lo, w_hi = base, base + rng.randint(0, 60)
            elif span_choice == 2:
                w_lo, w_hi = 1, 5
            else:
                w_lo, w_hi = rng.randint(1, 200), rng.randint(201, 32768)
            cases.append(make_random_connected_graph(rng, n, mode, w_lo, w_hi))
        return format_stream(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=8)

    def make_exhaustive():
        items = []
        k3_edges = [(0, 1), (1, 2), (0, 2)]
        graphs = []
        for mask in range(1, 8):
            subset = [k3_edges[i] for i in range(3) if (mask >> i) & 1]
            if len(subset) >= 2 and is_connected_subset(3, [], [(a, b, 0) for a, b in subset]):
                graphs.append((mask, subset))
        for mask, subset in graphs:
            for idx, ws in enumerate(itertools.product((1, 2, 5), repeat=len(subset))):
                edges = [(a, b, w) for (a, b), w in zip(subset, ws)]
                items.append((f"k3_m{mask}_{idx:02d}", format_stream([(3, edges)])))
        c4 = [(0, 1), (1, 2), (2, 3), (3, 0)]
        for idx, ws in enumerate(itertools.product((10, 20), repeat=4)):
            edges = [(a, b, w) for (a, b), w in zip(c4, ws)]
            items.append((f"c4_bin_{idx:02d}", format_stream([(4, edges)])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    k350_ans = 16383
    verify_planted_answer(k350_sample[0], k350_sample[1], k350_ans, 1, 16384, 32768)
    suite.add("08_max_input", "k350_planted_3band", format_stream([k350_sample]), expected=f"{k350_ans}\n")

    max_out_cases = [(3, [(0, 1, 1), (1, 2, 32768)]) for _ in range(4000)]
    suite.add("09_max_output", "4000_max_margin", format_stream(max_out_cases), expected="32767\n" * 4000)

    fmt_text = (
        "\n\n  3   \n  3\n   0   1   220  \n1\t2\t120\n2 0 160\n\n\n"
        "4\n5\n2 3 80\n1 3 80\n0 1 180\n2 1 200\n3 0 140\n\n"
        "0   \n\n"
    )
    suite.add("10_format", "extra_blanks_tabs", fmt_text, expected="40\n60\n")

    state_cases = [
        k350_sample,
        (2, [(0, 1, 42)]),
        make_planted_complete_graph(40, 100, 1500, 2900, 1101, noisy_mid=False),
        (3, [(0, 1, 5), (1, 2, 5)]),
        make_barbell(10, 1, 20, 32768, 1102),
        (2, [(0, 1, 32768)]),
        make_random_connected_graph(random.Random(1103), 30, "complete", 10, 20),
        (3, [(0, 1, 10), (1, 2, 100), (0, 2, 1000)]),
    ]
    state_expected = "\n".join(
        str(k350_ans if i == 0 else verify_and_solve(c[0], c[1], fast_mode=len(c[1]) > 4000))
        for i, c in enumerate(state_cases)
    ) + "\n"
    suite.add("11_state", "alternating_sizes", format_stream(state_cases), expected=state_expected)

    num_cases = [
        (2, [(0, 1, 1)]),
        (2, [(0, 1, 32768)]),
        (3, [(0, 1, 1), (1, 2, 32768)]),
        (3, [(0, 1, 1), (1, 2, 2)]),
        (3, [(0, 1, 32767), (1, 2, 32768)]),
        (4, [(0, 1, 1), (1, 2, 215), (2, 3, 216), (0, 2, 16384), (1, 3, 32768)]),
        (4, [(0, 1, 1), (1, 2, 16384), (2, 3, 32768), (0, 3, 16385)]),
    ]
    suite.add("12_numeric", "weight_extremes", format_stream(num_cases))

    lr1 = make_planted_complete_graph(350, 1, 16384, 32768, 1301, noisy_mid=False)
    lr2 = make_planted_complete_graph(350, 100, 5000, 32000, 1302, noisy_mid=True)
    lr3 = make_planted_complete_graph(350, 1, 1000, 2000, 1303, noisy_mid=False)
    verify_planted_answer(lr1[0], lr1[1], 16383, 1, 16384, 32768)
    lr2_ans = oracle_rooted_tree(lr2[0], lr2[1])
    verify_planted_answer(lr3[0], lr3[1], 999, 1, 1000, 2000)
    suite.add("13_long_run", "three_k350_cases", format_stream([lr1, lr2, lr3]), expected=f"16383\n{lr2_ans}\n999\n")

    ext_case = make_full_range_complete_graph(350, 1401)
    ext_ans = oracle_rooted_tree(ext_case[0], ext_case[1])
    suite.add("14_extreme", "k350_full_range_random", format_stream([ext_case]), expected=f"{ext_ans}\n")

    env_text = (
        "003\r\n"
        "003\r\n"
        "00 01 0220\r\n"
        "01\t02\t0120\r\n"
        "02  00  0160 \r\n"
        "\r\n"
        "004\r\n"
        "005\r\n"
        "02 03 0080\r\n"
        "01 03 0080\r\n"
        "00 01 0180\r\n"
        "02 01 0200\r\n"
        "03 00 0140\r\n"
        "\r\n"
        "000"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", env_text, expected="40\n60\n", raw=True)

    rec_edges = [(i, i + 1, 1 + i) for i in range(349)]
    for i in range(0, 348):
        rec_edges.append((i, i + 2, 1000 + i * 20))
    suite.add("16_recursion", "deep_path_350_chords", format_stream([(350, rec_edges)]))

    mem_case = make_planted_complete_graph(350, 50, 10000, 30000, 1701, noisy_mid=True)
    mem_ans = oracle_rooted_tree(mem_case[0], mem_case[1])
    suite.add("17_memory", "k350_dense_alloc", format_stream([mem_case]), expected=f"{mem_ans}\n")

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers (voltages and their absolute difference) with no floating-point arithmetic or rounding.",
    )

    col_case = make_random_connected_graph(random.Random(1901), 120, "complete", 16380, 16385)
    col_ans = oracle_rooted_tree(col_case[0], col_case[1])
    suite.add("19_collision", "k120_six_weights", format_stream([col_case]), expected=f"{col_ans}\n")

    trap_mst = (4, [(0, 1, 1), (1, 2, 2), (2, 3, 100), (0, 3, 99), (0, 2, 98), (1, 3, 97)])
    trap_kruskal = (5, [(0, 1, 1), (1, 2, 100), (2, 3, 101), (3, 4, 102), (0, 4, 103), (0, 2, 99), (1, 3, 100)])
    trap_rev = (5, [(0, 1, 1000), (1, 2, 50), (2, 3, 51), (3, 4, 52), (0, 4, 53), (0, 2, 54)])
    trap_local = (6, [
        (0, 1, 1), (1, 2, 20), (2, 3, 21), (3, 4, 22), (4, 5, 23),
        (0, 2, 100), (1, 3, 101), (2, 4, 102), (3, 5, 103), (0, 5, 104),
    ])
    trap_215 = (4, [(0, 1, 215), (1, 2, 5000), (2, 3, 5001), (0, 3, 5002), (0, 2, 4999)])
    suite.add("20_heuristic_trap", "mst_kruskal_window_traps", format_stream([trap_mst, trap_kruskal, trap_rev, trap_local, trap_215]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
