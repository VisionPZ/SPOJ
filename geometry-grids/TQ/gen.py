#!/usr/bin/env python3
from decimal import Decimal, getcontext
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

getcontext().prec = 80
EPS = Decimal("1e-50")
COORD_LIMIT = 14999
MAX_T = 999
MAX_INPUT_BYTES = 4 + MAX_T * 10 * 14
MAX_OUTPUT_BYTES = 9 * 13 + 90 * 14 + 900 * 15


def cross_int(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def area2_tri(t):
    return abs(cross_int(t[0], t[1], t[2]))


def area2_poly(p):
    total = 0
    count = len(p)
    for i in range(count):
        j = (i + 1) % count
        total += p[i][0] * p[j][1] - p[j][0] * p[i][1]
    return abs(total)


def cross_dec(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def dist_sq_dec(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def simplify_dec_poly(pts):
    count = len(pts)
    kept = []
    for i in range(count):
        prev_pt = pts[(i - 1) % count]
        curr_pt = pts[i]
        next_pt = pts[(i + 1) % count]
        c = cross_dec(prev_pt, curr_pt, next_pt)
        l1 = dist_sq_dec(prev_pt, curr_pt)
        l2 = dist_sq_dec(curr_pt, next_pt)
        scale = (l1 * l2).sqrt()
        if scale > 0 and abs(c) > EPS * scale:
            kept.append(curr_pt)
    return kept


def orient_ccw_dec(pts):
    total = Decimal(0)
    count = len(pts)
    for i in range(count):
        j = (i + 1) % count
        total += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    if total < 0:
        return list(reversed(pts))
    return list(pts)


def rigid_match(poly_a, poly_b):
    count = len(poly_a)
    if len(poly_b) != count:
        return False
    p0 = poly_a[0]
    p1 = poly_a[1]
    base_dx = p1[0] - p0[0]
    base_dy = p1[1] - p0[1]
    base_len2 = base_dx * base_dx + base_dy * base_dy
    if base_len2 == 0:
        return False
    base_len = base_len2.sqrt()
    ex = base_dx / base_len
    ey = base_dy / base_len
    local_a = []
    for pt in poly_a:
        dx = pt[0] - p0[0]
        dy = pt[1] - p0[1]
        u = dx * ex + dy * ey
        v = -dx * ey + dy * ex
        local_a.append((u, v))
    for reflect in (Decimal(1), Decimal(-1)):
        for start in range(count):
            for step in (1, -1):
                q0 = poly_b[start]
                q1 = poly_b[(start + step) % count]
                qdx = q1[0] - q0[0]
                qdy = q1[1] - q0[1]
                qlen2 = qdx * qdx + qdy * qdy
                if abs(qlen2 - base_len2) > EPS * (base_len2 + Decimal(1)):
                    continue
                qlen = qlen2.sqrt()
                fx = qdx / qlen
                fy = qdy / qlen
                matched = True
                for i in range(count):
                    u, v = local_a[i]
                    rv = v * reflect
                    tx = q0[0] + u * fx - rv * fy
                    ty = q0[1] + u * fy + rv * fx
                    target = poly_b[(start + i * step) % count]
                    err = max(abs(tx - target[0]), abs(ty - target[1]))
                    if err > Decimal("1e-40"):
                        matched = False
                        break
                if matched:
                    return True
    return False


def place_and_check(t1, t2, q_dec, q_len):
    for opp1 in range(3):
        a1 = t1[(opp1 + 1) % 3]
        b1 = t1[(opp1 + 2) % 3]
        p1 = t1[opp1]
        for flip1 in range(2):
            u1, v1 = (a1, b1) if flip1 == 0 else (b1, a1)
            u1d = (Decimal(u1[0]), Decimal(u1[1]))
            v1d = (Decimal(v1[0]), Decimal(v1[1]))
            p1d = (Decimal(p1[0]), Decimal(p1[1]))
            d1x = v1d[0] - u1d[0]
            d1y = v1d[1] - u1d[1]
            len1_sq = d1x * d1x + d1y * d1y
            len1 = len1_sq.sqrt()
            e1x = d1x / len1
            e1y = d1y / len1
            side1 = (p1d[0] - u1d[0]) * (-e1y) + (p1d[1] - u1d[1]) * e1x
            n1x, n1y = (-e1y, e1x) if side1 > 0 else (e1y, -e1x)
            for opp2 in range(3):
                a2 = t2[(opp2 + 1) % 3]
                b2 = t2[(opp2 + 2) % 3]
                p2 = t2[opp2]
                for flip2 in range(2):
                    u2, v2 = (a2, b2) if flip2 == 0 else (b2, a2)
                    u2d = (Decimal(u2[0]), Decimal(u2[1]))
                    v2d = (Decimal(v2[0]), Decimal(v2[1]))
                    p2d = (Decimal(p2[0]), Decimal(p2[1]))
                    d2x = v2d[0] - u2d[0]
                    d2y = v2d[1] - u2d[1]
                    len2_sq = d2x * d2x + d2y * d2y
                    len2 = len2_sq.sqrt()
                    e2x = d2x / len2
                    e2y = d2y / len2
                    pu = (p2d[0] - u2d[0]) * e2x + (p2d[1] - u2d[1]) * e2y
                    pv = abs((p2d[0] - u2d[0]) * (-e2y) + (p2d[1] - u2d[1]) * e2x)
                    q2x = u1d[0] + pu * e1x - pv * n1x
                    q2y = u1d[1] + pu * e1y - pv * n1y
                    q2d = (q2x, q2y)
                    if abs(len1_sq - len2_sq) == 0:
                        poly = [p1d, u1d, q2d, v1d]
                    elif len1_sq < len2_sq:
                        v2_placed = (u1d[0] + len2 * e1x, u1d[1] + len2 * e1y)
                        poly = [p1d, u1d, q2d, v2_placed, v1d]
                    else:
                        v2_placed = (u1d[0] + len2 * e1x, u1d[1] + len2 * e1y)
                        poly = [p1d, u1d, q2d, v2_placed, v1d]
                    simp = simplify_dec_poly(poly)
                    if len(simp) == q_len:
                        simp = orient_ccw_dec(simp)
                        if rigid_match(simp, q_dec):
                            return True
    return False


def oracle_case(t1, t2, q):
    a1 = area2_tri(t1)
    a2 = area2_tri(t2)
    aq = area2_poly(q)
    if a1 + a2 != aq:
        return False
    q_dec_raw = [(Decimal(pt[0]), Decimal(pt[1])) for pt in q]
    q_dec = orient_ccw_dec(simplify_dec_poly(q_dec_raw))
    return place_and_check(t1, t2, q_dec, len(q_dec))


def oracle_text(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    out = []
    for case_idx in range(1, t + 1):
        t1 = [(int(tokens[pos + 2 * i]), int(tokens[pos + 2 * i + 1])) for i in range(3)]
        pos += 6
        t2 = [(int(tokens[pos + 2 * i]), int(tokens[pos + 2 * i + 1])) for i in range(3)]
        pos += 6
        q = [(int(tokens[pos + 2 * i]), int(tokens[pos + 2 * i + 1])) for i in range(4)]
        pos += 8
        ans = "Yes" if oracle_case(t1, t2, q) else "No"
        out.append(f"Case #{case_idx}: {ans}")
    return "\n".join(out) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for t1, t2, q in cases:
        for pt in t1:
            lines.append(f"{pt[0]} {pt[1]}")
        for pt in t2:
            lines.append(f"{pt[0]} {pt[1]}")
        for pt in q:
            lines.append(f"{pt[0]} {pt[1]}")
    return "\n".join(lines) + "\n"


def in_bounds(pts):
    return all(-COORD_LIMIT <= x <= COORD_LIMIT and -COORD_LIMIT <= y <= COORD_LIMIT for x, y in pts)


def is_simple_quad_pos(q):
    if area2_poly(q) == 0:
        return False
    if len(set(q)) != 4:
        return False
    def seg_cross_strict(a, b, c, d):
        c1 = cross_int(a, b, c)
        c2 = cross_int(a, b, d)
        c3 = cross_int(c, d, a)
        c4 = cross_int(c, d, b)
        return (c1 * c2 < 0) and (c3 * c4 < 0)
    def on_seg(p, a, b):
        if cross_int(a, b, p) != 0:
            return False
        return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    for i in range(4):
        j = (i + 2) % 4
        a, b = q[i], q[(i + 1) % 4]
        c, d = q[j], q[(j + 1) % 4]
        if seg_cross_strict(a, b, c, d):
            return False
        if on_seg(a, c, d) or on_seg(b, c, d) or on_seg(c, a, b) or on_seg(d, a, b):
            return False
    for i in range(4):
        prev_pt = q[(i - 1) % 4]
        curr_pt = q[i]
        next_pt = q[(i + 1) % 4]
        if cross_int(prev_pt, curr_pt, next_pt) == 0:
            dx1 = curr_pt[0] - prev_pt[0]
            dy1 = curr_pt[1] - prev_pt[1]
            dx2 = next_pt[0] - curr_pt[0]
            dy2 = next_pt[1] - curr_pt[1]
            if dx1 * dx2 + dy1 * dy2 <= 0:
                return False
    return True


def transform_pts(pts, rng, allow_flip=True, shift_mode="random"):
    op = rng.randrange(8 if allow_flip else 4)
    out = []
    for x, y in pts:
        if op == 1:
            x, y = -y, x
        elif op == 2:
            x, y = -x, -y
        elif op == 3:
            x, y = y, -x
        elif op == 4:
            x, y = -x, y
        elif op == 5:
            x, y = y, x
        elif op == 6:
            x, y = x, -y
        elif op == 7:
            x, y = -y, -x
        out.append((x, y))
    min_x = min(x for x, _ in out)
    max_x = max(x for x, _ in out)
    min_y = min(y for _, y in out)
    max_y = max(y for _, y in out)
    if shift_mode == "negative":
        lo_x = -COORD_LIMIT - min_x
        hi_x = -10000 - max_x
        lo_y = -COORD_LIMIT - min_y
        hi_y = -10000 - max_y
        if lo_x <= hi_x and lo_y <= hi_y:
            dx = rng.randint(lo_x, hi_x)
            dy = rng.randint(lo_y, hi_y)
            return [(x + dx, y + dy) for x, y in out]
    lo_x = -COORD_LIMIT - min_x
    hi_x = COORD_LIMIT - max_x
    lo_y = -COORD_LIMIT - min_y
    hi_y = COORD_LIMIT - max_y
    dx = rng.randint(lo_x, hi_x) if lo_x <= hi_x else 0
    dy = rng.randint(lo_y, hi_y) if lo_y <= hi_y else 0
    return [(x + dx, y + dy) for x, y in out]


def shuffle_tri(t, rng):
    arr = list(t)
    rng.shuffle(arr)
    return arr


def rotate_quad(q, rng):
    arr = list(q)
    if rng.randrange(2):
        arr.reverse()
    shift = rng.randrange(4)
    return arr[shift:] + arr[:shift]


def make_pyth_transform(pts, px, py, pq):
    out = []
    for x, y in pts:
        nx = (x * px - y * py) // pq
        ny = (x * py + y * px) // pq
        out.append((nx, ny))
    return out


def make_valid_case_kind(rng, kind, max_span=500, shift_mode="random"):
    for _ in range(200):
        if kind == "convex_diag":
            a = (0, 0)
            b = (rng.randint(1, max_span), rng.randint(-max_span // 2, max_span // 2))
            p1 = (rng.randint(-max_span, max_span), rng.randint(1, max_span))
            p2 = (rng.randint(-max_span, max_span), rng.randint(-max_span, -1))
            if cross_int(a, b, p1) <= 0 or cross_int(a, b, p2) >= 0:
                continue
            q = [a, p2, b, p1]
            if not is_simple_quad_pos(q):
                continue
            if any(cross_int(q[(i - 1) % 4], q[i], q[(i + 1) % 4]) <= 0 for i in range(4)):
                continue
            t1 = [a, p2, b]
            t2 = [a, b, p1]
        elif kind == "concave_diag":
            v0 = (0, 0)
            v1 = (rng.randint(1, max_span), rng.randint(-max_span, max_span))
            v2 = (rng.randint(-max_span, -1), rng.randint(1, max_span))
            v3 = (rng.randint(-max_span, max_span), rng.randint(-max_span, -1))
            q = [v0, v1, v2, v3]
            if area2_poly(q) == 0:
                continue
            if cross_int(v0, v1, v2) <= 0 or cross_int(v0, v2, v3) <= 0:
                continue
            if cross_int(v3, v0, v1) >= 0:
                continue
            if not is_simple_quad_pos(q):
                continue
            t1 = [v0, v1, v2]
            t2 = [v0, v2, v3]
        elif kind == "concave_ext":
            len_a = rng.randint(1, max_span // 2)
            len_b = rng.randint(len_a + 1, max_span)
            h1 = rng.randint(1, max_span)
            h2 = rng.randint(1, max_span)
            a = (0, 0)
            b = (len_a, 0)
            d = (len_b, 0)
            p = (0, h1)
            q_pt = (0, -h2)
            t1 = [a, b, p]
            t2 = [a, d, q_pt]
            q = [p, q_pt, d, b]
            if rng.randrange(2):
                s = rng.randint(-max_span // 4, max_span // 4)
                p = (s * h1, h1)
                q_pt = (-s * h2, -h2)
                if not in_bounds([a, b, d, p, q_pt]):
                    continue
                t1 = [a, b, p]
                t2 = [a, d, q_pt]
                q = [p, q_pt, d, b]
        elif kind == "tri_180":
            left = rng.randint(1, max_span // 2)
            right = rng.randint(1, max_span // 2)
            height = rng.randint(1, max_span)
            skew = rng.randint(-max_span // 3, max_span // 3)
            p = (-left, 0)
            a = (0, 0)
            q_pt = (right, 0)
            b = (skew, height)
            t1 = [p, a, b]
            t2 = [a, q_pt, b]
            q = [p, a, q_pt, b]
        else:
            p = (-rng.randint(2, max_span // 2), 0)
            q_pt = (rng.randint(2, max_span // 2), 0)
            b = (rng.randint(-max_span // 3, max_span // 3), rng.randint(2, max_span))
            mid = ((p[0] + q_pt[0]) // 2, 0)
            if mid == p or mid == q_pt:
                continue
            dx = rng.randint(-max_span // 4, max_span // 4)
            split_pt = (dx, 0)
            if not (p[0] < split_pt[0] < q_pt[0]) or split_pt == mid:
                continue
            t1 = [p, split_pt, b]
            t2 = [split_pt, q_pt, b]
            q = [p, mid, q_pt, b]
        if not is_simple_quad_pos(q) or area2_tri(t1) == 0 or area2_tri(t2) == 0:
            continue
        t1_out = transform_pts(shuffle_tri(t1, rng), rng, True, shift_mode)
        t2_out = transform_pts(shuffle_tri(t2, rng), rng, True, shift_mode)
        q_out = transform_pts(rotate_quad(q, rng), rng, True, shift_mode)
        if in_bounds(t1_out) and in_bounds(t2_out) and in_bounds(q_out):
            return (t1_out, t2_out, q_out)
    raise RuntimeError(f"failed to generate kind={kind}")


def make_invalid_near_miss(rng, max_span=500, shift_mode="random"):
    kind = rng.choice(["convex_diag", "concave_diag", "concave_ext", "tri_180"])
    t1, t2, q = make_valid_case_kind(rng, kind, max_span=max_span, shift_mode=shift_mode)
    mode = rng.randrange(4)
    if mode == 0:
        idx = rng.randrange(3)
        dx = rng.choice([-1, 1])
        dy = rng.choice([-1, 0, 1])
        nt = list(t1)
        nx, ny = nt[idx][0] + dx, nt[idx][1] + dy
        if -COORD_LIMIT <= nx <= COORD_LIMIT and -COORD_LIMIT <= ny <= COORD_LIMIT:
            nt[idx] = (nx, ny)
            if area2_tri(nt) > 0:
                return (nt, t2, q)
    elif mode == 1:
        t1_alt = [(0, 0), (-1, 1), (1, 0)]
        t2_alt = [(0, 0), (0, 1), (1, 0)]
        q_alt = [(-1, 0), (0, 0), (1, 0), (0, 1)]
        scale = rng.randint(1, max(1, max_span // 2))
        t1_s = [(x * scale, y * scale) for x, y in t1_alt]
        t2_s = [(x * scale, y * scale) for x, y in t2_alt]
        q_s = [(x * scale, y * scale) for x, y in q_alt]
        return (
            transform_pts(t1_s, rng, True, shift_mode),
            transform_pts(t2_s, rng, True, shift_mode),
            transform_pts(q_s, rng, True, shift_mode),
        )
    elif mode == 2:
        s = rng.randint(1, max(2, max_span // 4))
        t1_s = [(0, 0), (2 * s, 0), (0, 2 * s)]
        t2_s = [(0, 0), (2 * s, 0), (0, 2 * s)]
        q_s = [(0, 0), (4 * s, 0), (4 * s, s), (0, s)]
        return (
            transform_pts(t1_s, rng, True, shift_mode),
            transform_pts(t2_s, rng, True, shift_mode),
            transform_pts(q_s, rng, True, shift_mode),
        )
    s = rng.randint(2, max(3, max_span // 4))
    q_s = [(0, 0), (2 * s, 0), (2 * s, s), (0, s)]
    t1_s = [(0, 0), (2 * s, 0), (s, s)]
    t2_s = [(0, 0), (2 * s, 0), (0, s)]
    return (
        transform_pts(t1_s, rng, True, shift_mode),
        transform_pts(t2_s, rng, True, shift_mode),
        transform_pts(q_s, rng, True, shift_mode),
    )


def verify_oracle():
    assert oracle_case([(0, 0), (0, 1), (1, 0)], [(0, 0), (0, 1), (1, 0)], [(-1, 0), (0, 0), (1, 0), (0, 1)]) is True
    assert oracle_case([(0, 0), (-1, 1), (1, 0)], [(0, 0), (0, 1), (1, 0)], [(-1, 0), (0, 0), (1, 0), (0, 1)]) is False
    assert oracle_case([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (0, -1), (2, 0), (1, 0)]) is True
    assert oracle_case([(0, 0), (1, 0), (0, 2)], [(0, 0), (2, 0), (0, -1)], [(0, 2), (0, -1), (2, 0), (1, 0)]) is True
    assert oracle_case([(0, 0), (1, 0), (0, 1)], [(1, 0), (1, 1), (0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)]) is True


def main():
    verify_oracle()
    suite = Suite(
        "TQ",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "2\n"
        "0 0\n0 1\n1 0\n"
        "0 0\n0 1\n1 0\n"
        "-1 0\n0 0\n1 0\n0 1\n"
        "0 0\n-1 1\n1 0\n"
        "0 0\n0 1\n1 0\n"
        "-1 0\n0 0\n1 0\n0 1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "unit_square", format_cases([
        ([(0, 0), (1, 0), (0, 1)], [(1, 0), (1, 1), (0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]))
    suite.add("02_tiny", "smallest_dart", format_cases([
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (0, -1)], [(-1, 0), (0, -1), (1, 0), (0, 1)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (-1, 0)], [(0, 1), (-1, 0), (0, -1), (1, 0)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (0, -1), (2, 0), (1, 0)]),
    ]))
    suite.add("02_tiny", "unit_tri_180_cw_ccw", format_cases([
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (-1, 0), (0, 1)], [(-1, 0), (0, 1), (1, 0), (0, 0)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (-1, 0), (0, 1)], [(0, 0), (1, 0), (0, 1), (-1, 0)]),
    ]))

    M = COORD_LIMIT
    suite.add("03_boundary", "max_coords_square", format_cases([
        ([(-M, -M), (M, -M), (-M, M)], [(M, -M), (M, M), (-M, M)], [(-M, -M), (M, -M), (M, M), (-M, M)]),
        ([(-M, -M), (M, -M), (-M, M)], [(M, -M), (M, M), (-M, M)], [(-M, -M), (-M, M), (M, M), (M, -M)]),
        ([(-M, -M), (M, -M), (-M, M)], [(M, -M), (M, M), (-M, M - 1)], [(-M, -M), (M, -M), (M, M), (-M, M)]),
    ]))
    suite.add("03_boundary", "max_coords_tri_180", format_cases([
        ([(-M, -M), (0, -M), (0, M)], [(0, -M), (M, -M), (0, M)], [(-M, -M), (0, -M), (M, -M), (0, M)]),
        ([(-M, -M), (1, -M), (0, M)], [(1, -M), (M, -M), (0, M)], [(-M, -M), (0, -M), (M, -M), (0, M)]),
    ]))
    suite.add("03_boundary", "max_coords_concave_ext", format_cases([
        ([(0, 0), (M // 2, 0), (0, M)], [(0, 0), (M, 0), (0, -M)], [(0, M), (0, -M), (M, 0), (M // 2, 0)]),
        ([(0, 0), (M // 2, 0), (0, M)], [(0, 0), (M, 0), (0, -M)], [(M // 2, 0), (M, 0), (0, -M), (0, M)]),
    ]))
    suite.add("03_boundary", "min_area_diff", format_cases([
        ([(0, 0), (1000, 0), (0, 1000)], [(1000, 0), (1000, 1000), (0, 1000)], [(0, 0), (1000, 0), (1000, 1000), (1, 1000)]),
        ([(0, 0), (1000, 0), (0, 1000)], [(1000, 0), (1000, 1000), (0, 1000)], [(0, 0), (1000, 0), (1000, 1001), (0, 1000)]),
    ]))

    suite.add("04_structured", "classic_shapes", format_cases([
        ([(0, 0), (4, 0), (0, 3)], [(4, 0), (4, 3), (0, 3)], [(0, 0), (4, 0), (4, 3), (0, 3)]),
        ([(0, 0), (5, 0), (2, 3)], [(5, 0), (7, 3), (2, 3)], [(0, 0), (5, 0), (7, 3), (2, 3)]),
        ([(0, 0), (6, 0), (1, 4)], [(6, 0), (5, 4), (1, 4)], [(0, 0), (6, 0), (5, 4), (1, 4)]),
        ([(0, 0), (3, 2), (0, 4)], [(0, 0), (-3, 2), (0, 4)], [(0, 0), (3, 2), (0, 4), (-3, 2)]),
        ([(0, 0), (4, 1), (0, 5)], [(0, 0), (-4, 1), (0, 5)], [(0, 0), (4, 1), (0, 5), (-4, 1)]),
        ([(0, 0), (4, 0), (0, 6)], [(0, 0), (-4, 0), (0, 6)], [(0, 6), (-4, 0), (0, 0), (4, 0)]),
        ([(0, 0), (2, 0), (0, 6)], [(0, 0), (2, 0), (0, 6)], [(0, 6), (-2, 0), (0, 0), (2, 0)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (4, 0), (0, 3)], [(0, 0), (3, 0), (0, 4), (-4, 0)]),
    ]))
    suite.add("04_structured", "reflected_rotated_pyth", format_cases([
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (-3, 0), (0, 4)], [(0, 0), (3, 0), (0, 4), (-3, 0)]),
        ([(0, 0), (5, 0), (0, 12)], [(5, 0), (5, 12), (0, 12)], [(0, 0), (12, 0), (12, 5), (0, 5)]),
        ([(0, 0), (8, 0), (0, 15)], [(8, 0), (8, 15), (0, 15)], [(0, 0), (15, 0), (15, 8), (0, 8)]),
        ([(0, 0), (3, 4), (7, 1)], [(0, 0), (-3, 4), (-7, 1)], [(0, 0), (3, 4), (7, 1), (4, -3)]),
        ([(0, 0), (4, 3), (-3, 4)], [(4, 3), (1, 7), (-3, 4)], [(0, 0), (4, 3), (1, 7), (-3, 4)]),
    ]))
    suite.add("04_structured", "concave_symmetry_variants", format_cases([
        ([(0, 0), (2, 0), (0, 4)], [(0, 0), (-2, 0), (0, 4)], [(0, 4), (2, 0), (0, 1), (-2, 0)]),
        ([(0, 0), (6, 0), (3, 2)], [(0, 0), (3, 2), (3, 6)], [(0, 0), (6, 0), (3, 6), (3, 2)]),
        ([(0, 0), (6, 0), (3, 2)], [(6, 0), (3, 2), (3, 6)], [(0, 0), (6, 0), (3, 6), (3, 2)]),
        ([(0, 0), (6, 0), (3, 2)], [(0, 0), (3, 2), (3, 6)], [(3, 2), (3, 6), (6, 0), (0, 0)]),
    ]))

    suite.add("05_adversarial", "concave_non_diagonal_splits", format_cases([
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (1, 0), (0, 2)], [(0, 0), (2, 0), (0, -1)], [(0, 2), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (1, 0), (2, 0), (0, -1)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (3, 0), (0, -2)], [(0, 1), (0, -2), (3, 0), (1, 0)]),
        ([(0, 0), (2, 0), (1, 3)], [(0, 0), (5, 0), (-1, -3)], [(1, 3), (-1, -3), (5, 0), (2, 0)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (5, 0), (0, -3)], [(0, 4), (0, -3), (5, 0), (3, 0)]),
    ]))
    suite.add("05_adversarial", "concave_external_diag_trap", format_cases([
        ([(0, 0), (0, 10), (10, 0)], [(0, 0), (10, 0), (0, 10)], [(0, 10), (10, 0), (2, 2), (0, 0)]),
        ([(0, 10), (10, 0), (2, 2)], [(0, 0), (0, 10), (10, 0)], [(0, 0), (0, 10), (2, 2), (10, 0)]),
        ([(0, 10), (10, 0), (3, 3)], [(0, 0), (0, 10), (10, 0)], [(0, 0), (0, 10), (3, 3), (10, 0)]),
    ]))
    suite.add("05_adversarial", "tri_180_off_vertex_cevian", format_cases([
        ([(0, 0), (2, 0), (0, 6)], [(2, 0), (6, 0), (0, 6)], [(0, 0), (3, 0), (6, 0), (0, 6)]),
        ([(0, 0), (1, 0), (0, 6)], [(1, 0), (6, 0), (0, 6)], [(0, 0), (4, 0), (6, 0), (0, 6)]),
        ([(0, 0), (2, 0), (3, 4)], [(2, 0), (6, 0), (3, 4)], [(0, 0), (5, 0), (6, 0), (3, 4)]),
        ([(0, 0), (3, 0), (2, 5)], [(3, 0), (7, 0), (2, 5)], [(0, 0), (1, 0), (7, 0), (2, 5)]),
    ]))
    suite.add("05_adversarial", "same_area_angle_sum_wrong_sides", format_cases([
        ([(0, 0), (-1, 1), (1, 0)], [(0, 0), (0, 1), (1, 0)], [(-1, 0), (0, 0), (1, 0), (0, 1)]),
        ([(0, 0), (-2, 2), (2, 0)], [(0, 0), (0, 2), (2, 0)], [(-2, 0), (0, 0), (2, 0), (0, 2)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (3, 0), (0, 4)], [(0, 0), (6, 0), (6, 2), (0, 2)]),
        ([(0, 0), (5, 0), (0, 12)], [(0, 0), (5, 0), (0, 12)], [(0, 0), (10, 0), (10, 6), (0, 6)]),
    ]))
    suite.add("05_adversarial", "concave_congruent_case2", format_cases([
        ([(0, 0), (1, 0), (0, 2)], [(0, 0), (2, 0), (0, -1)], [(0, 2), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (2, 0), (0, 3)], [(0, 0), (3, 0), (0, -2)], [(0, 3), (0, -2), (3, 0), (2, 0)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (4, 0), (0, -3)], [(0, 4), (0, -3), (4, 0), (3, 0)]),
    ]))
    suite.add("05_adversarial", "pyth_rotated_tri_180", format_cases([
        ([(0, 0), (3, 4), (-4, 3)], [(0, 0), (-3, -4), (-4, 3)], [(-3, -4), (0, 0), (3, 4), (-4, 3)]),
        ([(0, 0), (5, 12), (-12, 5)], [(0, 0), (-5, -12), (-12, 5)], [(-5, -12), (0, 0), (5, 12), (-12, 5)]),
    ]))
    suite.add("05_adversarial", "pyth_rotated_concave_ext", format_cases([
        ([(0, 0), (3, 4), (-4, 3)], [(0, 0), (6, 8), (4, -3)], [(-4, 3), (4, -3), (6, 8), (3, 4)]),
        ([(0, 0), (4, 3), (-3, 4)], [(0, 0), (12, 9), (6, -8)], [(-3, 4), (6, -8), (12, 9), (4, 3)]),
        ([(0, 0), (3, 4), (-4, 3)], [(0, 0), (6, 8), (4, -3)], [(3, 4), (6, 8), (4, -3), (-4, 3)]),
        ([(0, 0), (3, 4), (-8, 6)], [(0, 0), (6, 8), (4, -3)], [(-8, 6), (4, -3), (6, 8), (3, 4)]),
    ]))

    def make_random_block(rng, per_seed):
        kinds = ["convex_diag", "concave_diag", "concave_ext", "tri_180", "tri_180_off"]
        cases = []
        for idx in range(per_seed):
            span = rng.choice([5, 20, 200, 3000, 12000])
            if idx % 3 == 0:
                cases.append(make_invalid_near_miss(rng, max_span=min(span, 5000)))
            else:
                cases.append(make_valid_case_kind(rng, kinds[idx % len(kinds)], max_span=min(span, 5000)))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    ex_cases = []
    for p_x in (-2, -1):
        for q_x in (1, 2):
            for h in (1, 2):
                for s in range(p_x + 1, q_x):
                    for m in range(p_x + 1, q_x):
                        t1 = [(p_x, 0), (s, 0), (0, h)]
                        t2 = [(s, 0), (q_x, 0), (0, h)]
                        q = [(p_x, 0), (m, 0), (q_x, 0), (0, h)]
                        ex_cases.append((t1, t2, q))
    for b_x in (1, 2):
        for d_x in (b_x + 1, 3):
            for h1 in (1, 2):
                for h2 in (1, 2):
                    ex_cases.append((
                        [(0, 0), (b_x, 0), (0, h1)],
                        [(0, 0), (d_x, 0), (0, -h2)],
                        [(0, h1), (0, -h2), (d_x, 0), (b_x, 0)],
                    ))
                    ex_cases.append((
                        [(0, 0), (b_x, 0), (0, h1)],
                        [(0, 0), (d_x, 0), (0, -h2)],
                        [(0, h1), (b_x, 0), (0, -h2), (d_x, 0)],
                    ))
    for x1 in (1, 2):
        for y1 in (1, 2):
            for x2 in (1, 2):
                for y2 in (1, 2):
                    t1 = [(0, 0), (x1, 0), (0, y1)]
                    t2 = [(x1, 0), (x1, y2), (0, y1)]
                    q = [(0, 0), (x1, 0), (x1, y2), (0, y1)]
                    if is_simple_quad_pos(q) and area2_tri(t1) > 0 and area2_tri(t2) > 0:
                        ex_cases.append((t1, t2, q))
                    if x2 != x1:
                        ex_cases.append(([(0, 0), (x2, 0), (0, y1)], t2, q))
    suite.exhaustive_cases(lambda: [("small_grid", format_cases(ex_cases))])

    rng_max = random.Random(20269901)
    max_in_cases = []
    kinds = ["convex_diag", "concave_diag", "concave_ext", "tri_180", "tri_180_off"]
    for i in range(MAX_T):
        if i % 4 == 0:
            max_in_cases.append(make_invalid_near_miss(rng_max, max_span=2400, shift_mode="negative"))
        else:
            max_in_cases.append(make_valid_case_kind(rng_max, kinds[i % len(kinds)], max_span=2400, shift_mode="negative"))
    suite.add("08_max_input", "t999_negative_5digit", format_cases(max_in_cases))

    rng_out = random.Random(20269902)
    max_out_cases = []
    for i in range(MAX_T):
        max_out_cases.append(make_valid_case_kind(rng_out, kinds[i % len(kinds)], max_span=4000))
    suite.add("09_max_output", "t999_all_yes", format_cases(max_out_cases))

    blank_text = (
        "\n2\n\n"
        "  0   0  \n"
        "0   1\n"
        "  1 0\n\n"
        "0 0\n0 1\n1 0\n"
        "-1 0\n0 0\n1 0\n0 1\n\n"
        "0 0\n-1 1\n1 0\n"
        "0 0\n0 1\n1 0\n"
        "-1 0\n0 0\n1 0\n0 1\n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", blank_text, raw=True, expected="Case #1: Yes\nCase #2: No\n")
    suite.add(
        "10_format",
        "single_line_per_point_tabs",
        "1\n\t0\t0\t\n\t1\t0\t\n\t0\t1\t\n1\t0\n1\t1\n0\t1\n0\t0\n1\t0\n1\t1\n0\t1\n",
        raw=True,
        expected="Case #1: Yes\n",
    )

    state_cases = [
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (-1, 1), (1, 0)], [(0, 0), (0, 1), (1, 0)], [(-1, 0), (0, 0), (1, 0), (0, 1)]),
        ([(0, 0), (1, 0), (0, 1)], [(1, 0), (1, 1), (0, 1)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (0, 1)], [(-1, 0), (0, 0), (1, 0), (0, 1)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (3, 0), (0, 4)], [(0, 0), (6, 0), (6, 2), (0, 2)]),
    ] * 40
    suite.add("11_state", "alternating_blocks_200", format_cases(state_cases))

    suite.add("12_numeric", "u128_max_scale_exact", format_cases([
        ([(-14999, -14999), (14999, -14999), (14999, 14999)],
         [(-14999, -14999), (14999, 14999), (-14999, 14999)],
         [(-14999, -14999), (14999, -14999), (14999, 14999), (-14999, 14999)]),
        ([(0, 0), (14998, 1), (0, 14999)],
         [(0, 0), (14999, -1), (0, -14999)],
         [(0, 14999), (0, -14999), (14999, -1), (14998, 1)]),
        ([(-14999, -14999), (0, -14999), (-14999, 14999)],
         [(0, -14999), (14999, -14999), (-14999, 14999)],
         [(-14999, -14999), (0, -14999), (14999, -14999), (-14999, 14999)]),
        ([(-14999, -14999), (0, -14999), (-14999, 14999)],
         [(0, -14999), (14999, -14999), (-14999, 14998)],
         [(-14999, -14999), (0, -14999), (14999, -14999), (-14999, 14999)]),
        ([(-14999, 0), (-1, 0), (-14998, 14999)],
         [(-1, 0), (14999, 0), (-14998, 14999)],
         [(-14999, 0), (0, 0), (14999, 0), (-14998, 14999)]),
        ([(-14999, 0), (-14999, 14999), (14998, -14999)],
         [(14998, -14999), (-14999, 14999), (14999, 14999)],
         [(-14999, 0), (-14999, 14999), (14999, 14999), (14998, -14999)]),
        ([(-14999, 0), (1, 14999), (14999, -14998)],
         [(-14999, 0), (14999, -14998), (14999, -14999)],
         [(-14999, 0), (1, 14999), (14999, -14998), (14999, -14999)]),
    ]))

    rng_long = random.Random(20269903)
    long_cases = []
    for i in range(MAX_T):
        if i % 2 == 0:
            long_cases.append(make_valid_case_kind(rng_long, "tri_180_off", max_span=6000))
        else:
            long_cases.append(make_valid_case_kind(rng_long, "concave_ext", max_span=6000))
    suite.add("13_long_run", "t999_heaviest_cases", format_cases(long_cases))

    rng_ext = random.Random(20269904)
    ext_cases = []
    for i in range(MAX_T):
        kind = ["concave_ext", "tri_180_off", "concave_diag", "convex_diag"][i % 4]
        ext_cases.append(make_valid_case_kind(rng_ext, kind, max_span=2499, shift_mode="negative"))
    suite.add("14_extreme", "t999_max_coords_all_yes", format_cases(ext_cases))

    env_text = (
        "+0003\r\n"
        "+0000\t+0000\r\n"
        "0000\t+0001\r\n"
        "0001 0000   \r\n"
        "0 0\r\n0 1\r\n1 0\r\n"
        "-0001\t0000\r\n0 0\r\n1 0\r\n0 1\r\n"
        "0 0\r\n-1 1\r\n1 0\r\n"
        "0 0\r\n0 1\r\n1 0\r\n"
        "-1 0\r\n0 0\r\n1 0\r\n0 1\r\n"
        "0 0\r\n1 0\r\n0 1\r\n"
        "0 0\r\n2 0\r\n0 -1\r\n"
        "0 1\r\n0 -1\r\n2 0\r\n1 0"
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        env_text,
        raw=True,
        expected="Case #1: Yes\nCase #2: No\nCase #3: Yes\n",
    )

    suite.skip(
        "16_recursion",
        "Each TQ test case has exactly 10 lines with fixed polygon sizes of 3 and 4 vertices, so the algorithm uses no recursion or graph traversal.",
    )
    suite.skip(
        "17_memory",
        "Each TQ test case processes 10 constant-size integer points with O(1) working memory and no dynamic tables or allocations scaled by input size.",
    )

    suite.add("18_precision", "beyond_float53_and_near_collinear", format_cases([
        ([(0, 0), (14999, 14998), (0, 14999)],
         [(0, 0), (14998, 14999), (14999, 0)],
         [(0, 14999), (14999, 14998), (14999, 0), (0, 0)]),
        ([(-14999, -14999), (14998, -14999), (14999, 14999)],
         [(-14999, -14999), (14999, 14999), (-14999, 14998)],
         [(-14999, -14999), (14998, -14999), (14999, 14999), (-14999, 14998)]),
        ([(0, 0), (14997, 14999), (1, 14998)],
         [(0, 0), (14997, 14999), (14999, 1)],
         [(0, 0), (14999, 1), (14997, 14999), (1, 14998)]),
        ([(0, 0), (10000, 1), (0, 10000)],
         [(0, 0), (10001, 1), (0, -10000)],
         [(0, 10000), (0, -10000), (10001, 1), (10000, 1)]),
        ([(0, 0), (14998, 0), (0, 14999)],
         [(0, 0), (14999, 0), (0, -14999)],
         [(0, 14999), (0, -14999), (14999, 0), (14998, 0)]),
        ([(0, 0), (14998, 0), (1, 14999)],
         [(0, 0), (14999, 0), (0, -14999)],
         [(1, 14999), (0, -14999), (14999, 0), (14998, 0)]),
        ([(-14999, -14999), (14999, -14998), (-14998, 14999)],
         [(14999, -14998), (14999, 14999), (-14998, 14999)],
         [(-14999, -14999), (14999, -14998), (14999, 14999), (-14998, 14999)]),
    ]))

    suite.skip(
        "19_collision",
        "TQ solves each 10-point polygon geometry case independently using direct arithmetic and never uses hash tables, maps, or key lookups.",
    )

    suite.add("20_heuristic_trap", "traps_for_incomplete_checkers", format_cases([
        ([(0, 0), (1, 0), (0, 1)], [(0, 0), (2, 0), (0, -1)], [(0, 1), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (1, 0), (0, 2)], [(0, 0), (2, 0), (0, -1)], [(0, 2), (0, -1), (2, 0), (1, 0)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (3, 0), (0, 4)], [(0, 0), (6, 0), (6, 2), (0, 2)]),
        ([(0, 0), (10, 0), (2, 2)], [(0, 0), (0, 10), (2, 2)], [(0, 0), (10, 0), (2, 2), (0, 10)]),
        ([(0, 0), (-1, 1), (1, 0)], [(0, 0), (0, 1), (1, 0)], [(-1, 0), (0, 0), (1, 0), (0, 1)]),
        ([(0, 0), (3, 0), (0, 4)], [(0, 0), (-3, 0), (0, 4)], [(0, 0), (3, 0), (0, 4), (-3, 0)]),
        ([(0, 0), (2, 0), (0, 6)], [(2, 0), (6, 0), (0, 6)], [(0, 0), (3, 0), (6, 0), (0, 6)]),
        ([(0, 0), (10, 0), (2, 2)], [(0, 0), (10, 0), (0, 10)], [(0, 0), (10, 0), (2, 2), (0, 10)]),
    ]))

    report = suite.write()
    print(
        f"TQ generated: cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']} "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
