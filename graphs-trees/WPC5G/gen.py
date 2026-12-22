#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_case(text):
    tokens = text.split()
    pos = 0
    organizer_count = int(tokens[pos])
    parliament_count = int(tokens[pos + 1])
    civilian_count = int(tokens[pos + 2])
    pos += 3
    group_a = []
    group_b = []
    for _ in range(civilian_count):
        group = tokens[pos]
        pos += 1
        loved = set()
        while True:
            value = int(tokens[pos])
            pos += 1
            if value == -1:
                break
            loved.add(value)
        hated = set()
        while True:
            value = int(tokens[pos])
            pos += 1
            if value == -1:
                break
            hated.add(value)
        if group == "A":
            group_a.append((loved, hated))
        else:
            group_b.append((loved, hated))
    return organizer_count, parliament_count, civilian_count, group_a, group_b


def dinic_max_flow(node_count, source, sink, adj):
    level = [-1] * node_count

    def bfs():
        for idx in range(node_count):
            level[idx] = -1
        level[source] = 0
        queue = deque([source])
        while queue:
            node = queue.popleft()
            if node == sink:
                continue
            for edge in adj[node]:
                if edge[1] > 0 and level[edge[0]] == -1:
                    level[edge[0]] = level[node] + 1
                    queue.append(edge[0])
        return level[sink] != -1

    def dfs(node, pushed, ptr):
        if node == sink or pushed == 0:
            return pushed
        edges = adj[node]
        while ptr[node] < len(edges):
            edge = edges[ptr[node]]
            target = edge[0]
            cap = edge[1]
            if cap > 0 and level[target] == level[node] + 1:
                tr = dfs(target, pushed if pushed < cap else cap, ptr)
                if tr > 0:
                    edge[1] -= tr
                    adj[target][edge[2]][1] += tr
                    return tr
            ptr[node] += 1
        return 0

    flow = 0
    while bfs():
        ptr = [0] * node_count
        while True:
            pushed = dfs(source, 10**9, ptr)
            if pushed == 0:
                break
            flow += pushed
    return flow


def oracle_solve(text):
    _, _, civilian_count, group_a, group_b = parse_case(text)
    left_count = len(group_a)
    right_count = len(group_b)
    if left_count == 0 or right_count == 0:
        return f"{civilian_count}\n"
    source = 0
    left_base = 1
    right_base = 1 + left_count
    sink = right_base + right_count
    node_count = sink + 1
    adj = [[] for _ in range(node_count)]

    def add_cap_edge(u, v, cap):
        adj[u].append([v, cap, len(adj[v])])
        adj[v].append([u, 0, len(adj[u]) - 1])

    for left_idx, (love_org, hate_mp) in enumerate(group_a):
        u = left_base + left_idx
        add_cap_edge(source, u, 1)
        for right_idx, (love_mp, hate_org) in enumerate(group_b):
            if (love_org & hate_org) or (hate_mp & love_mp):
                add_cap_edge(u, right_base + right_idx, 1)
    for right_idx in range(right_count):
        add_cap_edge(right_base + right_idx, sink, 1)

    matching = dinic_max_flow(node_count, source, sink, adj)
    return f"{civilian_count - matching}\n"


def brute_force_assignments(text):
    organizer_count, parliament_count, _, group_a, group_b = parse_case(text)
    best = 0
    for org_mask in range(1 << organizer_count):
        for mp_mask in range(1 << parliament_count):
            satisfied = 0
            for love_org, hate_mp in group_a:
                ok = True
                for item in love_org:
                    if (org_mask >> (item - 1)) & 1:
                        ok = False
                        break
                if ok:
                    for item in hate_mp:
                        if not ((mp_mask >> (item - 1)) & 1):
                            ok = False
                            break
                if ok:
                    satisfied += 1
            for love_mp, hate_org in group_b:
                ok = True
                for item in love_mp:
                    if (mp_mask >> (item - 1)) & 1:
                        ok = False
                        break
                if ok:
                    for item in hate_org:
                        if not ((org_mask >> (item - 1)) & 1):
                            ok = False
                            break
                if ok:
                    satisfied += 1
            if satisfied > best:
                best = satisfied
    return f"{best}\n"


def format_case(n1, n2, rows):
    lines = [f"{n1} {n2}", str(len(rows))]
    for group, loved, hated in rows:
        love_part = " ".join(str(x) for x in loved)
        hate_part = " ".join(str(x) for x in hated)
        parts = [group]
        if love_part:
            parts.append(love_part)
        parts.append("-1")
        if hate_part:
            parts.append(hate_part)
        parts.append("-1")
        lines.append(" ".join(parts))
    return "\n".join(lines) + "\n"


def check_oracle_constants():
    sample = "5 5\n3\nA 1 -1 5 3 -1\nB 2 3 -1 2 5 -1\nB -1 -1\n"
    assert oracle_solve(sample) == "2\n"
    assert brute_force_assignments(sample) == "2\n"

    single = format_case(1, 1, [("A", [], [])])
    assert oracle_solve(single) == "1\n"
    assert brute_force_assignments(single) == "1\n"

    complete_3 = format_case(
        1, 1,
        [("A", [1], []), ("A", [1], []), ("A", [1], []),
         ("B", [], [1]), ("B", [], [1]), ("B", [], [1])],
    )
    assert oracle_solve(complete_3) == "3\n"
    assert brute_force_assignments(complete_3) == "3\n"

    disjoint_6 = format_case(
        3, 3,
        [("A", [1], [1]), ("A", [2], [2]), ("A", [3], [3]),
         ("B", [1], [2]), ("B", [2], [3]), ("B", [3], [1])],
    )
    assert oracle_solve(disjoint_6) == "3\n"
    assert brute_force_assignments(disjoint_6) == "3\n"

    rng = random.Random(12345)
    for _ in range(25):
        n1 = rng.randint(1, 4)
        n2 = rng.randint(1, 4)
        n = rng.randint(1, 8)
        rows = []
        for _ in range(n):
            group = rng.choice(("A", "B"))
            same_lim = n1 if group == "A" else n2
            other_lim = n2 if group == "A" else n1
            loved = [rng.randint(1, same_lim) for _ in range(rng.randint(0, 3))]
            hated = [rng.randint(1, other_lim) for _ in range(rng.randint(0, 3))]
            rows.append((group, loved, hated))
        text = format_case(n1, n2, rows)
        assert oracle_solve(text) == brute_force_assignments(text)


def greedy_max_group(text):
    _, _, _, group_a, group_b = parse_case(text)
    return max(len(group_a), len(group_b))


def greedy_min_degree(text):
    _, _, civilian_count, group_a, group_b = parse_case(text)
    left_count = len(group_a)
    right_count = len(group_b)
    adj = [set() for _ in range(left_count + right_count)]
    for i, (love_org, hate_mp) in enumerate(group_a):
        for j, (love_mp, hate_org) in enumerate(group_b):
            if (love_org & hate_org) or (hate_mp & love_mp):
                adj[i].add(left_count + j)
                adj[left_count + j].add(i)
    alive = set(range(left_count + right_count))
    picked = 0
    while alive:
        chosen = min(alive, key=lambda v: (len(adj[v] & alive), v))
        picked += 1
        remove = {chosen} | (adj[chosen] & alive)
        alive -= remove
    return picked


def make_random_block(rng, per_seed):
    mode = rng.randrange(5)
    if mode == 0:
        n1 = rng.randint(1, 6)
        n2 = rng.randint(1, 6)
        n = min(500, max(1, per_seed + rng.randint(-150, 300)))
    elif mode == 1:
        n1 = rng.randint(10, 60)
        n2 = rng.randint(10, 60)
        n = min(500, rng.randint(120, 400))
    elif mode == 2:
        n1 = rng.randint(200, 1000)
        n2 = rng.randint(200, 1000)
        n = min(500, rng.randint(200, 500))
    elif mode == 3:
        n1 = 1000000
        n2 = 1000000
        n = min(500, rng.randint(50, 300))
    else:
        n1 = rng.randint(1, 200)
        n2 = rng.randint(1, 200)
        n = min(500, rng.randint(200, 500))
    a_prob = rng.choice((0.15, 0.35, 0.5, 0.65, 0.85))
    rows = []
    pool_size = min(n1, 1000)
    base_org = 0 if n1 <= 1000 else rng.randint(0, n1 - pool_size)
    mp_pool = min(n2, 1000)
    base_mp = 0 if n2 <= 1000 else rng.randint(0, n2 - mp_pool)
    for _ in range(n):
        group = "A" if rng.random() < a_prob else "B"
        max_l = min(50, max(0, rng.randint(0, 25 if mode in (2, 4) else 10)))
        max_h = min(50, max(0, rng.randint(0, 25 if mode in (2, 4) else 10)))
        if group == "A":
            loved = [base_org + rng.randint(1, pool_size) for _ in range(max_l)]
            hated = [base_mp + rng.randint(1, mp_pool) for _ in range(max_h)]
        else:
            loved = [base_mp + rng.randint(1, mp_pool) for _ in range(max_l)]
            hated = [base_org + rng.randint(1, pool_size) for _ in range(max_h)]
        rows.append((group, loved, hated))
    return format_case(n1, n2, rows)


def build_ladder_case(pairs):
    rows = []
    for i in range(pairs):
        love_orgs = [i + 1]
        if i + 1 < pairs:
            love_orgs.append(i + 2)
        rows.append(("A", love_orgs, []))
    for i in range(pairs):
        rows.append(("B", [], [i + 1]))
    return format_case(pairs, 1, rows)


def build_path_case(pairs):
    rows = []
    for i in range(pairs):
        hate_mps = [i + 1]
        if i > 0:
            hate_mps.append(i)
        rows.append(("A", [], hate_mps))
    for i in range(pairs):
        rows.append(("B", [i + 1], []))
    return format_case(1, pairs, rows)


def build_suite():
    check_oracle_constants()
    max_input_sample = format_case(
        1000000, 1000000,
        [("A" if i % 2 == 0 else "B", [1000000] * 50, [1000000] * 50) for i in range(500)],
    )
    max_input_bytes = len(max_input_sample.encode("utf-8"))
    max_output_bytes = 4

    suite = Suite(
        "WPC5G",
        oracle_solve,
        HERE,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("5 5\n3\nA 1 -1 5 3 -1\nB 2 3 -1 2 5 -1\nB -1 -1\n")

    suite.add("02_tiny", "single_a_empty", format_case(1, 1, [("A", [], [])]))
    suite.add("02_tiny", "single_b_empty", format_case(1, 1, [("B", [], [])]))
    suite.add("02_tiny", "single_a_love", format_case(1, 1, [("A", [1], [])]))
    suite.add("02_tiny", "single_b_hate", format_case(1, 1, [("B", [], [1])]))
    suite.add("02_tiny", "pair_conflict_org", format_case(1, 1, [("A", [1], []), ("B", [], [1])]))
    suite.add("02_tiny", "pair_conflict_mp", format_case(1, 1, [("A", [], [1]), ("B", [1], [])]))
    suite.add("02_tiny", "pair_no_conflict", format_case(2, 2, [("A", [1], [1]), ("B", [2], [2])]))
    suite.add("02_tiny", "two_a_same_org", format_case(1, 1, [("A", [1], [1]), ("A", [1], [1])]))

    suite.add("03_boundary", "all_500_group_a", format_case(1, 1, [("A", [1], [1]) for _ in range(500)]))
    suite.add("03_boundary", "all_500_group_b", format_case(1, 1, [("B", [1], [1]) for _ in range(500)]))
    suite.add("03_boundary", "id_1_and_1e6", format_case(1000000, 1000000, [
        ("A", [1, 1000000], [1, 1000000]),
        ("B", [1000000], [1]),
        ("B", [2], [999999]),
    ]))
    suite.add("03_boundary", "one_full_50_50", format_case(50, 50, [
        ("A", list(range(1, 51)), list(range(1, 51))),
        ("B", [50], [1]),
    ]))
    suite.add("03_boundary", "zero_love_50_hate", format_case(50, 50, [
        ("A", [], list(range(1, 51))),
        ("B", list(range(1, 51)), []),
    ]))
    suite.add("03_boundary", "50_love_zero_hate", format_case(50, 50, [
        ("A", list(range(1, 51)), []),
        ("B", [], list(range(1, 51))),
    ]))
    suite.add("03_boundary", "n500_n1_1_n2_1_half", format_case(1, 1, [
        ("A" if i < 250 else "B", [1], [1]) for i in range(500)
    ]))

    suite.add("04_structured", "complete_org_conflict", format_case(1, 1, [
        ("A" if i < 250 else "B", [1] if i < 250 else [], [] if i < 250 else [1]) for i in range(500)
    ]))
    suite.add("04_structured", "complete_mp_conflict", format_case(1, 1, [
        ("A" if i < 250 else "B", [] if i < 250 else [1], [1] if i < 250 else []) for i in range(500)
    ]))
    suite.add("04_structured", "empty_edges_500", format_case(500, 500, [
        ("A" if i % 2 == 0 else "B", [], []) for i in range(500)
    ]))
    suite.add("04_structured", "perfect_matching_250", format_case(250, 250, (
        [("A", [i + 1], []) for i in range(250)] +
        [("B", [], [i + 1]) for i in range(250)]
    )))
    suite.add("04_structured", "star_one_a_499_b", format_case(1, 1, (
        [("A", [1], [])] + [("B", [], [1]) for _ in range(499)]
    )))
    suite.add("04_structured", "star_one_b_499_a", format_case(1, 1, (
        [("B", [1], [])] + [("A", [], [1]) for _ in range(499)]
    )))
    suite.add("04_structured", "unbalanced_100_400", format_case(100, 100, (
        [("A", [i + 1], [i + 1]) for i in range(100)] +
        [("B", [(i % 100) + 1], [((i + 7) % 100) + 1]) for i in range(400)]
    )))
    suite.add("04_structured", "reverse_sorted_ids", format_case(100, 100, (
        [("A", list(range(100, 50, -1)), list(range(50, 0, -1))) for _ in range(50)] +
        [("B", list(range(100, 50, -1)), list(range(50, 0, -1))) for _ in range(50)]
    )))
    suite.add("04_structured", "alternating_disjoint_sets", format_case(500, 500, [
        ("A", [i + 1], [i + 1]) if i % 2 == 0 else ("B", [i + 1], [i + 1]) for i in range(500)
    ]))
    suite.add("04_structured", "duplicate_heavy_lists", format_case(10, 10, (
        [("A", [1] * 25 + [2] * 25, [3] * 50) for _ in range(100)] +
        [("B", [3] * 50, [2] * 25 + [4] * 25) for _ in range(100)]
    )))

    suite.add("05_adversarial", "dense_k250_50_both", format_case(50, 50, (
        [("A", list(range(1, 51)), list(range(1, 51))) for _ in range(250)] +
        [("B", list(range(1, 51)), list(range(1, 51))) for _ in range(250)]
    )))
    suite.add("05_adversarial", "ladder_250_pairs", build_ladder_case(250))
    suite.add("05_adversarial", "all_50_distinct_per_a", format_case(12500, 12500, (
        [("A", list(range(i * 50 + 1, i * 50 + 51)), list(range(i * 50 + 1, i * 50 + 51))) for i in range(250)] +
        [("B", list(range(i * 50 + 1, i * 50 + 51)), list(range(i * 50 + 1, i * 50 + 51))) for i in range(250)]
    )))
    suite.add("05_adversarial", "mp_only_cross_mesh", format_case(1, 500, (
        [("A", [], list(range(1, 51))) for _ in range(250)] +
        [("B", list(range(26, 76)), []) for _ in range(250)]
    )))
    suite.add("05_adversarial", "disjoint_500_groups_interleaved", format_case(1000, 1000, [
        ("A", [i + 1], [i + 501]) if i % 2 == 0 else ("B", [i + 1], [i + 501]) for i in range(500)
    ]))
    skew_rng = random.Random(9001)
    skew_rows = []
    for i in range(250):
        orgs = [i + 1]
        for _ in range(6):
            orgs.append(skew_rng.randint(max(1, i - 10), min(250, i + 10)))
        skew_rows.append(("A", orgs, []))
    for i in range(250):
        orgs = [i + 1]
        if i % 5 != 0:
            orgs.append(min(250, i + 2))
        skew_rows.append(("B", [], orgs))
    suite.add("05_adversarial", "clustered_augmenting_web", format_case(250, 1, skew_rows))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for idx, mask in enumerate(range(8)):
            rows = []
            for bit in range(3):
                if (mask >> bit) & 1:
                    rows.append(("A", [1], []))
                else:
                    rows.append(("B", [], [1]))
            items.append((f"split3_{idx}", format_case(1, 1, rows)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_500x100_1e6", max_input_sample)
    suite.add("08_max_input", "max_distinct_6digit", format_case(
        1000000, 1000000,
        [("A" if i % 2 == 0 else "B",
          list(range(999951, 1000001)),
          list(range(999951, 1000001))) for i in range(500)],
    ))

    suite.add("09_max_output", "answer_500_max_ids", format_case(
        1000000, 1000000,
        [("A", [1000000 - i], [i + 1]) for i in range(250)] +
        [("B", [1000000 - i], [i + 1]) for i in range(250)],
    ))

    suite.add("10_format", "extra_spaces", "5   5\n\n  3 \nA   1   -1   5   3   -1  \n\nB  2 3 -1   2 5  -1\nB   -1   -1  \n")
    suite.add("10_format", "leading_blank_lines", "\n\n5 5\n3\nA 1 -1 5 3 -1\nB 2 3 -1 2 5 -1\nB -1 -1\n\n")
    suite.add("10_format", "wide_spacing_max_ids", "1000000   1000000\n2\n  A   1   500000   1000000   -1   1000000   -1  \n  B   1000000   -1   1   -1  \n")

    suite.add("11_state", "identical_civilians_multiplicity", format_case(5, 5, (
        [("A", [1, 2], [3, 4])] * 10 + [("B", [3], [5])] * 5
    )))
    suite.add("11_state", "interleaved_identical_blocks", format_case(10, 10, (
        [("A", [1], [2]), ("B", [2], [3]), ("A", [1], [2]), ("B", [2], [3])] * 25
    )))

    suite.add("12_numeric", "extreme_ids_7digit", format_case(1000000, 1000000, [
        ("A", [1, 999999, 1000000], [1, 999998, 1000000]),
        ("B", [999998], [999997]),
        ("B", [1000000], [999999]),
        ("B", [1], [1000000]),
    ]))
    suite.add("12_numeric", "single_digit_and_million", format_case(1000000, 1000000, [
        ("A", [1000000], []),
        ("A", [], [1000000]),
        ("B", [1000000], []),
        ("B", [], [1000000]),
    ]))
    suite.add("12_numeric", "sentinel_minus_one_runs", format_case(3, 3, [
        ("A", [], []),
        ("B", [], []),
        ("A", [1], []),
        ("B", [], [2]),
        ("A", [], [3]),
        ("B", [3], []),
    ]))

    long_rng = random.Random(20261222)
    long_rows = []
    for _ in range(250):
        long_rows.append(("A", [long_rng.randint(1, 500) for _ in range(50)],
                          [long_rng.randint(1, 500) for _ in range(50)]))
    for _ in range(250):
        long_rows.append(("B", [long_rng.randint(1, 500) for _ in range(50)],
                          [long_rng.randint(1, 500) for _ in range(50)]))
    suite.add("13_long_run", "dense_500_random_50_50", format_case(500, 500, long_rows))
    suite.add("13_long_run", "max_distinct_slots_500", format_case(12500, 12500, [
        ("A", list(range(i * 50 + 1, i * 50 + 51)), list(range(i * 50 + 1, i * 50 + 51)))
        for i in range(250)
    ] + [
        ("B", list(range(i * 50 + 1, i * 50 + 51)), list(range((i + 1) % 250 * 50 + 1, (i + 1) % 250 * 50 + 51)))
        for i in range(250)
    ]))
    long_ladder = []
    for i in range(250):
        orgs = [((i + k) % 250) + 1 for k in range(50)]
        mps = [((i + 2 * k) % 250) + 1 for k in range(50)]
        long_ladder.append(("A", orgs, mps))
    for i in range(250):
        mps = [((i + 3 * k) % 250) + 1 for k in range(50)]
        orgs = [((i + k) % 250) + 1 for k in range(50)]
        long_ladder.append(("B", mps, orgs))
    suite.add("13_long_run", "cyclic_500_50_50", format_case(250, 250, long_ladder))

    ext_rows = []
    for i in range(250):
        ext_rows.append(("A", [1000000 - ((i * 7 + k * 13) % 1000) for k in range(50)],
                         [1000000 - ((i * 11 + k * 17) % 1000) for k in range(50)]))
    for i in range(250):
        ext_rows.append(("B", [1000000 - ((i * 5 + k * 19) % 1000) for k in range(50)],
                         [1000000 - ((i * 3 + k * 23) % 1000) for k in range(50)]))
    suite.add("14_extreme", "combined_max_all_dims", format_case(1000000, 1000000, ext_rows))
    suite.add("14_extreme", "combined_max_full_clique", format_case(1000000, 1000000, (
        [("A", list(range(999951, 1000001)), list(range(999951, 1000001))) for _ in range(250)] +
        [("B", list(range(999951, 1000001)), list(range(999951, 1000001))) for _ in range(250)]
    )))

    no_nl = "5 5\n3\nA 1 -1 5 3 -1\nB 2 3 -1 2 5 -1\nB -1 -1"
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected=oracle_solve(no_nl), raw=True)
    crlf = "5 5\r\n3\r\nA 1 -1 5 3 -1\r\nB 2 3 -1 2 5 -1\r\nB -1 -1\r\n"
    suite.add("15_envelope", "crlf_lines", crlf, expected=oracle_solve(crlf), raw=True)
    tabs = "5\t5\n3\nA\t1\t-1\t5\t3\t-1\nB\t2\t3\t-1\t2\t5\t-1\nB\t-1\t-1\n"
    suite.add("15_envelope", "tab_separated", tabs, expected=oracle_solve(tabs), raw=True)
    leading_zeros = "000005 000005\n003\nA 0001 -1 005 03 -1\nB 02 03 -1 02 05 -1\nB -1 -1\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros, expected=oracle_solve(leading_zeros), raw=True)
    mixed_ws = "  5\t5  \r\n\r\n 3 \t\n A 1\t-1 5   3 -1 \r\nB 2 3 -1 2 5 -1\t \nB -1 -1"
    suite.add("15_envelope", "mixed_ws_no_eof_nl", mixed_ws, expected=oracle_solve(mixed_ws), raw=True)

    suite.add("16_recursion", "path_500_org", build_ladder_case(250).replace("250 1\n500\n", "250 2\n500\n"))
    suite.add("16_recursion", "path_500_mp", build_path_case(250))

    suite.add("17_memory", "max_25k_org_25k_mp_a", format_case(25000, 25000, [
        ("A", list(range(i * 50 + 1, i * 50 + 51)), list(range(i * 50 + 1, i * 50 + 51)))
        for i in range(500)
    ]))
    suite.add("17_memory", "sparse_high_ids_1e6", format_case(1000000, 1000000, (
        [("A", [1 + i * 3999 + k * 79 for k in range(50)],
          [1 + i * 3999 + k * 79 for k in range(50)]) for i in range(250)] +
        [("B", [1 + i * 3999 + k * 79 for k in range(50)],
          [1 + i * 3999 + k * 79 for k in range(50)]) for i in range(250)]
    )))

    suite.skip(
        "18_precision",
        "WPC5G uses only exact integer member IDs and civilian counts with no floating point values or rounding in the statement.",
    )

    suite.add("19_collision", "power_of_two_stride_ids", format_case(1000000, 1000000, (
        [("A", [1 + ((i * 256) % 900000)], [1 + ((i * 1024) % 900000)]) for i in range(250)] +
        [("B", [1 + ((i * 1024) % 900000)], [1 + ((i * 256) % 900000)]) for i in range(250)]
    )))
    suite.add("19_collision", "prime_stride_ids", format_case(1000000, 1000000, (
        [("A", [1 + ((i * 10007 + k * 65521) % 1000000) for k in range(20)],
          [1 + ((i * 10009 + k * 32749) % 1000000) for k in range(20)]) for i in range(250)] +
        [("B", [1 + ((i * 10009 + k * 32749) % 1000000) for k in range(20)],
          [1 + ((i * 10007 + k * 65521) % 1000000) for k in range(20)]) for i in range(250)]
    )))

    trap_max_group = format_case(10, 10, [
        ("A", [1], []), ("A", [2], []), ("A", [3], []), ("A", [4], []),
        ("B", [], [1]), ("B", [], [2]), ("B", [], [1, 2]),
    ])
    opt_mg = int(oracle_solve(trap_max_group).strip())
    assert greedy_max_group(trap_max_group) < opt_mg
    suite.add("20_heuristic_trap", "beat_max_group", trap_max_group)

    trap_min_deg = format_case(3, 1, [
        ("A", [1], []),
        ("A", [2], []),
        ("A", [3], []),
        ("B", [], [2, 3]),
        ("B", [], [2, 3]),
        ("B", [], [1, 2]),
        ("B", [], [1, 2, 3]),
    ])
    opt_md = int(oracle_solve(trap_min_deg).strip())
    assert greedy_min_degree(trap_min_deg) == 3 and opt_md == 4
    suite.add("20_heuristic_trap", "beat_min_degree", trap_min_deg)

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
