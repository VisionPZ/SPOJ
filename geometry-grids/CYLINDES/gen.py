#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

GOLDEN_RATIO = (math.sqrt(5.0) - 1.0) * 0.5
MAX_CASES = 1000
MAX_INPUT_BYTES = 38005
MAX_OUTPUT_BYTES = 8000


def disk_dist(r1: float, r2: float, dt: float) -> float:
    s = math.sin(dt * 0.5)
    diff = r1 - r2
    return math.sqrt(diff * diff + 4.0 * r1 * r2 * s * s)


def golden_min(fn, lo: float, hi: float, iters: int = 44) -> float:
    a, b = lo, hi
    x1 = b - GOLDEN_RATIO * (b - a)
    x2 = a + GOLDEN_RATIO * (b - a)
    f1 = fn(x1)
    f2 = fn(x2)
    for _ in range(iters):
        if f1 < f2:
            b, x2, f2 = x2, x1, f1
            x1 = b - GOLDEN_RATIO * (b - a)
            f1 = fn(x1)
        else:
            a, x1, f1 = x1, x2, f2
            x2 = a + GOLDEN_RATIO * (b - a)
            f2 = fn(x2)
    return fn(0.5 * (a + b))


def grid_min_1d(fn, lo: float, hi: float, steps: int = 240) -> float:
    if hi <= lo:
        return fn(lo)
    span = hi - lo
    vals = [fn(lo + span * i / steps) for i in range(steps + 1)]
    best = min(vals[0], vals[steps])
    for i in range(1, steps):
        if vals[i] <= vals[i - 1] and vals[i] <= vals[i + 1]:
            left = lo + span * (i - 1) / steps
            right = lo + span * (i + 1) / steps
            cand = golden_min(fn, left, right, 44)
            if cand < best:
                best = cand
    return best


def oracle_disk_to_side(R: float, r: float, z: float, dt: float) -> float:
    if dt <= 0.0:
        return (R - r) + z
    if z <= 0.0:
        return disk_dist(r, R, dt)
    if r <= 0.0:
        return R + z

    def obj(a: float) -> float:
        return disk_dist(r, R, a) + math.hypot(z, R * (dt - a))

    best = grid_min_1d(obj, 0.0, dt, 240)
    scale = max(1e-7, min(dt, z / R))
    for mult in (0.001, 0.01, 0.1, 1.0, 4.0, 16.0):
        width = min(dt, scale * mult)
        cand_hi = grid_min_1d(obj, dt - width, dt, 40)
        if cand_hi < best:
            best = cand_hi
        cand_lo = grid_min_1d(obj, 0.0, width, 40)
        if cand_lo < best:
            best = cand_lo
    return best


def oracle_top_to_bottom(R: float, H: float, r1: float, r2: float, dt: float) -> float:
    if dt <= 0.0:
        return (R - r1) + H + (R - r2)
    if H <= 0.0:
        return disk_dist(r1, r2, dt)
    if r1 <= 0.0 or r2 <= 0.0:
        return (R - r1) + H + (R - r2)

    def obj(a: float, b: float) -> float:
        return disk_dist(r1, R, a) + disk_dist(r2, R, b) + math.hypot(H, R * (dt - a - b))

    best = min(
        (R - r1) + oracle_disk_to_side(R, r2, H, dt),
        (R - r2) + oracle_disk_to_side(R, r1, H, dt),
        H + grid_min_1d(lambda a: disk_dist(r1, R, a) + disk_dist(r2, R, dt - a), 0.0, dt, 200),
    )
    if r1 <= 0.0 or r2 <= 0.0:
        return best

    steps = 36
    starts = []
    best_grid = best
    best_pt = (0.0, 0.0)
    for i in range(steps + 1):
        a = dt * i / steps
        d1 = disk_dist(r1, R, a)
        for j in range(steps + 1 - i):
            b = dt * j / steps
            v = d1 + disk_dist(r2, R, b) + math.hypot(H, R * (dt - a - b))
            if v < best_grid:
                best_grid = v
                best_pt = (a, b)
    starts.append(best_pt)
    starts.append((dt * 0.25, dt * 0.25))
    starts.append((dt * 0.45, dt * 0.45))
    starts.append((dt * 0.85, dt * 0.05))
    starts.append((dt * 0.05, dt * 0.85))
    for a0, b0 in starts:
        a, b = a0, b0
        cur = obj(a, b)
        step = dt * 0.05
        for _ in range(72):
            improved = False
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)):
                na = a + da * step
                nb = b + db * step
                if na < 0.0 or nb < 0.0 or na + nb > dt:
                    continue
                nv = obj(na, nb)
                if nv < cur:
                    cur, a, b = nv, na, nb
                    improved = True
            if not improved:
                step *= 0.5
        if cur < best:
            best = cur
    return best


def oracle_case(R: int, H: int, h1: int, a1: int, r1: int, h2: int, a2: int, r2: int) -> float:
    if R == 0:
        return float(abs(h1 - h2))
    deg = abs(a1 - a2)
    if deg > 180:
        deg = 360 - deg
    dt = math.radians(deg)
    Rf, Hf, r1f, r2f = float(R), float(H), float(r1), float(r2)
    if H == 0:
        return disk_dist(r1f, r2f, dt)
    bot1, top1, side1 = h1 == 0, h1 == H, r1 == R
    bot2, top2, side2 = h2 == 0, h2 == H, r2 == R
    best = float("inf")
    if (bot1 and bot2) or (top1 and top2):
        best = min(best, disk_dist(r1f, r2f, dt))
    if top1 and side2:
        best = min(best, oracle_disk_to_side(Rf, r1f, float(H - h2), dt))
    if bot1 and side2:
        best = min(best, oracle_disk_to_side(Rf, r1f, float(h2), dt))
    if side1 and top2:
        best = min(best, oracle_disk_to_side(Rf, r2f, float(H - h1), dt))
    if side1 and bot2:
        best = min(best, oracle_disk_to_side(Rf, r2f, float(h1), dt))
    if side1 and side2:
        best = min(best, math.hypot(float(h1 - h2), Rf * dt))
        best = min(best, oracle_disk_to_side(Rf, Rf, float(min(h1 + h2, 2 * H - h1 - h2)), dt))
    if (top1 and bot2) or (bot1 and top2):
        best = min(best, oracle_top_to_bottom(Rf, Hf, r1f, r2f, dt))
    return best


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(t):
        R, H = int(tokens[pos]), int(tokens[pos + 1])
        h1, a1, r1 = int(tokens[pos + 2]), int(tokens[pos + 3]), int(tokens[pos + 4])
        h2, a2, r2 = int(tokens[pos + 5]), int(tokens[pos + 6]), int(tokens[pos + 7])
        pos += 8
        assert 0 <= R <= 1000 and 0 <= H <= 1000
        assert 0 <= h1 <= H and 0 <= h2 <= H
        assert 0 <= a1 < 360 and 0 <= a2 < 360
        assert 0 <= r1 <= R and 0 <= r2 <= R
        assert h1 == 0 or h1 == H or r1 == R
        assert h2 == 0 or h2 == H or r2 == R
        ans = oracle_case(R, H, h1, a1, r1, h2, a2, r2)
        lines.append(f"{ans:.2f}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_cases(cases: list[tuple[int, int, int, int, int, int, int, int]]) -> str:
    out = [str(len(cases))]
    for R, H, h1, a1, r1, h2, a2, r2 in cases:
        out.append(f"{R} {H}")
        out.append(f"{h1} {a1} {r1}")
        out.append(f"{h2} {a2} {r2}")
    return "\n".join(out) + "\n"


def random_point(rng: random.Random, R: int, H: int, mode: str = "any") -> tuple[int, int, int]:
    ang = rng.randint(0, 359)
    if mode == "top":
        return (H, ang, rng.randint(0, R))
    if mode == "bot":
        return (0, ang, rng.randint(0, R))
    if mode == "side":
        return (rng.randint(0, H), ang, R)
    if mode == "rim":
        return (rng.choice((0, H)), ang, R)
    pick = rng.randint(0, 3)
    if pick == 0:
        return (H, ang, rng.randint(0, R))
    if pick == 1:
        return (0, ang, rng.randint(0, R))
    if pick == 2:
        return (rng.randint(0, H), ang, R)
    return (rng.choice((0, H)), ang, R)


def make_random_block(rng: random.Random, count: int) -> str:
    cases = []
    for idx in range(count):
        if idx % 10 == 0:
            R = rng.randint(500, 1000)
            H = rng.randint(1, 10)
            p1 = random_point(rng, R, H, "top")
            p2 = random_point(rng, R, H, "bot")
        elif idx % 10 == 1:
            R = rng.randint(1, 20)
            H = rng.randint(200, 1000)
            h1 = rng.choice((rng.randint(0, min(H, 10)), rng.randint(max(0, H - 10), H)))
            h2 = rng.choice((rng.randint(0, min(H, 10)), rng.randint(max(0, H - 10), H)))
            p1 = (h1, rng.randint(0, 359), R)
            p2 = (h2, rng.randint(0, 359), R)
        elif idx % 10 == 2:
            R = rng.randint(1, 1000)
            H = rng.randint(1, 1000)
            p1 = random_point(rng, R, H, "top")
            p2 = random_point(rng, R, H, "side")
        elif idx % 10 == 3:
            R = rng.randint(1, 1000)
            H = rng.randint(1, 1000)
            p1 = random_point(rng, R, H, "top")
            p2 = random_point(rng, R, H, "bot")
        else:
            R = rng.randint(0, 1000)
            H = rng.randint(0, 1000)
            p1 = random_point(rng, R, H)
            p2 = random_point(rng, R, H)
        cases.append((R, H, p1[0], p1[1], p1[2], p2[0], p2[1], p2[2]))
    return format_cases(cases)


def verify_sanity() -> None:
    sample_in = "2\n5 10\n10 0 3\n5 0 5\n90 49\n49 312 39\n0 52 65\n"
    assert oracle(sample_in) == "7.00\n171.02\n"
    assert abs(oracle_case(10, 100, 99, 0, 10, 99, 180, 10) - 22.0) < 1e-9
    assert abs(oracle_case(0, 50, 10, 0, 0, 40, 180, 0) - 30.0) < 1e-9
    assert abs(oracle_case(10, 0, 0, 0, 6, 0, 90, 8) - 10.0) < 1e-9
    assert abs(oracle_case(1000, 1000, 1000, 0, 0, 0, 180, 0) - 3000.0) < 1e-9
    assert abs(oracle_case(5, 10, 2, 291, 5, 10, 145, 0) - 13.0) < 1e-9
    assert abs(oracle_case(5, 10, 10, 145, 0, 2, 291, 5) - 13.0) < 1e-9
    assert abs(oracle_case(5, 10, 0, 100, 0, 7, 250, 5) - 12.0) < 1e-9
    assert abs(oracle_case(5, 10, 10, 30, 0, 0, 200, 3) - 17.0) < 1e-9
    assert abs(oracle_case(10, 20, 0, 12, 0, 20, 192, 4) - 36.0) < 1e-9


def main() -> None:
    verify_sanity()
    suite = Suite(
        "CYLINDES",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n5 10\n10 0 3\n5 0 5\n90 49\n49 312 39\n0 52 65\n")

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "zero_radius_zero_height", format_cases([
        (0, 0, 0, 0, 0, 0, 0, 0),
        (0, 0, 0, 12, 0, 0, 345, 0),
    ]))
    suite.add("02_tiny", "unit_cylinder_rim", format_cases([
        (1, 1, 1, 0, 1, 0, 180, 1),
        (1, 1, 1, 0, 1, 1, 180, 1),
        (1, 1, 0, 0, 1, 1, 0, 1),
    ]))
    suite.add("02_tiny", "degenerate_points", format_cases([
        (0, 1, 0, 0, 0, 1, 0, 0),
        (0, 1, 1, 10, 0, 0, 200, 0),
        (1, 0, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 1, 0, 180, 1),
        (1, 0, 0, 10, 1, 0, 10, 1),
        (1, 1, 0, 0, 0, 0, 0, 0),
        (1, 1, 1, 0, 0, 0, 0, 0),
    ]))

    suite.add("03_boundary", "zero_height_disks", format_cases([
        (1000, 0, 0, 0, 1000, 0, 180, 1000),
        (1000, 0, 0, 359, 1000, 0, 0, 1000),
        (1000, 0, 0, 0, 0, 0, 180, 1000),
    ]))
    suite.add("03_boundary", "zero_radius_segments", format_cases([
        (0, 1000, 0, 0, 0, 1000, 180, 0),
        (0, 1000, 1000, 359, 0, 0, 1, 0),
        (0, 1000, 500, 90, 0, 500, 270, 0),
    ]))
    suite.add("03_boundary", "max_cylinder_corners", format_cases([
        (1000, 1000, 1000, 0, 0, 0, 0, 0),
        (1000, 1000, 1000, 0, 1000, 0, 180, 1000),
        (1000, 1000, 1000, 0, 1000, 0, 179, 1000),
        (1000, 1000, 1000, 359, 1000, 0, 1, 1000),
    ]))
    suite.add("03_boundary", "limits_and_angles", format_cases([
        (1000, 1000, 1000, 359, 999, 0, 1, 999),
        (1000, 1000, 999, 0, 1000, 1, 180, 1000),
        (1000, 1000, 1000, 0, 1, 0, 180, 1),
        (1000, 1, 1, 0, 1000, 0, 180, 1000),
        (1000, 1, 1, 0, 999, 0, 179, 999),
        (1, 1000, 1000, 0, 0, 0, 180, 0),
        (1, 1000, 999, 0, 1, 999, 180, 1),
        (1, 1000, 1, 350, 1, 1, 170, 1),
    ]))

    structured = []
    for ang in range(0, 181, 15):
        structured.append((100, 50, 50, 0, 100, 0, ang, 100))
        structured.append((100, 50, 50, 0, 80, 25, ang, 100))
        structured.append((100, 50, 48, 0, 100, 48, ang, 100))
        structured.append((100, 50, 2, 0, 100, 2, ang, 100))
    for r in (0, 25, 50, 75, 100):
        structured.append((100, 100, 100, 10, r, 0, 10, r))
        structured.append((100, 100, 100, 10, r, 100, 190, r))
    suite.add("04_structured", "angle_and_radius_sweeps", format_cases(structured))

    suite.add("04_structured", "duplicates_and_alternating", format_cases([
        (90, 49, 49, 312, 39, 0, 52, 65),
        (90, 49, 0, 52, 65, 49, 312, 39),
        (90, 49, 49, 312, 39, 0, 52, 65),
        (90, 49, 0, 52, 65, 49, 312, 39),
        (500, 500, 500, 0, 250, 500, 0, 250),
        (500, 500, 500, 0, 250, 500, 0, 250),
        (500, 500, 250, 100, 500, 250, 100, 500),
        (500, 500, 250, 100, 500, 250, 100, 500),
    ]))

    suite.add("05_adversarial", "disk_center_any_angle", format_cases([
        (5, 10, 2, 291, 5, 10, 145, 0),
        (5, 10, 10, 145, 0, 2, 291, 5),
        (5, 10, 0, 100, 0, 7, 250, 5),
        (5, 10, 7, 250, 5, 0, 100, 0),
        (5, 10, 10, 30, 0, 0, 200, 3),
        (10, 20, 0, 12, 0, 20, 192, 4),
        (2, 999, 826, 119, 2, 0, 20, 0),
        (4, 622, 0, 136, 0, 63, 293, 4),
        (2, 740, 740, 19, 0, 614, 190, 2),
        (1000, 1000, 1000, 10, 0, 0, 190, 500),
        (1000, 1000, 1000, 10, 0, 500, 190, 1000),
    ]))
    suite.add("05_adversarial", "disk_to_side_two_minima", format_cases([
        (563, 304, 304, 0, 560, 36, 138, 563),
        (1000, 500, 500, 0, 999, 50, 179, 1000),
        (1000, 300, 300, 0, 995, 20, 160, 1000),
        (800, 400, 400, 0, 795, 40, 150, 800),
    ]))
    suite.add("05_adversarial", "side_to_side_via_disk", format_cases([
        (10, 100, 99, 0, 10, 99, 180, 10),
        (10, 100, 99, 0, 10, 99, 143, 10),
        (10, 100, 1, 0, 10, 1, 160, 10),
        (100, 1000, 995, 20, 100, 990, 200, 100),
        (100, 1000, 5, 350, 100, 10, 170, 100),
        (100, 1000, 1000, 0, 100, 950, 180, 100),
        (100, 1000, 0, 0, 100, 50, 180, 100),
    ]))
    suite.add("05_adversarial", "top_to_bottom_flat_obtuse", format_cases([
        (1000, 50, 50, 0, 1000, 0, 179, 1000),
        (1000, 50, 50, 0, 999, 0, 179, 1000),
        (1000, 1, 1, 0, 999, 0, 178, 999),
        (1000, 1, 1, 0, 999, 0, 179, 999),
        (1000, 2, 2, 0, 1000, 0, 179, 1000),
        (1000, 10, 10, 0, 999, 0, 175, 998),
    ]))
    suite.add("05_adversarial", "two_local_minima_and_caps", format_cases([
        (1000, 1000, 1000, 0, 500, 0, 90, 500),
        (1000, 1000, 1000, 0, 800, 0, 150, 800),
        (1000, 1000, 1000, 0, 900, 0, 170, 100),
        (1000, 100, 100, 0, 900, 0, 170, 100),
        (1000, 10, 10, 0, 950, 0, 175, 950),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive = []
    pts = [
        (0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 90, 2), (0, 180, 2),
        (1, 0, 2), (1, 90, 2), (1, 180, 2),
        (2, 0, 0), (2, 0, 1), (2, 0, 2), (2, 90, 2), (2, 180, 2),
    ]
    for i in range(len(pts)):
        for j in range(i, len(pts)):
            p1, p2 = pts[i], pts[j]
            exhaustive.append((2, 2, p1[0], p1[1], p1[2], p2[0], p2[1], p2[2]))
    suite.add("07_exhaustive", "r2_h2_all_pairs", format_cases(exhaustive))

    max_in_cases = []
    for i in range(MAX_CASES):
        ang1 = 100 + (i % 260)
        ang2 = 100 + ((i * 7 + 89) % 260)
        max_in_cases.append((1000, 1000, 1000, ang1, 1000, 1000 - (i % 2) * 1000, ang2, 1000))
    suite.add("08_max_input", "thousand_max_tokens", format_cases(max_in_cases))

    max_out_cases = []
    for i in range(MAX_CASES):
        r1 = i % 101
        r2 = (i * 3) % 101
        a1 = i % 360
        a2 = (a1 + 180 - (i % 20)) % 360
        if i % 2 == 0:
            max_out_cases.append((1000, 1000, 1000, a1, r1, 0, a2, r2))
        else:
            max_out_cases.append((1000, 1000, 0, a1, r1, 1000, a2, r2))
    suite.add("09_max_output", "thousand_max_distance", format_cases(max_out_cases))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n  4  \n\n  5   10\n   10   0   3 \n\n  5   0   5\n\n"
              "90\n49\n49\n312\n39\n0\n52\n65\n\n"
              "10 100\n 99 0 10\n 99 180 10\n\n"
              "1000 1000\n1000 0 0\n0 180 0\n",
              raw=True)

    state_cases = []
    for i in range(40):
        if i % 4 == 0:
            state_cases.append((0, 0, 0, 0, 0, 0, 0, 0))
        elif i % 4 == 1:
            state_cases.append((1000, 1000, 1000, 0, 0, 0, 180, 0))
        elif i % 4 == 2:
            state_cases.append((90, 49, 49, 312, 39, 0, 52, 65))
        else:
            state_cases.append((5, 10, 10, 0, 3, 5, 0, 5))
    suite.add("11_state", "repeated_alternating", format_cases(state_cases))

    suite.add("12_numeric", "numeric_extremes", format_cases([
        (1000, 1000, 1000, 0, 0, 0, 0, 0),
        (1000, 1000, 1000, 0, 1000, 1000, 180, 1000),
        (1000, 1000, 1000, 0, 1000, 0, 0, 1000),
        (1000, 0, 0, 0, 1000, 0, 60, 1000),
        (1000, 0, 0, 0, 1000, 0, 90, 1000),
        (1000, 0, 0, 0, 1000, 0, 120, 1000),
        (1000, 1000, 500, 0, 1000, 500, 180, 1000),
        (1000, 1000, 500, 0, 1000, 500, 179, 1000),
        (1000, 1000, 0, 0, 1000, 1000, 180, 1000),
        (999, 999, 999, 0, 999, 0, 179, 998),
        (1, 1, 1, 0, 1, 0, 1, 1),
        (1, 1000, 1000, 0, 1, 0, 180, 1),
    ]))

    long_rng = random.Random(20269999)
    long_run = []
    for i in range(MAX_CASES):
        R = long_rng.randint(500, 1000)
        H = long_rng.randint(1, 200) if i % 2 == 0 else long_rng.randint(200, 1000)
        r1 = long_rng.randint(R // 2, R)
        r2 = long_rng.randint(R // 2, R)
        a1 = long_rng.randint(0, 359)
        a2 = (a1 + long_rng.randint(80, 180)) % 360
        long_run.append((R, H, H, a1, r1, 0, a2, r2))
    suite.add("13_long_run", "thousand_top_to_bottom", format_cases(long_run))

    extreme_rng = random.Random(20267777)
    extreme = []
    for i in range(MAX_CASES):
        R = 1000
        H = 1000 if i % 3 != 0 else extreme_rng.randint(1, 15)
        a1 = extreme_rng.randint(100, 359)
        a2 = (a1 + extreme_rng.randint(120, 180)) % 360
        if i % 4 == 0:
            extreme.append((R, H, H, a1, extreme_rng.randint(0, 1000), 0, a2, extreme_rng.randint(0, 1000)))
        elif i % 4 == 1:
            off1 = extreme_rng.randint(0, min(H, 5))
            off2 = extreme_rng.randint(0, min(H, 5))
            extreme.append((R, H, H - off1, a1, R, H - off2, a2, R))
        elif i % 4 == 2:
            extreme.append((R, H, H, a1, extreme_rng.randint(900, 1000), extreme_rng.randint(1, H), a2, R))
        else:
            extreme.append((R, H, H, a1, 0, 0, a2, 0))
    suite.add("14_extreme", "thousand_combined_maxima", format_cases(extreme))

    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl",
              "0003\r\n"
              "\t005\t010  \r\n"
              "010\t000\t003\r\n"
              "005   000   005  \r\n"
              "\r\n"
              "0090 0049\r\n"
              "0049 0312 0039\r\n"
              "0000 0052 0065\r\n"
              "1000\t1000\r\n"
              "1000 0359 1000\r\n"
              "0000 0001 1000",
              raw=True)

    suite.skip("16_recursion", "Closed-form surface geometry uses constant-depth loops with no graphs, trees, or recursive state.")
    suite.skip("17_memory", "Each test case takes eight integers in O(1) memory; the statement has no arrays or grids to store.")

    suite.add("18_precision", "small_angle_cancellation", format_cases([
        (1000, 1000, 1000, 0, 1000, 1000, 1, 1000),
        (1000, 1000, 1000, 0, 999, 1000, 1, 1000),
        (1000, 1000, 1000, 0, 999, 999, 1, 1000),
        (1000, 1, 1, 0, 1000, 0, 1, 1000),
        (1, 1000, 1000, 0, 1, 0, 1, 1),
    ]))
    suite.add("18_precision", "flat_aspect_ratios", format_cases([
        (1000, 1, 1, 0, 999, 0, 179, 999),
        (1000, 1, 1, 0, 1000, 0, 179, 1000),
        (1000, 1, 1, 0, 1000, 0, 180, 1000),
        (1000, 1, 1, 0, 999, 0, 180, 999),
        (999, 2, 2, 0, 998, 0, 179, 998),
        (389, 22, 22, 0, 141, 0, 178, 389),
    ]))
    suite.add("18_precision", "cancellation_and_aspect_ratios", format_cases([
        (1, 1000, 1000, 0, 1, 0, 179, 1),
        (1000, 1000, 1000, 0, 1000, 1000, 60, 1000),
        (1000, 1000, 1000, 0, 1000, 1000, 90, 1000),
        (1000, 1000, 1000, 0, 1000, 1000, 120, 1000),
        (1000, 50, 50, 0, 1, 0, 179, 1),
        (999, 50, 50, 0, 998, 0, 179, 998),
        (718, 294, 294, 0, 9, 0, 175, 718),
    ]))

    suite.skip("19_collision", "The algorithm uses no hash tables, maps, or key lookups across the eight integers per case.")

    suite.add("20_heuristic_trap", "side_only_trap", format_cases([
        (10, 100, 99, 0, 10, 99, 180, 10),
        (10, 100, 95, 0, 10, 95, 180, 10),
        (10, 100, 99, 0, 10, 99, 143, 10),
        (10, 100, 1, 0, 10, 1, 150, 10),
    ]))
    suite.add("20_heuristic_trap", "vertical_jump_trap", format_cases([
        (90, 49, 49, 312, 39, 0, 52, 65),
        (500, 50, 50, 0, 480, 0, 140, 470),
        (500, 50, 50, 0, 499, 0, 170, 499),
        (100, 10, 10, 0, 90, 0, 179, 90),
    ]))
    suite.add("20_heuristic_trap", "naive_solver_traps", format_cases([
        (563, 304, 304, 0, 560, 36, 138, 563),
        (1000, 300, 300, 0, 995, 20, 160, 1000),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
