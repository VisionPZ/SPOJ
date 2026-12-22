#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


class Dsu:
    def __init__(self, count):
        self.parent = list(range(count + 1))
        self.size = [1] * (count + 1)

    def find(self, node):
        root = node
        while self.parent[root] != root:
            root = self.parent[root]
        cur = node
        while self.parent[cur] != root:
            nxt = self.parent[cur]
            self.parent[cur] = root
            cur = nxt
        return root

    def union(self, left, right):
        rl = self.find(left)
        rr = self.find(right)
        if rl == rr:
            return False
        if self.size[rl] < self.size[rr]:
            rl, rr = rr, rl
        self.parent[rr] = rl
        self.size[rl] += self.size[rr]
        return True


def is_connected_dsu(vertex_count, edges, skip_first, skip_second):
    dsu = Dsu(vertex_count)
    components = vertex_count
    for idx, (left, right) in enumerate(edges, 1):
        if idx == skip_first or idx == skip_second:
            continue
        if dsu.union(left, right):
            components -= 1
    return components == 1


def solve_bruteforce_case(vertex_count, edges):
    edge_count = len(edges)
    if edge_count < vertex_count + 2:
        return None
    degree = [0] * (vertex_count + 1)
    for left, right in edges:
        degree[left] += 1
        degree[right] += 1
    if any(degree[city] < 2 for city in range(1, vertex_count + 1)):
        return None
    odd_count = sum(1 for city in range(1, vertex_count + 1) if degree[city] & 1)
    if odd_count not in (2, 4):
        return None
    for first_id in range(1, edge_count + 1):
        a1, b1 = edges[first_id - 1]
        degree[a1] -= 1
        degree[b1] -= 1
        for second_id in range(first_id + 1, edge_count + 1):
            a2, b2 = edges[second_id - 1]
            if (degree[a1] & 1) == 0:
                pass
            degree[a2] -= 1
            degree[b2] -= 1
            if all((degree[city] & 1) == 0 and degree[city] >= 2 for city in range(1, vertex_count + 1)):
                if is_connected_dsu(vertex_count, edges, first_id, second_id):
                    return (first_id, second_id)
            degree[a2] += 1
            degree[b2] += 1
        degree[a1] += 1
        degree[b1] += 1
    return None


def cycle_space_hashes(vertex_count, edges):
    edge_count = len(edges)
    adj = [[] for _ in range(vertex_count + 1)]
    for edge_id, (left, right) in enumerate(edges, 1):
        adj[left].append((right, edge_id))
        adj[right].append((left, edge_id))
    visited = [False] * (vertex_count + 1)
    parent = [0] * (vertex_count + 1)
    parent_edge = [0] * (vertex_count + 1)
    order = []
    queue = deque([1])
    visited[1] = True
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt, edge_id in adj[node]:
            if not visited[nxt]:
                visited[nxt] = True
                parent[nxt] = node
                parent_edge[nxt] = edge_id
                queue.append(nxt)
    if len(order) != vertex_count:
        return None
    is_tree_edge = [False] * (edge_count + 1)
    for node in range(2, vertex_count + 1):
        is_tree_edge[parent_edge[node]] = True
    rng = random.Random(20261222)
    edge_hash = [0] * (edge_count + 1)
    node_xor = [0] * (vertex_count + 1)
    for edge_id, (left, right) in enumerate(edges, 1):
        if not is_tree_edge[edge_id]:
            weight = rng.getrandbits(128) or 1
            edge_hash[edge_id] = weight
            node_xor[left] ^= weight
            node_xor[right] ^= weight
    for node in reversed(order):
        pe = parent_edge[node]
        if pe != 0:
            edge_hash[pe] = node_xor[node]
            node_xor[parent[node]] ^= node_xor[node]
    return edge_hash


def solve_oracle_case(vertex_count, edges):
    edge_count = len(edges)
    if edge_count < vertex_count + 2:
        return None
    if edge_count <= 80:
        return solve_bruteforce_case(vertex_count, edges)
    degree = [0] * (vertex_count + 1)
    for left, right in edges:
        degree[left] += 1
        degree[right] += 1
    if any(degree[city] < 2 for city in range(1, vertex_count + 1)):
        return None
    odd_vertices = [city for city in range(1, vertex_count + 1) if degree[city] & 1]
    if len(odd_vertices) not in (2, 4):
        return None
    edge_hash = cycle_space_hashes(vertex_count, edges)
    if edge_hash is None:
        return None
    if len(odd_vertices) == 4:
        lookup = {}
        odd_set = set(odd_vertices)
        for edge_id, (left, right) in enumerate(edges, 1):
            if left in odd_set and right in odd_set:
                key = (left, right) if left < right else (right, left)
                lookup[key] = edge_id
        v0, v1, v2, v3 = odd_vertices
        pairings = [
            ((v0, v1), (v2, v3)),
            ((v0, v2), (v1, v3)),
            ((v0, v3), (v1, v2)),
        ]
        candidates = []
        for (a1, b1), (a2, b2) in pairings:
            k1 = (a1, b1) if a1 < b1 else (b1, a1)
            k2 = (a2, b2) if a2 < b2 else (b2, a2)
            if k1 in lookup and k2 in lookup:
                e1, e2 = lookup[k1], lookup[k2]
                if e1 > e2:
                    e1, e2 = e2, e1
                candidates.append((e1, e2))
        candidates.sort()
        for e1, e2 in candidates:
            if edge_hash[e1] != 0 and edge_hash[e2] != 0 and edge_hash[e1] != edge_hash[e2]:
                return (e1, e2)
        return None
    start_city, target_city = odd_vertices
    start_adj = {}
    for edge_id, (left, right) in enumerate(edges, 1):
        if left == start_city:
            start_adj[right] = edge_id
        elif right == start_city:
            start_adj[left] = edge_id
    best = None
    for edge_id, (left, right) in enumerate(edges, 1):
        mid = 0
        if left == target_city:
            mid = right
        elif right == target_city:
            mid = left
        if mid != 0 and mid in start_adj:
            e1 = start_adj[mid]
            e2 = edge_id
            if edge_hash[e1] != 0 and edge_hash[e2] != 0 and edge_hash[e1] != edge_hash[e2]:
                cand = (e1, e2) if e1 < e2 else (e2, e1)
                if best is None or cand < best:
                    best = cand
    return best


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    lines = []
    case_index = 0
    while pos + 1 < total:
        vertex_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        pos += 2
        edges = []
        for _ in range(edge_count):
            edges.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        case_index += 1
        answer = solve_oracle_case(vertex_count, edges)
        if answer is None:
            lines.append(f"Case {case_index}: NO")
        else:
            lines.append(f"Case {case_index}: YES\n{answer[0]} {answer[1]}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(vertex_count, edges):
    assert 1 <= vertex_count <= 200000
    assert 1 <= len(edges) <= 200000
    seen = set()
    for left, right in edges:
        assert 1 <= left <= vertex_count and 1 <= right <= vertex_count and left != right
        key = (left, right) if left < right else (right, left)
        assert key not in seen, f"duplicate edge {key}"
        seen.add(key)
    out = [f"{vertex_count} {len(edges)}"]
    out.extend(f"{left} {right}" for left, right in edges)
    return "\n".join(out)


def format_cases(case_list):
    return "\n".join(format_case(vc, edges) for vc, edges in case_list)


def self_check():
    sample_edges = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    assert solve_bruteforce_case(4, sample_edges) == (1, 6)
    articulation_no = [
        (1, 2), (2, 3), (3, 4), (4, 1),
        (2, 5), (5, 6), (6, 2),
        (1, 7), (7, 8), (8, 3),
    ]
    assert solve_bruteforce_case(8, articulation_no) is None
    assert solve_bruteforce_case(3, [(1, 2), (2, 3), (3, 1)]) is None
    k34_edges = [(a, b) for a in (1, 2, 3) for b in (4, 5, 6, 7)]
    assert solve_bruteforce_case(7, k34_edges) is None
    hash_sample = cycle_space_hashes(4, sample_edges)
    assert hash_sample[1] != 0 and hash_sample[6] != 0 and hash_sample[1] != hash_sample[6]


def make_simple_random_graph(rng, vertex_count, extra_edges):
    edge_set = set()
    edges = []
    def add(left, right):
        if left == right:
            return False
        key = (left, right) if left < right else (right, left)
        if key in edge_set:
            return False
        edge_set.add(key)
        edges.append(key)
        return True
    order = list(range(1, vertex_count + 1))
    rng.shuffle(order)
    for idx in range(vertex_count):
        add(order[idx], order[(idx + 1) % vertex_count])
    attempts = 0
    target_total = len(edges) + extra_edges
    max_possible = vertex_count * (vertex_count - 1) // 2
    target_total = min(target_total, max_possible)
    while len(edges) < target_total and attempts < extra_edges * 10 + 50:
        attempts += 1
        left = rng.randint(1, vertex_count)
        right = rng.randint(1, vertex_count)
        add(left, right)
    rng.shuffle(edges)
    return vertex_count, edges


def make_two_odd_planted(rng, vertex_count, extra_edges):
    edge_set = set()
    edges = []
    def add(left, right):
        if left == right:
            return False
        key = (left, right) if left < right else (right, left)
        if key in edge_set:
            return False
        edge_set.add(key)
        edges.append(key)
        return True
    order = list(range(1, vertex_count + 1))
    rng.shuffle(order)
    for idx in range(vertex_count):
        add(order[idx], order[(idx + 1) % vertex_count])
    u = order[0]
    w = order[2]
    v = order[1]
    if not add(u, order[3 % vertex_count]):
        pass
    target = min(vertex_count * (vertex_count - 1) // 2, len(edges) + extra_edges)
    attempts = 0
    while len(edges) < target and attempts < extra_edges * 10 + 40:
        attempts += 1
        add(rng.randint(1, vertex_count), rng.randint(1, vertex_count))
    degree = [0] * (vertex_count + 1)
    for left, right in edges:
        degree[left] += 1
        degree[right] += 1
    odds = [city for city in range(1, vertex_count + 1) if degree[city] & 1]
    for idx in range(0, len(odds) - 2, 2):
        add(odds[idx], odds[idx + 1])
    rng.shuffle(edges)
    return vertex_count, edges


def make_random_block(rng, per_seed):
    cases = []
    used_edges = 0
    case_cap = 20
    while len(cases) < case_cap and used_edges < per_seed:
        mode = rng.randint(0, 5)
        vc = rng.randint(4, 14)
        if mode == 0:
            vc, edges = make_simple_random_graph(rng, vc, rng.randint(1, 5))
        elif mode == 1:
            vc, edges = make_simple_random_graph(rng, vc, rng.randint(2, 10))
        elif mode == 2:
            vc = max(5, vc)
            vc, edges = make_two_odd_planted(rng, vc, rng.randint(1, 8))
        elif mode == 3:
            left_n = rng.randint(3, 6)
            right_n = rng.randint(3, 6)
            edge_set = set()
            edges = []
            for a in range(1, left_n + 1):
                b = (a % left_n) + 1
                key = (a, b) if a < b else (b, a)
                edges.append(key)
                edge_set.add(key)
            for b in range(left_n + 1, left_n + right_n + 1):
                nxt = left_n + 1 + ((b - left_n) % right_n)
                key = (b, nxt) if b < nxt else (nxt, b)
                edges.append(key)
                edge_set.add(key)
            hub = rng.randint(1, left_n)
            for _ in range(rng.randint(1, 4)):
                target = rng.randint(left_n + 1, left_n + right_n)
                key = (hub, target) if hub < target else (target, hub)
                if key not in edge_set:
                    edge_set.add(key)
                    edges.append(key)
            for _ in range(rng.randint(0, 4)):
                a = rng.randint(1, left_n)
                b = rng.randint(1, left_n)
                if a != b:
                    key = (a, b) if a < b else (b, a)
                    if key not in edge_set:
                        edge_set.add(key)
                        edges.append(key)
            rng.shuffle(edges)
            vc = left_n + right_n
        elif mode == 4:
            vc = rng.randint(6, 12)
            edge_set = set()
            edges = []
            for a in range(1, vc + 1):
                b = (a % vc) + 1
                key = (a, b) if a < b else (b, a)
                edges.append(key)
                edge_set.add(key)
            while len(edges) < vc + 2:
                a = rng.randint(1, vc)
                b = rng.randint(1, vc)
                if a != b:
                    key = (a, b) if a < b else (b, a)
                    if key not in edge_set:
                        edge_set.add(key)
                        edges.append(key)
            rng.shuffle(edges)
        else:
            vc = rng.randint(3, 8)
            edge_set = set()
            edges = []
            for a in range(1, vc + 1):
                for b in range(a + 1, vc + 1):
                    if rng.random() < 0.65:
                        edges.append((a, b))
            if not edges:
                edges.append((1, 2))
            rng.shuffle(edges)
        cases.append((vc, edges))
        used_edges += max(1, len(edges))
    return format_cases(cases)


def make_exhaustive_cases():
    out = []
    all_k4 = [(a, b) for a in range(1, 5) for b in range(a + 1, 5)]
    chunk = []
    for mask in range(1, 1 << len(all_k4)):
        edges = [all_k4[bit] for bit in range(len(all_k4)) if (mask >> bit) & 1]
        chunk.append((4, edges))
    out.append(("all_n4_labeled", format_cases(chunk)))

    all_k5 = [(a, b) for a in range(1, 6) for b in range(a + 1, 6)]
    chunk5 = []
    for mask in range(1, 1 << len(all_k5)):
        if mask.bit_count() >= 7:
            edges = [all_k5[bit] for bit in range(len(all_k5)) if (mask >> bit) & 1]
            chunk5.append((5, edges))
    out.append(("all_n5_m7plus", format_cases(chunk5)))
    return out


def make_max_cycle_two_chords(vertex_count, chord_mode):
    edges = [(city, city + 1) for city in range(1, vertex_count)]
    edges.append((vertex_count, 1))
    if chord_mode == "two_odd":
        edges.append((1, 3))
        edges.append((2, 4))
        edges.append((1, 5))
    elif chord_mode == "two_odd_valid":
        edges.append((1, 3))
        edges.append((3, 5))
        edges.append((1, 4))
    else:
        edges.append((1, 3))
        edges.append((2, 4))
    return vertex_count, edges


def make_many_common_neighbors_case():
    common = 66664
    vertex_count = common + 2
    edges = []
    u = 1
    w = 2
    for idx in range(common):
        v = 3 + idx
        edges.append((u, v))
        edges.append((v, w))
    for idx in range(0, common - 2, 2):
        v1 = 3 + idx
        v2 = 4 + idx
        edges.append((v1, v2))
    edges.append((1, 3 + common - 1)) if False else None
    while len(edges) > 200000:
        edges.pop()
    return vertex_count, edges


def make_valid_many_common_neighbors():
    common = 49999
    vertex_count = common + 2
    edges = []
    u = 1
    w = 2
    for idx in range(common):
        v = 3 + idx
        edges.append((u, v))
        edges.append((v, w))
    for idx in range(common - 1):
        edges.append((3 + idx, 4 + idx))
    edges.append((3 + common - 1, 3))
    return vertex_count, edges


def make_articulation_max_case():
    edges = []
    u = 1
    w = 2
    chain_len = 199989
    edges.append((u, 3))
    edges.append((3, w))
    edges.append((w, 4))
    edges.append((4, u))
    edges.append((u, 5))
    edges.append((5, w))
    edges.append((u, 6))
    edges.append((6, 7))
    edges.append((7, 8))
    edges.append((8, u))
    prev = 3
    for idx in range(9, 9 + chain_len):
        edges.append((prev, idx))
        prev = idx
    edges.append((prev, 3))
    vertex_count = 8 + chain_len
    return vertex_count, edges


def make_deep_chain_2ecc():
    vertex_count = 199996
    edges = [(city, city + 1) for city in range(1, vertex_count)]
    edges.append((vertex_count, 1))
    edges.append((1, 3))
    edges.append((2, 4))
    edges.append((1, 5))
    edges.append((vertex_count, vertex_count - 2))
    return vertex_count, edges


def make_four_odd_max_case():
    vertex_count = 199994
    edges = [(city, city + 1) for city in range(1, vertex_count)]
    edges.append((vertex_count, 1))
    edges.append((1, 3))
    edges.append((1, 4))
    edges.append((2, 3))
    edges.append((2, 4))
    edges.append((3, 5))
    edges.append((4, 6))
    return vertex_count, edges


def make_four_odd_max_valid():
    vertex_count = 199998
    edges = [(city, city + 1) for city in range(1, vertex_count)]
    edges.append((vertex_count, 1))
    edges.append((1, 5))
    edges.append((2, 6))
    return vertex_count, edges


def main():
    self_check()
    suite = Suite(
        "TRIP2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2500000,
        max_output_bytes=20000,
    )

    suite.sample(format_case(4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]))

    suite.add("02_tiny", "min_n2_m1", format_case(2, [(1, 2)]))
    suite.add("02_tiny", "triangle", format_case(3, [(1, 2), (2, 3), (3, 1)]))
    suite.add("02_tiny", "c4", format_case(4, [(1, 2), (2, 3), (3, 4), (4, 1)]))
    suite.add("02_tiny", "k4_minus_e", format_case(4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4)]))
    suite.add("02_tiny", "n5_m7_valid_two_odd", format_case(5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1), (1, 3), (2, 4)]))
    suite.add("02_tiny", "n5_m7_valid_two_odd_alt", format_case(5, [(1, 3), (1, 4), (1, 5), (2, 3), (2, 4), (2, 5), (3, 4)]))

    suite.add("03_boundary", "n1_edge_case", format_case(3, [(1, 2)]))
    suite.add("03_boundary", "disconnected_valid_plus_iso", format_case(5, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]))
    suite.add("03_boundary", "deg1_leaf", format_case(5, [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3), (2, 4), (4, 5)]))
    suite.add("03_boundary", "all_even_k5", format_case(5, [(a, b) for a in range(1, 6) for b in range(a + 1, 6)]))
    suite.add("03_boundary", "six_odd_k6", format_case(6, [(a, b) for a in range(1, 7) for b in range(a + 1, 7)]))
    suite.add("03_boundary", "two_components_four_odd", format_case(8, [
        (1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4),
        (5, 6), (6, 7), (7, 8), (8, 5),
    ]))

    suite.add("04_structured", "k33_six_odd", format_case(6, [(a, b) for a in (1, 2, 3) for b in (4, 5, 6)]))
    suite.add("04_structured", "k34_four_odd", format_case(7, [(a, b) for a in (1, 2, 3) for b in (4, 5, 6, 7)]))
    suite.add("04_structured", "wheel_5", format_case(5, [(1, 2), (2, 3), (3, 4), (4, 1), (5, 1), (5, 2), (5, 3), (5, 4)]))
    suite.add("04_structured", "wheel_6", format_case(6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5)]))
    suite.add("04_structured", "k24_all_even", format_case(6, [(a, b) for a in (1, 2) for b in (3, 4, 5, 6)]))
    suite.add("04_structured", "k25_two_odd", format_case(7, [(a, b) for a in (1, 2) for b in (3, 4, 5, 6, 7)]))

    suite.add("05_adversarial", "two_odd_art_point_cut_no", format_case(8, [
        (1, 2), (2, 3), (3, 4), (4, 1),
        (2, 5), (5, 6), (6, 2),
        (1, 7), (7, 8), (8, 3),
    ]))
    suite.add("05_adversarial", "two_odd_art_point_skip_to_valid", format_case(9, [
        (1, 2), (2, 3),
        (2, 5), (5, 6), (6, 2),
        (1, 7), (7, 8), (8, 3),
        (1, 9), (9, 3),
        (1, 4), (4, 3),
        (4, 9),
    ]))
    suite.add("05_adversarial", "two_odd_opposite_sides_valid", format_case(7, [
        (1, 2), (2, 3), (3, 1),
        (2, 4), (4, 5), (5, 2),
        (2, 6), (6, 7), (7, 5),
        (4, 7),
    ]))
    suite.add("05_adversarial", "two_odd_three_edges_in_up_valid", format_case(8, [
        (1, 2), (2, 3), (3, 4), (4, 1),
        (2, 5), (5, 6), (6, 2),
        (2, 7), (7, 3), (7, 4),
        (1, 8), (8, 3),
    ]))
    suite.add("05_adversarial", "two_odd_bridge_separated", format_case(8, [
        (1, 2), (2, 3), (3, 1),
        (3, 4),
        (4, 5), (5, 6), (6, 4),
        (4, 7), (7, 8), (8, 4),
    ]))
    suite.add("05_adversarial", "two_odd_direct_edge_no_common", format_case(6, [
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1),
        (1, 4),
    ]))
    suite.add("05_adversarial", "two_odd_direct_edge_plus_valid", format_case(6, [
        (1, 4),
        (1, 2), (2, 4),
        (1, 3), (3, 4),
        (2, 5), (5, 3),
        (2, 3),
        (1, 6), (6, 4),
    ]))
    suite.add("05_adversarial", "two_odd_all_common_deg2_no", format_case(5, [
        (1, 2), (2, 3),
        (1, 4), (4, 3),
        (1, 5), (5, 3),
    ]))
    suite.add("05_adversarial", "two_odd_all_deg2_plus_valid", format_case(7, [
        (1, 2), (2, 3),
        (1, 4), (4, 3),
        (1, 5), (5, 3),
        (1, 6), (6, 7), (7, 3),
        (5, 6),
    ]))
    suite.add("05_adversarial", "four_odd_only_last_matching_connected", format_case(8, [
        (1, 2), (3, 4),
        (1, 3), (2, 4),
        (1, 4), (2, 3),
        (1, 5), (5, 6), (6, 2),
        (3, 7), (7, 8), (8, 4),
    ]))
    suite.add("05_adversarial", "four_odd_all_matchings_disconnect", format_case(6, [
        (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1),
        (1, 4), (2, 5),
    ]))
    suite.add("05_adversarial", "four_odd_with_remote_bridge", format_case(8, [
        (1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4),
        (4, 5),
        (5, 6), (6, 7), (7, 8), (8, 5),
    ]))
    suite.add("05_adversarial", "four_odd_lex_order_trap", format_case(4, [
        (2, 3), (1, 4), (1, 3), (2, 4), (3, 4), (1, 2),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=220)

    suite.exhaustive_cases(make_exhaustive_cases)

    vc8, edges8 = make_four_odd_max_valid()
    suite.add("08_max_input", "cycle_two_chords_200k", format_case(vc8, edges8))

    many_yes = []
    for shift in range(1200):
        base = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
        rot = shift % 6
        many_yes.append((4, base[rot:] + base[:rot]))
    suite.add("09_max_output", "thousand_yes_cases", format_cases(many_yes))

    suite.add("10_format", "blanks_and_spaces",
              "\n  4   6  \n\n 1 2 \n1   3\n1 4\n2 3\n2 4\n3 4\n\n   5  7\n1 2\n2 3\n3 4\n4 5\n5 1\n1 3\n2 4\n\n\n")

    mixed = [
        (4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]),
        (8, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 5), (5, 6), (6, 2), (1, 7), (7, 8), (8, 3)]),
        (7, [(1, 2), (2, 3), (3, 1), (2, 4), (4, 5), (5, 2), (2, 6), (6, 7), (7, 5), (4, 7)]),
        (5, [(a, b) for a in range(1, 6) for b in range(a + 1, 6)]),
        (4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]),
        (7, [(a, b) for a in (1, 2, 3) for b in (4, 5, 6, 7)]),
    ] * 10
    suite.add("11_state", "alternating_state_reuse", format_cases(mixed))

    vc12, edges12 = make_four_odd_max_valid()
    edges12_rev = [edges12[-1], edges12[-2]] + edges12[:-2]
    edges12_max = [edges12[1], edges12[0]] + edges12[2:]
    suite.add("12_numeric", "large_edge_ids_min", format_case(vc12, edges12_rev))
    suite.add("12_numeric", "large_edge_ids_max", format_case(vc12, edges12_max))

    vc13, edges13 = make_valid_many_common_neighbors()
    suite.add("13_long_run", "fifty_k_common_neighbors", format_case(vc13, edges13))

    vc14, edges14 = make_articulation_max_case()
    suite.add("14_extreme", "max_articulation_200k", format_case(vc14, edges14))

    raw_env = (
        "0004\t0006   \r\n"
        "\r\n"
        " 01\t02\r\n"
        "01 03 \r\n"
        "1 4\r\n"
        "2 3\r\n"
        "2 4\r\n"
        "3 4\r\n"
        "   \r\n"
        "0005  0007\r\n"
        "1 2\r\n2 3\r\n3 4\r\n4 5\r\n5 1\r\n1 3\r\n2 4"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", raw_env,
              expected=oracle(raw_env), raw=True)

    vc16, edges16 = make_deep_chain_2ecc()
    suite.add("16_recursion", "deep_chain_200k", format_case(vc16, edges16))

    vc17, edges17 = make_four_odd_max_valid()
    edges17_shifted = edges17[1:] + [edges17[0]]
    suite.add("17_memory", "max_graph_200k", format_case(vc17, edges17_shifted))

    suite.skip("18_precision", "problem uses unweighted integer graphs with exact parity and connectivity and no floating point")
    suite.skip("19_collision", "solution indexes flat arrays directly by bounded city and edge IDs without hash containers")

    suite.add("20_heuristic_trap", "skip_cut_pair_take_later", format_case(8, [
        (1, 2), (2, 3),
        (1, 4), (4, 3),
        (2, 5), (5, 6), (6, 2),
        (1, 7), (7, 8), (8, 3),
        (4, 7), (4, 8),
    ]))
    suite.add("20_heuristic_trap", "four_odd_greedy_first_edge_wrong", format_case(7, [
        (1, 2), (3, 4),
        (1, 3), (2, 4),
        (1, 5), (5, 2),
        (3, 6), (6, 7), (7, 4),
        (2, 3), (1, 4),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
