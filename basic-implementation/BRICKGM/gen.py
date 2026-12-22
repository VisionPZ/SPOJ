#!/usr/bin/env python3
"""Independent simulator, strict verifier, and level-2 hard-case suite for BRICKGM."""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

H = 20
W = 10
MAX_N_K3 = 333333
MAX_INPUT_TARGET = len(f"{MAX_N_K3} 3\n") + MAX_N_K3 * 4
MAX_OUTPUT_TARGET = MAX_N_K3 * 4

SAMPLE_INPUT = (
    "11 5\n"
    "211\n321\n232\n233\n345\n245\n451\n332\n451\n332\n312\n"
)

SAMPLE_OUTPUT = (
    "1 1\n2 0\n3 0\n3 2\n4 0\n5 0\n6 0\n6 0\n7 0\n7 0\n8 1\n"
)

SAMPLE_OVERFLOW_OUTPUT = "1 0\n" * 7


def rotate_brick(brick, r):
    a, b, c = brick
    if r == 0:
        return (a, b, c)
    if r == 1:
        return (c, a, b)
    return (b, c, a)


def parse_input(text):
    toks = text.split()
    if len(toks) < 2:
        raise ValueError("input missing n or k")
    n = int(toks[0])
    k = int(toks[1])
    if len(toks) != 2 + n:
        raise ValueError(f"expected {n} bricks, got {len(toks) - 2}")
    bricks = []
    for i in range(n):
        s = toks[2 + i]
        if len(s) != 3 or any(ch < "1" or ch > chr(ord("0") + k) for ch in s):
            raise ValueError(f"invalid brick {s!r} at index {i} for k={k}")
        bricks.append((int(s[0]), int(s[1]), int(s[2])))
    return n, k, bricks


def parse_output(text, max_moves):
    moves = []
    lines = text.splitlines()
    for idx, line in enumerate(lines, 1):
        parts = line.split()
        if not parts:
            raise ValueError(f"blank line in output at line {idx}")
        if len(parts) != 2:
            raise ValueError(f"output line {idx} must have 2 integers, got {line!r}")
        x = int(parts[0])
        r = int(parts[1])
        if x < 1 or x > W:
            raise ValueError(f"output line {idx}: column {x} out of 1..10")
        if r < 0 or r > 2:
            raise ValueError(f"output line {idx}: rotation {r} out of 0..2")
        moves.append((x, r))
    if len(moves) > max_moves:
        raise ValueError(f"too many moves: {len(moves)} > {max_moves}")
    return moves


def simulate_bruteforce(bricks, moves, allow_overflow_end=False, trace=False):
    board = [[0] * W for _ in range(H)]
    total = 0
    steps_log = []
    max_step = 0
    for idx, (x, r) in enumerate(moves):
        col = x - 1
        h = 0
        while h < H and board[h][col] != 0:
            h += 1
        if h + 3 > H:
            if allow_overflow_end and idx == len(moves) - 1:
                return total, idx, max_step, steps_log, True
            raise ValueError(f"brick {idx + 1}: column {x} overflowed (height={h})")
        t, m, bot = rotate_brick(bricks[idx], r)
        board[h][col] = bot
        board[h + 1][col] = m
        board[h + 2][col] = t
        step = 0
        while True:
            mark = [[False] * W for _ in range(H)]
            lines = []
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                for row in range(H):
                    for c in range(W):
                        val = board[row][c]
                        if val == 0:
                            continue
                        pr, pc = row - dr, c - dc
                        if 0 <= pr < H and 0 <= pc < W and board[pr][pc] == val:
                            continue
                        ln = 0
                        rr, cc = row, c
                        while 0 <= rr < H and 0 <= cc < W and board[rr][cc] == val:
                            ln += 1
                            rr += dr
                            cc += dc
                        if ln >= 3:
                            lines.append(ln)
                            for q in range(ln):
                                mark[row + q * dr][c + q * dc] = True
            if not lines:
                break
            step += 1
            sc = sum(ln * ln for ln in lines) * len(lines) * step
            total += sc
            if trace:
                steps_log.append((idx + 1, step, sorted(lines), sc))
            for c in range(W):
                nr = 0
                for row in range(H):
                    if not mark[row][c] and board[row][c] != 0:
                        board[nr][c] = board[row][c]
                        nr += 1
                for row in range(nr, H):
                    board[row][c] = 0
        if step > max_step:
            max_step = step
    if len(moves) < len(bricks):
        can_play = any(board[H - 3][c] == 0 for c in range(W))
        if can_play:
            raise ValueError(
                f"stopped early after {len(moves)}/{len(bricks)} moves while a valid column remained"
            )
    return total, len(moves), max_step, steps_log, False


def _triggers_fast(g, r0, c):
    s = 14
    base = r0 * s + c
    v0 = g[base]
    v1 = g[base + s]
    v2 = g[base + 2 * s]
    if v0 == v1 == v2:
        return True
    if g[base - s] == v0 and (g[base - 2 * s] == v0 or v1 == v0):
        return True
    vs = (v0, v1, v2)
    for i in range(3):
        pos = base + i * s
        v = vs[i]
        for ds in (1, 15, 13):
            cnt = 1
            p = pos + ds
            while g[p] == v:
                cnt += 1
                p += ds
            p = pos - ds
            while g[p] == v:
                cnt += 1
                p -= ds
            if cnt >= 3:
                return True
    return False


def _cleanup_fast(g, heights, r0, c):
    s = 14
    total = 0
    step = 0
    while True:
        marks = [0] * 14
        sum_sq = 0
        lines = 0
        if step == 0:
            base = r0 * s + c
            for i in range(3):
                r = r0 + i
                pos = base + i * s
                v = g[pos]
                bit = 1 << r
                p = pos
                sc = c
                while g[p - 1] == v:
                    p -= 1
                    sc -= 1
                ln = 0
                while g[p] == v:
                    ln += 1
                    p += 1
                if ln >= 3:
                    lines += 1
                    sum_sq += ln * ln
                    for q in range(ln):
                        marks[sc + q] |= bit
                rr, cc, p = r, c, pos
                while g[p - 15] == v:
                    p -= 15
                    rr -= 1
                    cc -= 1
                ln = 0
                while g[p] == v:
                    ln += 1
                    p += 15
                if ln >= 3:
                    lines += 1
                    sum_sq += ln * ln
                    for q in range(ln):
                        marks[cc + q] |= 1 << (rr + q)
                rr, cc, p = r, c, pos
                while g[p - 13] == v:
                    p -= 13
                    rr -= 1
                    cc += 1
                ln = 0
                while g[p] == v:
                    ln += 1
                    p += 13
                if ln >= 3:
                    lines += 1
                    sum_sq += ln * ln
                    for q in range(ln):
                        marks[cc - q] |= 1 << (rr + q)
            rend = 2 + heights[c]
            r = 2
            while r < rend:
                v = g[r * s + c]
                e = r + 1
                while e < rend and g[e * s + c] == v:
                    e += 1
                ln = e - r
                if ln >= 3:
                    lines += 1
                    sum_sq += ln * ln
                    marks[c] |= ((1 << ln) - 1) << r
                r = e
        else:
            for cc in range(2, 12):
                hc = heights[cc]
                rend = 2 + hc
                p = 2 * s + cc
                for r in range(2, rend):
                    v = g[p]
                    if g[p - 1] != v and g[p + 1] == v and g[p + 2] == v:
                        ln = 3
                        q = p + 3
                        while g[q] == v:
                            ln += 1
                            q += 1
                        lines += 1
                        sum_sq += ln * ln
                        bit = 1 << r
                        for k in range(ln):
                            marks[cc + k] |= bit
                    if g[p - s] != v and g[p + s] == v and g[p + 2 * s] == v:
                        ln = 3
                        q = p + 3 * s
                        while g[q] == v:
                            ln += 1
                            q += s
                        lines += 1
                        sum_sq += ln * ln
                        marks[cc] |= ((1 << ln) - 1) << r
                    if g[p - 15] != v and g[p + 15] == v and g[p + 30] == v:
                        ln = 3
                        q = p + 45
                        while g[q] == v:
                            ln += 1
                            q += 15
                        lines += 1
                        sum_sq += ln * ln
                        for k in range(ln):
                            marks[cc + k] |= 1 << (r + k)
                    if g[p - 13] != v and g[p + 13] == v and g[p + 26] == v:
                        ln = 3
                        q = p + 39
                        while g[q] == v:
                            ln += 1
                            q += 13
                        lines += 1
                        sum_sq += ln * ln
                        for k in range(ln):
                            marks[cc - k] |= 1 << (r + k)
                    p += s
        if lines == 0:
            break
        step += 1
        total += sum_sq * lines * step
        for cc in range(2, 12):
            m = marks[cc]
            if m:
                hc = heights[cc]
                rend = 2 + hc
                nr = 2
                for r in range(2, rend):
                    if not (m & (1 << r)):
                        g[nr * s + cc] = g[r * s + cc]
                        nr += 1
                for r in range(nr, rend):
                    g[r * s + cc] = 0
                heights[cc] = nr - 2
    return total, step


def simulate_fast(bricks, moves):
    s = 14
    g = [0] * (24 * s)
    heights = [0] * 14
    total = 0
    max_step = 0
    for idx, (x, r) in enumerate(moves):
        c = x + 1
        hc = heights[c]
        if hc + 3 > H:
            raise ValueError(f"brick {idx + 1}: column {x} overflowed (height={hc})")
        t, m, bot = rotate_brick(bricks[idx], r)
        r0 = 2 + hc
        base = r0 * s + c
        g[base] = bot
        g[base + s] = m
        g[base + 2 * s] = t
        heights[c] = hc + 3
        if _triggers_fast(g, r0, c):
            sc, st = _cleanup_fast(g, heights, r0, c)
            total += sc
            if st > max_step:
                max_step = st
    if len(moves) < len(bricks):
        if any(heights[c] + 3 <= H for c in range(2, 12)):
            raise ValueError(
                f"stopped early after {len(moves)}/{len(bricks)} moves while a valid column remained"
            )
    return total, len(moves), max_step


def verify_pair(in_text, out_text, allow_overflow_end=False, prefer_bruteforce_limit=4000):
    n, k, bricks = parse_input(in_text)
    moves = parse_output(out_text, n)
    if allow_overflow_end or n <= prefer_bruteforce_limit:
        total, played, max_step, _, _ = simulate_bruteforce(
            bricks, moves, allow_overflow_end=allow_overflow_end
        )
        return total, played, max_step
    return simulate_fast(bricks, moves)


def baseline_oracle(in_text):
    """Fast independent Python baseline that produces valid moves for out/*.out."""
    n, k, bricks = parse_input(in_text)
    s = 14
    g = [0] * (24 * s)
    heights = [0] * 14
    out_lines = []
    for a, b, c in bricks:
        rots = ((a, b, c),) if (a == b == c) else ((a, b, c), (c, a, b), (b, c, a))
        chosen = None
        min_col = None
        min_h = H + 1
        for cc in range(2, 12):
            hc = heights[cc]
            if hc + 3 <= H and hc < min_h:
                min_h = hc
                min_col = cc
        if min_col is None:
            break
        if a == b == c:
            chosen = (min_col, 0, a, b, c)
        else:
            for cc in range(2, 12):
                hc = heights[cc]
                if hc + 3 > H:
                    continue
                r0 = 2 + hc
                base = r0 * s + cc
                for r_idx, (t, m, bot) in enumerate(rots):
                    g[base] = bot
                    g[base + s] = m
                    g[base + 2 * s] = t
                    hit = _triggers_fast(g, r0, cc)
                    g[base] = 0
                    g[base + s] = 0
                    g[base + 2 * s] = 0
                    if hit:
                        chosen = (cc, r_idx, t, m, bot)
                        break
                if chosen is not None:
                    break
            if chosen is None:
                chosen = (min_col, 0, a, b, c)
        cc, r_idx, t, m, bot = chosen
        hc = heights[cc]
        r0 = 2 + hc
        base = r0 * s + cc
        g[base] = bot
        g[base + s] = m
        g[base + 2 * s] = t
        heights[cc] = hc + 3
        if _triggers_fast(g, r0, cc):
            _cleanup_fast(g, heights, r0, cc)
        out_lines.append(f"{cc - 1} {r_idx}\n")
    return "".join(out_lines)


def make_game(rng, n, k):
    lines = [f"{n} {k}\n"]
    digits = [str(i) for i in range(1, k + 1)]
    for _ in range(n):
        lines.append(
            rng.choice(digits) + rng.choice(digits) + rng.choice(digits) + "\n"
        )
    return "".join(lines)


def verify_examples():
    n1, k1, b1 = parse_input(SAMPLE_INPUT)
    m1 = parse_output(SAMPLE_OUTPUT, n1)
    s1, p1, st1, log1, ov1 = simulate_bruteforce(b1, m1, trace=True)
    assert s1 == 507 and p1 == 11 and st1 == 4 and not ov1, (s1, p1, st1, ov1)
    assert [row[3] for row in log1] == [9, 246, 108, 144], log1
    s2, p2, st2, _, ov2 = simulate_bruteforce(
        b1, parse_output(SAMPLE_OVERFLOW_OUTPUT, n1), allow_overflow_end=True
    )
    assert s2 == 0 and p2 == 6 and st2 == 0 and ov2, (s2, p2, st2, ov2)
    sf, pf, stf = simulate_fast(b1, m1)
    assert (sf, pf, stf) == (s1, p1, st1), (sf, pf, stf)
    return log1


def print_sample_trace():
    log1 = verify_examples()
    total = 0
    for brick_idx, step, lines, sc in log1:
        total += sc
        expr = "+".join(f"{ln}^2" for ln in lines)
        print(f"brick {brick_idx} step {step}: lines={lines} -> ({expr})*{len(lines)}*{step} = {sc}")
    print(f"total score = {total}")


def build_suite():
    verify_examples()
    suite = Suite(
        "BRICKGM",
        baseline_oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    suite.add("02_tiny", "n1_k4_same", "1 4\n444\n")
    suite.add("02_tiny", "n1_k5_diff", "1 5\n531\n")
    suite.add("02_tiny", "n1_k9", "1 9\n987\n")
    suite.add("02_tiny", "n2_k3", "2 3\n123\n321\n")

    suite.add("03_boundary", "k3_n6", "6 3\n123\n231\n312\n132\n213\n321\n")
    suite.add("03_boundary", "k3_n7", "7 3\n123\n231\n312\n132\n213\n321\n121\n")
    suite.add("03_boundary", "k9_n1", "1 9\n191\n")
    suite.add("03_boundary", "k9_n60", make_game(random.Random(301), 60, 9))
    suite.add("03_boundary", "k9_n61", make_game(random.Random(302), 61, 9))
    suite.add("03_boundary", "k3_n60", make_game(random.Random(303), 60, 3))

    suite.add("04_structured", "all_111_k3", "50 3\n" + "111\n" * 50)
    suite.add("04_structured", "all_999_k9", "50 9\n" + "999\n" * 50)
    suite.add("04_structured", "all_123_k3", "100 3\n" + "123\n" * 100)
    suite.add("04_structured", "alt_121_212", "100 3\n" + "121\n212\n" * 50)
    suite.add("04_structured", "cycle_9", "90 9\n" + "".join(f"{(i%9)+1}{((i+1)%9)+1}{((i+2)%9)+1}\n" for i in range(90)))
    suite.add("04_structured", "pairs_k3", "120 3\n" + "112\n223\n331\n" * 40)

    suite.add("05_adversarial", "k9_diverse_200", make_game(random.Random(501), 200, 9))
    suite.add("05_adversarial", "k8_diverse_400", make_game(random.Random(502), 400, 8))
    suite.add("05_adversarial", "k3_chain_burst", "150 3\n" + "112\n221\n122\n211\n331\n133\n" * 25)
    suite.add("05_adversarial", "k9_nomatch_pattern", "80 9\n" + "".join(f"{((i*3)%9)+1}{((i*3+1)%9)+1}{((i*3+2)%9)+1}\n" for i in range(80)))

    def make_random_block(rng, per_seed):
        k = rng.randint(3, 9)
        n = rng.randint(120, 600)
        return make_game(rng, n, k)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_all_k3():
        idx = 0
        for a in (1, 2, 3):
            for b in (1, 2, 3):
                for c in (1, 2, 3):
                    yield f"k3_{a}{b}{c}", f"1 3\n{a}{b}{c}\n"
                    idx += 1

    suite.exhaustive_cases(make_all_k3)

    suite.add("08_max_input", "n333333_k3", make_game(random.Random(80001), MAX_N_K3, 3))
    suite.add("09_max_output", "n333333_all111", f"{MAX_N_K3} 3\n" + "111\n" * MAX_N_K3)

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "  11   5  \n\n211\n  321  \n\n232\n233\n345\n245\n451\n332\n451\n332\n312\n\n",
        raw=True,
    )

    wave = "111\n222\n333\n123\n231\n312\n" * 40 + "111\n" * 20
    suite.add("11_state", "multi_wave_reset", f"260 3\n{wave}")

    suite.add("12_numeric", "k9_n111111", make_game(random.Random(12001), 111111, 9))
    suite.add("12_numeric", "k3_highscore_3000", make_game(random.Random(12002), 3000, 3))

    suite.add("13_long_run", "n333333_k3_s13", make_game(random.Random(13001), MAX_N_K3, 3))

    ext_rng = random.Random(14001)
    ext_lines = [f"{MAX_N_K3} 3\n"]
    pattern = ("112\n", "223\n", "331\n", "121\n", "232\n", "313\n")
    for i in range(MAX_N_K3):
        if i % 3 == 0:
            ext_lines.append(pattern[(i // 3) % len(pattern)])
        else:
            ext_lines.append(
                f"{ext_rng.randint(1,3)}{ext_rng.randint(1,3)}{ext_rng.randint(1,3)}\n"
            )
    suite.add("14_extreme", "n333333_k3_mix", "".join(ext_lines))

    env_text = (
        "00011\t005  \r\n"
        "211\r\n321\r\n232\r\n233\r\n345\r\n"
        "245\r\n451\r\n332\r\n451\r\n332\r\n312"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, raw=True)

    chain_seq = (
        "211\n321\n232\n233\n345\n245\n451\n332\n451\n332\n312\n"
        "122\n211\n344\n433\n511\n155\n233\n322\n455\n544\n"
        "321\n123\n213\n312\n132\n231\n451\n154\n541\n"
    )
    suite.add("16_recursion", "cascade_chain_k5", "30 5\n" + chain_seq)

    suite.add("17_memory", "n333333_k3_s17", make_game(random.Random(17001), MAX_N_K3, 3))

    suite.skip(
        "18_precision",
        "BRICKGM uses exact integer coordinates and integer line-length-squared scores with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "BRICKGM operates on a fixed 10x20 grid with integer colours 1..9 and uses no hash table or key lookup.",
    )

    trap_text = (
        "18 5\n"
        "211\n321\n232\n233\n345\n245\n451\n332\n451\n332\n312\n"
        "123\n231\n312\n451\n541\n145\n321\n"
    )
    suite.add("20_heuristic_trap", "col1_overflow_vs_chain", trap_text)

    report = suite.write()
    print(
        f"wrote BRICKGM suite: level={report['suite_level']} cases={report['case_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )


def verify_batch(pairs_file):
    total_score = 0
    count = 0
    for line in Path(pairs_file).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        in_path, out_path = line.split("\t")
        in_text = Path(in_path).read_text(encoding="utf-8")
        out_text = Path(out_path).read_text(encoding="utf-8")
        sc, played, max_step = verify_pair(in_text, out_text)
        total_score += sc
        count += 1
        print(f"OK {Path(in_path).stem} moves={played} score={sc} maxStep={max_step}")
    print(f"VERIFIED {count} cases total_score={total_score}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", nargs=2, metavar=("IN", "OUT"))
    parser.add_argument("--verify-batch", metavar="PAIRS_TSV")
    parser.add_argument("--verify-examples", action="store_true")
    parser.add_argument("--trace-sample", action="store_true")
    args = parser.parse_args()
    if args.verify:
        in_text = Path(args.verify[0]).read_text(encoding="utf-8")
        out_text = Path(args.verify[1]).read_text(encoding="utf-8")
        sc, played, max_step = verify_pair(in_text, out_text)
        print(f"OK moves={played} score={sc} maxStep={max_step}")
        return 0
    if args.verify_batch:
        verify_batch(args.verify_batch)
        return 0
    if args.verify_examples:
        verify_examples()
        print("examples OK")
        return 0
    if args.trace_sample:
        print_sample_trace()
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
