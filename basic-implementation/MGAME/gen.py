import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1
4
2 2 3
2 1 3
3 1 2 4
1 3
"""

SAMPLE_STMT_OUTPUT = """case 1 Y
2
3 3 4 3
2 1
1
2 1 4 3
"""

MAX_INPUT_TARGET = 6000000
MAX_OUTPUT_TARGET = 1400000


def parse_input(inp_text):
    tokens = inp_text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        adj = []
        for i in range(n):
            d = int(tokens[pos])
            pos += 1
            nbrs = set()
            for _ in range(d):
                v = int(tokens[pos]) - 1
                pos += 1
                if v < 0 or v >= n or v == i:
                    raise ValueError(f"bad edge {i+1}->{v+1}")
                nbrs.add(v)
            adj.append(nbrs)
        cases.append((n, adj))
    return cases


def verify_certificate(inp_text, out_text):
    try:
        cases = parse_input(inp_text)
    except Exception as exc:
        return False, 0.0, [], f"bad input: {exc}"
    lines = [line.strip() for line in out_text.splitlines() if line.strip() != ""]
    lp = 0
    total_score = 0.0
    details = []
    t = len(cases)
    for ci in range(1, t + 1):
        if lp >= len(lines):
            return False, 0.0, [], f"missing header for case {ci}"
        hdr = lines[lp].split()
        lp += 1
        if len(hdr) != 3 or hdr[0] != "case" or hdr[1] != str(ci) or hdr[2] not in ("Y", "N"):
            return False, 0.0, [], f"case {ci}: invalid header {hdr}"
        if hdr[2] == "N":
            details.append(("N", 0, 0, 0.0))
            continue
        n, adj = cases[ci - 1]
        lens = []
        for s_idx in range(2):
            if lp >= len(lines):
                return False, 0.0, [], f"case {ci} s{s_idx}: missing duration"
            tok = lines[lp].split()
            lp += 1
            if len(tok) != 1:
                return False, 0.0, [], f"case {ci} s{s_idx}: bad duration line"
            try:
                tlen = int(tok[0])
            except ValueError:
                return False, 0.0, [], f"case {ci} s{s_idx}: non-integer duration"
            if tlen < 0 or tlen > n - 1:
                return False, 0.0, [], f"case {ci} s{s_idx}: duration {tlen} out of [0,{n-1}]"
            alive = (1 << n) - 1
            adj_mask = [0] * n
            for u in range(n):
                m = 0
                for v in adj[u]:
                    m |= 1 << v
                adj_mask[u] = m
            for r in range(tlen):
                active = []
                am = alive
                while am:
                    lsb = am & -am
                    u = lsb.bit_length() - 1
                    am ^= lsb
                    if adj_mask[u] & alive:
                        active.append(u)
                if not active:
                    return False, 0.0, [], f"case {ci} s{s_idx} r{r}: ended early"
                if lp >= len(lines):
                    return False, 0.0, [], f"case {ci} s{s_idx} r{r}: missing shot line"
                shot_toks = lines[lp].split()
                lp += 1
                if len(shot_toks) != len(active):
                    return False, 0.0, [], (
                        f"case {ci} s{s_idx} r{r}: {len(shot_toks)} shots vs {len(active)} active"
                    )
                killed = 0
                for u, st in zip(active, shot_toks):
                    try:
                        v = int(st) - 1
                    except ValueError:
                        return False, 0.0, [], f"case {ci} s{s_idx} r{r}: non-integer shot {st}"
                    if v < 0 or v >= n or not ((alive >> v) & 1) or not ((adj_mask[u] >> v) & 1):
                        return False, 0.0, [], f"case {ci} s{s_idx} r{r}: illegal shot {u+1}->{v+1}"
                    killed |= 1 << v
                alive &= ~killed
            rem = alive
            while rem:
                lsb = rem & -rem
                u = lsb.bit_length() - 1
                rem ^= lsb
                if adj_mask[u] & alive:
                    return False, 0.0, [], f"case {ci} s{s_idx}: active players remain"
            lens.append(tlen)
        tmax, tmin = lens[0], lens[1]
        if tmin == 0:
            return False, 0.0, [], f"case {ci}: tmin=0 causes division by zero"
        if tmax < tmin:
            return False, 0.0, [], f"case {ci}: tmax={tmax} < tmin={tmin}"
        sc = tmax / tmin - 1.0
        total_score += sc
        details.append(("Y", tmax, tmin, sc))
    if lp != len(lines):
        return False, 0.0, [], f"extra trailing lines: {len(lines) - lp}"
    return True, total_score, details, "OK"


def _fast_first_bit(mask):
    return (mask & -mask).bit_length() - 1


def _solve_baseline_case(n, adj):
    out_m = [0] * n
    in_m = [0] * n
    edge_cnt = 0
    for u in range(n):
        for v in adj[u]:
            if v != u and not ((out_m[u] >> v) & 1):
                out_m[u] |= 1 << v
                in_m[v] |= 1 << u
                edge_cnt += 1
    if edge_cnt == 0:
        return None, None

    if edge_cnt == n * (n - 1):
        max_rounds = []
        alive = (1 << n) - 1
        while alive:
            cnt = alive.bit_count()
            if cnt <= 1:
                break
            a = _fast_first_bit(alive)
            b = _fast_first_bit(alive ^ (1 << a))
            shots = []
            am = alive
            while am:
                lsb = am & -am
                u = lsb.bit_length() - 1
                am ^= lsb
                shots.append(str((b if u == a else a) + 1))
            max_rounds.append(" ".join(shots))
            alive ^= (1 << a) | (1 << b)
        min_shots = []
        if n % 2 == 0:
            for u in range(n):
                min_shots.append(str((u ^ 1) + 1))
        else:
            for u in range(n - 1):
                min_shots.append(str((u ^ 1) + 1))
            min_shots.append("1")
        return max_rounds, [" ".join(min_shots)]

    def build_greedy_max():
        alive = (1 << n) - 1
        rounds = []
        while True:
            active = 0
            am = alive
            while am:
                lsb = am & -am
                u = lsb.bit_length() - 1
                am ^= lsb
                if out_m[u] & alive:
                    active |= 1 << u
            if active == 0:
                break
            uncov = active
            tmask = 0
            while uncov:
                best_v = -1
                best_g = -1
                best_inact = -1
                cand = alive & ~tmask
                while cand:
                    lsb = cand & -cand
                    v = lsb.bit_length() - 1
                    cand ^= lsb
                    g = (in_m[v] & uncov).bit_count()
                    if g == 0:
                        continue
                    inact = 1 if (out_m[v] & alive) == 0 else 0
                    if g > best_g or (g == best_g and inact > best_inact):
                        best_g = g
                        best_inact = inact
                        best_v = v
                tmask |= 1 << best_v
                uncov &= ~in_m[best_v]
            shots = []
            killed = 0
            am = active
            while am:
                lsb = am & -am
                u = lsb.bit_length() - 1
                am ^= lsb
                inter = out_m[u] & killed
                if inter == 0:
                    inter = out_m[u] & tmask
                v = _fast_first_bit(inter)
                shots.append(str(v + 1))
                killed |= 1 << v
            rounds.append(" ".join(shots))
            alive &= ~killed
        return rounds

    def build_greedy_min():
        alive = (1 << n) - 1
        rounds = []
        while True:
            active = 0
            am = alive
            while am:
                lsb = am & -am
                u = lsb.bit_length() - 1
                am ^= lsb
                if out_m[u] & alive:
                    active |= 1 << u
            if active == 0:
                break
            killed = 0
            shots = []
            am = active
            while am:
                lsb = am & -am
                u = lsb.bit_length() - 1
                am ^= lsb
                opts = out_m[u] & alive & ~killed
                if opts == 0:
                    opts = out_m[u] & alive
                best_v = -1
                best_d = -1
                while opts:
                    lsb2 = opts & -opts
                    v = lsb2.bit_length() - 1
                    opts ^= lsb2
                    d = (out_m[v] & alive).bit_count()
                    if d > best_d:
                        best_d = d
                        best_v = v
                shots.append(str(best_v + 1))
                killed |= 1 << best_v
            rounds.append(" ".join(shots))
            alive &= ~killed
        return rounds

    r_max = build_greedy_max()
    r_min = build_greedy_min()
    if len(r_min) > len(r_max):
        r_max, r_min = r_min, r_max
    return r_max, r_min


def oracle(inp_text):
    cases = parse_input(inp_text)
    out_lines = []
    for ci, (n, adj) in enumerate(cases, 1):
        r_max, r_min = _solve_baseline_case(n, adj)
        if r_max is None:
            out_lines.append(f"case {ci} N")
            continue
        out_lines.append(f"case {ci} Y")
        out_lines.append(str(len(r_max)))
        out_lines.extend(r_max)
        out_lines.append(str(len(r_min)))
        out_lines.extend(r_min)
    return "\n".join(out_lines) + "\n"


def format_graph(adj):
    n = len(adj)
    lines = [str(n)]
    for u in range(n):
        nbrs = sorted(adj[u])
        if nbrs:
            lines.append(f"{len(nbrs)} " + " ".join(str(v + 1) for v in nbrs))
        else:
            lines.append("0")
    return "\n".join(lines)


def pack(graphs):
    return str(len(graphs)) + "\n" + "\n".join(format_graph(g) for g in graphs) + "\n"


def clique(n):
    return [set(range(n)) - {i} for i in range(n)]


def empty_graph(n):
    return [set() for _ in range(n)]


def dir_star(n):
    return [set(range(1, n))] + [set() for _ in range(n - 1)]


def undir_star(n):
    return [set(range(1, n))] + [{0} for _ in range(n - 1)]


def dir_path(n):
    return [{i + 1} if i + 1 < n else set() for i in range(n)]


def undir_path(n):
    adj = [set() for _ in range(n)]
    for i in range(n - 1):
        adj[i].add(i + 1)
        adj[i + 1].add(i)
    return adj


def dir_cycle(n):
    return [{(i + 1) % n} for i in range(n)]


def undir_cycle(n):
    return [{(i + 1) % n, (i - 1) % n} for i in range(n)]


def bip_dir(a, b):
    return [set(range(a, a + b)) for _ in range(a)] + [set() for _ in range(b)]


def bip_undir(a, b):
    return [set(range(a, a + b)) for _ in range(a)] + [set(range(a)) for _ in range(b)]


def gnp_dir(rng, n, p):
    return [{v for v in range(n) if v != u and rng.random() < p} for u in range(n)]


def gnp_undir(rng, n, p):
    adj = [set() for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                adj[u].add(v)
                adj[v].add(u)
    return adj


def tournament(rng, n):
    adj = [set() for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < 0.5:
                adj[u].add(v)
            else:
                adj[v].add(u)
    return adj


def circulant(n, steps):
    return [{(u + s) % n for s in steps if s % n != 0} for u in range(n)]


def build_suite():
    suite = Suite(
        "MGAME",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_edges_2", pack([empty_graph(2)]))
    suite.add("02_tiny", "one_edge_2", pack([[{1}, set()]]))
    suite.add("02_tiny", "pair_cycle_2", pack([[{1}, {0}]]))
    suite.add("02_tiny", "zero_edges_5", pack([empty_graph(5)]))

    suite.add("03_boundary", "n2_all", pack([empty_graph(2), [{1}, set()], [{1}, {0}]]))
    suite.add("03_boundary", "clique_3", pack([clique(3)]))
    suite.add("03_boundary", "clique_500_single", pack([clique(500)]))
    suite.add("03_boundary", "star_500_single", pack([dir_star(500)]))

    suite.add("04_structured", "dir_star_40", pack([dir_star(40)]))
    suite.add("04_structured", "undir_star_40", pack([undir_star(40)]))
    suite.add("04_structured", "dir_path_45", pack([dir_path(45)]))
    suite.add("04_structured", "undir_path_45", pack([undir_path(45)]))
    suite.add("04_structured", "dir_cycle_41", pack([dir_cycle(41)]))
    suite.add("04_structured", "undir_cycle_41", pack([undir_cycle(41)]))
    suite.add("04_structured", "bip_dir_25_25", pack([bip_dir(25, 25)]))
    suite.add("04_structured", "bip_undir_25_25", pack([bip_undir(25, 25)]))

    rng_adv = random.Random(9001)
    suite.add("05_adversarial", "tournament_60", pack([tournament(rng_adv, 60)]))
    suite.add("05_adversarial", "layered_sinks", pack([
        [set(range(10, 60)) for _ in range(10)] +
        [{i + 1} if i < 15 else set() for i in range(10, 60)]
    ]))
    suite.add("05_adversarial", "crown_40", pack([
        [{20 + v for v in range(20) if v != u} for u in range(20)] +
        [{v for v in range(20) if v != u} for u in range(20)]
    ]))
    suite.add("05_adversarial", "sparse_sinks_100", pack([gnp_dir(rng_adv, 100, 0.015)]))
    suite.add("05_adversarial", "disjoint_mix", pack([
        [{1}, {0}, {3}, {2}, {5, 6}, set(), set(), {8, 9, 10}, {7, 9, 10}, {7, 8, 10}, {7, 8, 9}]
    ]))

    def make_random_block(rng, _per_seed):
        count = rng.randint(4, 8)
        graphs = []
        for _ in range(count):
            n = rng.randint(4, 28)
            kind = rng.randint(0, 3)
            if kind == 0:
                p = rng.uniform(0.05, 0.85)
                graphs.append(gnp_dir(rng, n, p))
            elif kind == 1:
                p = rng.uniform(0.05, 0.85)
                graphs.append(gnp_undir(rng, n, p))
            elif kind == 2:
                graphs.append(tournament(rng, n))
            else:
                a = rng.randint(1, n - 1)
                graphs.append(bip_dir(a, n - a) if rng.random() < 0.5 else bip_undir(a, n - a))
        return pack(graphs)

    suite.random_cases(make_random_block, seeds=32, per_seed=6)

    suite.add("07_exhaustive", "all_n3_digraphs", pack([
        [
            {v for bit, (u2, v) in enumerate([(u, w) for u in range(3) for w in range(3) if u != w])
             if ((mask >> bit) & 1) and u2 == u}
            for u in range(3)
        ]
        for mask in range(64)
    ]))

    suite.add("08_max_input", "t100_six_k500", pack([clique(500) for _ in range(6)] + [empty_graph(2) for _ in range(94)]))

    suite.add("09_max_output", "t100_six_k500_quad", pack([clique(500) for _ in range(6)] + [clique(4) for _ in range(94)]))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  2 \n\n  3\n\t2  2   3\n   1\t3\n 0  \n\n  4 \n 2 2 3\n 2 1 3\n 3 1 2 4\n 1 3\n\n",
    )

    suite.add("11_state", "repeated_mixed_12", pack([
        empty_graph(3),
        [{1, 2}, {0, 2}, {0, 1, 3}, {2}],
        empty_graph(2),
        clique(15),
        dir_star(12),
        undir_star(12),
        [{1}, set()],
        empty_graph(4),
        bip_dir(6, 6),
        bip_undir(6, 6),
        dir_cycle(9),
        undir_cycle(9),
    ]))

    suite.add("12_numeric", "max_id_500_and_empty", pack([
        [{499}] + [set() for _ in range(498)] + [{0}],
        [{1, 499}] + [set() for _ in range(498)] + [{0, 1}],
        empty_graph(500),
    ]))

    rng_long = random.Random(2026111)
    long_graphs = []
    for i in range(100):
        if i < 20:
            long_graphs.append(gnp_dir(rng_long, 120, 0.08))
        elif i < 40:
            long_graphs.append(gnp_undir(rng_long, 80, 0.15))
        elif i < 60:
            long_graphs.append(dir_star(100))
        elif i < 80:
            long_graphs.append(bip_dir(40, 40))
        else:
            long_graphs.append(clique(40))
    suite.add("13_long_run", "t100_mixed_heavy", pack(long_graphs))

    rng_ext = random.Random(2026222)
    ext_graphs = [clique(500), clique(500), dir_star(500), undir_star(500), bip_dir(250, 250), bip_undir(250, 250)]
    for i in range(94):
        if i % 3 == 0:
            ext_graphs.append(gnp_dir(rng_ext, 40, 0.4))
        elif i % 3 == 1:
            ext_graphs.append(empty_graph(5))
        else:
            ext_graphs.append(tournament(rng_ext, 30))
    suite.add("14_extreme", "t100_combined_maxima", pack(ext_graphs))

    crlf_body = "2\r\n\t04\r\n02 002 003\r\n02\t01 03  \r\n03 01 02 04\r\n01 03\r\n\r\n02\r\n01 02\r\n00\r\n   "
    suite.add("15_envelope", "crlf_tabs_leading_zeros", crlf_body, raw=True, expected=oracle(crlf_body))

    suite.add("16_recursion", "chain_500_and_star_500", pack([dir_star(500), dir_path(500), undir_path(500), dir_cycle(500)]))

    suite.add("17_memory", "four_k500_full_buffers", pack([clique(500) for _ in range(4)]))

    suite.add("18_precision", "fractional_score_ratios", pack([
        clique(7),
        clique(9),
        clique(11),
        bip_dir(5, 5),
        bip_dir(7, 7),
        circulant(15, [1, 2, 3, 4]),
    ]))

    suite.add("19_collision", "regular_circulants", pack([
        circulant(30, [1, 2, 3, 4, 5]),
        circulant(40, [1, 3, 5, 7, 9, 11]),
        circulant(50, [1, 2, 4, 8, 16]),
    ]))

    trap_graph = [set(range(2, 22)) | {1}, set(range(2, 22)) | {0}] + [set() for _ in range(20)]
    suite.add("20_heuristic_trap", "hubs_and_sink_tail", pack([
        trap_graph,
        bip_dir(2, 40),
        [{i} for i in range(1, 21)] + [{0}],
        [{1, 2, 3}, {0, 2, 3}, {0, 1, 3}, {0, 1, 2}] + [{0} for _ in range(20)],
    ]))

    return suite


def verify_all(got_prefix="got_"):
    ok_sample, sc_sample, det_sample, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
    if not ok_sample or abs(sc_sample - 1.0) > 1e-9:
        print(f"FAIL statement sample: ok={ok_sample} score={sc_sample} msg={msg}")
        return 1
    in_dir = ROOT / "in"
    out_dir = ROOT / "out"
    total_got = 0.0
    total_base = 0.0
    for inp_path in sorted(in_dir.glob("*.txt")):
        name = inp_path.stem
        got_path = ROOT / f"{got_prefix}{name}.txt"
        out_path = out_dir / f"{name}.out"
        if not got_path.exists():
            print(f"FAIL missing {got_path.name}")
            return 1
        inp_text = inp_path.read_text(encoding="utf-8")
        got_text = got_path.read_text(encoding="utf-8")
        base_text = out_path.read_text(encoding="utf-8")
        ok_g, sc_g, det_g, msg_g = verify_certificate(inp_text, got_text)
        if not ok_g:
            print(f"FAIL {name}: {msg_g}")
            return 1
        ok_b, sc_b, det_b, msg_b = verify_certificate(inp_text, base_text)
        if not ok_b:
            print(f"FAIL baseline {name}: {msg_b}")
            return 1
        if name.startswith("01_sample"):
            if det_g != [("Y", 2, 1, 1.0)]:
                print(f"FAIL sample score: {det_g}")
                return 1
        if sc_g + 1e-9 < sc_b:
            print(f"WARN score below baseline {name}: got={sc_g:.2f} base={sc_b:.2f}")
        total_got += sc_g
        total_base += sc_b
    print(f"verify OK total_got={total_got:.2f} total_base={total_base:.2f}")
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        raise SystemExit(verify_all())
    ok_s, sc_s, _, msg_s = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
    assert ok_s and abs(sc_s - 1.0) < 1e-9, f"sample self-check failed: {ok_s} {sc_s} {msg_s}"
    suite = build_suite()
    report = suite.write()
    for inp_path in sorted((ROOT / "in").glob("*.txt")):
        out_path = ROOT / "out" / f"{inp_path.stem}.out"
        ok, _, _, msg = verify_certificate(
            inp_path.read_text(encoding="utf-8"),
            out_path.read_text(encoding="utf-8"),
        )
        if not ok:
            raise ValueError(f"baseline output invalid for {inp_path.stem}: {msg}")
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"total={(report['total_input_bytes'] + report['total_output_bytes'])}B"
    )


if __name__ == "__main__":
    main()
