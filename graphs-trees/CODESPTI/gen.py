#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**9
MAX_N = 10000
MAX_T = 20
MAX_INPUT_BYTES = 3 + MAX_T * (6 + sum(len(str(i)) + 6 for i in range(MAX_N - 1)))
MAX_OUTPUT_BYTES = MAX_T * 5


def line_graph_oracle(node_count, edges):
    edge_count = len(edges)
    if edge_count == 0:
        return 0
    adj_mask = [0] * edge_count
    for first in range(edge_count):
        u1, v1 = edges[first]
        for second in range(first + 1, edge_count):
            u2, v2 = edges[second]
            if u1 == u2 or u1 == v2 or v1 == u2 or v1 == v2:
                adj_mask[first] |= 1 << second
                adj_mask[second] |= 1 << first
    full_mask = (1 << edge_count) - 1

    @lru_cache(None)
    def search(remaining, last_edge):
        if remaining == 0:
            return 0
        best = edge_count
        if last_edge != -1:
            candidates = remaining & adj_mask[last_edge]
            while candidates:
                low_bit = candidates & -candidates
                nxt = low_bit.bit_length() - 1
                candidates -= low_bit
                cost = search(remaining ^ low_bit, nxt)
                if cost < best:
                    best = cost
            cost = search(remaining, -1)
            if cost < best:
                best = cost
        else:
            candidates = remaining
            while candidates:
                low_bit = candidates & -candidates
                start = low_bit.bit_length() - 1
                candidates -= low_bit
                cost = 1 + search(remaining ^ low_bit, start)
                if cost < best:
                    best = cost
        return best

    return search(full_mask, -1)


def dp_oracle_one(node_count, edges):
    if node_count <= 1:
        return 0
    adj = [[] for _ in range(node_count)]
    for first, second in edges:
        adj[first].append(second)
        adj[second].append(first)
    parent = [-1] * node_count
    order = [0]
    parent[0] = 0
    idx = 0
    while idx < len(order):
        node = order[idx]
        idx += 1
        for neighbor in adj[node]:
            if parent[neighbor] == -1:
                parent[neighbor] = node
                order.append(neighbor)
    done_cost = [0] * node_count
    open_cost = [0] * node_count
    free_cost = [0] * node_count
    sub_ans = [0] * node_count
    for node in reversed(order):
        d0, d1, d2, d3 = 0, INF, INF, INF
        for neighbor in adj[node]:
            if neighbor == parent[node]:
                continue
            dv = done_cost[neighbor]
            ov = open_cost[neighbor]
            fv = free_cost[neighbor]
            n0, n1, n2, n3 = INF, INF, INF, INF
            if d0 < INF:
                val = d0 + dv
                if val < n0:
                    n0 = val
                val = d0 + fv - 1
                if val < n1:
                    n1 = val
                val = d0 + ov
                if val < n2:
                    n2 = val
            if d1 < INF:
                val = d1 + dv
                if val < n1:
                    n1 = val
                val = d1 + fv - 1
                if val < n1:
                    n1 = val
                val = d1 + ov
                if val < n2:
                    n2 = val
            if d2 < INF:
                val = d2 + dv
                if val < n2:
                    n2 = val
                val = d2 + fv - 1
                if val < n2:
                    n2 = val
                val = d2 + ov - 1
                if val < n3:
                    n3 = val
            if d3 < INF:
                val = d3 + dv
                if val < n3:
                    n3 = val
                val = d3 + fv - 1
                if val < n3:
                    n3 = val
                val = d3 + ov
                if val < n2:
                    n2 = val
            d0, d1, d2, d3 = n0, n1, n2, n3
        best_sub = min(d0, d1 + 1, d2, d3)
        sub_ans[node] = best_sub
        free_cost[node] = best_sub + 1
        open_cost[node] = min(d0 + 1, d1 + 1, d2, d3 + 1)
        done_cost[node] = min(d0 + 1, d1 + 1, d2, d3)
    return sub_ans[0]


def parse_and_solve(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    results = []
    for _ in range(case_count):
        node_count = int(tokens[pos])
        pos += 1
        edges = []
        for _ in range(node_count - 1):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            pos += 2
            edges.append((u, v))
        results.append(str(dp_oracle_one(node_count, edges)))
    return "\n".join(results) + "\n"


def format_cases(trees, sep="\n", line_end="\n", lead="", trail=""):
    lines = [f"{lead}{len(trees)}{trail}"]
    for node_count, edges in trees:
        lines.append(f"{lead}{node_count}{trail}")
        for u, v in edges:
            lines.append(f"{lead}{u} {v}{trail}")
    return sep.join(lines) + line_end


def relabel_tree(node_count, edges, rng):
    perm = list(range(node_count))
    rng.shuffle(perm)
    out = [(perm[u], perm[v]) if rng.random() < 0.5 else (perm[v], perm[u]) for u, v in edges]
    rng.shuffle(out)
    return node_count, out


def make_star(node_count, center=0):
    edges = []
    for node in range(node_count):
        if node != center:
            edges.append((center, node))
    return node_count, edges


def make_path(node_count):
    return node_count, [(i, i + 1) for i in range(node_count - 1)]


def make_spider(leg_lengths):
    edges = []
    next_id = 1
    for length in leg_lengths:
        prev = 0
        for _ in range(length):
            edges.append((prev, next_id))
            prev = next_id
            next_id += 1
    return next_id, edges


def make_binary_tree(node_count):
    return node_count, [((i - 1) // 2, i) for i in range(1, node_count)]


def make_kary_tree(node_count, arity):
    return node_count, [((i - 1) // arity, i) for i in range(1, node_count)]


def make_caterpillar(spine_len, legs_per_node, leg_len):
    edges = []
    next_id = spine_len
    for i in range(spine_len - 1):
        edges.append((i, i + 1))
    for i in range(spine_len):
        count = legs_per_node[i] if isinstance(legs_per_node, list) else legs_per_node
        for _ in range(count):
            prev = i
            for _ in range(leg_len):
                edges.append((prev, next_id))
                prev = next_id
                next_id += 1
    return next_id, edges


def make_broom(path_len, star_leaves):
    edges = [(i, i + 1) for i in range(path_len - 1)]
    next_id = path_len
    for _ in range(star_leaves):
        edges.append((path_len - 1, next_id))
        next_id += 1
    return next_id, edges


def make_dumbbell(left_leaves, bridge_len, right_leaves):
    edges = []
    for i in range(bridge_len - 1):
        edges.append((i, i + 1))
    next_id = bridge_len
    for _ in range(left_leaves):
        edges.append((0, next_id))
        next_id += 1
    for _ in range(right_leaves):
        edges.append((bridge_len - 1, next_id))
        next_id += 1
    return next_id, edges


def make_random_tree(node_count, rng):
    if node_count <= 1:
        return node_count, []
    mode = rng.randrange(5)
    if mode == 0:
        edges = [(i, rng.randrange(i)) for i in range(1, node_count)]
    elif mode == 1:
        edges = [(i, max(0, i - rng.randint(1, min(i, 3)))) for i in range(1, node_count)]
    elif mode == 2:
        deg_cap = rng.randint(2, max(2, min(5, node_count)))
        deg = [0] * node_count
        avail = [0]
        edges = []
        for i in range(1, node_count):
            pick_idx = rng.randrange(len(avail))
            p = avail[pick_idx]
            edges.append((p, i))
            deg[p] += 1
            deg[i] += 1
            if deg[p] >= deg_cap:
                avail[pick_idx] = avail[-1]
                avail.pop()
            if deg[i] < deg_cap:
                avail.append(i)
    elif mode == 3:
        code = [rng.randrange(node_count) for _ in range(node_count - 2)]
        deg = [1] * node_count
        for x in code:
            deg[x] += 1
        ptr = 0
        while deg[ptr] != 1:
            ptr += 1
        leaf = ptr
        edges = []
        for x in code:
            edges.append((leaf, x))
            deg[leaf] -= 1
            deg[x] -= 1
            if deg[x] == 1 and x < ptr:
                leaf = x
            else:
                ptr += 1
                while ptr < node_count and deg[ptr] != 1:
                    ptr += 1
                leaf = ptr
        last = [i for i in range(node_count) if deg[i] == 1]
        edges.append((last[0], last[1]))
    else:
        spine = max(1, node_count // rng.randint(2, 6))
        edges = [(i, i + 1) for i in range(spine - 1)]
        for i in range(spine, node_count):
            edges.append((rng.randrange(spine), i))
    return relabel_tree(node_count, edges, rng)


def make_spider_max(node_count):
    edges = []
    next_id = 1
    while next_id + 1 < node_count:
        edges.append((0, next_id))
        edges.append((next_id, next_id + 1))
        next_id += 2
    while next_id < node_count:
        edges.append((0, next_id))
        next_id += 1
    return node_count, edges


def make_gadget_chain(node_count):
    edges = []
    next_id = 0
    prev_center = None
    while next_id + 4 < node_count:
        center = next_id
        edges.append((center, next_id + 1))
        edges.append((next_id + 1, next_id + 2))
        edges.append((center, next_id + 3))
        edges.append((next_id + 3, next_id + 4))
        if prev_center is not None:
            edges.append((prev_center, center))
        prev_center = center
        next_id += 5
    while next_id < node_count:
        parent = prev_center if prev_center is not None else 0
        edges.append((parent, next_id))
        next_id += 1
    return node_count, edges


def enumerate_labeled_trees(node_count):
    if node_count == 1:
        return [(1, [])]
    if node_count == 2:
        return [(2, [(0, 1)])]
    trees = []
    total = node_count ** (node_count - 2)
    for mask in range(total):
        val = mask
        code = []
        for _ in range(node_count - 2):
            code.append(val % node_count)
            val //= node_count
        deg = [1] * node_count
        for x in code:
            deg[x] += 1
        ptr = 0
        while deg[ptr] != 1:
            ptr += 1
        leaf = ptr
        edges = []
        for x in code:
            edges.append((leaf, x))
            deg[leaf] -= 1
            deg[x] -= 1
            if deg[x] == 1 and x < ptr:
                leaf = x
            else:
                ptr += 1
                while ptr < node_count and deg[ptr] != 1:
                    ptr += 1
                leaf = ptr
        last = [i for i in range(node_count) if deg[i] == 1]
        edges.append((last[0], last[1]))
        trees.append((node_count, edges))
    return trees


def verify_oracle():
    sample_cases = [
        (4, [(0, 1), (0, 2), (0, 3)], 1),
        (6, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)], 1),
        (7, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (3, 6)], 2),
        (1, [], 0),
    ]
    for node_count, edges, expected in sample_cases:
        assert dp_oracle_one(node_count, edges) == expected
        assert line_graph_oracle(node_count, edges) == expected
    for node_count in range(1, 6):
        for n_val, edges in enumerate_labeled_trees(node_count):
            assert dp_oracle_one(n_val, edges) == line_graph_oracle(n_val, edges)
    rng = random.Random(20261222)
    for _ in range(60):
        n_val = rng.randint(2, 10)
        _, edges = make_random_tree(n_val, rng)
        assert dp_oracle_one(n_val, edges) == line_graph_oracle(n_val, edges)


def build_suite():
    verify_oracle()
    suite = Suite(
        "CODESPTI",
        parse_and_solve,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    sample_text = (
        "3\n"
        "4\n0 1\n0 2\n0 3\n"
        "6\n0 1\n1 2\n2 3\n2 4\n4 5\n"
        "7\n0 1\n1 2\n2 3\n2 4\n4 5\n3 6\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_single", format_cases([(1, [])]))
    suite.add("02_tiny", "n2_edge", format_cases([(2, [(0, 1)])]))
    suite.add("02_tiny", "n3_to_n4", format_cases([
        (3, [(0, 1), (1, 2)]),
        (3, [(0, 2), (1, 2)]),
        make_path(4),
        make_star(4, 3),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4)]),
        (5, [(0, 1), (0, 2), (0, 3), (0, 4)]),
    ]))

    suite.add("03_boundary", "all_n1_t20", format_cases([(1, []) for _ in range(MAX_T)]))
    suite.add("03_boundary", "all_n2_t20", format_cases([(2, [(0, 1)]) for _ in range(MAX_T)]))
    suite.add("03_boundary", "max_star_t1", format_cases([make_star(MAX_N, MAX_N - 1)]))
    suite.add("03_boundary", "max_path_t1", format_cases([make_path(MAX_N)]))
    suite.add("03_boundary", "mixed_min_max", format_cases([
        (1, []),
        (2, [(1, 0)]),
        make_star(MAX_N, 0),
        make_path(MAX_N),
        make_spider_max(MAX_N),
        make_spider_max(MAX_N - 1),
    ]))

    rng_struct = random.Random(7711)
    suite.add("04_structured", "spiders_and_stars", format_cases([
        make_spider([1] * 10),
        make_spider([2] * 3),
        make_spider([2] * 4),
        make_spider([2] * 5),
        make_spider([2] * 6),
        make_spider([3] * 5),
        make_spider([1, 2, 2, 2]),
        make_spider([1, 1, 2, 2, 2]),
        make_spider([1, 2, 3, 4, 5]),
        make_star(500, 250),
    ]))
    suite.add("04_structured", "trees_regular", format_cases([
        make_binary_tree(1023),
        make_kary_tree(1093, 3),
        make_kary_tree(1000, 4),
        make_caterpillar(100, 1, 1),
        make_caterpillar(100, 2, 1),
        make_caterpillar(100, 1, 2),
        make_caterpillar(100, 2, 2),
        make_broom(200, 200),
        make_dumbbell(50, 50, 50),
        relabel_tree(*make_gadget_chain(500), rng_struct),
    ]))
    suite.add("04_structured", "alternating_caterpillars", format_cases([
        make_caterpillar(60, [i % 2 for i in range(60)], 2),
        make_caterpillar(60, [1 + (i % 2) for i in range(60)], 2),
        make_caterpillar(60, [i % 3 for i in range(60)], 2),
        make_caterpillar(60, [2 if i % 4 == 0 else 0 for i in range(60)], 2),
        make_caterpillar(40, [3 if i % 2 == 0 else 1 for i in range(40)], 2),
        make_caterpillar(50, [2 if i % 2 == 0 else 0 for i in range(50)], 3),
    ]))

    rng_adv = random.Random(9933)
    suite.add("05_adversarial", "closed_parent_mix", format_cases([
        make_spider([2, 2, 2, 2, 2, 2, 2]),
        make_spider([2, 2, 2, 2, 2, 2, 2, 1]),
        make_spider([2, 2, 2, 2, 2, 2, 2, 1, 1]),
        relabel_tree(*make_spider_max(501), rng_adv),
        relabel_tree(*make_spider_max(502), rng_adv),
        relabel_tree(*make_gadget_chain(1000), rng_adv),
        make_caterpillar(300, [3 if i % 3 == 0 else 0 for i in range(300)], 2),
        make_caterpillar(300, [2 if i % 2 == 0 else 1 for i in range(300)], 2),
        make_kary_tree(1000, 2),
        make_kary_tree(1000, 3),
    ]))
    adv_deep = []
    for _ in range(5):
        n_val = 2000
        edges = [(0, 1)]
        cur = 1
        while cur + 5 < n_val:
            edges.append((cur, cur + 1))
            edges.append((cur + 1, cur + 2))
            edges.append((cur, cur + 3))
            edges.append((cur + 3, cur + 4))
            edges.append((cur, cur + 5))
            cur += 5
        while cur + 1 < n_val:
            edges.append((cur, cur + 1))
            cur += 1
        adv_deep.append(relabel_tree(n_val, edges, rng_adv))
    suite.add("05_adversarial", "double_leg_spine", format_cases(adv_deep))

    def make_random_block(rng, per_seed):
        chosen = []
        pool = []
        for idx in range(per_seed):
            if idx < 12:
                n_val = rng.randint(1, 20)
            elif idx < 17:
                n_val = rng.randint(21, 120)
            elif idx < 20:
                n_val = rng.randint(121, 400)
            else:
                n_val = rng.randint(1, 10)
            pool.append(n_val)
        for n_val in pool[:MAX_T]:
            chosen.append(make_random_tree(n_val, rng))
        return format_cases(chosen)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    all_small = []
    for n_val in range(1, 6):
        all_small.extend(enumerate_labeled_trees(n_val))
    for batch_idx in range(0, len(all_small), MAX_T):
        suite.add("07_exhaustive", f"b{batch_idx // MAX_T:02d}",
                  format_cases(all_small[batch_idx:batch_idx + MAX_T]))

    suite.add("08_max_input", "stars_max_bytes", format_cases(
        [make_star(MAX_N, MAX_N - 1) for _ in range(MAX_T)]))
    rng_max = random.Random(31415)
    suite.add("08_max_input", "varied_max_n", format_cases(
        [relabel_tree(*make_random_tree(MAX_N, rng_max)[:2], rng_max)
         if i % 4 == 0 else
         (relabel_tree(*make_spider_max(MAX_N), rng_max) if i % 4 == 1 else
          (relabel_tree(*make_path(MAX_N), rng_max) if i % 4 == 2 else
           make_star(MAX_N, MAX_N - 1 - (i % 10))))
         for i in range(MAX_T)]))

    rng_out = random.Random(27182)
    suite.add("09_max_output", "spiders_2500", format_cases(
        [relabel_tree(*make_spider_max(MAX_N), rng_out) for _ in range(MAX_T)]))
    suite.add("09_max_output", "gadgets_2000", format_cases(
        [relabel_tree(*make_gadget_chain(MAX_N), rng_out) for _ in range(MAX_T)]))

    suite.add("10_format", "blank_and_spaces",
              "\n  3  \n\n  4 \n 1   0\n 2 0 \n 3 0\n\n\n"
              "  6\n0  1\n\n1 2\n2 3\n2 4\n4 5\n\n"
              "7\n 0 1 \n1 2\n2 3\n2 4\n4 5\n3 6  \n\n")
    suite.add("10_format", "reversed_edges", format_cases([
        (4, [(3, 0), (2, 0), (1, 0)]),
        (6, [(5, 4), (4, 2), (3, 2), (2, 1), (1, 0)]),
        (7, [(6, 3), (5, 4), (4, 2), (3, 2), (2, 1), (1, 0)]),
    ]))

    suite.add("11_state", "alternating_sizes", format_cases([
        (1, []),
        make_spider_max(MAX_N),
        (1, []),
        (2, [(0, 1)]),
        make_star(MAX_N, 0),
        (7, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (3, 6)]),
        make_path(MAX_N),
        (1, []),
        make_gadget_chain(1000),
        (4, [(0, 1), (0, 2), (0, 3)]),
        make_binary_tree(5000),
        (2, [(1, 0)]),
        make_spider([2] * 30),
        (6, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)]),
        make_star(50, 49),
        (1, []),
        make_spider_max(999),
        (7, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (3, 6)]),
        (1, []),
        (2, [(0, 1)]),
    ]))

    suite.add("12_numeric", "extremes", format_cases([
        (1, []),
        (2, [(0, 1)]),
        make_star(MAX_N, 0),
        make_star(MAX_N, MAX_N - 1),
        make_spider_max(MAX_N),
        make_spider_max(MAX_N - 1),
        make_gadget_chain(MAX_N),
        make_path(MAX_N),
    ]))

    rng_long = random.Random(55123)
    suite.add("13_long_run", "random_20x10000", format_cases(
        [make_random_tree(MAX_N, rng_long) for _ in range(MAX_T)]))
    suite.add("13_long_run", "paths_20x10000", format_cases(
        [relabel_tree(*make_path(MAX_N), rng_long) for _ in range(MAX_T)]))

    rng_ext = random.Random(88421)
    suite.add("14_extreme", "combined_max", format_cases(
        [relabel_tree(*make_spider_max(MAX_N), rng_ext) if i % 2 == 0
         else make_star(MAX_N, MAX_N - 1 - (i // 2))
         for i in range(MAX_T)]))

    suite.add("15_envelope", "no_trailing_nl",
              "3\n4\n0 1\n0 2\n0 3\n6\n0 1\n1 2\n2 3\n2 4\n4 5\n7\n0 1\n1 2\n2 3\n2 4\n4 5\n3 6",
              expected="1\n1\n2\n", raw=True)
    suite.add("15_envelope", "crlf_lines",
              "3\r\n4\r\n0 1\r\n0 2\r\n0 3\r\n6\r\n0 1\r\n1 2\r\n2 3\r\n2 4\r\n4 5\r\n7\r\n0 1\r\n1 2\r\n2 3\r\n2 4\r\n4 5\r\n3 6\r\n",
              expected="1\n1\n2\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs",
              "003\t004\t0000 0001\t0000 0002\t0000 0003\n"
              "0006\t00 01  01 02\t02 03   02 04\t04 05\n"
              "00007\t0 1\t1 2\t2 3\t2 4\t4 5\t3 6\t\n")
    suite.add("15_envelope", "single_line_stream",
              "2 4 0 1 0 2 0 3 7 0 1 1 2 2 3 2 4 4 5 3 6")

    rng_rec = random.Random(60606)
    suite.add("16_recursion", "ordered_paths", format_cases(
        [make_path(MAX_N) for _ in range(MAX_T)]))
    suite.add("16_recursion", "shuffled_paths", format_cases(
        [relabel_tree(*make_path(MAX_N), rng_rec) for _ in range(MAX_T)]))

    rng_mem = random.Random(70707)
    suite.add("17_memory", "max_adjacency", format_cases([
        make_star(MAX_N, 0),
        make_star(MAX_N, MAX_N - 1),
        make_path(MAX_N),
        make_binary_tree(MAX_N),
        make_kary_tree(MAX_N, 3),
        make_spider_max(MAX_N),
        make_gadget_chain(MAX_N),
        make_caterpillar(2000, 2, 2),
        make_broom(5000, 5000),
        make_dumbbell(4000, 2000, 4000),
        *[make_random_tree(MAX_N, rng_mem) for _ in range(10)],
    ]))

    suite.skip(
        "18_precision",
        "Problem uses only exact non-negative integer counts of cities, roads, and robots with no floating-point values, division rounding, or real-number tolerances.",
    )
    suite.skip(
        "19_collision",
        "Solution uses flat arrays indexed by city IDs from 0 to N-1 with no hash tables, sets, maps, or string keys that could collide.",
    )

    trap_trees = [
        (4, [(0, 1), (0, 2), (0, 3)]),
        (6, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)]),
        (7, [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (3, 6)]),
        make_spider([2, 2, 2]),
        make_spider([2, 2, 2, 1]),
        make_spider([2, 2, 2, 1, 1]),
        make_spider([1, 1, 1, 1, 1, 1]),
        (9, [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (0, 7), (7, 8)]),
        (11, [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (0, 7), (7, 8), (0, 9), (9, 10)]),
        (10, [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (0, 6), (6, 7), (7, 8), (6, 9)]),
        make_caterpillar(10, 1, 2),
        make_caterpillar(10, 2, 2),
        make_binary_tree(15),
        make_binary_tree(31),
        make_kary_tree(13, 3),
        make_broom(5, 5),
        make_dumbbell(4, 3, 4),
    ]
    suite.add("20_heuristic_trap", "counterexamples", format_cases(trap_trees))

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
