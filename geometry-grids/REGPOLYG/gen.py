#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_VERTICES = 1000
ANGLE_TOL = 0.001
TWO_PI = 2.0 * math.pi
INV_TWO_PI = 1.0 / TWO_PI
BIG_CASE_COUNT = 10000

SAMPLE_INPUT = """-1385.736326 -146.954822
430.000292 -2041.361203
1162.736034 478.316025
0.000000 4147.000000
-4147.000000 0.000000
0.000000 -4147.000000
END
"""


def solve_circumcircle_case(p1, p2, p3):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    ax = x2 - x1
    ay = y2 - y1
    bx = x3 - x1
    by = y3 - y1
    det = 2.0 * (ax * by - ay * bx)
    if abs(det) < 1e-18:
        return MAX_VERTICES
    sa = ax * ax + ay * ay
    sb = bx * bx + by * by
    cx = x1 + (by * sa - ay * sb) / det
    cy = y1 + (ax * sb - bx * sa) / det
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    a3 = math.atan2(y3 - cy, x3 - cx)
    ang = sorted((a1, a2, a3))
    r1 = (ang[1] - ang[0]) * INV_TWO_PI
    r2 = (ang[2] - ang[1]) * INV_TWO_PI
    r3 = 1.0 - r1 - r2
    tol = ANGLE_TOL
    for n in range(3, MAX_VERTICES):
        s1 = n * r1
        k1 = int(s1 + 0.5)
        if k1 < 1 or abs(s1 - k1) >= tol:
            continue
        s2 = n * r2
        k2 = int(s2 + 0.5)
        if k2 < 1 or abs(s2 - k2) >= tol:
            continue
        s3 = n * r3
        k3 = int(s3 + 0.5)
        if k3 < 1 or abs(s3 - k3) >= tol:
            continue
        return n
    return MAX_VERTICES


def solve_chord_angle_case(p1, p2, p3):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    d12 = math.hypot(x2 - x1, y2 - y1)
    d23 = math.hypot(x3 - x2, y3 - y2)
    d31 = math.hypot(x1 - x3, y1 - y3)
    area2 = abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1))
    if area2 < 1e-18:
        return MAX_VERTICES
    diameter = (d12 * d23 * d31) / area2
    sides = sorted((d12, d23, d31))
    s_small1, s_small2, s_large = sides
    r1 = math.asin(min(1.0, s_small1 / diameter)) / math.pi
    r2 = math.asin(min(1.0, s_small2 / diameter)) / math.pi
    if s_large * s_large > s_small1 * s_small1 + s_small2 * s_small2:
        r3 = 1.0 - r1 - r2
    else:
        r3 = math.asin(min(1.0, s_large / diameter)) / math.pi
    for n in range(3, MAX_VERTICES):
        v1 = n * r1
        k1 = int(v1 + 0.5)
        if k1 < 1 or abs(v1 - k1) >= ANGLE_TOL:
            continue
        v2 = n * r2
        k2 = int(v2 + 0.5)
        if k2 < 1 or abs(v2 - k2) >= ANGLE_TOL:
            continue
        v3 = n * r3
        k3 = int(v3 + 0.5)
        if k3 < 1 or abs(v3 - k3) >= ANGLE_TOL:
            continue
        return n
    return MAX_VERTICES


def oracle(text):
    tokens = text.split()
    out_lines = []
    idx = 0
    total = len(tokens)
    while idx < total:
        if tokens[idx] == "END":
            break
        p1 = (float(tokens[idx]), float(tokens[idx + 1]))
        p2 = (float(tokens[idx + 2]), float(tokens[idx + 3]))
        p3 = (float(tokens[idx + 4]), float(tokens[idx + 5]))
        idx += 6
        out_lines.append(str(solve_circumcircle_case(p1, p2, p3)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def make_points(n, k0, k1, k2, radius, cx=0.0, cy=0.0, theta0=0.0):
    pts = []
    for k in (k0, k1, k2):
        ang = theta0 + TWO_PI * k / n
        pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
    return pts


def min_pair_dist(pts):
    return min(
        math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
        for i, j in ((0, 1), (1, 2), (0, 2))
    )


def fmt_case(pts, decimals=6):
    fmt = f"{{:.{decimals}f}} {{:.{decimals}f}}"
    return "\n".join(fmt.format(x, y) for x, y in pts) + "\n"


def pack_cases(case_strings, terminator="END\n"):
    return "".join(case_strings) + terminator


def minimal_n(n, k0, k1, k2):
    a = (k1 - k0) % n
    b = (k2 - k1) % n
    c = (k0 - k2) % n
    g = math.gcd(math.gcd(a, b), c)
    return n // g


def verify_oracle_constants():
    s1 = ((-1385.736326, -146.954822), (430.000292, -2041.361203), (1162.736034, 478.316025))
    s2 = ((0.0, 4147.0), (-4147.0, 0.0), (0.0, -4147.0))
    assert solve_circumcircle_case(*s1) == 3
    assert solve_chord_angle_case(*s1) == 3
    assert solve_circumcircle_case(*s2) == 4
    assert solve_chord_angle_case(*s2) == 4
    p1000 = make_points(1000, 0, 1, 2, 1.0 / (2.0 * math.sin(math.pi / 1000)), theta0=math.pi / 4.0)
    r1000 = [(round(x, 6), round(y, 6)) for x, y in p1000]
    assert solve_circumcircle_case(*r1000) == 1000
    assert solve_chord_angle_case(*r1000) == 1000
    ptrap = make_points(1000, 0, 333, 666, 5000.0, theta0=0.3)
    assert solve_circumcircle_case(*ptrap) == 1000
    assert solve_chord_angle_case(*ptrap) == 1000


def build_random_block(rng, count):
    items = []
    for _ in range(count):
        bucket = rng.randrange(4)
        if bucket == 0:
            n = rng.randint(3, 20)
        elif bucket == 1:
            n = rng.randint(21, 200)
        elif bucket == 2:
            n = rng.randint(201, 1000)
        else:
            n = rng.choice((3, 4, 5, 6, 7, 12, 97, 500, 997, 998, 999, 1000))
        ks = rng.sample(range(n), 3)
        ks.sort()
        min_gap = min(ks[1] - ks[0], ks[2] - ks[1], n - (ks[2] - ks[0]))
        min_radius = 1.01 / (2.0 * math.sin(math.pi * min_gap / n))
        max_radius = min(9800.0, max(min_radius * 1.1, 9500.0))
        if min_radius > 9500.0:
            min_radius = 9500.0
        radius = rng.uniform(min_radius, max_radius)
        limit_c = max(0.0, 9900.0 - radius)
        cx = rng.uniform(-limit_c, limit_c)
        cy = rng.uniform(-limit_c, limit_c)
        theta0 = rng.uniform(0.0, TWO_PI)
        pts = make_points(n, ks[0], ks[1], ks[2], radius, cx, cy, theta0)
        rng.shuffle(pts)
        rpts = [(round(x, 6), round(y, 6)) for x, y in pts]
        if min_pair_dist(rpts) < 1.0:
            rpts = [(round(x * 1.02, 6), round(y * 1.02, 6)) for x, y in rpts]
        items.append(fmt_case(rpts))
    return pack_cases(items)


def build_max_cases(count, force_1000=False, adversarial=False):
    rng = random.Random(20260808 + (1 if force_1000 else 0) + (2 if adversarial else 0))
    items = []
    for idx in range(count):
        if force_1000 or adversarial:
            n = 1000
        else:
            n = 997 + (idx % 4)
        if adversarial:
            if not force_1000:
                n = 997 + (idx % 4)
            pattern = idx % 4
            if pattern == 0:
                ks = (0, 1, 2)
                radius = 1.0001 / (2.0 * math.sin(math.pi / n))
                cx, cy = -5000.0, -5000.0
            elif pattern == 1:
                ks = (0, 333, 666)
                radius = 4999.0
                cx, cy = -4999.0, -4999.0
            elif pattern == 2:
                ks = (0, 251, 500)
                radius = 4999.0
                cx, cy = -4999.0, -4999.0
            else:
                ks = (0, 1, 500)
                radius = 4999.0
                cx, cy = -4999.0, -4999.0
        else:
            ks = (0, 1, 2)
            radius = 1.0001 / (2.0 * math.sin(math.pi / n))
            cx = -9000.0 + (idx % 100) * 1.234567
            cy = -9000.0 + ((idx // 100) % 100) * 1.345678
        theta0 = (idx * 0.618033988749895) % TWO_PI
        pts = make_points(n, ks[0], ks[1], ks[2], radius, cx, cy, theta0)
        items.append(fmt_case(pts))
    return pack_cases(items)


def build_exhaustive():
    out = []
    cases_a = []
    for n in range(3, 101):
        pts = make_points(n, 0, 1, 2, 1.05 / (2.0 * math.sin(math.pi / n)), theta0=0.25 * n)
        cases_a.append(fmt_case(pts))
    out.append(("all_n_3_to_100", pack_cases(cases_a)))

    for n in range(3, 16):
        cases_n = []
        radius = 100.0
        for a in range(1, n):
            for b in range(a, n):
                c = n - a - b
                if c < b:
                    continue
                pts = make_points(n, 0, a, a + b, radius, theta0=0.17 * n + 0.03 * a)
                cases_n.append(fmt_case(pts))
        out.append((f"triples_n{n:02d}", pack_cases(cases_n)))
    return out


def main():
    verify_oracle_constants()

    max_input_text = build_max_cases(BIG_CASE_COUNT, force_1000=False, adversarial=False)
    max_output_text = build_max_cases(BIG_CASE_COUNT, force_1000=True, adversarial=False)
    max_input_bytes = len(max_input_text.encode("utf-8"))
    max_output_bytes = BIG_CASE_COUNT * len("1000\n")

    suite = Suite(
        "REGPOLYG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    tiny_items = []
    for n in (3, 4, 5, 6):
        rad = 1.0 / (2.0 * math.sin(math.pi / n))
        tiny_items.append(fmt_case(make_points(n, 0, 1, 2, rad, 0.0, 0.0, 0.1)))
        tiny_items.append(fmt_case(make_points(n, 0, 1, 2, rad, 1.0, -1.0, 0.7)))
    suite.add("02_tiny", "min_polygons_unit_side", pack_cases(tiny_items))
    suite.add("02_tiny", "single_triangle", fmt_case(make_points(3, 0, 1, 2, 1.0, 0.0, 0.0, 0.0)) + "END\n")

    boundary_items = []
    for n in (3, 4, 999, 1000):
        rad_min = 1.0 / (2.0 * math.sin(math.pi / n))
        boundary_items.append(fmt_case(make_points(n, 0, 1, 2, rad_min, -9999.0 + rad_min, -9999.0 + rad_min, 0.2)))
        boundary_items.append(fmt_case(make_points(n, 0, 1, 2, rad_min, 9999.0 - rad_min, 9999.0 - rad_min, 1.3)))
        boundary_items.append(fmt_case(make_points(n, 0, 1, 2, 9999.0, 0.0, 0.0, 0.5)))
    boundary_items.append(fmt_case([(0.0, 10000.0), (-10000.0, 0.0), (0.0, -10000.0)]))
    boundary_items.append(fmt_case([(10000.0, 10000.0), (-10000.0, 10000.0), (-10000.0, -10000.0)]))
    suite.add("03_boundary", "limits_and_extremes", pack_cases(boundary_items))

    struct_items = []
    base_pts = make_points(7, 0, 1, 3, 500.0, 12.34, -56.78, 0.4)
    for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
        struct_items.append(fmt_case([base_pts[i] for i in perm]))
    for n in (3, 5, 7, 11, 13, 17, 97, 199, 503, 997):
        struct_items.append(fmt_case(make_points(n, 0, 1, n // 2, 2000.0, 0.0, 0.0, 0.3)))
    for n in (4, 6, 8, 12, 24, 60, 120, 360, 720, 1000):
        struct_items.append(fmt_case(make_points(n, 0, n // 4, n // 2, 3000.0, 0.0, 0.0, 0.1)))
    suite.add("04_structured", "permutations_primes_divisors", pack_cases(struct_items))

    adv_items = []
    for n in range(991, 1001):
        rad = 1.0 / (2.0 * math.sin(math.pi / n))
        for deg in (0, 30, 45, 60, 90, 135, 225, 315):
            adv_items.append(fmt_case(make_points(n, 0, 1, 2, rad, 100.0, -100.0, math.radians(deg))))
    for ks in ((0, 333, 666), (0, 251, 500), (0, 1, 500), (0, 499, 500), (0, 1, 998)):
        for th in (0.0, 0.25, 0.785398, 1.2):
            adv_items.append(fmt_case(make_points(1000, ks[0], ks[1], ks[2], 5000.0, 0.0, 0.0, th)))
    suite.add("05_adversarial", "near_collinear_and_gap_002", pack_cases(adv_items))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "max_10000_negative_cases", max_input_text)
    suite.add("09_max_output", "max_10000_answer_1000", max_output_text, expected="1000\n" * BIG_CASE_COUNT)

    format_raw = (
        "\n\n"
        "  -1385.736326   -146.954822  \r\n"
        "\t430.000292\t-2041.361203\r\n"
        "\n"
        "1162.736034    478.316025   \n\n"
        "  0.000000 4147.000000\n"
        "-4147.000000 0.000000\n"
        "0.000000 -4147.000000\n"
        "   END   \r\n"
    )
    suite.add("10_format", "blanks_tabs_spaces_crlf", format_raw, raw=True, expected="3\n4\n")

    state_items = []
    for _ in range(50):
        state_items.append(fmt_case(make_points(3, 0, 1, 2, 100.0, 0.0, 0.0, 0.0)))
        state_items.append(fmt_case(make_points(1000, 0, 1, 2, 5000.0, 0.0, 0.0, 0.4)))
        state_items.append(fmt_case(make_points(4, 0, 1, 2, 200.0, 0.0, 0.0, 0.7)))
        state_items.append(fmt_case(make_points(997, 0, 1, 2, 3000.0, 0.0, 0.0, 1.1)))
    suite.add("11_state", "alternating_mixed_sizes", pack_cases(state_items))

    numeric_items = [
        fmt_case([(0.0, 10000.0), (-10000.0, 0.0), (0.0, -10000.0)]),
        fmt_case([(-0.0, 4147.0), (-4147.0, -0.0), (-0.0, -4147.0)]),
    ]
    for n in (3, 17, 250, 500, 999, 1000):
        rad = 1.0 / (2.0 * math.sin(math.pi / n))
        numeric_items.append(fmt_case(make_points(n, 0, 1, 2, rad, 9800.0, 9800.0, 0.7)))
        numeric_items.append(fmt_case(make_points(n, 0, 1, 2, rad, -9800.0, 9800.0, 2.1)))
        numeric_items.append(fmt_case(make_points(n, 0, 1, 2, rad, 9800.0, -9800.0, 3.5)))
        numeric_items.append(fmt_case(make_points(n, 0, 1, 2, rad, -9800.0, -9800.0, 4.9)))
    suite.add("12_numeric", "large_offset_small_chord", pack_cases(numeric_items))

    long_run_text = build_max_cases(BIG_CASE_COUNT, force_1000=False, adversarial=True)
    suite.add("13_long_run", "worst_10000_adversarial", long_run_text)

    extreme_text = build_max_cases(BIG_CASE_COUNT, force_1000=True, adversarial=True)
    suite.add("14_extreme", "combined_max_1000_d1_offset", extreme_text, expected="1000\n" * BIG_CASE_COUNT)

    env_no_nl = (
        "+0000.000000 +4147.\n"
        "-4147.000000000000 0000\n"
        "0 -4.147e3\n"
        "END"
    )
    suite.add("15_envelope", "no_trailing_nl_leading_zeros_exp", env_no_nl, raw=True, expected="4\n")
    env_sci = (
        "-1.385736326e+3\t-1.46954822e2\r\n"
        "4.30000292e2 -2041.3612030000001\r\n"
        "1162.736034 +47831.6025e-2\r\n"
        "END\r\n"
    )
    suite.add("15_envelope", "scientific_and_long_frac", env_sci, raw=True, expected="3\n")
    env_lead_dot = (
        "1000.5 0\n"
        "0 1000.5\n"
        "-1000.5 .0\n"
        "END"
    )
    suite.add("15_envelope", "leading_decimal_no_nl", env_lead_dot, raw=True, expected="4\n")

    suite.skip(
        "16_recursion",
        "Each test case gives three independent 2D vertex coordinates with no tree, graph, or nested recursive structure.",
    )
    suite.skip(
        "17_memory",
        "The solver needs only six float64 coordinates per case and scans a fixed bound of 1000 vertices in O(1) extra memory.",
    )

    prec_items = []
    rad1000 = 1.0 / (2.0 * math.sin(math.pi / 1000))
    for k in range(16):
        theta = math.pi / 4.0 + k * 0.01
        pts = make_points(1000, 0, 1, 2, rad1000, 0.0, 0.0, theta)
        prec_items.append(fmt_case(pts, decimals=6))
        prec_items.append(fmt_case(pts, decimals=12))
    rad999 = 1.0 / (2.0 * math.sin(math.pi / 999))
    for deg in (0, 45, 90, 135):
        prec_items.append(fmt_case(make_points(999, 0, 1, 2, rad999, 9700.0, -9700.0, math.radians(deg))))
    rng_p = random.Random(181818)
    for _ in range(40):
        pts = make_points(1000, 0, 1, 2, 1.5 / (2.0 * math.sin(math.pi / 1000)), 500.0, -500.0, rng_p.uniform(0, TWO_PI))
        perturbed = []
        for x, y in pts:
            ang = rng_p.uniform(0, TWO_PI)
            perturbed.append((x + 1e-6 * math.cos(ang), y + 1e-6 * math.sin(ang)))
        prec_items.append(fmt_case(perturbed, decimals=9))
    for _ in range(40):
        pts = make_points(500, 0, 1, 2, 1.0 / (2.0 * math.sin(math.pi / 500)), 0.0, 0.0, rng_p.uniform(0, TWO_PI))
        perturbed = [(x + rng_p.choice((-1e-6, 1e-6)), y + rng_p.choice((-1e-6, 1e-6))) for x, y in pts]
        prec_items.append(fmt_case(perturbed, decimals=9))
    suite.add("18_precision", "rounding_and_perturbation_edges", pack_cases(prec_items))

    suite.skip(
        "19_collision",
        "The input holds independent triples of 2D floating-point coordinates and uses no hash table or collision-sensitive key lookup.",
    )

    trap_items = [
        fmt_case(make_points(1000, 0, 333, 666, 5000.0, 0.0, 0.0, 0.1)),
        fmt_case(make_points(999, 0, 333, 666, 5000.0, 0.0, 0.0, 0.1)),
        fmt_case(make_points(1000, 0, 250, 500, 5000.0, 0.0, 0.0, 0.2)),
        fmt_case(make_points(1000, 0, 249, 500, 5000.0, 0.0, 0.0, 0.2)),
        fmt_case(make_points(1000, 0, 251, 500, 5000.0, 0.0, 0.0, 0.3)),
        fmt_case(make_points(1000, 0, 1, 500, 5000.0, 0.0, 0.0, 0.4)),
        fmt_case(make_points(1000, 0, 1, 998, 5000.0, 0.0, 0.0, 0.5)),
        fmt_case(make_points(1000, 0, 200, 500, 5000.0, 0.0, 0.0, 0.6)),
        fmt_case(make_points(200, 0, 40, 80, 5000.0, 0.0, 0.0, 0.7)),
    ]
    trap_expected = "1000\n3\n4\n1000\n1000\n1000\n1000\n10\n5\n"
    suite.add("20_heuristic_trap", "almost_small_polygons_and_gcd", pack_cases(trap_items), expected=trap_expected)

    report = suite.write()
    assert report["case_count"] >= 60
    print(
        f"REGPOLYG suite level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']}B "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
