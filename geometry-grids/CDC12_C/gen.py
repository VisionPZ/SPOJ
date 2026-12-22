#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ CDC12_C."""
from __future__ import annotations

import itertools
import math
import sys
from decimal import Decimal, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_COORD = 1000000
MAX_INPUT_BYTES = 9604
MAX_OUTPUT_BYTES = 3892


def to_hundredths_dec(val: Decimal) -> int:
    with localcontext() as ctx:
        ctx.prec = 50
        scaled = val * Decimal(100) + Decimal("0.5")
        return int(scaled) if scaled >= 0 else int(scaled) - 1


def law_of_cosines_angle_deg(adj1_sq: Decimal, adj2_sq: Decimal, opp_sq: Decimal) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 50
        adj1 = adj1_sq.sqrt()
        adj2 = adj2_sq.sqrt()
        if adj1 == 0 or adj2 == 0:
            return Decimal(0)
        denom = Decimal(2) * adj1 * adj2
        cos_val = (adj1_sq + adj2_sq - opp_sq) / denom
        if cos_val > Decimal(1):
            cos_val = Decimal(1)
        elif cos_val < Decimal(-1):
            cos_val = Decimal(-1)
        sin_sq = Decimal(1) - cos_val * cos_val
        if sin_sq < 0:
            sin_sq = Decimal(0)
        sin_val = sin_sq.sqrt()
        rad = math.atan2(float(sin_val), float(cos_val))
        return Decimal(str(rad * (180.0 / math.pi)))


def classify_triangle(p0, p1, p2) -> str:
    with localcontext() as ctx:
        ctx.prec = 50
        x0, y0 = Decimal(p0[0]), Decimal(p0[1])
        x1, y1 = Decimal(p1[0]), Decimal(p1[1])
        x2, y2 = Decimal(p2[0]), Decimal(p2[1])

        s01_sq = (x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0)
        s12_sq = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        s20_sq = (x0 - x2) * (x0 - x2) + (y0 - y2) * (y0 - y2)

        side_a = to_hundredths_dec(s01_sq.sqrt())
        side_b = to_hundredths_dec(s12_sq.sqrt())
        side_c = to_hundredths_dec(s20_sq.sqrt())

        ang0 = to_hundredths_dec(law_of_cosines_angle_deg(s01_sq, s20_sq, s12_sq))
        ang1 = to_hundredths_dec(law_of_cosines_angle_deg(s01_sq, s12_sq, s20_sq))
        ang2 = to_hundredths_dec(law_of_cosines_angle_deg(s12_sq, s20_sq, s01_sq))

    if side_a == side_b and side_b == side_c:
        side_label = "Equilateral"
    elif side_a == side_b or side_b == side_c or side_a == side_c:
        side_label = "Isosceles"
    else:
        side_label = "Scalene"

    angles = (ang0, ang1, ang2)
    right_count = sum(1 for a in angles if a == 9000)
    obtuse_count = sum(1 for a in angles if a > 9000)

    if ang0 == ang1 and ang1 == ang2:
        angle_label = "Equiangular"
    elif right_count == 1:
        angle_label = "Right Triangle"
    elif obtuse_count > 0:
        angle_label = "Obtuse"
    else:
        angle_label = "Acute"

    return f"{side_label} {angle_label}"


def verify_oracle():
    assert classify_triangle(("0", "0"), ("0", "3"), ("3", "0")) == "Isosceles Right Triangle"
    assert classify_triangle(("0", "0"), ("0", "4"), ("3.464", "2")) == "Equilateral Equiangular"
    assert classify_triangle(("1", "1"), ("5", "5"), ("4", "0")) == "Scalene Acute"
    assert classify_triangle(("1252", "1322"), ("1904", "1950"), ("1700", "1700")) == "Scalene Obtuse"
    assert classify_triangle(("0", "0"), ("3", "0"), ("0", "4")) == "Scalene Right Triangle"
    assert classify_triangle(("0", "0"), ("4", "0"), ("2", "1")) == "Isosceles Obtuse"
    assert classify_triangle(("0", "0"), ("2", "0"), ("1", "4")) == "Isosceles Acute"
    assert classify_triangle(("0", "0"), ("1", "15000"), ("-1", "15000")) == "Isosceles Acute"


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    out = []
    idx = 1
    for case_no in range(1, count + 1):
        p0 = (tokens[idx], tokens[idx + 1])
        p1 = (tokens[idx + 2], tokens[idx + 3])
        p2 = (tokens[idx + 4], tokens[idx + 5])
        idx += 6
        out.append(f"Scenario #{case_no}: {classify_triangle(p0, p1, p2)}")
    return "\n".join(out) + ("\n" if out else "")


def fmt_case(triangles) -> str:
    lines = [str(len(triangles))]
    for tri in triangles:
        for x, y in tri:
            lines.append(f"{x} {y}")
    return "\n".join(lines) + "\n"


def is_safe_decimal_angle(tri, margin=0.0005) -> bool:
    with localcontext() as ctx:
        ctx.prec = 50
        p0, p1, p2 = tri
        pts = [(Decimal(p[0]), Decimal(p[1])) for p in (p0, p1, p2)]
        s_sq = [
            (pts[(i + 1) % 3][0] - pts[i][0]) ** 2 + (pts[(i + 1) % 3][1] - pts[i][1]) ** 2
            for i in range(3)
        ]
        for s in s_sq:
            val = float(s.sqrt() * 100)
            if abs((val - math.floor(val)) - 0.5) < margin:
                return False
        angs = [
            law_of_cosines_angle_deg(s_sq[0], s_sq[2], s_sq[1]),
            law_of_cosines_angle_deg(s_sq[0], s_sq[1], s_sq[2]),
            law_of_cosines_angle_deg(s_sq[1], s_sq[2], s_sq[0]),
        ]
        for ang in angs:
            val = float(ang * 100)
            if abs((val - math.floor(val)) - 0.5) < margin:
                return False
    return True


def make_noncollinear(p0, p1, p2) -> bool:
    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    x2, y2 = float(p2[0]), float(p2[1])
    cross = abs((x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0))
    return cross > 1e-6


def rand_coord_str(rng, limit: int, decimal_prob: float) -> str:
    if rng.random() < decimal_prob:
        val = rng.uniform(-limit, limit)
        return f"{val:.3f}"
    return str(rng.randint(-limit, limit))


def make_random_triangle(rng, mode: int):
    while True:
        if mode == 0:
            limit = 100
            tri = tuple((rand_coord_str(rng, limit, 0.2), rand_coord_str(rng, limit, 0.2)) for _ in range(3))
        elif mode == 1:
            limit = MAX_COORD
            tri = tuple((rand_coord_str(rng, limit, 0.25), rand_coord_str(rng, limit, 0.25)) for _ in range(3))
        elif mode == 2:
            cx = rng.randint(-500000, 500000)
            cy = rng.randint(-500000, 500000)
            dx = rng.randint(1, 50000) * rng.choice((-1, 1))
            dy = rng.randint(1, 50000) * rng.choice((-1, 1))
            tri = (
                (str(cx), str(cy)),
                (str(cx + dx), str(cy + dy)),
                (str(cx - dy), str(cy + dx)),
            )
        elif mode == 3:
            cx = rng.randint(-500000, 500000)
            cy = rng.randint(-500000, 500000)
            side = rng.randint(2, 200000)
            ang = rng.uniform(0.0, 2.0 * math.pi)
            p1x = cx + side * math.cos(ang)
            p1y = cy + side * math.sin(ang)
            p2x = cx + side * math.cos(ang + math.pi / 3.0)
            p2y = cy + side * math.sin(ang + math.pi / 3.0)
            tri = (
                (f"{cx:.4f}", f"{cy:.4f}"),
                (f"{p1x:.4f}", f"{p1y:.4f}"),
                (f"{p2x:.4f}", f"{p2y:.4f}"),
            )
        else:
            cx = rng.randint(-100000, 100000)
            cy = rng.randint(-100000, 100000)
            scale = rng.randint(1, 1000)
            a, b, c = 3 * scale, 4 * scale, 5 * scale
            if rng.random() < 0.5:
                tri = ((str(cx), str(cy)), (str(cx + a), str(cy)), (str(cx), str(cy + b)))
            else:
                tri = ((str(cx), str(cy)), (str(cx + c), str(cy)), (str(cx - c), str(cy + b)))
        xs = [float(p[0]) for p in tri]
        ys = [float(p[1]) for p in tri]
        if any(abs(v) > MAX_COORD for v in xs + ys):
            continue
        if make_noncollinear(*tri) and is_safe_decimal_angle(tri):
            return tri


def make_random_block(rng, per_seed: int) -> str:
    count = rng.randint(40, per_seed)
    tris = [make_random_triangle(rng, rng.randint(0, 4)) for _ in range(count)]
    return fmt_case(tris)


def make_right_isosceles_max_line(idx: int):
    shift = idx * 100
    x0 = -1000000 + shift
    y0 = -1000000 + shift
    return ((str(x0), str(y0)), (str(x0 + 1000000), str(y0)), (str(x0), str(y0 + 1000000)))


def build_suite() -> Suite:
    verify_oracle()
    suite = Suite(
        "CDC12_C",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "4\n"
        "0 0\n"
        "0 3\n"
        "3 0\n"
        "0 0\n"
        "0 4\n"
        "3.464 2\n"
        "1 1\n"
        "5 5\n"
        "4 0\n"
        "1252 1322\n"
        "1904 1950\n"
        "1700 1700\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "unit_right_iso", fmt_case([(("0", "0"), ("0", "1"), ("1", "0"))]))
    suite.add("02_tiny", "neg_unit_right", fmt_case([(("0", "0"), ("-1", "0"), ("0", "-1"))]))
    suite.add("02_tiny", "half_coords", fmt_case([(("0", "0"), ("0", "0.5"), ("0.5", "0"))]))
    suite.add("02_tiny", "min_scalene_right", fmt_case([(("0", "0"), ("3", "0"), ("0", "4"))]))
    suite.add("02_tiny", "min_iso_obtuse", fmt_case([(("0", "0"), ("4", "0"), ("2", "1"))]))
    suite.add("02_tiny", "min_iso_acute", fmt_case([(("0", "0"), ("2", "0"), ("1", "4"))]))
    suite.add("02_tiny", "small_equilateral", fmt_case([(("0", "0"), ("2", "0"), ("1", "1.73205"))]))

    suite.add("03_boundary", "max_box_right", fmt_case([
        (("-1000000", "-1000000"), ("1000000", "-1000000"), ("-1000000", "1000000")),
        (("1000000", "1000000"), ("-1000000", "1000000"), ("1000000", "-1000000")),
        (("-1000000", "1000000"), ("1000000", "1000000"), ("0", "-1000000")),
        (("0", "0"), ("1000000", "0"), ("500000", "866025.4038")),
    ]))
    suite.add("03_boundary", "max_scalene_obtuse", fmt_case([
        (("-1000000", "-1000000"), ("-999999", "-999998"), ("1000000", "1000000")),
        (("-1000000", "0"), ("0", "1"), ("1000000", "0")),
    ]))
    suite.add("03_boundary", "max_scalene_acute", fmt_case([
        (("-1000000", "-1000000"), ("1000000", "-999000"), ("-100000", "1000000")),
        (("-999999", "-999999"), ("999999", "-900000"), ("50000", "999999")),
    ]))
    suite.add("03_boundary", "single_max_box", fmt_case([
        (("-1000000", "-1000000"), ("1000000", "1000000"), ("1000000", "-1000000")),
    ]))
    suite.add("03_boundary", "axis_zero_bounds", fmt_case([
        (("0", "-1000000"), ("0", "1000000"), ("1000000", "0")),
        (("-1000000", "0"), ("1000000", "0"), ("0", "1000000")),
        (("-1000000", "0"), ("1000000", "0"), ("0", "999999")),
        (("-1000000", "0"), ("1000000", "0"), ("0", "500000")),
    ]))

    all_seven = [
        (("0", "0"), ("0", "4"), ("3.464102", "2")),
        (("0", "0"), ("2", "0"), ("1", "4")),
        (("0", "0"), ("0", "3"), ("3", "0")),
        (("0", "0"), ("4", "0"), ("2", "1")),
        (("1", "1"), ("5", "5"), ("4", "0")),
        (("0", "0"), ("3", "0"), ("0", "4")),
        (("1252", "1322"), ("1904", "1950"), ("1700", "1700")),
    ]
    suite.add("04_structured", "all_seven_types", fmt_case(all_seven))

    base_tri = (("0", "0"), ("3", "0"), ("0", "4"))
    suite.add("04_structured", "perms_345", fmt_case(list(itertools.permutations(base_tri))))

    iso_tri = (("0", "0"), ("6", "0"), ("3", "4"))
    suite.add("04_structured", "perms_iso_acute", fmt_case(list(itertools.permutations(iso_tri))))

    rot_tris = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        r = 100.0
        rot_tris.append((
            ("0", "0"),
            (f"{r * c:.6f}", f"{r * s:.6f}"),
            (f"{-r * s:.6f}", f"{r * c:.6f}"),
        ))
    suite.add("04_structured", "rotated_right_iso", fmt_case(rot_tris))

    ref_tris = [
        (("2", "3"), ("7", "3"), ("4", "9")),
        (("-2", "3"), ("-7", "3"), ("-4", "9")),
        (("2", "-3"), ("7", "-3"), ("4", "-9")),
        (("-2", "-3"), ("-7", "-3"), ("-4", "-9")),
        (("3", "2"), ("3", "7"), ("9", "4")),
    ]
    suite.add("04_structured", "reflected_quadrants", fmt_case(ref_tris))

    adv_near_90 = []
    for deg in (89.98, 89.99, 89.994, 89.996, 89.999, 90.0, 90.001, 90.004, 90.006, 90.01, 90.02):
        rad = math.radians(deg)
        adv_near_90.append((("0", "0"), ("1000", "0"), (f"{1000.0 * math.cos(rad):.6f}", f"{1000.0 * math.sin(rad):.6f}")))
    suite.add("05_adversarial", "near_right_angle", fmt_case(adv_near_90))

    adv_near_eq = []
    for delta in (-0.02, -0.01, -0.006, -0.004, -0.001, 0.0, 0.001, 0.004, 0.006, 0.01, 0.02):
        adv_near_eq.append((("0", "0"), ("4", "0"), ("2", f"{math.sqrt(12.0) + delta:.6f}")))
    suite.add("05_adversarial", "near_equilateral", fmt_case(adv_near_eq))

    adv_near_iso = [
        (("0", "0"), ("10.0", "0"), ("5.0", "5.004")),
        (("0", "0"), ("10.0", "0"), ("5.0", "5.006")),
        (("0", "0"), ("10.0", "0"), ("5.0", "4.996")),
        (("0", "0"), ("10.0", "0"), ("5.0", "4.994")),
        (("0", "0"), ("100", "0"), ("50.001", "80")),
        (("0", "0"), ("100", "0"), ("50.01", "80")),
    ]
    suite.add("05_adversarial", "near_isosceles", fmt_case(adv_near_iso))

    adv_two_90 = [
        (("0", "0"), ("1", "10000"), ("-1", "10000")),
        (("0", "0"), ("1", "15000"), ("-1", "15000")),
        (("0", "0"), ("1", "50000"), ("-1", "50000")),
        (("0", "0"), ("1", "999999"), ("-1", "999999")),
    ]
    suite.add("05_adversarial", "double_rounded_90", fmt_case(adv_two_90))

    adv_obtuse_extreme = [
        (("0", "0"), ("1000000", "0"), ("1000000", "1")),
        (("0", "0"), ("1", "0"), ("1000000", "1")),
        (("0", "0"), ("500000", "0"), ("1000000", "1")),
        (("0", "0"), ("100", "0"), ("200", "0.01")),
        (("0", "0"), ("100", "0"), ("200", "0.05")),
    ]
    suite.add("05_adversarial", "nearly_collinear", fmt_case(adv_obtuse_extreme))

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    grid_pts = [(str(x), str(y)) for x in range(3) for y in range(3)]
    all_grid = [tri for tri in itertools.combinations(grid_pts, 3) if make_noncollinear(*tri)]
    for chunk_idx in range(0, len(all_grid), MAX_T):
        suite.add("07_exhaustive", f"grid3_{chunk_idx // MAX_T}", fmt_case(all_grid[chunk_idx:chunk_idx + MAX_T]))

    max_in_tris = []
    for i in range(MAX_T):
        x0 = f"-999{i:03d}.{123456 + i:06d}"
        y0 = f"-998{i:03d}.{654321 - i:06d}"
        x1 = f"-997{i:03d}.{234567 + i:06d}"
        y1 = f"-996{i:03d}.{765432 - i:06d}"
        x2 = f"-995{i:03d}.{345678 + i:06d}"
        y2 = f"-994{i:03d}.{876543 - i:06d}"
        max_in_tris.append(((x0, y0), (x1, y1), (x2, y2)))
    suite.add("08_max_input", "decimals_100", fmt_case(max_in_tris))

    max_in_wide = []
    for i in range(MAX_T):
        base = -999999 + i * 10
        p0 = (f"{base}.1234567", f"{base}.7654321")
        p1 = (f"{base + 100000}.1234567", f"{base}.7654321")
        p2 = (f"{base}.1234567", f"{base + 100000}.7654321")
        max_in_wide.append((p0, p1, p2))
    suite.add("08_max_input", "wide_right_100", fmt_case(max_in_wide))

    max_out_tris = [make_right_isosceles_max_line(i) for i in range(MAX_T)]
    suite.add("09_max_output", "all_iso_right_100", fmt_case(max_out_tris))

    suite.add("10_format", "blank_lines", "3\n\n0 0\n0 3\n3 0\n\n0 0\n0 4\n3.464 2\n\n1 1\n5 5\n4 0\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "  2  \n  0   0  \n  0   3  \n  3   0  \n  1252   1322  \n  1904   1950  \n  1700   1700  \n", raw=True)
    suite.add("10_format", "crlf", "2\r\n0 0\r\n0 3\r\n3 0\r\n0 0\r\n3 0\r\n0 4\r\n", raw=True)

    mixed_block = all_seven * 14 + all_seven[:2]
    suite.add("11_state", "repeated_all_seven", fmt_case(mixed_block))
    suite.add("11_state", "alternating_extreme_tiny", fmt_case(
        [(("-1000000", "-1000000"), ("1000000", "-1000000"), ("-1000000", "1000000")) if i % 2 == 0
         else (("0", "0"), ("1", "0"), ("0", "2")) for i in range(MAX_T)]
    ))

    suite.add("12_numeric", "large_squared_sides", fmt_case([
        (("-1000000", "-1000000"), ("1000000", "1000000"), ("-1000000", "1000000")),
        (("-1000000", "1000000"), ("1000000", "-1000000"), ("0", "999999")),
        (("-999999", "-999999"), ("999999", "-999999"), ("0", "732049")),
        (("-1000000", "0"), ("1000000", "0"), ("999999", "1000")),
    ]))
    suite.add("12_numeric", "plus_and_tiny_frac", fmt_case([
        (("+0", "+0"), ("+3", "+0"), ("+0", "+4")),
        (("0.0001", "0.0001"), ("100.0001", "0.0001"), ("50.0001", "86.60264")),
        (("-0.0", "0.0"), ("3.000000", "0.0"), ("0.0", "3.000000")),
    ]))
    suite.add("12_numeric", "sci_notation", fmt_case([
        (("0", "0"), ("1e3", "0"), ("0", "1e3")),
        (("0", "0"), ("1.5e2", "0"), ("0", "2e2")),
        (("-1e5", "-1e5"), ("1e5", "-1e5"), ("0", "1e5")),
        (("0", "0"), ("4e0", "0"), ("3.4641016e0", "2e0")),
    ]))

    long_tris_a = []
    for i in range(MAX_T):
        base = all_seven[i % len(all_seven)]
        dx = Decimal(i * 13)
        dy = Decimal(i * 7)
        long_tris_a.append(tuple((str(Decimal(p[0]) + dx), str(Decimal(p[1]) + dy)) for p in base))
    suite.add("13_long_run", "shifted_hundred", fmt_case(long_tris_a))

    long_tris_b = []
    for i in range(MAX_T):
        rad = math.radians(i * 3.5 + 0.1234)
        rad2 = rad + math.radians(17.0 + (i % 140))
        r1 = 10000.0 + i * 500.0
        r2 = 20000.0 + i * 400.0
        long_tris_b.append((
            (f"{-50000 + i * 1000:.6f}", f"{50000 - i * 1000:.6f}"),
            (f"{-50000 + i * 1000 + r1 * math.cos(rad):.6f}", f"{50000 - i * 1000 + r1 * math.sin(rad):.6f}"),
            (f"{-50000 + i * 1000 + r2 * math.cos(rad2):.6f}", f"{50000 - i * 1000 + r2 * math.sin(rad2):.6f}"),
        ))
    suite.add("13_long_run", "rotated_varied_hundred", fmt_case(long_tris_b))

    extreme_tris = []
    for i in range(MAX_T):
        offset = -999000 + i * 50
        p0 = (f"{offset}.123456", f"{offset}.654321")
        p1 = (f"{offset + 900000}.123456", f"{offset}.654321")
        p2 = (f"{offset}.123456", f"{offset + 900000}.654321")
        extreme_tris.append((p0, p1, p2))
    suite.add("14_extreme", "max_t_coord_and_out", fmt_case(extreme_tris))

    suite.add("15_envelope", "no_trailing_nl", "2\n0 0\n0 3\n3 0\n0 0\n3 0\n0 4", raw=True)
    suite.add("15_envelope", "leading_zeros", "02\n0000 0000\n0003 0000\n0000 0004\n-0003.00 0000\n0003.00 0000\n0000 0003.00\n", raw=True)
    suite.add("15_envelope", "tabs_and_trailing_spaces", "2\t \r\n0\t0   \r\n0\t3\t\r\n3\t0\r\n  \r\n1\t1\r\n5\t5\r\n4\t0", raw=True)
    suite.add("15_envelope", "long_decimal_token", "2\n0 0\n0 4.000000000000000000000000000\n3.4641016151377545870548926830117 2.000000000000000000000000000\n0 0\n3.000000000000000000000000001 0\n0 4.000000000000000000000000001\n", raw=True)

    suite.skip(
        "16_recursion",
        "Each test case computes three points in constant time with no recursion or graph depth in the problem statement.",
    )
    suite.skip(
        "17_memory",
        "The problem processes at most 100 independent triangles of three 2D points using constant memory with no dynamic table scaling.",
    )

    prec_angles = []
    for deg in (59.992, 59.994, 59.996, 60.0, 60.004, 60.006, 60.008, 89.992, 89.994, 89.996, 90.004, 90.006, 90.008):
        rad = math.radians(deg)
        prec_angles.append((("0", "0"), ("10000", "0"), (f"{10000.0 * math.cos(rad):.8f}", f"{10000.0 * math.sin(rad):.8f}")))
    suite.add("18_precision", "rounding_thresholds", fmt_case(prec_angles))

    prec_scale = [
        (("0", "0"), ("1000000", "0"), ("500000", "866025.403784")),
        (("0", "0"), ("1000000", "0"), ("500000", "866025.40")),
        (("0", "0"), ("1", "0"), ("1000000", "1")),
        (("0", "0"), ("1000000", "0"), ("1000000", "1")),
        (("0", "0"), ("0", "4"), ("3.464", "2")),
        (("0", "0"), ("0", "4"), ("3.463", "2")),
        (("0", "0"), ("0", "4"), ("3.465", "2")),
    ]
    suite.add("18_precision", "large_and_tiny_angles", fmt_case(prec_scale))

    prec_iso_ties = [
        (("0", "0"), ("10.00", "0"), ("5.00", "8.66025")),
        (("0", "0"), ("10.00", "0"), ("5.00", "8.65000")),
        (("0", "0"), ("10.00", "0"), ("5.00", "8.67000")),
        (("0", "0"), ("1.000", "0"), ("0.000", "1.004")),
        (("0", "0"), ("1.000", "0"), ("0.000", "1.006")),
    ]
    suite.add("18_precision", "side_equality_ties", fmt_case(prec_iso_ties))

    suite.add("18_precision", "tilted_large_right", fmt_case([
        (("0", "0"), ("999999", "1"), ("-1", "999999")),
        (("-500000", "-500000"), ("499999", "-499999"), ("-500001", "499999")),
        (("123.45", "678.9"), ("100123.45", "679.9"), ("122.45", "100678.9")),
    ]))

    suite.skip(
        "19_collision",
        "Each triangle is classified directly from its three coordinates with no dictionary, set, or hash container required.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact geometry classification uses closed-form side lengths and angles with no greedy or approximate choice to trap.",
    )

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases across "
        f"{len({c['class'] for c in report['cases']})} present + "
        f"{len(report['skips'])} skipped classes "
        f"(seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']})"
    )


if __name__ == "__main__":
    main()
