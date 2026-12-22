#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
import spoj_hardcases

MAX_INPUT_TARGET = 850253
MAX_OUTPUT_TARGET = 741
TWO_PI = 2.0 * math.pi


def parse_input(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        n = int(tokens[pos])
        pos += 1
        circles = []
        for _ in range(n):
            x = int(tokens[pos])
            y = int(tokens[pos + 1])
            r = int(tokens[pos + 2])
            pos += 3
            circles.append((x, y, r))
        cases.append(circles)
    return cases


def format_output(answers):
    return "".join(f"Case #{idx}: {ans}\n" for idx, ans in enumerate(answers, 1))


def format_cases(cases):
    lines = [str(len(cases))]
    for circles in cases:
        lines.append(str(len(circles)))
        for x, y, r in circles:
            lines.append(f"{x} {y} {r}")
    return "\n".join(lines) + "\n"


def dedup_circles(circles):
    counts = {}
    for c in circles:
        counts[c] = counts.get(c, 0) + 1
    return [(x, y, r, w) for (x, y, r), w in counts.items()]


def brute_oracle(circles, eps=0.0):
    items = dedup_circles(circles)
    if len(items) == 1:
        return items[0][3]
    best = 0
    tol = eps + 1e-10
    for i, (xi, yi, ri, wi) in enumerate(items):
        for nx, ny in ((1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)):
            total = 0
            for xk, yk, rk, wk in items:
                if abs(nx * (xk - xi) + ny * (yk - yi) - ri) <= rk + tol:
                    total += wk
            if total > best:
                best = total
        for j in range(i + 1, len(items)):
            xj, yj, rj, _ = items[j]
            dx = xj - xi
            dy = yj - yi
            d = math.hypot(dx, dy)
            if d == 0.0:
                continue
            ux = dx / d
            uy = dy / d
            for rhs in (ri - rj, ri + rj):
                ratio = rhs / d
                if abs(ratio) > 1.0 + 1e-12:
                    continue
                if ratio > 1.0:
                    ratio = 1.0
                elif ratio < -1.0:
                    ratio = -1.0
                sin_val = math.sqrt(max(0.0, 1.0 - ratio * ratio))
                for sgn in (1.0, -1.0):
                    sy = sgn * sin_val
                    nx = ux * ratio - uy * sy
                    ny = uy * ratio + ux * sy
                    total = 0
                    for xk, yk, rk, wk in items:
                        if abs(nx * (xk - xi) + ny * (yk - yi) - ri) <= rk + tol:
                            total += wk
                    if total > best:
                        best = total
    return best


def sweep_oracle(circles, eps=0.0):
    items = dedup_circles(circles)
    n = len(items)
    if n == 1:
        return items[0][3]
    best = 0
    ang_eps = 1e-11
    for i in range(n):
        xi, yi, ri, wi = items[i]
        re_i = ri + eps
        base = wi
        events = []
        for j in range(n):
            if j == i:
                continue
            xj, yj, rj, wj = items[j]
            re_j = rj + eps
            dx = xj - xi
            dy = yj - yi
            dist_sq = dx * dx + dy * dy
            if dist_sq == 0:
                if re_j >= re_i:
                    base += wj
                continue
            d = math.sqrt(dist_sq)
            diff = re_i - re_j
            if diff > d + 1e-12:
                continue
            if diff < -d - 1e-12:
                base += wj
                continue
            ang = math.atan2(dy, dx)
            ratio_lo = diff / d
            if ratio_lo >= 1.0:
                a1 = 0.0
            elif ratio_lo <= -1.0:
                base += wj
                continue
            else:
                a1 = math.acos(ratio_lo)
            rsum = re_i + re_j
            if rsum >= d - 1e-12:
                segs = [(ang - a1 - ang_eps, ang + a1 + ang_eps)]
            else:
                a2 = math.acos(rsum / d)
                segs = [
                    (ang - a1 - ang_eps, ang - a2 + ang_eps),
                    (ang + a2 - ang_eps, ang + a1 + ang_eps),
                ]
            for lo, hi in segs:
                if hi - lo >= TWO_PI - 1e-12:
                    base += wj
                    continue
                lo_n = lo % TWO_PI
                hi_n = hi % TWO_PI
                if lo_n <= hi_n:
                    events.append((lo_n, 0, wj))
                    events.append((hi_n, 1, wj))
                else:
                    base += wj
                    events.append((hi_n, 1, wj))
                    events.append((lo_n, 0, wj))
        if base > best:
            best = base
        if events:
            events.sort()
            active = base
            for _, kind, wj in events:
                if kind == 0:
                    active += wj
                    if active > best:
                        best = active
                else:
                    active -= wj
    return best


def oracle(text):
    cases = parse_input(text)
    answers = []
    for circles in cases:
        ans = sweep_oracle(circles, eps=0.0)
        if len(circles) <= 30:
            alt = brute_oracle(circles, eps=0.0)
            assert ans == alt, f"oracle mismatch sweep={ans} brute={alt} for {circles}"
        answers.append(ans)
    return format_output(answers)


def is_stable(circles):
    base = brute_oracle(circles, eps=0.0)
    wide = brute_oracle(circles, eps=1e-5)
    return base == wide


def make_stable_random_case(rng, n, coord_lo, coord_hi, r_lo, r_hi):
    for _ in range(50):
        circles = [
            (rng.randint(coord_lo, coord_hi), rng.randint(coord_lo, coord_hi), rng.randint(r_lo, r_hi))
            for _ in range(n)
        ]
        if n <= 35:
            if is_stable(circles):
                return circles
        else:
            return circles
    return circles


def make_disjoint_base(rng, count, r_lo, r_hi, bound):
    circles = []
    attempts = 0
    while len(circles) < count and attempts < count * 80:
        attempts += 1
        x = rng.randint(-bound, bound)
        y = rng.randint(-bound, bound)
        r = rng.randint(r_lo, r_hi)
        ok = True
        for cx, cy, cr in circles:
            dx = x - cx
            dy = y - cy
            min_d = r + cr + 1
            if dx * dx + dy * dy <= min_d * min_d:
                ok = False
                break
        if ok:
            circles.append((x, y, r))
    return circles


def make_heuristic_trap():
    circles = [
        (0, 0, 1),
        (20, 0, 1),
        (10, 4, 3),
        (10, -4, 3),
        (5, 10, 2),
        (15, 10, 2),
    ]
    assert is_stable(circles)
    return circles


def make_center_line_trap():
    circles = [
        (0, 0, 1),
        (10, 2, 1),
        (20, 0, 1),
        (30, 2, 1),
        (40, 0, 1),
        (50, 2, 1),
        (60, 0, 1),
        (70, 2, 1),
    ]
    assert is_stable(circles)
    return circles


def make_strict_tangent_trap():
    circles = [
        (0, 0, 1),
        (20, 0, 1),
        (10, 3, 2),
        (30, 3, 2),
        (-10, -1, 2),
        (40, -1, 2),
    ]
    assert is_stable(circles)
    return circles


def main():
    suite = spoj_hardcases.Suite(
        "FNINJA",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_text = (
        "2\n"
        "4\n"
        "-2 5 1\n"
        "5 5 1\n"
        "-3 2 1\n"
        "0 1 1\n"
        "4\n"
        "-4 5 1\n"
        "3 2 1\n"
        "-5 3 1\n"
        "4 -3 1\n"
    )
    sample_cases = parse_input(sample_text)
    for c in sample_cases:
        assert is_stable(c)
    suite.sample(sample_text)

    suite.add("02_tiny", "single_origin", format_cases([[(0, 0, 1)]]))
    suite.add("02_tiny", "single_extreme", format_cases([[(-1000, 1000, 1000)]]))
    suite.add("02_tiny", "pair_identical", format_cases([[(5, -5, 10), (5, -5, 10)]]))
    suite.add("02_tiny", "pair_concentric", format_cases([[(0, 0, 5), (0, 0, 10)]]))
    suite.add("02_tiny", "pair_nested", format_cases([[(0, 0, 20), (3, 4, 5)]]))
    suite.add("02_tiny", "pair_overlap", format_cases([[(0, 0, 5), (6, 0, 5)]]))
    suite.add("02_tiny", "pair_disjoint", format_cases([[(-50, 0, 3), (50, 0, 4)]]))
    suite.add("02_tiny", "pair_ext_tangent", format_cases([[(0, 0, 3), (7, 0, 4)]]))
    suite.add("02_tiny", "pair_int_tangent", format_cases([[(0, 0, 10), (4, 0, 6)]]))
    suite.add("02_tiny", "triple_all_same", format_cases([[(7, 8, 9), (7, 8, 9), (7, 8, 9)]]))

    all_corner_cases = [
        [(-1000, -1000, 1), (1000, -1000, 1), (-1000, 1000, 1), (1000, 1000, 1)],
        [(-1000, -1000, 1000), (1000, 1000, 1000), (-1000, 1000, 1), (1000, -1000, 1)],
    ]
    suite.add("03_boundary", "corners", format_cases(all_corner_cases))
    suite.add(
        "03_boundary",
        "fifty_single",
        format_cases([[(i * 30 - 750, i * 20 - 500, i + 1)] for i in range(50)]),
        expected=format_output([1] * 50),
    )
    suite.add(
        "03_boundary",
        "max_n_identical",
        format_cases([[(1000, -1000, 1000)] * 1000]),
        expected=format_output([1000]),
    )
    suite.add(
        "03_boundary",
        "max_n_collinear_r1",
        format_cases([[(i * 2 - 1000, 0, 1) for i in range(1000)]]),
        expected=format_output([1000]),
    )

    collinear_h = [(i * 5 - 100, 7, 1) for i in range(40)]
    collinear_v = [(-12, i * 5 - 100, 1) for i in range(40)]
    collinear_d = [(i * 3 - 60, i * 4 - 80, 1) for i in range(40)]
    concentric_stack = [(10, -20, i + 1) for i in range(50)]
    tangent_to_axis = [(i * 10 - 200, i + 1, i + 1) for i in range(40)]
    ring = [(round(500 * math.cos(TWO_PI * i / 36)), round(500 * math.sin(TWO_PI * i / 36)), 5) for i in range(36)]
    duplicates_mix = [(0, 0, 1)] * 25 + [(100, 0, 1)] * 20 + [(0, 100, 1)] * 15
    suite.add(
        "04_structured",
        "families",
        format_cases([collinear_h, collinear_v, collinear_d, concentric_stack, tangent_to_axis, ring, duplicates_mix]),
    )
    grid_8x8 = [(ix * 30 - 105, iy * 30 - 105, 1) for ix in range(8) for iy in range(8)]
    suite.add("04_structured", "grid_8x8", format_cases([grid_8x8]))

    adv_rng = random.Random(20269999)
    adv_grid_32 = [((idx % 32) * 60 - 930, (idx // 32) * 60 - 930, 1) for idx in range(1000)]
    adv_grid_ans = sweep_oracle(adv_grid_32, eps=0.0)
    suite.add("05_adversarial", "grid_1000_disjoint", format_cases([adv_grid_32]), expected=format_output([adv_grid_ans]))
    adv_small = make_disjoint_base(adv_rng, 250, 1, 15, 950)
    adv_small_ans = sweep_oracle(adv_small, eps=0.0)
    suite.add("05_adversarial", "random_250_disjoint", format_cases([adv_small]), expected=format_output([adv_small_ans]))
    adv_mix = [(0, 0, 1000)] + [(i * 5 - 500, 0, 1) for i in range(200)] + [(0, i * 5 - 500, 2) for i in range(200)]
    adv_mix_ans = sweep_oracle(adv_mix, eps=0.0)
    suite.add("05_adversarial", "huge_plus_cross", format_cases([adv_mix]), expected=format_output([adv_mix_ans]))
    adv_near_tie = [(i * 20 - 400, 0, 1) for i in range(41)] + [(i * 20 - 400, 50, 1) for i in range(40)] + [(0, i * 20 - 400, 1) for i in range(41)]
    adv_near_tie_ans = sweep_oracle(adv_near_tie, eps=0.0)
    suite.add("05_adversarial", "near_tie_cross", format_cases([adv_near_tie]), expected=format_output([adv_near_tie_ans]))

    def make_random_block(rng, per_seed):
        cases = []
        mode = rng.randint(0, 4)
        if mode == 0:
            for _ in range(4):
                n = rng.randint(1, 25)
                cases.append(make_stable_random_case(rng, n, -50, 50, 1, 10))
        elif mode == 1:
            for _ in range(3):
                n = rng.randint(5, 30)
                cases.append(make_stable_random_case(rng, n, -1000, 1000, 1, 200))
        elif mode == 2:
            for _ in range(3):
                n = rng.randint(5, 30)
                cases.append(make_stable_random_case(rng, n, -100, 100, 1, 5))
        elif mode == 3:
            for _ in range(2):
                n = rng.randint(10, 35)
                cases.append(make_stable_random_case(rng, n, -1000, 1000, 1, 1000))
        else:
            for _ in range(2):
                n = rng.randint(10, 30)
                cases.append(make_stable_random_case(rng, n, -20, 20, 1, 3))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=36, per_seed=4)

    exh_cases = []
    for x2 in range(-2, 3):
        for y2 in range(-2, 3):
            for r2 in (1, 2):
                exh_cases.append([(0, 0, 1), (x2, y2, r2)])
    for x3 in (-4, 0, 4):
        for y3 in (-3, 0, 3):
            exh_cases.append([(-4, 0, 1), (4, 0, 1), (x3, y3, 1)])
    suite.add("07_exhaustive", "small_pairs_triples", format_cases(exh_cases))

    max_in_case = [(-1000, -1000, 1000) if i % 2 == 0 else (-1000, 1000, 1000) for i in range(1000)]
    suite.add(
        "08_max_input",
        "fifty_by_1000_wide",
        format_cases([max_in_case] * 50),
        expected=format_output([1000] * 50),
    )

    max_out_cases = [
        [(i * 2 - 1000, k * 10 - 250, 1) for i in range(1000)]
        for k in range(50)
    ]
    suite.add(
        "09_max_output",
        "fifty_by_1000_ans1000",
        format_cases(max_out_cases),
        expected=format_output([1000] * 50),
    )

    fmt_text = (
        "\n  3  \n\n"
        "  4\n"
        " -2   5   1 \n"
        "  5   5   1\n\n"
        " -3   2   1\n"
        "  0   1   1\n\n"
        "  1\n"
        "  0   0  10\n"
        "  2\n"
        "  10  10  1\n"
        "  10  10  2\n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_text)

    state_a = [(0, 0, 1), (10, 0, 1), (20, 0, 1), (0, 10, 1)]
    state_b = [(i * 5 - 100, i * 5 - 100, 2) for i in range(40)]
    state_c = [(5, 5, 10)]
    state_d = [(-10, -10, 1), (-10, 10, 1), (10, -10, 1), (10, 10, 1)]
    state_cases = [state_a, state_b, state_c, state_d] * 5
    suite.add("11_state", "repeated_mixed", format_cases(state_cases))

    num_cases = [
        [(-1000, -1000, 1), (1000, 1000, 1), (-1000, 1000, 1000), (1000, -1000, 1000)],
        [(-1000, -1000, 1000), (1000, 1000, 1000), (0, 0, 1), (1, 1, 1)],
        [(-999, -999, 1000), (999, 999, 1000), (-999, 999, 999), (999, -999, 999)],
        [(-1000, 0, 1000), (1000, 0, 1000), (0, 1000, 1), (0, -1000, 1)],
    ]
    suite.add("12_numeric", "extremes", format_cases(num_cases))

    long_base = [((idx % 32) * 58 - 900, (idx // 32) * 58 - 900, 1) for idx in range(1000)]
    long_base_ans = sweep_oracle(long_base, eps=0.0)
    long_cases = []
    for k in range(50):
        ox = (k % 10) * 10 - 45
        oy = (k // 10) * 18 - 36
        long_cases.append([(x + ox, y + oy, 1) for x, y, _ in long_base])
    suite.add(
        "13_long_run",
        "fifty_shifted_disjoint_1000",
        format_cases(long_cases),
        expected=format_output([long_base_ans] * 50),
    )

    extreme_cases = []
    for k in range(50):
        pts = [(-1000 + (i * 2), -1000 + ((i + k) % 2) * 2000, 1000) for i in range(1000)]
        extreme_cases.append(pts)
    suite.add(
        "14_extreme",
        "combined_maxima",
        format_cases(extreme_cases),
        expected=format_output([1000] * 50),
    )

    env_cases = [
        "0003  \r\n",
        "0004\t\r\n",
        "-0002\t0005\t0001  \r\n",
        "0005 0005 0001\r\n",
        "-0003\t0002\t0001\r\n",
        "0000 0001 0001\r\n",
        "0001\r\n",
        "-1000\t-1000\t1000\r\n",
        "0002\t\r\n",
        "0000 0000 0005\r\n",
        "0000 0000 0010  ",
    ]
    env_text = "".join(env_cases)
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, expected="Case #1: 3\nCase #2: 1\nCase #3: 2\n", raw=True)

    suite.skip("16_recursion", "Circles on a plane are processed iteratively with no recursive structure.")

    mem_cases = [
        [((idx % 32) * 60 - 930, (idx // 32) * 60 - 930, 1 + (idx % 5)) for idx in range(1000)]
        for _ in range(50)
    ]
    mem_ans = sweep_oracle(mem_cases[0], eps=0.0)
    suite.add(
        "17_memory",
        "fifty_disjoint_varied_r",
        format_cases(mem_cases),
        expected=format_output([mem_ans] * 50),
    )

    prec_cases = [
        [(0, 0, 5), (3, 4, 1), (6, 8, 5), (9, 12, 1)],
        [(0, 0, 10), (1, 0, 9), (2, 0, 8), (3, 0, 7), (4, 0, 6)],
        [(0, 0, 5), (12, 5, 8), (24, 10, 5)],
        [(0, 0, 100), (100, 100, 41), (200, 200, 100)],
        [(0, 0, 1), (1000, 1, 1), (1000, 2, 1), (-1000, 0, 1), (-1000, -1, 1)],
        [(0, 0, 1000), (1000, 999, 1000), (-1000, 999, 1000)],
        [(0, 0, 1), (100, 1, 1), (200, 0, 1), (300, 1, 1), (400, 0, 1)],
    ]
    for pc in prec_cases:
        assert is_stable(pc), f"precision case not stable: {pc}"
    suite.add("18_precision", "near_tangent_pythagorean", format_cases(prec_cases))

    coll_same_angle = [(i * 4, i * 3, 1) for i in range(100)]
    coll_same_angle_ans = sweep_oracle(coll_same_angle, eps=0.0)
    coll_cluster = [(0, 0, 1)] + [(100 + (i % 50) * 10, (i // 50) * 2, 1) for i in range(300)]
    coll_cluster_ans = sweep_oracle(coll_cluster, eps=0.0)
    coll_identical = [(5, 5, 5)] * 400 + [(6, 5, 5)] * 400
    coll_identical_ans = sweep_oracle(coll_identical, eps=0.0)
    suite.add(
        "19_collision",
        "clustered_angles",
        format_cases([coll_same_angle, coll_cluster, coll_identical]),
        expected=format_output([coll_same_angle_ans, coll_cluster_ans, coll_identical_ans]),
    )

    trap_cases = [make_heuristic_trap(), make_center_line_trap(), make_strict_tangent_trap()]
    suite.add("20_heuristic_trap", "tangent_beats_center", format_cases(trap_cases))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
