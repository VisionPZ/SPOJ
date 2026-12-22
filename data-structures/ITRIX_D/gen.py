#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 500
MAX_Q = 100000
MAX_VAL = 1000000
MAX_INPUT_BYTES = 5800011
MAX_OUTPUT_BYTES = 1300000

SAMPLE_INPUT = (
    "5\n"
    "1 2 3 4 5\n"
    "6 7 8 9 0\n"
    "1 2 3 4 5\n"
    "6 7 8 9 0\n"
    "9 1 2 3 4\n"
    "1 1 1 1 1\n"
    "1 1 1 1 1\n"
    "1 1 1 1 1\n"
    "1 1 1 1 1\n"
    "1 1 1 1 1\n"
    "4\n"
    "1 1 1 4 4\n"
    "0 1 1 4 4\n"
    "1 1 1 4 4\n"
    "2 1 1 4 4\n"
)


def parse_case(text):
    tokens = text.split()
    if not tokens:
        return 0, [], [], []
    n = int(tokens[0])
    idx = 1
    grid_x = []
    for _ in range(n):
        row = [int(v) for v in tokens[idx : idx + n]]
        grid_x.append(row)
        idx += n
    grid_y = []
    for _ in range(n):
        row = [int(v) for v in tokens[idx : idx + n]]
        grid_y.append(row)
        idx += n
    q = int(tokens[idx]) if idx < len(tokens) else 0
    idx += 1
    queries = []
    for _ in range(q):
        t = int(tokens[idx])
        x1 = int(tokens[idx + 1])
        y1 = int(tokens[idx + 2])
        x2 = int(tokens[idx + 3])
        y2 = int(tokens[idx + 4])
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        queries.append((t, x1, y1, x2, y2))
        idx += 5
    return n, grid_x, grid_y, queries


def brute_oracle(text):
    n, grid_x, grid_y, queries = parse_case(text)
    if n == 0:
        return ""
    x_arr = [row[:] for row in grid_x]
    y_arr = [row[:] for row in grid_y]
    lines = []
    for t, x1, y1, x2, y2 in queries:
        if t == 0:
            for i in range(x1 - 1, x2):
                rx = x_arr[i]
                ry = y_arr[i]
                for j in range(y1 - 1, y2):
                    rx[j], ry[j] = ry[j], rx[j]
        elif t == 1:
            total = 0
            for i in range(x1 - 1, x2):
                total += sum(x_arr[i][y1 - 1 : y2])
            lines.append(str(total))
        else:
            total = 0
            for i in range(x1 - 1, x2):
                total += sum(y_arr[i][y1 - 1 : y2])
            lines.append(str(total))
    return ("\n".join(lines) + "\n") if lines else ""


def build_prefix(grid, n):
    pref = [[0] * (n + 1)]
    prev = pref[0]
    for i in range(n):
        row = grid[i]
        cur = [0] * (n + 1)
        rs = 0
        for j in range(n):
            rs += row[j]
            cur[j + 1] = prev[j + 1] + rs
        pref.append(cur)
        prev = cur
    return pref


def rect_sum(pref, x1, y1, x2, y2):
    return pref[x2][y2] - pref[x1 - 1][y2] - pref[x2][y1 - 1] + pref[x1 - 1][y1 - 1]


def compressed_oracle(text):
    n, grid_x, grid_y, queries = parse_case(text)
    if n == 0:
        return ""
    pref_x = build_prefix(grid_x, n)
    pref_y = build_prefix(grid_y, n)
    update_rects = []
    seen_updates = {}
    xs_set = {1, n + 1}
    ys_set = {1, n + 1}
    for t, x1, y1, x2, y2 in queries:
        if t == 0:
            rect = (x1, y1, x2, y2)
            if rect not in seen_updates:
                seen_updates[rect] = len(update_rects)
                update_rects.append(rect)
                xs_set.add(x1)
                xs_set.add(x2 + 1)
                ys_set.add(y1)
                ys_set.add(y2 + 1)
    xs = sorted(xs_set)
    ys = sorted(ys_set)
    nx = len(xs) - 1
    ny = len(ys) - 1
    cell_rect = []
    cell_delta = []
    for i in range(nx):
        r0 = xs[i]
        r1 = xs[i + 1] - 1
        row_rect = []
        row_delta = []
        for j in range(ny):
            c0 = ys[j]
            c1 = ys[j + 1] - 1
            row_rect.append((r0, c0, r1, c1))
            sx = rect_sum(pref_x, r0, c0, r1, c1)
            sy = rect_sum(pref_y, r0, c0, r1, c1)
            row_delta.append(sy - sx)
        cell_rect.append(row_rect)
        cell_delta.append(row_delta)

    x_idx = {v: i for i, v in enumerate(xs)}
    y_idx = {v: j for j, v in enumerate(ys)}
    rect_masks = []
    for x1, y1, x2, y2 in update_rects:
        mask = 0
        for i in range(x_idx[x1], x_idx[x2 + 1]):
            base = i * ny
            for j in range(y_idx[y1], y_idx[y2 + 1]):
                mask |= 1 << (base + j)
        rect_masks.append(mask)

    base_cache = {}
    delta_cache = {}
    state = 0
    lines = []
    for t, x1, y1, x2, y2 in queries:
        if t == 0:
            state ^= rect_masks[seen_updates[(x1, y1, x2, y2)]]
            continue
        qrect = (x1, y1, x2, y2)
        if qrect not in base_cache:
            base_cache[qrect] = (
                rect_sum(pref_x, x1, y1, x2, y2),
                rect_sum(pref_y, x1, y1, x2, y2),
            )
        key = (state, qrect)
        if key not in delta_cache:
            shift = 0
            s = state
            while s:
                lsb = s & -s
                bit = lsb.bit_length() - 1
                s ^= lsb
                ci = bit // ny
                cj = bit % ny
                r0, c0, r1, c1 = cell_rect[ci][cj]
                if x1 <= r0 and r1 <= x2 and y1 <= c0 and c1 <= y2:
                    shift += cell_delta[ci][cj]
                else:
                    ix0 = x1 if x1 > r0 else r0
                    ix1 = x2 if x2 < r1 else r1
                    iy0 = y1 if y1 > c0 else c0
                    iy1 = y2 if y2 < c1 else c1
                    if ix0 <= ix1 and iy0 <= iy1:
                        shift += rect_sum(pref_y, ix0, iy0, ix1, iy1) - rect_sum(
                            pref_x, ix0, iy0, ix1, iy1
                        )
            delta_cache[key] = shift
        bx, by = base_cache[qrect]
        shift = delta_cache[key]
        if t == 1:
            lines.append(str(bx + shift))
        else:
            lines.append(str(by - shift))
    return ("\n".join(lines) + "\n") if lines else ""


def oracle(text):
    n, _, _, queries = parse_case(text)
    if n <= 20 and len(queries) <= 400:
        res_brute = brute_oracle(text)
        res_comp = compressed_oracle(text)
        assert res_brute == res_comp, "oracle mismatch"
        return res_brute
    if n <= 50 and len(queries) <= 600:
        return brute_oracle(text)
    return compressed_oracle(text)


def format_case(n, grid_x, grid_y, queries):
    parts = [str(n)]
    for row in grid_x:
        parts.append(" ".join(str(v) for v in row))
    for row in grid_y:
        parts.append(" ".join(str(v) for v in row))
    parts.append(str(len(queries)))
    for t, x1, y1, x2, y2 in queries:
        parts.append(f"{t} {x1} {y1} {x2} {y2}")
    return "\n".join(parts) + "\n"


def format_case_fast(n, row_x_strs, row_y_strs, q_strs):
    parts = [str(n)]
    parts.extend(row_x_strs)
    parts.extend(row_y_strs)
    parts.append(str(len(q_strs)))
    parts.extend(q_strs)
    return "\n".join(parts) + "\n"


def make_random_case(rng, n_lo, n_hi, q_lo, q_hi, val_mode="mixed"):
    n = rng.randint(n_lo, n_hi)
    q = rng.randint(q_lo, q_hi)
    if val_mode == "mixed":
        def pick():
            r = rng.random()
            if r < 0.1:
                return 0
            if r < 0.2:
                return MAX_VAL
            return rng.randint(0, MAX_VAL)
    else:
        def pick():
            return rng.randint(0, MAX_VAL)
    grid_x = [[pick() for _ in range(n)] for _ in range(n)]
    grid_y = [[pick() for _ in range(n)] for _ in range(n)]
    queries = []
    for _ in range(q):
        t = rng.randint(0, 2)
        x1 = rng.randint(1, n)
        x2 = rng.randint(x1, n)
        y1 = rng.randint(1, n)
        y2 = rng.randint(y1, n)
        queries.append((t, x1, y1, x2, y2))
    return format_case(n, grid_x, grid_y, queries)


def make_max_grid_rows(n, mode):
    rx = []
    ry = []
    if mode == "seven_digit":
        for i in range(n):
            base_x = 900000 + (i * 197) % 100000
            base_y = 800000 + (i * 313) % 100000
            rx.append(" ".join(str(base_x + j) for j in range(n)))
            ry.append(" ".join(str(base_y + j) for j in range(n)))
    elif mode == "binary_alt":
        even = " ".join("1" if (j & 1) == 0 else "0" for j in range(n))
        odd = " ".join("0" if (j & 1) == 0 else "1" for j in range(n))
        for i in range(n):
            rx.append(even if (i & 1) == 0 else odd)
            ry.append(odd if (i & 1) == 0 else even)
    elif mode == "max_sum":
        row_x = " ".join("1000000" for _ in range(n))
        row_y = " ".join(str(999000 + (j % 1000)) for j in range(n))
        for _ in range(n):
            rx.append(row_x)
            ry.append(row_y)
    elif mode == "extreme_mix":
        for i in range(n):
            vx = 1000000 if (i & 1) == 0 else 999999
            vy = 999999 if (i & 1) == 0 else 1000000
            rx.append(" ".join(str(vx - (j % 2)) for j in range(n)))
            ry.append(" ".join(str(vy - (j % 2)) for j in range(n)))
    elif mode == "digits":
        for i in range(n):
            rx.append(" ".join(str((i * 7 + j * 3) % 10) for j in range(n)))
            ry.append(" ".join(str((i * 5 + j * 11 + 1) % 10) for j in range(n)))
    return rx, ry


def make_suite():
    suite = Suite(
        "ITRIX_D",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_out = brute_oracle(SAMPLE_INPUT)
    assert sample_out == "80\n16\n80\n", f"bad sample output: {sample_out!r}"
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_q0", format_case(1, [[5]], [[9]], []))
    suite.add("02_tiny", "n1_single_q1", format_case(1, [[5]], [[9]], [(1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "n1_single_q2", format_case(1, [[5]], [[9]], [(2, 1, 1, 1, 1)]))
    suite.add(
        "02_tiny",
        "n1_swap_cycle",
        format_case(
            1,
            [[42]],
            [[7]],
            [
                (1, 1, 1, 1, 1),
                (2, 1, 1, 1, 1),
                (0, 1, 1, 1, 1),
                (1, 1, 1, 1, 1),
                (2, 1, 1, 1, 1),
                (0, 1, 1, 1, 1),
                (1, 1, 1, 1, 1),
                (2, 1, 1, 1, 1),
            ],
        ),
    )
    suite.add(
        "02_tiny",
        "n2_basic",
        format_case(
            2,
            [[1, 2], [3, 4]],
            [[10, 20], [30, 40]],
            [(1, 1, 1, 2, 2), (0, 1, 1, 1, 2), (1, 1, 1, 2, 2), (2, 1, 1, 2, 2)],
        ),
    )

    for label, n in [("n16", 16), ("n17", 17), ("n32", 32), ("n33", 33)]:
        rng = random.Random(1000 + n)
        gx = [[rng.randint(0, 1000) for _ in range(n)] for _ in range(n)]
        gy = [[rng.randint(0, 1000) for _ in range(n)] for _ in range(n)]
        qs = [
            (1, 1, 1, n, n),
            (0, 1, 1, n, n),
            (1, 1, 1, n, n),
            (2, 1, 1, n, n),
            (0, 2, 1, n - 1, n),
            (0, 1, 2, n, n - 1),
            (1, 1, 1, n, n),
            (2, 2, 2, n - 1, n - 1),
            (1, n, n, n, n),
            (2, 1, 1, 1, 1),
        ]
        suite.add("03_boundary", f"leaf_{label}", format_case(n, gx, gy, qs))

    rx_b, ry_b = make_max_grid_rows(500, "digits")
    suite.add(
        "03_boundary",
        "n500_all_updates_empty_out",
        format_case_fast(500, rx_b, ry_b, ["0 1 1 500 500", "0 1 1 250 250", "0 251 251 500 500"]),
    )
    suite.add(
        "03_boundary",
        "n500_corners_and_full",
        format_case_fast(
            500,
            rx_b,
            ry_b,
            [
                "1 1 1 500 500",
                "2 1 1 500 500",
                "0 1 1 1 1",
                "0 500 500 500 500",
                "0 1 500 1 500",
                "0 500 1 500 1",
                "1 1 1 500 500",
                "2 1 1 500 500",
                "1 500 500 500 500",
                "2 1 1 1 1",
            ],
        ),
    )

    eq_x = [[(i * 17 + j * 13) % 1000 for j in range(18)] for i in range(18)]
    suite.add(
        "04_structured",
        "equal_matrices",
        format_case(
            18,
            eq_x,
            [row[:] for row in eq_x],
            [
                (1, 1, 1, 18, 18),
                (0, 3, 4, 15, 16),
                (1, 1, 1, 18, 18),
                (2, 3, 4, 15, 16),
                (0, 1, 1, 18, 18),
                (1, 5, 5, 12, 12),
                (2, 5, 5, 12, 12),
            ],
        ),
    )
    cb_x = [[1000000 if (i + j) % 2 == 0 else 0 for j in range(19)] for i in range(19)]
    cb_y = [[0 if (i + j) % 2 == 0 else 1000000 for j in range(19)] for i in range(19)]
    suite.add(
        "04_structured",
        "checkerboard",
        format_case(
            19,
            cb_x,
            cb_y,
            [
                (1, 1, 1, 19, 19),
                (0, 1, 1, 19, 19),
                (1, 1, 1, 19, 19),
                (2, 1, 1, 19, 19),
                (0, 5, 5, 14, 14),
                (1, 5, 5, 14, 14),
                (2, 5, 5, 14, 14),
                (1, 1, 1, 19, 19),
            ],
        ),
    )
    sorted_x = [[i * 20 + j for j in range(20)] for i in range(20)]
    sorted_y = [[400 - (i * 20 + j) for j in range(20)] for i in range(20)]
    suite.add(
        "04_structured",
        "sorted_vs_reverse",
        format_case(
            20,
            sorted_x,
            sorted_y,
            [
                (1, 1, 1, 20, 20),
                (0, 1, 1, 10, 20),
                (1, 1, 1, 20, 20),
                (0, 1, 1, 20, 10),
                (1, 1, 1, 20, 20),
                (2, 1, 1, 20, 20),
                (0, 6, 6, 15, 15),
                (1, 4, 7, 17, 14),
                (2, 4, 7, 17, 14),
            ],
        ),
    )

    rx_adv, ry_adv = make_max_grid_rows(500, "binary_alt")
    q_half_alt = [f"{i % 3} 9 9 488 488" for i in range(MAX_Q)]
    suite.add("05_adversarial", "half_leaf16_alt", format_case_fast(500, rx_adv, ry_adv, q_half_alt))

    q_half_upd = ["0 9 9 488 488" for _ in range(MAX_Q - 2)]
    q_half_upd.append("1 9 9 488 488")
    q_half_upd.append("2 1 1 500 500")
    suite.add("05_adversarial", "half_leaf16_upd", format_case_fast(500, rx_adv, ry_adv, q_half_upd))

    q_shift = []
    for i in range(MAX_Q):
        if i % 2 == 0:
            q_shift.append(f"{i % 3} 9 9 488 488")
        else:
            q_shift.append(f"{i % 3} 10 10 487 487")
    suite.add("05_adversarial", "shift_leaf16", format_case_fast(500, rx_adv, ry_adv, q_shift))

    q_full_inner = []
    for i in range(MAX_Q):
        if i % 3 == 0:
            q_full_inner.append("0 1 1 500 500")
        elif i % 3 == 1:
            q_full_inner.append("1 2 2 499 499")
        else:
            q_full_inner.append("2 2 2 499 499")
    suite.add("05_adversarial", "full_vs_inner", format_case_fast(500, rx_adv, ry_adv, q_full_inner))

    strip_rects = [
        (9, 1, 9, 500),
        (1, 9, 500, 9),
        (250, 1, 250, 500),
        (1, 250, 500, 250),
        (488, 1, 488, 500),
        (1, 488, 500, 488),
    ]
    q_strips = []
    for i in range(MAX_Q):
        r = strip_rects[i % len(strip_rects)]
        q_strips.append(f"{i % 3} {r[0]} {r[1]} {r[2]} {r[3]}")
    suite.add("05_adversarial", "thin_strips", format_case_fast(500, rx_adv, ry_adv, q_strips))

    def random_block(rng, _per_seed):
        idx = rng.randint(0, 10**9) % 4
        if idx == 0:
            return make_random_case(rng, 1, 10, 1, 150, "mixed")
        if idx == 1:
            return make_random_case(rng, 11, 20, 100, 300, "mixed")
        if idx == 2:
            return make_random_case(rng, 16, 20, 200, 380, "uniform")
        return make_random_case(rng, 21, 40, 150, 400, "mixed")

    suite.random_cases(random_block, seeds=36, per_seed=1)

    ex_rects_2 = [
        (x1, y1, x2, y2)
        for x1 in (1, 2)
        for x2 in range(x1, 3)
        for y1 in (1, 2)
        for y2 in range(y1, 3)
    ]
    ex_qs_2 = []
    for r in ex_rects_2:
        ex_qs_2.append((0, *r))
        for q in ex_rects_2:
            ex_qs_2.append((1, *q))
            ex_qs_2.append((2, *q))
    suite.add(
        "07_exhaustive",
        "n2_all_rectangles",
        format_case(2, [[1, 3], [5, 7]], [[2, 4], [6, 8]], ex_qs_2),
    )

    ex_rects_3 = [
        (x1, y1, x2, y2)
        for x1 in (1, 2, 3)
        for x2 in range(x1, 4)
        for y1 in (1, 2, 3)
        for y2 in range(y1, 4)
    ]
    ex_qs_3 = []
    for i, r in enumerate(ex_rects_3):
        ex_qs_3.append((0, *r))
        ex_qs_3.append((1, *ex_rects_3[(i * 7 + 3) % len(ex_rects_3)]))
        ex_qs_3.append((2, *ex_rects_3[(i * 11 + 5) % len(ex_rects_3)]))
    suite.add(
        "07_exhaustive",
        "n3_all_rectangles",
        format_case(
            3,
            [[10, 20, 30], [40, 50, 60], [70, 80, 90]],
            [[900, 800, 700], [600, 500, 400], [300, 200, 100]],
            ex_qs_3,
        ),
    )

    rx_max, ry_max = make_max_grid_rows(500, "seven_digit")
    q_max_in = []
    for i in range(MAX_Q):
        if i % 4 == 0:
            q_max_in.append("0 100 100 499 499")
        elif i % 4 == 1:
            q_max_in.append("1 100 100 500 500")
        elif i % 4 == 2:
            q_max_in.append("0 101 101 498 498")
        else:
            q_max_in.append("2 100 100 500 500")
    max_in_text = format_case_fast(500, rx_max, ry_max, q_max_in)
    assert len(max_in_text.encode("utf-8")) >= MAX_INPUT_BYTES * 9 // 10
    suite.add("08_max_input", "n500_q100k_7digit", max_in_text)

    rx_out, ry_out = make_max_grid_rows(500, "max_sum")
    q_max_out = [f"{1 if i % 2 == 0 else 2} 1 1 500 500" for i in range(MAX_Q)]
    max_out_text = format_case_fast(500, rx_out, ry_out, q_max_out)
    max_out_exp = compressed_oracle(max_out_text)
    assert len(max_out_exp.encode("utf-8")) == MAX_OUTPUT_BYTES
    suite.add("09_max_output", "n500_q100k_12digit", max_out_text, expected=max_out_exp)

    fmt_text = (
        "\n  3  \n\n"
        " 1   2    3 \n"
        "  4  5  6\n\n"
        "7   8   9   \n\n"
        " 9   8  7\n"
        "6  5   4\n"
        "   3 2 1 \n\n"
        "  4  \n"
        "  1   1 1  2 2 \n\n"
        " 0  1 2 3 3\n"
        "  1 1 1 3 3 \n"
        "2  1  1   3  3\n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", fmt_text)

    state_qs = []
    for _ in range(10):
        state_qs.extend([
            (0, 1, 1, 17, 17),
            (0, 3, 4, 15, 16),
            (1, 1, 1, 17, 17),
            (2, 1, 1, 17, 17),
            (0, 3, 4, 15, 16),
            (0, 1, 1, 17, 17),
            (1, 1, 1, 17, 17),
            (2, 1, 1, 17, 17),
        ])
    rng_s = random.Random(202611)
    sx = [[rng_s.randint(0, MAX_VAL) for _ in range(17)] for _ in range(17)]
    sy = [[rng_s.randint(0, MAX_VAL) for _ in range(17)] for _ in range(17)]
    suite.add("11_state", "repeated_parity_cancellation", format_case(17, sx, sy, state_qs))

    suite.add(
        "12_numeric",
        "all_zero",
        format_case(
            16,
            [[0] * 16 for _ in range(16)],
            [[0] * 16 for _ in range(16)],
            [(1, 1, 1, 16, 16), (0, 2, 2, 15, 15), (1, 2, 2, 15, 15), (2, 1, 1, 16, 16)],
        ),
    )
    suite.add(
        "12_numeric",
        "max_contrast_overflow_int32",
        format_case(
            50,
            [[MAX_VAL] * 50 for _ in range(50)],
            [[0] * 50 for _ in range(50)],
            [
                (1, 1, 1, 50, 50),
                (2, 1, 1, 50, 50),
                (0, 1, 1, 50, 50),
                (1, 1, 1, 50, 50),
                (2, 1, 1, 50, 50),
                (0, 10, 10, 40, 40),
                (1, 1, 1, 50, 50),
                (2, 1, 1, 50, 50),
            ],
        ),
    )

    cycle_rects = [
        (1, 1, 500, 500),
        (9, 9, 488, 488),
        (1, 1, 250, 250),
        (251, 251, 500, 500),
        (16, 16, 480, 480),
        (17, 1, 499, 17),
        (1, 481, 500, 500),
        (100, 100, 400, 400),
    ]
    q_long = []
    for i in range(MAX_Q):
        r = cycle_rects[i % len(cycle_rects)]
        t = i % 3
        q_long.append(f"{t} {r[0]} {r[1]} {r[2]} {r[3]}")
    suite.add("13_long_run", "n500_q100k_cycle8", format_case_fast(500, rx_adv, ry_adv, q_long))

    rx_ext, ry_ext = make_max_grid_rows(500, "extreme_mix")
    q_ext = []
    for i in range(MAX_Q):
        if i % 10 == 0:
            q_ext.append("0 109 109 488 488")
        elif i % 2 == 0:
            q_ext.append("1 100 100 500 500")
        else:
            q_ext.append("2 100 100 500 500")
    ext_text = format_case_fast(500, rx_ext, ry_ext, q_ext)
    ext_exp = compressed_oracle(ext_text)
    suite.add("14_extreme", "n500_q100k_max_mixed", ext_text, expected=ext_exp)

    env_text = (
        "003\t \r\n"
        "00001\t00002\t0001000000 \r\n"
        "00000\t00005\t00006\r\n"
        "00007\t00008\t00009 \r\n"
        "00010\t00020\t00030\r\n"
        "00040\t00050\t00060 \r\n"
        "00070\t00080\t00090\r\n"
        "004\r\n"
        "01\t01\t01\t03\t03 \r\n"
        "00\t01\t02\t03\t03\r\n"
        "01\t01\t01\t03\t03 \r\n"
        "02\t01\t02\t02\t03"
    )
    env_exp = brute_oracle(env_text.replace("\r\n", "\n"))
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected=env_exp, raw=True)

    suite.skip(
        "16_recursion",
        "Grid size N <= 500 fixes quadtree depth at five levels with no recursive input structure",
    )

    rx_mem, ry_mem = make_max_grid_rows(500, "seven_digit")
    q_mem = [f"{i % 3} {1 + (i % 10)} {1 + (i % 10)} {500 - (i % 10)} {500 - (i % 10)}" for i in range(600)]
    suite.add("17_memory", "n500_full_7digit_alloc", format_case_fast(500, rx_mem, ry_mem, q_mem))

    suite.skip(
        "18_precision",
        "All values and outputs are exact integers up to 2.5e11 with no floating-point arithmetic",
    )
    suite.skip(
        "19_collision",
        "Problem indexes dense 1..N x 1..N coordinates directly and requires no hashing or keys",
    )

    rng_t = random.Random(202620)
    tx = [[rng_t.randint(0, 100000) for _ in range(34)] for _ in range(34)]
    ty = [[rng_t.randint(0, 100000) for _ in range(34)] for _ in range(34)]
    trap_qs = [
        (0, 1, 1, 16, 16),
        (0, 1, 1, 15, 16),
        (1, 1, 1, 16, 16),
        (0, 1, 1, 32, 32),
        (0, 5, 1, 16, 16),
        (0, 1, 5, 16, 16),
        (1, 5, 5, 16, 16),
        (2, 1, 1, 32, 32),
        (0, 1, 1, 34, 34),
        (0, 3, 2, 14, 15),
        (0, 2, 3, 15, 14),
        (1, 1, 1, 34, 34),
        (2, 1, 1, 34, 34),
        (1, 1, 1, 16, 16),
        (2, 1, 1, 16, 16),
    ]
    suite.add("20_heuristic_trap", "overlapping_complement_parity", format_case(34, tx, ty, trap_qs))

    report = suite.write()
    total = report["total_input_bytes"] + report["total_output_bytes"]
    print(
        f"ITRIX_D suite level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']} "
        f"max_out={report['max_output_bytes']} total={total}"
    )


if __name__ == "__main__":
    make_suite()
