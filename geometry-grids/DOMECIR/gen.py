#!/usr/bin/env python3
from decimal import Decimal, getcontext
from pathlib import Path
import math
import random
import sys

getcontext().prec = 50

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_1 = """1
1.00 0.00 1.00
"""

SAMPLE_2 = """2
1.00 0.00 1.00
0.00 1.50 0.50
"""

SAMPLE_3 = """3
1.00 0.00 1.00
0.00 1.50 0.50
-0.50 -0.50 1.00
"""


def parse_points(text):
    tokens = text.split()
    count = int(tokens[0])
    points = []
    idx = 1
    for _ in range(count):
        coord_x = Decimal(tokens[idx])
        coord_y = Decimal(tokens[idx + 1])
        coord_z = Decimal(tokens[idx + 2])
        idx += 3
        points.append((coord_x, coord_y, coord_z))
    return points


def oracle_solve_decimals(points):
    by_dist_sq = {}
    for coord_x, coord_y, coord_z in points:
        dist_sq = coord_x * coord_x + coord_y * coord_y
        prev = by_dist_sq.get(dist_sq)
        if prev is None or coord_z > prev:
            by_dist_sq[dist_sq] = coord_z

    ordered = sorted(by_dist_sq.items(), key=lambda item: item[0], reverse=True)
    pareto = []
    max_z = Decimal(-1)
    for dist_sq, coord_z in ordered:
        if coord_z > max_z:
            max_z = coord_z
            pareto.append((dist_sq.sqrt(), coord_z))

    max_dist = pareto[0][0]
    if len(pareto) == 1:
        return Decimal(3) * pareto[0][1], Decimal("1.5") * max_dist

    low = max_dist
    high = Decimal("1.5") * max_dist
    two = Decimal(2)
    three = Decimal(3)

    best_low_dist = pareto[0][0]
    best_low_z = pareto[0][1]
    at_high_val = Decimal(-1)
    at_high_min_d = high
    at_high_max_d = Decimal(-1)
    for dist_val, coord_z in pareto:
        ratio = coord_z / (high - dist_val)
        if ratio > at_high_val:
            at_high_val = ratio
            at_high_min_d = dist_val
            at_high_max_d = dist_val
        elif ratio == at_high_val:
            if dist_val < at_high_min_d:
                at_high_min_d = dist_val
            if dist_val > at_high_max_d:
                at_high_max_d = dist_val

    if three * at_high_max_d >= two * high:
        chosen_r = high
    else:
        for _ in range(110):
            mid = (low + high) / two
            max_ratio = Decimal(-1)
            min_tie_d = mid
            max_tie_d = Decimal(-1)
            tol = None
            for dist_val, coord_z in pareto:
                ratio = coord_z / (mid - dist_val)
                if max_ratio < 0 or ratio > max_ratio:
                    max_ratio = ratio
                    min_tie_d = dist_val
                    max_tie_d = dist_val
                    tol = max_ratio * Decimal("1e-42")
                elif max_ratio - ratio <= tol:
                    if dist_val < min_tie_d:
                        min_tie_d = dist_val
                    if dist_val > max_tie_d:
                        max_tie_d = dist_val
            two_mid = two * mid
            if two_mid < three * min_tie_d:
                low = mid
            elif two_mid > three * max_tie_d:
                high = mid
            else:
                low = mid
                high = mid
                break
        chosen_r = (low + high) / two

    chosen_h = max(chosen_r * coord_z / (chosen_r - dist_val) for dist_val, coord_z in pareto)
    return chosen_h, chosen_r


def oracle(text):
    points = parse_points(text)
    height_val, radius_val = oracle_solve_decimals(points)
    return f"{float(height_val):.3f} {float(radius_val):.3f}\n"


def brute_force_oracle(points):
    reduced = []
    for coord_x, coord_y, coord_z in points:
        dist_val = (coord_x * coord_x + coord_y * coord_y).sqrt()
        reduced.append((dist_val, coord_z))
    best_vol = None
    best_h = None
    best_r = None
    eps = Decimal("1e-35")

    def try_cone(cand_h, cand_r):
        nonlocal best_vol, best_h, best_r
        if cand_h <= 0 or cand_r <= 0:
            return
        for dist_val, coord_z in reduced:
            if dist_val / cand_r + coord_z / cand_h > Decimal(1) + eps:
                return
        vol = cand_r * cand_r * cand_h
        if best_vol is None or vol < best_vol:
            best_vol = vol
            best_h = cand_h
            best_r = cand_r

    for dist_val, coord_z in reduced:
        if dist_val > 0:
            try_cone(Decimal(3) * coord_z, Decimal("1.5") * dist_val)

    for i in range(len(reduced)):
        d1, z1 = reduced[i]
        for j in range(i + 1, len(reduced)):
            d2, z2 = reduced[j]
            if d1 == d2 or z1 == z2:
                continue
            if (d1 - d2) * (z1 - z2) > 0:
                continue
            num = z1 * d2 - z2 * d1
            cand_h = num / (d2 - d1)
            cand_r = num / (z1 - z2)
            try_cone(cand_h, cand_r)

    return best_h, best_r


def verify_oracle_asserts():
    h1, r1 = oracle_solve_decimals(parse_points(SAMPLE_1))
    assert abs(h1 - Decimal("3")) < Decimal("1e-20") and abs(r1 - Decimal("1.5")) < Decimal("1e-20")
    h2, r2 = oracle_solve_decimals(parse_points(SAMPLE_2))
    assert abs(h2 - Decimal("2")) < Decimal("1e-20") and abs(r2 - Decimal("2")) < Decimal("1e-20")
    h3, r3 = oracle_solve_decimals(parse_points(SAMPLE_3))
    assert abs(h3 - Decimal("2")) < Decimal("1e-20") and abs(r3 - Decimal("2")) < Decimal("1e-20")
    test_pts = [
        (Decimal("0"), Decimal("0"), Decimal("1000")),
        (Decimal("1000"), Decimal("0"), Decimal("0.01")),
        (Decimal("200"), Decimal("300"), Decimal("750")),
        (Decimal("700"), Decimal("-200"), Decimal("400")),
    ]
    ho, ro = oracle_solve_decimals(test_pts)
    hb, rb = brute_force_oracle(test_pts)
    assert abs(ho - hb) < Decimal("1e-18") and abs(ro - rb) < Decimal("1e-18")


def fmt_pts(points):
    lines = [str(len(points))]
    for coord_x, coord_y, coord_z in points:
        lines.append(f"{coord_x:.2f} {coord_y:.2f} {coord_z:.2f}")
    return "\n".join(lines) + "\n"


def fmt_scaled(points):
    lines = [str(len(points))]
    for xi, yi, zi in points:
        lines.append(f"{xi / 100:.2f} {yi / 100:.2f} {zi / 100:.2f}")
    return "\n".join(lines) + "\n"


def make_concave_arc(count, scale_x=100000, scale_z=100000, reverse=False, shuffle_seed=None):
    seen_pairs = set()
    pts = []
    for k in range(count):
        angle = (math.pi * 0.499) * (k + 0.5) / count
        xi = int(round(scale_x * math.sin(angle)))
        zi = max(1, int(round(scale_z * math.cos(angle))))
        if xi == 0 and k == count - 1:
            xi = 1
        key = (xi, zi)
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        pts.append((xi, 0, zi))
    if reverse:
        pts.reverse()
    if shuffle_seed is not None:
        rng = random.Random(shuffle_seed)
        rng.shuffle(pts)
    return pts


def make_random_block(rng, per_seed):
    mode = rng.randrange(5)
    pts = []
    if mode == 0:
        for _ in range(per_seed):
            xi = rng.randint(-100000, 100000)
            yi = rng.randint(-100000, 100000)
            zi = rng.randint(1, 100000)
            pts.append((xi, yi, zi))
    elif mode == 1:
        for _ in range(per_seed):
            xi = rng.randint(-100, 100)
            yi = rng.randint(-100, 100)
            zi = rng.randint(1, 100)
            pts.append((xi, yi, zi))
    elif mode == 2:
        for _ in range(per_seed):
            angle = rng.uniform(0.001, math.pi * 0.499)
            rad = rng.uniform(90000, 100000)
            xi = int(round(rad * math.cos(angle)))
            yi = int(round(rad * math.sin(angle)))
            zi = rng.randint(1, 100000)
            if rng.randrange(2):
                xi = -xi
            if rng.randrange(2):
                yi = -yi
            pts.append((xi, yi, zi))
    elif mode == 3:
        for _ in range(per_seed):
            angle = rng.uniform(0.0001, math.pi * 0.4999)
            dist = 99990 * math.sin(angle)
            yaw = rng.uniform(0, 2 * math.pi)
            xi = max(-100000, min(100000, int(round(dist * math.cos(yaw)))))
            yi = max(-100000, min(100000, int(round(dist * math.sin(yaw)))))
            zi = max(1, min(100000, int(round(100000 * math.cos(angle)))))
            pts.append((xi, yi, zi))
    else:
        for _ in range(per_seed):
            if rng.randrange(4) == 0:
                pts.append((0, 0, rng.randint(1, 100000)))
            else:
                xi = rng.randint(-1000, 1000)
                yi = rng.randint(-1000, 1000)
                zi = rng.randint(1, 100000)
                pts.append((xi, yi, zi))
    if all(xi == 0 and yi == 0 for xi, yi, _ in pts):
        pts[0] = (1, 0, pts[0][2])
    return fmt_scaled(pts)


def build_suite():
    verify_oracle_asserts()
    max_input_bytes = 6 + 10000 * 26
    max_output_bytes = 18
    suite = Suite(
        "DOMECIR",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_1)
    suite.add("01_sample", "sample2", SAMPLE_2)
    suite.add("01_sample", "sample3", SAMPLE_3)

    suite.add("02_tiny", "min_pos", "1\n0.01 0.00 0.01\n")
    suite.add("02_tiny", "min_y", "1\n0.00 0.01 0.01\n")
    suite.add("02_tiny", "min_neg", "1\n-0.01 -0.01 0.01\n")
    suite.add("02_tiny", "two_z_axis", "2\n0.00 0.00 1.00\n0.01 0.00 0.01\n")
    suite.add("02_tiny", "two_dup", "2\n0.50 0.50 0.50\n0.50 0.50 0.50\n")

    suite.add("03_boundary", "max_corner", "1\n-1000.00 -1000.00 1000.00\n")
    suite.add("03_boundary", "max_flat", "1\n1000.00 1000.00 0.01\n")
    suite.add("03_boundary", "max_tall_axis", "2\n0.00 0.00 1000.00\n0.01 0.00 0.01\n")
    suite.add("03_boundary", "max_tall_wide", "2\n0.00 0.00 1000.00\n1000.00 1000.00 0.01\n")
    suite.add("03_boundary", "steep_edge", "2\n0.01 0.00 1000.00\n1000.00 0.00 999.99\n")
    suite.add("03_boundary", "vertex_vs_edge", "2\n10.00 0.00 10.00\n15.00 0.00 5.00\n")

    sorted_pts = [(k * 100, 0, 10000 - k * 50) for k in range(1, 51)]
    suite.add("04_structured", "sorted_d", fmt_scaled(sorted_pts))
    suite.add("04_structured", "reverse_d", fmt_scaled(list(reversed(sorted_pts))))
    same_d = [(300, 400, k * 100) for k in range(1, 41)]
    suite.add("04_structured", "all_equal_d", fmt_scaled(same_d))
    same_z = [(k * 100, -k * 50, 5000) for k in range(1, 41)]
    suite.add("04_structured", "all_equal_z", fmt_scaled(same_z))
    collinear = [(k * 100, 0, 10000 - k * 100) for k in range(1, 51)]
    suite.add("04_structured", "collinear", fmt_scaled(collinear))
    alternating = [(10000, 0, 100) if k % 2 == 0 else (100, 0, 10000) for k in range(60)]
    suite.add("04_structured", "alternating", fmt_scaled(alternating))
    circle_pts = [(int(round(5000 * math.cos(k * 0.2))), int(round(5000 * math.sin(k * 0.2))), 5000) for k in range(32)]
    suite.add("04_structured", "horizontal_circle", fmt_scaled(circle_pts))

    adv_arc = make_concave_arc(10000, scale_x=100000, scale_z=100000)
    suite.add("05_adversarial", "full_concave_hull", fmt_scaled(adv_arc))
    adv_rev = list(reversed(adv_arc))
    suite.add("05_adversarial", "reverse_concave_hull", fmt_scaled(adv_rev))
    adv_near_d = [(100000, k, 100000 - k * 5) for k in range(10000)]
    suite.add("05_adversarial", "near_equal_d", fmt_scaled(adv_near_d))
    adv_spike = [(k, 0, 100000 - k) for k in range(1, 5000)] + [(100000, 100000, 1)]
    suite.add("05_adversarial", "spike_tail", fmt_scaled(adv_spike))

    suite.random_cases(make_random_block, seeds=36, per_seed=200)

    def make_exhaustive():
        coords_d = (0, 1, 2)
        coords_z = (1, 2)
        pairs = []
        idx = 0
        for d1 in coords_d:
            for z1 in coords_z:
                for d2 in coords_d:
                    for z2 in coords_z:
                        if d1 == 0 and d2 == 0:
                            continue
                        if (d1, z1) >= (d2, z2):
                            continue
                        text = f"2\n{d1}.00 0.00 {z1}.00\n0.00 {d2}.00 {z2}.00\n"
                        pairs.append((f"p{idx:02d}", text))
                        idx += 1
        return pairs

    suite.exhaustive_cases(make_exhaustive)

    max_in_lines = ["10000"]
    for i in range(10000):
        max_in_lines.append("-1000.00 -1000.00 1000.00")
    suite.add("08_max_input", "max_bytes", "\n".join(max_in_lines) + "\n")

    suite.add("09_max_output", "max_output", "2\n1000.00 1000.00 1000.00\n100.00 100.00 100.00\n")

    suite.add("10_format", "extra_spaces", "  2  \n  1.00   0.00   1.00  \n\n  0.00   1.50   0.50  \n")
    suite.add("10_format", "int_and_short", "3\n1 0 1\n0 1.5 0.5\n-0.5 -0.5 1\n")
    suite.add("10_format", "crlf", "2\r\n1.00 0.00 1.00\r\n0.00 1.50 0.50\r\n", raw=True)

    state_lines = ["100"]
    for i in range(50):
        state_lines.append("1.00 0.00 1.00")
        state_lines.append("0.00 1.50 0.50")
    suite.add("11_state", "repeated_pairs", "\n".join(state_lines) + "\n")
    state_mix = ["100"]
    for i in range(100):
        if i % 10 == 0:
            state_mix.append("10.00 0.00 5.00")
        else:
            state_mix.append(f"{(i % 5) + 1}.00 0.00 {((i * 3) % 4) + 1}.00")
    suite.add("11_state", "mixed_dominated", "\n".join(state_mix) + "\n")

    suite.add("12_numeric", "int64_d_sq", "2\n1000.00 1000.00 999.99\n-1000.00 -1000.00 1000.00\n")
    suite.add("12_numeric", "tiny_delta_d_sq", "3\n1000.00 0.00 999.99\n1000.00 0.01 999.98\n1000.00 0.02 999.97\n")
    suite.add("12_numeric", "extreme_ratio", "2\n0.00 0.00 999.99\n999.99 999.99 0.01\n")
    suite.add("12_numeric", "tiny_all", "2\n0.00 0.00 0.02\n0.01 0.00 0.01\n")

    long_shuffled = make_concave_arc(10000, scale_x=99999, scale_z=99999, shuffle_seed=1337)
    suite.add("13_long_run", "hull_shuffled", fmt_scaled(long_shuffled))
    long_ellipse = []
    seen_e = set()
    for k in range(10000):
        angle = (math.pi * 0.499) * (k + 0.5) / 10000
        xi = int(round(100000 * math.sin(angle)))
        zi = max(1, int(round(50000 * math.cos(angle))))
        if (xi, zi) not in seen_e:
            seen_e.add((xi, zi))
            long_ellipse.append((xi, 0, zi))
    suite.add("13_long_run", "ellipse_10k", fmt_scaled(long_ellipse))

    extreme_lines = ["10000"]
    for k in range(9999):
        val = 999.99 - (k % 99) * 0.01
        extreme_lines.append(f"-1000.00 {-val:.2f} {val:.2f}")
    extreme_lines.append("-1000.00 -1000.00 1000.00")
    suite.add("14_extreme", "max_all", "\n".join(extreme_lines) + "\n")

    suite.add("15_envelope", "no_trailing_nl", "2\n1.00 0.00 1.00\n0.00 1.50 0.50", raw=True)
    suite.add("15_envelope", "leading_zeros_plus", "2\n+0001.00 -0000.00 0001.00\n0000.00 +0001.50 0000.50\n")
    suite.add("15_envelope", "tabs_blank", "\n\t2\t\n\n1.00\t0.00\t1.00\n\t0.00\t1.50\t0.50\t\n\n")
    suite.add("15_envelope", "crlf_no_nl", "1\r\n1.00 0.00 1.00", raw=True)
    suite.add("15_envelope", "short_decimal", "2\n1. 0. 1.\n0 .5 0.5\n")

    suite.skip(
        "16_recursion",
        "The problem processes a flat set of up to 10000 independent 3D points and uses iterative sorting and a monotonic hull stack with zero recursion.",
    )

    mem_pts = [(-100000 + k, 100000 - k, (k % 100000) + 1) for k in range(10000)]
    suite.add("17_memory", "max_10k_points", fmt_scaled(mem_pts))

    near_collinear = [
        (10000, 0, 10000),
        (20000, 0, 8000),
        (30000, 0, 6001),
        (40000, 0, 4000),
        (50000, 0, 2001),
    ]
    suite.add("18_precision", "nearly_collinear", fmt_scaled(near_collinear))
    close_d = [
        (100000, 0, 100000),
        (100000, 1, 99999),
        (100000, 2, 99997),
        (100000, 3, 99994),
        (100000, 4, 99990),
    ]
    suite.add("18_precision", "tiny_dsq_step", fmt_scaled(close_d))
    high_deriv = [
        (0, 0, 100000),
        (100000, 0, 1),
        (99999, 100, 1),
    ]
    suite.add("18_precision", "steep_h_sensitivity", fmt_scaled(high_deriv))

    suite.skip(
        "19_collision",
        "The algorithm uses no hash tables or hash-based containers because points are reduced to 2D radial distances, sorted numerically, and swept with a convex hull.",
    )

    suite.add("20_heuristic_trap", "max_vol_single_fails", "2\n12.00 0.00 12.00\n18.00 0.00 6.00\n")
    suite.add("20_heuristic_trap", "middle_vertex_wins", "3\n0.00 0.00 10.00\n6.00 0.00 8.00\n10.00 0.00 1.00\n")
    suite.add("20_heuristic_trap", "endpoints_miss_bump", "3\n1.00 0.00 100.00\n50.00 0.00 70.00\n100.00 0.00 1.00\n")
    suite.add("20_heuristic_trap", "coarse_ternary_fails", "2\n0.00 0.00 1000.00\n999.00 0.00 0.01\n")

    report = suite.write()
    print(f"generated {report['case_count']} cases, {report['total_input_bytes']} in bytes, {report['total_output_bytes']} out bytes")


if __name__ == "__main__":
    build_suite()
