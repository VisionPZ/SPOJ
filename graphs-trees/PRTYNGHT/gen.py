#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def oracle_case(villager_count, edges):
    if not edges:
        return True
    adjacency = [set() for _ in range(villager_count)]
    edge_id = {}
    for idx, (left, right) in enumerate(edges):
        pair = (left, right) if left < right else (right, left)
        edge_id[pair] = idx
        adjacency[left].add(right)
        adjacency[right].add(left)
    edge_count = len(edges)
    parent = list(range(edge_count))
    parity = [0] * edge_count

    def find(node):
        if parent[node] == node:
            return node, 0
        root, offset = find(parent[node])
        parent[node] = root
        parity[node] ^= offset
        return root, parity[node]

    def union(first, second, diff):
        root_one, par_one = find(first)
        root_two, par_two = find(second)
        if root_one == root_two:
            return (par_one ^ par_two) == diff
        parent[root_two] = root_one
        parity[root_two] = par_one ^ par_two ^ diff
        return True

    def get_edge(left, right):
        return edge_id[(left, right) if left < right else (right, left)]

    for center in range(villager_count):
        neighbors = sorted(adjacency[center])
        deg = len(neighbors)
        for idx_one in range(deg):
            first = neighbors[idx_one]
            edge_one = get_edge(center, first)
            for idx_two in range(idx_one + 1, deg):
                second = neighbors[idx_two]
                edge_two = get_edge(center, second)
                if second in adjacency[first]:
                    if not union(edge_one, edge_two, 0):
                        return False
                else:
                    if not union(edge_one, edge_two, 1):
                        return False
    return True


def brute_party_assignment(villager_count, edges):
    target = set((min(u, v), max(u, v)) for u, v in edges)
    max_parties = villager_count
    assigned_p = [0] * villager_count
    assigned_a = [0] * villager_count

    def backtrack(idx, used_p, used_a):
        if idx == villager_count:
            return True
        for party in range(min(used_p + 1, max_parties)):
            next_p = used_p + (1 if party == used_p else 0)
            for after in range(min(used_a + 1, max_parties)):
                ok = True
                for prev in range(idx):
                    if assigned_p[prev] == party and assigned_a[prev] == after:
                        ok = False
                        break
                    should_meet = (prev, idx) in target
                    met = (assigned_p[prev] == party) or (assigned_a[prev] == after)
                    if should_meet != met:
                        ok = False
                        break
                if not ok:
                    continue
                assigned_p[idx] = party
                assigned_a[idx] = after
                next_a = used_a + (1 if after == used_a else 0)
                if backtrack(idx + 1, next_p, next_a):
                    return True
        return False

    return backtrack(0, 0, 0)


def oracle(text):
    tokens = re.findall(r"\d+", text)
    pos = 0
    out_lines = []
    total = len(tokens)
    while pos < total:
        villager_count = int(tokens[pos])
        pos += 1
        if villager_count == 0:
            break
        edge_count = int(tokens[pos])
        pos += 1
        edges = []
        for _ in range(edge_count):
            left = int(tokens[pos])
            right = int(tokens[pos + 1])
            pos += 2
            edges.append((left, right))
        out_lines.append("YES" if oracle_case(villager_count, edges) else "NO")
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(villager_count, edges, separator="\n"):
    assert 1 <= villager_count <= 100, f"n out of range: {villager_count}"
    assert 0 <= len(edges) <= 1000, f"m out of range: {len(edges)}"
    seen = set()
    lines = [f"{villager_count} {len(edges)}"]
    for left, right in edges:
        assert 0 <= left < villager_count and 0 <= right < villager_count and left != right
        pair = (left, right) if left < right else (right, left)
        assert pair not in seen, f"duplicate edge {pair}"
        seen.add(pair)
        lines.append(f"{left} {right}")
    return separator.join(lines)


def format_stream(cases, terminator="0", gap="\n\n", newline="\n"):
    body = gap.join(format_case(n, edges, newline) for n, edges in cases)
    if body:
        return body + gap + terminator + newline
    return terminator + newline


def normalize_edges(edges):
    seen = set()
    cleaned = []
    for left, right in edges:
        if left == right:
            continue
        pair = (left, right) if left < right else (right, left)
        if pair not in seen:
            seen.add(pair)
            cleaned.append(pair)
    return cleaned


def permute_graph(villager_count, edges, rng):
    order = list(range(villager_count))
    rng.shuffle(order)
    remapped = []
    for left, right in edges:
        u, v = order[left], order[right]
        if rng.random() < 0.5:
            remapped.append((u, v))
        else:
            remapped.append((v, u))
    rng.shuffle(remapped)
    return remapped


def make_rook_graph(rows, cols):
    edges = []
    for r in range(rows):
        for c1 in range(cols):
            u = r * cols + c1
            for c2 in range(c1 + 1, cols):
                edges.append((u, r * cols + c2))
    for c in range(cols):
        for r1 in range(rows):
            u = r1 * cols + c
            for r2 in range(r1 + 1, rows):
                edges.append((u, r2 * cols + c))
    return rows * cols, edges


def make_complete_graph(size):
    edges = [(i, j) for i in range(size) for j in range(i + 1, size)]
    return size, edges


def make_cycle(size):
    return size, [(i, (i + 1) % size) for i in range(size)]


def make_path(size):
    return size, [(i, i + 1) for i in range(size - 1)]


def make_star(size):
    return size, [(0, i) for i in range(1, size)]


def make_clique_ring(ring_len, clique_size):
    edges = []
    next_id = ring_len
    cliques = []
    for idx in range(ring_len):
        members = [idx, (idx + 1) % ring_len]
        for _ in range(clique_size - 2):
            members.append(next_id)
            next_id += 1
        cliques.append(members)
    for members in cliques:
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                edges.append((members[i], members[j]))
    return next_id, edges


def make_line_graph(vertex_count, host_edges):
    n = len(host_edges)
    edges = []
    for i in range(n):
        a, b = host_edges[i]
        for j in range(i + 1, n):
            c, d = host_edges[j]
            if a == c or a == d or b == c or b == d:
                edges.append((i, j))
    return n, edges


def make_random_bipartite_line_graph_bounded(rng, max_n=100, max_m=1000):
    target_n = rng.randint(1, max_n)
    p_deg = [0] * max_n
    a_deg = [0] * max_n
    p_groups = {}
    a_groups = {}
    used = set()
    total_edges = 0
    num_p = rng.randint(max(1, target_n // 5), target_n)
    num_a = rng.randint(max(1, target_n // 5), target_n)
    chosen = []
    attempts = 0
    while len(chosen) < target_n and attempts < target_n * 20:
        attempts += 1
        p = rng.randrange(num_p)
        a = rng.randrange(num_a)
        if (p, a) in used:
            continue
        added = p_deg[p] + a_deg[a] if p < max_n and a < max_n else 0
        if p >= len(p_deg):
            p_deg.extend([0] * (p - len(p_deg) + 1))
        if a >= len(a_deg):
            a_deg.extend([0] * (a - len(a_deg) + 1))
        added = p_deg[p] + a_deg[a]
        if total_edges + added > max_m:
            continue
        used.add((p, a))
        idx = len(chosen)
        chosen.append((p, a))
        p_groups.setdefault(p, []).append(idx)
        a_groups.setdefault(a, []).append(idx)
        p_deg[p] += 1
        a_deg[a] += 1
        total_edges += added
    n = len(chosen)
    edges = []
    for group in list(p_groups.values()) + list(a_groups.values()):
        for i in range(len(group)):
            u = group[i]
            for j in range(i + 1, len(group)):
                edges.append((u, group[j]))
    return n, permute_graph(n, edges, rng)


def make_random_er_graph(rng, max_n=20, max_m=1000):
    n = rng.randint(1, max_n)
    max_possible = n * (n - 1) // 2
    cap = min(max_possible, max_m)
    m = rng.randint(0, min(cap, max(1, n * 2)))
    edge_set = set()
    while len(edge_set) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            edge_set.add((u, v) if u < v else (v, u))
    return n, permute_graph(n, list(edge_set), rng)


def make_max_valid_graph(rng, seed_offset=0):
    if seed_offset % 3 == 0:
        n, edges = make_rook_graph(10, 10)
        p_side = [0] * 10
        return n, permute_graph(n, edges, rng)
    if seed_offset % 3 == 1:
        edges = []
        used = set()
        next_v = 0
        for row in range(10):
            base = next_v
            for i in range(9):
                for j in range(i + 1, 9):
                    edges.append((base + i, base + j))
            next_v += 9
        rem = 100 - next_v
        for i in range(rem):
            edges.append((next_v + i, (i * 9) % 90))
        return 100, permute_graph(100, normalize_edges(edges)[:1000], rng)
    n, edges = make_bipartite_thousand_edges(rng)
    return n, permute_graph(n, edges, rng)


def make_bipartite_thousand_edges(rng):
    edges = []
    clique_sizes = [45, 5]
    start = 0
    for sz in clique_sizes:
        for i in range(sz):
            for j in range(i + 1, sz):
                edges.append((start + i, start + j))
        start += sz
    return 100, edges[:1000]


def make_max_exact_1000(rng, want_yes=False):
    if want_yes:
        n, edges = make_bipartite_thousand_edges(rng)
        return n, permute_graph(n, edges, rng)
    n = 100
    edge_set = set()
    for i in range(45):
        for j in range(i + 1, 45):
            edge_set.add((i, j))
    idx = 45
    while len(edge_set) < 1000 and idx < n:
        edge_set.add((0, idx))
        idx += 1
    while len(edge_set) < 1000:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            edge_set.add((u, v) if u < v else (v, u))
    return n, permute_graph(n, list(edge_set), rng)


def make_random_block(rng, per_seed):
    cases = []
    for item in range(per_seed):
        pick = item % 6
        if pick == 0:
            n, edges = make_random_bipartite_line_graph_bounded(rng, 25, 200)
        elif pick == 1:
            n, edges = make_random_bipartite_line_graph_bounded(rng, 20, 150)
            if n >= 2:
                edge_set = set((min(u, v), max(u, v)) for u, v in edges)
                if rng.random() < 0.7 and len(edge_set) < n * (n - 1) // 2:
                    for _ in range(10):
                        u = rng.randrange(n)
                        v = rng.randrange(n)
                        if u != v and (min(u, v), max(u, v)) not in edge_set:
                            edge_set.add((min(u, v), max(u, v)))
                            break
                elif edge_set:
                    edge_set.pop()
                edges = list(edge_set)
        elif pick == 2:
            n, edges = make_random_er_graph(rng, 10, 45)
        elif pick == 3:
            n, edges = make_random_er_graph(rng, 25, 100)
        elif pick == 4:
            k = rng.choice([3, 4, 5, 6, 7, 8, 9])
            n, edges = make_clique_ring(k, rng.randint(2, 4))
            if n > 100 or len(edges) > 1000:
                n, edges = make_cycle(k)
            edges = permute_graph(n, edges, rng)
        else:
            n, edges = make_random_bipartite_line_graph_bounded(rng, 100, 1000)
        cases.append((n, edges))
    return format_stream(cases)


def make_exhaustive_cases():
    all_n1_to_3 = []
    for n in (1, 2, 3):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for mask in range(1 << len(pairs)):
            edges = [pairs[bit] for bit in range(len(pairs)) if (mask >> bit) & 1]
            all_n1_to_3.append((n, edges))
    pairs4 = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    all_n4 = []
    for mask in range(1 << len(pairs4)):
        edges = [pairs4[bit] for bit in range(len(pairs4)) if (mask >> bit) & 1]
        all_n4.append((4, edges))
    return [
        ("n1_to_3_all", format_stream(all_n1_to_3)),
        ("n4_all_64", format_stream(all_n4)),
    ]


def verify_oracle():
    sample = (
        "4 4\n0 1\n0 2\n1 2\n2 3\n\n"
        "4 5\n0 1\n0 2\n1 2\n2 3\n0 3\n\n"
        "7 11\n0 1\n0 2\n0 4\n1 3\n1 5\n1 6\n2 4\n2 5\n3 5\n3 6\n5 6\n\n"
        "0\n"
    )
    assert oracle(sample) == "YES\nNO\nYES\n"
    for n in (1, 2, 3, 4):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for mask in range(1 << len(pairs)):
            edges = [pairs[bit] for bit in range(len(pairs)) if (mask >> bit) & 1]
            assert oracle_case(n, edges) == brute_party_assignment(n, edges), (n, edges)
    assert oracle_case(*make_cycle(5)) is False
    assert oracle_case(*make_cycle(6)) is True
    assert oracle_case(*make_rook_graph(10, 10)) is True
    assert oracle_case(*make_line_graph(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])) is False
    cube_edges = [
        (0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3),
        (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7),
    ]
    assert oracle_case(8, cube_edges) is False
    assert oracle_case(*make_line_graph(8, cube_edges)) is True


def main():
    import random

    verify_oracle()
    suite = Suite(
        "PRTYNGHT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=250000,
        max_output_bytes=8000,
    )

    sample = (
        "4 4\n0 1\n0 2\n1 2\n2 3\n\n"
        "4 5\n0 1\n0 2\n1 2\n2 3\n0 3\n\n"
        "7 11\n0 1\n0 2\n0 4\n1 3\n1 5\n1 6\n2 4\n2 5\n3 5\n3 6\n5 6\n\n"
        "0\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_empty", format_stream([(1, [])]))
    suite.add("02_tiny", "n2_both", format_stream([(2, []), (2, [(0, 1)]), (2, [(1, 0)])]))
    suite.add("02_tiny", "n3_sparse", format_stream([(3, []), (3, [(0, 1)]), (3, [(0, 1), (1, 2)])]))
    suite.add("02_tiny", "n3_triangle", format_stream([(3, [(0, 1), (1, 2), (0, 2)])]))

    k45_plus_edge = make_complete_graph(45)[1] + [(0, 45), (1, 45), (45, 46), (46, 47), (47, 48), (48, 45)]
    suite.add("03_boundary", "n100_empty", format_stream([(100, [])]))
    suite.add("03_boundary", "n100_single_edges", format_stream([
        (100, [(0, 99)]),
        (100, [(63, 64)]),
        (100, [(0, 63), (63, 64), (64, 99)]),
    ]))
    suite.add("03_boundary", "n100_star_path_cycle", format_stream([
        make_star(100),
        make_path(100),
        make_cycle(100),
        make_cycle(99),
    ]))
    suite.add("03_boundary", "n100_dense", format_stream([
        make_complete_graph(45),
        make_bipartite_thousand_edges(random.Random(1)),
        (100, k45_plus_edge[:1000]),
    ]))

    k4_edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    k5_edges = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    k33_edges = [(i, 3 + j) for i in range(3) for j in range(3)]
    cube_edges = [
        (0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3),
        (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7),
    ]
    petersen_edges = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
        (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
        (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
    ]
    suite.add("04_structured", "rooks", format_stream([
        make_rook_graph(10, 10),
        make_rook_graph(5, 5),
        make_rook_graph(2, 30),
    ]))
    suite.add("04_structured", "line_graphs", format_stream([
        make_line_graph(4, k4_edges),
        make_line_graph(5, k5_edges),
        make_line_graph(6, k33_edges),
        make_line_graph(8, cube_edges),
    ]))
    suite.add("04_structured", "forbidden_named", format_stream([
        (6, k33_edges),
        (8, cube_edges),
        (10, petersen_edges),
        (4, [(0, 1), (0, 2), (0, 3)]),
        (4, [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]),
    ]))
    suite.add("04_structured", "clique_rings", format_stream([
        make_clique_ring(4, 3),
        make_clique_ring(5, 3),
        make_clique_ring(6, 4),
        make_clique_ring(7, 3),
    ]))
    suite.add("04_structured", "disjoint_unions", format_stream([
        (6, [(0, 1), (1, 2), (2, 0), (0, 3), (1, 4), (2, 5)]),
        (20, [(i, i + 1) for i in range(0, 20, 2)]),
        (90, [(3 * i, 3 * i + 1) for i in range(30)] + [(3 * i + 1, 3 * i + 2) for i in range(30)] + [(3 * i, 3 * i + 2) for i in range(30)]),
    ]))

    rook_plus_bad = list(make_rook_graph(10, 10)[1]) + [(0, 11)]
    rook_minus_one = list(make_rook_graph(10, 10)[1])[:-1]
    disjoint_yes_tiny_claw = list(make_rook_graph(9, 9)[1]) + [(81, 82), (81, 83), (81, 84)]
    disjoint_yes_tiny_diamond = list(make_rook_graph(9, 9)[1]) + [(81, 82), (81, 83), (82, 83), (82, 84), (83, 84)]
    disjoint_yes_tiny_c5 = list(make_rook_graph(9, 9)[1]) + [(81, 82), (82, 83), (83, 84), (84, 85), (85, 81)]
    suite.add("05_adversarial", "rook_plus_minus", format_stream([
        (100, rook_plus_bad),
        (100, rook_minus_one),
    ]))
    suite.add("05_adversarial", "disjoint_tiny_bad", format_stream([
        (100, disjoint_yes_tiny_claw),
        (100, disjoint_yes_tiny_diamond),
        (100, disjoint_yes_tiny_c5),
    ]))
    suite.add("05_adversarial", "odd_rings", format_stream([
        make_clique_ring(9, 3),
        make_clique_ring(10, 3),
        make_cycle(99),
    ]))
    suite.add("05_adversarial", "line_petersen", format_stream([
        make_line_graph(10, petersen_edges),
    ]))
    suite.add("05_adversarial", "max_1000_pair", format_stream([
        make_max_exact_1000(random.Random(42), want_yes=True),
        make_max_exact_1000(random.Random(43), want_yes=False),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_rng = random.Random(202608)
    max_in_cases = [make_max_exact_1000(max_in_rng, want_yes=(i % 2 == 0)) for i in range(44)]
    suite.add("08_max_input", "forty_four_max", format_stream(max_in_cases))

    max_out_cases = []
    for i in range(2500):
        if i % 3 == 0:
            max_out_cases.append((1, []))
        elif i % 3 == 1:
            max_out_cases.append((3, [(0, 1), (1, 2), (0, 2)]))
        else:
            max_out_cases.append((4, [(0, 1), (0, 2), (0, 3)]))
    suite.add("09_max_output", "many_tiny", format_stream(max_out_cases))

    format_raw = (
        "  4   4  \r\n"
        "0\t1\r\n"
        "  0  2\r\n"
        "1\t\t2\r\n"
        "2 3 \r\n"
        "\r\n\r\n"
        "004 005\r\n"
        "000 001\r\n0 2\r\n1 2\r\n2 3\r\n0 3\r\n"
        "\r\n"
        "0 0\r\n"
    )
    suite.add("10_format", "crlf_tabs_spaces", format_raw, raw=True)
    suite.add("10_format", "multi_blank_single_zero", format_stream([
        (4, [(0, 1), (1, 2), (2, 0), (2, 3)]),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
    ], terminator="0", gap="\n\n\n\n"))

    repeat_yes = make_rook_graph(10, 10)
    repeat_no = (100, list(make_rook_graph(10, 10)[1]) + [(0, 11)])
    suite.add("11_state", "big_yes_then_tiny", format_stream([
        repeat_yes,
        (1, []),
        repeat_yes,
        (2, [(0, 1)]),
        (100, []),
    ]))
    suite.add("11_state", "big_no_then_tiny", format_stream([
        repeat_no,
        (3, [(0, 1), (1, 2), (0, 2)]),
        (4, [(0, 1), (0, 2), (0, 3)]),
        (100, [(63, 64), (64, 65), (65, 63)]),
        (100, [(62, 63), (63, 64), (64, 65), (65, 66), (66, 62)]),
    ]))

    word_boundary_edges = []
    for i in range(60, 68):
        for j in range(i + 1, 68):
            word_boundary_edges.append((i, j))
    word_boundary_star = [(63, i) for i in range(60, 68) if i != 63]
    word_boundary_bad = list(word_boundary_edges) + [(63, 99), (64, 99)]
    suite.add("12_numeric", "word_split_63_64", format_stream([
        (100, [(99, 0), (0, 63), (63, 64), (64, 99)]),
        (100, [(99, 0), (0, 63), (63, 64), (64, 65), (65, 99)]),
        (100, word_boundary_edges),
        (100, word_boundary_bad),
    ]))
    suite.add("12_numeric", "stars_at_boundaries", format_stream([
        (100, word_boundary_star),
        (100, [(i, 99) for i in range(99)]),
        (100, [(0, i) for i in range(1, 100)]),
        (100, [(63, i) for i in range(100) if i != 63]),
        (100, [(64, i) for i in range(100) if i != 64]),
    ]))
    suite.add("12_numeric", "reversed_endpoint_pairs", format_stream([
        (100, [(99, 98), (98, 64), (64, 63), (63, 0), (99, 0)]),
        (100, [(99, 98), (98, 97), (99, 97), (64, 63), (63, 62), (64, 62)]),
    ]))

    long_rng = random.Random(202613)
    long_cases = []
    for i in range(35):
        if i % 4 == 0:
            long_cases.append(make_rook_graph(10, 10))
        elif i % 4 == 1:
            long_cases.append(make_max_exact_1000(long_rng, want_yes=True))
        elif i % 4 == 2:
            long_cases.append(make_max_exact_1000(long_rng, want_yes=False))
        else:
            long_cases.append((100, list(make_rook_graph(10, 10)[1]) + [(0, 11)]))
    suite.add("13_long_run", "thirty_five_heavy", format_stream(long_cases))

    ext_rng = random.Random(202614)
    ext_cases = [make_max_exact_1000(ext_rng, want_yes=(i % 3 == 0)) for i in range(25)]
    ext_cases.extend([
        (100, word_boundary_edges),
        (100, word_boundary_bad),
        make_cycle(99),
        make_cycle(100),
        (100, list(make_rook_graph(10, 10)[1]) + [(0, 11)]),
    ])
    suite.add("14_extreme", "combined_maxima", format_stream(ext_cases, gap="\n\n\n"))

    envelope_raw = (
        "   \r\n"
        "004\t004\r\n"
        "000 001\r\n"
        "000\t002\r\n"
        "001 002\r\n"
        "002 003\r\n"
        "\t  \r\n"
        "003 003\r\n"
        "0 1\r\n1 2\r\n2 0\r\n"
        "   \r\n"
        "0"
    )
    suite.add("15_envelope", "no_eof_newline_zeros", envelope_raw, raw=True, expected="YES\nYES\n")
    suite.add("15_envelope", "blank_only_separators", " \t \n4 0\n\t \n \t\n3 2\n0 1\n1 2\n\n0 0", raw=True, expected="YES\nYES\n")

    suite.skip(
        "16_recursion",
        "Graph size is bounded by n <= 100 and m <= 1000, and the solver uses iterative BFS rather than recursion.",
    )
    suite.skip(
        "17_memory",
        "The statement caps n <= 100 and m <= 1000, so all solver tables are fixed static arrays under 16 KiB.",
    )
    suite.skip(
        "18_precision",
        "PRTYNGHT is a discrete graph consistency decision problem with integer indices and YES/NO output, using no floats.",
    )
    suite.skip(
        "19_collision",
        "Vertex and clique indices are bounded in 0..99, so direct array and bitset indexing replaces hash containers.",
    )

    suite.add("20_heuristic_trap", "odd_holes", format_stream([
        make_cycle(5),
        make_cycle(7),
        make_cycle(11),
    ]))
    suite.add("20_heuristic_trap", "clique_rings_odd_even", format_stream([
        make_clique_ring(5, 3),
        make_clique_ring(7, 3),
        make_clique_ring(5, 4),
        make_clique_ring(6, 3),
    ]))
    suite.add("20_heuristic_trap", "bipartite_vs_nonbipartite", format_stream([
        (4, [(0, 1), (0, 2), (0, 3)]),
        (3, [(0, 1), (1, 2), (0, 2)]),
        (4, [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]),
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
