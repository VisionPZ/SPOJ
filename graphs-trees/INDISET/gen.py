#!/usr/bin/env python3
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """6 7
1 2
1 5
2 3
2 5
3 4
3 6
5 6
"""

MAX_INPUT_BYTES = 11 + 40000 * 10
MAX_OUTPUT_BYTES = 8889


def parse_graph(text):
    tokens = text.split()
    node_count = int(tokens[0])
    edge_count = int(tokens[1])
    edges = []
    pos = 2
    for _ in range(edge_count):
        node_u = int(tokens[pos])
        node_v = int(tokens[pos + 1])
        pos += 2
        edges.append((node_u, node_v))
    return node_count, edge_count, edges


def exact_mis_small(node_count, edges):
    adj_mask = [0] * node_count
    self_loop = 0
    for node_u, node_v in edges:
        u_idx = node_u - 1
        v_idx = node_v - 1
        if u_idx == v_idx:
            self_loop |= 1 << u_idx
        else:
            adj_mask[u_idx] |= 1 << v_idx
            adj_mask[v_idx] |= 1 << u_idx
    full_mask = ((1 << node_count) - 1) & ~self_loop
    best_mask = 0
    best_size = 0

    def search(cand_mask, chosen_mask, chosen_size):
        nonlocal best_mask, best_size
        if chosen_size + cand_mask.bit_count() <= best_size:
            return
        if cand_mask == 0:
            best_mask = chosen_mask
            best_size = chosen_size
            return
        low_bit = cand_mask & -cand_mask
        pivot = low_bit.bit_length() - 1
        while cand_mask:
            cur_bit = cand_mask & -cand_mask
            v_idx = cur_bit.bit_length() - 1
            if (adj_mask[v_idx] & cand_mask).bit_count() <= 1:
                search(cand_mask & ~cur_bit & ~adj_mask[v_idx], chosen_mask | cur_bit, chosen_size + 1)
                return
            cand_mask &= ~cur_bit
            search(cand_mask & ~adj_mask[v_idx], chosen_mask | cur_bit, chosen_size + 1)

    search(full_mask, 0, 0)
    return [idx + 1 for idx in range(node_count) if (best_mask >> idx) & 1]


def greedy_min_deg_mis(node_count, edges):
    adj = [set() for _ in range(node_count + 1)]
    forbidden = set()
    for node_u, node_v in edges:
        if node_u == node_v:
            forbidden.add(node_u)
        else:
            adj[node_u].add(node_v)
            adj[node_v].add(node_u)
    alive = [True] * (node_count + 1)
    alive[0] = False
    for node_id in forbidden:
        alive[node_id] = False
    deg = [0] * (node_count + 1)
    alive_set = set()
    for node_id in range(1, node_count + 1):
        if alive[node_id]:
            alive_set.add(node_id)
            deg[node_id] = sum(1 for nb in adj[node_id] if alive[nb])
    chosen = []
    while alive_set:
        pick = min(alive_set, key=lambda v: (deg[v], v))
        chosen.append(pick)
        to_remove = [pick] + [nb for nb in adj[pick] if alive[nb]]
        for rem in to_remove:
            alive[rem] = False
            alive_set.discard(rem)
        for rem in to_remove:
            for nb in adj[rem]:
                if alive[nb]:
                    deg[nb] -= 1
    chosen.sort()
    return chosen


def oracle(text):
    node_count, _, edges = parse_graph(text)
    if node_count <= 20:
        nodes = exact_mis_small(node_count, edges)
    else:
        nodes = greedy_min_deg_mis(node_count, edges)
    return " ".join(str(node_id) for node_id in nodes) + "\n"


def verify_certificate(inp, out):
    node_count, _, edges = parse_graph(inp)
    if not out.endswith("\n"):
        return False, 0, "missing trailing newline"
    body = out[:-1]
    if "\n" in body or "\r" in body:
        return False, 0, "output must be a single line"
    if not body:
        return False, 0, "empty output"
    if body != body.strip():
        return False, 0, "leading or trailing whitespace"
    if "  " in body:
        return False, 0, "consecutive spaces"
    tokens = body.split(" ")
    chosen = set()
    for tok in tokens:
        if not tok.isdigit() or (len(tok) > 1 and tok[0] == "0"):
            return False, 0, f"bad token {tok!r}"
        node_id = int(tok)
        if node_id < 1 or node_id > node_count:
            return False, 0, f"node out of range: {node_id}"
        if node_id in chosen:
            return False, 0, f"duplicate node: {node_id}"
        chosen.add(node_id)
    adj = [set() for _ in range(node_count + 1)]
    self_loops = set()
    for node_u, node_v in edges:
        if node_u == node_v:
            self_loops.add(node_u)
            if node_u in chosen:
                return False, 0, f"self-loop node chosen: {node_u}"
        else:
            if node_u in chosen and node_v in chosen:
                return False, 0, f"edge conflict: ({node_u}, {node_v})"
            adj[node_u].add(node_v)
            adj[node_v].add(node_u)
    for node_id in range(1, node_count + 1):
        if node_id in chosen or node_id in self_loops:
            continue
        if not (adj[node_id] & chosen):
            return False, 0, f"not maximal: node {node_id} can be added"
    return True, len(chosen), "ok"


def format_graph(node_count, edges):
    lines = [f"{node_count} {len(edges)}"]
    for node_u, node_v in edges:
        lines.append(f"{node_u} {node_v}")
    return "\n".join(lines) + "\n"


def sample_edges_gnm(rng, node_count, edge_count, lo=1, hi=None):
    if hi is None:
        hi = node_count
    span = hi - lo + 1
    max_possible = span * (span - 1) // 2
    assert edge_count <= max_possible
    edges = set()
    if edge_count * 2 > max_possible:
        all_edges = [(u, v) for u in range(lo, hi + 1) for v in range(u + 1, hi + 1)]
        rng.shuffle(all_edges)
        return all_edges[:edge_count]
    while len(edges) < edge_count:
        node_u = rng.randint(lo, hi)
        node_v = rng.randint(lo, hi)
        if node_u == node_v:
            continue
        if node_u > node_v:
            node_u, node_v = node_v, node_u
        edges.add((node_u, node_v))
    edge_list = list(edges)
    rng.shuffle(edge_list)
    return edge_list


def make_regular_graph(rng, node_count, degree):
    assert (node_count * degree) % 2 == 0
    half = degree // 2
    edges = set()
    for node_u in range(node_count):
        for step in range(1, half + 1):
            node_v = (node_u + step) % node_count
            a, b = (node_u + 1, node_v + 1) if node_u < node_v else (node_v + 1, node_u + 1)
            edges.add((a, b))
    edge_list = list(edges)
    for _ in range(len(edge_list) * 2):
        idx1 = rng.randrange(len(edge_list))
        idx2 = rng.randrange(len(edge_list))
        if idx1 == idx2:
            continue
        u1, v1 = edge_list[idx1]
        u2, v2 = edge_list[idx2]
        if len({u1, v1, u2, v2}) < 4:
            continue
        e1 = (min(u1, v2), max(u1, v2))
        e2 = (min(u2, v1), max(u2, v1))
        if e1 in edges or e2 in edges:
            continue
        edges.remove((u1, v1))
        edges.remove((u2, v2))
        edges.add(e1)
        edges.add(e2)
        edge_list[idx1] = e1
        edge_list[idx2] = e2
    rng.shuffle(edge_list)
    return edge_list


def make_bipartite_edges(rng, left_count, right_count, edge_count):
    edges = set()
    while len(edges) < edge_count:
        node_u = rng.randint(1, left_count)
        node_v = left_count + rng.randint(1, right_count)
        edges.add((node_u, node_v))
    edge_list = list(edges)
    rng.shuffle(edge_list)
    return edge_list


def make_heuristic_trap(left_size, right_size, kill_count, copies=1):
    edges = []
    offset = 0
    for _ in range(copies):
        left_nodes = [offset + 1 + i for i in range(left_size)]
        right_nodes = [offset + 1 + left_size + i for i in range(right_size)]
        trap_node = offset + 1 + left_size + right_size
        for node_u in left_nodes:
            for node_v in right_nodes:
                edges.append((node_u, node_v))
        for i in range(kill_count):
            edges.append((trap_node, left_nodes[i]))
        offset += left_size + right_size + 1
    return offset, edges


def run_self_asserts():
    assert len(exact_mis_small(6, parse_graph(SAMPLE_INPUT)[2])) == 3
    assert len(exact_mis_small(4, list(itertools.combinations(range(1, 5), 2)))) == 1
    assert len(exact_mis_small(5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)])) == 2
    assert len(exact_mis_small(5, [(1, 2), (2, 3), (3, 4), (4, 5)])) == 3
    trap_n, trap_edges = make_heuristic_trap(6, 4, 3, 1)
    assert len(greedy_min_deg_mis(trap_n, trap_edges)) == 5
    assert len(exact_mis_small(trap_n, trap_edges)) == 6


def build_suite():
    run_self_asserts()
    suite = Suite(
        "INDISET",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "k3", format_graph(3, [(1, 2), (2, 3), (1, 3)]))
    suite.add("02_tiny", "p5", format_graph(5, [(1, 2), (2, 3), (3, 4), (4, 5)]))
    suite.add("02_tiny", "star5", format_graph(5, [(1, 2), (1, 3), (1, 4), (1, 5)]))
    suite.add("02_tiny", "tri_iso", format_graph(5, [(1, 2), (2, 3), (1, 3)]))

    suite.add("03_boundary", "min_nm", format_graph(3, [(2, 3), (1, 3), (1, 2)]))
    suite.add("03_boundary", "max_n_min_m_disjoint", format_graph(2000, [(1, 2), (3, 4), (5, 6)]))
    suite.add("03_boundary", "dense_n284", format_graph(284, sample_edges_gnm(random.Random(301), 284, 40000)))
    suite.add("03_boundary", "max_nm_sparse", format_graph(2000, sample_edges_gnm(random.Random(302), 2000, 40000)))

    suite.add("04_structured", "path100", format_graph(100, [(i, i + 1) for i in range(1, 100)]))
    suite.add("04_structured", "cycle100", format_graph(100, [(i, (i % 100) + 1) for i in range(1, 101)]))
    suite.add("04_structured", "cycle101", format_graph(101, [(i, (i % 101) + 1) for i in range(1, 102)]))
    grid_edges = []
    for r in range(10):
        for c in range(10):
            cur = r * 10 + c + 1
            if c + 1 < 10:
                grid_edges.append((cur, cur + 1))
            if r + 1 < 10:
                grid_edges.append((cur, cur + 10))
    suite.add("04_structured", "grid10x10", format_graph(100, grid_edges))
    suite.add("04_structured", "k20_20", format_graph(40, [(u, 20 + v) for u in range(1, 21) for v in range(1, 21)]))
    wheel_edges = [(1, v) for v in range(2, 51)] + [(v, 2 if v == 50 else v + 1) for v in range(2, 51)]
    suite.add("04_structured", "wheel50", format_graph(50, wheel_edges))
    tri_edges = []
    for t in range(50):
        b = t * 3 + 1
        tri_edges.extend([(b, b + 1), (b + 1, b + 2), (b, b + 2)])
    suite.add("04_structured", "disjoint_tri", format_graph(150, tri_edges))
    tree_edges = [(i // 2, i) for i in range(2, 128)]
    suite.add("04_structured", "bintree127", format_graph(127, tree_edges))
    rev_edges = [(b, a) for a, b in reversed(parse_graph(SAMPLE_INPUT)[2])]
    suite.add("04_structured", "sample_rev", format_graph(6, rev_edges))

    rng_adv = random.Random(501)
    suite.add("05_adversarial", "reg40_2000", format_graph(2000, make_regular_graph(rng_adv, 2000, 40)))
    suite.add("05_adversarial", "dense_n290", format_graph(290, sample_edges_gnm(rng_adv, 290, 40000)))
    crown_edges = [(u, 100 + v) for u in range(1, 101) for v in range(1, 101) if u != v]
    suite.add("05_adversarial", "crown200", format_graph(200, crown_edges))
    turan_edges = []
    for grp in range(20):
        base = grp * 10 + 1
        for i in range(10):
            for j in range(i + 1, 10):
                turan_edges.append((base + i, base + j))
    for i in range(1, 191):
        turan_edges.append((i, i + 10))
    suite.add("05_adversarial", "clustered_cliques", format_graph(200, turan_edges))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        mode = seed % 5
        if mode == 0:
            n_val = rng.randint(10, 18)
            max_e = n_val * (n_val - 1) // 2
            m_val = rng.randint(3, min(max_e, 60))
            edges = sample_edges_gnm(rng, n_val, m_val)
        elif mode == 1:
            n_val = rng.randint(50, 400)
            m_val = rng.randint(n_val, min(40000, n_val * (n_val - 1) // 4))
            edges = sample_edges_gnm(rng, n_val, m_val)
        elif mode == 2:
            left_c = rng.randint(20, 300)
            right_c = rng.randint(20, 300)
            n_val = left_c + right_c
            m_val = rng.randint(n_val, min(20000, left_c * right_c // 2))
            edges = make_bipartite_edges(rng, left_c, right_c, m_val)
        elif mode == 3:
            n_val = rng.randint(100, 600)
            tree = [(rng.randint(1, i - 1), i) for i in range(2, n_val + 1)]
            extra_set = set(tuple(sorted(e)) for e in tree)
            target_m = min(40000, n_val * 5)
            while len(extra_set) < target_m:
                u = rng.randint(1, n_val)
                v = rng.randint(1, n_val)
                if u != v:
                    extra_set.add((min(u, v), max(u, v)))
            edges = list(extra_set)
            rng.shuffle(edges)
        else:
            n_val = rng.randint(500, 2000)
            m_val = rng.randint(2000, 40000)
            edges = sample_edges_gnm(rng, n_val, m_val)
        suite.add("06_random", f"s{seed:02d}", format_graph(n_val, edges), seed=seed)

    all_n4_edges = list(itertools.combinations(range(1, 5), 2))
    exh_idx = 0
    for edge_cnt in range(3, 7):
        for combo in itertools.combinations(all_n4_edges, edge_cnt):
            suite.add("07_exhaustive", f"n4_c{exh_idx:02d}", format_graph(4, list(combo)))
            exh_idx += 1

    max_in_edges = sample_edges_gnm(random.Random(801), 2000, 40000, lo=1000, hi=2000)
    suite.add("08_max_input", "four_digit_40k", format_graph(2000, max_in_edges))

    suite.add("09_max_output", "tri_1997_iso", format_graph(2000, [(1, 2), (2, 3), (1, 3)]))

    fmt_text = "\n  6   7  \r\n\r\n1  2\r\n 1 5 \r\n2 3\r\n\r\n2 5\r\n3 4\r\n3 6\r\n5 6  \r\n\n"
    suite.add("10_format", "blank_spaces_crlf", fmt_text, raw=True, expected=oracle(fmt_text))

    multi_sample_edges = []
    base_edges = parse_graph(SAMPLE_INPUT)[2]
    for copy_idx in range(10):
        off = copy_idx * 6
        for u, v in base_edges:
            multi_sample_edges.append((u + off, v + off))
    suite.add("11_state", "ten_copies_sample", format_graph(60, multi_sample_edges))
    perm = list(range(1, 61))
    random.Random(1102).shuffle(perm)
    perm_edges = [(perm[u - 1], perm[v - 1]) for u, v in multi_sample_edges]
    suite.add("11_state", "permuted_copies", format_graph(60, perm_edges))

    num_edges = sample_edges_gnm(random.Random(1201), 2000, 40000, lo=1500, hi=2000)
    suite.add("12_numeric", "high_vertex_ids", format_graph(2000, num_edges))

    suite.add("13_long_run", "reg40_2000_b", format_graph(2000, make_regular_graph(random.Random(1301), 2000, 40)))
    suite.add("13_long_run", "er_2000_40k", format_graph(2000, sample_edges_gnm(random.Random(1302), 2000, 40000)))
    suite.add("13_long_run", "bip_2000_40k", format_graph(2000, make_bipartite_edges(random.Random(1303), 1000, 1000, 40000)))
    suite.add("13_long_run", "dense_300_40k", format_graph(300, sample_edges_gnm(random.Random(1304), 300, 40000)))

    ext_rng = random.Random(1401)
    ext_edges = set()
    for i in range(1, 500):
        ext_edges.add((i, i + 1))
    for grp in range(5):
        base = 501 + grp * 40
        for i in range(40):
            for j in range(i + 1, 40):
                ext_edges.add((base + i, base + j))
    for _ in range(1000):
        u = ext_rng.randint(1, 1000)
        v = ext_rng.randint(1001, 2000)
        ext_edges.add((u, v))
    while len(ext_edges) < 40000:
        u = ext_rng.randint(701, 2000)
        v = ext_rng.randint(701, 2000)
        if u != v:
            ext_edges.add((min(u, v), max(u, v)))
    ext_list = list(ext_edges)
    ext_rng.shuffle(ext_list)
    suite.add("14_extreme", "mixed_max_2000_40k", format_graph(2000, ext_list))

    env_text = "0006\t0007\r\n001  002\t\r\n001\t005\r\n002 003\r\n\r\n002 005\r\n003 004\r\n003 006\r\n005 006"
    suite.add("15_envelope", "no_eof_nl_zeros_tabs", env_text, raw=True, expected=oracle(env_text))

    suite.add("16_recursion", "path_2000", format_graph(2000, [(i, i + 1) for i in range(1, 2000)]))
    suite.add("16_recursion", "cycle_2000", format_graph(2000, [(i, 1 if i == 2000 else i + 1) for i in range(1, 2001)]))

    mem_edges = sample_edges_gnm(random.Random(1701), 2000, 40000)
    suite.add("17_memory", "full_bitset_2000_40k", format_graph(2000, mem_edges))

    suite.skip(
        "18_precision",
        "Graph vertex counts and edge endpoints are exact integers with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "All graph storage uses flat integer arrays and bitsets keyed by vertex ids with no hash table.",
    )

    trap1_n, trap1_edges = make_heuristic_trap(6, 4, 3, 1)
    suite.add("20_heuristic_trap", "k6_4_trap", format_graph(trap1_n, trap1_edges))
    trap2_n, trap2_edges = make_heuristic_trap(8, 5, 4, 25)
    suite.add("20_heuristic_trap", "multi_k8_5_trap", format_graph(trap2_n, trap2_edges))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


def verify_all():
    manifest = json.loads((ROOT / "in" / "MANIFEST.json").read_text(encoding="utf-8"))
    total_got = 0
    total_ref = 0
    failures = 0
    for row in manifest["cases"]:
        name = row["file"]
        inp_text = (ROOT / "in" / f"{name}.txt").read_text(encoding="utf-8")
        ref_text = (ROOT / "out" / f"{name}.out").read_text(encoding="utf-8")
        got_path = ROOT / f"got_{name}.txt"
        if not got_path.exists():
            print(f"MISSING {got_path}")
            failures += 1
            continue
        got_text = got_path.read_text(encoding="utf-8")
        ok, got_sz, msg = verify_certificate(inp_text, got_text)
        ref_ok, ref_sz, ref_msg = verify_certificate(inp_text, ref_text)
        if not ref_ok:
            print(f"BAD_REF {name}: {ref_msg}")
            failures += 1
            continue
        if not ok:
            print(f"BAD_CERT {name}: {msg}")
            failures += 1
            continue
        node_count, _, _ = parse_graph(inp_text)
        if node_count <= 20 and got_sz != ref_sz:
            print(f"SUBOPT_SMALL {name}: got={got_sz} opt={ref_sz}")
            failures += 1
            continue
        if got_sz < ref_sz:
            print(f"WORSE_THAN_REF {name}: got={got_sz} ref={ref_sz}")
            failures += 1
            continue
        total_got += got_sz
        total_ref += ref_sz
    if failures:
        print(f"verify FAIL ({failures} failures)")
        return 1
    print(f"verify OK total_score={total_got} oracle_score={total_ref} gain={total_got - total_ref}")
    return 0


def print_trace():
    node_count, edge_count, edges = parse_graph(SAMPLE_INPUT)
    print(f"Sample graph: {node_count} nodes, {edge_count} edges")
    adj = [set() for _ in range(node_count + 1)]
    for node_u, node_v in edges:
        adj[node_u].add(node_v)
        adj[node_v].add(node_u)
    for node_id in range(1, node_count + 1):
        nbrs = sorted(adj[node_id])
        print(f"  node {node_id}: degree {len(nbrs)}, neighbors {nbrs}")
    chosen = exact_mis_small(node_count, edges)
    print(f"Optimal independent set: {chosen} (size {len(chosen)})")
    for node_id in range(1, node_count + 1):
        if node_id not in chosen:
            hits = sorted(adj[node_id] & set(chosen))
            print(f"  excluded node {node_id} blocked by {hits}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        raise SystemExit(verify_all())
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print_trace()
        raise SystemExit(0)
    build_suite()
