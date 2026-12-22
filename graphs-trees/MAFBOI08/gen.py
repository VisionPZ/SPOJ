#!/usr/bin/env python3
import argparse
import collections
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**15
SAMPLE_INPUT = """5 6
5 3
2
4
8
3
10
1 5
1 2
2 4
4 5
2 3
3 4"""


def parse_case(text):
    tokens = [int(tok) for tok in text.split()]
    n = tokens[0]
    m = tokens[1]
    a = tokens[2] - 1
    b = tokens[3] - 1
    costs = tokens[4:4 + n]
    edges = []
    pos = 4 + n
    for _ in range(m):
        u = tokens[pos] - 1
        v = tokens[pos + 1] - 1
        edges.append((u, v))
        pos += 2
    assert pos == len(tokens)
    return n, m, a, b, costs, edges


def format_case(n, a, b, costs, edges):
    lines = [f"{n} {len(edges)}", f"{a + 1} {b + 1}"]
    lines.extend(str(c) for c in costs)
    lines.extend(f"{u + 1} {v + 1}" for u, v in edges)
    return "\n".join(lines)


def make_simple_edges(pairs):
    seen = set()
    result = []
    for u, v in pairs:
        if u == v:
            continue
        if u > v:
            u, v = v, u
        if (u, v) not in seen:
            seen.add((u, v))
            result.append((u, v))
    return result


def is_valid_cut(n, a, b, edges, cut_zero):
    if a in cut_zero or b in cut_zero:
        return True
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    seen[a] = True
    queue = collections.deque([a])
    while queue:
        cur = queue.popleft()
        if cur == b:
            return False
        for nxt in adj[cur]:
            if not seen[nxt] and nxt not in cut_zero:
                seen[nxt] = True
                queue.append(nxt)
    return True


def brute_min_cut_cost(n, a, b, costs, edges):
    if a == b:
        return costs[a]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    best = min(costs[a], costs[b])
    others = [i for i in range(n) if i != a and i != b]
    for mask in range(1 << len(others)):
        total = 0
        blocked = set()
        for bit, node in enumerate(others):
            if (mask >> bit) & 1:
                total += costs[node]
                blocked.add(node)
        if total >= best:
            continue
        if is_valid_cut(n, a, b, edges, blocked):
            best = total
    return best


def push_relabel_oracle(n, a, b, costs, edges):
    node_count = 2 * n
    source = a
    sink = b + n
    graph = [[] for _ in range(node_count)]

    def add_edge(u, v, cap):
        fwd = [v, cap, len(graph[v])]
        rev = [u, 0, len(graph[u])]
        graph[u].append(fwd)
        graph[v].append(rev)

    for v in range(n):
        add_edge(v, v + n, costs[v])
    for u, v in edges:
        add_edge(u + n, v, INF)
        add_edge(v + n, u, INF)

    height = [0] * node_count
    excess = [0] * node_count
    count = [0] * (2 * node_count + 2)
    cur_arc = [0] * node_count
    in_queue = [False] * node_count
    buckets = [[] for _ in range(2 * node_count + 2)]
    max_height = 0

    height[source] = node_count
    count[0] = node_count - 1
    count[node_count] = 1
    in_queue[source] = True
    in_queue[sink] = True

    for edge in graph[source]:
        cap = edge[1]
        if cap > 0:
            edge[1] = 0
            rev = graph[edge[0]][edge[2]]
            rev[1] += cap
            excess[edge[0]] += cap
            excess[source] -= cap
            if not in_queue[edge[0]]:
                in_queue[edge[0]] = True
                buckets[height[edge[0]]].append(edge[0])

    def enqueue(v):
        nonlocal max_height
        if not in_queue[v] and excess[v] > 0:
            in_queue[v] = True
            h = height[v]
            buckets[h].append(v)
            if h > max_height:
                max_height = h

    def gap(h):
        nonlocal max_height
        for v in range(node_count):
            if v != source and v != sink and h <= height[v] < node_count:
                count[height[v]] -= 1
                height[v] = node_count + 1
                count[height[v]] += 1
                cur_arc[v] = 0
                if in_queue[v]:
                    buckets[height[v]].append(v)
                    if height[v] > max_height:
                        max_height = height[v]

    while max_height >= 0:
        if not buckets[max_height]:
            max_height -= 1
            continue
        u = buckets[max_height].pop()
        if height[u] != max_height or u == source or u == sink:
            continue
        in_queue[u] = False
        while excess[u] > 0:
            if cur_arc[u] >= len(graph[u]):
                old_h = height[u]
                min_h = 2 * node_count + 1
                for edge in graph[u]:
                    if edge[1] > 0 and height[edge[0]] < min_h:
                        min_h = height[edge[0]]
                count[old_h] -= 1
                height[u] = min_h + 1
                count[height[u]] += 1
                cur_arc[u] = 0
                if count[old_h] == 0 and 0 < old_h < node_count:
                    gap(old_h)
                if height[u] >= node_count:
                    if excess[u] > 0:
                        enqueue(u)
                    break
            else:
                edge = graph[u][cur_arc[u]]
                if edge[1] > 0 and height[u] == height[edge[0]] + 1:
                    delta = excess[u] if excess[u] < edge[1] else edge[1]
                    edge[1] -= delta
                    graph[edge[0]][edge[2]][1] += delta
                    excess[u] -= delta
                    excess[edge[0]] += delta
                    enqueue(edge[0])
                else:
                    cur_arc[u] += 1

    flow_val = excess[sink]
    rev_seen = [False] * node_count
    rev_seen[sink] = True
    queue = collections.deque([sink])
    while queue:
        cur = queue.popleft()
        for edge in graph[cur]:
            rev = graph[edge[0]][edge[2]]
            if rev[1] > 0 and not rev_seen[edge[0]]:
                rev_seen[edge[0]] = True
                queue.append(edge[0])

    cut = []
    cut_cost = 0
    for v in range(n):
        if not rev_seen[v] and rev_seen[v + n]:
            cut.append(v)
            cut_cost += costs[v]

    assert cut_cost == flow_val, f"cut {cut_cost} != flow {flow_val}"
    assert is_valid_cut(n, a, b, edges, set(cut)), "invalid cut"
    return cut, flow_val


def oracle(text):
    n, m, a, b, costs, edges = parse_case(text)
    cut, flow_val = push_relabel_oracle(n, a, b, costs, edges)
    if n <= 12:
        brute_val = brute_min_cut_cost(n, a, b, costs, edges)
        assert flow_val == brute_val, f"oracle {flow_val} != brute {brute_val}"
    return " ".join(str(v + 1) for v in cut) + "\n"


def trace_worked_example():
    lines = ["Sample graph (n=5, m=6, harbour=5, warehouse=3):"]
    n, m, a, b, costs, edges = parse_case(SAMPLE_INPUT)
    cut, flow_val = push_relabel_oracle(n, a, b, costs, edges)
    lines.append(f"  station costs: {costs}")
    lines.append("  split nodes: 1..5 are in-nodes, 6..10 are out-nodes")
    lines.append(f"  source = in(5) = 5, sink = out(3) = 8")
    lines.append("  augmenting paths in split network:")
    lines.append("    in(5)->out(5)->in(1)->out(1)->in(2)->out(2)->in(3)->out(3), flow +2 (saturates 1->6)")
    lines.append("    in(5)->out(5)->in(4)->out(4)->in(3)->out(3), flow +3 (saturates 4->9)")
    lines.append(f"  maximum flow = {flow_val}")
    lines.append("  reachable from in(5) in residual graph: {1, 4, 5, 10}")
    lines.append(f"  stations with in(v) reachable and out(v) unreachable: {[v + 1 for v in cut]}")
    lines.append(f"  total cost = {sum(costs[v] for v in cut)}")
    lines.append(f"  output: {' '.join(str(v + 1) for v in cut)}")
    return "\n".join(lines)


def connected_random_graph(rng, n, density, cost_mode):
    order = list(range(n))
    rng.shuffle(order)
    pairs = []
    for i in range(1, n):
        parent = rng.randint(0, i - 1)
        pairs.append((order[parent], order[i]))
    max_edges = n * (n - 1) // 2
    target_edges = min(max_edges, max(len(pairs), int(max_edges * density)))
    if target_edges > len(pairs):
        if density >= 0.45:
            all_pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
            edge_set = set((min(u, v), max(u, v)) for u, v in pairs)
            rem = [p for p in all_pairs if p not in edge_set]
            rng.shuffle(rem)
            pairs.extend(rem[:target_edges - len(pairs)])
        else:
            edge_set = set((min(u, v), max(u, v)) for u, v in pairs)
            while len(edge_set) < target_edges:
                u = rng.randrange(n)
                v = rng.randrange(n)
                if u != v:
                    edge_set.add((min(u, v), max(u, v)))
            pairs = list(edge_set)
    edges = make_simple_edges(pairs)
    rng.shuffle(edges)

    if cost_mode == "small":
        costs = [rng.randint(1, 20) for _ in range(n)]
    elif cost_mode == "full":
        costs = [rng.randint(1, 10_000_000) for _ in range(n)]
    elif cost_mode == "bimodal":
        costs = [rng.choice([1, 2, 3, 9_999_999, 10_000_000]) for _ in range(n)]
    elif cost_mode == "power2":
        costs = [1 << rng.randint(0, 23) for _ in range(n)]
    else:
        costs = [rng.randint(1, 1000) for _ in range(n)]

    a = rng.randrange(n)
    b = rng.randrange(n)
    if a == b and rng.random() > 0.12:
        b = (b + rng.randint(1, n - 1)) % n
    return n, a, b, costs, edges


def max_input_case():
    n = 200
    a = 198
    b = 199
    costs = [10_000_000] * n
    edges = [(u, v) for u in range(n) for v in range(u + 1, n)]
    return format_case(n, a, b, costs, edges)


def max_output_case():
    n = 200
    a = 0
    b = 1
    costs = [10_000_000, 10_000_000] + [1] * (n - 2)
    edges = []
    for v in range(2, n):
        edges.append((0, v))
        edges.append((1, v))
    edges = make_simple_edges(edges)
    return format_case(n, a, b, costs, edges)


def build_suite():
    max_in_text = max_input_case()
    max_out_text = max_output_case()
    max_in_bytes = len((max_in_text + "\n").encode("utf-8"))
    max_out_bytes = len((" ".join(str(i) for i in range(3, 201)) + "\n").encode("utf-8"))

    suite = Suite(
        "MAFBOI08",
        oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n2_pick_first", format_case(2, 0, 1, [3, 7], [(0, 1)]))
    suite.add("02_tiny", "n2_pick_second", format_case(2, 0, 1, [9, 4], [(0, 1)]))
    suite.add("02_tiny", "n2_tie_endpoints", format_case(2, 0, 1, [5, 5], [(0, 1)]))
    suite.add("02_tiny", "n2_reversed_ab", format_case(2, 1, 0, [8, 2], [(0, 1)]))
    suite.add("02_tiny", "n2_same_ab_low", format_case(2, 0, 0, [6, 1], [(0, 1)]))
    suite.add("02_tiny", "n2_same_ab_high", format_case(2, 1, 1, [1, 6], [(0, 1)]))
    suite.add("02_tiny", "n3_path_mid", format_case(3, 0, 2, [10, 2, 10], [(0, 1), (1, 2)]))

    suite.add("03_boundary", "n200_single_edge_min", format_case(200, 0, 199, [1] * 200, [(0, 199)]))
    suite.add("03_boundary", "n200_single_edge_max", format_case(200, 199, 0, [10_000_000] * 200, [(0, 199)]))
    suite.add("03_boundary", "n200_same_ab_start", format_case(200, 0, 0, [10_000_000] + [1] * 199, [(0, i) for i in range(1, 200)]))
    suite.add("03_boundary", "n200_same_ab_end", format_case(200, 199, 199, [1] * 199 + [9_999_999], [(i, 199) for i in range(199)]))
    suite.add("03_boundary", "cut_near_harbour", format_case(6, 0, 5, [100, 3, 4, 50, 50, 100], [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 5)]))
    suite.add("03_boundary", "cut_near_warehouse", format_case(6, 0, 5, [100, 50, 50, 2, 3, 100], [(0, 1), (0, 2), (1, 3), (2, 4), (1, 4), (2, 3), (3, 5), (4, 5)]))

    suite.add("04_structured", "complete_k25_equal", format_case(25, 0, 24, [100] * 25, [(u, v) for u in range(25) for v in range(u + 1, 25)]))
    suite.add("04_structured", "cycle_200", format_case(200, 0, 100, [50] * 200, make_simple_edges([(i, (i + 1) % 200) for i in range(200)])))
    suite.add("04_structured", "increasing_costs", format_case(50, 0, 49, [i + 1 for i in range(50)], make_simple_edges([(i, i + 1) for i in range(49)] + [(i, i + 2) for i in range(48)])))
    suite.add("04_structured", "decreasing_costs", format_case(50, 49, 0, [50 - i for i in range(50)], make_simple_edges([(i, i + 1) for i in range(49)] + [(i, i + 2) for i in range(48)])))
    suite.add("04_structured", "alternating_grid_10x10", format_case(100, 0, 99, [1 if (r + c) % 2 == 0 else 1000 for r in range(10) for c in range(10)], make_simple_edges([(r * 10 + c, r * 10 + c + 1) for r in range(10) for c in range(9)] + [(r * 10 + c, (r + 1) * 10 + c) for r in range(9) for c in range(10)])))
    suite.add("04_structured", "bipartite_k20_20", format_case(40, 0, 39, [10_000_000] + [10] * 38 + [10_000_000], make_simple_edges([(0, i) for i in range(1, 20)] + [(i, j) for i in range(1, 20) for j in range(20, 39)] + [(j, 39) for j in range(20, 39)])))

    layered_edges = []
    layer_size = 18
    num_layers = 11
    source_id = 0
    sink_id = 1
    def lid(layer, idx):
        return 2 + layer * layer_size + idx
    for idx in range(layer_size):
        layered_edges.append((source_id, lid(0, idx)))
        layered_edges.append((lid(num_layers - 1, idx), sink_id))
    for layer in range(num_layers - 1):
        for i in range(layer_size):
            for j in range(layer_size):
                layered_edges.append((lid(layer, i), lid(layer + 1, j)))
    layered_costs = [10_000_000, 10_000_000] + [1000 + ((layer * 37 + i * 97) % 500) for layer in range(num_layers) for i in range(layer_size)]
    suite.add("05_adversarial", "layered_11x18", format_case(200, source_id, sink_id, layered_costs, make_simple_edges(layered_edges)))

    bridge_edges = []
    for u in range(95):
        for v in range(u + 1, 95):
            bridge_edges.append((u, v))
    for u in range(105, 200):
        for v in range(u + 1, 200):
            bridge_edges.append((u, v))
    for mid in range(95, 105):
        bridge_edges.append((mid - 10, mid))
        bridge_edges.append((mid, mid + 10))
    bridge_costs = [10_000_000] * 95 + [100000 + mid for mid in range(10)] + [10_000_000] * 95
    suite.add("05_adversarial", "clique_bridge_clique", format_case(200, 0, 199, bridge_costs, make_simple_edges(bridge_edges)))

    tie_edges = []
    for v in range(2, 200):
        tie_edges.append((0, v))
        tie_edges.append((1, v))
    tie_costs = [198] + [198] + [1] * 198
    suite.add("05_adversarial", "exact_tie_endpoints_vs_middle", format_case(200, 0, 1, tie_costs, make_simple_edges(tie_edges)))

    def make_random_case(rng, _per_seed):
        bucket = rng.randrange(4)
        if bucket == 0:
            n = rng.randint(2, 11)
            density = rng.uniform(0.2, 0.9)
            mode = rng.choice(["small", "full", "bimodal"])
        elif bucket == 1:
            n = rng.randint(12, 45)
            density = rng.uniform(0.1, 0.7)
            mode = rng.choice(["small", "full", "medium", "power2"])
        elif bucket == 2:
            n = rng.randint(50, 120)
            density = rng.uniform(0.05, 0.4)
            mode = rng.choice(["full", "bimodal", "medium", "power2"])
        else:
            n = rng.randint(130, 200)
            density = rng.uniform(0.02, 0.25)
            mode = rng.choice(["full", "bimodal", "small"])
        n, a, b, costs, edges = connected_random_graph(rng, n, density, mode)
        return format_case(n, a, b, costs, edges)

    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        base_graphs = [
            ("path3", 3, [(0, 1), (1, 2)]),
            ("tri3", 3, [(0, 1), (1, 2), (0, 2)]),
            ("path4", 4, [(0, 1), (1, 2), (2, 3)]),
            ("star4", 4, [(0, 1), (0, 2), (0, 3)]),
            ("cyc4", 4, [(0, 1), (1, 2), (2, 3), (0, 3)]),
            ("diamond4", 4, [(0, 1), (1, 2), (2, 3), (0, 3), (1, 3)]),
            ("k4", 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
        ]
        for label, n, edges in base_graphs:
            for mask in (0, 5):
                costs = [1 + ((mask >> i) & 1) for i in range(n)]
                items.append((f"{label}_m{mask}", format_case(n, 0, n - 1, costs, edges)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "k200_max_costs", max_in_text)
    k200_interior = [(u, v) for u in range(200) for v in range(u + 1, 200)]
    suite.add("08_max_input", "k200_cheaper_endpoints", format_case(200, 0, 199, [9_999_999] + [10_000_000] * 198 + [9_999_998], k200_interior))

    suite.add("09_max_output", "198_parallel_paths", max_out_text)

    suite.add("10_format", "blank_lines_and_spaces", "\n  5   6  \n\n 5   3 \n\n2\n  4\n8  \n3\n10\n\n1   5\n1  2\n2   4\n4  5\n2  3\n3   4  \n\n", raw=True, expected="1 4\n")

    suite.add("11_state", "reversed_ids_path", format_case(8, 7, 0, [100, 5, 100, 2, 100, 100, 100, 100], [(i, i + 1) for i in range(7)]))
    suite.add("11_state", "high_indices_pair", format_case(200, 198, 199, [10_000_000] * 198 + [3, 4], [(i, i + 1) for i in range(199)]))

    suite.add("12_numeric", "near_int32_sum", format_case(200, 0, 1, [10_000_000] * 200, make_simple_edges([(0, v) for v in range(2, 200)] + [(1, v) for v in range(2, 200)])))
    suite.add("12_numeric", "198_max_cut_cost_198e7", format_case(199, 0, 1, [10_000_000] * 199, make_simple_edges([(0, v) for v in range(2, 199)] + [(1, v) for v in range(2, 199)])))
    suite.add("12_numeric", "cost_9999999_vs_198x50505", format_case(200, 0, 1, [9_999_999, 9_999_999] + [50505] * 198, make_simple_edges([(0, v) for v in range(2, 200)] + [(1, v) for v in range(2, 200)])))

    lr_edges = []
    for i in range(10):
        for j in range(10, 200):
            if (i + j) % 2 == 0 or i < 3 or j >= 197:
                lr_edges.append((i, j))
    for i in range(10, 200):
        for j in range(i + 1, 200):
            lr_edges.append((i, j))
    lr_costs = [10_000_000] * 5 + [9_999_999] * 5 + [100_000 + (i * 73) % 997 for i in range(190)]
    suite.add("13_long_run", "dense_k190_tail", format_case(200, 0, 199, lr_costs, make_simple_edges(lr_edges)))

    ext_costs = [10_000_000] * 200
    ext_edges = [(u, v) for u in range(200) for v in range(u + 1, 200)]
    suite.add("14_extreme", "full_k200_max_cost_a0_b199", format_case(200, 0, 199, ext_costs, ext_edges))

    env_text = (
        "005\t006  \r\n"
        "05\t03\r\n"
        "002\r\n"
        "004\r\n"
        "008\r\n"
        "003\r\n"
        "010\r\n"
        "01\t05\r\n"
        "01\t02\r\n"
        "02\t04\r\n"
        "04\t05\r\n"
        "02\t03\r\n"
        "03\t04"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", env_text, raw=True, expected="1 4\n")

    chain_order = list(range(200))
    rng_chain = random.Random(202616)
    rng_chain.shuffle(chain_order)
    chain_edges = make_simple_edges([(chain_order[i], chain_order[i + 1]) for i in range(199)])
    chain_costs = [10_000_000] * 200
    chain_costs[chain_order[100]] = 1
    suite.add("16_recursion", "shuffled_path_200", format_case(200, chain_order[0], chain_order[199], chain_costs, chain_edges))

    mem_edges = [(u, v) for u in range(200) for v in range(u + 1, 200)]
    rng_mem = random.Random(202617)
    rng_mem.shuffle(mem_edges)
    mem_costs = [rng_mem.randint(1, 10_000_000) for _ in range(200)]
    suite.add("17_memory", "shuffled_k200_random_costs", format_case(200, 123, 45, mem_costs, mem_edges))

    suite.skip("18_precision", "MAFBOI08 uses only positive integer costs and exact addition with no floating-point or division")
    suite.skip("19_collision", "MAFBOI08 indexes vertices densely from 1 to n in flat arrays with no hashing or key maps")

    trap1_edges = make_simple_edges([(0, 1), (1, 2), (2, 5), (0, 3), (3, 2), (0, 4), (4, 2)])
    trap1_costs = [100, 4, 7, 4, 4, 100]
    suite.add("20_heuristic_trap", "shared_vertex_beats_private_cheaper", format_case(6, 0, 5, trap1_costs, trap1_edges))

    trap2_edges = make_simple_edges([(0, 1), (1, 6), (0, 2), (2, 6), (0, 3), (3, 6), (0, 4), (4, 6), (0, 5), (5, 6)])
    trap2_costs = [100, 1, 1, 1, 1, 1, 100]
    suite.add("20_heuristic_trap", "many_cheap_beats_one_endpoint", format_case(7, 0, 6, trap2_costs, trap2_edges))

    trap3_edges = make_simple_edges([(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 4), (1, 5), (2, 5)])
    trap3_costs = [100, 5, 100, 100, 100, 10]
    suite.add("20_heuristic_trap", "cut_size_vs_weight", format_case(6, 0, 4, trap3_costs, trap3_edges))

    suite.write()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    if args.trace:
        print(trace_worked_example())
    else:
        build_suite()


if __name__ == "__main__":
    main()
