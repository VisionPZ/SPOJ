#!/usr/bin/env python3
import heapq
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COORD = 1_000_000_000
MAX_T = 20
MAX_N = 10_000
MAX_INPUT_BYTES = 3 + MAX_T * (6 + 22 + (MAX_N - 1) * 21)
MAX_OUTPUT_BYTES = MAX_T * 4


def solve_board_oracle(points):
    heap = []
    seen = set()
    for coord_x, coord_y in points:
        diag = coord_y - coord_x
        assert diag not in seen, f"duplicate diagonal {diag}"
        seen.add(diag)
        moves = coord_x if coord_x < coord_y else coord_y
        heapq.heappush(heap, (-diag, moves))
    nim_sum = 0
    rank = 1
    while heap:
        _, moves = heapq.heappop(heap)
        if rank & 1:
            nim_sum ^= moves
        rank += 1
    return nim_sum != 0


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(case_count):
        checker_count = int(tokens[pos])
        pos += 1
        points = []
        for _ in range(checker_count):
            coord_x = int(tokens[pos])
            coord_y = int(tokens[pos + 1])
            pos += 2
            points.append((coord_x, coord_y))
        out.append("Yes" if solve_board_oracle(points) else "No")
    return "\n".join(out) + "\n"


def brute_win(points):
    ordered = sorted(points, key=lambda pt: pt[1] - pt[0])

    @lru_cache(maxsize=None)
    def can_win(state):
        count = len(state)
        for idx in range(count):
            cur_x, cur_y = state[idx]
            limit = cur_x if cur_x < cur_y else cur_y
            for step in range(1, limit + 1):
                nxt = list(state)
                nxt[idx] = (cur_x - step, cur_y - step)
                if idx + 1 < count:
                    up_x, up_y = nxt[idx + 1]
                    nxt[idx + 1] = (up_x + step, up_y + step)
                if not can_win(tuple(nxt)):
                    return True
        return False

    return can_win(tuple(ordered))


def self_check():
    sample_pts = [(1, 0), (1, 2), (2, 5), (4, 2), (4, 4)]
    assert solve_board_oracle(sample_pts) is True
    assert solve_board_oracle([(0, 0)]) is False
    assert solve_board_oracle([(1, 1)]) is True
    assert solve_board_oracle([(0, 1), (1, 1)]) is False
    assert solve_board_oracle([(1, 0), (1, 1)]) is True
    assert solve_board_oracle([(2, 2), (5, 6), (2, 4)]) is False
    rng = random.Random(4242)
    for _ in range(40):
        count = rng.randint(1, 3)
        used = set()
        pts = []
        while len(pts) < count:
            px = rng.randint(0, 3)
            py = rng.randint(0, 3)
            if py - px not in used:
                used.add(py - px)
                pts.append((px, py))
        assert solve_board_oracle(pts) == brute_win(pts), pts


def point_from_diag_moves(diag, moves):
    if diag >= 0:
        return (moves, moves + diag)
    return (moves - diag, moves)


def fmt_cases(cases, sep="\n", line_end="\n"):
    lines = [str(len(cases))]
    for pts in cases:
        lines.append(str(len(pts)))
        for coord_x, coord_y in pts:
            lines.append(f"{coord_x} {coord_y}")
    return (sep.join(lines) if sep != "\n" else line_end.join(lines)) + line_end


def make_distinct_near_max(count, start_diag, force_win=True):
    pts = []
    for idx in range(count):
        diag = start_diag + idx
        if diag >= 0:
            coord_y = MAX_COORD
            coord_x = MAX_COORD - diag
        else:
            coord_x = MAX_COORD
            coord_y = MAX_COORD + diag
        pts.append((coord_x, coord_y))
    if force_win and not solve_board_oracle(pts):
        diag_hi = start_diag + count - 1
        if diag_hi >= 0:
            pts[-1] = (MAX_COORD - diag_hi - 1, MAX_COORD - 1)
        else:
            pts[-1] = (MAX_COORD - 1, MAX_COORD + diag_hi - 1)
    return pts


def make_distinct_random(rng, count, diag_lo, diag_hi, max_moves):
    span = diag_hi - diag_lo + 1
    if span <= count * 4:
        diags = rng.sample(range(diag_lo, diag_hi + 1), count)
    else:
        seen = set()
        diags = []
        while len(diags) < count:
            val = rng.randint(diag_lo, diag_hi)
            if val not in seen:
                seen.add(val)
                diags.append(val)
    pts = []
    for diag in diags:
        cap = MAX_COORD - abs(diag)
        hi = min(cap, max_moves)
        moves = rng.randint(0, hi)
        pts.append(point_from_diag_moves(diag, moves))
    return pts


def build_suite():
    self_check()
    suite = Suite(
        code="INS14J",
        oracle=oracle,
        root=ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "1\n5\n1 0\n1 2\n2 5\n4 2\n4 4\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "single_zero", fmt_cases([[(0, 0)]]))
    suite.add("02_tiny", "single_axis_x", fmt_cases([[(7, 0)]]))
    suite.add("02_tiny", "single_axis_y", fmt_cases([[(0, 7)]]))
    suite.add("02_tiny", "single_one", fmt_cases([[(1, 1)]]))
    suite.add("02_tiny", "pair_zero_high", fmt_cases([[(0, 1), (5, 5)]]))
    suite.add("02_tiny", "pair_pos_high", fmt_cases([[(1, 2), (5, 5)]]))
    suite.add("02_tiny", "triple_cancel", fmt_cases([[(2, 2), (5, 6), (2, 4)]]))
    suite.add("02_tiny", "triple_win", fmt_cases([[(2, 2), (5, 6), (3, 5)]]))

    suite.add("03_boundary", "all_axes_zeros", fmt_cases([
        [point_from_diag_moves(d, 0) for d in range(-50, 50)]
    ]))
    suite.add("03_boundary", "extreme_diags_pair", fmt_cases([
        [(MAX_COORD, 0), (0, MAX_COORD)],
        [(MAX_COORD, 1), (0, MAX_COORD)],
        [(MAX_COORD, 0), (1, MAX_COORD)],
        [(MAX_COORD, 1), (1, MAX_COORD)],
    ]))
    suite.add("03_boundary", "max_n_single_high", fmt_cases([
        [point_from_diag_moves(d, 0) for d in range(-MAX_N + 1, 0)] + [(MAX_COORD, MAX_COORD)]
    ]))
    suite.add("03_boundary", "max_n_single_low", fmt_cases([
        [(MAX_COORD - 1, MAX_COORD - 1)] + [point_from_diag_moves(d + 1, 0) for d in range(MAX_N - 1)]
    ]))
    suite.add("03_boundary", "max_n_single_even", fmt_cases([
        [point_from_diag_moves(d, 0) for d in range(-MAX_N + 2, 0)] + [(MAX_COORD - 1, MAX_COORD), (0, MAX_COORD)]
    ]))
    suite.add("03_boundary", "single_max_coord", fmt_cases([[(MAX_COORD, MAX_COORD)]]))

    asc_pts = [point_from_diag_moves(d, (d % 17) + 1) for d in range(500)]
    desc_pts = list(reversed(asc_pts))
    alt_zero_odd = [point_from_diag_moves(d, 0 if (500 - 1 - d) % 2 == 0 else d + 10) for d in range(500)]
    alt_zero_even = [point_from_diag_moves(d, d + 10 if (500 - 1 - d) % 2 == 0 else 0) for d in range(500)]
    equal_odds = [point_from_diag_moves(d, 77 if (400 - 1 - d) % 2 == 0 else d * 3) for d in range(400)]
    spaced_pts = [point_from_diag_moves(d * 1000 - 500000, d + 1) for d in range(1000)]
    suite.add("04_structured", "sorted_asc", fmt_cases([asc_pts]))
    suite.add("04_structured", "sorted_desc", fmt_cases([desc_pts]))
    suite.add("04_structured", "only_even_nonzero", fmt_cases([alt_zero_odd]))
    suite.add("04_structured", "only_odd_nonzero", fmt_cases([alt_zero_even]))
    suite.add("04_structured", "equal_odds_even_n", fmt_cases([equal_odds]))
    suite.add("04_structured", "spaced_diags", fmt_cases([spaced_pts]))

    pipe_pts = []
    half = MAX_N // 2
    for idx in range(half):
        pipe_pts.append(point_from_diag_moves(idx, idx + 1))
    for idx in range(half - 1, -1, -1):
        pipe_pts.append(point_from_diag_moves(half + (half - 1 - idx), idx + 1))
    suite.add("05_adversarial", "organ_pipe_max_n", fmt_cases([pipe_pts]))

    cancel_last = []
    running = 0
    for idx in range(MAX_N):
        if idx == MAX_N - 1:
            moves = running
        elif (MAX_N - 1 - idx) % 2 == 0:
            moves = (idx * 2654435761) & 0xFFFF
            running ^= moves
        else:
            moves = 123456 + idx
        cancel_last.append(point_from_diag_moves(idx - 5000, moves))
    flip_last = list(cancel_last)
    flip_last[-1] = point_from_diag_moves(MAX_N - 1 - 5000, running ^ 1)
    flip_high_bit = list(cancel_last)
    flip_high_bit[-1] = point_from_diag_moves(MAX_N - 1 - 5000, running ^ (1 << 29))
    suite.add("05_adversarial", "cancel_on_last_odd", fmt_cases([cancel_last]))
    suite.add("05_adversarial", "flip_lsb_last_odd", fmt_cases([flip_last]))
    suite.add("05_adversarial", "flip_msb_last_odd", fmt_cases([flip_high_bit]))

    shuffled_rev = [point_from_diag_moves(MAX_N - 1 - idx, idx) for idx in range(MAX_N)]
    suite.add("05_adversarial", "reverse_max_n", fmt_cases([shuffled_rev]))

    def make_random_block(rng, per_seed):
        cases = []
        remaining = per_seed
        while remaining > 0 and len(cases) < MAX_T:
            if len(cases) == MAX_T - 1:
                count = remaining
            else:
                cap = min(remaining, 40)
                count = rng.randint(1, cap)
            remaining -= count
            mode = rng.randint(0, 3)
            if mode == 0:
                pts = make_distinct_random(rng, count, -count * 2, count * 2, 10)
            elif mode == 1:
                pts = make_distinct_random(rng, count, -1000, 1000, 1000)
            elif mode == 2:
                pts = make_distinct_random(rng, count, -MAX_COORD, MAX_COORD, MAX_COORD)
            else:
                pts = make_distinct_random(rng, count, -50, 50, 5)
            rng.shuffle(pts)
            cases.append(pts)
        return fmt_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for count in (1, 2):
        if count == 1:
            cases = [[point_from_diag_moves(0, m)] for m in range(5)]
            suite.add("07_exhaustive", "n1_moves_0_to_4", fmt_cases(cases))
        else:
            cases = [
                [point_from_diag_moves(-1, m1), point_from_diag_moves(1, m2)]
                for m1 in range(3)
                for m2 in range(3)
            ]
            suite.add("07_exhaustive", "n2_all_3x3", fmt_cases(cases))

    n3_cases_a = []
    n3_cases_b = []
    for m1 in range(3):
        for m2 in range(3):
            for m3 in range(3):
                pts = [
                    point_from_diag_moves(-2, m1),
                    point_from_diag_moves(0, m2),
                    point_from_diag_moves(2, m3),
                ]
                if len(n3_cases_a) < 20:
                    n3_cases_a.append(pts)
                else:
                    n3_cases_b.append(pts)
    suite.add("07_exhaustive", "n3_all_3x3x3_part1", fmt_cases(n3_cases_a))
    suite.add("07_exhaustive", "n3_all_3x3x3_part2", fmt_cases(n3_cases_b))

    max_in_cases = []
    for case_idx in range(MAX_T):
        start_d = -4999 + case_idx
        pts = make_distinct_near_max(MAX_N, start_d, force_win=True)
        if case_idx % 2 == 1:
            pts.reverse()
        max_in_cases.append(pts)
    suite.add("08_max_input", "max_20x10000_near_1e9", fmt_cases(max_in_cases))

    max_out_cases = [[(idx + 1, idx + 1)] for idx in range(MAX_T)]
    suite.add("09_max_output", "all_20_yes", fmt_cases(max_out_cases))
    all_no_cases = [[(0, idx)] for idx in range(MAX_T)]
    suite.add("09_max_output", "all_20_no", fmt_cases(all_no_cases))

    format_crlf = "2\r\n3\r\n1 0\r\n1 2\r\n2 5\r\n\r\n2\r\n0 1\r\n1 1\r\n"
    format_blanks = "\n\n  2  \n\n  5 \n 1   0 \n 1\t2\n\n 2 5\n4 2\n 4 4 \n\n 1\n 3   3 \n\n"
    format_flat = "3 1 0 0 2 0 1 1 1 1 2 2\n"
    suite.add("10_format", "crlf_and_blank", format_crlf, raw=True, expected=oracle(format_crlf))
    suite.add("10_format", "blanks_and_spaces", format_blanks, raw=True, expected=oracle(format_blanks))
    suite.add("10_format", "single_line_tokens", format_flat, raw=True, expected=oracle(format_flat))

    state_cases = [
        make_distinct_near_max(MAX_N, -5000, force_win=True),
        [(0, 0)],
        [(5, 5)],
        [(0, 1), (1, 1)],
        [(1, 0), (1, 1)],
        [point_from_diag_moves(d, 0) for d in range(MAX_N)],
        [point_from_diag_moves(d, 5 if (999 - 1 - d) % 2 == 0 else 100) for d in range(999)],
        [(1, 0), (1, 2), (2, 5), (4, 2), (4, 4)],
        [(2, 2), (5, 6), (2, 4)],
        make_distinct_near_max(9998, -4000, force_win=False),
    ]
    suite.add("11_state", "mixed_sizes_and_outcomes", fmt_cases(state_cases))

    numeric_cases = [
        [point_from_diag_moves(-MAX_COORD, 0), point_from_diag_moves(MAX_COORD, 0)],
        [point_from_diag_moves(0, (1 << 29) - 1), point_from_diag_moves(1, 0), point_from_diag_moves(2, (1 << 29) - 1)],
        [point_from_diag_moves(0, 1 << 29), point_from_diag_moves(1, 0), point_from_diag_moves(2, (1 << 29) - 1)],
        [point_from_diag_moves(-5, MAX_COORD - 5), point_from_diag_moves(0, 0), point_from_diag_moves(5, MAX_COORD - 5)],
        [point_from_diag_moves(-1, MAX_COORD - 1), point_from_diag_moves(0, 1), point_from_diag_moves(1, MAX_COORD - 2)],
        [point_from_diag_moves(0, (1 << 30) - 73741824)],
        [point_from_diag_moves(-MAX_COORD + 100, 100), point_from_diag_moves(MAX_COORD - 100, 99)],
        [point_from_diag_moves(-MAX_COORD + 100, 99), point_from_diag_moves(MAX_COORD - 100, 99)],
    ]
    suite.add("12_numeric", "int32_span_and_bit_edges", fmt_cases(numeric_cases))

    lr_rng = random.Random(20261222)
    long_run_cases = []
    for _ in range(MAX_T):
        pts = make_distinct_random(lr_rng, MAX_N, -MAX_COORD, MAX_COORD, MAX_COORD)
        lr_rng.shuffle(pts)
        long_run_cases.append(pts)
    suite.add("13_long_run", "shuffled_20x10000", fmt_cases(long_run_cases))

    extreme_cases = []
    for case_idx in range(MAX_T):
        pts = make_distinct_near_max(MAX_N - 2, -4998 + case_idx, force_win=True)
        pts.append((MAX_COORD, 0))
        pts.append((0, MAX_COORD))
        pts[-3] = point_from_diag_moves(
            pts[-3][1] - pts[-3][0],
            min(pts[-3][0], pts[-3][1]),
        )
        if not solve_board_oracle(pts):
            d_hi = pts[-3][1] - pts[-3][0]
            m_hi = min(pts[-3][0], pts[-3][1])
            pts[-3] = point_from_diag_moves(d_hi, m_hi - 1)
        assert solve_board_oracle(pts)
        extreme_cases.append(pts)
    suite.add("14_extreme", "max_n_span_coords_yes", fmt_cases(extreme_cases))

    env_no_nl = "2\n1\n0000000003\t0000000003\n2\n0001 0002\r\n0005 0005"
    env_lead_zero = "  01\t\n\n  00005\r\n0001 0000\n0001 0002\n0002 0005\n0004 0002\n0004 0004   \n"
    suite.add("15_envelope", "no_trailing_newline_tabs_zeros", env_no_nl, raw=True, expected=oracle(env_no_nl))
    suite.add("15_envelope", "leading_zeros_mixed_eol", env_lead_zero, raw=True, expected=oracle(env_lead_zero))

    suite.skip(
        "16_recursion",
        "INS14J places independent checkers on distinct diagonals with no tree, graph, or recursion; sorting uses an iterative flat array.",
    )

    mem_cases = []
    for case_idx in range(MAX_T):
        step = 199999
        pts = [point_from_diag_moves(-999900000 + idx * step + case_idx, (idx * 97) % 100000) for idx in range(MAX_N)]
        mem_cases.append(pts)
    suite.add("17_memory", "max_20x10000_wide_stride", fmt_cases(mem_cases))

    suite.skip(
        "18_precision",
        "INS14J uses only exact integer coordinates and bitwise XOR parity with no floating point arithmetic, division, or rounding.",
    )

    anti_hash_pts_a = [point_from_diag_moves(idx * 65536 - 300000000, idx + 1) for idx in range(5000)]
    anti_hash_pts_b = [point_from_diag_moves(idx * 100003 - 500000000, (idx * 37) % 1000) for idx in range(5000)]
    suite.add("19_collision", "stride_pow2_and_prime", fmt_cases([anti_hash_pts_a, anti_hash_pts_b]))

    trap_cases = [
        [(1, 1), (0, 2)],
        [(2, 2), (0, 3)],
        [(1, 2), (2, 2)],
        [(2, 2), (0, 3), (3, 5)],
        [(3, 3), (0, 4), (2, 5)],
        [(0, 1), (1, 1), (2, 4), (4, 7)],
        [(4, 4), (0, 5), (2, 6), (5, 7)],
        [(1, 0), (1, 1), (2, 3)],
        [(2, 1), (2, 2), (3, 4), (5, 7)],
    ]
    suite.add("20_heuristic_trap", "naive_parity_and_order_traps", fmt_cases(trap_cases))

    suite.write()


if __name__ == "__main__":
    build_suite()
