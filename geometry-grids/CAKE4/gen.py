#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 60

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

DEC_ZERO = Decimal(0)
DEC_HALF = Decimal("0.5")
DEC_ONE = Decimal(1)
DEC_NEG_ONE = Decimal(-1)
DEC_TWO = Decimal(2)
DEC_EPS = Decimal("1e-35")
SCALE_INT = 10_000_000_000
MAX_COEFF = Decimal(10000)


def cross_int(ax: int, ay: int, bx: int, by: int, cx: int, cy: int) -> int:
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def normalize_int_poly(pts: list[tuple[int, int]]) -> list[tuple[int, int]]:
    cleaned: list[tuple[int, int]] = []
    for pt in pts:
        if not cleaned or pt != cleaned[-1]:
            cleaned.append(pt)
    while len(cleaned) > 1 and cleaned[-1] == cleaned[0]:
        cleaned.pop()
    reduced: list[tuple[int, int]] = []
    m = len(cleaned)
    for i in range(m):
        p = cleaned[(i - 1) % m]
        c = cleaned[i]
        n = cleaned[(i + 1) % m]
        if cross_int(p[0], p[1], c[0], c[1], n[0], n[1]) != 0:
            reduced.append(c)
    area2 = sum(
        reduced[i][0] * reduced[(i + 1) % len(reduced)][1]
        - reduced[(i + 1) % len(reduced)][0] * reduced[i][1]
        for i in range(len(reduced))
    )
    if area2 < 0:
        reduced.reverse()
    return reduced


def is_strictly_convex_positive(pts: list[tuple[int, int]]) -> bool:
    if len(pts) < 3 or len(pts) > 20:
        return False
    for x, y in pts:
        if x < -1000 or x > 1000 or y < -1000 or y > 1000:
            return False
    norm = normalize_int_poly(pts)
    if len(norm) < 3:
        return False
    for i in range(len(norm)):
        a = norm[i]
        b = norm[(i + 1) % len(norm)]
        c = norm[(i + 2) % len(norm)]
        if cross_int(a[0], a[1], b[0], b[1], c[0], c[1]) <= 0:
            return False
    return True


def poly_area2(pts: list[tuple[int, int]]) -> int:
    m = len(pts)
    return abs(sum(pts[i][0] * pts[(i + 1) % m][1] - pts[(i + 1) % m][0] * pts[i][1] for i in range(m)))


def polygons_disjoint(poly_a: list[tuple[int, int]], poly_b: list[tuple[int, int]]) -> bool:
    for poly in (poly_a, poly_b):
        m = len(poly)
        for i in range(m):
            ax, ay = poly[i]
            bx, by = poly[(i + 1) % m]
            nx = -(by - ay)
            ny = bx - ax
            min_a = min(nx * x + ny * y for x, y in poly_a)
            max_a = max(nx * x + ny * y for x, y in poly_a)
            min_b = min(nx * x + ny * y for x, y in poly_b)
            max_b = max(nx * x + ny * y for x, y in poly_b)
            if max_a < min_b or max_b < min_a:
                return True
    return False


def clip_half_plane(
    poly: list[tuple[Decimal, Decimal]],
    nx: Decimal,
    ny: Decimal,
    bound: Decimal,
) -> list[tuple[Decimal, Decimal]]:
    out: list[tuple[Decimal, Decimal]] = []
    m = len(poly)
    for i in range(m):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % m]
        da = nx * ax + ny * ay - bound
        db = nx * bx + ny * by - bound
        in_a = da <= DEC_ZERO
        in_b = db <= DEC_ZERO
        if in_a and in_b:
            out.append((bx, by))
        elif in_a and not in_b:
            t = da / (da - db)
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
        elif not in_a and in_b:
            t = da / (da - db)
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
            out.append((bx, by))
    return out


def decimal_area2(poly: list[tuple[Decimal, Decimal]]) -> Decimal:
    m = len(poly)
    if m < 3:
        return DEC_ZERO
    ox, oy = poly[0]
    total = DEC_ZERO
    for i in range(1, m - 1):
        ax = poly[i][0] - ox
        ay = poly[i][1] - oy
        bx = poly[i + 1][0] - ox
        by = poly[i + 1][1] - oy
        total += ax * by - ay * bx
    return abs(total)


def clip_half_plane_float(
    poly: list[tuple[float, float]],
    nx: float,
    ny: float,
    bound: float,
) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    m = len(poly)
    for i in range(m):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % m]
        da = nx * ax + ny * ay - bound
        db = nx * bx + ny * by - bound
        in_a = da <= 0.0
        in_b = db <= 0.0
        if in_a and in_b:
            out.append((bx, by))
        elif in_a and not in_b:
            t = da / (da - db)
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
        elif not in_a and in_b:
            t = da / (da - db)
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
            out.append((bx, by))
    return out


def float_area2(poly: list[tuple[float, float]]) -> float:
    m = len(poly)
    if m < 3:
        return 0.0
    ox, oy = poly[0]
    total = 0.0
    for i in range(1, m - 1):
        ax = poly[i][0] - ox
        ay = poly[i][1] - oy
        bx = poly[i + 1][0] - ox
        by = poly[i + 1][1] - oy
        total += ax * by - ay * bx
    return abs(total)


def bisector_float(
    poly: list[tuple[float, float]],
    total_area2: float,
    nx: float,
    ny: float,
) -> float:
    vals = [nx * x + ny * y for x, y in poly]
    lo = min(vals)
    hi = max(vals)
    half_area2 = total_area2 * 0.5
    for _ in range(70):
        mid = (lo + hi) * 0.5
        if mid == lo or mid == hi:
            break
        if float_area2(clip_half_plane_float(poly, nx, ny, mid)) < half_area2:
            lo = mid
        else:
            hi = mid
    return (lo + hi) * 0.5


def clip_half_plane_with_chord(
    poly: list[tuple[Decimal, Decimal]],
    nx: Decimal,
    ny: Decimal,
    bound: Decimal,
) -> tuple[list[tuple[Decimal, Decimal]], Decimal]:
    out: list[tuple[Decimal, Decimal]] = []
    hits: list[tuple[Decimal, Decimal]] = []
    m = len(poly)
    for i in range(m):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % m]
        da = nx * ax + ny * ay - bound
        db = nx * bx + ny * by - bound
        in_a = da <= DEC_ZERO
        in_b = db <= DEC_ZERO
        if in_a and in_b:
            out.append((bx, by))
            if db == DEC_ZERO:
                hits.append((bx, by))
        elif in_a and not in_b:
            t = da / (da - db)
            pt = (ax + (bx - ax) * t, ay + (by - ay) * t)
            out.append(pt)
            hits.append(pt)
        elif not in_a and in_b:
            t = da / (da - db)
            pt = (ax + (bx - ax) * t, ay + (by - ay) * t)
            out.append(pt)
            hits.append(pt)
            out.append((bx, by))
    chord_len = DEC_ZERO
    if len(hits) >= 2:
        tx = -ny
        ty = nx
        projs = [tx * x + ty * y for x, y in hits]
        chord_len = max(projs) - min(projs)
    return out, chord_len


def bisector_by_clipping(
    poly: list[tuple[Decimal, Decimal]],
    total_area2: Decimal,
    nx: Decimal,
    ny: Decimal,
) -> Decimal:
    vals = [nx * x + ny * y for x, y in poly]
    lo = min(vals)
    hi = max(vals)
    half_area2 = total_area2 * DEC_HALF
    fpoly = [(float(x), float(y)) for x, y in poly]
    ftot = float(total_area2)
    guess = Decimal(str(bisector_float(fpoly, ftot, float(nx), float(ny))))
    if guess < lo or guess > hi:
        guess = (lo + hi) * DEC_HALF
    cur = guess
    for _ in range(45):
        part, chord_len = clip_half_plane_with_chord(poly, nx, ny, cur)
        diff2 = decimal_area2(part) - half_area2
        if diff2 == DEC_ZERO or abs(diff2) <= total_area2 * Decimal("1e-45"):
            return cur
        if diff2 < DEC_ZERO:
            lo = cur
        else:
            hi = cur
        if chord_len > DEC_ZERO:
            nxt = cur - (diff2 * DEC_HALF) / chord_len
            if lo < nxt < hi:
                cur = nxt
                continue
        nxt = (lo + hi) * DEC_HALF
        if nxt == cur or nxt == lo or nxt == hi:
            return nxt
        cur = nxt
    return cur


def solve_pair_oracle(
    pts_a: list[tuple[int, int]],
    pts_b: list[tuple[int, int]],
) -> tuple[Decimal, Decimal]:
    norm_a = normalize_int_poly(pts_a)
    norm_b = normalize_int_poly(pts_b)
    dec_a = [(Decimal(x), Decimal(y)) for x, y in norm_a]
    dec_b = [(Decimal(x), Decimal(y)) for x, y in norm_b]
    flt_a = [(float(x), float(y)) for x, y in norm_a]
    flt_b = [(float(x), float(y)) for x, y in norm_b]
    area2_a = decimal_area2(dec_a)
    area2_b = decimal_area2(dec_b)

    def gap(s: Decimal, use_y_major: bool) -> Decimal:
        if use_y_major:
            return bisector_by_clipping(dec_b, area2_b, s, DEC_ONE) - bisector_by_clipping(dec_a, area2_a, s, DEC_ONE)
        return bisector_by_clipping(dec_b, area2_b, DEC_ONE, s) - bisector_by_clipping(dec_a, area2_a, DEC_ONE, s)

    bound_lo = Decimal("-1.01")
    bound_hi = Decimal("1.01")

    def float_solve_bracket_ext(
        use_y_major: bool,
    ) -> tuple[Decimal, Decimal]:
        area_a = float_area2(flt_a)
        area_b = float_area2(flt_b)

        def fgap(s: float) -> float:
            if use_y_major:
                return bisector_float(flt_b, area_b, s, 1.0) - bisector_float(flt_a, area_a, s, 1.0)
            return bisector_float(flt_b, area_b, 1.0, s) - bisector_float(flt_a, area_a, 1.0, s)

        lo = -1.01
        hi = 1.01
        lo_pos = fgap(lo) > 0.0
        for _ in range(55):
            mid = (lo + hi) * 0.5
            if mid == lo or mid == hi:
                break
            if (fgap(mid) > 0.0) == lo_pos:
                lo = mid
            else:
                hi = mid
        pad = max(1e-7, (hi - lo) * 16.0)
        d_lo = max(bound_lo, Decimal(str(lo - pad)))
        d_hi = min(bound_hi, Decimal(str(hi + pad)))
        return d_lo, d_hi

    def refine_branch(use_y_major: bool) -> Decimal:
        lo, hi = float_solve_bracket_ext(use_y_major)
        g_lo = gap(lo, use_y_major)
        g_hi = gap(hi, use_y_major)
        if abs(g_lo) <= DEC_EPS:
            return lo
        if abs(g_hi) <= DEC_EPS:
            return hi
        if (g_lo > DEC_ZERO) == (g_hi > DEC_ZERO):
            lo = bound_lo
            hi = bound_hi
            g_lo = gap(lo, use_y_major)
            g_hi = gap(hi, use_y_major)
        for _ in range(80):
            if abs(hi - lo) <= Decimal("1e-35"):
                break
            if g_hi != g_lo:
                mid = lo - g_lo * (hi - lo) / (g_hi - g_lo)
                if not (lo < mid < hi):
                    mid = (lo + hi) * DEC_HALF
            else:
                mid = (lo + hi) * DEC_HALF
            if mid == lo or mid == hi:
                break
            g_mid = gap(mid, use_y_major)
            if abs(g_mid) <= DEC_EPS:
                return mid
            if (g_mid > DEC_ZERO) == (g_lo > DEC_ZERO):
                lo, g_lo = mid, g_mid
            else:
                hi, g_hi = mid, g_mid
        return (lo + hi) * DEC_HALF

    g_neg1 = gap(bound_lo, True)
    g_pos1 = gap(bound_hi, True)
    if abs(g_neg1) <= DEC_EPS:
        k = -bound_lo
        b = bisector_by_clipping(dec_a, area2_a, bound_lo, DEC_ONE)
    elif abs(g_pos1) <= DEC_EPS:
        k = -bound_hi
        b = bisector_by_clipping(dec_a, area2_a, bound_hi, DEC_ONE)
    elif (g_neg1 > DEC_ZERO) != (g_pos1 > DEC_ZERO):
        s = refine_branch(True)
        k = -s
        b = bisector_by_clipping(dec_a, area2_a, s, DEC_ONE)
    else:
        g2_neg1 = gap(bound_lo, False)
        g2_pos1 = gap(bound_hi, False)
        if abs(g2_neg1) <= DEC_EPS:
            k = -DEC_ONE / bound_lo
            b = bisector_by_clipping(dec_a, area2_a, DEC_ONE, bound_lo) / bound_lo
        elif abs(g2_pos1) <= DEC_EPS:
            k = -DEC_ONE / bound_hi
            b = bisector_by_clipping(dec_a, area2_a, DEC_ONE, bound_hi) / bound_hi
        else:
            s = refine_branch(False)
            off = bisector_by_clipping(dec_a, area2_a, DEC_ONE, s)
            k = -DEC_ONE / s
            b = off / s

    res_a = abs(decimal_area2(clip_half_plane(dec_a, -k, DEC_ONE, b)) - area2_a * DEC_HALF) / area2_a
    res_b = abs(decimal_area2(clip_half_plane(dec_b, -k, DEC_ONE, b)) - area2_b * DEC_HALF) / area2_b
    assert res_a < Decimal("1e-20"), f"poly A residual {res_a}"
    assert res_b < Decimal("1e-20"), f"poly B residual {res_b}"
    return k, b


def format_decimal(value: Decimal) -> str:
    neg = value < DEC_ZERO
    mag = -value if neg else value
    scaled = int((mag * Decimal(SCALE_INT) + DEC_HALF).to_integral_value(rounding="ROUND_FLOOR"))
    if scaled == 0:
        return "0"
    whole = scaled // SCALE_INT
    frac = scaled % SCALE_INT
    sign = "-" if neg else ""
    if frac == 0:
        return f"{sign}{whole}"
    frac_str = f"{frac:010d}".rstrip("0")
    return f"{sign}{whole}.{frac_str}"


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    assert 1 <= t <= 100
    lines: list[str] = []
    for case_idx in range(1, t + 1):
        n1 = int(tokens[pos])
        pos += 1
        p1 = [(int(tokens[pos + 2 * i]), int(tokens[pos + 2 * i + 1])) for i in range(n1)]
        pos += 2 * n1
        n2 = int(tokens[pos])
        pos += 1
        p2 = [(int(tokens[pos + 2 * i]), int(tokens[pos + 2 * i + 1])) for i in range(n2)]
        pos += 2 * n2
        assert is_strictly_convex_positive(p1), f"invalid poly1 in case {case_idx}: {p1}"
        assert is_strictly_convex_positive(p2), f"invalid poly2 in case {case_idx}: {p2}"
        assert polygons_disjoint(p1, p2), f"overlapping polygons in case {case_idx}"
        k, b = solve_pair_oracle(p1, p2)
        assert abs(k) <= MAX_COEFF and abs(b) <= MAX_COEFF, f"coeff out of bounds k={k} b={b}"
        lines.append(f"Case #{case_idx}: {format_decimal(k)} {format_decimal(b)}")
    assert pos == len(tokens)
    return "\n".join(lines) + "\n"


def format_case_input(pairs: list[tuple[list[tuple[int, int]], list[tuple[int, int]]]]) -> str:
    parts = [str(len(pairs))]
    for p1, p2 in pairs:
        parts.append(str(len(p1)))
        for x, y in p1:
            parts.append(f"{x} {y}")
        parts.append(str(len(p2)))
        for x, y in p2:
            parts.append(f"{x} {y}")
    return "\n".join(parts) + "\n"


def hull_ccw(pts: list[tuple[int, int]]) -> list[tuple[int, int]]:
    uniq = sorted(set(pts))
    if len(uniq) <= 2:
        return uniq
    lower: list[tuple[int, int]] = []
    for p in uniq:
        while len(lower) >= 2 and cross_int(lower[-2][0], lower[-2][1], lower[-1][0], lower[-1][1], p[0], p[1]) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[int, int]] = []
    for p in reversed(uniq):
        while len(upper) >= 2 and cross_int(upper[-2][0], upper[-2][1], upper[-1][0], upper[-1][1], p[0], p[1]) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def make_convex_ngon(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    target_n: int,
    phase: float = 0.0,
) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    steps = max(target_n * 3, 24)
    for i in range(steps):
        ang = phase + 2.0 * math.pi * i / steps
        x = max(-1000, min(1000, int(round(cx + rx * math.cos(ang)))))
        y = max(-1000, min(1000, int(round(cy + ry * math.sin(ang)))))
        pts.append((x, y))
    hull = hull_ccw(pts)
    if len(hull) > target_n:
        selected = [hull[(i * len(hull)) // target_n] for i in range(target_n)]
        hull = hull_ccw(selected)
    return hull


def make_exact_20gon(cx: int, cy: int, rx: int, ry: int, phase: float = 0.0) -> list[tuple[int, int]]:
    for extra in range(0, 40):
        rx_try = max(12, rx + extra)
        ry_try = max(12, ry + extra)
        hull = make_convex_ngon(cx, cy, rx_try, ry_try, 20, phase)
        if len(hull) == 20:
            return hull
    raise RuntimeError(f"could not build 20-gon at ({cx}, {cy})")


def make_valid_pair(
    rng: random.Random,
    max_n: int = 20,
    min_n: int = 3,
    coord_lim: int = 1000,
    max_k: Decimal = Decimal(9999),
    max_b: Decimal = Decimal(9999),
) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    for _ in range(200):
        n1 = rng.randint(min_n, max_n)
        n2 = rng.randint(min_n, max_n)
        r1 = rng.uniform(5.0, min(220.0, coord_lim * 0.25))
        r2 = rng.uniform(5.0, min(220.0, coord_lim * 0.25))
        ang = rng.uniform(0.0, 2.0 * math.pi)
        dist = r1 + r2 + rng.uniform(3.0, min(500.0, coord_lim * 0.6))
        mx = rng.uniform(-coord_lim + r1 + r2 + 20, coord_lim - r1 - r2 - 20)
        my = rng.uniform(-coord_lim + r1 + r2 + 20, coord_lim - r1 - r2 - 20)
        c1x = mx - 0.5 * dist * math.cos(ang)
        c1y = my - 0.5 * dist * math.sin(ang)
        c2x = mx + 0.5 * dist * math.cos(ang)
        c2y = my + 0.5 * dist * math.sin(ang)
        if max(abs(c1x) + r1, abs(c1y) + r1, abs(c2x) + r2, abs(c2y) + r2) > coord_lim - 2:
            continue
        p1 = make_convex_ngon(c1x, c1y, r1, r1 * rng.uniform(0.4, 1.0), n1, rng.uniform(0, math.pi))
        p2 = make_convex_ngon(c2x, c2y, r2, r2 * rng.uniform(0.4, 1.0), n2, rng.uniform(0, math.pi))
        if not (is_strictly_convex_positive(p1) and is_strictly_convex_positive(p2)):
            continue
        if not polygons_disjoint(p1, p2):
            continue
        if rng.random() < 0.5:
            p1 = list(reversed(p1))
        if rng.random() < 0.5:
            p2 = list(reversed(p2))
        k, b = solve_pair_oracle(p1, p2)
        if abs(k) <= max_k and abs(b) <= max_b:
            return p1, p2
    raise RuntimeError("failed to generate valid random pair")


def make_max_input_case() -> tuple[str, int]:
    base_a = make_exact_20gon(-750, -750, 230, 230, 0.05)
    base_b = make_exact_20gon(-260, -750, 155, 155, 0.19)
    assert len(base_a) == 20 and len(base_b) == 20
    assert polygons_disjoint(base_a, base_b)
    fixed_pairs = []
    for idx in range(100):
        dx = idx % 10
        dy = idx // 10
        a = [(x + dx, y + dy) for x, y in base_a]
        b = [(x + dx, y + dy) for x, y in base_b]
        if idx % 2 == 0:
            fixed_pairs.append((a, b))
        else:
            fixed_pairs.append((list(reversed(a)), list(reversed(b))))
    text = format_case_input(fixed_pairs)
    return text, len(text.encode("utf-8"))


def make_extreme_output_text() -> str:
    pairs = []
    for idx in range(100):
        dy_shift = idx % 10
        dx_shift = idx // 10
        h1 = 2 + (idx % 3)
        h2 = 3 + ((idx // 3) % 4)
        p1 = [(1, -1000 + dy_shift), (2, -1000 + dy_shift), (1, -1000 + dy_shift + h1)]
        p2 = [(1, 998 - dx_shift - h2), (3, 998 - dx_shift - h2), (1, 998 - dx_shift)]
        if idx % 2 == 1:
            p1 = [(-x, y) for x, y in p1]
            p2 = [(-x, y) for x, y in p2]
        k, b = solve_pair_oracle(p1, p2)
        if abs(k) > Decimal("9999") or abs(b) > Decimal("9999"):
            p1 = [(1, -1000 + dy_shift), (2, -1000 + dy_shift), (1, -996 + dy_shift)]
            p2 = [(1, 995 - dx_shift), (3, 995 - dx_shift), (1, 999 - dx_shift)]
            if idx % 2 == 1:
                p1 = [(-x, y) for x, y in p1]
                p2 = [(-x, y) for x, y in p2]
            k, b = solve_pair_oracle(p1, p2)
        assert abs(k) <= MAX_COEFF and abs(b) <= MAX_COEFF, (idx, k, b)
        pairs.append((p1, p2))
    return format_case_input(pairs)


def main() -> None:
    sample_text = (
        "2\n"
        "3\n0 0\n1 1\n0 2\n"
        "3\n2 1\n3 0\n3 2\n"
        "4\n0 0\n1 0\n1 1\n0 1\n"
        "4\n2 2\n3 2\n3 3\n2 3\n"
    )
    sample_expected = "Case #1: 0 1\nCase #2: 1 0\n"
    assert oracle(sample_text) == sample_expected

    max_in_text, max_in_bytes = make_max_input_case()
    max_out_text = make_extreme_output_text()
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "CAKE4",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )
    suite.skip(
        "16_recursion",
        "Problem uses iterative polygon sweep and bisection with no recursive graph or tree depth",
    )
    suite.skip(
        "17_memory",
        "Statement caps each polygon at 20 vertices and 100 cases so working memory stays under 1 KB",
    )
    suite.skip(
        "19_collision",
        "Problem has no keys, strings, or hash tables so anti-hash collision inputs do not apply",
    )

    suite.sample(sample_text)

    suite.add(
        "02_tiny",
        "unit_triangles_horizontal",
        format_case_input([
            ([(0, 0), (1, 0), (0, 1)], [(5, 0), (6, 0), (5, 1)]),
        ]),
    )
    suite.add(
        "02_tiny",
        "unit_triangles_neg_slope",
        format_case_input([
            ([(0, 10), (1, 10), (0, 11)], [(10, 0), (11, 0), (10, 1)]),
        ]),
    )
    suite.add(
        "02_tiny",
        "unit_squares_diagonal",
        format_case_input([
            ([(0, 0), (1, 0), (1, 1), (0, 1)], [(1, 2), (2, 2), (2, 3), (1, 3)]),
        ]),
    )

    suite.add(
        "03_boundary",
        "coord_extremes_horizontal",
        format_case_input([
            ([(-1000, -1000), (-999, -1000), (-1000, -999)], [(999, -1000), (1000, -1000), (1000, -999)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "coord_extremes_diagonal_pos",
        format_case_input([
            ([(-1000, -1000), (-990, -1000), (-990, -990), (-1000, -990)], [(990, 990), (1000, 990), (1000, 1000), (990, 1000)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "coord_extremes_diagonal_neg",
        format_case_input([
            ([(-1000, 990), (-990, 990), (-990, 1000), (-1000, 1000)], [(990, -1000), (1000, -1000), (1000, -990), (990, -990)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "slope_plus_one",
        format_case_input([
            ([(0, 0), (4, 0), (4, 4), (0, 4)], [(10, 10), (16, 10), (16, 16), (10, 16)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "slope_minus_one",
        format_case_input([
            ([(0, 10), (4, 10), (4, 14), (0, 14)], [(10, 0), (14, 0), (14, 4), (10, 4)]),
        ]),
    )

    suite.add(
        "04_structured",
        "cw_and_ccw_mixed",
        format_case_input([
            ([(0, 0), (0, 5), (5, 5), (5, 0)], [(10, 2), (15, 2), (15, 7), (10, 7)]),
            ([(0, 0), (10, 0), (10, 5), (0, 5)], [(20, 0), (20, 10), (30, 10), (30, 0)]),
        ]),
    )
    suite.add(
        "04_structured",
        "symmetric_20gons",
        format_case_input([
            (make_exact_20gon(-300, -200, 120, 120, 0.0), make_exact_20gon(300, 200, 120, 120, 0.0)),
            (make_exact_20gon(-400, 100, 150, 80, 0.2), list(reversed(make_exact_20gon(400, -100, 150, 80, 0.5)))),
        ]),
    )
    suite.add(
        "04_structured",
        "parallel_rectangles",
        format_case_input([
            ([(0, 0), (100, 0), (100, 1), (0, 1)], [(200, 10), (300, 10), (300, 11), (200, 11)]),
            ([(-100, 0), (-99, 0), (-99, 100), (-100, 100)], [(-90, 200), (-89, 200), (-89, 300), (-90, 300)]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "thin_parallel_triangles_tiny_gap",
        format_case_input([
            ([(-998, -999), (1, 1), (1000, 1000)], [(-999, -1000), (-1, -1), (998, 999)]),
            ([(-999, -1000), (999, 998), (1000, 998)], [(-1000, -999), (999, 1000), (998, 1000)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "extreme_area_ratio",
        format_case_input([
            ([(-1000, -1000), (-999, -1000), (-1000, -999)], [(0, -500), (1000, -500), (1000, 500), (0, 500)]),
            ([(-1000, 999), (-999, 999), (-1000, 1000)], [(-500, -1000), (500, -1000), (500, 0), (-500, 0)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "steep_near_limit_slope",
        format_case_input([
            ([(1, -1000), (2, -1000), (1, -995)], [(1, 995), (3, 995), (1, 1000)]),
            ([(-1, -1000), (-2, -1000), (-1, -995)], [(-1, 995), (-3, 995), (-1, 1000)]),
        ]),
    )

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        pairs = [make_valid_pair(rng, max_n=20, min_n=3, coord_lim=1000) for _ in range(per_seed)]
        return format_case_input(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=6)

    ex_items: list[tuple[str, str]] = []
    idx = 0
    for dx in (0, 1):
        for dy in (0, 1, 2):
            p1 = [(0, 0), (2, 0), (1, 1 + dx)]
            p2 = [(5 + dx, 1 + dy), (7 + dx, 1 + dy), (6 + dx, 3 + dy)]
            ex_items.append((f"tri_{idx:02d}", format_case_input([(p1, p2)])))
            idx += 1
    for label, text in ex_items:
        suite.add("07_exhaustive", label, text)

    suite.add("08_max_input", "hundred_20gons", max_in_text)
    suite.add("09_max_output", "hundred_steep_lines", max_out_text)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  2  \n\n  3\n   0   0\n  1   1\n  0   2\n\n  3\n  2  1\n  3  0\n  3  2\n\n"
        "  4\n  0 0  1 0  1 1  0 1\n  4\n  2 2  3 2  3 3  2 3  \n\n",
    )

    state_pairs = []
    for i in range(10):
        state_pairs.append((
            [(i * 10, 0), (i * 10 + 3, 0), (i * 10 + 1, 4)],
            [(i * 10 + 5, 2), (i * 10 + 8, 2), (i * 10 + 8, 6)],
        ))
    state_pairs.append((
        [(-50, -50), (-40, -50), (-40, -40), (-50, -40)],
        [(40, -50), (50, -50), (50, -40), (40, -40)],
    ))
    state_pairs.append((
        [(0, 0), (1, 1), (0, 2)],
        [(2, 1), (3, 0), (3, 2)],
    ))
    suite.add("11_state", "repeated_varied", format_case_input(state_pairs))

    suite.add(
        "12_numeric",
        "max_slope_and_intercept_pos",
        format_case_input([
            ([(1, -1000), (2, -1000), (1, -996)], [(1, 996), (3, 996), (1, 1000)]),
        ]),
    )
    suite.add(
        "12_numeric",
        "max_slope_and_intercept_neg",
        format_case_input([
            ([(-1, -1000), (-2, -1000), (-1, -996)], [(-1, 996), (-3, 996), (-1, 1000)]),
        ]),
    )
    suite.add(
        "12_numeric",
        "zero_slope_large_intercept",
        format_case_input([
            ([(-1000, 990), (-990, 990), (-990, 1000), (-1000, 1000)], [(990, 990), (1000, 990), (1000, 1000), (990, 1000)]),
        ]),
    )

    long_rng = random.Random(20269991)
    long_pairs = [make_valid_pair(long_rng, max_n=20, min_n=12, coord_lim=1000) for _ in range(100)]
    suite.add("13_long_run", "hundred_mixed_large", format_case_input(long_pairs))

    extreme_pairs = []
    for idx in range(100):
        base_a = make_exact_20gon(-900 + (idx % 5) * 3, -900 + (idx // 20) * 3, 95, 95, idx * 0.03)
        base_b = make_exact_20gon(800 - (idx % 5) * 3, 800 - (idx // 20) * 3, 190, 90, idx * 0.07)
        if idx % 2 == 1:
            base_a = list(reversed(base_a))
        extreme_pairs.append((base_a, base_b))
    suite.add("14_extreme", "hundred_corner_20gons", format_case_input(extreme_pairs))

    envelope_raw = (
        "002\r\n"
        "\t03\t000\t000\r\n"
        "  01  01  \r\n"
        "000\t002\r\n"
        "03\r\n"
        "002 001\r\n"
        "003 000\r\n"
        "003 002\r\n"
        "04\r\n"
        "000 000   \r\n"
        "001 000\r\n"
        "001 001\r\n"
        "000 001\r\n"
        "04\r\n"
        "002 002\r\n"
        "003 002\r\n"
        "003 003\r\n"
        "002 003   "
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", envelope_raw, raw=True)

    suite.add(
        "18_precision",
        "steep_far_from_origin",
        format_case_input([
            ([(1, -1000), (2, -1000), (1, -999)], [(1, 998), (3, 998), (1, 1000)]),
            ([(0, -999), (2, -999), (0, -995)], [(0, 995), (3, 995), (0, 999)]),
            ([(-1, -1000), (-2, -1000), (-1, -997)], [(-1, 997), (-3, 997), (-1, 1000)]),
        ]),
    )
    suite.add(
        "18_precision",
        "tiny_vs_giant_shifted",
        format_case_input([
            ([(999, 999), (1000, 999), (999, 1000)], [(-1000, -1000), (0, -1000), (0, 0), (-1000, 0)]),
            ([(0, 0), (1, 0), (0, 1)], [(500, -1000), (1000, -1000), (1000, 1000), (500, 1000)]),
        ]),
    )
    suite.add(
        "18_precision",
        "near_collinear_edges",
        format_case_input([
            ([(-1000, -1000), (0, -999), (980, -997), (0, -995)], [(-980, 995), (0, 997), (1000, 1000), (0, 999)]),
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "area_centroid_mismatch_triangles",
        format_case_input([
            ([(0, 0), (100, 0), (1, 100)], [(200, 0), (300, 0), (299, 100)]),
            ([(0, 0), (10, 0), (0, 200)], [(20, 0), (30, 0), (30, 200)]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "vertex_average_trap_clustered_hull",
        format_case_input([
            ([(-100, 0), (-99, 10), (-98, 19), (-97, 27), (-95, 34), (-50, 0)], [(100, 0), (150, 0), (152, 10), (153, 20), (153, 30), (100, 30)]),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
