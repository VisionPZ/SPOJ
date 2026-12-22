#!/usr/bin/env python3
from collections import deque
import math
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 1e30
TOL = 1e-12
PERIOD = 60

SAMPLE_INPUT = """3
Hamburg Bremen
3
Hamburg Bremen 15 68 10 5
Hamburg Bremen 46 55 50 60
Bremen Frankfurt 14 226 10 120
Amsterdam Rotterdam
1
Amsterdam Utrecht 10 22 5 10
BremenVegesack Utrecht
9
BremenVegesack BremenHbf 15 10 0 1
BremenVegesack BremenHbf 45 10 0 1
BremenVegesack Leer 23 140 10 15
BremenHbf Osnabruck 44 51 60 70
Osnabruck Amersfoort 55 147 38 40
Amersfoort Utrecht 24 15 30 15
Amersfoort Utrecht 54 15 10 35
Leer Groningen 45 140 5 10
Groningen Amersfoort 46 96 10 20
"""

SAMPLE_OUTPUT = """68.3
IMPOSSIBLE
305.053285714
"""


def format_float(val):
    if val < 0.0:
        val = 0.0
    scale = 1000000000
    int_part = int(val)
    frac = int((val - int_part) * scale + 0.5)
    if frac >= scale:
        frac -= scale
        int_part += 1
    if frac == 0:
        return str(int_part)
    s = f"{frac:09d}".rstrip("0")
    return f"{int_part}.{s}"


def solve_single(origin, dest, edges):
    if origin == dest:
        return "0"
    city_ids = {origin: 0, dest: 1}

    def cid(name):
        if name not in city_ids:
            city_ids[name] = len(city_ids)
        return city_ids[name]

    parsed = []
    for u_s, v_s, m, t, p, d in edges:
        u = cid(u_s)
        v = cid(v_s)
        assert u != v
        assert 0 <= m <= 59
        assert 1 <= t <= 300
        assert 0 <= p <= 100
        assert 1 <= d <= 120
        pd = p * 0.01
        base = t + pd * (d + 1) * 0.5
        parsed.append((u, v, m, t, p, d, base, 1.0 - pd, pd / d))

    n_cities = len(city_ids)
    rev_adj = [[] for _ in range(n_cities)]
    for e in parsed:
        rev_adj[e[1]].append(e)

    upper = [INF] * n_cities
    upper[1] = 0.0
    q = deque([1])
    inq = [False] * n_cities
    inq[1] = True
    while q:
        v = q.popleft()
        inq[v] = False
        dv = upper[v]
        for e in rev_adj[v]:
            u = e[0]
            cand = dv + 59.0 + e[6]
            if cand < upper[u]:
                upper[u] = cand
                if not inq[u]:
                    inq[u] = True
                    q.append(u)

    if upper[0] >= INF * 0.5:
        return "IMPOSSIBLE"

    out_adj = [[] for _ in range(n_cities)]
    in_cities = [[] for _ in range(n_cities)]
    in_seen = [set() for _ in range(n_cities)]
    for e in parsed:
        u, v = e[0], e[1]
        if u != 1 and upper[u] < INF * 0.5 and upper[v] < INF * 0.5:
            out_adj[u].append(e)
            if u not in in_seen[v]:
                in_seen[v].add(u)
                in_cities[v].append(u)

    dp = [[0.0] * PERIOD for _ in range(n_cities)]
    active = []
    for u in range(n_cities):
        if u != 1 and upper[u] < INF * 0.5:
            val = upper[u]
            dp[u] = [val] * PERIOD
            active.append(u)
    active.sort(key=lambda u: upper[u])

    in_q = [False] * n_cities
    work = deque()
    for u in active:
        work.append(u)
        in_q[u] = True

    while work:
        u = work.popleft()
        in_q[u] = False
        row = dp[u]
        cand_row = row[:]
        for e in out_adj[u]:
            v = e[1]
            m = e[2]
            t = e[3]
            p = e[4]
            d = e[5]
            base = e[6]
            pot = e[7]
            ppd = e[8]
            vrow = dp[v]
            arr = (m + t) % PERIOD
            exp = base
            if p < 100:
                exp += pot * vrow[arr]
            if p > 0:
                s = 0.0
                for k in range(1, d + 1):
                    idx = arr + k
                    if idx >= PERIOD:
                        idx %= PERIOD
                    s += vrow[idx]
                exp += ppd * s
            if exp < cand_row[m]:
                cand_row[m] = exp
        for _ in range(2):
            for m in range(PERIOD - 1, -1, -1):
                nxt = m + 1 if m + 1 < PERIOD else 0
                w = cand_row[nxt] + 1.0
                if w < cand_row[m]:
                    cand_row[m] = w
        improved = False
        for m in range(PERIOD):
            old = row[m]
            new = cand_row[m]
            if new < old:
                if old - new > TOL * (1.0 + old):
                    improved = True
                row[m] = new
        if improved:
            for prev_u in in_cities[u]:
                if not in_q[prev_u]:
                    in_q[prev_u] = True
                    work.append(prev_u)

    return format_float(min(dp[0]))


def oracle(text):
    tokens = text.split()
    pos = 0
    t_cases = int(tokens[pos])
    pos += 1
    assert 1 <= t_cases <= 100
    answers = []
    for _ in range(t_cases):
        origin = tokens[pos]
        dest = tokens[pos + 1]
        pos += 2
        assert origin != dest
        assert 1 <= len(origin) <= 20 and origin.isalpha() and origin.isascii()
        assert 1 <= len(dest) <= 20 and dest.isalpha() and dest.isascii()
        n = int(tokens[pos])
        pos += 1
        assert 1 <= n <= 1000
        edges = []
        for _ in range(n):
            u = tokens[pos]
            v = tokens[pos + 1]
            m = int(tokens[pos + 2])
            t = int(tokens[pos + 3])
            p = int(tokens[pos + 4])
            d = int(tokens[pos + 5])
            pos += 6
            assert u != v
            assert 1 <= len(u) <= 20 and u.isalpha() and u.isascii()
            assert 1 <= len(v) <= 20 and v.isalpha() and v.isascii()
            edges.append((u, v, m, t, p, d))
        answers.append(solve_single(origin, dest, edges))
    assert pos == len(tokens)
    return "\n".join(answers) + "\n"


def format_case(origin, dest, edges):
    lines = [f"{origin} {dest}", str(len(edges))]
    for u, v, m, t, p, d in edges:
        lines.append(f"{u} {v} {m} {t} {p} {d}")
    return "\n".join(lines)


def format_cases(cases):
    return str(len(cases)) + "\n" + "\n".join(
        format_case(o, d, e) for o, d, e in cases
    ) + "\n"


def alpha_name(idx, width=0):
    if width > 0:
        chars = []
        x = idx
        for _ in range(width):
            chars.append(string.ascii_letters[x % 52])
            x //= 52
        return "".join(reversed(chars))
    chars = []
    x = idx + 1
    while x > 0:
        x -= 1
        chars.append(string.ascii_letters[x % 52])
        x //= 52
    return "".join(reversed(chars))


def make_random_case(rng, n_cities, n_edges, p_lo=0, p_hi=100, d_lo=1, d_hi=120,
                     t_lo=1, t_hi=300, connected=True):
    names = [alpha_name(i + 1) for i in range(n_cities)]
    origin = names[0]
    dest = names[n_cities - 1]
    edges = []
    if connected:
        for i in range(n_cities - 1):
            edges.append((
                names[i], names[i + 1],
                rng.randint(0, 59),
                rng.randint(t_lo, t_hi),
                rng.randint(p_lo, p_hi),
                rng.randint(d_lo, d_hi),
            ))
    while len(edges) < n_edges:
        u = rng.randrange(n_cities)
        v = rng.randrange(n_cities - 1)
        if v >= u:
            v += 1
        edges.append((
            names[u], names[v],
            rng.randint(0, 59),
            rng.randint(t_lo, t_hi),
            rng.randint(p_lo, p_hi),
            rng.randint(d_lo, d_hi),
        ))
    rng.shuffle(edges)
    return (origin, dest, edges)


def make_max_input_case(idx):
    rng = random.Random(80000 + idx)
    n_edges = 1000
    n_cities = 1001
    names = [alpha_name(idx * 1001 + i, 20) for i in range(n_cities)]
    edges = []
    for i in range(n_edges):
        edges.append((
            names[i], names[i + 1],
            rng.randint(0, 59),
            rng.randint(1, 300),
            rng.randint(0, 100),
            rng.randint(1, 120),
        ))
    return (names[0], names[n_cities - 1], edges)


def make_long_output_case(idx):
    rng = random.Random(90000 + idx)
    n_cities = 40
    names = [alpha_name(i, 20) for i in range(n_cities)]
    edges = []
    for i in range(n_cities - 1):
        edges.append((
            names[i], names[i + 1],
            rng.randint(0, 59),
            rng.randint(250, 300),
            rng.randint(1, 99),
            rng.choice([7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 97, 119]),
        ))
    return (names[0], names[n_cities - 1], edges)


def make_long_run_case(idx):
    rng = random.Random(130000 + idx)
    n_cities = 500
    names = [alpha_name(i, 10) for i in range(n_cities)]
    edges = []
    for i in range(n_cities - 1):
        edges.append((
            names[i], names[i + 1],
            rng.randint(0, 59),
            rng.randint(1, 300),
            rng.randint(0, 100),
            rng.randint(1, 120),
        ))
    for i in range(501):
        u = rng.randrange(n_cities)
        v = rng.randrange(n_cities - 1)
        if v >= u:
            v += 1
        edges.append((
            names[u], names[v],
            rng.randint(0, 59),
            rng.randint(1, 300),
            rng.randint(0, 100),
            rng.randint(1, 120),
        ))
    return (names[0], names[n_cities - 1], edges)


def make_extreme_case(idx):
    rng = random.Random(140000 + idx)
    n_cities = 1001
    names = [alpha_name(i, 20) for i in range(n_cities)]
    edges = []
    for i in range(1000):
        edges.append((
            names[i], names[i + 1],
            (i * 17 + idx) % 60,
            300,
            100 if (i % 2 == 0) else 99,
            120,
        ))
    return (names[0], names[n_cities - 1], edges)


def make_two_city_cycle_case(p_val, d_val, t_fwd, t_back, t_exit):
    return (
        "Alpha",
        "Gamma",
        [
            ("Alpha", "Beta", 0, t_fwd, p_val, d_val),
            ("Beta", "Gamma", (t_fwd) % 60, t_exit, 0, 1),
            ("Beta", "Alpha", (t_fwd + 1) % 60, t_back, 0, 1),
        ],
    )


def build_suite():
    sample_check = oracle(SAMPLE_INPUT)
    assert sample_check == SAMPLE_OUTPUT, (sample_check, SAMPLE_OUTPUT)

    max_in_cases = [make_max_input_case(i) for i in range(100)]
    max_in_text = format_cases(max_in_cases)
    max_out_cases = [make_long_output_case(i) for i in range(100)]
    max_out_text = format_cases(max_out_cases)

    target_in = len(max_in_text.encode("utf-8"))
    target_out = 100 * 17

    suite = Suite(
        "NWERC11J",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=target_in,
        max_output_bytes=target_out,
    )

    suite.add("01_sample", "statement", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    suite.add("02_tiny", "single_edge", format_cases([
        ("A", "B", [("A", "B", 0, 1, 0, 1)]),
    ]))
    suite.add("02_tiny", "single_unreachable", format_cases([
        ("A", "B", [("C", "D", 0, 1, 0, 1)]),
    ]))
    suite.add("02_tiny", "single_reversed", format_cases([
        ("A", "B", [("B", "A", 0, 1, 0, 1)]),
    ]))
    suite.add("02_tiny", "single_delayed", format_cases([
        ("A", "B", [("A", "B", 59, 1, 100, 1)]),
    ]))

    suite.add("03_boundary", "all_min_and_max", format_cases([
        ("A", "Z", [("A", "Z", 0, 1, 0, 1)]),
        ("A", "Z", [("A", "Z", 59, 300, 100, 120)]),
        ("A", "Z", [("A", "Z", 0, 300, 50, 120)]),
        ("A", "Z", [("A", "Z", 59, 1, 100, 60)]),
        ("A", "Z", [("A", "Z", 30, 1, 100, 59)]),
        ("A", "Z", [("A", "Z", 30, 1, 100, 61)]),
        ("A", "Z", [("A", "Z", 30, 1, 1, 120)]),
        ("A", "Z", [("A", "Z", 30, 1, 99, 120)]),
        ("A", "Z", [("A", "M", 59, 1, 100, 1), ("M", "Z", 0, 1, 0, 1)]),
        ("A", "Z", [("A", "M", 59, 1, 50, 1), ("M", "Z", 0, 1, 0, 1)]),
    ]))

    suite.add("04_structured", "parallel_edges", format_cases([
        ("Start", "Finish", [
            ("Start", "Finish", 10, 20, 0, 1),
            ("Start", "Finish", 10, 15, 50, 20),
            ("Start", "Finish", 10, 10, 100, 5),
            ("Start", "Finish", 10, 30, 0, 1),
            ("Start", "Finish", 40, 14, 10, 3),
        ]),
    ]))
    suite.add("04_structured", "dest_has_outgoing", format_cases([
        ("Start", "Goal", [
            ("Start", "Goal", 5, 10, 100, 120),
            ("Goal", "Start", 0, 1, 0, 1),
            ("Goal", "Mid", 10, 1, 0, 1),
            ("Mid", "Goal", 11, 1, 0, 1),
        ]),
    ]))
    suite.add("04_structured", "dead_end_branch", format_cases([
        ("Orig", "Dest", [
            ("Orig", "Dead", 0, 1, 0, 1),
            ("Dead", "DeadTwo", 1, 1, 0, 1),
            ("DeadTwo", "Dead", 2, 1, 0, 1),
            ("Orig", "Dest", 30, 50, 20, 10),
        ]),
    ]))
    suite.add("04_structured", "dense_hub", format_cases([
        ("HubA", "HubB", [
            ("HubA", "Mid", m, 5 + (m % 7), (m * 3) % 101, 1 + (m % 60))
            for m in range(60)
        ] + [
            ("Mid", "HubB", m, 10 + (m % 5), (m * 5) % 101, 1 + (m % 30))
            for m in range(60)
        ]),
    ]))
    suite.add("04_structured", "all_minutes_same_city", format_cases([
        ("One", "Two", [
            ("One", "Two", m, 1 + (m % 10), (m * 7) % 101, 1 + (m * 2) % 120)
            for m in range(60)
        ]),
    ]))
    suite.add("04_structured", "unreachable_sink_with_cycle", format_cases([
        ("A", "Z", [
            ("A", "B", 0, 1, 0, 1),
            ("B", "C", 1, 1, 0, 1),
            ("C", "A", 2, 1, 0, 1),
            ("Z", "A", 0, 1, 0, 1),
        ]),
    ]))

    suite.add("05_adversarial", "tight_cycle_p96", format_cases([
        make_two_city_cycle_case(96, 1, 1, 1, 1),
        make_two_city_cycle_case(95, 1, 1, 1, 1),
        make_two_city_cycle_case(97, 1, 1, 1, 1),
        make_two_city_cycle_case(90, 1, 1, 1, 1),
        make_two_city_cycle_case(50, 1, 1, 1, 1),
    ]))
    ring_edges = []
    ring_n = 20
    for i in range(ring_n):
        u = alpha_name(i)
        v = alpha_name((i + 1) % ring_n)
        ring_edges.append((u, v, (i * 3) % 60, 1, 96, 1))
        ring_edges.append((v, "Exit", (i * 3 + 1) % 60, 1, 0, 1))
    suite.add("05_adversarial", "ring_with_exits", format_cases([
        (alpha_name(0), "Exit", ring_edges),
    ]))
    multi_cycle_cases = []
    for k in range(5):
        edges = []
        base_n = 12
        for i in range(base_n):
            u = alpha_name(i)
            v = alpha_name((i + 1) % base_n)
            edges.append((u, v, (i * 2) % 60, 1, 96, 1))
            if i % 3 == 0:
                edges.append((u, "Goal", (i * 2 + 1) % 60, 1 + k, 20, 10))
            edges.append((v, u, (i * 2 + 2) % 60, 1, 0, 1))
        multi_cycle_cases.append((alpha_name(0), "Goal", edges))
    suite.add("05_adversarial", "multi_cycle_scc", format_cases(multi_cycle_cases))
    dense_scc = []
    for i in range(15):
        for j in range(15):
            if i != j:
                dense_scc.append((
                    alpha_name(i), alpha_name(j),
                    (i * 7 + j * 3) % 60, 1 + (i + j) % 5, 10 + (i * 11 + j * 5) % 90,
                    1 + (i * 13 + j * 7) % 120,
                ))
    suite.add("05_adversarial", "complete_digraph_15", format_cases([
        (alpha_name(0), alpha_name(14), dense_scc),
    ]))
    suite.add("05_adversarial", "wrap_d120_d119", format_cases([
        ("S", "T", [
            ("S", "M", 55, 5, 100, 120),
            ("S", "M", 55, 5, 100, 119),
            ("S", "M", 55, 5, 99, 120),
            ("M", "T", 0, 1, 0, 1),
            ("M", "S", 1, 1, 0, 1),
            ("M", "S", 2, 1, 0, 1),
        ]),
    ]))
    many_pairs = []
    for idx in range(50):
        a = alpha_name(idx * 2)
        b = alpha_name(idx * 2 + 1)
        many_pairs.append((a, b, 0, 1, 96, 1))
        many_pairs.append((b, a, 2, 1, 0, 1))
        if idx + 1 < 50:
            many_pairs.append((b, alpha_name((idx + 1) * 2), 1, 1, 0, 1))
        else:
            many_pairs.append((b, "Fin", 1, 1, 0, 1))
    suite.add("05_adversarial", "chain_of_50_tight_cycles", format_cases([
        (alpha_name(0), "Fin", many_pairs),
    ]))

    for seed in range(1, 33):
        rng = random.Random(10000 + seed)
        t_cnt = rng.randint(1, 4)
        cases = []
        for _ in range(t_cnt):
            n_c = rng.randint(2, 20)
            n_e = rng.randint(n_c - 1, min(150, n_c * 8))
            conn = rng.random() < 0.85
            if seed % 4 == 0:
                c = make_random_case(rng, n_c, n_e, p_lo=80, p_hi=100, d_lo=1, d_hi=5, t_lo=1, t_hi=5, connected=conn)
            elif seed % 4 == 1:
                c = make_random_case(rng, n_c, n_e, p_lo=0, p_hi=100, d_lo=1, d_hi=120, t_lo=1, t_hi=300, connected=conn)
            elif seed % 4 == 2:
                c = make_random_case(rng, n_c, n_e, p_lo=50, p_hi=100, d_lo=55, d_hi=120, t_lo=1, t_hi=100, connected=conn)
            else:
                c = make_random_case(rng, n_c, n_e, p_lo=0, p_hi=10, d_lo=1, d_hi=120, t_lo=1, t_hi=20, connected=conn)
            cases.append(c)
        suite.add("06_random", f"s{seed:02d}", format_cases(cases), seed=str(seed))

    exh_cases = []
    for p_val in (0, 50, 100):
        for d_val in (1, 2, 59, 60, 61, 120):
            for t_val in (1, 59, 60):
                exh_cases.append(("A", "B", [("A", "B", 0, t_val, p_val, d_val)]))
    suite.add("07_exhaustive", "single_edge_grid", format_cases(exh_cases))
    exh2 = []
    for m2 in range(0, 60, 10):
        for p1 in (0, 50, 100):
            for d1 in (1, 3, 10):
                exh2.append(("A", "C", [
                    ("A", "B", 0, 1, p1, d1),
                    ("B", "C", m2, 1, 0, 1),
                    ("B", "A", (m2 + 1) % 60, 1, 0, 1),
                ]))
    suite.add("07_exhaustive", "two_hop_cycle_grid", format_cases(exh2))

    suite.add("08_max_input", "hundred_max_chains", max_in_text)
    suite.add("09_max_output", "hundred_long_floats", max_out_text)

    suite.add(
        "10_format",
        "extra_spaces_blank_lines",
        "\n\n  2  \n\n  Hamburg   Bremen  \n  2\n  Hamburg  Bremen   15   68  10  5\n\n  Hamburg  Bremen  46  55  50  60 \n\n  One   Two\n  1\n  One  Two   0   1   0   1  \n\n",
        raw=True,
        expected="68.3\n1\n",
    )

    state_cases = []
    for idx in range(50):
        if idx % 3 == 0:
            state_cases.append(("X", "Y", [("X", "Z", 0, 1, 0, 1)]))
        elif idx % 3 == 1:
            state_cases.append(("X", "Y", [
                ("X", "Y", idx % 60, 1 + idx, idx % 101, 1 + (idx * 3) % 120),
            ]))
        else:
            state_cases.append(("X", "Y", [
                ("X", "M", 0, 1, 96, 1),
                ("M", "Y", 1, 1 + idx, 0, 1),
                ("M", "X", 2, 1, 0, 1),
            ]))
    suite.add("11_state", "mixed_fifty_cases", format_cases(state_cases))

    chain_max = []
    for i in range(1000):
        chain_max.append((
            alpha_name(i), alpha_name(i + 1),
            (i * 59) % 60, 300, 100, 120,
        ))
    suite.add("12_numeric", "max_expected_chain", format_cases([
        (alpha_name(0), alpha_name(1000), chain_max),
    ]))
    suite.add("12_numeric", "min_and_max_mixed", format_cases([
        ("A", "B", [("A", "B", 0, 1, 0, 1)]),
        (alpha_name(0), alpha_name(500), [
            (alpha_name(i), alpha_name(i + 1), 0, 300, 100, 120)
            for i in range(500)
        ]),
    ]))

    suite.add("13_long_run", "hundred_500_city_graphs", format_cases(
        [make_long_run_case(i) for i in range(100)]
    ))
    suite.add("14_extreme", "hundred_extreme_max", format_cases(
        [make_extreme_case(i) for i in range(100)]
    ))

    env_text = (
        "3\r\n"
        "Alpha\tBeta\r\n"
        "0002\r\n"
        "Alpha   Beta   00   001   010   005   \r\n"
        "Alpha\tBeta\t030\t002\t000\t001\r\n"
        "\r\n"
        "Gamma Delta\r\n"
        "1\r\n"
        "Gamma Epsilon 10 20 30 40\r\n"
        "Src Dst\r\n"
        "2\r\n"
        "Src Mid 059 001 096 001\r\n"
        "Mid Dst 000 001 000 001"
    )
    env_expected = oracle(env_text)
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, raw=True,
              expected=env_expected)

    deep_edges = [
        (alpha_name(i), alpha_name(i + 1), (i * 13) % 60, 1 + (i % 300), i % 101, 1 + (i % 120))
        for i in range(1000)
    ]
    suite.add("16_recursion", "chain_1000_edges", format_cases([
        (alpha_name(0), alpha_name(1000), deep_edges),
    ]))

    mem_edges = []
    for i in range(1000):
        mem_edges.append((
            alpha_name(i * 2, 20),
            alpha_name(i * 2 + 1, 20),
            i % 60, 1 + (i % 300), i % 101, 1 + (i % 120),
        ))
    suite.add("17_memory", "max_2002_distinct_cities", format_cases([
        (alpha_name(2000, 20), alpha_name(2001, 20), mem_edges),
    ]))

    prec_cases = [
        ("A", "B", [("A", "B", 0, 1, 1, 3)]),
        ("A", "B", [("A", "B", 0, 1, 1, 7)]),
        ("A", "B", [("A", "B", 0, 1, 1, 11)]),
        ("A", "B", [("A", "B", 0, 1, 1, 13)]),
        ("A", "B", [("A", "B", 0, 1, 1, 17)]),
        ("A", "B", [("A", "B", 0, 1, 1, 97)]),
        ("A", "B", [("A", "B", 0, 1, 1, 119)]),
        ("A", "B", [("A", "B", 0, 1, 99, 119)]),
        ("A", "B", [("A", "B", 0, 68, 10, 5)]),
        ("A", "B", [("A", "B", 0, 10, 33, 99)]),
        ("A", "B", [("A", "B", 0, 1, 5, 10)]),
        ("A", "C", [
            ("A", "B", 0, 1, 73, 119),
            ("B", "C", 0, 1, 41, 97),
            ("B", "A", 1, 1, 19, 53),
        ]),
    ]
    suite.add("18_precision", "prime_denominators", format_cases(prec_cases))

    prefix_a = "A" * 19
    prefix_z = "z" * 19
    coll_names = [prefix_a + ch for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    coll_names += [prefix_z + ch for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    coll_edges = [
        (coll_names[i], coll_names[i + 1], i % 60, 1 + i, (i * 7) % 101, 1 + (i % 60))
        for i in range(len(coll_names) - 1)
    ]
    suite.add("19_collision", "same_prefix_20_chars", format_cases([
        (coll_names[0], coll_names[-1], coll_edges),
    ]))

    suite.add("20_heuristic_trap", "cycle_beats_waiting", format_cases([
        ("Home", "Work", [
            ("Home", "Hub", 0, 1, 96, 1),
            ("Hub", "Work", 1, 1, 0, 1),
            ("Hub", "Home", 2, 1, 0, 1),
        ]),
        ("Home", "Work", [
            ("Home", "Fast", 0, 10, 90, 100),
            ("Fast", "Work", 10, 10, 0, 1),
            ("Home", "Slow", 0, 40, 0, 1),
            ("Slow", "Work", 40, 10, 0, 1),
        ]),
        ("Home", "Work", [
            ("Home", "Station", 0, 10, 50, 1),
            ("Station", "Work", 10, 10, 0, 1),
            ("Station", "Alt", 11, 1, 0, 1),
            ("Alt", "Work", 12, 15, 0, 1),
        ]),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
