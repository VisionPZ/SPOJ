#!/usr/bin/env python3
import itertools
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 50000
MAX_Q = 50000
MAX_T = 10
MAX_INPUT_TARGET = 13888903
MAX_OUTPUT_TARGET = 6860000

SAMPLE_INPUT = """1
3
0 1
1 2
2
1 2 2
0 2 -1
"""


def parse_int(token):
    if token.startswith("-"):
        stripped = token[1:].lstrip("0")
        return -int(stripped) if stripped else 0
    stripped = token.lstrip("0")
    return int(stripped) if stripped else 0


def parse_cases(text):
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    case_count = parse_int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        node_count = parse_int(tokens[pos])
        pos += 1
        edges = []
        for _ in range(node_count - 1):
            first_node = parse_int(tokens[pos])
            second_node = parse_int(tokens[pos + 1])
            pos += 2
            edges.append((first_node, second_node))
        query_count = parse_int(tokens[pos])
        pos += 1
        queries = []
        for _ in range(query_count):
            first_node = parse_int(tokens[pos])
            second_node = parse_int(tokens[pos + 1])
            delta_value = parse_int(tokens[pos + 2])
            pos += 3
            queries.append((first_node, second_node, delta_value))
        cases.append((node_count, edges, queries))
    return cases


def naive_solve_case(node_count, edges, queries):
    adj = [[] for _ in range(node_count)]
    for first_node, second_node in edges:
        adj[first_node].append(second_node)
        adj[second_node].append(first_node)
    parent = [-1] * node_count
    depth = [0] * node_count
    order = [0]
    idx = 0
    while idx < len(order):
        curr = order[idx]
        idx += 1
        for nxt in adj[curr]:
            if nxt != parent[curr]:
                parent[nxt] = curr
                depth[nxt] = depth[curr] + 1
                order.append(nxt)
    nymphs = [0] * node_count
    lines = []
    for first_node, second_node, delta_value in queries:
        if delta_value == -1:
            lines.append(f"{nymphs[first_node]} {nymphs[second_node]}")
        elif delta_value > 0:
            left = first_node
            right = second_node
            while depth[left] > depth[right]:
                nymphs[left] += delta_value
                left = parent[left]
            while depth[right] > depth[left]:
                nymphs[right] += delta_value
                right = parent[right]
            while left != right:
                nymphs[left] += delta_value
                nymphs[right] += delta_value
                left = parent[left]
                right = parent[right]
            nymphs[left] += delta_value
    return lines


def oracle_solve_case(node_count, edges, queries):
    if not any(delta_value == -1 for _, _, delta_value in queries):
        return []
    adj = [[] for _ in range(node_count)]
    for first_node, second_node in edges:
        adj[first_node].append(second_node)
        adj[second_node].append(first_node)
    parent = [-1] * node_count
    depth = [0] * node_count
    order = [0]
    idx = 0
    while idx < len(order):
        curr = order[idx]
        idx += 1
        d = depth[curr] + 1
        p = parent[curr]
        for nxt in adj[curr]:
            if nxt != p:
                parent[nxt] = curr
                depth[nxt] = d
                order.append(nxt)

    log_count = node_count.bit_length()
    up = [parent[:]]
    for bit in range(1, log_count):
        prev = up[bit - 1]
        cur = [-1] * node_count
        for node in range(node_count):
            mid = prev[node]
            if mid != -1:
                cur[node] = prev[mid]
        up.append(cur)

    tin = [0] * node_count
    tout = [0] * node_count
    timer = 0
    stack = [(0, 0)]
    while stack:
        curr, state = stack.pop()
        if state == 0:
            tin[curr] = timer
            timer += 1
            stack.append((curr, 1))
            p = parent[curr]
            for nxt in adj[curr]:
                if nxt != p:
                    stack.append((nxt, 0))
        else:
            tout[curr] = timer - 1

    def lca(left, right):
        if depth[left] < depth[right]:
            left, right = right, left
        diff = depth[left] - depth[right]
        bit = 0
        while diff:
            if diff & 1:
                left = up[bit][left]
            diff >>= 1
            bit += 1
        if left == right:
            return left
        for bit in range(log_count - 1, -1, -1):
            if up[bit][left] != up[bit][right]:
                left = up[bit][left]
                right = up[bit][right]
        return parent[left]

    size = 1
    while size < node_count:
        size <<= 1
    segtree = [0] * (2 * size)

    def point_add(pos, delta):
        idx_s = size + pos
        while idx_s:
            segtree[idx_s] += delta
            idx_s >>= 1

    def range_sum(left, right):
        left += size
        right += size
        total = 0
        while left <= right:
            if left & 1:
                total += segtree[left]
                left += 1
            if not (right & 1):
                total += segtree[right]
                right -= 1
            left >>= 1
            right >>= 1
        return total

    lines = []
    for first_node, second_node, delta_value in queries:
        if delta_value == -1:
            first_val = range_sum(tin[first_node], tout[first_node])
            second_val = range_sum(tin[second_node], tout[second_node])
            lines.append(f"{first_val} {second_val}")
        elif delta_value > 0:
            anc = lca(first_node, second_node)
            point_add(tin[first_node], delta_value)
            point_add(tin[second_node], delta_value)
            point_add(tin[anc], -delta_value)
            above = parent[anc]
            if above != -1:
                point_add(tin[above], -delta_value)
    return lines


def oracle(text):
    out_lines = []
    for node_count, edges, queries in parse_cases(text):
        out_lines.extend(oracle_solve_case(node_count, edges, queries))
    return "\n".join(out_lines) + "\n" if out_lines else ""


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == "0 2\n"
    simple = "1\n5\n0 1\n0 2\n1 3\n1 4\n4\n3 4 5\n0 3 -1\n2 4 3\n1 2 -1\n"
    assert oracle(simple) == "0 5\n8 3\n"
    zero_out = "1\n2\n0 1\n2\n0 1 10\n1 0 0\n"
    assert oracle(zero_out) == ""
    rng = random.Random(12345)
    for _ in range(40):
        node_count = rng.randint(2, 30)
        edges = [(rng.randrange(i), i) for i in range(1, node_count)]
        queries = []
        for _ in range(50):
            first_node, second_node = rng.sample(range(node_count), 2)
            delta_value = -1 if rng.random() < 0.45 else rng.randint(0, 100)
            queries.append((first_node, second_node, delta_value))
        assert oracle_solve_case(node_count, edges, queries) == naive_solve_case(node_count, edges, queries)


def format_case(node_count, edges, queries):
    lines = [str(node_count)]
    lines.extend(f"{u} {v}" for u, v in edges)
    lines.append(str(len(queries)))
    lines.extend(f"{a} {b} {k}" for a, b, k in queries)
    return "\n".join(lines)


def format_multi(cases):
    parts = [str(len(cases))]
    for node_count, edges, queries in cases:
        parts.append(format_case(node_count, edges, queries))
    return "\n".join(parts) + "\n"


def chain_edges(node_count, order=None):
    if order is None:
        return [(i, i + 1) for i in range(node_count - 1)]
    return [(order[i], order[i + 1]) for i in range(node_count - 1)]


def star_edges(node_count, center=0):
    return [(center, i) for i in range(node_count) if i != center]


def binary_tree_edges(node_count, perm=None):
    if perm is None:
        return [((i - 1) // 2, i) for i in range(1, node_count)]
    return [(perm[(i - 1) // 2], perm[i]) for i in range(1, node_count)]


def random_tree_edges(rng, node_count):
    perm = list(range(node_count))
    rng.shuffle(perm)
    edges = []
    for idx in range(1, node_count):
        parent_idx = rng.randrange(idx)
        edges.append((perm[parent_idx], perm[idx]))
    rng.shuffle(edges)
    return edges


def max_input_tree_edges():
    edges = [(i, i + 1) for i in range(10000, MAX_N - 1)]
    for leaf in range(10000):
        edges.append((leaf, 10000 + leaf))
    return edges


def build_max_input():
    edges = max_input_tree_edges()
    queries = [(49998, 49999, 100)] * MAX_Q
    edge_block = "\n".join(f"{u} {v}" for u, v in edges)
    query_block = "\n".join(f"{a} {b} {k}" for a, b, k in queries)
    single = f"{MAX_N}\n{edge_block}\n{MAX_Q}\n{query_block}"
    return f"{MAX_T}\n" + "\n".join([single] * MAX_T) + "\n"


def build_max_output():
    edges = star_edges(MAX_N, center=0)
    queries = [(0, 1, 100)] * 1000 + [(0, 1, -1)] * (MAX_Q - 1000)
    edge_block = "\n".join(f"{u} {v}" for u, v in edges)
    query_block = "\n".join(f"{a} {b} {k}" for a, b, k in queries)
    single = f"{MAX_N}\n{edge_block}\n{MAX_Q}\n{query_block}"
    return f"{MAX_T}\n" + "\n".join([single] * MAX_T) + "\n"


def make_random_block(rng, per_seed):
    case_count = rng.randint(2, 4)
    cases = []
    remaining_queries = per_seed
    for idx in range(case_count):
        node_count = rng.randint(2, 60) if idx < case_count - 1 else rng.randint(5, 80)
        shape = rng.randrange(4)
        if shape == 0:
            edges = random_tree_edges(rng, node_count)
        elif shape == 1:
            perm = list(range(node_count))
            rng.shuffle(perm)
            edges = chain_edges(node_count, perm)
        elif shape == 2:
            edges = star_edges(node_count, rng.randrange(node_count))
        else:
            perm = list(range(node_count))
            rng.shuffle(perm)
            edges = binary_tree_edges(node_count, perm)
        if idx == case_count - 1:
            q_count = max(2, remaining_queries)
        else:
            q_count = rng.randint(max(2, remaining_queries // 4), max(2, remaining_queries // 2))
            remaining_queries = max(2, remaining_queries - q_count)
        queries = []
        for _ in range(q_count):
            first_node, second_node = rng.sample(range(node_count), 2)
            roll = rng.random()
            if roll < 0.4:
                delta_value = -1
            elif roll < 0.48:
                delta_value = 0
            elif roll < 0.56:
                delta_value = 100
            else:
                delta_value = rng.randint(1, 99)
            queries.append((first_node, second_node, delta_value))
        cases.append((node_count, edges, queries))
    return format_multi(cases)


def prufer_to_edges(code):
    node_count = len(code) + 2
    degree = [1] * node_count
    for node in code:
        degree[node] += 1
    edges = []
    for node in code:
        for leaf in range(node_count):
            if degree[leaf] == 1:
                edges.append((leaf, node))
                degree[leaf] -= 1
                degree[node] -= 1
                break
    remaining = [i for i in range(node_count) if degree[i] == 1]
    edges.append((remaining[0], remaining[1]))
    return edges


def build_exhaustive():
    items = []
    n3_cases = []
    for center in range(3):
        edges = prufer_to_edges([center])
        queries = []
        for a, b in itertools.permutations(range(3), 2):
            queries.append((a, b, (a + b + center + 1) % 7 + 1))
            queries.append((a, b, -1))
        n3_cases.append((3, edges, queries))
    items.append(("all_n3_trees", format_multi(n3_cases)))

    all_n4 = [prufer_to_edges(list(code)) for code in itertools.product(range(4), repeat=2)]
    for chunk_idx, start in enumerate((0, 8)):
        chunk = []
        for tree_idx, edges in enumerate(all_n4[start:start + 8]):
            queries = []
            for step, (a, b) in enumerate(itertools.permutations(range(4), 2)):
                queries.append((a, b, (step + tree_idx) % 5))
                if step % 2 == 1:
                    queries.append((b, a, -1))
            queries.append((0, 3, -1))
            queries.append((1, 2, -1))
            chunk.append((4, edges, queries))
        items.append((f"all_n4_trees_{chunk_idx}", format_multi(chunk)))
    return items


def build_suite():
    verify_oracle()
    suite = Suite(
        "WPC5H",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n2_query_then_update", format_multi([(2, [(0, 1)], [(0, 1, -1), (0, 1, 5)])]))
    suite.add("02_tiny", "n2_zero_update", format_multi([(2, [(0, 1)], [(0, 1, 0), (1, 0, -1)])]))
    suite.add("02_tiny", "n2_max_k_update", format_multi([(2, [(0, 1)], [(1, 0, 100), (0, 1, -1)])]))
    suite.add("02_tiny", "n2_all_queries", format_multi([(2, [(0, 1)], [(0, 1, -1), (1, 0, -1)])]))
    suite.add("02_tiny", "n2_all_updates_empty_out", format_multi([(2, [(0, 1)], [(0, 1, 3), (1, 0, 7)])]))
    suite.add("02_tiny", "n3_root_touch", format_multi([(3, [(1, 0), (2, 0)], [(1, 2, 4), (0, 1, -1), (1, 2, -1)])]))

    suite.add("03_boundary", "t10_min_cases", format_multi([(2, [(0, 1)], [(0, 1, idx * 10), (1, 0, -1)]) for idx in range(MAX_T)]))
    suite.add("03_boundary", "max_n_min_q", format_multi([(MAX_N, chain_edges(MAX_N), [(0, MAX_N - 1, 100), (0, MAX_N - 1, -1)])]))
    suite.add("03_boundary", "min_n_max_q", format_multi([(2, [(0, 1)], [(0, 1, 100) if i % 2 == 0 else (1, 0, -1) for i in range(MAX_Q)])]))
    suite.add("03_boundary", "k_edge_values", format_multi([(4, [(0, 1), (1, 2), (2, 3)], [(0, 3, 0), (0, 3, 1), (0, 3, 100), (0, 3, -1), (1, 2, 0), (1, 2, -1)])]))

    suite.add("04_structured", "chain_inc", format_multi([(500, chain_edges(500), [(0, 499, 10), (250, 499, 5), (0, 250, -1), (251, 499, -1)])]))
    suite.add("04_structured", "chain_dec", format_multi([(500, chain_edges(500, list(range(499, -1, -1))), [(0, 499, 7), (100, 300, 3), (0, 200, -1), (300, 499, -1)])]))
    suite.add("04_structured", "star_center_0", format_multi([(500, star_edges(500, 0), [(1, 2, 9), (3, 499, 4), (0, 1, -1), (2, 3, -1), (498, 499, -1)])]))
    suite.add("04_structured", "star_center_last", format_multi([(500, star_edges(500, 499), [(0, 1, 11), (0, 2, 22), (499, 0, -1), (1, 2, -1)])]))
    suite.add("04_structured", "binary_tree", format_multi([(511, binary_tree_edges(511), [(255, 510, 6), (0, 300, 2), (1, 2, -1), (255, 510, -1)])]))
    caterpillar = [(i, i + 1) for i in range(200)] + [(i, 201 + i) for i in range(200)]
    suite.add("04_structured", "caterpillar", format_multi([(401, caterpillar, [(201, 400, 5), (0, 250, 8), (100, 301, -1), (200, 400, -1)])]))
    broom = [(i, i + 1) for i in range(150)] + [(150, i) for i in range(151, 300)]
    suite.add("04_structured", "broom", format_multi([(300, broom, [(0, 299, 13), (151, 298, 7), (150, 0, -1), (151, 299, -1)])]))

    adv_rng = random.Random(9001)
    adv_cat_n = 4000
    adv_cat_edges = [(i, i + 1) for i in range(1999)] + [(i, 2000 + i) for i in range(2000)]
    adv_cat_q = []
    for i in range(2000):
        u = 2000 + (i % 2000)
        v = 2000 + ((1999 - i) % 2000)
        if u == v:
            v = (v + 1) % 2000 + 2000
        adv_cat_q.append((u, v, -1 if i % 2 else 100))
    suite.add("05_adversarial", "light_edge_switching", format_multi([(adv_cat_n, adv_cat_edges, adv_cat_q)]))

    double_star_n = 4000
    double_star = [(0, i) for i in range(1, 2000)] + [(0, 2000)] + [(2000, i) for i in range(2001, double_star_n)]
    ds_q = []
    for i in range(3000):
        u = 1 + (i % 1999)
        v = 2001 + (i % 1999)
        ds_q.append((u, v, -1 if i % 3 == 0 else (i % 101)))
    suite.add("05_adversarial", "double_star_bridge", format_multi([(double_star_n, double_star, ds_q)]))

    rev_perm = list(range(4000 - 1, -1, -1))
    adv_chain_q = [(0, 3999, 100) if i % 2 == 0 else (i % 2000, 3999 - (i % 2000), -1) for i in range(3000)]
    suite.add("05_adversarial", "reversed_chain_diameter", format_multi([(4000, chain_edges(4000, rev_perm), adv_chain_q)]))

    shuffled_bin_perm = list(range(4095))
    adv_rng.shuffle(shuffled_bin_perm)
    adv_bin_q = []
    for i in range(3000):
        u, v = adv_rng.sample(range(2047, 4095), 2)
        adv_bin_q.append((shuffled_bin_perm[u], shuffled_bin_perm[v], -1 if i % 2 else 97))
    suite.add("05_adversarial", "shuffled_binary_leaves", format_multi([(4095, binary_tree_edges(4095, shuffled_bin_perm), adv_bin_q)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "max_input_t10", build_max_input(), raw=True, expected="")
    suite.add("09_max_output", "max_output_t10", build_max_output(), raw=True, expected=oracle(build_max_output()))

    blank_lines = "\n\n1\n\n3\n\n0   1\n1\t2\n\n3\n\n  1   2   2  \n\n0  2  -1\n\n1  0  -1  \n\n"
    suite.add("10_format", "blanks_and_spaces", blank_lines)
    repeated_q = format_multi([(4, [(0, 1), (1, 2), (2, 3)], [(0, 3, 5)] * 5 + [(0, 3, -1)] * 5)])
    suite.add("10_format", "repeated_queries", repeated_q)

    state_mixed = [
        (500, chain_edges(500), [(0, 499, 100), (250, 499, -1)]),
        (2, [(0, 1)], [(0, 1, -1), (0, 1, 7), (1, 0, -1)]),
        (300, star_edges(300, 150), [(0, 299, -1), (10, 20, 15), (150, 20, -1)]),
        (3, [(0, 2), (2, 1)], [(0, 1, -1), (0, 2, 12), (0, 1, -1)]),
        (400, binary_tree_edges(400), [(399, 398, -1), (0, 399, 10), (0, 399, -1)]),
    ]
    suite.add("11_state", "mixed_sizes_no_leak", format_multi(state_mixed))
    ident_case = (6, [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5)], [(2, 5, 11), (0, 4, 7), (1, 3, -1), (2, 5, -1)])
    suite.add("11_state", "ten_identical_cases", format_multi([ident_case] * MAX_T))

    suite.add("12_numeric", "max_nymphs_near_5e6", format_multi([(2, [(0, 1)], [(0, 1, 100)] * (MAX_Q - 1) + [(0, 1, -1)])]))
    suite.add("12_numeric", "untouched_vs_max", format_multi([(3, [(0, 1), (1, 2)], [(1, 2, 100)] * (MAX_Q - 2) + [(0, 1, -1), (0, 2, -1)])]))
    pow10_queries = (
        [(0, 1, 10), (0, 1, -1)]
        + [(0, 1, 90), (0, 1, -1)]
        + [(0, 1, 100)] * 9 + [(0, 1, -1)]
        + [(0, 1, 100)] * 90 + [(0, 1, -1)]
        + [(0, 1, 100)] * 900 + [(0, 1, -1)]
        + [(0, 1, 100)] * 9000 + [(0, 1, -1)]
    )
    suite.add("12_numeric", "powers_of_ten_digits", format_multi([(3, [(0, 1), (0, 2)], pow10_queries)]))

    long_run_cases = []
    lr_rng = random.Random(20261222)
    for idx in range(5):
        if idx == 0:
            edges = chain_edges(MAX_N)
            queries = [(0, MAX_N - 1, 100) if q % 2 == 0 else (q % (MAX_N - 1), MAX_N - 1, -1) for q in range(MAX_Q)]
        elif idx == 1:
            edges = star_edges(MAX_N, 0)
            queries = [(1 + q % (MAX_N - 1), 1 + (q + 7) % (MAX_N - 1), 100 if q % 2 == 0 else -1) for q in range(MAX_Q)]
        elif idx == 2:
            edges = binary_tree_edges(MAX_N)
            queries = [(q % 20000, MAX_N - 1 - (q % 20000), 100 if q % 2 == 0 else -1) for q in range(MAX_Q)]
        elif idx == 3:
            perm = list(range(MAX_N))
            lr_rng.shuffle(perm)
            edges = chain_edges(MAX_N, perm)
            queries = [(perm[q % 10000], perm[MAX_N - 1 - (q % 10000)], 50 if q % 3 else -1) for q in range(MAX_Q)]
        else:
            edges = [(i, i + 1) for i in range(24999)] + [(i, 25000 + i) for i in range(25000)]
            queries = [(25000 + (q % 24999), 49999 - (q % 24999), 100 if q % 2 == 0 else -1) for q in range(MAX_Q)]
        long_run_cases.append((MAX_N, edges, queries))
    suite.add("13_long_run", "five_max_mixed_shapes", format_multi(long_run_cases))

    ext_cases = []
    for idx in range(MAX_T):
        edges = chain_edges(MAX_N) if idx % 2 == 0 else binary_tree_edges(MAX_N)
        queries = [(0, MAX_N - 1, 100)] * 20000 + [(0, MAX_N - 1, -1)] * 30000
        ext_cases.append((MAX_N, edges, queries))
    suite.add("14_extreme", "t10_max_n_q_k_7digit_out", format_multi(ext_cases))

    no_nl = "1\n3\n0 1\n1 2\n2\n1 2 2\n0 2 -1"
    suite.add("15_envelope", "no_trailing_newline", no_nl, raw=True, expected=oracle(no_nl))
    crlf_in = "1\r\n3\r\n0 1\r\n1 2\r\n2\r\n1 2 2\r\n0 2 -1\r\n"
    suite.add("15_envelope", "crlf_endings", crlf_in, raw=True, expected=oracle(crlf_in))
    leading_zeros = "0001\n0003\n0000 0001\n0001 0002\n0003\n0001 0002 0010\n0000 0002 0000\n0000 0002 -0001\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros)
    tabs_only = "1\t3\t0\t1\t1\t2\t2\t1\t2\t2\t0\t2\t-1\n"
    suite.add("15_envelope", "tabs_separators", tabs_only)
    huge_ws = "1" + (" " * 12000) + "3\n0 1\n1 2\n2\n1 2 2\n0 2 -1"
    suite.add("15_envelope", "huge_whitespace_no_nl", huge_ws, raw=True, expected=oracle(huge_ws))
    huge_zero_tok = ("0" * 300000) + "1\n3\n0 1\n1 2\n2\n1 2 2\n0 2 -1\n"
    suite.add("15_envelope", "huge_leading_zero_token", huge_zero_tok)

    deep_chain_q = [(0, MAX_N - 1, 10), (0, MAX_N // 2, 5), (MAX_N // 2, MAX_N - 1, -1), (0, MAX_N - 1, -1)]
    suite.add("16_recursion", "deep_chain_50000", format_multi([(MAX_N, chain_edges(MAX_N), deep_chain_q)]))
    deep_rev = list(range(MAX_N - 1, -1, -1))
    suite.add("16_recursion", "deep_chain_rev_50000", format_multi([(MAX_N, chain_edges(MAX_N, deep_rev), deep_chain_q)]))

    mem_queries = [(0, MAX_N - 1, 100)] + [(i, MAX_N - 1 - i, 1) for i in range(1, 20000)] + [(i, i + 1, -1) for i in range(1, 10000)]
    suite.add("17_memory", "max_adjacency_and_tables", format_multi([(MAX_N, star_edges(MAX_N, 25000), mem_queries)]))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact non-negative integers (k in [-1, 100], sums up to 5000000); the statement has no floating point, division, or rounding.",
    )
    suite.skip(
        "19_collision",
        "Nodes are dense 0-indexed integers 0..n-1 with no string or arbitrary keys, so no hash table or collision-prone container is needed.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every update and query is deterministic exact path addition and point lookup on a tree; the statement involves no optimization, greedy choice, or approximation.",
    )

    report = suite.write()
    print(f"WPC5H generated: cases={report['case_count']} seeds={report['random_seed_count']} "
          f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
          f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
