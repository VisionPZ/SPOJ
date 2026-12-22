#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite


def parse_circles(text):
    tokens = text.split()
    if not tokens:
        return []
    count = int(tokens[0])
    circles = []
    idx = 1
    for _ in range(count):
        x = int(tokens[idx])
        y = int(tokens[idx + 1])
        r = int(tokens[idx + 2])
        circles.append((x, y, r))
        idx += 3
    return circles


def green_oracle_raw(circles):
    n = len(circles)
    if n == 0:
        return []
    min_x = min(c[0] for c in circles)
    max_x = max(c[0] for c in circles)
    min_y = min(c[1] for c in circles)
    max_y = max(c[1] for c in circles)
    shift_x = (min_x + max_x) // 2
    shift_y = (min_y + max_y) // 2
    counts = {}
    for x, y, r in circles:
        key = (x - shift_x, y - shift_y, r)
        counts[key] = counts.get(key, 0) + 1
    unique = [(x, y, r, m) for (x, y, r), m in counts.items()]
    m = len(unique)
    area = [0.0] * (n + 2)
    events = [[] for _ in range(m)]
    base = [0] * m
    pi = math.pi
    tau = 2.0 * pi
    sqrt = math.sqrt
    atan2 = math.atan2
    acos = math.acos
    sin = math.sin
    cos = math.cos
    for i in range(m):
        xi, yi, ri, mi = unique[i]
        ri2 = ri * ri
        for j in range(i + 1, m):
            xj, yj, rj, mj = unique[j]
            dx = xj - xi
            dy = yj - yi
            d2 = dx * dx + dy * dy
            sr = ri + rj
            if d2 >= sr * sr:
                continue
            dr = ri - rj
            if d2 <= dr * dr:
                if ri > rj:
                    base[j] += mi
                else:
                    base[i] += mj
                continue
            rj2 = rj * rj
            dist = sqrt(d2)
            inv_d = 1.0 / dist
            ux = dx * inv_d
            uy = dy * inv_d
            ang_i = atan2(dy, dx)
            ang_j = ang_i - pi if ang_i >= 0.0 else ang_i + pi
            ci = (d2 + ri2 - rj2) * (0.5 * inv_d / ri)
            if ci > 1.0:
                ci = 1.0
            elif ci < -1.0:
                ci = -1.0
            si = sqrt(max(0.0, 1.0 - ci * ci))
            ai = acos(ci)
            cj = (d2 + rj2 - ri2) * (0.5 * inv_d / rj)
            if cj > 1.0:
                cj = 1.0
            elif cj < -1.0:
                cj = -1.0
            sj = sqrt(max(0.0, 1.0 - cj * cj))
            aj = acos(cj)

            a1 = ang_i - ai
            if a1 < -pi:
                a1 += tau
            if a1 >= pi:
                a1 -= tau
            a2 = ang_i + ai
            if a2 >= pi:
                a2 -= tau
            if a2 < -pi:
                a2 += tau
            c1 = ux * ci + uy * si
            s1 = uy * ci - ux * si
            c2 = ux * ci - uy * si
            s2 = uy * ci + ux * si
            if a1 < a2:
                events[i].append((a1, c1, s1, mj))
                events[i].append((a2, c2, s2, -mj))
            elif a1 > a2:
                base[i] += mj
                events[i].append((a2, c2, s2, -mj))
                events[i].append((a1, c1, s1, mj))

            b1 = ang_j - aj
            if b1 < -pi:
                b1 += tau
            if b1 >= pi:
                b1 -= tau
            b2 = ang_j + aj
            if b2 >= pi:
                b2 -= tau
            if b2 < -pi:
                b2 += tau
            d1c = -ux * cj - uy * sj
            d1s = -uy * cj + ux * sj
            d2c = -ux * cj + uy * sj
            d2s = -uy * cj - ux * sj
            if b1 < b2:
                events[j].append((b1, d1c, d1s, mi))
                events[j].append((b2, d2c, d2s, -mi))
            elif b1 > b2:
                base[j] += mi
                events[j].append((b2, d2c, d2s, -mi))
                events[j].append((b1, d1c, d1s, mi))

    for i in range(m):
        xi, yi, ri, mi = unique[i]
        evs = events[i]
        if not evs:
            full = ri * ri * pi
            depth = base[i]
            area[depth + mi] += full
            if depth >= 1:
                area[depth] -= full
            continue
        evs.sort(key=lambda item: item[0])
        cur = base[i]
        prev = -pi
        ps = 0.0
        pc = -1.0
        for a, c, s, delta in evs:
            if a > prev:
                arc = 0.5 * ri * (ri * (a - prev) + xi * (s - ps) - yi * (c - pc))
                area[cur + mi] += arc
                if cur >= 1:
                    area[cur] -= arc
                prev = a
                ps = s
                pc = c
            cur += delta
        if pi > prev:
            arc = 0.5 * ri * (ri * (pi - prev) + xi * (0.0 - ps) - yi * (-1.0 - pc))
            area[cur + mi] += arc
            if cur >= 1:
                area[cur] -= arc
    return [0.0 if area[k] <= 0.0 else area[k] for k in range(1, n + 1)]


def slab_oracle_raw(circles):
    n = len(circles)
    if n == 0:
        return []
    xs = []
    for x, y, r in circles:
        xs.append(float(x - r))
        xs.append(float(x + r))
    for i in range(n):
        xi, yi, ri = circles[i]
        for j in range(i + 1, n):
            xj, yj, rj = circles[j]
            dx = xj - xi
            dy = yj - yi
            d2 = dx * dx + dy * dy
            if d2 == 0 or d2 > (ri + rj) * (ri + rj) or d2 < (ri - rj) * (ri - rj):
                continue
            d = math.sqrt(d2)
            a = (d2 + ri * ri - rj * rj) / (2.0 * d)
            h2 = ri * ri - a * a
            if h2 < 0.0:
                h2 = 0.0
            h = math.sqrt(h2)
            bx = xi + a * dx / d
            px = -dy * h / d
            xs.append(bx + px)
            xs.append(bx - px)
    exact_xs = set(xs[:2 * n])
    xs.sort()
    uniq_x = []
    for x in xs:
        if not uniq_x or x - uniq_x[-1] > 1e-10:
            uniq_x.append(x)
        elif x in exact_xs:
            uniq_x[-1] = x

    def prim(t, r):
        if t >= r:
            return 0.25 * math.pi * r * r
        if t <= -r:
            return -0.25 * math.pi * r * r
        rad = max(0.0, (r - t) * (r + t))
        srad = math.sqrt(rad)
        return 0.5 * (t * srad + r * r * math.atan2(t, srad))

    area = [0.0] * (n + 2)
    for idx in range(len(uniq_x) - 1):
        xl = uniq_x[idx]
        xr = uniq_x[idx + 1]
        xm = 0.5 * (xl + xr)
        dx_slab = xr - xl
        arcs = []
        for x, y, r in circles:
            t = xm - x
            if abs(t) >= r:
                continue
            dy = math.sqrt(r * r - t * t)
            il = prim(xr - x, r) - prim(xl - x, r)
            arcs.append((y - dy, 1, y * dx_slab - il))
            arcs.append((y + dy, -1, y * dx_slab + il))
        arcs.sort(key=lambda item: item[0])
        depth = 0
        prev_int = 0.0
        for yv, delta, integral in arcs:
            if depth >= 1:
                area[depth] += integral - prev_int
            depth += delta
            prev_int = integral
    return [0.0 if area[k] <= 0.0 else area[k] for k in range(1, n + 1)]


def format_areas(areas):
    lines = []
    for idx, val in enumerate(areas, 1):
        v = 0.0 if val <= 0.0 else val
        lines.append(f"[{idx}] = {v:.3f}")
    return "\n".join(lines) + "\n"


def format_input(circles):
    lines = [str(len(circles))]
    for x, y, r in circles:
        lines.append(f"{x} {y} {r}")
    return "\n".join(lines) + "\n"


def oracle(text):
    circles = parse_circles(text)
    if len(circles) <= 25:
        return format_areas(slab_oracle_raw(circles))
    return format_areas(green_oracle_raw(circles))


def verify_oracles():
    sample = [(0, 0, 1), (1, 0, 1), (1, 1, 1)]
    sample_out = format_areas(slab_oracle_raw(sample))
    assert sample_out == "[1] = 4.699\n[2] = 1.699\n[3] = 0.443\n"
    assert format_areas(green_oracle_raw(sample)) == sample_out
    tricky = [
        [(0, 0, 5), (0, 0, 5), (3, 0, 2), (10, 0, 5), (0, 0, 10)],
        [(-5, 4, 7), (-5, 4, 7), (-5, 4, 7), (1, 4, 3), (-2, 4, 4)],
        [(0, 0, 5), (3, 4, 5), (-3, 4, 5), (0, 8, 5), (0, 0, 1)],
        [(0, 0, 1), (0, 1, 2)],
        [(-1000, -1000, 1000), (1000, 1000, 1000), (-1000, 1000, 1000), (1000, -1000, 1000), (0, 0, 1000)],
    ]
    for cfg in tricky:
        g = green_oracle_raw(cfg)
        s = slab_oracle_raw(cfg)
        assert max(abs(a - b) for a, b in zip(g, s)) < 1e-7
        total_expected = sum(math.pi * r * r for _, _, r in cfg)
        total_got = sum((k + 1) * v for k, v in enumerate(g))
        assert abs(total_got - total_expected) < 1e-6
    rng = random.Random(424242)
    for _ in range(5):
        cfg = [(rng.randint(-15, 15), rng.randint(-15, 15), rng.randint(1, 12)) for _ in range(18)]
        g = green_oracle_raw(cfg)
        s = slab_oracle_raw(cfg)
        assert max(abs(a - b) for a, b in zip(g, s)) < 1e-9


def main():
    verify_oracles()
    max_in = len(format_input([(-1000, -1000, 1000)] * 1000).encode("utf-8"))
    max_out = len("".join(f"[{k}] = 10000.000\n" for k in range(1, 1001)).encode("utf-8"))
    suite = Suite(
        "CIRUT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in,
        max_output_bytes=max_out,
    )

    suite.sample("3\n0 0 1\n1 0 1\n1 1 1\n")

    suite.add("02_tiny", "single_unit", format_input([(0, 0, 1)]))
    suite.add("02_tiny", "single_neg", format_input([(-123, -456, 7)]))
    suite.add("02_tiny", "two_disjoint", format_input([(-10, 0, 2), (10, 0, 3)]))
    suite.add("02_tiny", "two_ext_tangent", format_input([(0, 0, 3), (7, 0, 4)]))
    suite.add("02_tiny", "two_int_tangent", format_input([(0, 0, 10), (4, 0, 6)]))
    suite.add("02_tiny", "two_identical", format_input([(2, -3, 5), (2, -3, 5)]))

    suite.add("03_boundary", "corner_mm", format_input([(-1000, -1000, 1000)]))
    suite.add("03_boundary", "corner_pp", format_input([(1000, 1000, 1000)]))
    suite.add("03_boundary", "four_corners", format_input([
        (-1000, -1000, 1000),
        (-1000, 1000, 1000),
        (1000, -1000, 1000),
        (1000, 1000, 1000),
    ]))
    suite.add("03_boundary", "near_ext_inside", format_input([(0, 0, 1000), (1999, 0, 1000)]))
    suite.add("03_boundary", "near_ext_outside", format_input([(0, 0, 1000), (2000, 0, 1000)]))
    suite.add("03_boundary", "near_int_inside", format_input([(0, 0, 1000), (499, 0, 500)]))
    suite.add("03_boundary", "near_int_cross", format_input([(0, 0, 1000), (501, 0, 500)]))
    suite.add("03_boundary", "diag_ext_cross", format_input([(-1000, -1000, 1000), (414, 414, 1000)]))

    suite.add("04_structured", "concentric_asc", format_input([(0, 0, r) for r in range(1, 31)]))
    suite.add("04_structured", "concentric_desc", format_input([(0, 0, r) for r in range(30, 0, -1)]))
    suite.add("04_structured", "line_equal", format_input([(i * 3, 0, 4) for i in range(-10, 11)]))
    suite.add("04_structured", "dup_blocks", format_input([(0, 0, 5)] * 10 + [(5, 0, 5)] * 10 + [(0, 5, 5)] * 5))
    suite.add("04_structured", "alt_nested_disjoint", format_input(
        [(0, 0, r) for r in range(1, 16)] + [(50, 50, r) for r in range(1, 16)]
    ))
    grid = [(i * 4, j * 4, 3) for i in range(-2, 3) for j in range(-2, 3)]
    suite.add("04_structured", "grid_5x5", format_input(grid))

    ring = [
        (int(round(500 * math.cos(2 * math.pi * i / 1000))),
         int(round(500 * math.sin(2 * math.pi * i / 1000))),
         500 + (i % 500))
        for i in range(1000)
    ]
    suite.add("05_adversarial", "ring_1000", format_input(ring))

    cluster = []
    seen = set()
    for i in range(-16, 17):
        for j in range(-16, 17):
            if len(cluster) >= 1000:
                break
            c = (i, j, 1000)
            if c not in seen:
                seen.add(c)
                cluster.append(c)
        if len(cluster) >= 1000:
            break
    suite.add("05_adversarial", "cluster_1000_r1000", format_input(cluster))

    collinear = [(i - 500, 0, 200 + (i % 100)) for i in range(1000)]
    suite.add("05_adversarial", "collinear_1000", format_input(collinear))

    identical_1000 = [(17, -29, 42)] * 1000
    suite.add("05_adversarial", "identical_1000", format_input(identical_1000))

    enclosing = [(0, 0, 1000)]
    for i in range(999):
        x = (i % 33 - 16) * 20
        y = (i // 33 - 15) * 20
        enclosing.append((x, y, 15 + (i % 10)))
    suite.add("05_adversarial", "enclosing_999", format_input(enclosing))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed % 4 == 0:
            n = rng.randint(2, 20)
            circles = [(rng.randint(-12, 12), rng.randint(-12, 12), rng.randint(1, 15)) for _ in range(n)]
        elif seed % 4 == 1:
            n = rng.randint(15, 45)
            circles = [(rng.randint(-1000, 1000), rng.randint(-1000, 1000), rng.randint(100, 1000)) for _ in range(n)]
        elif seed % 4 == 2:
            n = rng.randint(20, 60)
            circles = [(rng.randint(-30, 30), rng.randint(-30, 30), rng.randint(1, 40)) for _ in range(n)]
        else:
            n = rng.randint(10, 35)
            base_pool = [(rng.randint(-20, 20), rng.randint(-20, 20), rng.randint(1, 20)) for _ in range(max(2, n // 2))]
            circles = [rng.choice(base_pool) for _ in range(n)]
        suite.add("06_random", f"s{seed:02d}", format_input(circles), seed=seed)

    ex_idx = 0
    for dx in range(3):
        for dy in range(3):
            for r1, r2 in ((1, 1), (1, 2)):
                suite.add("07_exhaustive", f"pair_{ex_idx:02d}", format_input([(0, 0, r1), (dx, dy, r2)]))
                ex_idx += 1

    max_in_circles = [(-1000, -1000, r) for r in range(1, 1001)]
    suite.add("08_max_input", "concentric_neg1000", format_input(max_in_circles))

    max_in_dense = []
    for i in range(1000):
        x = -999 + (i % 100)
        y = -999 + (i // 100)
        r = 900 + (i % 100)
        max_in_dense.append((x, y, r))
    suite.add("08_max_input", "dense_neg_intersect", format_input(max_in_dense))

    max_out_circles = [(0, 0, r) for r in range(1, 1001)]
    suite.add("09_max_output", "concentric_1000", format_input(max_out_circles))

    suite.add("10_format", "blank_and_spaces", "\n  3  \n\n  0   0   1  \n  1\t0\t1\n\n  1   1   1  \n\n", raw=True)
    suite.add("10_format", "wide_indent", "   4\n   -5   -5   10\n   5   -5   10\n   -5   5   10\n   5   5   10   \n", raw=True)

    suite.add("11_state", "four_clusters", format_input(
        [(-900 + i, -900, 10) for i in range(10)] +
        [(900 - i, -900, 10) for i in range(10)] +
        [(-900 + i, 900, 10) for i in range(10)] +
        [(900 - i, 900, 10) for i in range(10)]
    ))
    suite.add("11_state", "nested_with_dups", format_input(
        [(0, 0, r) for r in range(1, 20)] + [(0, 0, 10)] * 10 + [(5, 5, 5)] * 5
    ))

    suite.add("12_numeric", "max_span_ext", format_input([
        (-1000, -1000, 1000),
        (1000, 1000, 1000),
        (-1000, 1000, 1000),
        (1000, -1000, 1000),
        (0, 0, 1000),
    ]))
    suite.add("12_numeric", "max_area_cover", format_input(
        [(-1000 + i * 200, -1000 + j * 200, 1000) for i in range(11) for j in range(11)]
    ))

    long_run = [
        (int(round(900 * math.cos(2 * math.pi * i / 1000))),
         int(round(900 * math.sin(2 * math.pi * i / 1000))),
         1000)
        for i in range(1000)
    ]
    suite.add("13_long_run", "unit_ring_1000_r1000", format_input(long_run))

    extreme = []
    for i in range(250):
        extreme.append((-1000 + (i % 25), -1000 + (i // 25), 1000))
    for i in range(250):
        extreme.append((1000 - (i % 25), -1000 + (i // 25), 1000))
    for i in range(250):
        extreme.append((-1000 + (i % 25), 1000 - (i // 25), 1000))
    for i in range(250):
        extreme.append((1000 - (i % 25), 1000 - (i // 25), 1000))
    suite.add("14_extreme", "four_corner_clusters_1000", format_input(extreme))

    suite.add(
        "15_envelope",
        "crlf_leading_zeros",
        "0003\r\n-000 0000 0001\r\n0001\t0000\t0001 \r\n0001 0001 0001\r\n",
        expected="[1] = 4.699\n[2] = 1.699\n[3] = 0.443\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n-5 -5 5\n5 -5 5",
        expected=oracle("2\n-5 -5 5\n5 -5 5\n"),
        raw=True,
    )

    suite.skip("16_recursion", "Input lists flat circles without graphs, trees, or recursive nesting in CIRUT.")

    suite.add("17_memory", "max_events_1000", format_input([
        (int(round(300 * math.cos(2 * math.pi * i / 1000))),
         int(round(300 * math.sin(2 * math.pi * i / 1000))),
         700 + (i % 300))
        for i in range(1000)
    ]))

    suite.add("18_precision", "smallest_alpha_pair", format_input([(0, 0, 1000), (1414, 1414, 1000)]))
    suite.add("18_precision", "far_cluster_pos", format_input([(999, 999, 1), (1000, 999, 1), (1000, 1000, 1)]))
    suite.add("18_precision", "wrap_pi_angles", format_input([
        (0, 0, 100),
        (-150, 0, 100),
        (-50, 0, 51),
        (150, 0, 100),
        (0, 150, 100),
        (0, -150, 100),
    ]))
    suite.add("18_precision", "sliver_chain", format_input([(0, 0, 1000), (1, 0, 1000), (0, 1, 1000), (1, 1, 1000)]))

    suite.add("19_collision", "triple_concurrent", format_input([
        (3, 4, 5),
        (-3, 4, 5),
        (3, -4, 5),
        (-3, -4, 5),
        (5, 12, 13),
        (-5, 12, 13),
        (5, -12, 13),
        (-5, -12, 13),
    ]))
    suite.add("19_collision", "same_center_mixed_r", format_input(
        [(0, 0, 10)] * 5 + [(0, 0, 20)] * 5 + [(0, 0, 30)] * 5 + [(10, 0, 15)] * 3
    ))
    suite.add("19_collision", "grid_triple_tangent", format_input([
        (0, 0, 10), (20, 0, 10), (10, 0, 10),
        (0, 20, 10), (20, 20, 10), (10, 20, 10),
        (0, 10, 10), (20, 10, 10), (10, 10, 10),
    ]))

    suite.add("20_heuristic_trap", "dup_plus_enclosing_tangent", format_input([
        (0, 0, 5), (0, 0, 5), (0, 0, 5),
        (0, 0, 10), (15, 0, 5), (3, 0, 7),
    ]))
    suite.add("20_heuristic_trap", "dense_overlap_12", format_input([
        (0, 0, 6), (2, 0, 6), (4, 0, 6), (1, 2, 6),
        (3, 2, 6), (2, 4, 6), (-1, 1, 5), (5, 1, 5),
        (2, -1, 5), (2, 2, 3), (2, 2, 8), (10, 2, 4),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
