#!/usr/bin/env python3
from collections import deque
from itertools import product
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_MN = 50
MAX_INPUT_BYTES = 4 + MAX_T * (len("50 50\n") + MAX_MN * (MAX_MN + 1))
MAX_OUTPUT_BYTES = sum(len(f"Case {i}: 100\n") for i in range(1, MAX_T + 1))

ORACLE_CACHE = {}


def parse_input(text):
    tokens = text.split()
    if not tokens:
        raise ValueError("empty input")
    t = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(t):
        m = int(tokens[pos])
        n = int(tokens[pos + 1])
        pos += 2
        if not (1 <= m <= MAX_MN and 1 <= n <= MAX_MN):
            raise ValueError(f"dimensions out of range: {m} {n}")
        rows = []
        raw_chars = []
        while len(raw_chars) < m * n:
            raw_chars.extend(tokens[pos])
            pos += 1
        if len(raw_chars) != m * n:
            raise ValueError("row length mismatch")
        for r in range(m):
            row = raw_chars[r * n:(r + 1) * n]
            for ch in row:
                if ch not in ("0", "1"):
                    raise ValueError(f"bad char {ch!r}")
            rows.append("".join(row))
        cases.append((m, n, rows))
    if pos != len(tokens):
        raise ValueError(f"trailing tokens at {pos}/{len(tokens)}")
    return cases


def brute_biclique(m, n, rows):
    if m > n:
        trans = ["".join(rows[r][c] for r in range(m)) for c in range(n)]
        m, n, rows = n, m, trans
    row_masks = [int(r[::-1], 2) for r in rows]
    full_n = (1 << n) - 1
    best = 0
    for subset in range(1, 1 << m):
        common = full_n
        a_size = 0
        tmp = subset
        while tmp:
            lsb = tmp & -tmp
            idx = lsb.bit_length() - 1
            common &= row_masks[idx]
            a_size += 1
            tmp ^= lsb
            if not common:
                break
        if common:
            cand = a_size + common.bit_count()
            if cand > best:
                best = cand
    return best


def hopcroft_karp(u_list, comp_adj, v_allowed, match_u, match_v, target=None):
    matched = sum(1 for u in u_list if match_u[u] != -1)
    if target is not None and matched >= target:
        return matched
    while True:
        dist = {}
        q = deque()
        for u in u_list:
            if match_u[u] == -1:
                dist[u] = 0
                q.append(u)
        found = False
        while q:
            u = q.popleft()
            du = dist[u]
            for v in comp_adj[u]:
                if not v_allowed[v]:
                    continue
                mu = match_v[v]
                if mu == -1:
                    found = True
                elif mu not in dist:
                    dist[mu] = du + 1
                    q.append(mu)
        if not found:
            break

        def dfs(u):
            du = dist[u]
            for v in comp_adj[u]:
                if not v_allowed[v]:
                    continue
                mu = match_v[v]
                if mu == -1 or (dist.get(mu) == du + 1 and dfs(mu)):
                    match_u[u] = v
                    match_v[v] = u
                    return True
            dist[u] = -1
            return False

        progress = False
        for u in u_list:
            if match_u[u] == -1:
                if dfs(u):
                    matched += 1
                    progress = True
                    if target is not None and matched >= target:
                        return matched
        if not progress:
            break
    return matched


def exact_biclique_hk(m, n, rows):
    key = (m, n, tuple(rows))
    if key in ORACLE_CACHE:
        return ORACLE_CACHE[key]
    if m > n:
        rows = ["".join(rows[r][c] for r in range(m)) for c in range(n)]
        m, n = n, m
    row_adj = [int(r[::-1], 2) for r in rows]
    col_adj = [0] * n
    comp_u = [[] for _ in range(m)]
    comp_v = [[] for _ in range(n)]
    has_edge = False
    best = 0
    for r in range(m):
        rb = 1 << r
        rm = row_adj[r]
        if rm:
            has_edge = True
            best = max(best, rm.bit_count() + 1)
        for c in range(n):
            if (rm >> c) & 1:
                col_adj[c] |= rb
            else:
                comp_u[r].append(c)
                comp_v[c].append(r)
    if not has_edge:
        ORACLE_CACHE[key] = 0
        return 0
    for c in range(n):
        if col_adj[c]:
            best = max(best, col_adj[c].bit_count() + 1)

    all_u = list(range(m))
    v_all = [True] * n
    g_mu = [-1] * m
    g_mv = [-1] * n
    g_matched = hopcroft_karp(all_u, comp_u, v_all, g_mu, g_mv)
    if g_matched < m:
        ans = m + n - g_matched
        if m <= 10:
            assert ans == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
        ORACLE_CACHE[key] = ans
        return ans

    if m < n:
        vis_u = [False] * m
        vis_v = [False] * n
        q = deque()
        for c in range(n):
            if g_mv[c] == -1:
                vis_v[c] = True
                q.append(c)
        while q:
            v = q.popleft()
            for u in comp_v[v]:
                if not vis_u[u]:
                    vis_u[u] = True
                    nv = g_mu[u]
                    if nv != -1 and not vis_v[nv]:
                        vis_v[nv] = True
                        q.append(nv)
        if not all(vis_u):
            ans = n
            if m <= 10:
                assert ans == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
            ORACLE_CACHE[key] = ans
            return ans
    else:
        def can_reach(start, fwd):
            seen = {start}
            q = deque([start])
            while q:
                x = q.popleft()
                if fwd:
                    for v in comp_u[x]:
                        w = g_mv[v]
                        if w not in seen:
                            seen.add(w)
                            q.append(w)
                else:
                    v = g_mu[x]
                    for u in comp_v[v]:
                        if u not in seen:
                            seen.add(u)
                            q.append(u)
            return len(seen) == m

        if not (can_reach(0, True) and can_reach(0, False)):
            ans = n
            if m <= 10:
                assert ans == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
            ORACLE_CACHE[key] = ans
            return ans

    global_ub = n - 1
    if best >= global_ub:
        if m <= 10:
            assert best == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
        ORACLE_CACHE[key] = best
        return best

    row_degs = [rm.bit_count() for rm in row_adj]
    col_degs = [cm.bit_count() for cm in col_adj]
    row_order = []
    for i in range(m):
        if row_degs[i] == 0:
            continue
        dominated = False
        for j in range(m):
            if j != i and (row_adj[i] & row_adj[j]) == row_adj[i]:
                if row_adj[i] != row_adj[j] or j < i:
                    dominated = True
                    break
        if not dominated:
            row_order.append(i)
    col_order = []
    for i in range(n):
        if col_degs[i] == 0:
            continue
        dominated = False
        for j in range(n):
            if j != i and (col_adj[i] & col_adj[j]) == col_adj[i]:
                if col_adj[i] != col_adj[j] or j < i:
                    dominated = True
                    break
        if not dominated:
            col_order.append(i)
    row_order.sort(key=lambda i: -row_degs[i])
    col_order.sort(key=lambda i: -col_degs[i])

    for u in row_order:
        u_deg = row_degs[u]
        u_bit = 1 << u
        u_row = row_adj[u]
        for v in col_order:
            if not ((u_row >> v) & 1):
                continue
            ub = u_deg + col_degs[v]
            if ub <= best:
                break
            u_mask = col_adj[v] ^ u_bit
            v_mask = u_row ^ (1 << v)
            if not u_mask or not v_mask:
                continue
            limit = ub - best
            u_list = []
            tmp = u_mask
            while tmp:
                lsb = tmp & -tmp
                u_list.append(lsb.bit_length() - 1)
                tmp ^= lsb
            v_allowed = [bool((v_mask >> j) & 1) for j in range(n)]
            mu = [-1] * m
            mv = [-1] * n
            for x in u_list:
                y = g_mu[x]
                if v_allowed[y]:
                    mu[x] = y
                    mv[y] = x
            matched = hopcroft_karp(u_list, comp_u, v_allowed, mu, mv, target=limit)
            if matched < limit:
                best = ub - matched
                if best >= global_ub:
                    if m <= 10:
                        assert best == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
                    ORACLE_CACHE[key] = best
                    return best

    if m <= 10:
        assert best == brute_biclique(m, n, rows), f"mismatch {m}x{n}"
    ORACLE_CACHE[key] = best
    return best


def oracle(text):
    cases = parse_input(text)
    out_lines = []
    for idx, (m, n, rows) in enumerate(cases, 1):
        ans = exact_biclique_hk(m, n, rows)
        out_lines.append(f"Case {idx}: {ans}")
    return "\n".join(out_lines) + "\n"


def fmt_cases(cases):
    lines = [str(len(cases))]
    for rows in cases:
        m = len(rows)
        n = len(rows[0])
        lines.append(f"{m} {n}")
        lines.extend(rows)
    return "\n".join(lines) + "\n"


def make_rand_mat(rng, m, n, p):
    return ["".join("1" if rng.random() < p else "0" for _ in range(n)) for _ in range(m)]


def make_reg_comp(n, d, rng):
    adj = [[1] * n for _ in range(n)]
    for _ in range(d):
        perm = list(range(n))
        rng.shuffle(perm)
        for i in range(n):
            adj[i][perm[i]] = 0
    return ["".join(map(str, r)) for r in adj]


def make_circulant(n, k):
    return [
        "".join("0" if (j - i) % n < k else "1" for j in range(n))
        for i in range(n)
    ]


def make_circulant_rand(n, k, rng, extra_zeros=None):
    adj = [list("0" if (j - i) % n < k else "1" for j in range(n)) for i in range(n)]
    cnt = n if extra_zeros is None else extra_zeros
    for _ in range(cnt):
        adj[rng.randrange(n)][rng.randrange(n)] = "0"
    return ["".join(r) for r in adj]


def make_identity(n):
    return ["".join("1" if i == j else "0" for j in range(n)) for i in range(n)]


def make_anti_identity(n):
    return ["".join("1" if i + j == n - 1 else "0" for j in range(n)) for i in range(n)]


def make_block_diag_comp(n, blocks):
    size = n // blocks
    return [
        "".join("0" if (i // size) == (j // size) else "1" for j in range(n))
        for i in range(n)
    ]


def make_checkerboard(m, n, parity=0):
    return [
        "".join("1" if (i + j) % 2 == parity else "0" for j in range(n))
        for i in range(m)
    ]


def make_triangular(n, upper=True):
    return [
        "".join("1" if (i <= j if upper else i >= j) else "0" for j in range(n))
        for i in range(n)
    ]


def make_forward_only_scc_trap(n=50):
    half = n // 2
    adj = [["1"] * n for _ in range(n)]
    for i in range(n):
        adj[i][i] = "0"
    for i in range(half):
        adj[i][(i + 1) % half] = "0"
    for i in range(half, n):
        adj[i][half + (i - half + 1) % (n - half)] = "0"
    for i in range(half):
        for j in range(half, n):
            adj[i][j] = "0"
    return ["".join(r) for r in adj]


def make_m_lt_n_trap(m=49, n=50):
    adj = [["1"] * n for _ in range(m)]
    for i in range(m):
        adj[i][i] = "0"
        adj[i][i + 1] = "0"
    return ["".join(r) for r in adj]


def make_greedy_degree_trap():
    m, n = 12, 18
    adj = [["0"] * n for _ in range(m)]
    for j in range(10):
        adj[0][j] = "1"
    for i in range(1, 7):
        for j in range(10, 18):
            adj[i][j] = "1"
    for i in range(7, m):
        adj[i][i - 7] = "1"
    return ["".join(r) for r in adj]


def make_longest_alt_chain(n=50):
    adj = [["0"] * n for _ in range(n)]
    for i in range(n):
        adj[i][i] = "1"
        if i + 1 < n:
            adj[i][i + 1] = "1"
    return ["".join(r) for r in adj]


def make_all_small(m, n):
    out = []
    for mask in range(1 << (m * n)):
        rows = []
        for r in range(m):
            row = []
            for c in range(n):
                bit = (mask >> (r * n + c)) & 1
                row.append("1" if bit else "0")
            rows.append("".join(row))
        out.append(rows)
    return out


def make_random_block(rng, per_seed):
    t = rng.randint(20, 40)
    cases = []
    for _ in range(t):
        kind = rng.randrange(5)
        if kind == 0:
            m = rng.randint(1, 10)
            n = rng.randint(1, 10)
            p = rng.choice([0.0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.0])
            cases.append(make_rand_mat(rng, m, n, p))
        elif kind == 1:
            m = rng.randint(11, 50)
            n = rng.randint(11, 50)
            p = rng.uniform(0.05, 0.95)
            cases.append(make_rand_mat(rng, m, n, p))
        elif kind == 2:
            m = rng.randint(20, 50)
            n = rng.randint(20, 50)
            d = rng.randint(1, 6)
            base = make_reg_comp(max(m, n), d, rng)
            cases.append([row[:n] for row in base[:m]])
        elif kind == 3:
            n = rng.randint(15, 50)
            k = rng.randint(1, min(10, n))
            cases.append(make_circulant_rand(n, k, rng, extra_zeros=rng.randint(0, n)))
        else:
            m = rng.randint(1, 50)
            n = rng.randint(1, 50)
            if rng.random() < 0.5:
                m, n = n, m
            p = rng.choice([0.02, 0.2, 0.5, 0.8, 0.96])
            cases.append(make_rand_mat(rng, m, n, p))
    return fmt_cases(cases)


def build_suite():
    suite = Suite(
        "SCCHEM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "2\n3 4\n1100\n1110\n0011\n2 2\n10\n00\n"
    suite.sample(sample)

    suite.add("02_tiny", "min_shapes", fmt_cases([
        ["0"],
        ["1"],
        ["00"],
        ["01"],
        ["11"],
        ["0", "0"],
        ["1", "0"],
        ["1", "1"],
        ["00", "00"],
        ["01", "00"],
        ["10", "01"],
        ["11", "10"],
        ["11", "11"],
    ]))

    c_nw = [["0"] * 50 for _ in range(50)]; c_nw[0][0] = "1"
    c_ne = [["0"] * 50 for _ in range(50)]; c_ne[0][49] = "1"
    c_sw = [["0"] * 50 for _ in range(50)]; c_sw[49][0] = "1"
    c_se = [["0"] * 50 for _ in range(50)]; c_se[49][49] = "1"
    suite.add("03_boundary", "extremes", fmt_cases([
        ["0" * 50],
        ["1" * 50],
        ["0"] * 50,
        ["1"] * 50,
        ["0" * 50 for _ in range(50)],
        ["1" * 50 for _ in range(50)],
        ["1" * 50 for _ in range(49)],
        ["1" * 49 for _ in range(50)],
        ["".join(r) for r in c_nw],
        ["".join(r) for r in c_ne],
        ["".join(r) for r in c_sw],
        ["".join(r) for r in c_se],
    ]))

    structured = [
        ("identity", make_identity(50)),
        ("anti_identity", make_anti_identity(50)),
        ("circ_1", make_circulant(50, 1)),
        ("circ_2", make_circulant(50, 2)),
        ("circ_3", make_circulant(50, 3)),
        ("circ_4", make_circulant(50, 4)),
        ("circ_5", make_circulant(50, 5)),
        ("circ_10", make_circulant(50, 10)),
        ("circ_25", make_circulant(50, 25)),
        ("block_2", make_block_diag_comp(50, 2)),
        ("block_5", make_block_diag_comp(50, 5)),
        ("block_25", make_block_diag_comp(50, 25)),
        ("checker_0", make_checkerboard(50, 50, 0)),
        ("checker_1", make_checkerboard(50, 50, 1)),
        ("tri_upper", make_triangular(50, True)),
        ("tri_lower", make_triangular(50, False)),
        ("dup_rows_a", ["111000" for _ in range(5)]),
        ("dup_rows_b", ["000111" for _ in range(5)]),
    ]
    for label, mat in structured:
        suite.add("04_structured", label, fmt_cases([mat]))

    rng_adv = random.Random(999111)
    adv_cases = [
        ("reg_d2", make_reg_comp(50, 2, rng_adv)),
        ("reg_d3", make_reg_comp(50, 3, rng_adv)),
        ("reg_d4", make_reg_comp(50, 4, rng_adv)),
        ("reg_d5", make_reg_comp(50, 5, rng_adv)),
        ("reg_d8", make_reg_comp(50, 8, rng_adv)),
        ("reg_d12", make_reg_comp(50, 12, rng_adv)),
        ("circ_rand_4", make_circulant_rand(50, 4, rng_adv)),
        ("circ_rand_6", make_circulant_rand(50, 6, rng_adv)),
        ("circ_rand_10", make_circulant_rand(50, 10, rng_adv)),
        ("m_lt_n_trap", make_m_lt_n_trap(49, 50)),
        ("m_gt_n_trap", ["".join(r[i] for r in make_m_lt_n_trap(49, 50)) for i in range(50)]),
        ("fwd_only_scc", make_forward_only_scc_trap(50)),
        ("circ_3_49x50", ["".join(r) for r in make_circulant(50, 3)[:49]]),
        ("circ_3_50x49", ["".join(r[:49]) for r in make_circulant(50, 3)]),
        ("rand_50_p50", make_rand_mat(rng_adv, 50, 50, 0.5)),
        ("rand_50_p80", make_rand_mat(rng_adv, 50, 50, 0.8)),
        ("rand_50_p90", make_rand_mat(rng_adv, 50, 50, 0.9)),
        ("rand_49x50_p85", make_rand_mat(rng_adv, 49, 50, 0.85)),
        ("rand_50x49_p85", make_rand_mat(rng_adv, 50, 49, 0.85)),
    ]
    for label, mat in adv_cases:
        suite.add("05_adversarial", label, fmt_cases([mat]))

    suite.random_cases(make_random_block, seeds=32, per_seed=30)

    suite.add("07_exhaustive", "all_2x2", fmt_cases(make_all_small(2, 2)))
    suite.add("07_exhaustive", "all_2x3", fmt_cases(make_all_small(2, 3)))
    suite.add("07_exhaustive", "all_3x2", fmt_cases(make_all_small(3, 2)))

    rng_max = random.Random(20261222)
    max_in_cases = []
    for i in range(MAX_T):
        if i % 5 == 0:
            max_in_cases.append(make_circulant(50, 6))
        elif i % 5 == 1:
            max_in_cases.append(make_reg_comp(50, 5, rng_max))
        elif i % 5 == 2:
            max_in_cases.append(make_rand_mat(rng_max, 50, 50, 0.7))
        elif i % 5 == 3:
            max_in_cases.append(make_rand_mat(rng_max, 50, 50, 0.5))
        else:
            max_in_cases.append(make_rand_mat(rng_max, 50, 50, 0.9))
    suite.add("08_max_input", "t100_50x50", fmt_cases(max_in_cases))

    max_out_cases = [["1" * 50 for _ in range(50)] for _ in range(MAX_T)]
    suite.add("09_max_output", "all_ones_t100", fmt_cases(max_out_cases))

    fmt_text = (
        "\n\n  3  \n\n"
        "  3   4  \n\n"
        "1100\n"
        "1110  \n"
        "0011\n\n"
        "2 2\n"
        "10\n"
        "00\n\n"
        "1 3\n"
        "101\n\n"
    )
    suite.add("10_format", "blank_lines_spaces", fmt_text, raw=True)

    state_cases = []
    pattern = [
        ["1" * 50 for _ in range(50)],
        ["0" * 50 for _ in range(50)],
        ["1"],
        ["0"],
        make_identity(50),
        make_circulant(50, 2),
        make_m_lt_n_trap(49, 50),
        ["".join(r[i] for r in make_m_lt_n_trap(49, 50)) for i in range(50)],
        make_checkerboard(50, 50, 0),
        make_forward_only_scc_trap(50),
    ]
    for i in range(MAX_T):
        state_cases.append(pattern[i % len(pattern)])
    suite.add("11_state", "alternating_100", fmt_cases(state_cases))

    suite.add("12_numeric", "answer_bounds", fmt_cases([
        ["0" * 50 for _ in range(50)],
        ["1"],
        ["1" * 50],
        ["1"] * 50,
        ["1" * 50 for _ in range(49)],
        ["1" * 49 for _ in range(50)],
        ["1" * 50 for _ in range(50)],
    ]))

    rng_long = random.Random(777888)
    long_cases = []
    for i in range(MAX_T):
        if i < 40:
            long_cases.append(make_circulant(50, 10))
        elif i < 70:
            long_cases.append(make_circulant_rand(50, 6, rng_long))
        else:
            long_cases.append(make_reg_comp(50, 5, rng_long))
    suite.add("13_long_run", "circ_and_reg_t100", fmt_cases(long_cases))

    rng_ext = random.Random(314159)
    ext_cases = []
    for i in range(MAX_T):
        r = i % 8
        if r == 0:
            ext_cases.append(["1" * 50 for _ in range(50)])
        elif r == 1:
            ext_cases.append(["0" * 50 for _ in range(50)])
        elif r == 2:
            ext_cases.append(make_circulant(50, 2))
        elif r == 3:
            ext_cases.append(make_circulant(50, 10))
        elif r == 4:
            ext_cases.append(make_reg_comp(50, 4, rng_ext))
        elif r == 5:
            ext_cases.append(make_rand_mat(rng_ext, 50, 50, 0.5))
        elif r == 6:
            ext_cases.append(make_block_diag_comp(50, 2))
        else:
            ext_cases.append(make_forward_only_scc_trap(50))
    suite.add("14_extreme", "combined_maxima", fmt_cases(ext_cases))

    env_text = (
        "002\t  \r\n"
        "003\t04 \r\n"
        "1100  \r\n"
        "1110\t\r\n"
        "0011\r\n"
        "\r\n"
        "02 02\r\n"
        "10 \r\n"
        "00"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text,
              expected="Case 1: 4\nCase 2: 2\n", raw=True)

    suite.add("16_recursion", "long_alt_chain", fmt_cases([
        make_longest_alt_chain(50),
        make_identity(50),
        make_circulant(50, 2),
        make_circulant(50, 49),
    ]))

    suite.add("17_memory", "max_alloc_t100", fmt_cases([
        make_rand_mat(random.Random(5000 + i), 50, 50, 0.5) for i in range(MAX_T)
    ]))

    suite.skip(
        "18_precision",
        "All inputs and answers are exact integers up to 100 with zero floating-point arithmetic, division, or rounding."
    )
    suite.skip(
        "19_collision",
        "No hash tables, maps, or key hashing are used anywhere; graphs are stored in fixed 50-element 64-bit bitmask arrays."
    )

    suite.add("20_heuristic_trap", "greedy_and_scc_traps", fmt_cases([
        make_greedy_degree_trap(),
        make_circulant(50, 2),
        make_m_lt_n_trap(49, 50),
        ["".join(r[i] for r in make_m_lt_n_trap(49, 50)) for i in range(50)],
        make_forward_only_scc_trap(50),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
