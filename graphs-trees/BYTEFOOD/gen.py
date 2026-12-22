#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """4
2 20
0 0 100 5 5
10 0 200 10 10
5 0
2 20
0 0 180 15 10
10 0 200 20 10
5 0
4 101
0 0 1000 20 5
20 0 200 1 5
0 20 5000 200 5
20 20 300 5 10
10 10
1 15
1 0 10 1 5
5 0
"""

SAMPLE_STMT_OUTPUT = """1
2 10
0 0
2
1 10
0 0
3
3 5
4 10
2 1
0 0
4
1 5
0 0
"""


def parse_input(text: str):
    toks = text.split()
    it = iter(toks)
    t = int(next(it))
    cases = []
    for _ in range(t):
        n = int(next(it))
        m = int(next(it))
        shops = []
        for _ in range(n):
            x = int(next(it))
            y = int(next(it))
            a = int(next(it))
            b = int(next(it))
            c = int(next(it))
            shops.append((x, y, a, b, c))
        p = int(next(it))
        q = int(next(it))
        cases.append((n, m, shops, (p, q)))
    return cases


def verify_certificate(inp_text: str, out_text: str):
    cases = parse_input(inp_text)
    raw_lines = [ln.strip() for ln in out_text.splitlines() if ln.strip()]
    pos = 0
    total_lines = len(raw_lines)
    total_score = 0
    per_case = []
    for ci, (n, m, shops, (px, py)) in enumerate(cases, start=1):
        if pos >= total_lines:
            return False, 0, [], f"case {ci}: missing header"
        hdr = raw_lines[pos].split()
        pos += 1
        if len(hdr) != 1:
            return False, 0, [], f"case {ci}: bad header {hdr}"
        try:
            got_id = int(hdr[0])
        except ValueError:
            return False, 0, [], f"case {ci}: non-integer header {hdr[0]}"
        if got_id != ci:
            return False, 0, [], f"case {ci}: expected header {ci}, got {got_id}"
        visited = set()
        cx, cy = px, py
        t_cur = 0
        c_score = 0
        closed = False
        while pos < total_lines:
            parts = raw_lines[pos].split()
            pos += 1
            if len(parts) != 2:
                return False, 0, [], f"case {ci}: expected 2 ints, got {parts}"
            try:
                s = int(parts[0])
                k = int(parts[1])
            except ValueError:
                return False, 0, [], f"case {ci}: non-integer move {parts}"
            if s == 0 and k == 0:
                closed = True
                break
            if not (1 <= s <= n):
                return False, 0, [], f"case {ci}: shop id {s} out of 1..{n}"
            if s in visited:
                return False, 0, [], f"case {ci}: duplicate shop {s}"
            visited.add(s)
            sx, sy, a, b, c = shops[s - 1]
            if not (1 <= k <= c):
                return False, 0, [], f"case {ci}: dwell {k} out of 1..{c} for shop {s}"
            dx = cx - sx
            if dx < 0:
                dx = -dx
            dy = cy - sy
            if dy < 0:
                dy = -dy
            t_cur += dx + dy
            rem = a - b * t_cur
            if rem > 0 and b > 0:
                cap = b * k
                c_score += cap if cap < rem else rem
            t_cur += k
            cx, cy = sx, sy
        if not closed:
            return False, 0, [], f"case {ci}: missing 0 0 terminator"
        dx = cx - px
        if dx < 0:
            dx = -dx
        dy = cy - py
        if dy < 0:
            dy = -dy
        t_cur += dx + dy
        if t_cur > m:
            return False, 0, [], f"case {ci}: missed deadline {t_cur} > {m}"
        total_score += c_score
        per_case.append(c_score)
    if pos != total_lines:
        return False, 0, [], f"trailing output starting at line {pos + 1}: {raw_lines[pos]}"
    return True, total_score, per_case, "OK"


def baseline_oracle(inp_text: str) -> str:
    cases = parse_input(inp_text)
    lines = []
    for ci, (n, m, shops, (px, py)) in enumerate(cases, start=1):
        lines.append(str(ci))
        cx, cy = px, py
        t_cur = 0
        for si in range(n):
            sx, sy, a, b, c = shops[si]
            if b <= 0 or a <= 0:
                continue
            d_go = abs(cx - sx) + abs(cy - sy)
            d_home = abs(sx - px) + abs(sy - py)
            arr = t_cur + d_go
            if arr + 1 + d_home > m:
                continue
            rem = a - b * arr
            if rem <= 0:
                continue
            need = (rem + b - 1) // b
            k = c if c < need else need
            max_allow = m - arr - d_home
            if k > max_allow:
                k = max_allow
            if k >= 1:
                lines.append(f"{si + 1} {k}")
                t_cur = arr + k
                cx, cy = sx, sy
        lines.append("0 0")
    return "\n".join(lines) + "\n"


def exact_bruteforce_case(n: int, m: int, shops, house):
    px, py = house
    best = 0
    for r in range(1, n + 1):
        for perm in itertools.permutations(range(n), r):
            def rec(idx, cx, cy, t_cur, score):
                nonlocal best
                if idx == r:
                    d_home = abs(cx - px) + abs(cy - py)
                    if t_cur + d_home <= m and score > best:
                        best = score
                    return
                sx, sy, a, b, c = shops[perm[idx]]
                arr = t_cur + abs(cx - sx) + abs(cy - sy)
                rem = a - b * arr
                if rem <= 0 or b <= 0:
                    return
                max_k = min(c, (rem + b - 1) // b, m - arr - (abs(sx - px) + abs(sy - py)))
                if max_k < 1:
                    return
                for k in range(1, max_k + 1):
                    g = min(b * k, rem)
                    rec(idx + 1, sx, sy, arr + k, score + g)
            rec(0, px, py, 0, 0)
    return best


def fmt_case(m, shops, house):
    out = [f"{len(shops)} {m}"]
    for s in shops:
        out.append(f"{s[0]} {s[1]} {s[2]} {s[3]} {s[4]}")
    out.append(f"{house[0]} {house[1]}")
    return "\n".join(out)


def fmt_cases(cases):
    return f"{len(cases)}\n" + "\n".join(fmt_case(m, shops, h) for m, shops, h in cases) + "\n"


def make_random_block(rng: random.Random, per_seed: int):
    t = rng.randint(2, 12)
    cases = []
    style = rng.randint(0, 4)
    for _ in range(t):
        if style == 0:
            n = rng.randint(1, 20)
            m = rng.randint(10, 400)
            coord = 50
            max_a, max_b = 5000, 100
        elif style == 1:
            n = rng.randint(5, 60)
            m = rng.randint(50, 2000)
            coord = 250
            max_a, max_b = 100000, 500
        elif style == 2:
            n = rng.randint(10, 80)
            m = rng.randint(100, 5000)
            coord = 30
            max_a, max_b = 1000000, 1000
        elif style == 3:
            n = rng.randint(1, 6)
            m = rng.randint(5, 80)
            coord = 15
            max_a, max_b = 500, 40
        else:
            n = rng.randint(20, 100)
            m = rng.randint(200, 5000)
            coord = 120
            max_a, max_b = 500000, 1000
        house = (rng.randint(0, coord), rng.randint(0, coord))
        shops = []
        for _ in range(n):
            x, y = rng.randint(0, coord), rng.randint(0, coord)
            while (x, y) == house:
                x, y = rng.randint(0, coord), rng.randint(0, coord)
            a = rng.randint(0, max_a)
            b = rng.randint(0, max_b)
            c = rng.randint(1, 10)
            shops.append((x, y, a, b, c))
        cases.append((m, shops, house))
    return fmt_cases(cases)


def make_exhaustive():
    items = []
    idx = 0
    for m in (6, 12, 20):
        for b1, c1 in ((1, 2), (5, 3)):
            for b2, c2 in ((2, 2), (10, 1)):
                for a1 in (10, 40):
                    shops = [
                        (0, 0, a1, b1, c1),
                        (4, 0, 35, b2, c2),
                    ]
                    items.append((f"e{idx:02d}", fmt_cases([(m, shops, (2, 0))])))
                    idx += 1
    for idx2, (a1, b1, a2, b2, a3, b3) in enumerate([
        (20, 2, 50, 10, 30, 3),
        (100, 10, 60, 15, 25, 1),
        (15, 5, 16, 5, 17, 5),
        (80, 7, 45, 9, 100, 12),
    ]):
        shops = [
            (0, 0, a1, b1, 4),
            (2, 0, a2, b2, 3),
            (4, 2, a3, b3, 5),
        ]
        items.append((f"t{idx2:02d}", fmt_cases([(25, shops, (1, 1))])))
    return items


def build_max_input():
    lines = ["1000"]
    rng = random.Random(20260808)
    for _ in range(1000):
        lines.append("1000 5000")
        for _ in range(1000):
            x = rng.randint(100, 250)
            y = rng.randint(100, 250)
            a = rng.randint(500000, 1000000)
            b = rng.randint(500, 1000)
            c = 10
            lines.append(f"{x} {y} {a} {b} {c}")
        lines.append("100 100")
    return "\n".join(lines) + "\n"


def build_max_output():
    block = ["1000 5000"]
    for i in range(444):
        block.append("0 0 9000 1 10")
    for i in range(556):
        block.append("0 0 9000 1 1")
    block.append("1 0")
    one = "\n".join(block)
    return "1000\n" + "\n".join([one] * 1000) + "\n"


def build_long_run():
    rng = random.Random(20261313)
    lines = ["1000"]
    for _ in range(1000):
        lines.append("250 5000")
        for _ in range(250):
            x = rng.randint(0, 250)
            y = rng.randint(0, 250)
            a = rng.randint(10000, 1000000)
            b = rng.randint(1, 1000)
            c = rng.randint(1, 10)
            lines.append(f"{x} {y} {a} {b} {c}")
        lines.append(f"{rng.randint(0, 250)} {rng.randint(0, 250)}")
    return "\n".join(lines) + "\n"


def build_extreme():
    lines = ["100"]
    for ci in range(100):
        lines.append("1000 5000")
        for i in range(1000):
            x = 250 if (i + ci) % 2 == 0 else 0
            y = 250 if ((i // 2) + ci) % 2 == 0 else 0
            lines.append(f"{x} {y} 1000000 1000 10")
        hx = 125 if ci % 2 == 0 else 10
        hy = 125 if ci % 2 == 0 else 10
        lines.append(f"{hx} {hy}")
    return "\n".join(lines) + "\n"


def build_suite():
    ok, sc, _, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
    assert ok and sc == 1261, f"sample statement check failed: ok={ok} sc={sc} msg={msg}"

    suite = Suite(
        "BYTEFOOD",
        baseline_oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=22_000_000,
        max_output_bytes=6_300_000,
    )
    suite.skip(
        "16_recursion",
        "No recursive tree or chain structure exists; each test case is a flat list of shops with Manhattan distances.",
    )
    suite.skip(
        "18_precision",
        "All coordinates, decay functions, capacities, times, and scores are exact integers with no floating point.",
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_dead_b0", fmt_cases([(10, [(0, 0, 100, 0, 5)], (1, 0))]))
    suite.add("02_tiny", "single_dead_a0", fmt_cases([(10, [(0, 0, 0, 10, 5)], (1, 0))]))
    suite.add("02_tiny", "single_too_far", fmt_cases([(10, [(0, 0, 100, 10, 5)], (6, 0))]))
    suite.add("02_tiny", "single_exact_m", fmt_cases([(11, [(0, 0, 100, 10, 5)], (5, 0))]))
    suite.add("02_tiny", "single_miss_by_1", fmt_cases([(10, [(0, 0, 100, 10, 5)], (5, 0))]))
    suite.add("02_tiny", "single_zero_at_arr", fmt_cases([(20, [(0, 0, 50, 10, 5)], (5, 0))]))
    suite.add("02_tiny", "single_one_at_arr", fmt_cases([(20, [(0, 0, 51, 10, 5)], (5, 0))]))
    suite.add("02_tiny", "min_m_1", fmt_cases([(1, [(0, 0, 10, 1, 1)], (1, 0))]))

    suite.add("03_boundary", "corner_to_corner", fmt_cases([(1005, [(250, 250, 1000000, 1000, 10)], (0, 0))]))
    suite.add("03_boundary", "corner_just_short", fmt_cases([(1000, [(250, 250, 1000000, 1000, 10)], (0, 0))]))
    suite.add("03_boundary", "remainder_cases", fmt_cases([
        (30, [(0, 0, 107, 10, 10), (2, 0, 101, 10, 10), (4, 0, 109, 10, 10)], (1, 0)),
        (50, [(0, 0, 19, 7, 5), (1, 0, 18, 7, 5), (2, 0, 15, 7, 5)], (3, 0)),
    ]))
    suite.add("03_boundary", "c1_and_c10", fmt_cases([
        (50, [(0, 0, 500, 50, 1), (1, 0, 500, 50, 10), (2, 0, 500, 1, 10)], (3, 0)),
    ]))
    suite.add("03_boundary", "max_a_min_b", fmt_cases([
        (5000, [(0, 0, 1000000, 1, 10), (250, 250, 1000000, 1, 10)], (125, 125)),
    ]))

    suite.add("04_structured", "line_equal", fmt_cases([
        (100, [(i * 2, 0, 500, 5, 5) for i in range(1, 21)], (0, 0)),
    ]))
    suite.add("04_structured", "sorted_b_asc", fmt_cases([
        (200, [(i, 0, 5000, i * 5, 5) for i in range(1, 21)], (0, 0)),
    ]))
    suite.add("04_structured", "sorted_b_desc", fmt_cases([
        (200, [(i, 0, 5000, (21 - i) * 5, 5) for i in range(1, 21)], (0, 0)),
    ]))
    suite.add("04_structured", "alternating_high_low", fmt_cases([
        (150, [(i * 2, (i % 2) * 3, 2000 if i % 2 == 0 else 200, 50 if i % 2 == 0 else 2, 5) for i in range(1, 25)], (0, 0)),
    ]))
    suite.add("04_structured", "grid_5x5", fmt_cases([
        (300, [(x * 10, y * 10, 1000 + (x + y) * 100, 5 + x * 2, 4 + (y % 7))
               for x in range(5) for y in range(5) if not (x == 2 and y == 2)], (20, 20)),
    ]))

    suite.add("05_adversarial", "decay_cliff", fmt_cases([
        (100, [
            (1, 0, 100, 10, 10),
            (2, 0, 12000, 1000, 10),
            (3, 0, 500, 50, 5),
        ], (0, 0)),
    ]))
    suite.add("05_adversarial", "many_dead_one_live", fmt_cases([
        (100, [(i % 20, i // 20, i, 100, 10) for i in range(1, 200)] + [(1, 0, 100000, 50, 10)], (250, 250)),
    ]))
    suite.add("05_adversarial", "trim_dwell_to_save", fmt_cases([
        (30, [
            (1, 0, 100, 1, 10),
            (2, 0, 6000, 500, 10),
        ], (0, 0)),
    ]))
    rng_adv = random.Random(20260505)
    adv_shops = []
    for i in range(300):
        x = rng_adv.randint(0, 20) if i < 150 else rng_adv.randint(200, 250)
        y = rng_adv.randint(0, 20) if i < 150 else rng_adv.randint(200, 250)
        a = rng_adv.randint(1000, 50000)
        b = rng_adv.randint(1, 500)
        c = rng_adv.randint(1, 10)
        adv_shops.append((x, y, a, b, c))
    suite.add("05_adversarial", "two_clusters", fmt_cases([(1500, adv_shops, (10, 10))]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "t1000_n1000", build_max_input())
    suite.add("09_max_output", "t1000_all_visit", build_max_output())

    suite.add(
        "10_format",
        "sparse_ws",
        "  2 \n\n  2   20  \n\n  0   0   100   5   5\n  10\t0\t200\t10\t10\n  5   0\n\n  1   15\n  1   0   10   1   5\n  5   0\n\n",
        raw=True,
        expected=baseline_oracle("2\n2 20\n0 0 100 5 5\n10 0 200 10 10\n5 0\n1 15\n1 0 10 1 5\n5 0\n"),
    )

    state_cases = []
    for k in range(100):
        if k % 2 == 0:
            state_cases.append((1, [(0, 0, 0, 0, 1)], (100, 100)))
        else:
            state_cases.append((50, [(0, 0, 1000, 10, 5), (5, 0, 2000, 20, 5), (10, 0, 500, 5, 10)], (2, 0)))
    suite.add("11_state", "alternating_200", fmt_cases(state_cases))

    num_cases = [
        (5000, [(i % 25, i // 25, 1000000, 1000, 10) for i in range(1, 501)], (0, 0)),
        (5000, [(1, 0, 1000000, 1, 10), (2, 0, 1, 1000, 10), (3, 0, 999999, 999, 10)], (0, 0)),
        (5000, [(i, 0, 999999 - i * 100, 999 - (i % 998), 1 + (i % 10)) for i in range(1, 101)], (0, 0)),
    ]
    suite.add("12_numeric", "max_profits", fmt_cases(num_cases * 4))

    suite.add("13_long_run", "t1000_n250", build_long_run())
    suite.add("14_extreme", "t100_n1000_max", build_extreme())

    env_text = (
        "0003\r\n"
        "0002\t0020  \r\n"
        "0000\t0000 00100 0005 005  \r\n"
        "0010 0000 00200 0010 010\r\n"
        "0005\t0000\r\n"
        "\r\n"
        "0003 0050\r\n"
        "0000 0000 00500 0020 005\r\n"
        "0005 0000 00300 0010 005\r\n"
        "0010 0000 00900 0050 005\r\n"
        "0002 0000\r\n"
        "0001 0015\r\n"
        "0001 0000 00010 0001 005\r\n"
        "0005 0000"
    )
    suite.add("15_envelope", "crlf_tabs_lz_noeol", env_text, raw=True, expected=baseline_oracle(env_text))

    mem_lines = ["20"]
    rng_mem = random.Random(20261717)
    for _ in range(20):
        mem_lines.append("1000 5000")
        for _ in range(1000):
            mem_lines.append(
                f"{rng_mem.randint(0, 250)} {rng_mem.randint(0, 250)} "
                f"{rng_mem.randint(500000, 1000000)} {rng_mem.randint(1, 500)} {rng_mem.randint(1, 10)}"
            )
        mem_lines.append("125 125")
    suite.add("17_memory", "t20_n1000_full", "\n".join(mem_lines) + "\n")

    col_cases = []
    for k in range(5):
        col_cases.append((200, [(10, 10, 10000, 50, 5)] * 80, (12, 10)))
    for k in range(5):
        col_cases.append((300, [(5, 5, 5000 + (i % 3) * 100, 10 + (i % 5) * 10, 1 + (i % 10)) for i in range(60)], (5, 6)))
    suite.add("19_collision", "same_coords_tied", fmt_cases(col_cases))

    trap_cases = [
        (40, [
            (1, 0, 1000, 50, 10),
            (2, 0, 10000, 1000, 10),
        ], (0, 0)),
        (50, [
            (1, 0, 200, 5, 10),
            (10, 0, 8000, 400, 10),
            (11, 0, 1000, 10, 5),
        ], (0, 0)),
        (60, [
            (1, 0, 100, 10, 1),
            (2, 0, 100, 10, 1),
            (3, 0, 100, 10, 1),
            (4, 0, 100, 10, 1),
            (20, 0, 100000, 1000, 10),
        ], (0, 0)),
        (100, [
            (2, 0, 100, 1, 10),
            (3, 0, 150, 2, 10),
            (4, 0, 200, 3, 10),
            (20, 0, 25000, 1000, 10),
            (21, 0, 2500, 50, 10),
        ], (0, 0)),
    ]
    suite.add("20_heuristic_trap", "decay_traps", fmt_cases(trap_cases))

    report = suite.write()
    print(
        f"wrote level={report['suite_level']} cases={report['case_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )
    for case in report["cases"]:
        ip = (ROOT / "in" / f"{case['file']}.txt").read_text(encoding="utf-8")
        op = (ROOT / "out" / f"{case['file']}.out").read_text(encoding="utf-8")
        ok, _, _, msg = verify_certificate(ip, op)
        if not ok:
            raise AssertionError(f"baseline failed verifier on {case['file']}: {msg}")
    print("baseline certificates OK")


def cli_verify_one(inp_path, got_path, base_path=None, check_opt=False, require_beat=False):
    inp = Path(inp_path).read_text(encoding="utf-8")
    got = Path(got_path).read_text(encoding="utf-8")
    ok, got_sc, got_pc, msg = verify_certificate(inp, got)
    if not ok:
        print(f"INVALID {inp_path}: {msg}")
        return 1
    if base_path:
        base = Path(base_path).read_text(encoding="utf-8")
        bok, base_sc, base_pc, bmsg = verify_certificate(inp, base)
        if not bok:
            print(f"INVALID_BASELINE {inp_path}: {bmsg}")
            return 1
        if got_sc < base_sc:
            print(f"WORSE {inp_path}: got={got_sc} < base={base_sc}")
            return 1
        if require_beat and got_sc <= base_sc:
            print(f"NOT_BETTER {inp_path}: got={got_sc} <= base={base_sc}")
            return 1
    if check_opt:
        cases = parse_input(inp)
        for ci, (n, m, shops, house) in enumerate(cases):
            opt = exact_bruteforce_case(n, m, shops, house)
            if got_pc[ci] != opt:
                print(f"SUBOPT {inp_path} case {ci + 1}: got={got_pc[ci]} opt={opt}")
                return 1
    print(f"OK score={got_sc}")
    return 0


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--verify-one":
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--verify-one", action="store_true")
        ap.add_argument("inp")
        ap.add_argument("got")
        ap.add_argument("--baseline")
        ap.add_argument("--check-opt", action="store_true")
        ap.add_argument("--require-beat", action="store_true")
        args = ap.parse_args()
        raise SystemExit(
            cli_verify_one(args.inp, args.got, args.baseline, args.check_opt, args.require_beat)
        )
    if len(sys.argv) >= 2 and sys.argv[1] == "--verify-sample-stmt":
        ok, sc, _, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
        assert ok and sc == 1261, f"{ok} {sc} {msg}"
        print("sample statement score 1261 OK")
        return
    build_suite()


if __name__ == "__main__":
    main()
